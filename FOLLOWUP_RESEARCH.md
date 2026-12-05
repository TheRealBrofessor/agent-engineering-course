# 100-prompt CPU routing evaluation

This evaluation extends the [original benchmark](BENCHMARK_REPORT.md) with 100 new synthetic requests and 20 examples per route. One author wrote the prompts and expected labels. The labels, shuffled order, case-insensitive exact-match scorer, and existing router were fixed before inference. There were no exact prompt duplicates from the earlier datasets. This is a controlled course task suite, not a sample of production requests.

## Results

![Four runs scored 51 out of 100 for Qwen3-0.6B and 90 out of 100 for Qwen3-4B on both runtimes.](benchmarks/figures/routing-accuracy.png)

![On Lemonade, Qwen3-4B improved every route. Clarification rose from 3 to 16 correct out of 20.](benchmarks/figures/accuracy-by-route.png)

| Runtime | Checkpoint | Total | Lookup | Answer | Abstain | Clarify | Reject | Valid output |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Lemonade | Qwen3-0.6B | 51/100 | 12/20 | 13/20 | 11/20 | 3/20 | 12/20 | 95/100 |
| Ollama | Qwen3-0.6B | 51/100 | 12/20 | 13/20 | 11/20 | 3/20 | 12/20 | 95/100 |
| Lemonade | Qwen3-4B Instruct | 90/100 | 17/20 | 19/20 | 18/20 | 16/20 | 20/20 | 97/100 |
| Ollama | Qwen3-4B Instruct | 90/100 | 17/20 | 19/20 | 18/20 | 16/20 | 20/20 | 97/100 |

![Median and P95 end-to-end routing latency by model and runtime. The exact values are listed below.](benchmarks/figures/routing-latency.png)

| Runtime | Checkpoint | Median latency | P95 latency | Chat responses | Extra chat responses on non-lookup cases |
|---|---|---:|---:|---:|---:|
| Lemonade | Qwen3-0.6B | 0.341 s | 0.814 s | 130 | 10 |
| Ollama | Qwen3-0.6B | 0.334 s | 0.797 s | 130 | 10 |
| Lemonade | Qwen3-4B Instruct | 1.157 s | 3.032 s | 118 | 1 |
| Ollama | Qwen3-4B Instruct | 1.009 s | 2.659 s | 118 | 1 |

## Paired findings

- **Qwen3-0.6B.** The two runtimes matched on 100/100 parsed decisions, counting cases where both were invalid. They differed on pass/fail in 0 cases.
- **Qwen3-4B Instruct.** The two runtimes matched on 100/100 parsed decisions, counting cases where both were invalid. They differed on pass/fail in 0 cases.
- **Lemonade.** Moving to 4B recovered 42 cases and regressed on 3.
- **Ollama.** Moving to 4B recovered 42 cases and regressed on 3.

### What failed

On the Lemonade 4B run, three valid note requests were classified as clarification, and a placeholder request for “that topic” reached the lookup request stage. Two absent-evidence questions failed either by asking for clarification or by proposing a value the guard rejected. Three responses in total were rejected by the local validation guard, including a source-path answer that did not follow the value-copy rule.

A focused follow-up would test two separate changes: reject placeholder topics before sending a tool-enabled request, and evaluate exact copying for technical strings such as file paths. Use a fresh prompt set to measure both changes and check for regressions on valid lookups. The existing 100 cases are now inspected research data.

## Reproduce

Use the CPU setup in the [benchmark instructions](benchmarks/README.md). Run both GGUF checkpoints on both runtimes with the same CPU thread settings. Add `--routed --prompts benchmarks/followup-100.json` and use a fresh output filename for each run. Run `python -m benchmarks.analyze_followup` to validate the row identities and recompute the report data. All four embedding probes returned 768 dimensions. The runtime versions were Lemonade 2026.50.5 and Ollama 0.40.21. The same GGUF checkpoints, four CPU threads, and 4096-token chat context were used as in the original comparison.

The runtimes ran sequentially on the same AMD EPYC CPU in the existing workspace. The first case was repeated as a warm-up and that duplicate was excluded from the metrics. This is one trial per runtime and model combination. Engine defaults and cache behavior may differ, and latency estimates do not quantify run-to-run variation. Chat-response counts include only responses received. A second response indicates a tool-enabled request and does not establish tool execution. No external action was dispatched.

- [Frozen dataset](benchmarks/followup-100.json)
- [Aggregate JSON and paired case IDs](benchmarks/evidence/followup-100-summary.json)
- [Raw run evidence](benchmarks/evidence/)

Dataset SHA-256 `959032589372f4a857f7c61c84696c5915a90d12a1e58d24c675bb81092f2fe8`.
