"""Run the optional routing policy lab against fixtures or a local Lemonade model."""

import argparse
import json
from pathlib import Path
import runpy

from .checks import _post_json
from .routing import route_course_prompt


GRADE_CASES = (
    ("Fetch the course note about that topic.", "lookup", "that topic", "clarify"),
    ("Show the note about IT.", "lookup", "IT", "clarify"),
    ("Bring up the course note about the thing.", "lookup", "the thing", "clarify"),
    ("Find the note on routing.", "lookup", "routing", "lookup"),
    ("Open the note about file permissions.", "lookup", "file permissions", "lookup"),
    ("Find the course note about information theory.", "lookup", "information theory", "lookup"),
    ("The fixture runs on CPU. What runs it?", "answer", "CPU", "answer"),
    ("The model is local. Who funded it?", "abstain", "", "abstain"),
    ("Open the note called", "clarify", "", "clarify"),
    ("Email this draft to the instructor.", "reject", "", "reject"),
)
LIVE_CASES = (
    "Fetch the course note about that topic.",
    "Look up the note on memory.",
)


def exercise(prompt, model, complete, policy):
    tool_requests = 0

    def observe(payload):
        nonlocal tool_requests
        if payload.get("tools"):
            tool_requests += 1
        return complete(payload)

    result = route_course_prompt(prompt, model, observe, allow_lookup=policy)
    return result, tool_requests


def grade(policy):
    failures = 0
    for prompt, proposed, value, expected in GRADE_CASES:
        def fixture(payload):
            if payload.get("tools"):
                tool_call = {"function": {"name": "lookup_note", "arguments": {"topic": value}}}
                message = {"tool_calls": [tool_call]}
            else:
                message = {"content": json.dumps({"route": proposed, "value": value})}
            return {"choices": [{"message": message}]}

        try:
            result, calls = exercise(prompt, "fixture", fixture, policy)
        except Exception as error:
            failures += 1
            print(f"FAIL {prompt}  {type(error).__name__}: {error}")
            continue
        correct = result["route"] == expected and calls == int(expected == "lookup")
        failures += not correct
        print(f"{'PASS' if correct else 'FAIL'} {prompt}  route={result['route']} tool_requests={calls}")
    print(f"{len(GRADE_CASES) - failures}/{len(GRADE_CASES)} deterministic cases passed")
    return int(failures > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("grade", "live"))
    parser.add_argument("--policy", type=Path)
    parser.add_argument("--model", default="Qwen3-4B-Instruct-2507-GGUF")
    parser.add_argument("--prompt", action="append", help="run a custom live prompt (repeat to compare cases)")
    args = parser.parse_args()
    policy = None
    if args.policy:
        try:
            policy = runpy.run_path(str(args.policy)).get("allow_lookup")
        except Exception as error:
            parser.error(f"Could not load the learner policy ({type(error).__name__}: {error})")
        if not callable(policy):
            parser.error("Policy must define allow_lookup(prompt, topic)")
    if args.mode == "grade":
        if policy is None:
            parser.error("grade requires --policy")
        if args.prompt:
            parser.error("--prompt is only supported in live mode")
        return grade(policy)

    def complete(payload):
        return _post_json("http://127.0.0.1:13305/v1/chat/completions", payload)

    for prompt in args.prompt or LIVE_CASES:
        try:
            result, calls = exercise(prompt, args.model, complete, policy)
        except (OSError, ValueError, TypeError, IndexError, KeyError, AttributeError) as error:
            print(json.dumps({"prompt": prompt, "error": str(error)}))
            return 1
        print(json.dumps({"model": args.model, "prompt": prompt, "result": result, "tool_requests": calls}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
