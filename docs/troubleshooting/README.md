# Troubleshooting

- If the executable is missing, run `uv run --locked brilliant doctor` in the repository. Check `BRILLIANT_HOME` and whether you ran `init`.
- If a profile cannot run a workflow, check `profiles list` and `projects inspect`. It must be installed, active, and assigned to the project.
- If a built-in skill went missing, run `brilliant repair`. Unexpected modifications block repair to avoid overwriting changes. Back up the files and investigate before restoring into a new location.
- On a lock error, wait for the running render or inference command to finish. Only one mutating operation is allowed per store. A run marked `running` after an interruption requires inspecting the file and re-running manually.
- Check `brilliant logs` and `brilliant workflows history` for errors. A provider without credentials is reported as offline. A health check response does not guarantee model access.
- For video failures, run `brilliant studio doctor`, verify FFmpeg and FFprobe are on `PATH`, and follow the Creator Studio guide.
- If an installation was interrupted, re-run the script with the same arguments. A partial installation with different files is blocked. Keep the folder and initialize with `--home` in another path, or restore a valid backup.
