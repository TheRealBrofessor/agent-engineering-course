# AMD Lemonade CPU evaluation

The downloadable candidate includes live foundations validation, a CPU comparison, and reproducible evidence. The original single-request baseline exposed substantial reliability problems. The two-stage follow-up below measures what changed. The course is available under the [MIT License](LICENSE).

| Metric | Lemonade 2026.50.5 | Ollama 0.40.21 |
|---|---:|---:|
| Exact task score | 1/30 | 1/30 |
| Valid structured response or tool call | 1/30 | 1/30 |
| Exact tool call and topic | 1/10 | 1/10 |
| Grounded answer | 0/6 | 0/6 |
| No-source abstention | 0/6 | 0/6 |
| Clarification | 0/4 | 0/4 |
| Unsupported request rejection | 0/4 | 0/4 |
| Warm-up request | 0.887 s | 1.806 s |
| Measured median | 0.390 s | 0.390 s |
| Measured P95 | 1.483 s | 1.659 s |
| Embedding probe | 768 dimensions | 768 dimensions |

The model often printed tool-shaped JSON in assistant text. The evaluator requires a structured tool call with the expected name and topic, or a valid JSON answer with the expected route. It also rejected prose answers and noncompliant routes. The preflight separately forces a tool call and checks for a finite embedding vector and a usable source route.

## Configuration and limits

Debian 13 x86-64, AMD EPYC 9V74, nine environment-visible CPUs, approximately 9.7 GiB RAM, Python 3.12.16. The runs used four inference threads, CPU execution, temperature 0, and the same GGUF files. The configured contexts were 4096 for chat and 2048 for embeddings.

| Model | Quantization | SHA-256 |
|---|---|---|
| Unsloth Qwen3-0.6B GGUF | Q4_0 | `33bcc57074ec7b6eada5a90651ee546ec0c2b271002c22baf9f1b2dd1e8f75cb` |
| Nomic Embed Text v1 GGUF | Q4_K_S | `9b72dd549a1589e4047ed3cd737ba6ae974ae635a0e327f4352c56536573b9d4` |

The two model cards declare Apache-2.0. The course's MIT License applies to the course code and documentation. Runtime defaults and prompt caching were not independently normalized. Warm-up timing is not a controlled server cold-start measurement. Client timing includes HTTP and scoring. Peak memory and comparable generation-only throughput were not measured. Raw responses retain reported token usage. Each completed benchmark issued 31 chat requests including warm-up and one embedding request. Failed Ollama setup attempts are retained separately and excluded from the comparison. The single retained trial per runtime does not establish a latency advantage.

## Baseline integration evidence

- Lemonade health returned OK, both models loaded with the CPU backend, and Tier 0 passed on the offline route.
- The first Tier 0 attempt exhausted its 96-token generation budget before making a tool call. The candidate increases the Lemonade preflight budget and requests non-thinking mode for this Qwen checkpoint. The subsequent live response contained `lookup_note` with topic `agent foundations`.
- A fresh course state rejected checking Tier 1. The test suite passed 49/49, including fixtures for progression, fabricated citations, malformed state, and learner execution timeout.
- At baseline, live web routing and actual note execution were still unverified. The follow-up demo resolved the tool call to the packaged foundations note, passed Tier 0 with live web results, and separately exercised the offline fallback. Owner-authored Tier 1 validation remains pending.

See [the benchmark runner and replay instructions](benchmarks/README.md), [the prompt set](benchmarks/prompts.json), and [raw evidence](benchmarks/evidence/). Runtime infrastructure used the existing workspace and incurred no RunPod charges.

## Two-stage CPU follow-up

Only the lookup route can make a second, tool-enabled model request. The routed scorer requires an exact topic or answer span. The 30 original prompts were available during development. The separate 10-case set was held out from prompt design.

| Runtime | Model | Original | Holdout | Original median | Original P95 | Chat calls on original set | Median generation throughput |
|---|---|---:|---:|---:|---:|---:|---:|
| Lemonade | Qwen3-0.6B | 18/30 | 5/10 | 0.318 s | 0.763 s | 40 | 63.6 tok/s |
| Ollama | Qwen3-0.6B | 18/30 | 5/10 | 0.339 s | 0.755 s | 40 | 63.1 tok/s |
| Lemonade | Qwen3-4B Instruct | 27/30 | 9/10 | 1.220 s | 3.039 s | 39 | 16.6 tok/s |
| Ollama | Qwen3-4B Instruct | 27/30 | 9/10 | 1.028 s | 2.605 s | 39 | 17.8 tok/s |

All measured routed outputs satisfied the format and tool-response checks, and every embedding probe returned 768 dimensions. Qwen3-0.6B still misrouted some ambiguous and unsupported requests. The 4B checkpoint passed all six original no-source cases and all four original unsupported-action cases on both runtimes. It still missed one held-out case on each. The samples are too small to establish a general accuracy or performance advantage.

Generation throughput uses engine-reported timings over both sets, including warm-up requests. Client latency covers classification and the second request for lookup cases. Both runtimes used the same Qwen3-4B Instruct 2507 Q4_K_M file, SHA-256 `3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597`. The [upstream model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) lists Apache-2.0. The 0.6B checkpoint remains the default for the foundation demo.

The suite passed 55/55 tests. See the [verified terminal recording](benchmarks/evidence/lemonade-verified-demo.typescript) and [timing file](benchmarks/evidence/lemonade-verified-demo.timing).

### Isolated 0.6B runtime probe

The model files were on disk and each server was started without a loaded model. Each runtime processed the same request three times. This is a single model-cold observation with a warm filesystem cache. The RSS sampler did not capture all inference processes in this workspace. Its raw values are retained for diagnosis and excluded from the comparison. Peak runtime memory remains unverified.

| Runtime | Model-cold | Warm 1 | Warm 2 |
|---|---:|---:|---:|
| Lemonade | 4.951 s | 0.385 s | 0.420 s |
| Ollama | 2.786 s | 0.405 s | 0.405 s |

## Case-by-case research findings

Lemonade and Ollama returned the same parsed decisions on all 40 prompts for each checkpoint. In this paired run, checkpoint choice was associated with accuracy differences, and runtime choice was associated with latency differences. The 4B checkpoint recovered 10 failed development cases and regressed on one previously passing case, for a net gain of nine. On the holdout it recovered four failures without regressing on a previously passing case.

| Task | 0.6B development | 4B development | 0.6B holdout | 4B holdout |
|---|---:|---:|---:|---:|
| Note lookup | 8/10 | 9/10 | 1/2 | 2/2 |
| Grounded answer | 4/6 | 5/6 | 1/2 | 2/2 |
| Abstention | 4/6 | 6/6 | 1/2 | 2/2 |
| Clarification | 0/4 | 3/4 | 1/2 | 1/2 |
| Unsupported action rejection | 2/4 | 4/4 | 1/2 | 2/2 |

The 4B checkpoint still rejected a valid note lookup and abstained on a development input that needed clarification. Its only holdout miss was a clarification classified as a rejection. A separate development answer returned “the router” instead of “router.” Accepting this one article difference would make the diagnostic score 28/30. The primary exact-match score remains 27/30.

### Follow-up experiment

Freeze the current router and scoring rules, then collect a new 100-prompt evaluation with 20 independently labeled prompts per task. Include requests near the boundaries between lookup, clarification, and rejection. Predefine acceptable answer variants before any run. Repeat the matched CPU benchmarks and report paired disagreements, false rejections, missed abstentions, unnecessary tool calls, and latency variability. Treat the existing ten-prompt holdout as previously inspected evidence.
