# Managing Tools

From an initialized workspace, check local detection and the package-manager plan:

```sh
brilliant tools list
brilliant tools doctor
brilliant tools inspect ruff
brilliant --approve tools install ruff
brilliant --approve tools update ruff
brilliant --approve tools doctor
brilliant --approve tools remove ruff
```

Without approval, `doctor` checks executables on `PATH`. With approval, it runs version checks for known tools. It does not test `.cmd`/`.bat` scripts or custom executables. Verify that you trust the binaries and their environment first. Do not confuse CLI presence with service access.

Package-manager changes affect the system or account even if the program already existed. Inspect the command first. Ruff uses `uv tool` with a pinned version, and `update` reinstalls that version. FFprobe shares a package with FFmpeg; removing one can remove both. WinGet, Homebrew, and `apt-get` may request additional permissions. If a step fails, run the displayed command directly with the package manager. After installing, open a new terminal if `PATH` changed. Items without a recipe are managed from the manifest's `source` link.

```sh
brilliant --approve tools register editor /usr/bin/vi
brilliant tools inspect editor
brilliant --approve tools remove editor
```

Replace the path with a real file on your machine. A custom entry is local inventory only; removing it preserves the physical file. After a migration, update these paths by removing the old entry and registering the new location. See the [tool catalog](../research/tool-catalog.md).
