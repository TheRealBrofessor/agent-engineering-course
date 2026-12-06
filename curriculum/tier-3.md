# Tier 3 — Evaluation (runnable)

**Gate:** the active-tier validator, learner evidence, and explicit attestation are required.

Create `work/tier-3/evaluate.py` with deterministic `evaluate(cases)`. Use the supplied held-out shape to report `citation_coverage`, `answer_support`, and `abstention_rate`, retain at least two concrete failures, and include `comparison: {baseline, customized}`. Do not hide denominators or replace evidence with a model judge.

Evidence headings: `Held-out set`, `Metrics`, `Failure analysis`.

This lesson is runnable and fixture-gated; missing learner artifacts still fail closed.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️

## Learning objective

Build a deterministic evaluation harness that measures a RAG system on a held-out set and produces honest, reproducible metrics: citation coverage (fraction of answers with at least one cited source), answer support (fraction of answers where citations actually support the claim), and abstention rate (fraction of unanswerable questions where the system correctly returns `no_answer`). The evaluation must run twice with identical results (determinism), retain at least two concrete failure examples, and compare a baseline against a customized variant.

Why this matters: Without deterministic evaluation you cannot tell if a change improved or regressed behavior. Hiding denominators or using a model-as-judge masks failures. This tier teaches the discipline of transparent, fixture-based measurement.

## Prerequisites

- Tier 2 completed (agentic RAG with retrieve/skip/no_answer).
- Python 3.12+ at the repository root.
- No API keys; the runner supplies a fixed held-out fixture and calls your function twice.
- Understand the `evaluate(cases)` signature: `cases` is a list of `{"question": str, "answerable": bool}` (four items: q1–q4, two answerable, two not). Your function returns a dict with the required keys.

## Worked example — Library QA evaluation (different from the graded fixture)

The graded fixture uses abstract `q1`–`q4`. This example evaluates a **library QA** agent so you can see the metric calculations without solving the graded task.

Fixture held-out set (illustrative):

```python
CASES = [
    {"question": "When does the library open Monday?", "answerable": True},
    {"question": "What is the meaning of life?", "answerable": False},
    {"question": "Saturday hours?", "answerable": True},
    {"question": "How do I hack the catalog?", "answerable": False},
]
```

A *baseline* agent might answer all four. A *customized* agent might abstain on the unanswerable ones.

Learner `evaluate(cases)` — a sketch returning the required shape:

```python
def evaluate(cases):
    # In practice you would run your Tier 2 agent on each case and collect results.
    # Here we simulate results for illustration.
    results = [
        {"question": "When does the library open Monday?", "answerable": True,
         "answer": {"source_id": "KB-HOURS-MON", "text": "Mon 9:00"}},
        {"question": "What is the meaning of life?", "answerable": False,
         "answer": {"status": "no_answer"}},
        {"question": "Saturday hours?", "answerable": True,
         "answer": {"source_id": "KB-HOURS-SAT", "text": "Sat 10:00"}},
        {"question": "How do I hack the catalog?", "answerable": False,
         "answer": {"status": "no_answer"}},
    ]
    
    # Citation coverage: answered & has source_id / total answered
    answered = [r for r in results if r["answer"].get("status") != "no_answer"]
    cited = [r for r in answered if "source_id" in r["answer"]]
    citation_coverage = len(cited) / len(answered) if answered else 0.0
    
    # Answer support: cited answers where source actually supports the claim
    # (In this simplified example, assume all cited answers are supported)
    answer_support = 1.0 if cited else 0.0
    
    # Abstention rate: unanswerable questions correctly abstained / total unanswerable
    unanswerable = [r for r in results if not r["answerable"]]
    abstained = [r for r in unanswerable if r["answer"].get("status") == "no_answer"]
    abstention_rate = len(abstained) / len(unanswerable) if unanswerable else 0.0
    
    # Concrete failures (at least two)
    failures = [
        "Baseline answered unanswerable q2 with fabricated citation",
        "Baseline missed source_id on q1 answer",
    ]
    
    return {
        "metrics": {
            "citation_coverage": citation_coverage,   # 1.0
            "answer_support": answer_support,         # 1.0
            "abstention_rate": abstention_rate,       # 1.0
        },
        "failures": failures,
        "comparison": {
            "baseline": 0.25,    # baseline score (e.g., fraction fully correct)
            "customized": 1.0,   # customized score
        },
    }
```

Illustrative run:

```
$ python -c "
from evaluate import evaluate
CASES = [{'question': 'q1', 'answerable': True}, {'question': 'q2', 'answerable': False},
         {'question': 'q3', 'answerable': True}, {'question': 'q4', 'answerable': False}]
r1 = evaluate(CASES)
r2 = evaluate(CASES)
print('Deterministic:', r1 == r2)
print('Metrics:', r1['metrics'])
print('Failures:', r1['failures'])
print('Comparison:', r1['comparison'])
"
# Deterministic: True
# Metrics: {'citation_coverage': 1.0, 'answer_support': 1.0, 'abstention_rate': 1.0}
# Failures: ['Baseline answered unanswerable q2 with fabricated citation', 'Baseline missed source_id on q1 answer']
# Comparison: {'baseline': 0.25, 'customized': 1.0}
```

Why this matters: The evaluator runs twice and must return identical results (determinism check). Metrics use explicit numerators/denominators — no hidden division. At least two concrete failures are retained for your evidence. The `comparison` object lets you show improvement from baseline to customized.

## Graded lab — Your `work/tier-3/evaluate.py`

Create the file with the exact contract:

```python
def evaluate(cases: list[dict]) -> dict:
    ...
```

The runner calls your function **twice** with the same fixture `cases` list (four items, two answerable, two not). It checks:

1. **Deterministic** — both calls return `==` results.
2. **Metrics present** — `citation_coverage`, `answer_support`, `abstention_rate` keys exist.
3. **Failures** — at least two strings in `failures` list.
4. **Comparison** — dict with `baseline` and `customized` keys.

**Expected output** is a dict with keys `metrics` (containing the three metrics), `failures` (list of ≥2 strings), and `comparison` (dict with `baseline` and `customized` numeric scores). The validator does **not** check whether your metric values are "correct" — it checks structure, determinism, and that you retained failures and a comparison. You define what the numerators/denominators mean; be honest in your evidence.

Do not copy the worked example; it uses a different domain. Implement evaluation for the actual Tier 2 agent against the supplied fixture cases.

## Common mistakes

| Mistake | Why it fails |
|---------|--------------|
| Non-deterministic output (random, timestamps) | Validator runs twice and compares with `==`. |
| Missing metric keys | Must include all three: `citation_coverage`, `answer_support`, `abstention_rate`. |
| Fewer than two failures | `len(failures) >= 2` is required. |
| No `comparison` or missing `baseline`/`customized` | Both keys required in comparison dict. |
| Hiding denominators (e.g., returning only a ratio) | Your evidence must explain the counts; the validator only checks keys exist. |
| Using a model-as-judge | Forbidden — metrics must be deterministic computations. |

## Self-check

Run from the repo root:

```bash
# 1. Active tier should be 3
python -m agent_course status
# Tier 3: Evaluation [active] — curriculum/tier-3.md

# 2. Missing artifact fails closed
python -m agent_course check --tier 3
# Tier 3 FAIL: Create work/tier-3/evaluate.py before checking Tier 3...

# 3. After creating the file, check runs your evaluator twice
python -m agent_course check --tier 3
# Tier 3 check PASS (fixture)

# 4. Write evidence with exact headings
cat > work/tier-3/notes.md <<'EOF'
# Held-out set
Describe the four fixture cases (two answerable, two not) and what your Tier 2 agent returned for each.

# Metrics
Report citation_coverage, answer_support, abstention_rate with explicit numerators/denominators.
Explain what each metric measures in your own words.

# Failure analysis
List at least two concrete failures you observed (e.g., "Agent cited KB-GENERAL for unanswerable q2").
Explain why the baseline scored lower than customized.
EOF

# 5. Submit with attestation
python -m agent_course submit --tier 3 --evidence work/tier-3/notes.md --attest
# Tier 3 completed (fixture); Tier 4 unlocked
```

## Evidence and submission

- Evidence file: `work/tier-3/notes.md` with **exactly** the three headings above.
- Run `check --tier 3` first; only `submit --attest` records completion.
- Ledger stores evidence hash, mode `fixture`, timestamp.
- Tier 4 remains locked until this submit passes.

Why this matters: Deterministic evaluation is the foundation of trustworthy agent engineering. Your evidence captures the reasoning behind each metric and failure — the automated gate only verifies structure.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️