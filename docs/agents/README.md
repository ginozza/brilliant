# Specialists and Inference

For automatic delegation in Copilot, Codex, Claude Code or Antigravity, see [native subagents](../integrations/delegation.md). The CLI workflows below run separately. You can use client delegation without downloading a local generation model.

## Local Account-Free Path

The reference model is [Qwen2.5 0.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) (Q4_K_M quantization). Run `uv run brilliant models status` to check the local copy. On another machine, after initializing, run `uv run brilliant --approve models fetch` to download 491,400,032 bytes and verify its SHA-256 checksum. It is stored under `~/.cache/brilliant`, separate from data backups. To remove it, delete only the file reported by `models status`. You can replace it with a trusted file via `BRILLIANT_GGUF`.

From the repository, run `.\ai.ps1 --approve workflows run review --project workshop --brief "Review contract" --infer` in PowerShell, or `sh ai.sh --approve workflows run review --project workshop --brief "Review contract" --infer` on Unix. The launchers use `uv`, Python 3.12, the editable project, and `llama-cpp-python` 0.3.16 in a separate environment. First-time setup may require a C++ compiler, CMake, and several minutes. On Windows, Visual Studio Build Tools were used. The model is small and makes errors even on simple arithmetic. Use deterministic commands for numbers and review all responses. The launcher sets `BRILLIANT_MODEL=gguf` only for that invocation. A registered agent with its own `model` uses that explicit value.

## Other Models

Use `brilliant agents list` and `brilliant agents inspect software-architect`. To extend the catalog, run `brilliant agents register tutor examples/agent.json`. The agent inherits restrictions and procedures from its profile. You can specify `model` in the JSON. Remove it with `brilliant --approve agents remove tutor`.

With Ollama running and a local model installed, replace `NAME` with the identifier from `ollama list`:

```sh
brilliant --approve integrations test ollama
brilliant config set model NAME
brilliant --approve agents ask software-architect --project workshop --brief "Review the migration contract" --infer
brilliant --approve workflows run review --project workshop --brief "Review this migration proposal" --infer
```

This uses [Ollama generate](https://docs.ollama.com/api/generate) on `127.0.0.1` port `11434`. Check whether the chosen model forwards requests to the cloud. For a local OpenAI-compatible chat completions server on `127.0.0.1` port `18081`, run `brilliant config set model llama:NAME`. For in-process inference with `llama-cpp-python` and local GGUF weights, run `brilliant config set model gguf`, set `BRILLIANT_GGUF` to the model path, and follow the [benchmarking guide](../benchmarking/README.md). Weights and native dependencies are optional.

Without `--infer`, a workflow guide is generated. With inference, responses are saved in the local report. The next specialist receives the last 1,800 characters of the previous response. The tools list on an agent is descriptive; it receives no terminal, private files, publishing permissions, or access to the financial ledger. Client adapters are independent of this inference path.
