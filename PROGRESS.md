# Course progress — verified state

**Date:** 2026-10-30. **Branch:** `feat/user-configurable-models`.

Tier 0 and Tier 1 behavior is preserved. Tiers 2–7 now ship provider-neutral, stdlib-first learner contracts, deterministic fixture validators, bounded child runners, and evidence headings. Validators never read `.env`, persist credentials, or run during `status`; only the active tier can run. Learner artifacts remain under gitignored `work/` and every promotion still requires explicit `--attest`.

The full suite is the source of truth for the current count. No learner completion is recorded by development.

## AMD Lemonade challenge candidate

The candidate starts from the complete-course-tiers branch at `cb60623`. Live CPU validation uses Lemonade 2026.50.5 and the registered Qwen3 and Nomic GGUF checkpoints. The two-stage evaluation preserves the original baseline and adds the Qwen3-4B Instruct checkpoint as an optional comparison. Tier 0 passed with the online and offline source routes. The verified demo resolves the structured call against the bundled foundations note. Tier 1 remained locked on fresh state. No learner evidence or attestation was created. Automated tests exercise Tier 1's validator and progression mechanics.

See [benchmark evidence](benchmarks/evidence/) and the [AMD draft](AMD_SUBMISSION.md). Project licensing and release publication require owner approval.
