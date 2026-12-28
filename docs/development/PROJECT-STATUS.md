# Brilliant · Acceptance Status

## 0.6.0 · Context budgets

Use the [project-level check](../benchmarking/tokens.md#verify-a-client) to compare the context prepared for each prompt before and after compaction. Keep host usage coverage and task quality separate from the local estimate.

## 0.5.0 · Project continuity

Check [goal capture, reply capture and recall](../memory/continuity.md#verify-a-handoff) separately. A prompt event alone cannot establish that a provider completed the turn, that the receiving assistant used the handoff or that any reported changes exist on disk.

## 0.4.0 · Per-Project Indexes

The local watcher was verified on Windows with two same-named roots. Activation depends on hooks, `focus` or `index watch`. See [guide and limits](../projects/vector-index.md).

After hook approval, [Codex](../integrations/codex.md#two-project-verification-example) and Antigravity each returned the correct file references in two separate projects on Windows. This check covered context injection. [Native delegation](../integrations/delegation.md) requires separate confirmation in the client trace.

## 0.3.0 · Windows

[Semantic retrieval status and tests](../integrations/semantic.md). At this release, MCP from Codex and automatic context injection from Claude Code were verified in two directories. Codex trust approval and native Antigravity tests were pending at that time. The following sections are historical.

Version 0.2.0 adopts the MIT license and adds the [global query server](../integrations/global.md). On Windows, 74 tests were verified with 83% coverage, stdio MCP startup in an unrelated directory, role selection, single-section reading, and rejection of external paths. Dependency audit with the `bridge` extra found no known vulnerabilities. Configuration of all three clients was verified while preserving existing servers. Codex reports `enabled` and Claude Code reports `Connected` at user scope. Visual loading in Antigravity and automatic tool selection in independent sessions remain to be confirmed. Instructions do not force subagent execution.

## 0.1.0 History

Local snapshot from December 27, 2026. Usable private delivery on Windows. Full production acceptance remains open. No Git remote or public release.

## Implemented and Verified

- Core and CLI (`brilliant` and `pai`). Private data, profile selection, dependency and conflict resolution, manifest extension, scoped and project memory, versioned notes, code maps, selected evidence with citations, traces, and encrypted restore.
- Ten profiles, 40 specialists, ten built-in skills, and 45 workflows. All 45 generate guides in tests. AI workflows deliver text proposals. Two specialists completed `review` with real GGUF inference via `ai.ps1`. Guides are not equivalent to having performed the professional work of each discipline.
- Remote `obsidian-markdown` skill pinned to revision and checksum. Download, install, validation, and removal tested in isolation. External dependencies require explicit installation. File export and rollback across seven clients and generic format.
- Real videos from FFmpeg, Remotion, MoviePy, Manim, Windows speech, and PNG sequence ingestion. Personal finance in COP and HTML report, business model, pipeline, research notebook, PDF, bibliography, tasks, ICS export, rules, and events. Crossref queries and HTTPS page fetch tested. Local Chromium and local webhook receiver verified.
- Windows PowerShell: repeated full install, custom selection, profile update, removal, wheel install and removal on Python 3.11, core execution on 3.13, inference on 3.12, and encrypted migration between directories. Fixed Windows extension detection on Python 3.11.
- Latest local suite with optional engines enabled: 65 tests passed with no skips, 83% line coverage. Ruff E9, F, I. `pip-audit` found no known vulnerabilities in locked runtime dependencies; `npm audit` had no warnings in studio. These do not cover system programs, weights, optional packages, or external audits. Rejection of sensitive operations, redirected paths, permissions, tampered data, conflicts, and interruptions was tested.
- [Two-model comparison](../benchmarking/README.md) with 36 inferences. Neither token savings nor higher accuracy was demonstrated.

## In Progress and Known Limits

- Pending verification on Linux, macOS, WSL2, Docker, and Dev Containers. The CI matrix is written and has not been run on GitHub. No binary signing or release publishing.
- Partial [adapter compatibility](../research/compatibility-matrix.md). Files are generated and validated locally; how authenticated clients load them remains to be verified. No universal permission control, hooks, or direct execution across all seven providers. MCP is configured via files. Ollama and local chat completions were not tested live.
- Pending Blender CLI, Whisper, ComfyUI, remote generation APIs, and real n8n and Activepieces accounts. Motion Canvas delivers image sequences; there is no built-in editor, voice cloning, or automatic publishing. Calendar integration uses ICS without two-way sync. Periodic rules require an external scheduler.
- Rework, maintainability, and monetary costs were not measured. Migration between two physical OS machines has not been tested. The active store requires OS-level protection. Backups are capped at 128 MiB uncompressed. There are no distributed transactions between SQLite and the filesystem, no sandbox for approved scripts, and no built-in credentials vault.
- Internal model download remains to be tested from an empty cache. Direct download, checksum, loading of the same file, tamper detection, and cache reuse were verified. Launching a temporary server binary was blocked by local policy; a compiled library without a server was used instead.

## Next Checks

1. Run the CI matrix and container on available hosts, restoring a test backup and validating external paths.
2. In each authorized client, test an isolated export, query an instruction, verify actual permissions, and roll back. Record version and results.
3. Test ComfyUI with a reviewed graph, authorized assets, and cost limits. Repeat calendar and webhook tests with test accounts.
4. Expand evaluation with human-reviewed professional tasks before recommending a model or automating more actions.

See [installation](../installation/README.md), [security](../security/README.md), and [log](implementation-log.md).
