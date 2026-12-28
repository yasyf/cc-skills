# Launch a worker: routes, variables and lane settings

## Repository values

A repository that launches workers checks in `.orca.json` at its root, and
both tools read it from the working directory:

```json
{
  "ccRemote": "tools/cc-remote/bin/cc-remote",
  "ccRemoteConfig": "tools/cc-remote/config.yaml",
  "provider": "boat",
  "repo": "<orca-repository-id>",
  "baseBranch": "origin/main",
  "sparse": [".agents", ".claude"]
}
```

| Key | Environment variable it fills | Route |
| --- | --- | --- |
| `ccRemote` | `WORKER_CC_REMOTE`, the cc-remote CLI, a path from the checkout root or a PATH name | remote, and `orca-reclaim.py` |
| `ccRemoteConfig` | `CC_REMOTE_CONFIG`, the cc-remote config, from the checkout root | remote, and `orca-reclaim.py` |
| `provider` | overrides `provider:` in the cc-remote config (`boat` by default; `sprites` and `namespace` also supported) | remote |
| `repo` | `WORKER_REPO`, the Orca repository id | local |
| `baseBranch` | `WORKER_BASE_BRANCH`, the branch a local worktree starts from | local |
| `sparse` | leads `WORKER_SPARSE`, the local worktree's sparse cone | local |

A set environment variable wins over its key, and `WORKER_SPARSE` adds
directories after the file's cone. Every key is optional, and a repository with
no `.orca.json` passes the variables itself.

## Launch command and routing

Implementation beyond a few edits does not launch here: it runs on
gemini-4-neon as a Cursor cloud agent through the repo's Cursor skill (the
monorepo's `cursor-cloud`), or, where the repo has none, as a local Cursor agent
through the Sonnet `orca:cursor-local` subagent, which launches it and opens its PR.
Send the running agent a follow-up with `cci post --to <lane>`, the `lane=` its
launch line returns, and answer its `ask` with `--re <seq>`: it waits in the same run.
Never run its steps inline. A session that started before this plugin shipped the
subagent has no such type in its agent list, and a named spawn of it silently runs
a generic agent instead, so that session spawns a Sonnet `general-purpose` agent told
to follow this plugin's `agents/cursor-local.md` as its system prompt.
Use `orca:cursor-local` only when a repo has no Cursor cloud environment (a repo that has one uses its own skill, such as the monorepo's cursor-cloud). In `orca:cursor-local`, mode launch cuts the worktree, turns the session's brief into the agent's prompt and starts `agent --prompt-file` detached, so the agent reports to the session over cci and its exit always posts one terminal record; mode land reads the branch the agent committed and opens its PR per the repo's submit skill.
Claude and Codex lanes, and test workers, default to an unused preinstalled remote agents
workspace for the configured provider (`boat` by default, from `.orca.json` `provider` or `provider:` in the cc-remote config; `sprites` and `namespace` remain available). The launcher claims it exclusively, refreshes the requested ref
shallowly, prepares the agent, and attaches the native Task in one invocation.
When no compatible unused workspace is ready, it creates the lane's workspace.
Each allocation starts a finite background fill toward the config's
`orca.pool.ready`, so launches in a row claim warm. Claimed workers stay
claimed after completion; reuse of a retained agent requires an explicit new
native Dispatch.

A Sprite lane name has at most 55 lowercase letters, digits, and dashes, and
starts with a letter or digit:

```sh
WORKER_RUN="<owned-run-id>" WORKER_REF=<branch> \
  orca-worker-launch.sh "<lane>" "<model>" "<effort>" "<brief.md>"
```

Run this from the terminal that already owns the named native Run. The script
checks that binding before allocation, calls `cc-remote orca prepare --warm`
once, then starts the prepared idle worker with one native `worker-start` on
the Sprite's Orca server, reusing its prepared terminal and worktree. Prepare
copies the complete brief to the VM and records its hash, length, and actual
checkout HEAD. The first task is a pointer telling the worker to read and
verify that file.

## Select the cc-remote CLI and config

The launcher runs the CLI `WORKER_CC_REMOTE` or `ccRemote` names against the
config `CC_REMOTE_CONFIG` or `ccRemoteConfig` names. With neither CLI set it
runs `cc-remote` from PATH, where a long-lived session's PATH or a newer
Homebrew install can hold another release, so a repository that pins its
release names its wrapper in `ccRemote`. A Sprite launch without a config
refuses before allocation.

cc-remote prepares a Sprite only when the CLI is the exact release of the
config's `orca.bootstrap_helper`; a newer patch release fails like an older
one, so the CLI pin and the helper move in one pin change. Before allocation,
the launcher compares the `version` the selected CLI prints with the
`bootstrapHelper.version` of the `agents-payload.json` beside the config, links
resolved, and refuses a difference, naming both. cc-remote makes the same check
itself, but a warm claim reaches it after the spare is claimed, and that spare
then stays claimed as failed. A config with no `agents-payload.json` beside it
leaves the check to cc-remote.

When a freshly installed signed release stalls on its first launch on a Mac,
recover it yourself. This is an installation recovery, never a question for the
owner. Verify that the selected executable is the signed release, remove
`com.apple.quarantine` from that one file, and retry its version command:

```sh
exe="$(readlink -f "<selected-executable>")"
codesign --verify --strict --check-notarization --verbose=2 \
  -R='notarized and certificate leaf[subject.OU] = "SXKCTF23Q2"' "$exe" &&
  xattr -d com.apple.quarantine "$exe"
"<selected-cc-remote>" version
```

`xattr` prints `No such xattr` when the attribute is already gone. Never pass
`-r`, name a directory, or change Gatekeeper's system policy.

The launcher passes no `--config`. It exports `CC_REMOTE_CONFIG` to cc-remote
as an absolute path, and a relative value resolves from the caller's
directory. The selected config names the repository the Sprite checks out.
`WORKER_REPO` selects only a local Orca repository; setting it on the Sprite
route refuses before an attempt or allocation. The launcher does not map a
local repo ID to a remote repository.

Supply another binary/config pair, such as a runner that keeps one release
while its checkout moves, like this:

```sh
WORKER_CC_REMOTE=/absolute/path/to/cc-remote \
CC_REMOTE_CONFIG=/absolute/path/to/config.yaml \
WORKER_RUN="<owned-run-id>" WORKER_REF=<branch> \
  orca-worker-launch.sh "<lane>" opus high "<brief.md>"
```

## Refs, workspaces, tiers and the local route

`WORKER_REF` names a remote branch or tag and passes through unchanged; when
omitted, the config supplies its ref. `WORKER_BASE_BRANCH` belongs to the
explicit local worktree route. Do not pass it as the remote branch, strip
arbitrary prefixes, or replace the requested ref with a commit ID from a local
prelookup. The prepared record's `baseCommit` is the actual VM base. Setting
`WORKER_BASE_BRANCH` on the remote route refuses; `WORKER_REF`,
`WORKER_EXPECT_BASE`, `WORKER_SESSION` and `WORKER_TRANSCRIPT` refuse on the local
route.

`WORKER_WORKSPACE` names a recorded cc-remote workspace to continue, such as the
Sprite of a lane that died holding work on no remote. The launcher then calls
`cc-remote orca prepare "<workspace>" --existing` in place of `--warm`, so the
worker starts in that Sprite's checkout as it was left, and it takes no
`WORKER_REF`. An unstarted attempt of the same brief on another Sprite moves to
`<brief-stem>.worker.<n>`, leaving that Sprite claimed with its idle terminal.
`WORKER_SESSION`, with `WORKER_WORKSPACE`, names a Claude session on that
Sprite, and the launcher adds `--resume <session>`, so the worker resumes that
session with its whole conversation instead of starting a new one.
`WORKER_TRANSCRIPT`, with no `WORKER_WORKSPACE`, is a kept
`<session-id>.jsonl` transcript, and the launcher adds `--resume-transcript
<file>`, so the worker on the fresh Sprite resumes that session, which needs
cc-remote 0.27.55 or later. On the
local route `WORKER_WORKSPACE` is the absolute path of a worktree Orca lists,
such as the one holding a lane's PR branch, which git checks out in no other
worktree: the launcher cuts no worktree, opens a terminal in that one and starts
the worker there as it stands.

Ordinary branch movement is valid. Set `WORKER_EXPECT_BASE` only when the task
requires an exact base. Supply a full 40- or 64-character lowercase commit ID. The
launcher compares it after prepare; a mismatch destroys the prepared Sprite
with `cc-remote destroy` and stops before `worker-start`. This comparison does not select the checkout.
Prepare has no separate exact-commit checkout option, and a branch or tag name
is still a ref when its spelling looks hexadecimal.

Preserve the selected model and effort. `WORKER_SERVICE_TIER` passes an explicit
Codex service tier unchanged; it refuses with a Claude model. The fast tier is
for incident lanes only: `WORKER_SERVICE_TIER=fast` refuses unless
`WORKER_INCIDENT=1`. Without a tier, the launcher passes no service-tier flag,
and codex runs on the standard tier.

Use `WORKER_LOCAL=1` for a local root, which runs Opus, or for root-authorized
extremely sensitive work, the one case for Fable:

```sh
WORKER_RUN="<owned-run-id>" WORKER_LOCAL=1 \
  orca-worker-launch.sh "<lane>" opus high "<brief.md>"
```

The local route refuses without a repository and base branch, from
`WORKER_REPO` and `WORKER_BASE_BRANCH` or `repo` and `baseBranch`.

The local worktree is named `<lane>-<first 8 hex of the Run id's SHA-256>`, so
two Runs never cut one name. A second launch for that lane in the same Run
resumes its live worktree; when the worktree an earlier attempt cut is gone,
the launch refuses, because a name is never cut twice. `orca worktree create`
stops waiting for its reply at 60 s while Orca's `git worktree add` can still
run, so when it answers no path the launch waits while the repository's
`git worktree list` holds a worktree whose path ends in the name, until Orca
lists it, and otherwise refuses quoting the create's own error.

A new local worktree is sparse over `sparse` followed by the directories
`WORKER_SPARSE` names, space-separated, and is a full checkout when both are
empty. The launcher prints the widen command. A sparse lane's brief carries
"this lane is sparse: widen with `git sparse-checkout add <dir>` before reading
outside it".

## Route limits, lane settings and MCP

An unset or empty `WORKER_LOCAL` selects Sprite; any other nonempty value
refuses. The local route starts Claude only and refuses Codex models. Remote
Fable refuses before prepare; it never turns into a local launch or a different
model. Local Claude keeps the machine's existing interactive authentication and
task-scoped bypass behavior. It starts stripped under the `env`, `settings`
and `deniedTools` of this plugin's `lib/lane.json`, with no auto-update,
native `~/.claude` watcher, animation, telemetry or status line, and no tool
that parks on a human. A Bash result over 6,000 characters comes back as its
first 2 KB and the path of the whole, and the `default` output style overrides
a repository's own, such as `Concise`, whose reminder rides along on about
half of a lane's model calls. `CLAUDE_CODE_AUTO_COMPACT_WINDOW=350000`
compacts a lane at 350,000 tokens, by the owner's Nov 15 words "make the context
cap 350k". A remote Claude lane gets the same `env` as one of
prepare's `--env` flags per variable, and the same `settings` with the
`deniedTools` and `spriteDeniedTools` as `permissions.deny` in prepare's one `--settings`, which needs
cc-remote 0.27.41 or later. On `sprites` only, that `--settings` also merges
`spriteSettings`, whose hooks hold the Sprite active through the Sprites Tasks
API (`/.sprite/api.sock`): each session start, prompt and tool call renews a
one-hour `claude-lane` task, and each stop leaves it 30 minutes, because a
Sprite pauses about 30 seconds after its last open connection closes and a cold
pause ends every process on it. On `boat`, keep-alive is cc-remote's job — it
extends the sandbox's wall-clock TTL from `cc-remote orca keep` — so no
keep-alive hooks are merged. Every remote lane, Claude or Codex, also gets `spriteEnv` as prepare `--env` flags: `CARGO_BUILD_JOBS=2` and `CARGO_INCREMENTAL=0` (on a 16 GB Sprite with no swap, a parallel Rust build otherwise stalls; cc-remote sets the Go caps itself), and `GOCACHE` and `CARGO_TARGET_DIR` under `/var/tmp/build` (keeping caches off a Sprite's 12 GB home volume). Change
what a lane runs without in `lane.json`, never in a launch command: the
long-running drive reads that file too for each session it starts. Interactive
sessions and `claude plugin update` still update the plugin cache. Set
`CLAUDE_LANE_SETTINGS` to a JSON object to add settings, on a Sprite through
prepare's `--settings` as on this Mac.

Every Claude lane starts through `orca-worker-launch.sh`. A hand-run
`cc-remote orca prepare` for Claude, as in
[Prepare and attach separately](prepare-attach.md), passes the
lane variables itself, and a Claude session started some other way, such as
`orca terminal create --command "claude …"`, starts with
`env <each NAME=VALUE in lane.json's env> claude --allow-dangerously-skip-permissions --permission-mode bypassPermissions`
and one `--settings` holding lane.json's `settings` and its `deniedTools` under
`permissions.deny`, since Claude Code keeps only the last `--settings` and drops
an invalid one whole. Every lane runs in bypass permissions, as the launcher
starts it: a lane started in the default mode stops at a prompt nobody answers,
and a message between it and a bypass root is held for approval.

Start only the Model Context Protocol servers named in the task's allowlist.
On Sprite, `WORKER_MCP_CONFIG` passes an inline JSON object for Claude or an
inline TOML table for Codex to prepare's `--mcp-config`; it is not a local file
path. On the local route, the value follows Claude's `--mcp-config` syntax.
`WORKER_ADD_DIR`, on the local route only, passes one directory to Claude's
`--add-dir`, such as the long-running plugin's lane rules, whose `CLAUDE.md`
loads once `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` is in `WORKER_ENV`.

`WORKER_ENV` takes space-separated `NAME=VALUE` words with no spaces in a value. On Sprite
each becomes one of prepare's `--env` flags; on the local route they join the lane's `env`
prefix. A word of another shape refuses the launch.

## API credentials

Remote Claude and Codex use dedicated API keys from cc-remote's configured
callbacks. Claude uses normal API environment authentication; its ordinary tool
processes may inherit those keys. For Codex, the pinned CLI excludes
`OPENAI_API_KEY`, `CODEX_API_KEY`, `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, and
`CLAUDE_CODE_OAUTH_TOKEN` from built-in shell tools. The actor and its native hooks
retain the environment needed for API calls. These exclusions provide no process
or filesystem isolation under bypass mode.

Keep API credentials in the remote actor and its permitted descendants.
Actor-local hook evaluators may pass selected keys to short-lived inference
children. Keep keys out of resident hook daemons, images, artifacts, logs, shared
files, and global configuration. Do not set API-key variables globally,
replace local interactive authentication, or copy OAuth refresh tokens or whole
authentication caches to a worker.
