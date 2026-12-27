# Moving to Another Machine

1. Record version, profiles, and tools with `brilliant --json doctor`. Keep the wheel or revision and its lockfile.
2. Create a backup with `brilliant --approve export workspace.brl`. Transfer audiovisual projects and referenced documents separately. Do not store the passphrase alongside the archive.
3. Prepare the same version with `uv sync --locked` and run `uv run brilliant --home recovered --approve import workspace.brl`. Use a final private location instead of `recovered` if already known.
4. Set `BRILLIANT_HOME` to the chosen absolute path. Check `doctor`, `projects list`, `skills validate`, and local reports. External paths, including custom tool registrations, may need updating. Configure credentials and sync adapters in clean folders.
5. Keep the source machine intact until results are verified. To switch back, point `--home` to the previous store. Only schema 1 is currently supported.
