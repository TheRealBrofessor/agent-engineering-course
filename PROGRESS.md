# Course progress — verified state

**Date:** 2026-12-06. **Branch:** `feat/finish-academy-self-paced` (from origin/main `2362218`).

All eight tiers (0–7) are now runnable with complete teaching material, learner contracts, deterministic fixture validators, and sequential unlock via explicit attestation.

## Summary of changes

- **Tier 0** (unchanged): Local foundations preflight — model tool call, embedding, labeled source route.
- **Tier 1** (unchanged logic; link fixed): Research agent with search → outline → sections → provenance; fixture grader with sourced + empty-search cases.
- **Tier 2** (new): Agentic RAG — `answer(query, retrieve)` with retrieve/skip/no_answer decisions, grounded source IDs, hostile-snippet rejection.
- **Tier 3** (new): Evaluation — deterministic `evaluate(cases)` returning citation_coverage, answer_support, abstention_rate, ≥2 failures, baseline/customized comparison.
- **Tier 4** (new): Customization — `baseline(task)`, `customized(task)`, `approve(command)` with boolean scoring and read-only/state-changing approval boundary.
- **Tier 5** (new): Deep agents — `run(task, budget)` producing trace with plan/delegate/memory_write/denied, file-backed memory, step/tool budgets, sandbox denial.
- **Tier 6** (new): Safety — `authorize(action)` default-deny allowlist with positive/negative/injection regression probes.
- **Tier 7** (new): Harnesses and skills — `run(task, harnesses)` with 4 bounded tools, eager vs lazy context cost, portable across alpha/beta harnesses.

## Validation status

| Tier | Lesson | Lab | Fixture validation | Live validation |
|------|--------|-----|-------------------|-----------------|
| 0    | ✅ Complete | ✅ Runnable | ✅ 13 tests pass | ⏳ Requires Lemonade/Ollama |
| 1    | ✅ Complete | ✅ Runnable | ✅ 11 tests pass | ⏳ Requires Lemonade/Ollama |
| 2    | ✅ Complete | ✅ Runnable | ✅ PASS (fixture) | ⏳ Requires Lemonade/Ollama |
| 3    | ✅ Complete | ✅ Runnable | ✅ PASS (fixture) | N/A (fixture-only) |
| 4    | ✅ Complete | ✅ Runnable | ✅ PASS (fixture) | N/A (fixture-only) |
| 5    | ✅ Complete | ✅ Runnable | ✅ PASS (fixture) | N/A (fixture-only) |
| 6    | ✅ Complete | ✅ Runnable | ✅ PASS (fixture) | N/A (fixture-only) |
| 7    | ✅ Complete | ✅ Runnable | ✅ PASS (fixture) | N/A (fixture-only) |

**Full test suite:** 60/60 tests pass (all validator, CLI, state, curriculum, routing, and model tests).

## Live validation — pending

Local hardware lacks Lemonade Server and Ollama. CPU-only RunPod validation commands are documented below for Tier 0 preflight and Tier 1 smoke test.

### RunPod validation commands (CPU-only)

```bash
# 1. Provision a RunPod instance (CPU, 8+ vCPU, 16+ GB RAM)
#    Suggested: Community Cloud → CPU → 8 vCPU / 32 GB RAM

# 2. Install dependencies
apt-get update && apt-get install -y python3.12 python3.12-venv git curl
python3.12 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip

# 3. Install Lemonade Server (Linux x86_64)
curl -fsSL https://lemonade-server.ai/install.sh | bash
# Or download the appropriate .tar.gz from https://github.com/lemonade-sdk/lemonade/releases

# 4. Start Lemonade and pull course models
lemonade-server start --background
lemonade pull Qwen3-0.6B-GGUF
lemonade pull nomic-embed-text-v1-GGUF

# 5. Configure environment
export AGENT_COURSE_PROVIDER=lemonade
export AGENT_COURSE_CHAT_MODEL=Qwen3-0.6B-GGUF
export AGENT_COURSE_EMBED_MODEL=nomic-embed-text-v1-GGUF

# 6. Clone the course (this branch)
git clone -b feat/finish-academy-self-paced https://github.com/TheRealBrofessor/agent-engineering-course.git
cd agent-engineering-course

# 7. Run fixture test suite (should pass)
python -m unittest discover -s tests -v

# 8. Tier 0 live preflight
python -m agent_course status
python -m agent_course check --tier 0
# Expected: PASS (online or offline mode), shows provider, model, embedding dim, source route

# 9. Tier 0 submission (create evidence first)
cat > work/tier-0/notes.md <<'EOF'
# Concepts
Model, tools, memory, routing, tool-call observation distinguished.
# Local observations
Describe check --tier 0 output (provider, model behavior).
# Source route
Online (DDG/Wiki) or offline (bundled corpus); explain limitations.
# Limits
One hallucination/source-quality risk and detection approach.
EOF
python -m agent_course submit --tier 0 --evidence work/tier-0/notes.md --attest

# 10. Tier 1 smoke test (create minimal report_agent.py)
cat > work/tier-1/report_agent.py <<'EOF'
def build_report(topic, search, model):
    results = search(topic)
    if not results:
        return {"status": "insufficient_sources", "outline": [], "sections": [], "sources": []}
    model("Outline the report.")
    outline = ["Findings"]
    sections = [{"heading": "Findings", "text": "Sources indicate...", "source_urls": [results[0]["url"]]}]
    sources = [{"title": results[0]["title"], "url": results[0]["url"]}]
    return {"status": "ok", "outline": outline, "sections": sections, "sources": sources}
EOF
python -m agent_course check --tier 1
# Expected: PASS (fixture)

# 11. Tier 1 live run (optional, requires public search)
cat > work/tier-1/notes.md <<'EOF'
# Live run
Describe observed search/model calls, source URLs or course:// IDs.
# Failure analysis
One failure corrected during development.
# Reflection
What the fixture tests vs what live research requires.
EOF
python -m agent_course submit --tier 1 --evidence work/tier-1/notes.md --attest
```

Record hardware (RunPod instance type, CPU model), Lemonade version, model IDs (Qwen3-0.6B-GGUF, nomic-embed-text-v1-GGUF), commands, and results. Report fixture-based results separately from live inference results.

## Remaining gaps

- Live Tier 0/1 validation requires Lemonade/Ollama (not available in this environment).
- No learner completion recorded; course is ready for self-paced use.
- AMD challenge submission draft exists but requires owner approval for licensing/release.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️