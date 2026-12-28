# Read, save, destroy and wake a remote workspace

`orca-reclaim.py --held <workspace>` changes nothing. It prints what the Sprite
cc-remote records under that workspace name holds that a fresh Sprite would not
get, or nothing: each worktree with uncommitted changes and how many files, each
branch or stash with commits on no remote, and an unpushed HEAD, all by name, or
why the read failed. Each ssh it opens to a Sprite, here and in `--save`,
`--destroy` and `--done`, gives up after a 30-second connect. A read the remote workspace gives no answer to, a
connect or banner that times out or an exit of 0 that prints nothing, revives it
and reads once more: on `sprites` only, `sprite checkpoint create` (`WORKER_SPRITE`, else `sprite` on
PATH) followed by `sprite restore` of that new checkpoint (which restarts a Sprite whose
API reads `running` while its sshd and `sprite exec` hang, with its disk as it
was); on `boat` and other providers, `cc-remote resume <workspace>`. The revive goes to stderr, and a read that fails again keeps the Sprite, except under `--destroy WORKSPACE LANE --unverified`, which destroys it unsaved and says so: the drive passes that only for a superseded attempt's Sprite, never a job's current worker. A branch whose first-parent history begins at a root commit
GitHub's default branch shares no history with, such as the
`cc-notes-source-live-v2` branch cc-notes pins its own records on, is no lane's
work: `--held`, `--save`, `--destroy` and `--done` all pass over it. A Sprite with no checkout at its project root, such as a claimed
spare whose prepare never cloned, holds nothing: `--held` prints nothing,
`--save` saves nothing, and `--destroy` and a pass destroy it. It reads through cc-remote alone, so a Sprite whose Dispatch
or environment Orca dropped is read too, and so is one whose task records no Orca worktree or terminal, as when
`cc-remote orca prepare` failed before a worker started. A root whose job outlives the lane, such as one waiting on CI, reads it
before `--done`: `--done` keeps such a Sprite, but it stops the lane that could
push the work.

`orca-reclaim.py --save <workspace> <lane>` takes what `--held` names to
GitHub, so a fresh Sprite gets it: a stopped worker's GitHub sign-in lived only
in its process, so nothing left on its Sprite can push. One ssh to the Sprite
first deletes `~/.cache` when its home has under 64 MiB free, where cc-remote's
runtime says it is out of disk space, since git writes no commit on a full disk,
deletes each worktree's `index.lock` while no `git` process runs there, the lock
a git killed mid-save leaves and every later save fails on,
then commits each worktree's uncommitted changes there, with `--no-verify` and no
hooks, names each commit, branch or stash GitHub holds nowhere as the local
branch `saved/<lane>/<its branch>-<its first 10 sha characters>`, a detached
worktree's commit as `saved/<lane>/<its first 10 sha characters>`, and pushes
each of those by its own `<sha>:refs/heads/<name>` refspec, never a glob or a
force, over https on the token `gh auth token` prints. A name that holds its
commit only ever creates a ref, so a `saved/<lane>/` branch another writer
already pushed, such as a worker's own backup, never refuses the push, and a
retry of the same save reads up to date. The token travels on the ssh
session's stdin into that one shell's environment, and git reads it through a
credential helper that names only the variable, so it never reaches the
Sprite's disk, its shell history or a process's arguments. It prints what it
saved and the repository and `saved/<lane>/` it went under, naming no branch;
that the Sprite held nothing unpushed or uncommitted, so nothing was saved; or
that cc-remote records no Sprite under that workspace name, so nothing on it
was read or saved. It exits 1 naming why the read or the save failed; a failed
push leaves each commit on its local `saved/<lane>/` branch, which `--held` still
names, so the Sprite is kept. `drive job resume` and `drive job end` run it
before they relaunch or free a lane, then name each branch GitHub holds under
`saved/<lane>/` from one read of its refs, never from what a save printed, or,
when GitHub holds none, the line it printed. A branch whose tip is already in GitHub's default branch, such as a local
`dev` at a squash merge, counts as on a remote for both verbs.

`orca-reclaim.py --destroy <workspace> <lane>` first saves the Sprite as
`--save <workspace> <lane>` does, then destroys the Sprite cc-remote records
under that workspace name with `cc-remote destroy`, which closes its forward and
removes its Orca environment, once the same read, made again after the save,
finds nothing `--held` would name. A finished lane's unpushed work so reaches
GitHub as `saved/<lane>/<branch>-<sha>` and its Sprite is freed, whatever its job's
state. Like `--held`, it needs no Dispatch, so it reaches a Sprite whose Dispatch
Orca dropped, and the gc pause does not hold it. It prints what it saved and the
workspace it destroyed, and exits 1 naming why: a failed read or save, what the
Sprite still holds, cc-remote's refusal, or no task recording a Sprite under that
name, so nothing was destroyed. One reclaim at a time destroys a Sprite: `--destroy`
takes a lock of that workspace's own under `~/.local/state/orca-gc/destroying`
before its save, and a pass takes it before its `cc-remote destroy`, so a second
reclaim of the same Sprite while one runs changes nothing and says so. `cc-remote
destroy` gets 120 seconds, such as while it waits on a cc-remote process that
holds the workspace and never ends, past which it is killed and the Sprite is
kept with that named. `drive job end` runs it after `--done`, `drive job
resume` runs it on a dead lane's Sprite once the relaunch starts on a fresh one,
and a drive's watch runs it on the Sprite of each done, failed or stopped job.

`orca-reclaim.py --wake <workspace>` wakes the Sprite cc-remote records under
that workspace name with `cc-remote orca reconnect`, which reopens its forward,
waits for the Orca runtime a cold boot starts and adopts it, so Orca reaches the
Sprite again. It starts no worker, prints `woke <workspace>`, and exits 1 naming
cc-remote's refusal. `drive job resume`, `drive job launch` and `drive pr wake`
run it on a lane whose worker-show answers `remote_runtime_unavailable`, then
read the lane again.

When `orca worktree rm` answers with an error such as `runtime_unavailable`
but the directory is gone, the reclaimer counts the worktree as removed. The
Orca error prints on its own `error` line, and a dropped runtime connection
needs no second pass.

When Orca no longer tracks the worktree, `orca worktree rm` answers
`selector_not_found` while the directory is still on disk. The reclaimer then
removes it with `git worktree remove` after the same checks, and keeps and
names it when git refuses.

A settled Dispatch that Orca records no workspace for, such as one that failed
before its worktree resolved, is kept and named on its own `keep` line. The
reclaimer makes no Orca, git, or cc-remote call for it.
