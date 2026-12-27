# 001 · Local Processing and Consent

The CLI supports scripts, SSH, and headless machines. A web dashboard is deferred until a server is needed. Python 3.11 provides `pathlib` and `tomllib` across all three platforms. `uv` pins the environment, and `pip` can install the wheel. No assumptions are made about `winget`, Homebrew, `mise`, `apt`, `pacman`, or `dnf`. Each extension registers commands via `register(subparsers)` and assigns `handler(args)`. Only distributed package code is loaded.

Profiles and agents are documents. Dependencies are resolved before saving. A lock serializes mutations. State is replaced atomically. Skill resources are kept separate to interoperate with native clients. Backups include encrypted local data. User configuration outside the application stays out of migrations.

For small sequential tasks, a bounded text handoff avoids needing a persistent service. [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) offers persistence for long graphs and [Agents SDK](https://openai.github.io/openai-agents-python/) adds tracing and delegation; both are deferred to preserve model-free operation and avoid implicit telemetry. [Agent Skills](https://agentskills.io/specification) is adopted as the exchange format, along with the consent principle of [MCP](https://modelcontextprotocol.io/specification/2025-03-26). Consulted December 27, 2026.
