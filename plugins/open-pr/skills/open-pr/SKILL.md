---
name: open-pr
description: Open a pull request that reads like the repo's own maintainers wrote it — pick a depth first, where an express lane for "just open the PR" or "just ship it" orients, writes, and ships without the research passes, and the full lane orients with `ccx vcs lane` and `ccx vcs guidelines`, learns the house style from a bot-filtered sample of recent human-authored merged PRs via a cached per-repo style card, calibrate register against a local wlm voice profile, run a politeness and standards-conformance pass with issue-first handling on repos the user does not own, write the title, body, and commit messages to the repo's own conventions, ship through `ccx vcs ship`, and hand the CI and bot-comment watch to a background pr-watcher agent. Use when opening, submitting, or contributing a pull request, drafting a PR title or body, contributing a change to an open-source repo, or shipping a branch as a PR.
allowed-tools: Bash(ccx:*, gh:*, jq:*, wlm:*, slop-cop:*, mktemp:*, bash:*, git:*), Read, Write, Edit, Glob, Grep, Agent, AskUserQuestion, SendMessage
---

# Open a PR

Opening a PR well is a research problem before a git problem. A reviewer decides in the first screenful whether the author knows the repo — the title grammar, the body shape, the commit subjects all signal it — so the work is: learn what this repo's maintainers write, then write that.

## Pick the depth first

**Express** is for "just open the PR", "just ship it", "get this in" — and for any change small enough that the research would cost more than the review it saves. Orient, write, ship, hand off the watch. Skip the style scout and its card, the voice calibration, and the prose gate. Do not ask whether express is wanted: the phrasing already said so, and confirming it is the delay the user was avoiding.

```bash
ccx vcs lane --json
ccx vcs diff
ccx vcs ship --no-watch --pr-title-file "$TITLE" --pr-body-file "$BODY"
```

The body still says what changed and why, in the repo's template when it has one, and the title still matches the grammar of the last few merged PRs — one `gh pr list --state merged --limit 5 --json title` read, not a scout. Express drops research, never the body: a bodyless PR is the one thing no lane ships.

**Full** is the rest of this file, and it earns its cost on a repo you do not own, on a change a maintainer has to be persuaded of, or the first time you open a PR anywhere. On a foreign repo the conformance and politeness passes are not optional even in express — a guest who skips them wastes the maintainer's round trip, not their own.

## Orient

The path matters here: three commands whose named output everything downstream references.

```bash
ccx vcs lane --json          # lane, branch, trunk, dirty, github.mine, downstack PRs and which lack bodies
gh repo view --json isPrivate,owner,viewerPermission,pullRequestTemplates,nameWithOwner,defaultBranchRef
ccx vcs guidelines           # CONTRIBUTING, PR template, code of conduct, issue config — prints the card path
```

Then `ccx vcs diff` for the change itself.

`ccx vcs lane` reports the lane — it doesn't choose it, and neither do you. `ccx vcs ship` selects jj, git, or gt at ship time, and a repo the user doesn't control silently falls off the gt lane, so write nothing that assumes a lane before ship reports one. `github.mine` is the ownership verdict; the test behind it and everything downstream of `mine: false` live in [reference/oss.md](reference/oss.md). Read the card `ccx vcs guidelines` wrote, then separate hard requirements from preferences — [reference/guidelines.md](reference/guidelines.md) has the tells, and the `gh api` fallbacks for a repo that publishes nothing.

## Learn the house style

On a familiar or owned repository, a quick `gh pr list --state merged --limit 5 --json title` is usually enough to match title grammar and body shape. On an unfamiliar or foreign repository where learning full house style pays off, check the per-repo style card cache:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-cache.sh" status <owner/name>   # fresh | stale:<reason> | missing
bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-cache.sh" path <owner/name>     # prints the cache dir
```

When `fresh`, read the cached card. When `stale` or `missing` and the repo warrants full style scouting, spawn `open-pr:pr-style-scout`:

```
Agent(subagent_type: "open-pr:pr-style-scout",
      prompt: "repo: <owner/name>\ncache: <dir>\nviewer: <gh login>")
```

The scout samples recent merged human PRs (filtering bots, AI-written PRs, and the viewer's own on foreign repos) and writes `<cache>/style.md` with per-axis confidence. Title grammar and body structure hold at any sample size; treat review tone and prose register at `confidence: low` as hints alongside the PR template and guidelines. See [reference/style-cache.md](reference/style-cache.md).

## Calibrate the voice (optional)

If the user has a local `wlm` profile and you want to match their voice on a longer PR body, read `wlm -p <profile> stylecard show` (`wlm profile list` lists profiles). Transfer the Never list and word choice whole, tone at half strength, and defer to the repo's own style card wherever the two disagree ([reference/voice.md](reference/voice.md)).

## Repos you don't control

`github.mine: false` changes the register and adds two passes before writing ([reference/oss.md](reference/oss.md)):

- **The politeness register** — direct about the change, deferential about the decision: numbers carry the claims, the maintainer keeps the calls that are theirs.
- **Standards conformance** — walk `ccx vcs diff` against the guidelines card and the checklist: scope, style, tests, docs, commit hygiene, diff size against the repo's merged-PR norm. Each miss is a fix, or a sentence in the body owning the deviation.
- **Issue-first** — when the guidelines card marks an issue as a hard requirement, search before opening: `gh issue list --repo <slug> --search "<keywords>" --state all`. No match → draft the issue, then put the draft in front of the user with `AskUserQuestion` — open as drafted / edit first / link an existing issue / skip the requirement deliberately — and act on their pick. Opening an issue publishes under the user's name on someone else's project; drafting doesn't.

## Write

Title, body, and commit subjects follow the style card at its stated confidence; the PR template, where one exists, is the body's skeleton. When watching the change work would show the reviewer something the diff and the example cannot, load the `demo` skill after ship to film it and add it to the body's example section, before or after the merge; a change a reviewer reads faster than they could watch gets no video. A number wherever an adjective would otherwise grade the change: a reviewer verifies "40ms off cold boot" and discounts "much faster".

<examples>
<example label="oversells">
"This PR massively improves config loading! Now it's way more robust."
Grades itself with adjectives the reviewer can't verify, in delight the format doesn't hold.
</example>
<example label="lands">
"Config loading no longer re-reads the file per key — one read at startup, 40ms off cold boot."
States the change and its measured effect; the reviewer verifies instead of trusting.
</example>
</examples>

Write the body and the title to files, never shell arguments — a body with backticks, `$`, or a code fence doesn't survive a command line intact, and a title is refused there for less (see Ship):

```bash
BODY=$(mktemp)
TITLE=$(mktemp)
```

The body is prose, so it takes the prose gate before it ships: `slop-cop check "$BODY" --lang=markdown`, triaging the flags rather than accepting all of them.

Commit messages get the same treatment: the card records this repo's subject grammar, its length, and which trailers its own merged commits carry — match those trailers and no others. On a repo whose history has no `Co-Authored-By: Claude` or `Generated with Claude Code`, a trailer announcing the tooling is the single line that makes a careful PR read as automated, and maintainers filter on it; on a repo whose history does carry them, keeping them is the convention.

## One stack per session

Related work from one session goes in one chained stack, never independent
siblings off trunk — even when the diffs are provably disjoint. "The files
don't overlap" is not a reason to split: siblings erase the review order a
chain states, and forfeit the mid-stack machinery — one restack carries an
amend through every branch above it, where siblings each rebase alone.
Chain in dependency order, what consumes above what it consumes; a lane
still in flight goes at the tip, so the finished branches below it never
get re-rebased under its churn. Mechanics in
[reference/stack.md](reference/stack.md).

A PR is a feature-sized unit of work. Follow-ups, fixes, and review
responses are commits on the open PR, never a stacked child. Ship them with
`ccx vcs ship`, adding `--amend` to fold into its commit or `--tip-only`
when only a stack's tip changed. Stack only when a parent must land before
other work can proceed, or when review needs the split. Push at coherent
checkpoints, never per edit, because each push supersedes the running
build and reruns CI and the review bots. Still push within the hour,
since origin is the backup.

## Ship

The flag combination is load-bearing:

```bash
ccx vcs ship --no-watch --pr-title-file "$TITLE" --pr-body-file "$BODY"
```

Write the title to a one-line file beside the body file and pass `--pr-title-file`, never an inline `--pr-title`. A worktree-isolated agent's Bash sandbox refuses any argument that pairs a quote with the word git or a shell name, such as `GitHub's ... git`, and a title in a file never reaches the command line. Ship takes the commit subject from that title and the commit body from the PR body, so `-m` is needed only for a subject that differs from the title.

`--no-watch` because ship's built-in watch blocks until CI concludes — right when you're waiting, wrong when the watch is about to be handed off. Ship owns PR create-and-update in every lane: a hand-rolled `gh pr create` alongside it produces a PR the gt lane cannot reconcile with its own stack.

On a PR that is already open, ship warns and keeps the title and body it has, so an amendment carries neither flag, and a PR whose text should change takes `--replace-pr-text`.

On the gt lane one submit can create several PRs, and every PR in the submit that has no body yet gets one. `--pr-title-file` and `--pr-body-file` repeat and scope by branch (`--pr-body-file <branch>=<path>`; a bare value applies to the tip); `ccx vcs lane --json` is what tells you which downstack PRs are bodyless.

A refusal is information, not a retry: `nothing to commit` means a prior ship already landed this; ship replays a gt `needs_restack` itself. When ship still refuses because a branch is off its parent or trunk moved, run `ccx vcs stack submit` (or hand the refusal verbatim to the stack's owner when another lane owns it), then re-run ship.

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

A teammate, an agent spawned into a team with a `name`, never spawns the
watcher: its own `Agent` call runs in the foreground and holds its turn open,
so it stops hearing messages until the watcher returns. It sends team-lead the
PR (number, url, head, branch, cache) with `SendMessage` and ends its turn.
Team-lead spawns the watcher as above with `reply_to: <the teammate's name>`
appended to the prompt, and the watcher's report wakes the teammate.

If you need to confirm that a watcher actually started its poll script (e.g., after a spawn error), `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-watch-armed.sh" "<cache>/pr/<number>.json" [timeout-seconds]` checks for the state file.

One watcher per PR — a second on the same PR would push over the first. Every report except `evicted` ends the watch; `SendMessage` by name resumes it for the next round. An `evicted: <reason> <detail>` message arrives mid-run and the watcher keeps watching for the caller to re-enqueue by label or in Graphite's UI. Push any fix before re-enqueueing; the caller decides when to re-enqueue.

### After a ready-to-merge report: `open-pr.on-ready`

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

Never label or open on the report alone. Under the `long-running` skill,
land by that skill's `reference/landing.md`; it owns the decision regardless
of the setting.

After adding the queue label to a PR whose watcher already reported `ready-to-merge`, resume that watcher by name so it watches the queue through green checks to a landing or a failure:

```
SendMessage(to: "pr-watch-<number>", message: "Queue label <label> added. Resume the queue watch on the same state file.")
```

Its report arrives as a notification mid-task — keep working until it does. When it reports a judgment call, it brings 2–4 options: route them to the user the way the ready report's question goes, because the watcher runs with no user attached — that's exactly why it hands the question to you.

## Cursor Cloud Agents

Inside a Cursor Cloud Agent, where `ManagePullRequest` and `cursor-subscriptions` are present, keep the research, template, house-style, and slop-cop passes intact and switch the ship and watch mechanics:

- Create and update PRs with `ManagePullRequest`, never `gh pr create` or `ccx vcs ship` PR creation. Commit on the feature branch, push with `git push -u origin <branch>`, then call `ManagePullRequest` with `action: "create_pr"`, `title`, `body`, `branch_name`, and `base_branch`. For an existing PR, call `action: "update_pr"` and pass `stack_on` when stacking. `ManagePullRequest` honors the repository's source-of-truth forge and records the PR on the agent.
- Skip `open-pr:pr-watcher` and `pr-poll.sh` loops. Subscribe through `cursor-subscriptions` using `subscribe_github_pr` for reviews, comments, and merge state and `subscribe_github_ci` for check runs and workflows, so GitHub events wake the agent without polling.
- Use `AskQuestion` wherever this skill names `AskUserQuestion` — issue-first drafts, `open-pr.on-ready`, and judgment calls.
- In Cursor IDE and `cursor-agent` on a local checkout without `ManagePullRequest`, run the standard `ccx vcs ship` flow above, resolve bundled scripts from `${CURSOR_PLUGIN_ROOT}/scripts/`, and use `AskQuestion` for user prompts.

## Offer the review in cc-review

Once the watcher is armed and you've reported the PR URL, check whether the user has cc-review:

```bash
command -v cc-review >/dev/null ||
  jq -e '.enabledPlugins["cc-review@cc-review"] == true' "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json" >/dev/null
```

On exit 0, put "Review #<number> in cc-review?" on the board with `cc-present` in that same turn and keep working, or where there is no board, ask it once nothing else is running: the watcher is running, and a pending `AskUserQuestion` would hold the session until the user answered, with the watcher's report waiting behind it. On a yes, invoke the `cc-review:start` skill with `--pr <url> --open`: its first step runs `cc-review start --pr <url> --open`, which loads the PR's stack and opens the review in the browser, and the rest of that skill drives the event loop. On a no, or when the check fails, skip it. Ask once per PR, never again on a re-ship. A background job under the `long-running` skill has no user to ask, so it skips the offer.

<success_criteria>
The PR is open when ship has reported branch, PR number, URL, and head sha, and exactly one watcher holds the watch. It's done well when the title, body, and commit subjects match the style card at its stated confidence; every hard requirement in the guidelines card has a disposition — met, or skipped by the user's explicit pick; the body fills the repo's template and passed a triaged slop-cop run; and on a foreign repo, the diff cleared the conformance pass before the body was written.
</success_criteria>

## Reference

- [reference/guidelines.md](reference/guidelines.md) — the guidelines card: what it aggregates, hard requirement vs preference, `gh api` fallbacks.
- [reference/style-cache.md](reference/style-cache.md) — cache layout, `style.md` frontmatter schema, staleness rules.
- [reference/voice.md](reference/voice.md) — the wlm transfer table and the no-profile fallback.
- [reference/oss.md](reference/oss.md) — ownership matrix, politeness register, CLA/DCO, the conformance checklist.
- [reference/stack.md](reference/stack.md) — one stack per session: chain order, sibling costs, mid-stack amend mechanics.
- [reference/merge-state.md](reference/merge-state.md) — merged vs abandoned on a queue lane: the closer-actor recipe and the trunk-history confirm.
- [reference/worktrees.md](reference/worktrees.md) — worktree isolation for parallel PR lanes.
- [reference/rebase.md](reference/rebase.md) — restack and rebase mechanics: conflicts and keeping the stack current.
- [reference/checks.md](reference/checks.md) — reading check state: buckets, required vs optional, rerun semantics.
