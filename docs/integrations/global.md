# Brilliant in Every Windows Project

See [semantic retrieval](semantic.md) first. Since 0.3.0, global rules fall back to MCP if the hook does not provide context. The installer also configures global hooks.

The user service installs to `%LOCALAPPDATA%\Brilliant\bridge`. It works with the SSD disconnected. It is a separate installation from the source tree; editing one copy does not sync the other. After changing server code, re-run the environment install with clients closed.

## Using in a Project

In Codex, follow the [activation and verification guide](codex.md) to approve the user hook after installing it.

Start a new session in Codex, Claude Code, or Antigravity. Global rules request a short `brilliant_context` query per task. The query runs FTS5 and BM25 over installed profile workflows, specialists, and packaged guides, returning a procedure of up to 1,200 characters. The `brilliant_skill` tool delivers a single section when more instructions are needed. Checksums of shared skills are verified.

The cross-project catalog includes installed built-in profiles even if they are not active in the CLI. Profile activation still controls `workflows run`. The server shares only the built-in catalog and packaged documentation. It never exposes projects, personal notes, custom profiles, other local skills, financial records, or arbitrary files. Queries are not saved to a persistent index or sent to an API by Brilliant. The client may include queries and results in its own session with the model provider.

The client applies the specialist instructions. Subagents are not spawned merely by selecting a role. The server has no write tools and executes no commands. To navigate code, the client can invoke `focus` in the working directory with its usual permissions. The map is partial, limited to 8 matches and 1,100 characters. It is neither vector search nor a guaranteed token saving. See the [benchmarks](../../benchmarks/context-windows.json).

Test from any project root in PowerShell:

```powershell
$b = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\brilliant.exe"
& $b recall "review code and regressions"
& $b focus "auth middleware login"
```

A conversational check is to ask: "Use `brilliant_context` to review this project's tests and tell me which roles you retrieved." Verify that the client shows the actual tool call. If MCP is missing, the rule falls back to `recall`. Project rules and client permissions may limit execution. Security prompts are never disabled.

## Install or Update

From the source directory, after initializing Brilliant at the default path with clients and `uv` available, run in a new terminal:

```powershell
$env:UV_PROJECT_ENVIRONMENT = "$env:LOCALAPPDATA\Brilliant\bridge"
uv sync --locked --extra bridge --no-dev --no-editable --python 3.13 --reinstall-package brilliant-personal-os
$py = "$env:UV_PROJECT_ENVIRONMENT\Scripts\python.exe"
& $py -I scripts\check_bridge.py $py
& $py -I scripts\connect.py install --approve
& $py -I scripts\connect.py status
codex mcp get brilliant
claude mcp get brilliant
```

Close that terminal to stop using the alternate environment. Rules live in `~/.codex/AGENTS.md`, `~/.claude/rules/brilliant.md`, and `~/.gemini/config/rules/brilliant.md`. Servers are registered in `~/.codex/config.toml`, via `claude mcp add` at `user` scope, and in `~/.gemini/config/mcp_config.json`. In Antigravity, open MCP Servers and refresh the list. If a trust prompt appears, verify the path matches the local environment. No per-repository configs were installed.

On December 27, 2026, official documentation was consulted for [Codex](https://developers.openai.com/codex/guides/agents-md/), [MCP in Codex](https://developers.openai.com/codex/mcp/), [Claude Code](https://code.claude.com/docs/en/memory), [Antigravity rules](https://antigravity.google/docs/rules/?tab=ide), and [MCP in Antigravity](https://antigravity.google/docs/mcp/?tab=ide).

## Disable and Restore

Previous backups are saved under `%LOCALAPPDATA%\Brilliant\backups\ID`. They are private and may contain sensitive client configs. Do not publish, sync, or commit them to the repository. To remove only this installation, use its ID from the source directory:

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\connect.py rollback --backup ID --approve
```

Third-party servers are preserved. If rules changed after installation, review the diff before removing the block. Removing the integration settings does not uninstall the Python environment or delete Brilliant data.
