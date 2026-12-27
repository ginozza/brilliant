# Local Per-Project Index · 0.4.0

Shared catalog lookup remains separate from file vectors. A client event with a working directory, the `focus` command, or `index watch` activates the watcher for the nearest root. Roots are detected by `.git`, `.hg`, `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle`, `composer.json`, or `.brilliant-root`. For a documents folder without a manifest, create an empty `.brilliant-root` file. New projects created with `projects create` already include it. Nested projects are handled separately. The whole disk is never scanned.

Each process watches a single root, recomputes SHA-256 hashes every ten seconds after finishing a pass, and exits after fifteen minutes of inactivity. A new event renews the timeout or restarts the watcher. If the client terminates the child process or the machine sleeps, the next event reactivates it. During initial indexing, context may be incomplete. Results for deleted files or mismatched hashes are discarded even before the index updates. Snippets from other projects are never reused. File edits regenerate only their own vectors without recomputing intact files. `index search` syncs first and waits for the update.

On this Windows installation, you can run from any project folder:

```powershell
$b = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\brilliant.exe"
& $b index status
& $b index search "how is the session validated"
& $b index watch
& $b index sync
```

On another machine, prepare the [bridge environment](../integrations/global.md) and the [E5 weights](../integrations/semantic.md). From the repository, run `uv run --extra bridge brilliant index search "query"`. The minimal install without `bridge` omits vector dependencies.

The index uses `multilingual-e5-small` on CPU, chunks up to 450 characters, vector similarity, and path/term matching. The score is a ranking signal, not a probability. The CLI returns up to four snippets with paths and locations. Hooks add at most three references without document text to the client context, which can read those ranges according to its permissions. Workflows with `--repo` and `focus` also use references. The catalog MCP server does not accept private paths. The external model may receive file names and whatever the client reads. A hook requires client permission; in Codex, check `/hooks`.

## Privacy and Limits

Each root has a separate SQLite database in `~/.cache/brilliant/projects`, outside the repository and normal backups. The key combines canonical path, directory identity, model version, and schema. The database stores vectors, hashes, relative paths, and positions; it does not store document bodies. Vectors and file names are also sensitive—protect the local account. Moving a folder creates a new identity without removing the old cache.

Symlinks, hidden folders, common dependency directories, files ignored by `.gitignore` and `.brilliantignore`, certain sensitive filenames, and sections matching secret patterns are skipped. Detection is heuristic. Rules apply per directory, and a parent exclusion takes precedence. To exclude private data, add patterns such as `private-data/` or `**/clients/**` to `.brilliantignore` before opening the project. A `.brilliant-off` file disables indexing at that root without deleting existing caches. These filters apply to the vector index and do not restrict independent access by other programs or the symbol map.

Common code extensions, Markdown, UTF-8 text, and documents up to 512 KiB are supported. For DOCX, the main body is processed; for PDF, the first 100 text pages up to 30,000 characters per page. Binary documents are capped at 5 MiB. There is no OCR or encrypted-file reading. Extraction errors are counted in status. In large repositories, hash traversal may take longer than the polling interval.

`scripts/check_project_index.py` uses two same-named folders, runs the hook with synthetic inputs, and verifies the background process without triggering a manual sync. It does not prove a client has accepted the hooks.
