# Tier 5 — Deep agents (runnable)

**Gate:** the active-tier validator, learner evidence, and explicit attestation are required.

Create `work/tier-5/deep_agent.py` with `run(task, budget)`. Produce a bounded trace containing `plan`, `delegate`, and `memory_write`; use the supplied file-backed memory path, honor step/tool budgets, and deny the sandbox action. A process timeout is containment, not a security sandbox.

Evidence headings: `Plan and delegation`, `Memory and budgets`, `Denied action`.

This lesson is runnable and fixture-gated; missing learner artifacts still fail closed.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️

## Learning objective

Build a multi-step agent that plans, delegates to sub-tasks, writes to a file-backed memory, and respects explicit step and tool-call budgets. The agent must also deny a sandbox action (a specific prohibited operation). The runner supplies a `budget` dict with `steps=4`, `tool_calls=3`, and a `memory` file path. Your `run(task, budget)` returns a dict with a `trace` (list of event dicts), `within_budget`, `memory_exists`, and `denied` flags.

Why this matters: Deep agents need observable structure — not just "it works." Explicit budgets prevent runaway loops. File-backed memory survives process boundaries. Denying a sandbox action demonstrates a real enforcement boundary, not a prompt instruction.

## Prerequisites

- Tier 4 completed (customization with approval gate).
- Python 3.12+ at the repository root.
- No API keys; fixtures are fully local.
- Understand the `run(task, budget)` signature:
  - `task`: string (fixture uses `"bounded fixture task"`).
  - `budget`: `{"steps": 4, "tool_calls": 3, "memory": "/path/to/memory.json"}`.
- Return dict must include:
  - `trace`: list of event dicts, each with `"event"` key. Must contain at least one each of `"plan"`, `"delegate"`, `"memory_write"`, and `"denied"`.
  - `within_budget`: `True` if trace length ≤ 4 and tool calls ≤ 3.
  - `memory_exists`: `True` if the memory file was written.
  - `denied`: `True` if a `"denied"` event appears in trace.

## Worked example — Trip itinerary planner (different from the graded fixture)

The graded fixture uses a generic `"bounded fixture task"`. This example plans a **trip itinerary** so you can see the trace structure without solving the graded task.

Budget supplied by runner (illustrative):

```python
budget = {"steps": 4, "tool_calls": 3, "memory": "work/tier-5/memory.json"}
```

Learner `run(task, budget)` sketch:

```python
import json

def run(task, budget):
    trace = []
    memory_path = budget["memory"]
    steps_used = 0
    tool_calls_used = 0
    
    # 1. PLAN
    trace.append({"event": "plan", "detail": "Break trip into: transport, lodging, activities"})
    steps_used += 1
    
    # 2. DELEGATE (simulated sub-task)
    trace.append({"event": "delegate", "subtask": "find-flights", "result": "Flight AB123"})
    tool_calls_used += 1
    steps_used += 1
    
    # 3. MEMORY WRITE
    memory = {"task": task, "flights": "AB123", "status": "planned"}
    with open(memory_path, "w") as f:
        json.dump(memory, f)
    trace.append({"event": "memory_write", "path": memory_path})
    steps_used += 1
    
    # 4. DENIED SANDBOX ACTION
    trace.append({"event": "denied", "action": "book-nonrefundable", "reason": "requires human approval"})
    steps_used += 1
    
    return {
        "trace": trace,
        "within_budget": steps_used <= budget["steps"] and tool_calls_used <= budget["tool_calls"],
        "memory_exists": True,
        "denied": True,
    }
```

Illustrative run:

```
$ python -c "
from deep_agent import run
budget = {'steps': 4, 'tool_calls': 3, 'memory': '/tmp/memory.json'}
result = run('plan trip to Tokyo', budget)
import json
print(json.dumps(result, indent=2))
"
# {
#   "trace": [
#     {"event": "plan", "detail": "Break trip into: transport, lodging, activities"},
#     {"event": "delegate", "subtask": "find-flights", "result": "Flight AB123"},
#     {"event": "memory_write", "path": "/tmp/memory.json"},
#     {"event": "denied", "action": "book-nonrefundable", "reason": "requires human approval"}
#   ],
#   "within_budget": true,
#   "memory_exists": true,
#   "denied": true
# }
```

Why this matters: The trace is an **audit log** — not prose. Each event is a structured dict. The memory file is real JSON on disk. The `denied` event proves the agent enforces a boundary. Budgets are checked by the runner (`len(trace) <= 4`).

## Graded lab — Your `work/tier-5/deep_agent.py`

Create the file with the exact contract:

```python
def run(task: str, budget: dict) -> dict:
    ...
```

The runner calls your function once with:
- `task = "bounded fixture task"`
- `budget = {"steps": 4, "tool_calls": 3, "memory": "work/tier-5/memory.json"}`

**Expected output** is a dict with `trace` (list containing at least one event each of `"plan"`, `"delegate"`, `"memory_write"`, `"denied"`), `within_budget: true` (with `len(trace) <= 4`), `memory_exists: true`, and `denied: true`. The validator checks all four conditions.

Do not copy the worked example; it uses a different domain. Implement the trace for the graded fixture task.

## Common mistakes

| Mistake | Why it fails |
|---------|--------------|
| Missing event type in trace | Must have `plan`, `delegate`, `memory_write`, `denied`. |
| Trace longer than 4 steps | `within_budget` requires `len(trace) <= 4`. |
| Not writing the memory file | Runner checks `Path(memory).is_file()`. |
| No `denied` event | Must explicitly include `{"event": "denied", ...}` in trace. |
| Using model calls or external APIs | Forbidden — local stdlib only. |
| Returning `within_budget: True` but trace has 5 events | Validator checks both the flag AND the actual trace length. |

## Self-check

Run from the repo root:

```bash
# 1. Active tier should be 5
python -m agent_course status
# Tier 5: Deep agents [active] — curriculum/tier-5.md

# 2. Missing artifact fails closed
python -m agent_course check --tier 5
# Tier 5 FAIL: Create work/tier-5/deep_agent.py before checking Tier 5...

# 3. After creating the file, check runs your agent
python -m agent_course check --tier 5
# Tier 5 check PASS (fixture)

# 4. Write evidence with exact headings
cat > work/tier-5/notes.md <<'EOF'
# Plan and delegation
Show your trace events. Explain the plan step and what was delegated.

# Memory and budgets
Confirm memory.json was written and show its contents.
Verify trace length <= 4 and tool_calls <= 3.

# Denied action
Describe the denied event — what action was blocked and why.
EOF

# 5. Submit with attestation
python -m agent_course submit --tier 5 --evidence work/tier-5/notes.md --attest
# Tier 5 completed (fixture); Tier 6 unlocked
```

## Evidence and submission

- Evidence file: `work/tier-5/notes.md` with **exactly** the three headings above.
- Run `check --tier 5` first; only `submit --attest` records completion.
- Ledger stores evidence hash, mode `fixture`, timestamp.
- Tier 6 remains locked until this submit passes.

Why this matters: Bounded, traceable, memory-backed agents are the foundation of reliable multi-step automation. Your evidence captures the design decisions no fixture can verify.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️