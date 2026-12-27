# Encrypted Backup

```sh
brilliant --approve backup create workspace.brl
brilliant --home recovered --approve backup restore workspace.brl
brilliant --home recovered doctor
```

Choose a path outside the store. The console prompts for a passphrase of at least 12 characters. Use a unique random passphrase stored separately in a password manager. For non-interactive runs, inject `BRILLIANT_PASSPHRASE` from a secrets store and unset it afterward. There is no password recovery. AES-GCM authenticates the payload with a key derived via `scrypt` and a random salt. Existing files are rejected on creation, and tampered backups are rejected on restore.

The archive includes the entire private directory, databases, retired data, logs, and reports up to 128 MiB uncompressed. The process uses memory proportional to size and should run with no other writers. It excludes environment variables, external assets, client configs, models, programs, and render caches. Restore validates state in a temporary folder. If a valid installation already exists, it is preserved with a `.previous-` suffix and a random ID. Unrelated folders or corrupted data are never overwritten; in that case, specify a new path.
