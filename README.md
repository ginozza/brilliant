<div align="center">
  <img src="docs/assets/logo.svg" alt="Brilliant logo" width="96" height="96" />
  <h1>Brilliant</h1>
  <p>Local project search and specialist workflows for Codex, Claude Code and Antigravity.</p>

  <p>
    <a href="CHANGELOG.md"><img src="https://img.shields.io/static/v1?label=version&message=0.4.0&color=09090B&labelColor=27272A&style=flat-square" alt="Version 0.4.0"></a>
    <a href="LICENSE"><img src="https://img.shields.io/static/v1?label=license&message=MIT&color=09090B&labelColor=27272A&style=flat-square" alt="MIT License"></a>
    <a href="pyproject.toml"><img src="https://img.shields.io/static/v1?label=python&message=3.11%2B&color=09090B&labelColor=27272A&style=flat-square" alt="Python 3.11+"></a>
    <img src="https://img.shields.io/static/v1?label=platform&message=Windows%20%7C%20macOS%20%7C%20Linux&color=09090B&labelColor=27272A&style=flat-square" alt="Platforms: Windows, macOS, Linux">
    <a href="docs/decisions/001-local.md"><img src="https://img.shields.io/static/v1?label=architecture&message=local-first&color=09090B&labelColor=27272A&style=flat-square" alt="Local-first architecture"></a>
  </p>
</div>

---

Brilliant finds the code and documents that matter to a task, selects a workflow and gives your coding assistant a short list of references. Each project has its own local index. For work that benefits from a second opinion, the assistant can delegate independent checks to native subagents.

> **Try it** — “Review the whole repository for calculation regressions and verify the test coverage against the contract.”

With the Windows integration enabled, the review workflow can give a code reviewer the implementation and a QA engineer the tests. The parent checks their findings before proposing changes. A simple lookup stays in the current conversation.

| Goal | Start here |
| --- | --- |
| Use the standalone CLI on Windows, macOS or Linux | [Quickstart](#quickstart) |
| Connect your coding assistant on Windows | [Install the integration](docs/integrations/global.md#install-or-update) · [Approve the Codex hook](docs/integrations/codex.md) |
| Understand what runs and what it costs | [Delegation and controls](docs/integrations/delegation.md) · [Benchmarks](docs/benchmarking/README.md) |
| Check privacy and project isolation | [Vector index](docs/projects/vector-index.md) · [Security](SECURITY.md) |

## How it works

1. **Retrieve.** Local CPU embeddings and keyword search match a task to a built-in workflow. Project search returns relevant paths and line ranges from the current root.
2. **Decide.** The hook evaluates scope and independent work. It can request up to two specialists. The host controls tool access and actual launches.
3. **Verify.** Inspect the client transcript for child results. The [diagnostic](docs/integrations/delegation.md#verify-a-real-run) distinguishes a request from a confirmed launch.

Data lives under `~/.brilliant` by default. Search runs locally. Your assistant may send selected context to its configured provider, and child sessions can use additional credits.

## Quickstart

Run from the repository root with [uv](https://docs.astral.sh/uv/getting-started/installation/) on `PATH`. No account is required. The installers set up Python 3.13 and a local virtual environment.

**Windows PowerShell**

```powershell
.\install.ps1 --level full
.\.venv\Scripts\brilliant.exe profiles list
```

**Linux, macOS, and WSL2**

```sh
sh install.sh --level full
.venv/bin/brilliant profiles list
```

Afterward, use the executable above in place of `brilliant`, activate the virtual environment, or prefix commands with `uv run --locked`. A full install includes all built-in profiles. Install external tools separately. Pass `--help` to inspect options for any command, and place global flags (`--approve`, `--json`, `--home`) before the command group.

```sh
brilliant doctor
brilliant projects create workshop --description "Repository review" --profiles engineering research-lab
brilliant memory add "Prioritize migration tests" --scope project:workshop --source "Design decision"
brilliant workflows run explore --project workshop --repo . --brief "Identify tests and entry points"
brilliant --json workflows history
```

The Markdown report includes a symbol map and a workflow guide. The standalone CLI also supports research notes, tasks, COP budgets, automation and video production. See the domain guides below.

## Global Client Integration (Windows)

[Connect Codex, Claude Code, and Antigravity](docs/integrations/global.md) to Brilliant's read-only local MCP server, hooks, and per-project vector index. From the repository, you can test retrieval and symbol navigation directly:

```sh
uv run brilliant recall "review code and regressions"
uv run brilliant focus "bridge retrieval"
```

## Local Inference (Optional)

To generate model responses, see the [inference guide](docs/agents/README.md) and pass `--approve` and `--infer`. On Windows, with the local model downloaded and the `workshop` project created:

```powershell
.\ai.ps1 --approve workflows run review --project workshop --brief "Review the migration contract" --infer
```

On Linux and macOS, use `sh ai.sh` instead of `.\ai.ps1`. Review the [measured benchmarks](docs/benchmarking/README.md) before relying on small-model outputs.

## Documentation

| Area | Guides |
|---|---|
| **Setup & Ops** | [Getting Started](docs/getting-started/README.md) · [Installation & Updates](docs/installation/README.md) · [Troubleshooting](docs/troubleshooting/README.md) · [Backup & Restore](docs/backup-and-restore/README.md) · [Migration](docs/migration/README.md) |
| **Core Concepts** | [Profiles](docs/profiles/README.md) · [Projects](docs/projects/README.md) · [Project Vector Index](docs/projects/vector-index.md) · [Agents & Inference](docs/agents/README.md) · [Skills](docs/skills/README.md) · [Memory](docs/memory/README.md) |
| **Domains & Studio** | [Finance, Business, Research, Tasks & Automation](docs/domains/README.md) · [Creator Studio](docs/studio/README.md) · [Scheduling & Events](docs/automation/README.md) |
| **Ecosystem & Clients** | [Tools](docs/tools/README.md) · [Adapters & Probes](docs/integrations/README.md) · [Global Windows Setup](docs/integrations/global.md) · [Semantic Hooks](docs/integrations/semantic.md) · [Codex Guide](docs/integrations/codex.md) · [Client Matrix](docs/research/compatibility-matrix.md) |
| **Engineering & Trust** | [Architecture](docs/architecture/README.md) · [Security Limits](docs/security/README.md) · [Benchmarks](docs/benchmarking/README.md) · [Ecosystem Research](docs/research/ecosystem-landscape.md) |

## License

Brilliant is distributed under the [MIT License](LICENSE). Third-party tools, model weights, and external skills retain their own licenses.
