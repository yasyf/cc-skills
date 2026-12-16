---
name: show
description: Choose the right surface before delivering anything to the human — plain prose, `AskUserQuestion` or `AskQuestion`, a cc-ui page, a static Artifact page or Cursor Canvas (`WriteCanvas`), a live cc-present board, or a demo of a change — and present instead of dumping walls of text. Use when about to deliver findings, a review, a report, a comparison, a plan, or a set of options; when the user says "show me", "present this", or "which one"; or at any moment the response is about to exceed a screen of structured text.
---

# Show: pick the surface before you deliver

Presenting is the default for structured deliverables, not a special occasion. A
wall of text asks the human to be the renderer; a surface does that job for them
and hands back structure — a click, a pick, a verdict — instead of prose you must
re-parse. One deliverable, one surface. Chat prose is for answers, not artifacts.

## The dispatch

Classify the deliverable first; the surface follows.

| Deliverable | Surface | How |
|---|---|---|
| Direct answer, linear reasoning, fits in about a screen | Chat prose | Write it and stop. No surface beats a good paragraph. |
| One decision, 2–4 discrete options, nothing to inspect | `AskUserQuestion` / `AskQuestion` | Concrete picks, related questions batched into one call. Use `AskUserQuestion` in Claude Code (with option previews for visual picks) and `AskQuestion` in Cursor. |
| Read-only: a report, comparison, walkthrough, status of several things, architecture overview, or data visualization | cc-ui page, else a static Artifact page / Cursor Canvas (`WriteCanvas`) | In Claude Code, write a bare cc-ui document from its kinds (story, compare, before_after, table, diagram, chart, path, change, custom) to a file, run `cc-present show <file>`, and give the reader the link it prints. When the content needs a design those kinds lack, load `artifact-design` first (bundled — it calibrates visual treatment), write HTML, and publish with the Artifact tool (plus `dataviz` for charts). In Cursor IDE and Cloud Agents, read the `canvas` skill and publish a self-contained React app with `WriteCanvas`. |
| A change or project to demonstrate: what it does, how to try it, how its parts fit | The project's cc-ui page, with a demo video when watching shows more than the page can | Defer to the `demo` skill: it decides whether a video helps the reviewer, attaches it where the repo keeps recordings, and keeps the project's page current. |
| Per-item human verdicts: approve N items, pick between drafts, give structured feedback, gate a sign-off | cc-present live board | Defer wholly to `cc-present:present`: compose typed JSON blocks (never hand-written HTML). In Claude Code, serve on localhost with channel events; in Cursor IDE, render in the `cc-present` MCP App inline in chat; on Cursor Cloud Agents, run the `cc-present` daemon with its Slack mirror and steer API. |

## Tie-breakers

- More than a screen of structured text wants a page, not prose.
- Three or more items each needing its own verdict want a board, not AskUserQuestion.
- Options whose tradeoffs deserve annotation want board choice blocks; four or fewer simple options stay AskUserQuestion.
- A mid-task micro-confirmation stays AskUserQuestion. Never spin up a board for one yes/no.
- The user asked for plain text? Plain text. Their instruction beats this skill.

The read-only/interactive line is the load-bearing one: the moment the human must
*decide something per item*, a static page stops being enough — decisions typed
back into chat ("card 14, option B") are the failure mode this skill exists to end.

## Dependencies

`artifact-design` and `dataviz` ship inside Claude Code; invoke them with the
Skill tool, nothing to install. The board and cc-ui page surfaces need the cc-present plugin —
if `cc-present:present` is not in your skill list, install it:

```
claude plugin marketplace add yasyf/cc-present
claude plugin install cc-present@cc-present
```

(Settings-file equivalent: `extraKnownMarketplaces: {"cc-present": {"source": {"source": "github", "repo": "yasyf/cc-present"}, "autoUpdate": true}}` plus `enabledPlugins: {"cc-present@cc-present": true}`.) If it cannot be installed, degrade deliberately: an Artifact page (or Cursor Canvas) carries a page's or board's content and `AskUserQuestion` or `AskQuestion` collects the verdicts.

## Cursor (IDE, Cloud Agents, cursor-agent)

In Cursor IDE, use `WriteCanvas` for read-only reports, comparisons, architecture overviews, and data visualizations; `AskQuestion` for one-shot 2–4 option choices; and the `cc-present` MCP App inline in chat for per-item interactive verdicts.

On Cursor Cloud Agents, use `WriteCanvas` for standalone read-only reports and visualizations, `AskQuestion` for blocking decisions, and the `cc-present` daemon with its Slack mirror and steer API for per-item verdicts. When `cc-present` is unavailable, publish the content in `WriteCanvas` and collect decisions with `AskQuestion`.

In `cursor-agent` CLI there is no inline Canvas pane. Stay in concise prose and `AskQuestion`, or share a local `cc-present` URL when the daemon is running.

Per-surface mechanics live in [reference/surfaces.md](reference/surfaces.md).

## Anti-patterns

- Three or more options as numbered prose ending "which one?" — that was a board, or AskUserQuestion when the options are simple.
- A report written to a scratch `.md`/`.html` with "open it and let me know" — that was a cc-ui page, or an Artifact page when its design needed one.
- Re-listing in chat what the board or page already shows — link it, don't mirror it.
- Two surfaces carrying one deliverable. Pick one.
- Parking on a board waiting for clicks — the loop is live; keep working.
