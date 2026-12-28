# Exporting and Checking Integrations

For Copilot, Codex, Claude Code and Antigravity on Windows, start with [global installation](global.md#install-or-update). Then check [Codex hook approval](codex.md), [semantic retrieval](semantic.md) and [native delegation](delegation.md). The project exports below are optional.

For Copilot Agent Host, the personal hook migration runs in the post-install step. See [the Agent Host migration section](global.md#agent-host-migration) for event names, scope and live-session verification.

## Single-Provider Project

Use a new directory. Before starting, install the `engineering` profile. Active profiles contribute instructions. Explicitly include each skill you want to export.

```sh
mkdir lab
brilliant adapters list
brilliant adapters plan codex lab --skill engineering
brilliant --approve adapters sync codex lab --skill engineering
brilliant adapters validate codex lab --skill engineering
brilliant --approve adapters rollback codex lab
```

Review the entire plan before approving. Each `sync` replaces the previous selection, including any resources you omit. Up to ten snapshots are kept per target and provider. Unrelated files or files edited after sync block the change. On a conflict, export to another folder and merge manually. After an abrupt interruption, inspect partial files before retrying. Rollback does not remove empty directories. Snapshots are tied to absolute paths via a hash. On a different path, export again into a clean tree.

Add `--mcp` to `plan`, `sync`, and `validate` to include the remote OpenAI documentation server; verify before transmitting queries. On Claude only, `--hook` configures a fixed session notice and denies `Bash`, `Write`, `Edit`, and `WebFetch`. Skill exports verify checksums, reject executable files, and restrict resources to text. Prompt-injection protection is not guaranteed. The external client controls effective permissions. See the [compatibility matrix](../research/compatibility-matrix.md).

## Availability Probes

```sh
brilliant integrations list
brilliant --approve integrations test ollama
brilliant --approve integrations connect ollama
brilliant --approve integrations disconnect ollama
```

Use an already-running local service or replace `ollama` with another name from the table. `test` sends a GET request to the fixed endpoint shown in `list`. `connect` records the name if the response matches the contract. `disconnect` removes the local record without revoking tokens. For automation, check `connected` in the JSON output. `enabled` indicates prior registration, and `ready` only checks whether the required environment variable exists. These probes are independent of client authentication and other modules' workflows.

| Name | Preparation |
|---|---|
| github | Inject `GITHUB_TOKEN` from a secrets manager. Use a personal token with minimal access to query `/user`. |
| openai | Inject `OPENAI_API_KEY` with model read permission for `/v1/models`. |
| n8n | Start a trusted local instance on `5678`. Inject `N8N_API_KEY` with workflow read access. Check who controls the port before sending the key over local HTTP. |
| ollama | Serve the API on loopback `11434`. Checks tags without downloading models. |
| comfyui | Start the local server on `8188`. Checks stats without queuing jobs. |

Do not enter secrets in arguments, memory, or project files. Probes do not follow redirects and ignore environment proxies. Without direct network access or with incompatible services, an offline diagnostic is reported.
