# End a round

Read this whenever a round ends on a `DONE` line or a harness expiry.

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
setting defined in the [open-pr skill](../../open-pr/SKILL.md#after-a-ready-to-merge-report-open-pron-ready)
(`offer-open` by default, `offer-merge` when set), ask in that same turn the way
that section says, and never label or open on the verdict alone. On a queue lane, merged versus abandoned comes from the
landing on the base branch (see Attach), never the state field or the
closer actor. On failed checks, triage the reds; ship or rebut what triage
settles, then **arm a fresh Monitor** on the new head and keep going.
Exhausted attempts or a fix needing a decision end the loop with a report;
an eviction report keeps the watch armed for re-enqueue.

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
