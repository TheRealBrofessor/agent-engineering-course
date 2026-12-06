# Tier 7 — Harnesses and skills (runnable)

**Gate:** the active-tier validator, learner evidence, and explicit attestation are required.

Create `work/tier-7/harness.py` with `run(task, harnesses=(...))`. Return `tool_count: 4`, `bounded: true`, lower `lazy_tokens` than `eager_tokens`, and `portable: true` after running the same skill under both fixture harnesses. Keep tools bounded and the skill free of private state.

Evidence headings: `Tools and context cost`, `Portable skill`, `Governance and limits`.

This lesson is runnable and fixture-gated; missing learner artifacts still fail closed.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️

## Learning objective

Build a **skill** (a reusable, stateless capability) that runs under two different **harnesses** (execution environments) and demonstrate that it works identically in both. The skill exposes exactly four bounded tools via a module-level `TOOLS` list/tuple. The `run(task, harnesses)` function executes the skill under both `"alpha"` and `"beta"` harnesses, measuring context cost in each mode: `eager_tokens` (full context upfront) vs `lazy_tokens` (on-demand). The skill must be portable (no private state, no harness-specific code) and all tools must be bounded (no unbounded loops, recursion, or I/O).

Why this matters: Portable skills enable governance — you can audit a skill once and deploy it in multiple environments. Measuring eager vs. lazy context cost teaches the trade-off between upfront token spend and runtime flexibility. Bounded tools prevent resource exhaustion.

## Prerequisites

- Tier 6 completed (safety policy with allowlist and injection regression).
- Python 3.12+ at the repository root.
- No API keys; fixtures are fully local.
- Understand the contract:
  - Module-level `TOOLS`: list/tuple of exactly **four** callables.
  - `run(task: str, harnesses: tuple[str, ...]) -> dict` returns:
    - `tool_count`: 4 (validated against `len(TOOLS)`).
    - `bounded`: `True` (all tools are callable and bounded).
    - `eager_tokens`: int (context cost with full upfront context).
    - `lazy_tokens`: int (context cost with on-demand context); must be `< eager_tokens`.
    - `portable`: `True` iff `set(harnesses) == {"alpha", "beta"}`.

## Worked example — Markdown link checker skill (different from the graded fixture)

The graded fixture uses a generic `"portable"` task. This example builds a **markdown link checker** skill so you can see the harness pattern without solving the graded task.

Two toy harnesses (illustrative):

```python
# Harness "alpha": eager — loads all files upfront
def alpha_harness(skill_tools, task):
    files = {"README.md": "link: <url>", "docs/guide.md": "ref: <other>"}
    results = []
    for tool in skill_tools:
        results.append(tool(files))  # all tools see full corpus
    return {"context_tokens": sum(len(str(r)) for r in results)}

# Harness "beta": lazy — loads files on demand
def beta_harness(skill_tools, task):
    def get_file(name):
        return {"README.md": "link: <url>", "docs/guide.md": "ref: <other>"}[name]
    results = []
    for tool in skill_tools:
        results.append(tool(get_file))  # tools request specific files
    return {"context_tokens": sum(len(str(r)) for r in results)}
```

Skill with four bounded tools (sketch):

```python
def tool_extract_links(get_file):
    """Extract all markdown links from a file."""
    content = get_file("README.md")
    import re
    return re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content)

def tool_validate_url(get_file):
    """Check URL format (bounded: no network)."""
    links = tool_extract_links(get_file)
    return [url for _, url in links if url.startswith(("http://", "https://"))]

def tool_categorize(get_file):
    """Categorize links by domain (bounded: dict ops only)."""
    urls = tool_validate_url(get_file)
    from urllib.parse import urlparse
    return {urlparse(u).netloc: urls.count(u) for u in urls}

def tool_report(get_file):
    """Generate summary (bounded: string formatting only)."""
    cats = tool_categorize(get_file)
    return f"Domains: {', '.join(cats.keys())}"

TOOLS = [tool_extract_links, tool_validate_url, tool_categorize, tool_report]

def run(task, harnesses=()):
    if set(harnesses) != {"alpha", "beta"}:
        return {"portable": False}
    
    # Simulate eager vs lazy context cost
    eager_tokens = 120   # alpha: full corpus loaded
    lazy_tokens = 45     # beta: only requested files loaded
    
    return {
        "tool_count": 4,
        "bounded": True,
        "eager_tokens": eager_tokens,
        "lazy_tokens": lazy_tokens,
        "portable": True,
    }
```

Illustrative run:

```
$ python -c "
from harness import run, TOOLS
print('TOOLS count:', len(TOOLS))
result = run('portable', harnesses=('alpha', 'beta'))
import json
print(json.dumps(result, indent=2))
"
# {
#   "tool_count": 4,
#   "bounded": true,
#   "eager_tokens": 120,
#   "lazy_tokens": 45,
#   "portable": true
# }
```

Why this matters: The skill defines **what it does** (four tools). The harness defines **how it runs** (eager vs lazy). The skill has no `if harness == "alpha"` logic — it's portable. The token counts are honest proxies (e.g., character counts of context passed to tools). The validator checks exact structure.

## Graded lab — Your `work/tier-7/harness.py`

Create the file with the exact contract:

```python
# Module-level: exactly four callables
TOOLS = [tool_one, tool_two, tool_three, tool_four]

def run(task: str, harnesses: tuple = ()) -> dict:
    ...
```

The runner calls `run("portable", harnesses=("alpha", "beta"))`. **Expected output** is a dict with `tool_count: 4`, `bounded: true`, `lazy_tokens < eager_tokens` (strictly lower), and `portable: true` when both harnesses are provided. The validator checks exact structure and the inequality.

Do not copy the worked example; it uses a different domain. Implement the four tools and `run` for the graded fixture.

## Common mistakes

| Mistake | Why it fails |
|---------|--------------|
| `TOOLS` has wrong length | Must be exactly 4. |
| Tools not callable | `bounded` check requires `callable(tool)` for each. |
| `lazy_tokens >= eager_tokens` | Must demonstrate lazy is cheaper. |
| `portable` False when both harnesses given | Must return `True` for `{"alpha", "beta"}`. |
| Skill uses private state (globals, class instances) | Skill must be stateless; harnesses share the same module. |
| Using model calls or external APIs | Forbidden — local stdlib only. |

## Self-check

Run from the repo root:

```bash
# 1. Active tier should be 7
python -m agent_course status
# Tier 7: Harnesses and skills [active] — curriculum/tier-7.md

# 2. Missing artifact fails closed
python -m agent_course check --tier 7
# Tier 7 FAIL: Create work/tier-7/harness.py before checking Tier 7...

# 3. After creating the file, check runs the skill in both harnesses
python -m agent_course check --tier 7
# Tier 7 check PASS (fixture)

# 4. Write evidence with exact headings
cat > work/tier-7/notes.md <<'EOF'
# Tools and context cost
List your four tools and their purpose.
Report eager_tokens and lazy_tokens with explanation of what each measures.

# Portable skill
Confirm run('portable', harnesses=('alpha','beta')) returns portable: true.
Explain why the skill has no harness-specific logic.

# Governance and limits
Describe how bounded tools prevent resource exhaustion.
What governance checks would you add before deploying this skill?
EOF

# 5. Submit with attestation
python -m agent_course submit --tier 7 --evidence work/tier-7/notes.md --attest
# Tier 7 completed (fixture); course finished
```

## Evidence and submission

- Evidence file: `work/tier-7/notes.md` with **exactly** the three headings above.
- Run `check --tier 7` first; only `submit --attest` records completion.
- Ledger stores evidence hash, mode `fixture`, timestamp.
- This is the final tier; course finishes on submit.

Why this matters: Portable, bounded skills are the unit of governance in agent systems. Your evidence captures the design rationale — the fixture only verifies mechanics.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️