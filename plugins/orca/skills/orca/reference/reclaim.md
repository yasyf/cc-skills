# End a done lane and reclaim

## End a done lane

The root ends a local lane once it decides the lane is done: the deliverable is
on disk, the lane was stood down, or another lane superseded it. It does not
message the lane to send `worker_done` first. One call from the checkout root
ends it:

```sh
orca-reclaim.py --run <run> --done <ctx>
```

`--done` runs `orca orchestration worker-stop` on the Dispatch, which fences it
and closes an Orca-owned agent terminal. When Orca already revoked the
Dispatch, so worker-stop reads `dispatch_inactive` and the Dispatch would read
`dispatched` forever, `--done` runs `worker-abandon` instead, which settles it
as failed. It does the same when worker-stop reads `remote_runtime_unavailable`,
because Orca cannot reach the host, and prints `abandoned` rather than `stopped`:
nothing stopped the worker, so it could keep running if the host comes back.
`--dry-run` predicts that abandon when Orca reads the host as unavailable. Any
terminal still open is closed without waiting for an idle
prompt, and then the worktree is removed when it is clean and its HEAD is on
origin or landed. A worktree with uncommitted or unpushed work stays. Add
`--dry-run` to print the plan first. A Dispatch that already settled through
`worker_done` gets the same sweep without the stop:
`orca-reclaim.py --run <run> --dispatch <ctx>` closes its idle terminal and
reclaims its worktree. A Dispatch on a paired server whose environment
`orca environment list` no longer names, such as a Sprite `cc-remote destroy`
already took down, has nothing left to reclaim: it prints `gone` and closes and
reads nothing.

## Who ends a lane

Only the root that coordinates the Run ends its lanes. A lane never stops
another Dispatch, and nobody uses `pkill`, signals, `run-stop`, or bulk
terminal closes. The captain-hook sessions guard allows a bare
`orca orchestration worker-stop --dispatch <ctx>` only from that root.

## Scheduled pass and remote reclaim

A scheduler, not a root, runs the recurring pass:

```sh
orca-reclaim.py --new --shells
```

Without `--run`, each pass takes one Run. It picks a Run no pass has swept
first, then the one swept longest ago, and skips:

- a Run whose coordinator terminal is open
- a legacy Run
- the unbound Run
- any Run that `git config --global --get-all orca.reclaimSkipRun` names

In that Run it sweeps up to 40 settled Dispatches that still have an open
terminal or a worktree on disk. It takes those no pass has swept first, newest
first, then those swept longest ago. It records each Dispatch under
`$XDG_STATE_HOME/orca-gc` once its last step finishes, so a pass killed partway
starts where it stopped.

A pass closes at most 12 terminals and removes at most 3 local worktrees. It
never waits on the removal lock, so a hand `--done` never queues behind it.
What a pass defers stays first in line for the next one. It reads only this Mac's
workers, because listing paired servers' workers takes Orca seconds a page, so
paired-server and Sprite Dispatches still need a hand pass.

Every Orca call gets 60 seconds. Once a read takes more than 15 seconds, or
the pass's reads add up to more than 180 seconds, the pass makes no further
Orca call. The next pass then waits 15 minutes, doubling
each time up to 4 hours, until a pass finishes with Orca answering in time.
`--shells` also closes an Orca shell that meets all of these, checked again
right before the close:

- it runs in a worktree that holds no agent
- its one process is a login shell with no child
- it printed nothing for three days
- nobody read or wrote its tty for three days

A settled remote worker (any cc-remote provider: `boat`, `sprites`, or `namespace`) frees its workspace through the same `orca-reclaim.py`
call. The workspace must be one whose cc-remote task record names the Dispatch's
worktree and terminal, and whose workspace record still exists. The reclaimer
runs `cc-remote destroy` through `WORKER_CC_REMOTE` or `ccRemote`, under
`CC_REMOTE_CONFIG` or `ccRemoteConfig`, which also removes its Orca environment.
It does this only once no unsettled Dispatch shares the workspace, the terminal
reads idle twice, and the checkout, read over ssh, is clean in every worktree,
holds no other branch or stash with commits on no remote, and has its HEAD on origin or landed; `--done` skips the idle check.
A branch counts as on a remote when its tip is on an origin ref the Sprite holds, or GitHub has it as a branch's head or as the head of any open or merged PR, whatever its base. GitHub answers whether the HEAD
is on origin or landed, for the Sprite's own origin, so the check doesn't depend
on which checkout you run from. A Sprite without a GitHub origin is kept, and so
is one GitHub can't answer for, such as under a rate limit, while the rest of
the pass continues. A Sprite with no matching task record is left alone.

The reclaimer is paused until `~/.local/state/orca-gc/resumed` exists, or
`$XDG_STATE_HOME/orca-gc/resumed` when that variable is set. A paused pass
prints one `skip` line and changes nothing. Resume it with
`mkdir -p "${XDG_STATE_HOME:-$HOME/.local/state}/orca-gc" && touch "${XDG_STATE_HOME:-$HOME/.local/state}/orca-gc/resumed"`,
and pause it again with `rm "${XDG_STATE_HOME:-$HOME/.local/state}/orca-gc/resumed"`.
A running pass reads the pause before each candidate and again right before
each worker-stop, release, terminal close, worktree removal, or Sprite destroy.
It names every action it skips and lets an operation it already started
finish. `--dry-run` ignores the pause.

Until the reclaimer runs, separately authorized new work may reuse a proven
existing worker through a new native Dispatch. Use the version-matched reuse
contract and new lifecycle IDs. Never automatically retry the old task or
restart its session.
