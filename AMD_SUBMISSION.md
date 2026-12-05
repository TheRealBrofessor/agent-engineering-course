# AMD Lemonade Developer Challenge submission draft

**Project:** Purkora Agent Engineering Academy
**Repository:** https://github.com/TheRealBrofessor/agent-engineering-course
**Status:** Draft for owner review. The local Tier 0 path is live-verified. The course uses the MIT License. Final publication is pending.

## Project summary

Purkora Agent Engineering Academy teaches agent engineering through sequential, hands-on labs. Learners begin with a local inference preflight, then build a research agent that must ground answers in the sources it actually retrieved and abstain when sources are absent. The challenge configuration connects the preflight to local Lemonade chat and embedding endpoints without API keys. Later exercises cover retrieval, evaluation, customization, multi-step agents, safety checks, and harnesses.

The course requires learners to provide their own exercise evidence. The live demo resolves the model's structured call to a bundled note, returns a 768-dimensional embedding, and shows the progression gate rejecting a skipped tier. The automated tests exercise the local ledger, malformed state, and fabricated citations in validator fixtures.

The two-stage CPU comparison scored 27/30 on the original prompts and 9/10 on the held-out prompts with the optional Qwen3-4B Instruct model on both Lemonade and Ollama. The original 0.6B model remains the lightweight foundation demo.

## Submission materials

- [MIT License](LICENSE) and approved release link (pending).
- [Recorded demo and raw results](benchmarks/evidence/).
- [CPU-only Lemonade and Ollama comparison](BENCHMARK_REPORT.md), including limitations.
- [100-prompt routing evaluation](FOLLOWUP_RESEARCH.md), including the frozen dataset and raw runs.
- [Student routing lab](curriculum/routing-lab.md) and [recorded before/after walkthrough](benchmarks/evidence/routing-lab-demo.typescript).
- [Reproduction instructions](benchmarks/README.md).
