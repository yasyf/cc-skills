# orca

Launch, supervise, and reclaim Orca workers.

- `orca-worker-launch.sh` prepares a remote workspace with cc-remote for the configured provider (`boat` by default, from `.orca.json` `provider` or `provider:` in the cc-remote config; `sprites` and `namespace` also supported) and attaches a native Orca Task to it, or, with `WORKER_LOCAL=1`, starts Claude in a local Orca worktree.
- `orca-sprite-tools.sh` installs on a prepared remote workspace the `ccx` and `cc-notes` releases this Mac runs, the Rust `wasm32-unknown-unknown` target (`rustup` from PATH, or `sudo /.sprite/bin/rustup` on `sprites`) and zig 0.14.0 that cc-context's go:embed WASM build needs, and the sccache the checkout's mise config pins, linked into `~/.local/bin`, skipping the Rust target and the sccache when already present, then cc-slack logged in on the bot token with its supervisor as a `systemctl --user` unit (or a Sprite service on `sprites`); the launcher runs it before it attaches the worker.
- `orca-reclaim.py` ends a done lane and reclaims the terminals, worktrees, and remote workspaces (any cc-remote provider) settled Dispatches left behind; `--held` names what a lane's workspace holds that no remote does, changing nothing, and `--save` commits and pushes it to `saved/<lane>/<branch>` on a token lent to that one push, first deleting `~/.cache` when home has under 64 MiB free, and `--destroy` runs that save, then destroys a lane's workspace and its Orca environment once it holds nothing `--held` would name, one reclaim at a time per workspace and with 120 seconds for `cc-remote destroy`.
  `orca-reclaim.py --new --shells` is its recurring pass. Each pass handles a bounded batch, caps its closes and removals, and backs off while Orca is slow.
- The `orca-doctor` agent diagnoses one stuck lane without changing anything.
- The `orca` skill is the contract for all of them.

A repository checks in `.orca.json` at its root to name its cc-remote CLI and config, its Orca repository id, its base branch, and its sparse cone; the skill lists the keys. Environment variables override each key.

Tests run with `python3 -m unittest discover -s plugins/orca/tests`.
