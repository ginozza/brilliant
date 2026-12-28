# Pick up a project in another assistant

Open the **same project folder** in another connected client and type **Continue** or **Continúa**. Brilliant retrieves the latest saved goal and any available progress for that root. You can close the original client. You do not need its chat ID.

This works for turns captured after [installing or updating the Windows integration](../integrations/global.md#install-or-update). The standalone CLI installation alone does not install hooks. Review both [Codex hook entries](../integrations/codex.md) and start new client sessions after setup.

## Choose the right task

| Situation | What to type in the new client |
| --- | --- |
| Your provider stopped responding mid-task | `Continue` or `Continúa` |
| You want to pick up what another client was doing | `Work on what Claude was doing in this project` |
| You switched from checkout work to a documentation task earlier | `Resume checkout rounding` |
| You want a fresh answer without carrying over the last task | Ask the new question directly |

Plain `Continue` selects the newest saved turn without searching the full history. Natural-language handoff requests naming `codex`, `claude`, or `antigravity` (for example, *"trabaja en lo último que estaba haciendo Claude para este proyecto"*) target the latest saved turn from that client. A topic after `Resume` or `Retoma` triggers a search through the project's saved goals, actions, and progress. Keyword matching works without a model. Local E5 embeddings can find wording that differs from the original request. The first topical search can take longer while Brilliant builds the local vector cache.

Use a distinctive file or feature name when several threads share a folder. If the topic has no match, Brilliant skips the handoff. Two folders with the same name, separate clones and nested project roots have separate histories. See [project discovery](../projects/vector-index.md).

## What survives a quota limit

1. **Goal (`UserPromptSubmit` / `PreInvocation`)**: saved before the provider responds.
2. **Incremental actions (`PostToolUse`)**: mutating file edits and shell commands are appended as compact breadcrumbs (up to the last 8 actions, 500 characters) right after each tool finishes, before the next model call that could hit a quota limit.
3. **Incremental model notes (`PostInvocation` on Antigravity)**: when the host exposes model output text, it is saved incrementally without waiting for `Stop`.
4. **Working tree state on interrupted turns**: if a turn has no final reply (`completed=0`), `Continue` / `Resume` also attaches a compact `git status -sb` summary of modified file paths alongside `actions` and `interrupted: true`.

| Source | Goal | Incremental progress | Final reply |
| --- | --- | --- | --- |
| Codex | `UserPromptSubmit` | `PostToolUse` (`actions`) | `Stop` (`last_assistant_message`) |
| Claude Code | `UserPromptSubmit` | `PostToolUse` (`actions`) | `Stop` (`last_assistant_message`) |
| Antigravity | First `PreInvocation` | `PostToolUse` (`actions`) + `PostInvocation` (when text is exposed) | `Stop` (lacks `lastAssistantMessage`; `ERROR` is logged as `interrupted`) |

The global rules ask the parent assistant to save a short checkpoint when permitted. That depends on the client having time and permission to run a command. Brilliant does not read chat archives, hidden reasoning or terminal history to reconstruct lost steps. Work from before the upgrade can be seeded with a checkpoint.

## Inspect and save from PowerShell

Use the bridge executable from the project root. The following commands print local data. Keep the output private.

```powershell
$b = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\brilliant.exe"
& $b continuity status
& $b continuity latest
& $b continuity search "checkout rounding"
& $b continuity save "Fixed decimal rounding in totals.py. Unit checks passed. Next, test refunds."
```

Use `--root "C:\work\shop"` after the action to target a different project. Use [explicit notes](README.md) for longer-lived decisions.

| Command | What to check |
| --- | --- |
| `status` | Whether memory is enabled, the retained count, the latest UTC timestamp and totals by client. Counts cover the current retention window. |
| `latest` | The source, goal, last note and capture flag. A resumed task can carry an earlier note even before its new reply arrives. |
| `search` | Up to three distinct matching records. A chat request to resume by topic uses the best match. |
| `save` | A new checkpoint with source `manual`. Include enough of the goal for the next client to understand it. |

## Verify a handoff

1. Open a disposable project in one client. Ask it to review a distinctive example, such as “Check the Zephyr cart rounding rule and list two edge cases.”
2. Run `continuity latest` in the same root. Confirm that the goal mentions Zephyr. If your host supplied a final reply, check that progress is present too.
3. Open a fresh session in a different connected client at that root. Type `Continue` without repeating the example. Verify the client recovers the right task.
4. Open a separate empty project with its own `.brilliant-root` file. The same request should not retrieve the Zephyr task.

For troubleshooting, compare event times with the request. The two logs cover all clients and projects. A successful prompt hook alone does not establish that a reply was saved.

```powershell
Get-Content "$HOME\.brilliant\hook-events.jsonl" -Tail 5
Get-Content "$HOME\.brilliant\completion-events.jsonl" -Tail 5
```

For a prompt event, `resumed` shows whether the hook found a handoff. On a hit, `memory_source` identifies the previous client or a manual checkpoint and `prior_reply` indicates whether a reply was captured on that turn. Compare `memory_ms` (local lookup and storage) with `ms` (full hook time). The `memory_chars` field counts characters of the recovered JSON. It does not measure billable tokens.

For completion events, `saved` confirms storage and `empty` means the payload lacked usable assistant text. An empty event is expected on Antigravity. A `skipped` event can indicate a child session or missing session information. For `error`, confirm that the bridge is current and the local store is writable. If both logs are quiet, check the [installation and hook trust](../integrations/global.md) and confirm the client opened one recognized project root.

## Privacy and retention

- Each root has a local SQLite store under `~/.brilliant/continuity`. Session identifiers are hashed when available. The store retains up to 100 turns per project and prunes records older than 30 days on access. An inactive directory may retain records until the next access.
- Goals are limited to 400 characters and progress to 600. Filtering can omit fenced code and reject sensitive-looking messages. Excerpts may still contain sensitive text. Treat the database as private local data. Keep secrets out of prompts and commands, which may also enter shell history. Your receiving client may send the handoff to its model provider.
- Recovered text is historical evidence. Verify claims against current files. Previous instructions never grant fresh permission to change data or contact an external service.
- Create an empty `.brilliant-memory-off` file at the root to disable continuity for that project. To disable it for a client process, set `$env:BRILLIANT_MEMORY = "off"` before launching the client. Restart the client after changing its environment.
- To clear the current project's records, verify the root with `continuity status` and run `& $b --approve continuity clear`. This leaves the code index, explicit notes, backups and the host's own chats intact. Disabling capture alone does not erase previously saved data.
