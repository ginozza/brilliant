# Reproducible Evaluation

To measure the context added by your connected clients, use [token budgets and reports](tokens.md). The experiments below are historical measurements from specific local models and datasets.

On December 27, 2026, 36 inferences were run on Windows on an Intel i5-12450HX CPU with Python 3.12, locally compiled `llama-cpp-python` 0.3.16, four threads, temperature 0, seed 42, 4096 context, and a 32-token response limit ([questions and checker](../../benchmarks/run.py)). The six public synthetic questions cover engineering, sales conversion, hypothetical budgeting, frame counts, source reading, and calendar scheduling. The full response after stripping outer whitespace must equal the expected number.

Each task is repeated without instructions, with a shared verification rule, and with that rule plus the profile's objective and workflow. This is a prompt comparison on the same engine; it does not run full specialist chains. One call is made per answer. The first case includes model load, and later variants may benefit from caching. Other machine load was not controlled. Each row aggregates six cases.

| Model and variant | Exact | Input tokens | Output tokens | Seconds |
|---|---:|---:|---:|---:|
| SmolLM2 base | 0/6 | 232 | 166 | 3.3958 |
| SmolLM2 rule | 0/6 | 274 | 190 | 1.9180 |
| SmolLM2 profile | 0/6 | 767 | 160 | 2.7083 |
| Qwen base | 4/6 | 225 | 8 | 2.8821 |
| Qwen rule | 4/6 | 267 | 11 | 2.2893 |
| Qwen profile | 4/6 | 650 | 9 | 4.9972 |

Profiles increased input tokens without improving exact match. Qwen failed frame-count and scheduling in all three variants. SmolLM2 added explanations or miscalculated; some outputs hit the token limit. No professional quality or savings are inferred. No baseline pass was lost in Qwen's profile variant; for SmolLM2 that rate cannot be computed. Power cost, maintainability, human edits, and rework were not measured. Code test coverage is tracked separately.

[SmolLM2 responses](../../benchmarks/windows.json) · [Qwen responses](../../benchmarks/qwen-windows.json). Weight sources: [SmolLM2 135M Instruct Q4_K_M](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF) and [Qwen2.5 0.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF). Respective SHA-256 checksums: `2e8040ceae7815abe0dcb3540b9995eaa1fa0d2ca9e797d0a635ae4433c68c2d` and `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`.

From the repository root, run:

```sh
uv run brilliant --approve models fetch
uv run --no-project --python 3.12 --with . --with llama-cpp-python==0.3.16 python benchmarks/run.py --model gguf --approve --out results.json
```

This looks for Qwen weights in the cache. For another trusted GGUF file, set `BRILLIANT_GGUF`. The output file must be new. For a local Ollama model, run `uv run python benchmarks/run.py --model NAME --approve --out another-test.json`. No personal data is required.

## Retrieved Context Size in 0.2.0

[Measurements](../../benchmarks/context-windows.json) via [the script](../../benchmarks/context.py) and the installed Qwen tokenizer: the review query produced 136 tokens versus 2,623 for the full source catalog; symbol lookup produced 32 tokens versus 1,002 for the package JSON map. These are selection tasks with partial results. Global instructions, tool definitions, user input/output, cache, and additional calls are excluded. Total client consumption was not measured, nor is it assumed that clients previously loaded the entire catalog.
