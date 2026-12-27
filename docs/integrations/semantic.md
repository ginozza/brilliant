# Semantic Retrieval and Auto-Selection · 0.3.0

Since 0.4.0 there is also a [private per-project index](../projects/vector-index.md) separate from the catalog described here.

Brilliant combines SQLite FTS5 with the quantized [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx) model. SHA-256 checksums of the tokenizer and weights are verified. The local index of 45 384-dimensional vectors represents workflows, their profiles, objectives, vocabulary, and specialists. It does not index code or private files of individual projects. The server shares this catalog across projects and uses only installed built-in profiles. To navigate code, run `focus` from the corresponding directory.

Queries and procedures are encoded with `query:` and `passage:` prefixes, masked mean pooling, and L2 normalization. If the literal BM25 match is within 0.009 of the top cosine similarity, the literal match is kept. When no literal workflow matches, a minimum cosine similarity of 0.82 is required for the vector path. The displayed value is similarity, not a probability of correctness. On an inference failure, lexical search remains active. The `E5 + BM25` line confirms the hybrid path. These are heuristic thresholds; an ambiguous query about purchase intent was classified as budget in one test.

## Configuration and Scope

Hooks pass the beginning of the prompt to local search, capped at 1,200 characters and 192 encoder tokens. Criteria for up to two agents and steps from the verified skill are retrieved. The client receives them as context and decides how to apply them. No autonomous subagent processes are spawned. Prompt text is not stored in the index. The client may send the retrieved context to its configured model provider. `~/.brilliant/hook-events.jsonl` logs timestamp, client, state, milliseconds, and semantic usage. Manual hook tests also generate events.

- [Enabling Brilliant in Codex](codex.md). The `UserPromptSubmit` event in `~/.codex/hooks.json` requires personal approval. The global rule requests MCP as a fallback if automatic context is missing.
- [Claude Code](https://code.claude.com/docs/en/hooks) uses `UserPromptSubmit` in `~/.claude/settings.json`. In two temporary directories, context, agent, and skill injection was observed in the real client request to a local test receiver; no provider response was requested.
- [Antigravity](https://antigravity.google/docs/hooks/?tab=ide) uses `PreInvocation` in `~/.gemini/config/hooks.json`. It injects only when `invocationNum` is zero to avoid duplicates. The global rule remains available. Verify with a new IDE session.

## Reproduction and Diagnostics

On a new installation, follow the [global integration guide](global.md). After preparing the bridge environment and before testing it, run in PowerShell:

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I -m brilliant.semantic --download
& $py -I scripts\connect.py install --approve
& $py -I scripts\connect.py status
& $py -I scripts\check_bridge.py $py
& $py -I scripts\check_hooks.py
```

Rebuild the index after updating the catalog. Without `--download`, it uses local weights only. Files are stored in `~/.cache/brilliant/e5` and can be rebuilt on another machine. The six `check_hooks` tests replay configured events in two folders per client; they do not prove the UI invokes them. To verify end-to-end, start a new conversation in each app and type "My app crashes on startup", then inspect recent events without re-running the test:

```powershell
Get-Content "$HOME\.brilliant\hook-events.jsonl" -Tail 5
```

Check for the right client, request timestamp, `state` equal to `injected`, and `semantic` equal to `true`. An event does not prove the model followed every criterion. An unrelated query can produce `skip`. To remove hooks, use the backup ID from this update with `scripts/connect.py rollback`, as described in the global guide.

## Activation Verification on Windows

From the Brilliant root, run in PowerShell:

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\verify_clients.py . D:\brilliant
```

The diagnostic queries `hooks/list` on the local Codex server in read-only mode. It verifies that the user hook is enabled and trusted. To inspect it, open `/hooks` in Codex CLI or **Settings > Hooks** in the desktop app. Select only the `UserPromptSubmit` entry ending in `-I -m brilliant.hook codex`. The app requires personal review. In Antigravity, sign in and open the project folder.

In a new session of each client with a code project, test a normal request such as "Check for possible regressions in the authentication module". Re-run the diagnostic. The log counts only new events without the test flag. Check the timestamp, `state` equal to `injected`, `semantic` and `skill` true, and positive `roles` and `references`. If `references` is zero, verify the root is recognized and relevant documents exist. The first lookup attempts to prepare the index for 1.5 seconds before continuing in the background. Antigravity accepts a single `workspacePaths` folder if `cwd` is omitted; if multiple folders have no unambiguous root, no references are shared. The event confirms what was delivered to the client, not model behavior or subagent creation.
