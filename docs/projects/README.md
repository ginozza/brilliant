# Workspaces

[Automatic vector search and per-root isolation](vector-index.md)

To add evidence, use the project notebook. For example, `brilliant research --space course cite "Reference 1" "Title" "Own summary"` and then `brilliant workflows run literature --project course --brief "Cross-check evidence" --source 1`. Replace `1` with the returned ID. You can repeat `--source`. Each source includes the first 700 characters, up to four notes, and six relations. Documents are treated as unverified material. The `partial` status indicates context truncation or a response that hit the generation limit.

`brilliant projects create course --type research --description "Literature review" --profiles research-lab productivity` creates documentation and a registry entry. Use `projects inspect course` and `projects status course paused` to inspect and pause. Supported statuses: `active`, `paused`, and `archived`. Assigned profiles must be installed. Explicit selection overrides the template. Each template provides instructions and suggested profiles; it does not generate a full repository.

Data spaces are selected explicitly with `--space` in the domain group. Video, code, and external source files stay in their own folders. Only the symbol map is included with `--repo`. `brilliant workflows map .` shows up to 300 source files, 25 symbols per file, and skips files larger than 250,000 bytes. Python uses AST; other languages scan for textual declarations.
