# Watcher handoff details

Read this when you are a teammate, or when a watcher spawn may have failed.

`open-pr:pr-watcher` polls via the bundled poll script, applies the fixes the failure itself determines behind four tree-safety gates, ships them, rebuts bot findings the code refutes, sends interim eviction reports, and delivers a final SendMessage when the PR is ready to merge, blocked, unsafe, merged, or abandoned. Pass `pr`, `url`, `repo`, `head` (sha), `branch`, `lane` (gt|jj|git), `cache` (dir), `ownership` (mine|foreign), `poll` (ready-to-run command with an absolute script path) in the prompt, plus `reply_to` (the teammate's name) when the root spawns it on a teammate's behalf.

A teammate, an agent spawned into a team with a `name`, never spawns the
watcher: its own `Agent` call runs in the foreground and holds its turn open,
so it stops hearing messages until the watcher returns. It sends team-lead the
PR (number, url, head, branch, cache) with `SendMessage` and ends its turn.
Team-lead spawns the watcher as above with `reply_to: <the teammate's name>`
appended to the prompt, and the watcher's report wakes the teammate.

If you need to confirm that a watcher actually started its poll script (e.g., after a spawn error), `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-watch-armed.sh" "<cache>/pr/<number>.json" [timeout-seconds]` checks for the state file.
