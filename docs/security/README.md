# Trust Model

The store is single-user and private. The operating system protects databases and reports at rest; use full-disk encryption. Do not use network paths, shared folders, public locations, or directory symlinks. Any account with write permission to the store can modify the hash index or history; logs are not tamper-proof.

Reading documentation and generating guides are local operations. Registering profiles, creating projects, and editing notes require a direct command. The global `--approve` flag authorizes only the requested command. It is required for inference, access to sensitive financial and business records, webhook delivery, removing data, syncing clients, installing external packages, running audiovisual scripts, and exporting or restoring backups. Review every destination, script, and license. There is no code to initiate transfers, investments, or payments. Do not connect webhooks capable of performing financial operations.

Connectors read credentials from environment variables. Use your local secrets manager to inject them only into the required process. Do not run external tools in an environment with loaded secrets. An approved script or native package can act with your account permissions; there is no sandbox for them. Use files and models from trusted sources. Third-party clients have their own policies. Opening an untrusted document or model can also affect a native parser.

Context may include brief data, repository symbols, procedures, and project notes. Do not enter private information that should not appear in a report. Inference connects only to loopback addresses or loads weights in-process; review the server's own logs and permissions. Commands and their arguments may remain in terminal history; Brilliant logs omit arguments and responses.

On an incident, disconnect the service, revoke credentials at the provider if applicable, keep a protected copy, inspect logs, and verify checksums with `skills validate`. Restore a prior trusted backup into another folder. See `SECURITY.md`.
