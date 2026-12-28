<div align="center">
  <img src="docs/assets/logo.svg" alt="Brilliant logo" width="96" height="96" />
  <h1>Brilliant</h1>
  <p>Local project search and specialist workflows for Copilot, Codex, Claude Code and Antigravity.</p>

  <p>
    <a href="CHANGELOG.md"><img src="https://img.shields.io/static/v1?label=version&message=0.6.0&color=09090B&labelColor=27272A&style=flat-square" alt="Version 0.6.0"></a>
    <a href="LICENSE"><img src="https://img.shields.io/static/v1?label=license&message=MIT&color=09090B&labelColor=27272A&style=flat-square" alt="MIT License"></a>
    <a href="pyproject.toml"><img src="https://img.shields.io/static/v1?label=python&message=3.11%2B&color=09090B&labelColor=27272A&style=flat-square" alt="Python 3.11+"></a>
    <img src="https://img.shields.io/static/v1?label=platform&message=Windows%20%7C%20macOS%20%7C%20Linux&color=09090B&labelColor=27272A&style=flat-square" alt="Platforms: Windows, macOS, Linux">
    <a href="docs/decisions/001-local.md"><img src="https://img.shields.io/static/v1?label=architecture&message=local-first&color=09090B&labelColor=27272A&style=flat-square" alt="Local-first architecture"></a>
  </p>
</div>

---

**Switch assistants without looking up a chat ID.** If you hit a usage limit in Claude Code, open the same project folder in Codex or Antigravity and type **Continue** or **Continúa**. With the [Windows integration](docs/integrations/global.md#install-or-update) active, Brilliant can recover the last goal even if the first assistant never finished its reply.

Working on several tasks? Try **Resume the checkout rounding fix** to search the project's saved turns. Brilliant searches local records created after setup. It does not scan old chat transcripts. [See what gets saved and how to turn it off](docs/memory/continuity.md).

**See how much context Brilliant removes.** Run `brilliant tokens today` in your project to compare the original and compacted context for Copilot, Codex, Claude Code and Antigravity. [Token reports](docs/benchmarking/tokens.md) separate estimated context savings from usage reported by the client.

Each project also has its own code and document index. For a repository review, the assistant can give a code reviewer the implementation and a QA engineer the tests. The parent checks their findings before proposing changes.

| Goal | Start here |
| --- | --- |
| Use the standalone CLI on Windows, macOS or Linux | [Quickstart](#quickstart) |
| Connect your coding assistant on Windows | [Install the integration](docs/integrations/global.md#install-or-update) · [Approve the Codex hook](docs/integrations/codex.md) |
| Resume work or troubleshoot missing context | [Project continuity](docs/memory/continuity.md) · [Verify a handoff](docs/memory/continuity.md#verify-a-handoff) |
| Control context size and inspect usage | [Token budgets and reports](docs/benchmarking/tokens.md) · [Delegation](docs/integrations/delegation.md) · [Benchmarks](docs/benchmarking/README.md) |
| Check privacy and project isolation | [Vector index](docs/projects/vector-index.md) · [Security](SECURITY.md) |

## How it works

1. **Retrieve.** Local CPU embeddings and keyword search match a task to a built-in workflow. Project search returns relevant paths and line ranges from the current root.
2. **Decide.** The hook evaluates scope and independent work. It can request up to two specialists. The host controls tool access and actual launches.
3. **Verify.** Inspect the client transcript for child results. The [diagnostic](docs/integrations/delegation.md#verify-a-real-run) distinguishes a request from a confirmed launch.

Search runs locally. Project continuity stores filtered goal and reply excerpts under `~/.brilliant/continuity`. Your assistant may send recovered context to its configured provider. Child sessions can use additional credits.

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

[Connect Copilot, Codex, Claude Code, and Antigravity](docs/integrations/global.md) to Brilliant's read-only local MCP server, hooks, and per-project vector index. From the repository, you can test retrieval and symbol navigation directly:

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
| **Core Concepts** | [Profiles](docs/profiles/README.md) · [Projects](docs/projects/README.md) · [Project Vector Index](docs/projects/vector-index.md) · [Agents & Inference](docs/agents/README.md) · [Skills](docs/skills/README.md) · [17 UI skills](docs/skills/README.md#emil-kowalskis-ui-skills) · [Memory](docs/memory/README.md) · [Project Continuity](docs/memory/continuity.md) |
| **Domains & Studio** | [Finance, Business, Research, Tasks & Automation](docs/domains/README.md) · [Creator Studio](docs/studio/README.md) · [Scheduling & Events](docs/automation/README.md) |
| **Ecosystem & Clients** | [Tools](docs/tools/README.md) · [Adapters & Probes](docs/integrations/README.md) · [Global Windows Setup](docs/integrations/global.md) · [Semantic Hooks](docs/integrations/semantic.md) · [Delegation](docs/integrations/delegation.md) · [Codex Guide](docs/integrations/codex.md) · [Client Matrix](docs/research/compatibility-matrix.md) |
| **Engineering & Trust** | [Architecture](docs/architecture/README.md) · [Security Limits](docs/security/README.md) · [Benchmarks](docs/benchmarking/README.md) · [Ecosystem Research](docs/research/ecosystem-landscape.md) |

## License

Brilliant is distributed under the [MIT License](LICENSE). Third-party tools, model weights, and external skills retain their own licenses.
