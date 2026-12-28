# Ready-to-merge reports

Read this when a watcher reports `ready-to-merge` or you resume it after adding the queue label.

A `ready-to-merge` report means the PR is green, mergeable, and approved:
every check passed, every GitHub Actions check suite on the head has
completed, `mergeable` is true, queue state was read cleanly (never
`QUEUE unknown`), and the PR is neither queued nor evicted on its current head.
No reviewer's latest review is `CHANGES_REQUESTED`, and REST `mergeable_state`
is not `blocked` (the state for a missing required approval). A
`ready-to-merge downstack #<n>` report is a stacked PR waiting on downstack PR
#<n> (including when Graphite's mergeability check is the only unfinished check
on a legacy Graphite stack). The PR itself is ready, but it lands only with
its downstack: name #<n> in the question and enqueue the stack, never this
PR alone.

Read the user's `CLAUDE.md` for one of these exact lines and put its question
to the user in the turn the report arrives. A pending `AskUserQuestion` holds
the session, so nothing a watch, background command or agent reports reaches it
until the user answers: while any of those is running, put the question on the
board with `cc-present` and keep working, or where there is no board, ask with
`AskUserQuestion` once nothing else is running.

- `open-pr.on-ready: offer-open` (the default when no line is set): ask whether
  to open the PR page. Run `gh pr view <number> --web` only on a yes.
- `open-pr.on-ready: offer-merge`: ask "merge #<number> now?". Add the repo's
  queue label only on a yes.

After adding the queue label to a PR whose watcher already reported `ready-to-merge`, resume that watcher by name so it watches the queue through green checks to a landing or a failure:

```
SendMessage(to: "pr-watch-<number>", message: "Queue label <label> added. Resume the queue watch on the same state file.")
```

Its report arrives as a notification mid-task — keep working until it does. When it reports a judgment call, it brings 2–4 options: route them to the user the way the ready report's question goes, because the watcher runs with no user attached — that's exactly why it hands the question to you.
