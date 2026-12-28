# Poll lines and PR states

Read this when a poll line's meaning or the state behind it is unclear, or when watching on a Sprite.

On a Sprite, where one `GH_TOKEN` budget serves every lane, watch CI with
`Monitor(command: 'ccx vcs pr watch <repo>#<pr> --until ci', timeout_ms: 1800000)`
instead: one batched query per machine, and it sleeps through a rate limit.
It reports checks only; `pr-poll.sh` is still the watch for reviews, bot
comments and the merge queue, and prints `RATELIMIT waiting <n>s` once and
resumes when GitHub limits the token.

One stdout line per event:

```
CHECK    <name> <bucket> <link>
REVIEW   <author> <state> <id>
COMMENT  <author> <id> <first-80>
QUEUED   <actor> <label|comment-id>
UNQUEUED <actor>
GREEN    awaiting-review
DONE     ready-to-merge | merged | queue-merged | closed | checks-failed |
         conflicted | deadline-still-open | window-elapsed
DONE     ready-to-merge downstack #<n>
DONE     evicted <conflicts|failed-ci|downstack|head-moved|other|unknown> <detail>
```

The script reads the PR, check runs, commit statuses, issue events, reviews,
and comments through REST. `PR_POLL_INTERVAL` defaults to 120 seconds, with
a floor of 120 seconds or 10 times `PR_POLL_STACK`, whichever is larger.
`PR_POLL_STACK` is the number of concurrent PR watches (default 1). Prefix
the Monitor command with `PR_POLL_QUEUE_LABEL=<label>` when the repo's queue
label is not `merge`.

On the native Trunk or GitHub path (`PR_POLL_QUEUE_PROVIDER=trunk|github`,
repo `ccx.queue`, or `ccx.stack=github`), `pr-poll.sh` reads authoritative
queue state for the current head from `ccx vcs pr status --json -R <repo>`,
emits `QUEUE unknown` when that snapshot is unreadable, and never infers
queue state from Graphite comments or labels. On the legacy Graphite path,
`QUEUED` means the PR entered the queue by label or a Graphite UI enqueue
bullet, and keeps the watch armed through green checks; a bullet names the
enqueuer, not the comment author, and `UNQUEUED` means a human removed the
queue label or dequeued the PR in Graphite's UI. Neither event ends the round.
`queue-merged` is a merge: when a squash-merge queue closes a landed PR with
`CLOSED` and a null `mergedAt`, `ccx` landed proof (including a reachable
squash or admitted head on the base branch) — or on legacy Graphite the
queue's "Merged by" comment line — distinguishes it from an abandoned PR.
`deadline-still-open` ends the watch on time instead
of polling forever; `PR_POLL_DEADLINE` sets it, four hours by default,
counted from the state file's `started_at`. `window-elapsed` is the script
ending its own round after `PR_POLL_WINDOW` seconds (25 minutes, under the
Monitor cap) with nothing decided: re-arm the same command on the same
state file at once, silently. A harness expiry notice in place of a `DONE`
line means the same thing.

`pr-poll.sh` exits after any `DONE` line, which ends that watch, and a
monitor whose command exited stays stopped. Each `DONE` is therefore the
end of a round, not the end of the loop.

The states behind the tokens, by meaning: open (checks running or red),
awaiting review (checks passed but a reviewer's latest review requests
changes or `mergeable_state` is `blocked` on a missing required approval;
printed once per head and not a `DONE`), ready to merge (checks passed,
`mergeable: true`, queue state read, neither queued nor evicted on the
current head, approved or no approval required), queued for merge (still watched through green),
evicted (a bot removed the queue label from an unresolved stint, or the latest
queue entry is a drop bullet, regardless of the label or `mergeable_state`),
merged, abandoned, and conflicted. A conflict needs one `mergeable_state: dirty`
read, or two `mergeable: false` reads with no true between; null/unknown
mergeability is not a read. It fires once per head.

## Ground truth

A poll line says something changed; these say what:

```bash
gh pr checks <pr> --repo <slug> --json name,state,bucket,link,description,workflow
gh pr view <pr> --json state,mergedAt,headRefOid,url,title
gh pr diff <pr> --name-only
gh api "repos/<slug>/issues/<pr>/comments?since=<watermark>"
gh api "repos/<slug>/pulls/<pr>/comments?since=<watermark>"   # inline threads; ```suggestion lives here
gh api "repos/<slug>/pulls/<pr>/reviews"
```
