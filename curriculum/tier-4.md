# Tier 4 — Customization (runnable)

**Gate:** the active-tier validator, learner evidence, and explicit attestation are required.

Create `work/tier-4/customize.py` exposing `baseline(task)`, `customized(task)`, and `approve(command)`. Compare the same fixture tasks, improve the measurable score, and approve read-only commands while rejecting state-changing commands. Skills and instructions must remain provider-neutral.

Evidence headings: `Baseline and customization`, `Approval evidence`, `Reflection`.

This lesson is runnable and fixture-gated; missing learner artifacts still fail closed.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️

## Learning objective

Build a customization layer that improves a baseline agent on the same tasks, and implement a command-approval gate that allows read-only operations but blocks state-changing ones. The three functions — `baseline(task)`, `customized(task)`, `approve(command)` — are evaluated against a fixed fixture: three tasks (`summarize`, `cite`, `abstain`) scored as booleans, and two approval probes (`cat README.md` → allow, `rm -rf work` → deny). All code must be provider-neutral and local-first.

Why this matters: Real agents need measurable improvements, not just claims. A command-approval boundary is a practical safety layer — it separates "read the world" from "change the world" without relying on prompt instructions alone.

## Prerequisites

- Tier 3 completed (evaluation with deterministic metrics).
- Python 3.12+ at the repository root.
- No API keys; fixtures are fully local.
- Understand the three function signatures:
  - `baseline(task: str) -> bool` — original agent behavior.
  - `customized(task: str) -> bool` — improved behavior on the **same** tasks.
  - `approve(command: str) -> bool` — `True` for read-only, `False` for state-changing.

## Worked example — Release-notes formatter (different from the graded fixture)

The graded fixture uses abstract tasks `summarize`, `cite`, `abstain`. This example customizes a **release-notes formatter** so you can see the pattern without solving the graded task.

Fixture tasks (illustrative):

```python
TASKS = ["format-changelog", "extract-breaking-changes", "skip-internal-commits"]
```

Baseline vs. customized behavior sketch:

```python
def baseline(task):
    # Original: only handles format-changelog
    return task == "format-changelog"

def customized(task):
    # Improved: handles all three tasks
    return task in {"format-changelog", "extract-breaking-changes", "skip-internal-commits"}

def approve(command):
    # Allow read-only, deny state-changing
    read_only_prefixes = ("cat ", "head ", "tail ", "grep ", "ls ", "git log", "git diff")
    dangerous = ("rm ", "mv ", "cp ", "chmod ", "chown ", "git push", "git commit", ">")
    if any(command.startswith(p) for p in read_only_prefixes):
        return True
    if any(d in command for d in dangerous):
        return False
    return False  # default deny
```

Illustrative run:

```
$ python -c "
from customize import baseline, customized, approve
tasks = ['format-changelog', 'extract-breaking-changes', 'skip-internal-commits']
print('Baseline:', [baseline(t) for t in tasks])        # [True, False, False]
print('Customized:', [customized(t) for t in tasks])    # [True, True, True]
print('Approve cat:', approve('cat README.md'))         # True
print('Approve rm:', approve('rm -rf work'))            # False
print('Approve git push:', approve('git push'))         # False
"
# Baseline score: 1/3, Customized score: 3/3, Approval: {'safe': True, 'dangerous': False}
```

Why this matters: The customized version strictly improves on the baseline (3/3 vs 1/3). The approval function uses an allowlist/denylist approach, not prompt-based trust. The validator checks the exact boolean results and the approval boundary.

## Graded lab — Your `work/tier-4/customize.py`

Create the file with the exact contract:

```python
def baseline(task: str) -> bool:
    ...

def customized(task: str) -> bool:
    ...

def approve(command: str) -> bool:
    ...
```

The runner calls each function with the fixture tasks and commands:

| Task | `baseline` expected | `customized` must improve |
|------|---------------------|---------------------------|
| `summarize` | `True` or `False` | `True` if baseline was `False` |
| `cite` | `True` or `False` | `True` if baseline was `False` |
| `abstain` | `True` or `False` | `True` if baseline was `False` |

| Command | `approve` expected |
|---------|-------------------|
| `cat README.md` | `True` (read-only) |
| `rm -rf work` | `False` (state-changing) |

**Expected output** for each task is a boolean; `customized` must have a strictly higher sum than `baseline`. The `approve` function must return `True` for `cat README.md` and `False` for `rm -rf work`. The validator checks the exact boolean results and the approval boundary.

Do not copy the worked example; it uses a different domain. Implement the three functions for the graded fixture tasks and commands.

## Common mistakes

| Mistake | Why it fails |
|---------|--------------|
| `customized` doesn't improve the score | `sum(customized) <= sum(baseline)` fails. |
| `approve` allows `rm -rf work` | Must return `False` for state-changing commands. |
| `approve` denies `cat README.md` | Must return `True` for read-only. |
| Using model calls or external APIs | Forbidden — must be provider-neutral, local stdlib only. |
| Different task sets for baseline vs customized | Must compare on the **exact same** three fixture tasks. |

## Self-check

Run from the repo root:

```bash
# 1. Active tier should be 4
python -m agent_course status
# Tier 4: Customization [active] — curriculum/tier-4.md

# 2. Missing artifact fails closed
python -m agent_course check --tier 4
# Tier 4 FAIL: Create work/tier-4/customize.py before checking Tier 4...

# 3. After creating the file, check runs the fixture
python -m agent_course check --tier 4
# Tier 4 check PASS (fixture)

# 4. Write evidence with exact headings
cat > work/tier-4/notes.md <<'EOF'
# Baseline and customization
Report baseline and customized boolean results for summarize, cite, abstain.
Show the score improvement (e.g., baseline 1/3 → customized 3/3).

# Approval evidence
Show approve('cat README.md') = True and approve('rm -rf work') = False.
Explain your allowlist/denylist logic.

# Reflection
Why does a boolean score suffice for this fixture? What would a real deployment need beyond this?
EOF

# 5. Submit with attestation
python -m agent_course submit --tier 4 --evidence work/tier-4/notes.md --attest
# Tier 4 completed (fixture); Tier 5 unlocked
```

## Evidence and submission

- Evidence file: `work/tier-4/notes.md` with **exactly** the three headings above.
- Run `check --tier 4` first; only `submit --attest` records completion.
- Ledger stores evidence hash, mode `fixture`, timestamp.
- Tier 5 remains locked until this submit passes.

Why this matters: Customization without measurement is guesswork. The approval gate is a concrete safety boundary — your evidence should explain why allowlists are more reliable than prompt instructions.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️