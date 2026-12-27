<div align="center">
  <img src="docs/assets/logo.svg" alt="Brilliant logo" width="96" height="96" />
  <h1>Brilliant</h1>
  <p>Local-first workspace for specialist workflows, project indexing, personal operations, and media production.</p>

  <p>
    <a href="CHANGELOG.md"><img src="https://img.shields.io/static/v1?label=version&message=0.4.0&color=09090B&labelColor=27272A&style=flat-square" alt="Version 0.4.0"></a>
    <a href="LICENSE"><img src="https://img.shields.io/static/v1?label=license&message=MIT&color=09090B&labelColor=27272A&style=flat-square" alt="MIT License"></a>
    <a href="pyproject.toml"><img src="https://img.shields.io/static/v1?label=python&message=3.11%2B&color=09090B&labelColor=27272A&style=flat-square" alt="Python 3.11+"></a>
    <img src="https://img.shields.io/static/v1?label=platform&message=Windows%20%7C%20macOS%20%7C%20Linux&color=09090B&labelColor=27272A&style=flat-square" alt="Platforms: Windows, macOS, Linux">
    <a href="docs/decisions/001-local.md"><img src="https://img.shields.io/static/v1?label=architecture&message=local-first&color=09090B&labelColor=27272A&style=flat-square" alt="Local-first architecture"></a>
  </p>
</div>

---

Brilliant gives you a private, single-user command-line workspace for Windows, macOS, and Linux (`brilliant` or `pai`). From one terminal you can combine specialist profiles, organize projects, index codebases locally with CPU embeddings, manage personal finances in COP, track research and tasks, automate workflows, and render video. Data is stored by default in `~/.brilliant`.

- [Per-project automatic code & document indexing](docs/projects/vector-index.md)
- [Hybrid semantic retrieval & hooks across Codex, Claude Code, and Antigravity](docs/integrations/semantic.md)
- [Enabling & verifying Brilliant in Codex on Windows](docs/integrations/codex.md) · recognizing `Unnamed hook` in `/hooks` and verifying per-project RAG
- [Project status & verification](docs/development/PROJECT-STATUS.md) · [Security model](SECURITY.md) · [Design decisions](docs/decisions/001-local.md)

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

Afterward, use the executable above in place of `brilliant`, activate the virtual environment, or prefix commands with `uv run --locked`. A full install includes all built-in profiles; external tools are installed separately. Pass `--help` to inspect options for any command, and place global flags (`--approve`, `--json`, `--home`) before the command group.

```sh
brilliant doctor
brilliant projects create workshop --description "Repository review" --profiles engineering research-lab
brilliant memory add "Prioritize migration tests" --scope project:workshop --source "Design decision"
brilliant workflows run explore --project workshop --repo . --brief "Identify tests and entry points"
brilliant --json workflows history
```

The generated Markdown report contains a symbol map and a structured workflow guide. Data and render tools work without an LLM. Specialists never execute system commands.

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
