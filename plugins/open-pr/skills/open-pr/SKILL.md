---
name: open-pr
description: Open a pull request that reads like the repo's own maintainers wrote it — pick a depth first, where an express lane for "just open the PR" or "just ship it" orients, writes, and ships without the research passes, and the full lane orients with `ccx vcs lane` and `ccx vcs guidelines`, learns the house style from a bot-filtered sample of recent human-authored merged PRs via a cached per-repo style card, calibrate register against a local wlm voice profile, run a politeness and standards-conformance pass with issue-first handling on repos the user does not own, write the title, body, and commit messages to the repo's own conventions, ship through `ccx vcs ship`, and hand the CI and bot-comment watch to a background pr-watcher agent. Use when opening, submitting, or contributing a pull request, drafting a PR title or body, contributing a change to an open-source repo, or shipping a branch as a PR.
allowed-tools: Bash(ccx:*, gh:*, jq:*, wlm:*, slop-cop:*, mktemp:*, bash:*, git:*), Read, Write, Edit, Glob, Grep, Agent, AskUserQuestion, SendMessage
---

# Open a PR

Opening a PR well is a research problem before a git problem. A reviewer decides in the first screenful whether the author knows the repo — the title grammar, the body shape, the commit subjects all signal it — so the work is: learn what this repo's maintainers write, then write that.

Read a page only when its row's condition holds:

| To | Run | Read first |
| --- | --- | --- |
| Orient, learn the house style, calibrate the voice | `ccx vcs guidelines`, `pr-cache.sh status <owner/name>` | [research.md](reference/research.md) whenever the run is not express |
| Write the title, body, and commits | `slop-cop check "$BODY" --lang=markdown` | [write.md](reference/write.md) before writing them; in either lane when `github.mine` is `false` |
| Recover a refused ship, or update or stack PRs | `ccx vcs stack submit` | [ship.md](reference/ship.md) when ship refuses, the PR is already open, or the work spans several PRs |
| Hand off as a teammate, or confirm a watcher started | `pr-watch-armed.sh "<cache>/pr/<number>.json"` | [handoff.md](reference/handoff.md) when you are a teammate, or after a spawn error |
| Offer the review, check the result | `cc-review start --pr <url> --open` | [finish.md](reference/finish.md) once the watcher is armed and the URL reported |
| Ship and watch inside Cursor | `ManagePullRequest` | [cursor.md](reference/cursor.md) in a Cursor Cloud Agent, Cursor IDE, or `cursor-agent` |
| Settle merge state, rebase, checks, worktrees | none | [index.md](reference/index.md) when one of those comes up: it names the page |

## Pick the depth first

**Express** is for "just open the PR", "just ship it", "get this in" — and for any change small enough that the research would cost more than the review it saves. Orient, write, ship, hand off the watch. Skip the style scout and its card, the voice calibration, and the prose gate. Do not ask whether express is wanted: the phrasing already said so, and confirming it is the delay the user was avoiding.

```bash
ccx vcs lane --json
ccx vcs diff
ccx vcs ship --no-watch --pr-title-file "$TITLE" --pr-body-file "$BODY"
```

The body still says what changed and why, in the repo's template when it has one, and the title still matches the grammar of the last few merged PRs — one `gh pr list --state merged --limit 5 --json title` read, not a scout. Express drops research, never the body: a bodyless PR is the one thing no lane ships.

## Write

Write the body and the title to files, never shell arguments — a body with backticks, `$`, or a code fence doesn't survive a command line intact, and a title is refused there for less (see Ship):

```bash
BODY=$(mktemp)
TITLE=$(mktemp)
```

## Ship

The flag combination is load-bearing:

```bash
ccx vcs ship --no-watch --pr-title-file "$TITLE" --pr-body-file "$BODY"
```

Ship reports the branch, the PR number and URL, and the head sha. The handoff needs all four.

## Hand off the watch

Resolve `${CLAUDE_PLUGIN_ROOT}` to its absolute path in the caller at spawn
time and fill in `poll:` with the ready-to-run command. The variable is
substituted in this skill's text; the subagent does not receive it. Pass the
sentence after `poll:` verbatim so the watcher can arm the script even if
the harness omits its agent definition.

```
Agent(subagent_type: "open-pr:pr-watcher", run_in_background: true,
      name: "pr-watch-<number>",
      prompt: "pr: <number>\nurl: <url>\nrepo: <owner/name>\nhead: <sha>\n"
              "branch: <branch>\nlane: <gt|jj|git>\ncache: <dir>\nownership: <mine|foreign>\n"
              "poll: bash \"<abs plugin root>/scripts/pr-poll.sh\" <owner/name> <number> <cache>/pr/<number>.json\n"
              "Run PR_POLL_WINDOW=40 <poll: command> alone as foreground Bash with timeout: 60000, rerun it at once on DONE window-elapsed, and keep calling until a final verdict: never arm a Monitor or background the call, since neither wakes a subagent, never wrap it in a loop, and never substitute a hand-rolled gh pr checks/bk loop, which cannot see a queue landing. On DONE ready-to-merge, SendMessage main before anything else.")
```

One watcher per PR — a second on the same PR would push over the first. Every report except `evicted` ends the watch; `SendMessage` by name resumes it for the next round. An `evicted: <reason> <detail>` message arrives mid-run and the watcher keeps watching for the caller to re-enqueue by label or in Graphite's UI. Push any fix before re-enqueueing; the caller decides when to re-enqueue.

### After a ready-to-merge report: `open-pr.on-ready`

Read [on-ready.md](reference/on-ready.md) when a watcher reports `ready-to-merge`, before you ask, label, or open anything.

Never label or open on the report alone. Under the `long-running` skill,
land by that skill's `reference/landing.md`; it owns the decision regardless
of the setting.
