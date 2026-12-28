# Automatic subagent delegation

[Install the Windows integration](global.md#install-or-update) and start a new session. In Codex, [approve the user hook](codex.md). The installer registers one reusable native agent named `brilliant-specialist` for each client. Each invocation receives a separate role, objective, skill steps and scoped question. This keeps the complete catalog out of the client's startup instructions.

| Client | Personal agent file | Parent action |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/subagents/) | `~/.codex/agents/brilliant-specialist.toml` | `spawn_agent` |
| [Claude Code](https://code.claude.com/docs/en/sub-agents) | `~/.claude/agents/brilliant-specialist.md` | `Agent` |
| [Antigravity](https://antigravity.google/docs/subagents/) | `~/.gemini/config/agents/brilliant-specialist.md` | `invoke_subagent` |
| [Copilot](https://code.visualstudio.com/docs/agents/run/subagents) | `~/.copilot/agents/brilliant-specialist.agent.md` | subagent delegation |

## How the decision works

The hook first resolves a single project root and retrieves a built-in workflow. It considers the user's request, never the text of indexed files, when deciding whether to request a child. The English and Spanish rules in [delegation.py](../../brilliant/delegation.py) count distinct task categories and look for broad scope. The available catalog roles cap the number of assignments.

| Request | Expected request count with two available roles |
| --- | --- |
| Explain this function. | 0 |
| Implement a checkout change and test it. | 1 |
| Review the whole repository for regressions and verify tests. | 2 |
| Review the whole repository without subagents. | 0 |

The parent receives `[Brilliant:delegate]` only when the decision is positive. It assigns independent read-only questions, keeps edits local to the parent, waits for evidence and verifies results. A `[Brilliant:child]` marker and supported child metadata suppress recursion. The parent may skip redundant work or continue alone when policy, permissions, plan limits or client capabilities prevent delegation. A failed or missing hook leaves the usual MCP fallback available.

Children use the client's provider and can consume additional tokens or credits. The Codex read-only instruction is behavioral and inherits parent permissions. Claude Code restricts the agent to Read, Grep and Glob. Antigravity lists read_file only. Review the effective host permissions before using sensitive projects.

## Verify a real run

Open a test repository containing an implementation, a contract and a test. Ask the third question above. Look for separate child sessions and returned findings in the host. In Codex CLI JSON output, check for completed `spawn_agent` calls with distinct receiver IDs. Check Claude's Agent calls or Antigravity's subagent cards in their respective transcripts.

From the Brilliant checkout, run these PowerShell commands.

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts/verify_clients.py .
& $py -I scripts/check_hooks.py
```

The first command reports hook trust for the supplied directory and the latest real event per client across all projects. Match the timestamp. The second replays synthetic inputs against the installed hooks. A positive `delegation_requested` counts planned assignments. Only the host transcript can confirm actual launches and completions.

## Controls

- Include “without subagents” or “sin delegar” to keep a request in the parent.
- Set `$env:BRILLIANT_DELEGATION = "off"` before starting the client to suppress Brilliant delegation requests while keeping search. Remove the variable and restart to restore them.
- A `.brilliant-off` marker disables project indexing and project-based requests for that root. The shared catalog remains available.
- To undo an installation, use the [backup and rollback commands](global.md#disable-and-restore). The installer refuses to overwrite a different agent definition or a modified managed block.
