# Watcher handoff details

Read this when you are a teammate, or when a watcher spawn may have failed.

A teammate, an agent spawned into a team with a `name`, never spawns the
watcher: its own `Agent` call runs in the foreground and holds its turn open,
so it stops hearing messages until the watcher returns. It sends team-lead the
PR (number, url, head, branch, cache) with `SendMessage` and ends its turn.
Team-lead spawns the watcher as above with `reply_to: <the teammate's name>`
appended to the prompt, and the watcher's report wakes the teammate.

If you need to confirm that a watcher actually started its poll script (e.g., after a spawn error), `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-watch-armed.sh" "<cache>/pr/<number>.json" [timeout-seconds]` checks for the state file.
