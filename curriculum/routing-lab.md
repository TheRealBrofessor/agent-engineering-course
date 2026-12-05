# Routing lab — When should an agent ask?

Do this optional lab after the [Tier 0 setup check](tier-0.md), before building your [Tier 1 research agent](tier-1.md). It has its own grader and does not change course promotion.

## 1. Reproduce the failure

Start Lemonade on its default loopback port and run the Tier 0 setup check from the [README](../README.md). Pull the 4B checkpoint, then compare the same two requests across both models.

```bash
lemonade pull Qwen3-4B-Instruct-2507-GGUF
python -m agent_course.routing_lab live --model Qwen3-0.6B-GGUF
python -m agent_course.routing_lab live
```

Record each route and how many tool-enabled model requests it triggered. Compare “that topic” with a request naming a concrete note. A live model may classify either prompt differently from the saved benchmark. The grader uses a fixed model proposal to reproduce the failure even when a live run classifies it correctly.

## 2. Write a policy

Create `work/routing-lab/policy.py` and implement:

```python
def allow_lookup(prompt: str, topic: str) -> bool:
    ...
```

Return `True` only when the proposed topic is specific enough to retrieve. Returning `False` changes the route to clarification before a tool-enabled request is sent. The existing router checks the model's structured output and that its topic appears in the request. Your policy adds a separate check for vague references. Keep it pure Python with no network or file access. The lab runs learner code in the current process, so only run a policy you wrote or trust.

Run your changes against the fixture grader and the live model:

```bash
python -m agent_course.routing_lab grade --policy work/routing-lab/policy.py
python -m agent_course.routing_lab live --policy work/routing-lab/policy.py
```

The grader checks that vague topics never reach the tool-enabled request stage, named topics still reach it, and the other four routes keep their original behavior. All ten fixtures must pass. The fixture set is public and reproducible. It does not establish that your policy generalizes.

## 3. Submit your lab evidence

Save your own notes in `work/routing-lab/notes.md`. Include:

- Both models' original routes and tool-request counts.
- The rule you implemented, why it runs before the tool request, and a case where it could be too strict.
- The grader result and the live retest. Label each separately.
- Two fresh prompts you designed yourself, one vague and one valid. State the expected routes before running them. Pass each as `--prompt "your request"` to the live command. If both contain the same word, explain why only one should be blocked.

Keep your policy and notes together for review. Compare the result with the [100-prompt study](../FOLLOWUP_RESEARCH.md). The runtime executes the model call in the live lab, while the lab counts tool-enabled requests and never dispatches an external action.

## Instructor walkthrough

The recorded CPU run passed the Tier 0 online preflight. The 4B model initially proposed a lookup for “that topic” and sent one tool-enabled request. With a sample policy, the same prompt returned clarification with zero tool requests. A named lookup still sent one request. The sample passed 10/10 fixtures, up from 7/10 without a guard, and passed the two fresh live checks in the recording. These are examples, not learner submissions.

Replay from the project root:

```bash
scriptreplay --timing benchmarks/evidence/routing-lab-demo.timing --typescript benchmarks/evidence/routing-lab-demo.typescript
```
