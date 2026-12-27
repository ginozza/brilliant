# Architecture

`cli.py` registers `argparse`, resolves the dedicated directory, and serializes commands per store via `FileLock`. Each trusted module registers a `handler` that receives `home` and `approve` and returns serializable data. Loaded modules ship with the package. There is no dynamic Python loading from skills and no execution permissions for models.

`core.py` compiles `catalog.toml` and user JSON profiles. `state.json` holds preferences, indexes, explicit memory, and workflow traces. JSON writes go through a temporary file, `fsync`, and atomic replace. Domain databases use SQLite transactions; there is no distributed transaction between files and SQLite. `events.jsonl` records status, operation, consent, duration, and exception type. Reports live under `projects`. `work.py` selects a project, filters profiles, verifies checksums, retrieves notes, builds a bounded prompt, and passes text between specialists. Model output is never evaluated as code.

`skills.py` handles installation and scanning. `ecosystem` manages tools, services, and client exports. `studio` keeps audiovisual projects in chosen paths. `recovery.py` encrypts the store. To add an extension, create a package with `register(subparsers)`, assign `handler`, and register it in `cli.parser`. Review the consent boundary first and add rejection and recovery tests.
