---
name: demo
description: Decide whether a short demo video would show a pull request's reviewer something its diff and example cannot, and when it would, record it once the PR is open and attach it where the repo keeps recordings, never holding the PR open or unmerged for it; and keep one live cc-ui demo page per project, with its latest video, a path to try it, an architecture diagram, and a card for each of its PRs, current as those PRs land. Use when writing a PR body for a change with visible behavior (a screen, a command and its output, a request and its response, a job's effect), after opening or merging such a PR, when a feature or tool spanning several PRs first becomes usable or gains a PR, and when the user asks for a demo, a video, a walkthrough, or how to try something.
allowed-tools: Bash, Read, Write, Edit, Skill
---
# Demo: show the change working

A reviewer trusts a change they have watched work, and the owner of a project
wants one place that shows what it does today and how to try it. A video is
worth making when watching the change shows something its diff and the PR's
example cannot, and every project keeps one live page. Both follow the PR:
open it, get it reviewed and merge it on the usual schedule, and add the demo
whenever it is ready, before or after the merge.

## When a video earns its place

Whether to film is the author's call. A video earns its place when the change
is behavior that unfolds over time or across steps, such as an interaction,
an animation, a flow through several screens, or output that streams, which
a screenshot, a before/after pair or a code example cannot carry. Skip it when
a reviewer reads the change faster than they could watch it.

<examples>
<example label="film it">
"Adds drag-to-reorder on the runs list."
The change is the motion: a still shows neither the drag nor the drop, so a
short video shows the reviewer what the diff cannot.
</example>
<example label="skip it">
"Fixes the wrong label in the runs list header."
A screenshot shows the fixed label at a glance, and a video would take longer
to watch than the change takes to read.
</example>
</examples>

## Record it

Film one path from the first action to the visible result, short enough to
watch in full, with a caption or chapter per step when there are several.

| Surface | Recorder |
| --- | --- |
| A page in a browser, local or deployed | `agent-browser record start demo.webm <url>`, drive the page, then `agent-browser record stop` |
| A CLI or terminal flow | the `cli-demo` skill, whose animated SVG links like an image |
| A desktop app or any surface the repo films its own way | the recorder its `AGENTS.md` or PR skill names |

When the repo's CI already records the change, link that recording instead of
filming it again.

Film a test account and fixture data only: never production, a real
customer's or team's name, a secret, or a token on screen, since a recording
travels further than the PR. A take that hits an error, a refusal or a hang is
a bug report: fix it or report it, then film the working path.

## Attach it to the PR

Where a recording lives is the repo's choice, named in its `AGENTS.md` or PR
skill.

- When the repo names an attach command or host, upload the file there and
  put the link on its own line in the body's example section (`## Show me`, or
  whichever section the repo's PR template uses to show the change) as a bare
  URL with a caption under it, so a PR card that embeds that section's media
  can play it. An attach command that writes the link itself does this step;
  otherwise edit the open or merged PR's body in place with `gh pr view <n>
  --json body -q .body > body.md` and `gh pr edit <n> --body-file body.md`.
- When the repo names none, the recording stays a local file and nothing is
  uploaded: no release asset, no commit to the branch, no other host. Add it
  to the project's demo page, whose `cc-present show` serves local media, and
  write one line in the example section saying a recording exists and that the
  project's demo page shows it.

## Keep the project's demo page

A project is a body of work toward one outcome, such as a feature or a tool,
usually spanning several PRs. Build its page without being asked once the
project first does something a person can try, and update it in the same turn
one of its PRs lands.

Read [demo-page.md](reference/demo-page.md) when you build or update a project's demo page: the cc-ui blocks it carries, a worked JSON example, and where its source is kept and how to show it.
