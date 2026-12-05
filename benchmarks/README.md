# Reproduce the CPU comparison

Run each backend separately on the same machine. Use the exact GGUF files from the Lemonade model cache in both runtimes: Unsloth Qwen3-0.6B Q4_0 and Nomic Embed Text v1 Q4_K_S. Use four CPU threads, a 4096-token chat context, and a 2048-token embedding context. Record installed versions and backend logs.

For Lemonade, pull both models and load them with:

```bash
lemonade load Qwen3-0.6B-GGUF --llamacpp cpu --ctx-size 4096 --llamacpp-args '-t 4' --pinned
lemonade load nomic-embed-text-v1-GGUF --llamacpp cpu --ctx-size 2048 --llamacpp-args '-t 4'
python -m benchmarks.run --base-url http://127.0.0.1:13305/v1 \
  --chat-model Qwen3-0.6B-GGUF --embed-model nomic-embed-text-v1-GGUF --output lemonade.jsonl
```

For Ollama, create two Modelfiles containing `FROM /absolute/path/to/model.gguf`, `PARAMETER num_thread 4`, `PARAMETER num_gpu 0`, and `PARAMETER num_ctx 4096` for chat or `PARAMETER num_ctx 2048` for embeddings. Start Ollama with cloud features disabled and use `ollama create purkora-qwen -f Chat.Modelfile` and `ollama create purkora-nomic -f Embed.Modelfile`. Then run:

```bash
python -m benchmarks.run --base-url http://127.0.0.1:11434/v1 \
  --chat-model purkora-qwen --embed-model purkora-nomic --output ollama.jsonl
```

The runner writes every response, HTTP error, score, and client latency. Case 0 is a warm-up and excluded from summary statistics. Cases 1–30 are measured. The final row is a separate embedding probe. A printed string that resembles a tool call does not meet the tool-call criterion. The answer checks use a simple expected-text match and do not measure full factual correctness.

Replay the captured Lemonade demo from this folder with `scriptreplay --timing benchmarks/evidence/lemonade-demo.timing --typescript benchmarks/evidence/lemonade-demo.typescript`.

## Two-stage routing experiment

Add `--routed` to use the schema-constrained course router. It classifies the request before a second, tool-enabled call is available. The second request must produce exactly one structured `lookup_note` call with the same topic. Either stage can fail closed. The 30 prompts are a development set. To run the separate 10-case evaluation, add `--prompts benchmarks/holdout.json` and choose a fresh output file. The exact-match scorer for the routed variant requires the expected answer span verbatim.

The router is a small-model experiment. A schema constrains the response shape, but the model can still choose the wrong route or source span. The benchmark checks structured invocation and does not execute arbitrary tools.

For the tool execution demo, configure the Lemonade environment as in the main README, load both models, and run `python -m benchmarks.demo`. It resolves the structured foundations call against the packaged note, probes the offline fallback, and uses temporary course state to check the Tier 0 and Tier 1 gates. It does not attest or promote a learner.

To repeat the alternate-model comparison, pull Lemonade's `Qwen3-4B-Instruct-2507-GGUF` and import the identical Q4_K_M GGUF into Ollama. Keep the embedding model, CPU parameters, prompts, and scorer fixed. The 4B checkpoint is a separate candidate rather than a replacement for the README's small-model preflight.

For an isolated cold/warm latency probe, start a fresh CPU runtime with the model files cached and no model loaded. Run `python -m benchmarks.runtime_probe --pid PID --base-url URL --model ID`. It includes model loading in the first request, records two warm requests, and samples process-tree RSS. RSS includes shared mappings and can miss short spikes or processes hidden by the execution environment. Check the sample against engine allocations before reporting peak memory.


## Regenerate the figures

Run from the repository root in an environment with Matplotlib available. The learner CLI does not require Matplotlib.

```bash
python -m benchmarks.analyze_followup > /tmp/academy-benchmark-summary.json
python -m benchmarks.plot_followup --summary /tmp/academy-benchmark-summary.json
```

The PNG figures use the recorded per-route scores and end-to-end latency quantiles. The [study](../FOLLOWUP_RESEARCH.md) retains exact values in tables.
