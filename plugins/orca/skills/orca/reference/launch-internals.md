# Launcher internals: tool step, retries and attempt records

## Tool step

Between prepare and `worker-start`, the launcher runs `orca-sprite-tools.sh`
on the prepared task. The Sprite's payload bakes the `ccx` and `cc-notes`
releases its inventory pinned when it was built, so without this step a lane
runs whatever those were, such as ccx 0.89.18 while this Mac runs 0.95.43. The
script reads the release tag each prints for `--version` on this Mac, takes
that release's `linux_amd64` asset and checksum file from their github.com
download links, which spend no GitHub API quota, installs the asset into the
Sprite's `~/.local/bin` after checking it against the SHA-256 the checksum
file lists, links `ccn`, and checks that a login shell there runs the new
binary and prints the release tag. `~/.local/bin` leads the PATH the Sprite's Orca
runtime gives its agents, ahead of the baked `/usr/local/bin`. It then gives
the remote workspace the toolchain cc-context's `ensure-wasm` hook builds its go:embed
WASM artifacts with, so the hook and the
golangci-lint typecheck after it do not fail on cc-context ship: the Rust
`stable` toolchain with its `wasm32-unknown-unknown` target — through `rustup`
from PATH on `boat` (and other non-Sprite providers), or on `sprites` only
through `/.sprite/bin/rustup` under `sudo` (since root owns a Sprite's rustup
home `/.sprite/languages/rust/rustup` and the ssh session holds no capability
to write it) — and zig 0.14.0, the version cc-context's CI
pins, checked against its SHA-256 and linked into `~/.local/bin`. Each is
skipped when present, but a single-use workspace serves one lane and is destroyed after, so
every launch downloads what the image does not preinstall.
When the checkout's mise config pins sccache, as the monorepo's does for
cargo's `rustc-wrapper`, it installs that pin with mise from the
checkout's `mise.lock`, under `MISE_LOCKED=1` so the lockfile is read and never
rewritten, links it into `~/.local/bin`, and checks a login shell runs it from
there, about 2 seconds: a worker's shell never activates mise, so without the
link mise's install folder is on no PATH and `command -v sccache` finds nothing.
Before the releases it places each tool `WORKER_TOOLS` names, its words
`NAME=FILE` naming a file on this Mac, as `~/.local/bin/NAME` with mode 755,
sent whole over the same ssh session, and checks a login shell runs it from
there: the long-running plugin's drive launcher passes
`drive=<its lib/sprite/drive>`, so a remote lane types the same `drive` verbs a
Mac lane does. It also gives the lane Slack reads. It installs cc-slack's
newest `linux_amd64` release, at least 0.20.184, checked against its SHA-256.
An older `--version` re-ran itself without end on a host with no daemon, and
that took a Sprite down. On `boat` (and other non-Sprite providers), it writes
`~/.config/systemd/user/cc-slack.service` running `cc-slack supervise` and
enables it with `systemctl --user enable --now cc-slack.service`. On `sprites`
only, it runs cc-slack's `supervise` as the Sprite service `cc-slack` through
`/.sprite/bin/sprite-env services` and cc-remote's `supervise.py`, needing
`cc-remote-payload`.
It then logs cc-slack in `--post-only` on the shared bot token and touches
`~/.local/state/cc-slack/sprite-login`. This Mac reads the token from SSM on
`core-auto` and sends it as the first line of the script the ssh session's
`bash -s` reads, so it reaches no command line or file. A failure in this part
only warns, and the lane reads Slack through this Mac's relay.

Every Claude worker on a Sprite starts with lane.json's `spriteMcpServers`,
merged with any `WORKER_MCP_CONFIG` servers into prepare's `--mcp-config`:
- `plugin:datadog:mcp`, whose headers fill from the ai-oncall `DD_API_KEY` and
  `DD_APPLICATION_KEY` that the monorepo's cc-remote `orca.keys.env` exports
  before `claude` starts, with the `core,dbm` toolsets.
- `plugin:cc-slack:cc-slack`. `claude` starts at prepare, before this step, so
  this server waits up to 100 s for the login marker, under the `MCP_TIMEOUT`
  that `spriteEnv` raises past that wait.

`spriteDeniedTools` joins the prepare `--settings` deny list, so cc-slack's and
the Datadog MCP's write tools are refused from the first turn.
When a step on this Mac fails, such as a release read, the
launcher starts no worker, leaves the prepared one idle, and prints the reason
from the attempt's `tools.err`. Launching the same brief again reuses that
Sprite: it reruns this step and starts the worker once the step passes. When
the Sprite's own install refuses, as a full home volume or a rustup directory
it cannot write does, the script exits 76, and the launcher retires the attempt,
destroys that Sprite unless `WORKER_WORKSPACE` continues the lane on it, and
exits 76, so launching the brief again prepares a fresh Sprite.

## Binding, relaunch and retries

A coordinator whose terminal answers other Runs between launches sets
`WORKER_BIND` to a command prefix that binds the Run and runs the command it is
given, such as `drive bound --drive <drive> <run> --`. The script then skips
the binding check and runs `worker-start` through that prefix. A prefix that
refuses before it runs `worker-start` exits 75: the launcher writes an empty
`worker-start.unsent` and says in one line that no worker started and its
prepared terminal waits idle. A Sprite attempt whose `worker-start` came back
`consumer_fenced`, or holds that `worker-start.unsent`, starts again from the
same attempt: it reuses the prepared Sprite, reruns the tool step and runs
`worker-start`.

Every relaunch that reuses a prepared Sprite first copies the brief as it now
reads over the Sprite's copy at `prepared.json`'s `brief.path`, through the ssh
forward the tool step uses, and records its new SHA-256 and size in
`allocation.json` and `prepared.json`, so a brief rewritten between launches
reaches the worker. When that ssh exits 255, it reached no Sprite: the launcher
moves the attempt to `<brief-stem>.worker.<n>`, destroys that Sprite with
`cc-remote destroy`, and prepares a fresh Sprite. Any other failure keeps the attempt and names the Sprite's error.

A Sprite `worker-start` can fail before Orca records it, as when this Mac's
Orca gives up after 15 seconds waiting for a freshly paired Sprite's runtime:
`orca orchestration request-show` then reads `absent` for its request ID. The
launcher runs it once more with `--retry-request` and that ID, which Orca
replays instead of repeating. When the second try fails the same way, the
launcher writes the ID to `worker-start.unsent`, says in one line that no
worker started and its prepared terminal waits idle, and the next launch of
the same brief reuses that Sprite and retries under the same ID.

Orca answers `runtime_busy` once its long-poll calls are full, before it
dispatches anything, so on either route the launcher runs `worker-start` again
under the refused request's ID, and each terminal call again, sleeping 1 s
doubling to 15 s as Orca's own CLI does for `runtime_unavailable`. It stops
1,200 s into the launch, what drive's 30-minute wait leaves past
`worker-start`'s own 10 minutes. A `worker-start` still busy then has its ID
written to `worker-start.unsent`, and the launcher says in one line that no
worker started and its terminal waits idle; the next launch of the brief, on
the local route too, reuses the attempt's worktree and the terminal its
`terminal` file names and retries under that ID.

Prepare starts the Sprite's Orca runtime through its `orca` CLI, and Orca
1.4.224 serves it on its managed server, `orcad`. The prepared task records that
server's build as `managedServer`, read from the ready event `orca serve --json`
prints. The script starts nothing when the field is missing, which means Orca
fell back to Electron. Orca's reason is the `[serve]` line in
`~/.cc-remote/orca/serve.log` on the Sprite.

## Attempt directory, replay and success

Each brief claims `<brief-stem>.worker` beside the brief. For
`/briefs/lane-a.md`, that is `/briefs/lane-a.worker`. An existing directory,
link, failed attempt, or legacy `<brief-stem>.dispatch.json` refuses replay.
The exceptions are a fenced, unrecorded or busy `worker-start`, described above, and
a Sprite attempt that never ran `worker-start`, either because its prepare exited
nonzero, never finished, or exited 0 with no allocation the check below
extracts into `prepared.json`, or because this launch takes the local route.
In that last case no task reached any worker, so launching the brief again moves
the attempt to `<brief-stem>.worker.<n>`, keeping its files, and prepares afresh.
On the remote route it first runs `cc-remote orca stop <lane> --provider <provider>`, since cc-remote
refuses a lane that already claimed a warm workspace until a stop releases it.
A local attempt that never ran `worker-start` is launched again in place, under
the worktree name its `request.json` kept, so a worktree its earlier create made
is found rather than cut again under the new Run's name.
A Sprite attempt whose `prepared.json` names an `environmentId` that
`orca environment show` answers `Unknown environment` for is moved aside the
same way, whatever its `worker-start` returned, since nothing Orca started on
that environment can run: the launch destroys its Sprite with `cc-remote destroy`
and prepares afresh. Any other Sprite attempt whose `worker-start` left no ready
receipt is moved aside too. The launch runs `orca orchestration worker-stop` on
each dispatch Orca's answer names, then continues on that Sprite with
`cc-remote orca prepare --existing` while the `config.sha256` its prepare kept
matches `CC_REMOTE_CONFIG`. When the config differs, the answer is not one JSON
object, or a stop is refused, it destroys the Sprite and claims a warm one. An
attempt Orca answered ready still refuses replay, since the drive records it.
The directory records `request.json` with the requested route, model, effort,
tier, ref, optional expected base, and local brief hash/bytes.

The remote route retains `allocation.json`, raw but for the brief a relaunch
copied, `prepare.err`, `prepare.status`, and `config.sha256`, the SHA-256 of
the cc-remote config it prepared from. It validates the requested lane, actual workspace, requested
ref (none when it continues a workspace), allocation kind, task HEAD, agent, brief, environment, terminal, and
`<repoId>::<projectRoot>` worktree before extracting the task into
`prepared.json`. An allocation that fails this check but names a workspace
prepared for this lane, the same in its task, has that Sprite destroyed with
`cc-remote destroy`; any other is left as it is. It then runs `worker-start` with `--on` the prepared
environment, `--worktree id:<worktreeId>`, and `--terminal` the prepared
terminal. Both routes retain `worker-start.json`, `worker-start.err`, and
`worker-start.status`, and the local route `worktree` and `terminal`. Keep
these files on every outcome.

Success requires `worker-start` exit zero and a receipt reading `ok`, state
`ready`, the owned Run, and printable Task and Dispatch IDs. IDs in a failed
receipt do not make it ready. Success prints one JSON line with the fields
`state`, `task`, `dispatch`, `terminal`, and `worktree`.

On Sprite, the JSON also names `lane`, the actual `workspace`, and `allocation`
(`warm` or `created`). `terminal` is `prepared.terminal` and `worktree` is
`prepared.projectRoot`, the checkout on the VM. Use that actual workspace for
later `cc-remote orca collect` calls. A failed or unproven start prints no success JSON
and retains the attempt without retry or cleanup.
