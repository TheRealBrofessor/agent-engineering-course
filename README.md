# Agent Engineering Course

Purkora Agent Engineering Academy is a sequential, local-first course for building AI agents. The challenge setup uses Lemonade for local chat inference and embeddings and requires zero API keys. Ollama is an optional comparison runtime.

## Progression

Only the active tier can be checked or submitted; later tiers remain **locked**. The path runs from **Tier 0** through **Tier 7** in order. Completing one tier with a validator, learner-created evidence, and explicit attestation unlocks the next; you cannot skip or replay a tier. The ledger is a local learning workflow, not an anti-tamper/security system. A passing automated gate checks mechanics, not conceptual mastery—review your own work.

| Tier | Focus | Release status |
|---|---|---|
| 0 | Local foundations: model, tools, memory, routing | Runnable preflight and notes gate |
| 1 | Build a sourced research agent | Runnable learner lab and fixture grader |
| 2 | Agentic RAG | Runnable fixture gate |
| 3 | Evaluation | Runnable fixture gate |
| 4 | Customization | Runnable fixture gate |
| 5 | Deep agents | Runnable fixture gate |
| 6 | Safety | Runnable fixture gate |
| 7 | Harnesses and skills | Runnable fixture gate |

Live challenge validation focuses on Tiers 0 and 1. Tiers 2–7 have fixture-gated labs and automated checks.

## Start (Tier 0)

Prerequisites: Python 3.12+ and a chat model with tool calling plus an embedding model exposed by your chosen provider. The preflight checks a real tool call and embedding. Search tries anonymous public websites, then a clearly marked bundled offline note if the websites fail. Public search sends a **static, non-sensitive course topic**, never your private notes. Credentials are supplied through environment variables; the course never reads `.env` files.

Install [Lemonade for your platform](https://lemonade-server.ai/docs/guide/install/), start the server locally, and pull the course models.

```bash
lemonade pull Qwen3-0.6B-GGUF
lemonade pull nomic-embed-text-v1-GGUF
export AGENT_COURSE_PROVIDER=lemonade
export AGENT_COURSE_CHAT_MODEL=Qwen3-0.6B-GGUF
export AGENT_COURSE_EMBED_MODEL=nomic-embed-text-v1-GGUF
```

The Lemonade adapter defaults to `http://127.0.0.1:13305/v1`. Existing provider integrations remain available for other course configurations. The challenge setup uses local models only.

From this folder:

```bash
python -m unittest discover -s tests -v
python -m agent_course status
python -m agent_course check --tier 0
```

Read `curriculum/tier-0.md`. Write your own `work/tier-0/notes.md` with the required headings; `work/` and `.course/` are private gitignored learner state. Then, **only after you verify your answers**:

```bash
python -m agent_course submit --tier 0 --evidence work/tier-0/notes.md --attest
python -m agent_course status
```

Tier 1 unlocks only when that submit passes. Read its lesson when active. `check` never records completion; `submit` reruns validation before it writes a mode-0600 ledger with evidence hash. If a provider is unavailable, verify its endpoint, model IDs, and environment configuration. Offline source fallback does not replace the model requirement.

## Safety and limits

The Tier 1 grader executes **your own** Python file in a short-lived child with a timeout and minimal environment; it is not a hard sandbox against intentionally hostile code. Do not run an untrusted downloaded exercise as your learner file. Public search is best-effort and may fail or be rate limited; the course labels the offline path honestly. The model can still hallucinate; automatic structural checks do not verify every factual sentence. Tiers 2–7 are runnable local labs; no learner tier completion is claimed.

Implementation evidence and a new-session prompt live in `PROGRESS.md` and `HANDOFF.md`. The [design](docs/superpowers/specs/2026-10-25-keyless-tiered-course-design.md) and [plan](docs/superpowers/plans/2026-10-25-keyless-tiered-course.md) explain the current scope.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️

## CPU benchmarks

On a 100-prompt synthetic routing set, Qwen3-0.6B passed 51 cases and Qwen3-4B Instruct passed 90 on both Lemonade and Ollama. Each configuration was run once on the same AMD EPYC CPU. The [full study](FOLLOWUP_RESEARCH.md) includes route-level scores, latency charts, and raw runs.

[![Routing benchmark results by model and runtime.](benchmarks/figures/routing-accuracy.png)](FOLLOWUP_RESEARCH.md)

## Routing practice

The optional [routing lab](curriculum/routing-lab.md) compares two local models, asks you to write a lookup policy, and grades the policy before you retest it live.

## Architecture

The course CLI checks the current tier against a local completion ledger before it runs any validator. Tier 0 checks a local model's structured call to the packaged foundations note, an embedding response, and a labeled source route. Model requests go to the configured inference endpoint. Public source retrieval can use the system's network proxy and falls back to the bundled note. Tier 1 runs the learner's report agent against sourced and no-source fixtures, then checks its declared and observed citations. Explicit attestation and learner evidence are required before the ledger promotes a tier.

The [CPU evaluation](BENCHMARK_REPORT.md) includes the original single-call baseline and a separate experiment that classifies requests before making a tool-enabled call. The experimental router is evaluated independently of course promotion.

## License

The course code and documentation are available under the [MIT License](LICENSE). Model weights are distributed separately under their own licenses.
