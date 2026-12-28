# Token budgets and reports

Brilliant measures the context its prompt hook prepares for Copilot, Codex, Claude Code and Antigravity. For each event, it counts the original and compacted versions of the **same context** locally. No second model request is needed for the comparison.

## Check a project

[Update the Windows bridge](../integrations/global.md#install-or-update) and open a fresh client session in a [recognized project](../projects/vector-index.md). Run the following in PowerShell from that project.

```powershell
$b = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\brilliant.exe"
& $b tokens today
& $b tokens report --days 7 --client codex
& $b tokens report --root "C:\work\shop" --client claude
& $b --json tokens report --all-projects --client antigravity
```

`today` uses UTC. `report` accepts 1–90 UTC days including today and defaults to 30 days. The default scope is one project. Use `--all-projects` deliberately when comparing activity across your account.

## Read the numbers

| Field | Meaning |
| --- | --- |
| `events` | Recorded context comparisons |
| `before` | Estimated tokens in the original Brilliant context |
| `after` | Estimated tokens in the compacted context |
| `saved` | Difference between the two counts |
| `saved_pct` | Savings as a percentage of the original count |
| `by_client` | Breakdown by host |
| `estimators` | Separate totals for each counting method |
| `reported_usage` | Available host counters and sample counts by client and scope |

For example, shrinking a 500-token context to 350 removes 150 tokens, or 30% of **Brilliant's contribution**. The denominator excludes the rest of the conversation. For several events, divide total savings by the total before count. If that count is zero, there is no sample to evaluate.

The `e5` method reuses the local tokenizer loaded during retrieval. Otherwise `bytes4` divides the UTF-8 byte count by four and rounds up. Both can differ from a provider's tokenizer. For consistent comparisons, check which method produced each total.

The hook cannot determine the full cost of a task from the context it supplies. A longer response, extra tool calls, a cache miss or a second agent can increase overall usage. To evaluate quality, repeat representative tasks on the same revision and model. Compare test results, errors and follow-up work alongside token counts.

## Client-reported usage

When a host provides usage metadata, keep those counters separate from context savings. Missing measurements mean coverage is unknown. Adding the local context estimate to provider input can double-count the same text.

| Client | Coverage when available |
| --- | --- |
| Codex | [Review the separate hook](../integrations/codex.md#approving-the-hook). `PostModelRequest` can supply request-level token counters on supporting clients. |
| Copilot | Context estimates only. The transformed user prompt and slash command wrapper are excluded. |
| Claude Code | A completed foreground `Agent` tool call can include the subagent's last request. Earlier requests and the parent conversation fall outside that sample. |
| Antigravity | `PostInvocation` may omit usage metadata. Local compaction estimates still work. |

The normalized input count includes cache reads. Treat `cached_tokens` as a subset of `input_tokens`. When all identifying fields are available, Brilliant hashes them to prevent duplicate usage samples. Without those identifiers a replay could be counted twice.

Consult the provider's own usage records for quota or billing decisions.

## Tune the budget

Compaction removes retrieval scores, source labels and generic tool suggestions. It prioritizes control instructions and handoffs, then fits skill guidance, specialist criteria and file references into the remaining space. This budget applies to Brilliant's added context only. Your own prompt stays intact.

Set these environment variables **before launching** the client. Already running desktop apps may need a full restart from the configured environment.

| Variable | Effect |
| --- | --- |
| `BRILLIANT_TOKEN_BUDGET` | Context budget per injection, default 400. Choose 256–1200. |
| `BRILLIANT_OPTIMIZE=off` | Disable context compaction. |
| `BRILLIANT_TOKEN_STATS=off` | Disable token statistics independently of compaction. |

For example, run `$env:BRILLIANT_TOKEN_BUDGET = "320"` in PowerShell and launch `codex` in that terminal. If the assistant needs repeated searches for omitted information, raise the budget. Use `Remove-Item Env:BRILLIANT_TOKEN_BUDGET` and restart the client to restore the default.

## Verify a client

1. Record the current count with `tokens today` for the project.
2. Ask a connected client to review a specific module and its tests. Check that it identifies relevant files and follows the requested constraints.
3. Repeat the report. Look for a new event for that client. An unchanged token count per injection is valid when the context already fits.
4. If no event appears, check the project root, statistics setting, [hook registration and trust](../integrations/semantic.md) and the UTC date. A standalone MCP lookup does not exercise the prompt hook.

## Privacy and retention

Brilliant stores local SQLite statistics in `~/.brilliant/tokens/metrics.sqlite` using a hashed project identity. Statistics exclude message bodies. Database access prunes samples outside the last 90 UTC days. For a single project, check the target directory and run the following from that root.

```powershell
& $b --approve tokens clear
```

Clearing token statistics leaves [continuity records](../memory/continuity.md), diagnostic logs, backups and client histories intact.

## Reproduce the offline comparison

From the repository root, run the following command.

```powershell
uv run --locked --extra bridge python benchmarks/token_savings.py
```

The benchmark runs three prompts through each client adapter with synthetic search results and isolated memory. It checks that compression retains the selected skill, a file reference and, when applicable, the delegation directive and handoff detail.

A local 0.6.0 run with E5 and a 400-token budget reduced twelve context injections from 4,357 estimated tokens to 2,761 (36.63%). The estimates were 36.67% for Copilot, 36.61% for Codex, 36.71% for Claude Code and 36.54% for Antigravity. Results depend on routing and the available estimator. This fixture measures only Brilliant context. It makes no model requests and cannot predict subscription usage.
