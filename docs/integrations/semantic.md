# Semantic Retrieval and Auto-Selection · 0.3.0

Since 0.4.0 there is also a [private per-project index](../projects/vector-index.md) separate from the catalog described here.

Brilliant combines SQLite FTS5 with the quantized [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx) model. SHA-256 checksums of the tokenizer and weights are verified. The local index of 45 384-dimensional vectors represents workflows, their profiles, objectives, vocabulary, and specialists. It does not index code or private files of individual projects. The server shares this catalog across projects and uses only installed built-in profiles. To navigate code, run `focus` from the corresponding directory.

Queries and procedures are encoded with `query:` and `passage:` prefixes, masked mean pooling, and L2 normalization. If the literal BM25 match is within 0.009 of the top cosine similarity, the literal match is kept. When no literal workflow matches, a minimum cosine similarity of 0.82 is required for the vector path. The displayed value is similarity, not a probability of correctness. On an inference failure, lexical search remains active. The `E5 + BM25` line confirms the hybrid path. These are heuristic thresholds; an ambiguous query about purchase intent was classified as budget in one test.

## Configuration and Scope

Hooks pass the beginning of the prompt to local search, capped at 1,200 characters and 192 encoder tokens. The client receives criteria for up to two specialists and steps from a verified skill. For suitable tasks the hook can include `[Brilliant:delegate]` to request [native delegation](delegation.md). The client controls launch and permissions.

The code index stores no prompt text. The separate [continuity store](../memory/continuity.md) retains short filtered goals and available reply excerpts. The client may send retrieved context to its configured model provider. `~/.brilliant/hook-events.jsonl` records the time, client, hook outcome, duration, retrieval metrics and number of requested delegations. Manual hook tests also generate events.

- [Enabling Brilliant in Codex](codex.md). The `UserPromptSubmit` event in `~/.codex/hooks.json` requires personal approval. The global rule requests MCP as a fallback if automatic context is missing.
- [Claude Code](https://code.claude.com/docs/en/hooks) uses `UserPromptSubmit` in `~/.claude/settings.json`. In two temporary directories, context, agent, and skill injection was observed in the real client request to a local test receiver; no provider response was requested.
- [Antigravity](https://antigravity.google/docs/hooks/?tab=ide) uses `PreInvocation` in `~/.gemini/config/hooks.json`. It injects only when `invocationNum` is zero to avoid duplicates. The global rule remains available. Verify with a new IDE session.

## Reproduction and Diagnostics

Complete [global installation](global.md#install-or-update) once. To test the configured bridge from the Brilliant root, run the following in PowerShell.

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\connect.py status
& $py -I scripts\check_bridge.py $py
& $py -I scripts\check_hooks.py
```

After installing an updated catalog, rebuild its index with `& $py -I -m brilliant.semantic`. Add `--download` if the model files are missing from `~/.cache/brilliant/e5`.

The six `check_hooks` tests replay configured events in two folders per client. To verify the apps themselves, start a new conversation in each app and type "My app crashes on startup", then inspect recent events without repeating the test script.

```powershell
Get-Content "$HOME\.brilliant\hook-events.jsonl" -Tail 5
```

Check for the right client, request timestamp, `state` equal to `injected`, and `semantic` equal to `true`. An event does not prove the model followed every criterion. An unrelated query can produce `skip`. To remove hooks, use the backup ID from this update with `scripts/connect.py rollback`, as described in the global guide.

## Activation Verification on Windows

From the Brilliant root, run in PowerShell:

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\verify_clients.py .
```

The diagnostic queries `hooks/list` on the local Codex server in read-only mode. It verifies that the user hook is enabled and trusted. To inspect it, open `/hooks` in Codex CLI or **Settings > Hooks** in the desktop app. Select only the `UserPromptSubmit` entry ending in `-I -m brilliant.hook codex`. The app requires personal review. In Antigravity, sign in and open the project folder.

In a new session of each client with a code project, try "Check for possible regressions in the authentication module". Repeat the diagnostic. The script reports the latest non-test event per client across all projects for Codex, Claude Code and Antigravity. A prior event can remain visible, so check its timestamp.

- For context injection, look for `state` equal to `injected`, `semantic` and `skill` true, and positive `roles` and `references`.
- If `references` is zero, verify the root is recognized and relevant documents exist. The first lookup attempts to prepare the index for 1.5 seconds before continuing in the background. Antigravity accepts a single `workspacePaths` folder when `cwd` is omitted. If multiple folders have no unambiguous root, Brilliant shares no references.
- For delegation, `roles` counts selected specialists and `delegation_requested` counts requests. A zero request count is normal on simple tasks. Only the host can confirm a launch. Inspect its child sessions and their results to verify execution.
