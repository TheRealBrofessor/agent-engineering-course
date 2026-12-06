# Agent Engineering Course — handoff

The complete self-paced, runnable course is in the `feat/finish-academy-self-paced` branch at `2362218` (origin/main). Tier 0→7 remains strictly sequential. Read each lesson, create the named learner artifact under `work/tier-N/`, run the active check, write evidence, and submit with `--attest`. `status` is read-only and never imports learner code. Advanced checks use short-lived, credential-free subprocesses and deterministic fixtures; they are containment, not a hostile-code sandbox. Providers remain optional to the advanced labs and no `.env` or saved credentials are read.

## Self-paced course handoff

**Branch:** `feat/finish-academy-self-paced` (pushes to origin, opens draft PR targeting main).

**Head commit:** `23622187b88ae73b6d36340eb1cc87b4f9dc36b5` (Merge PR #3) + local commits for curriculum completion.

**Key files changed:**
- `agent_course/catalog.py` — all tiers `implemented: true`
- `curriculum/tier-1.md` — fixed link to Tier 2 lab
- `curriculum/tier-2.md` through `tier-7.md` — complete teaching material (learning objective, prerequisites, worked example on different problem, graded lab, common mistakes, self-check, evidence/submission)
- `tests/test_curriculum.py` — added curriculum completeness tests (sections, contracts, links)

**Test suite:** 60/60 tests pass including:
- 6 advanced fixture contract tests (Tiers 2–7)
- 13 Tier 0/1 validator and CLI tests
- 6 curriculum structure tests (sections, links, catalog)
- State, routing, model, and routing-lab tests

**Fixture validation:** All Tiers 2–7 validators pass with reference implementations (see `tests/test_advanced.py::ARTIFACTS`).

## Live validation — requires separate machine

Local environment lacks Lemonade Server and Ollama. RunPod CPU-only commands documented in `PROGRESS.md` for:
- Tier 0 preflight (model tool call + embedding + source route)
- Tier 1 smoke test (fixture + optional live search run)

**Hardware required:** 8+ vCPU, 16+ GB RAM (RunPod Community Cloud CPU suggested).
**Models:** Qwen3-0.6B-GGUF (chat), nomic-embed-text-v1-GGUF (embedding).
**Lemonade version:** Latest stable (2026.50.5+).

Record: instance type, CPU model, Lemonade version, model SHA-256s, commands, and results. Separate fixture results from live inference results.

## AMD Lemonade challenge — status

Original candidate branch: `codex/lemonade-challenge-rc` (merged as PR #3). Baseline was `cb60623` from `feat/complete-course-tiers`. Live CPU validation used Lemonade 2026.50.5 with registered Qwen3/Nomic GGUF checkpoints. Tier 0 passed online and offline routes; Tier 1 remained locked on fresh state. Benchmark evidence in `benchmarks/evidence/`, submission draft in `AMD_SUBMISSION.md`.

This self-paced completion branch **does not** alter the AMD challenge candidate; it finishes the teaching material for all tiers. The challenge candidate remains on `codex/lemonade-challenge-rc` / `origin/main` at `2362218`.

## Next steps for release

1. Run live Tier 0/1 validation on RunPod (or local machine with Lemonade/Ollama).
2. Record results in `PROGRESS.md` (fixture vs live table).
3. Review draft PR, address any feedback.
4. Merge to `main` after owner approval.
5. Tag release; update `README.md` with final status if needed.

Made with ❤️ by Kool Kat Moe D 🐾🏴‍☠️❤️🏴‍☠️