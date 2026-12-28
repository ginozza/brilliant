# Brilliant in Every Windows Project

The [installer](#install-or-update) sets up user hooks, MCP and client instructions. See [semantic retrieval](semantic.md) for diagnostics and [native delegation](delegation.md) for the conditions under which the client can launch specialists.

**Before upgrading to 0.5.0**, review [project continuity](../memory/continuity.md). Prompt hooks now save a short filtered goal for recognized projects. A separate completion hook can add an excerpt of the final reply. Use `.brilliant-memory-off` at a project root or start clients with `BRILLIANT_MEMORY=off` to skip continuity.

The user service installs to `%LOCALAPPDATA%\Brilliant\bridge`. It works with the SSD disconnected. It is a separate installation from the source tree; editing one copy does not sync the other. After changing server code, re-run the environment install with clients closed.

## Using in a Project

In Codex, follow the [activation and verification guide](codex.md) to approve the user hook after installing it.

Start a new session in Copilot, Codex, Claude Code or Antigravity. When the hook supplies `[Brilliant:auto]`, the client can use the context directly. Otherwise, the user rules request one short `brilliant_context` query per task. The catalog combines FTS5 and BM25 with E5 when available and returns up to 1,200 characters. The `brilliant_skill` tool retrieves one section at a time. Brilliant verifies shared skill checksums.

Copilot also registers a personal `brilliant` skill and recognizes `/brilliant` through its `userPromptTransformed` hook. The user hook uses Agent Host-compatible PascalCase events for `SessionStart`, `Stop` and `PostToolUse`; `/brilliant` remains camelCase because it is handled by the prompt mutation event. `/brilliant` is not an autocomplete entry in the Copilot harness; the hook intercepts it when it reaches the runtime. Example: `/brilliant review authentication`.

### Agent Host migration

The repository ships the Agent Host-compatible hook implementation, but the migration is executed by the Windows post-install step rather than by repository files or a live VS Code migration. Brilliant cannot move an existing VS Code/Local hook while Agent Host is running, and it cannot modify remote or managed hook sources.

The installer writes this personal hook at `$COPILOT_HOME/hooks/brilliant.json` (normally `~/.copilot/hooks/brilliant.json`):

| Agent Host event | Brilliant command |
| --- | --- |
| `SessionStart` | `brilliant.hook copilot` |
| `userPromptTransformed` | `brilliant.hook copilot` |
| `Stop` | `brilliant.completion copilot` |
| `PostToolUse` | `brilliant.completion copilot --event tool` |

Run it only after the bridge has been synchronized and preferably with Copilot closed:

```powershell
Set-Location D:\brilliant
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\connect.py install --client copilot --approve
& $py -I scripts\connect.py status --client copilot
```

The migration backs up changed personal files before writing them. It refuses to overwrite a customized Brilliant skill or a conflicting hook entry. Open a new Agent Host session and verify the hook from **Copilot → Customizations → Hooks**. The Hooks page and the actual session log are the final acceptance checks: a file on disk does not prove that folder trust, enterprise policy or runtime settings allowed execution.

The migration does not migrate or remove repository hooks, legacy Local-format hooks, Claude plugin hooks, organization-managed hooks or cloud-session hooks. Existing repository instructions and MCP configurations remain separate. Cloud and remote Agent Host environments need their own hook configuration because local user hooks are not copied into the sandbox.

The cross-project catalog includes installed built-in profiles even if they are inactive in the CLI. Profile activation still controls `workflows run`. The catalog MCP server shares only built-in procedures and packaged documentation. Project hooks handle files and continuity separately. The receiving client may include retrieved text in its session with the model provider.

When the hook includes `[Brilliant:delegate]`, the parent client can assign independent work to native subagents if its permissions allow. Check the client trace for an actual launch. The catalog server has no write tools and executes no commands.

The client can run `focus` in the working directory with its usual permissions. The symbol map includes up to eight matches in 1,100 characters. The command can also append E5 references from the [project index](../projects/vector-index.md). Token savings vary by task. See the [benchmarks](../../benchmarks/context-windows.json).

Test from any project root in PowerShell:

```powershell
$b = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\brilliant.exe"
& $b recall "review code and regressions"
& $b focus "auth middleware login"
```

A conversational check is to ask: "Use `brilliant_context` to review this project's tests and tell me which roles you retrieved." Verify that the client shows the actual tool call. If MCP is missing, the rule falls back to `recall`. Project rules and client permissions may limit execution. Security prompts are never disabled.

## Install or Update

Install `uv` and the available clients, then [initialize Brilliant](../installation/README.md) at the default path. The optional bridge and hook checks exercise the `engineering`, `creator-studio`, `automation` and `personal-finance` profiles. Check `uv run brilliant profiles list` and add any missing test profiles with `uv run brilliant profiles install NAME`. For a fresh installation with all profiles, use `uv run brilliant init --level full`.

From the source directory, open a new PowerShell terminal and run the following.

```powershell
$env:UV_PROJECT_ENVIRONMENT = "$env:LOCALAPPDATA\Brilliant\bridge"
uv sync --locked --extra bridge --no-dev --no-editable --python 3.13 --reinstall-package brilliant-personal-os
$py = "$env:UV_PROJECT_ENVIRONMENT\Scripts\python.exe"
& $py -I -m brilliant.semantic --download
& $py -I scripts\check_bridge.py $py
& $py -I scripts\connect.py install --approve
& $py -I scripts\connect.py status
codex mcp get brilliant
claude mcp get brilliant
```

To configure only one client, limit the installation with `--client`:

```powershell
& $py -I scripts\connect.py install --client copilot --approve
& $py -I scripts\connect.py status --client copilot
```

When the installer changes settings, save the final folder name from the printed backup path as your rollback ID. On later runs with verified E5 weights already present, omit `--download` to rebuild the catalog locally. Close that terminal to stop using the alternate environment.

The installer registers a reusable `brilliant-specialist` for each client. It leaves repository settings untouched.

| Client | User rules | Native specialist | MCP registration |
| --- | --- | --- | --- |
| Codex | `~/.codex/AGENTS.md` | `~/.codex/agents/brilliant-specialist.toml` | `~/.codex/config.toml` |
| Claude Code | `~/.claude/rules/brilliant.md` | `~/.claude/agents/brilliant-specialist.md` | `claude mcp add` at user scope |
| Antigravity | `~/.gemini/config/rules/brilliant.md` | `~/.gemini/config/agents/brilliant-specialist.md` | `~/.gemini/config/mcp_config.json` |
| Copilot | `$COPILOT_HOME/copilot-instructions.md` (normally `~/.copilot/copilot-instructions.md`) | `$COPILOT_HOME/agents/brilliant-specialist.agent.md` | `$COPILOT_HOME/mcp-config.json` |

If a different agent definition already occupies one of these paths, review the conflict before retrying. In Antigravity, open MCP Servers and refresh the list. If a trust prompt appears, verify the path matches the local environment.

On December 27, 2026, official documentation was consulted for [Codex](https://developers.openai.com/codex/guides/agents-md/), [MCP in Codex](https://developers.openai.com/codex/mcp/), [Claude Code](https://code.claude.com/docs/en/memory), [Antigravity rules](https://antigravity.google/docs/rules/?tab=ide), and [MCP in Antigravity](https://antigravity.google/docs/mcp/?tab=ide).

## Disable and Restore

Previous backups are saved under `%LOCALAPPDATA%\Brilliant\backups\ID`. They are private and may contain sensitive client configs. Do not publish, sync, or commit them to the repository. To remove only this installation, use its ID from the source directory:

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\connect.py rollback --backup ID --approve
```

Third-party servers are preserved. If rules changed after installation, review the diff before removing the block. Removing the integration settings does not uninstall the Python environment or delete Brilliant data.
