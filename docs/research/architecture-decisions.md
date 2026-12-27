# Research-Based Decisions

Primary sources consulted on December 27, 2026. Recommendations are by Brilliant.

1. **CLI first.** A command-line interface lets tasks repeat across PowerShell, terminal, CI, and WSL with structured output. A web dashboard would add authentication and a local network surface. A GUI client would require per-platform packaging.
2. **Explicit exchange.** Separate [Agent Skills](https://agentskills.io/specification) for procedures and [MCP](https://modelcontextprotocol.io/specification/latest) for tools. Declare only owned files, reject conflicts, and keep snapshots. The trade-off is requiring manual review of existing configurations.
3. **Bounded orchestration.** [Agents SDK](https://openai.github.io/openai-agents-python/) offers handoffs and traces. [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) fits when persistent execution graphs are needed. [Temporal](https://github.com/temporalio/temporal) provides distributed durability. For small sequential personal workflows, local composition with explicit roles and steps was chosen; scale up when concurrent workers, compensations, or distributed retries are needed.
4. **Minimal context.** Store preferences and decisions by scope, and pass only the goal, evidence, uncertainty, and next check. Log local outcomes and avoid private data in traces. [OpenTelemetry](https://opentelemetry.io/docs/) is a candidate if multiple processes need correlation. No default remote exporter.
5. **Production separate from inference.** Keep composition and validation with [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) even without a GPU. Isolate [ComfyUI](https://docs.comfy.org/) and its dependencies from the main workspace. Do not include weights in portable backups.
