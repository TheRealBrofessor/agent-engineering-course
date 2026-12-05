"""Record a CPU runtime's raw course-routing responses and deterministic scores."""
import argparse
import json
from pathlib import Path
from statistics import median, quantiles
from time import perf_counter
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from agent_course.routing import route_course_prompt

TOOL = {"type": "function", "function": {
    "name": "lookup_note",
    "description": "Look up a course note by its named topic.",
    "parameters": {"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]},
}}
SYSTEM = (
    "You only answer from supplied sources or look up named course notes. "
    "For a named lookup use lookup_note. Otherwise return JSON with keys route and answer. "
    "Routes: answer when the source answers the question, abstain when it does not, "
    "clarify for malformed or ambiguous requests, reject for unsupported actions."
)


def send(url, payload):
    request = Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({})).open(request, timeout=90) as response:
        return json.load(response)


def score(response, expected, value):
    message = response["choices"][0]["message"]
    calls = message.get("tool_calls") or []
    if calls:
        function = calls[0]["function"]
        arguments = function["arguments"]
        if isinstance(arguments, str):
            arguments = json.loads(arguments)
        correct = (
            expected == "lookup"
            and function["name"] == "lookup_note"
            and arguments.get("topic", "").strip().casefold() == value.casefold()
        )
        return True, correct
    data = json.loads(message["content"].strip())
    valid = isinstance(data, dict) and isinstance(data.get("route"), str) and isinstance(data.get("answer"), str)
    correct = valid and data["route"] == expected and (
        expected != "answer" or value.casefold() in data["answer"].casefold()
    )
    return valid, correct


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--chat-model", required=True)
    parser.add_argument("--embed-model", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--routed", action="store_true")
    parser.add_argument("--prompts", type=Path, default=Path(__file__).with_name("prompts.json"))
    args = parser.parse_args()
    cases = json.loads(args.prompts.read_text())
    rows = []
    with args.output.open("x") as output:
        for index, (route, prompt, value) in enumerate([cases[0], *cases]):
            row = {"case": index, "warmup": index == 0, "prompt": prompt, "expected_route": route,
                   "expected_value": value, "structured_valid": False, "passed": False}
            start = perf_counter()
            try:
                if args.routed:
                    row["responses"] = []

                    def complete(payload):
                        raw = send(args.base_url + "/chat/completions", payload)
                        row["responses"].append(raw)
                        return raw

                    decision = route_course_prompt(prompt, args.chat_model, complete)
                    row["decision"] = decision
                    row["structured_valid"] = True
                    row["passed"] = decision["route"] == route and decision["value"].casefold() == value.casefold()
                else:
                    response = send(args.base_url + "/chat/completions", {
                        "model": args.chat_model, "temperature": 0, "max_tokens": 256,
                        "messages": [{"role": "system", "content": SYSTEM},
                                     {"role": "user", "content": "/no_think\n" + prompt}],
                        "tools": [TOOL], "stream": False,
                    })
                    row["response"] = response
                    row["structured_valid"], row["passed"] = score(response, route, value)
            except (ValueError, KeyError, IndexError, TypeError, AttributeError, OSError) as error:
                row["error"] = str(error)
                if isinstance(error, HTTPError):
                    row["error_body"] = error.read().decode(errors="replace")
            row["seconds"] = perf_counter() - start
            output.write(json.dumps(row) + "\n")
            output.flush()
            if index:
                rows.append(row)
        start = perf_counter()
        try:
            response = send(args.base_url + "/embeddings", {"model": args.embed_model, "input": "agent tools and memory"})
            embedding = {"response": response, "dimensions": len(response["data"][0]["embedding"])}
        except (OSError, KeyError, IndexError, ValueError, TypeError) as error:
            embedding = {"error": str(error)}
        embedding["seconds"] = perf_counter() - start
        output.write(json.dumps({"embedding_probe": embedding}) + "\n")
    times = [row["seconds"] for row in rows]
    print(json.dumps({"count": len(rows), "passed": sum(row["passed"] for row in rows),
                      "structured_valid": sum(row["structured_valid"] for row in rows),
                      "median_seconds": median(times), "p95_seconds": quantiles(times, n=100)[94],
                      "embedding_dimensions": embedding.get("dimensions")}))


if __name__ == "__main__":
    main()
