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

Read a page only when its row's condition holds:

| To | Run | Read first |
| --- | --- | --- |
| Resolve the PR, settle a merged or closed one, check out its branch | `gh pr view --json number,url,title,state,headRefOid`, `gh pr checkout <pr>` | [attach.md](reference/attach.md) at attach, before calling any PR merged, closed, or abandoned |
| Read a poll line, or watch on a Sprite | `gh pr checks <pr> --repo <slug> --json name,state,bucket,link,description,workflow` | [poll-events.md](reference/poll-events.md) when a line's meaning or the state behind it is unclear, or on a Sprite |
| End a round on a `DONE` line or a harness expiry | the same `Monitor` on the same state file, or `TaskStop` | [round-end.md](reference/round-end.md) whenever a round ends |
| Fix, rebut, or ask on a red check or a review comment | `ccx vcs ship -m "<subject in the repo's convention>" --no-watch` | [fix.md](reference/fix.md) before any edit, reply, or question; [triage.md](reference/triage.md) for the worked taxonomy and the state file schema |
| Drive the loop inside Cursor | `cursor-subscriptions`, `ManagePullRequest` | [cursor.md](reference/cursor.md) in a Cursor Cloud Agent, Cursor IDE, or `cursor-agent` |

## Attach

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
