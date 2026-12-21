---
name: pr-loop
description: Attach to an already-open pull request and iterate it until CI is green and the bots are quiet — poll checks, review verdicts, and bot comments through a Monitor on the bundled poll script, apply the fixes the failure itself determines (formatter output, single-resolution compile and type errors, stale lockfiles and snapshots, review suggestion blocks, bot nits naming the exact replacement), ship each through ccx vcs ship, rebut bot findings the code refutes, and bring everything else back with 2–4 concrete options. Four mechanical safety gates precede every edit and a per-PR state file caps attempts per check across restarts. The human-driven counterpart to open-pr's background watcher. Use when the user says "watch this PR", "fix CI on PR 123", "get the PR green", "address the review comments", or "why is CI failing on my PR", when driving a PR someone else opened, or when resuming a PR whose background watcher already reported.
allowed-tools: Bash(gh:*, ccx:*, jq:*, bash:*), Read, Edit, Write, Grep, Monitor, TaskStop, Agent
---

# PR Loop

Attach to an already-open PR and iterate until CI is green and the bots are
quiet. `open-pr` opens a PR and hands the watch to a background agent that
runs unattended with interim eviction reports and a final verdict. This
skill is the surface a human drives — a day later, on a red check, on
review comments, or on a PR someone else
opened. The human is present, so decisions go to them directly.

## Attach

Resolve the slug and PR number from the user's words or the current branch
(`gh pr view --json number,url,title,state,headRefOid`). A merged PR needs
no loop. A closed PR is not yet a verdict: a merge queue squash-merges onto
trunk and closes the PR it landed, so a queue-merged PR reports
`state: CLOSED` with `mergedAt: null` and no merge commit — the state field
alone reads a landed PR as an abandoned one. The landing resolves it: the
squash subject on the base branch, or the queue's "Merged by" line. The
closer actor does not — the queue closes what it drops as well.

```bash
git log --format='%H%x09%s' origin/<base> | grep -E '\(#<pr>\)$'
gh api repos/<owner>/<name>/issues/<pr>/comments --paginate \
  --jq '.[] | select((.body // "") | test("Merged by the \\[?Graphite merge queue"; "i")) | .id'
```

Confirm a queue merge in trunk history, anchored to the subject suffix —
`git log --format='%H%x09%s' origin/<trunk> | grep -E '\(#<pr>\)$'` —
because PR-number mentions in commit bodies false-positive. Either way the
loop is over; report merged or abandoned, never bare "closed". Check out
the PR branch when not already on it (`gh pr checkout <pr>`).

Per-PR state lives at `<cache>/pr/<number>.json`, where `<cache>` comes from
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-cache.sh" path <owner/repo>`. It
carries `head_at_last_pass`, comment, review, and event watermarks, queue
and conflict state, `checks_seen`,
an `attempts` map per check, and the `applied` log — the schema is in
[reference/triage.md](reference/triage.md). Read it before the first poll:
the attempts map is what carries the two-attempt cap across a restart, and a
PR the background watcher already worked has its history here.

## Watch

Foreground `sleep` is blocked in this harness, so the watch is a Monitor
over the bundled poll script, at the harness's 30-minute ceiling:

```
Monitor(command: 'bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-poll.sh" <repo> <pr> <state-file>',
        description: "CI checks and bot comments on <repo>#<pr>",
        timeout_ms: 1800000)
```

The script is the watch; a hand-rolled check loop has no state file, no
deadline and no round boundary, and dies with the cap the first time CI
outlasts it. Run it only as the Monitor's command, never from Bash and never
wrapped in a loop; it exits 3 when another poller already holds the state
file.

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

Report conflicts immediately: run `git fetch origin <base>`, then
`git merge-tree --write-tree --name-only --no-messages origin/<base> <head>`.
The lines after the first tree oid are the conflicted paths. Report
`blocked: conflicts with <base> in <paths>` with the options of rebasing
onto the base tip or resolving by hand; rewriting the branch is the user's
call. `TaskStop` the monitor and end the loop.

Report `evicted: <reason> <detail>` immediately. For conflicts, state that
the PR was dropped from the merge queue for conflicts against trunk and
needs a rebase onto trunk. Read the head and base with
`gh pr view <pr> --json headRefOid,baseRefName`, and trunk with
`gh repo view <repo> --json defaultBranchRef --jq .defaultBranchRef.name`.
Run `git fetch origin <trunk>`, then
`git merge-tree --write-tree --name-only --no-messages origin/<trunk> <head>`.
Include the trunk, head SHA, base branch, and conflicted paths in the report.

Then **arm a fresh Monitor on the same state file** and keep watching for
the caller to re-enqueue. `.queue.resolved_stint` records the `labeled`
event id whose stint ended in an eviction report or `UNQUEUED`; a later bot
unlabel of that stint stays silent, and a relabel starts a new stint.
A recorded eviction prevents `ready-to-merge` until a new head is pushed; a
recorded conflict stays silent on the same head. Re-enqueueing by label or in Graphite's UI clears the
eviction and emits `QUEUED`. The watch still sees a new head, a landing, or
the deadline.

The caller re-enqueues after pushing any fix; the watcher never
re-enqueues. Triage `failed-ci` like `checks-failed`, fix the named PR for
`downstack #N`, re-enqueue after `head-moved`, and report the text for
`other` or `unknown`.

Ready-to-merge, merged, abandoned, and the deadline end the loop: `TaskStop`
the monitor and report. On `ready-to-merge`, follow the `open-pr.on-ready`
setting defined in the [open-pr skill](../open-pr/SKILL.md#after-a-ready-to-merge-report-open-pron-ready)
(`offer-open` by default, `offer-merge` when set), ask in that same turn the way
that section says, and never label or open on the verdict alone. On a queue lane, merged versus abandoned comes from the
landing on the base branch (see Attach), never the state field or the
closer actor. On failed checks, triage the reds; ship or rebut what triage
settles, then **arm a fresh Monitor** on the new head and keep going.
Exhausted attempts or a fix needing a decision end the loop with a report;
an eviction report keeps the watch armed for re-enqueue.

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

## Gates — before writing a byte

Four checks, in order, all mechanical. When one fails, describe the fix and
what blocked it instead of editing — a blocked fix described precisely costs
one message; a fix landed on top of someone's uncommitted work costs them
the work.

1. `ccx vcs diff` reports no pending change — the working copy is clean.
2. Local head equals `gh pr view <pr> --json headRefOid` — the edit lands on
   what the PR contains, not something ahead of or behind it.
3. Every file the fix touches appears in `gh pr diff <pr> --name-only` —
   the loop iterates the PR; growing it is a decision to bring back.
4. The target check has fewer than 2 recorded attempts in the state file —
   a third attempt at the same red check is a guess.

## Fix, rebut, or ask

Asking is the default verdict, not the fallback: the human is present, and
a question with 2–4 concrete options costs one message, while a wrong
autonomous fix costs a revert. Fix without asking only when the failure or
the reviewer already wrote the fix: formatter output, a compile or type
error with exactly one resolution, a stale lockfile or snapshot the diff
was supposed to regenerate, a review `suggestion` block, a bot nit quoting
the exact replacement.

Rebut when a review bot is wrong — a normal outcome, not an edge case. A
rebuttal is a thread reply carrying the evidence — the guard the bot
missed, the test that already covers the path — and no code change. It
beats fixing when the suggested change would worsen correct code; it beats
asking when the code itself settles the claim, leaving the human nothing to
decide. A human reviewer's wrong claim is still the human's voice: draft
the rebuttal and bring it back as an option.

Everything else — two live resolutions, an opinion, anything that grows the
diff — goes to the user. The full taxonomy with worked examples is in
[reference/triage.md](reference/triage.md); the line in three:

<example label="failure determines the fix">
`ruff format --check` fails and `ruff format` rewrites the file — the tool
printed the answer; run it, ship it.
</example>
<example label="bot is wrong — rebut">
A bot flags a possible nil dereference on a pointer the function's first
line already guards — reply quoting the guard, resolve the thread; no edit,
no question.
</example>
<example label="fixing means deciding">
`test_retry_backoff` asserts 3 retries and the code makes 2 — either could
be right; bring back "cap at 2 and update the test, or restore 3?"
</example>

After a fix: re-run the check's local equivalent where one exists. Batch
every fix the current round of reds and comments determines into one ship,
since each push supersedes the running build and reruns CI and the review
bots. Ship with
`ccx vcs ship -m "<subject in the repo's convention>" --no-watch`, record
the attempt and the `applied` entry in the state file, and keep watching —
the monitor reports the rerun.

Options brought back are 2–4 and concrete: named files, named tradeoffs, a
recommendation. "The test fails, what should I do?" wastes the human's
presence.

## Delegate the heavy reads

Logs and review threads stay out of this context:

- A red check → spawn `cc-context:ci-triage` with the run id; it returns the
  root cause, a minimal excerpt, and a next step.
- A review or comment burst → spawn `cc-context:pr-review-triage` with the
  PR (and the review id when one event triggered it); it returns per comment
  a verdict, the concrete change, a draft reply, and the `gh api` recipe to
  post it.

Spawn shapes are in [reference/triage.md](reference/triage.md).
`ccx vcs reviews <pr>` is the richer review stream but blocks instead of
emitting a line per event, so it composes with a watching human, not with
Monitor.

## Cursor Cloud Agents

Inside a Cursor Cloud Agent, where `ManagePullRequest` and `cursor-subscriptions` are present, keep the four mechanical gates and the fix/rebut/ask taxonomy unchanged, and switch the polling loop and write commands:

- Replace `Monitor(pr-poll.sh)` with `cursor-subscriptions`. Call `subscribe_github_pr` for reviews, comments, and merge state and `subscribe_github_ci` for check runs and workflow status so GitHub events wake the agent directly.
- Use `ManagePullRequest` actions (`post_comment`, `resolve_comment`, `update_pr`, `get_ci_status`) for PR writes instead of `gh pr` write commands; commit and `git push` fixes normally on the PR branch.
- Use `AskQuestion` wherever this skill prompts the user with 2–4 options.
- In Cursor IDE and `cursor-agent` on a local checkout without `ManagePullRequest`, resolve `pr-cache.sh` and `pr-poll.sh` from `${CURSOR_PLUGIN_ROOT}/scripts/`.

<success_criteria>
The loop ends with a report. On `ready-to-merge`, checks pass,
`mergeable` is true, approval is satisfied or not required, the PR is neither
queued nor evicted, and every actionable comment is answered. The caller
asks the user in that same turn whether to open the PR page or merge it
according to `open-pr.on-ready`, on the board while anything else is running. Otherwise, it
merged or was abandoned, told apart by the landing on the
base; or it is blocked by conflicts, exhausted attempts, a decision, or the
deadline. Evictions report immediately and keep the watch armed for
re-enqueue. Every shipped fix passed all four gates first and appears in the
state file's `applied` log. The monitor is stopped when the loop ends.
</success_criteria>
