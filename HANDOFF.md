# Agent Engineering Course — handoff

The complete runnable course is in `/root/agent-engineering-course`. Tier 0→7 remains strictly sequential. Read each lesson, create the named learner artifact under `work/tier-N/`, run the active check, write evidence, and submit with `--attest`. `status` is read-only and never imports learner code. Advanced checks use short-lived, credential-free subprocesses and deterministic fixtures; they are containment, not a hostile-code sandbox. Providers remain optional to the advanced labs and no `.env` or saved credentials are read.

## AMD challenge handoff

Use branch `codex/lemonade-challenge-rc`. Start from the [challenge README](README.md), [benchmark reproduction instructions](benchmarks/README.md), and [AMD submission draft](AMD_SUBMISSION.md). The original baseline was `cb60623` from `feat/complete-course-tiers`.

The live Tier 0 preflight passed with the online route and the recorded offline run passed. The demo resolved the model's call to the bundled note. An owner-authored Tier 1 live exercise remains outside this verification. The public repository requires an approved project license, and the submitted materials should match the approved commit. Access the member form to confirm entry availability and the multiple-entry policy.
