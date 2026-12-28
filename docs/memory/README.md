# Memory

Use [project continuity](continuity.md) to pick up recent work across Copilot, Codex, Claude Code and Antigravity. Use the explicit notes below for decisions you want to keep beyond the handoff retention window. Clearing one store leaves the other intact.

## Explicit notes

```sh
brilliant memory add "Use SI units" --scope project:workshop --source "Team agreement"
brilliant memory search units --scope project:workshop
brilliant memory edit ID "Use SI units in tables" --version 1 --source "Review" --scope project:workshop
brilliant --approve memory delete ID --scope project:workshop
```

Replace `ID` and `version` with the fields from `memory list` or `search`. Stale versions are rejected. The default scope is `global`. `professional`, `external`, `profile:ID`, and `project:ID` are also supported. Only the top five project notes by lexical match enter the workflow automatically, up to 600 characters per note. Other scopes are queried explicitly. Notes are never inferred from conversations. Backups and earlier reports may retain previously deleted text. Secret detection is heuristic: never enter keys, account numbers, cards, or private transactions.
