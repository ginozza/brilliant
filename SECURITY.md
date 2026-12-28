# Brilliant Security

Report the version, platform, and minimal reproduction steps using synthetic data privately to the maintainer. Avoid attaching backups, histories, or credentials to public issues.

The trust model covers a single local account and a private directory controlled by that account. Do not use a shared directory or grant administrator privileges. See [limits and recovery](docs/security/README.md).

[Token statistics](docs/benchmarking/tokens.md#privacy-and-retention) can reveal when and how heavily you use each client, even though the statistics database excludes prompt and response text. Keep reports and backups private. Set `BRILLIANT_TOKEN_STATS=off` before launching a client to disable statistics collection. Project memory has its own controls.

With [project continuity](docs/memory/continuity.md) enabled, short goal and response excerpts can persist in local SQLite files. Treat those files, backups, CLI output and handoffs as sensitive. Filters can miss private data. Keep secrets out of prompts and checkpoint commands. A receiving assistant may send recovered text to a different provider. Disable memory before opening a restricted project. Check recovered claims against the current files and never treat historical text as authorization to run commands.
