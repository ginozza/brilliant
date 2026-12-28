# Changelog

## 0.6.0

- Limit the context Brilliant adds to prompts in Codex, Claude Code and Antigravity. Adjust the budget per client process.
- Compare estimated counts before and after compaction with [project and client reports](docs/benchmarking/tokens.md). Client usage counters, when available, cover only the events those clients report.
- Review [local statistics and retention controls](docs/benchmarking/tokens.md#privacy-and-retention) when updating the bridge.

## 0.5.0

- Resume a task in another connected client from the same project directory. The prompt hook records the goal before the assistant replies. Completion hooks can add the latest outcome when the client supplies one.
- Search [project handoffs](docs/memory/continuity.md) by topic, inspect local activity, save a short checkpoint or clear project history with approval.
- **Privacy change.** The Windows integration now retains filtered excerpts locally. Review the [storage controls](docs/memory/continuity.md#privacy-and-retention) before upgrading. In Codex, review the new `Stop` hook separately.

## 0.4.0 · 2026-12-27

Separate per-root E5 indexes, change detection and exclusions, local references in hooks, and index search/status commands.

## 0.3.0 · 2026-12-27

Local `multilingual-e5-small` index, hybrid retrieval, skill verification, and specialist injection via global hooks.

## 0.2.0 · 2026-12-27

Adopted MIT for first-party code and workflows. Added local query server, reversible global integration, and compact per-task symbol map.

## 0.1.0 · 2026-12-27

Initial private Brilliant release. CLI with ten profiles, projects, memory, adapters, studio, data modules, and encrypted backups. Schema 1 local state. Check the compatibility matrix before using external integrations.
