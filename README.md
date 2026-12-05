# Purkora Agent Engineering Academy

Build a research agent that cites its sources, then extend what you learn to retrieval, evaluation, and tool safety. The default setup runs chat and embeddings locally with Lemonade and needs zero API keys. Ollama is available for comparison.

## Get started

You need Python 3.12 or newer and [Lemonade Server](https://lemonade-server.ai/docs/guide/install/) running locally on its default port, 13305. From the repository root, run:

```bash
lemonade pull Qwen3-0.6B-GGUF
lemonade pull nomic-embed-text-v1-GGUF
export AGENT_COURSE_PROVIDER=lemonade
export AGENT_COURSE_CHAT_MODEL=Qwen3-0.6B-GGUF
export AGENT_COURSE_EMBED_MODEL=nomic-embed-text-v1-GGUF

python -m agent_course status
python -m agent_course check --tier 0
```

The setup check verifies a model tool call, an embedding, and a source route. If public search is unavailable, the check labels its bundled source as `offline`. If the model check fails, confirm that Lemonade is running and both model IDs match the downloaded models.

Open [Tier 0](curriculum/tier-0.md) and write your observations in `work/tier-0/notes.md`. When you've reviewed your work, submit it:

```bash
python -m agent_course submit --tier 0 --evidence work/tier-0/notes.md --attest
```

Work through Tier 0 to Tier 7 in order. Later tiers stay locked until you submit the current one. Use `status` to see the active tier. Use `check` for feedback and `submit` to record completion and unlock the next tier. The automated checks verify the exercise requirements. Use your reflection to explain what happened and why. Learner work and progress stay in the gitignored `work/` and `.course/` directories.

## Course

| Tier | What you'll practice |
| --- | --- |
| [0 · Foundations](curriculum/tier-0.md) | Observe a model tool call and distinguish models, tools, memory, and routing. |
| [1 · Research agent](curriculum/tier-1.md) | Write a sourced report and abstain when search returns nothing. |
| [2 · Agentic retrieval](curriculum/tier-2.md) | Decide when to retrieve and ground answers in a local source. |
| [3 · Evaluation](curriculum/tier-3.md) | Measure citation coverage, answer support, and abstention on held-out cases. |
| [4 · Customization](curriculum/tier-4.md) | Compare a baseline with a customized agent and enforce command approvals. |
| [5 · Deep agents](curriculum/tier-5.md) | Trace planning, delegation, and memory within a step and tool budget. |
| [6 · Safety](curriculum/tier-6.md) | Enforce a policy and test allowed, denied, and instruction-injection cases. |
| [7 · Harnesses and skills](curriculum/tier-7.md) | Run a skill in two harnesses and compare context cost. |

Try the optional [routing lab](curriculum/routing-lab.md) after the Tier 0 setup check to practice when an agent should ask for clarification. Tier 1 and the later exercise graders use fixed inputs. Run only learner code you wrote or trust.

## Development and research

Run the automated suite with `python -m unittest discover -s tests -v`.

- [Project status and recorded live checks](PROGRESS.md)
- [CPU routing study, charts, and raw runs](FOLLOWUP_RESEARCH.md)
- [Lemonade and Ollama benchmark report](BENCHMARK_REPORT.md)
- [Security and local execution boundaries](SECURITY.md)
- [MIT license](LICENSE). Model weights use their own licenses.
