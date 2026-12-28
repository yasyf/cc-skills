# Run Inventory and Control

- `--ps [RUN/LANE...]`: nonblocking JSONL status snapshot of runs under `${XDG_CACHE_HOME:-~/.cache}/codex-ask/runs/` (`CODEX_ASK_RUNS_DIR`). Check `--ps` before re-dispatching anything that looks stalled.
- `--reap [--older-than 1h] [--dry-run]`: cleans up leftover process trees from dead workers (`--collect` runs this automatically). `--sweep` prunes old terminal run directories.
- `--cancel <run-dir>`: stops a live run cleanly via SIGTERM instead of raw `kill`.
