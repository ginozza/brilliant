# Enabling Brilliant in Codex for Windows

Look for **[x]** and **Trust Trusted** on each Brilliant hook. Leave trusted entries checked. Version 0.5.0 adds a separate **Stop** entry that may still need review even when **UserPromptSubmit** is trusted. User configuration applies to projects you open with that Codex profile.

## Approving the Hook

1. If you have not installed Brilliant yet, complete the [global installation](global.md#install-or-update) and [semantic model setup](semantic.md).
2. In PowerShell, run `codex`. Inside Codex, type `/hooks`. In the desktop app, you can also open **Settings → Hooks**.
3. Open **UserPromptSubmit**. The entry may be named **Unnamed hook**. Before trusting it, verify these fields:

   | Field | What to check |
   | --- | --- |
   | Source | `User config` in `~\.codex\hooks.json` |
   | Command | Python from `%LOCALAPPDATA%\Brilliant\bridge\Scripts\python.exe` followed by `-I -m brilliant.hook codex` |
   | Mode | `Sync` |

   Windows may shorten folder names like `BRILLIANT` to `BRILLI~1`. If you do not recognize the executable or arguments, inspect the installation before approving.
4. Select the Brilliant entry and accept the trust prompt if pending. Confirm it is enabled with **[x]** and **Trust** shows **Trusted**. Changes save automatically.
5. For automatic reply capture, open **Stop**. Check the same user configuration and Python executable, this time followed by `-I -m brilliant.completion codex`. Review and enable that hook separately. A trusted prompt hook can still record the goal if the completion hook is unavailable.
6. For request-level usage counters on supporting versions, review **PostModelRequest** separately. The expected command ends in `-I -m brilliant.completion codex --event usage`. The prompt hook can still estimate [context savings](../benchmarking/tokens.md) without that event.
7. Open a new conversation at the project root. If the command changes after an update, review it again. [Verify a handoff](../memory/continuity.md#verify-a-handoff) to check what was saved.

## Verifying a Real Run

Pick a project with code and documentation. Try a normal prompt without mentioning Brilliant. For a shopping project, you can adapt this prompt to your codebase:

> Check the purchase total calculation. No tools or edits. Report only the files and review criteria already available in context.

In PowerShell, from the Brilliant repository root, run the following (replace `.` with the quoted path to the tested project if different):

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\verify_clients.py .
```

- Look for `'trust': 'trusted'`, `'enabled': True` and zero errors.
- Match the latest `codex` timestamp to your request. The event log spans all projects. To verify isolation, repeat the test in another folder and compare the paths in both replies.
- Check for `state` equal to `injected`, `semantic` and `skill` set to `True`, and positive `roles` and `references` counts.

The example tests retrieval alone. To check [native delegation](delegation.md), use a task with independent parts that allows tools. A positive `delegation_requested` count indicates that the hook requested delegation. Confirm the launch and the returned findings in Codex before reporting that a subagent completed work.

## Troubleshooting

- **Missing entry**: Check the [global installation](global.md#install-or-update) and reopen Codex with the same profile.
- **Shows `untrusted` or unchecked**: Review trust and enablement separately in `/hooks`.
- **No recent event**: Start a new session and try a concrete task. An MCP query or `recall` works as a fallback without running the hook.
- **Zero references**: Check the root and the [project index](../projects/vector-index.md). In a newly opened folder, wait for indexing to finish and repeat the query with project terms.

## Two-Project Verification Example

In fresh Codex sessions, the example prompt produced these references without calling any tools during the response:

| Test project | Retrieved references |
| --- | --- |
| Orbit | `precios_Orbit.md` and `calculo_Orbit.py` |
| Delta | `precios_Delta.md` and `calculo_Delta.py` |

Each session recorded two references, two roles, and one skill. Codex received paths and line numbers to guide the review; evaluating the calculation still requires reading those files.

## Disabling the Hook

To disable automatic injection, uncheck the Brilliant **UserPromptSubmit** entry in `/hooks`. Disable its **Stop** entry as well to stop automatic reply capture. Global rules and MCP remain available. To keep retrieval but turn off project memory, use the [continuity controls](../memory/continuity.md#privacy-and-retention). See also the [official Codex hooks documentation](https://developers.openai.com/codex/hooks/).
