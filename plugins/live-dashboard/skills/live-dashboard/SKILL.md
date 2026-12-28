---
name: live-dashboard
description: Assemble, serve, and keep live a dashboard built for the task at hand from typed components - PRs waiting for review, stack landing previews, Slack test threads with the bot's response times, latency percentiles, design-doc gates, Datadog monitors, cci lanes - plus local components written for this one job. Use when a drive, release, live test, incident, sweep, or review needs a page the owner can watch, or when the owner asks for a dashboard, a status page, or "show me where this stands".
---

# Live dashboard

A dashboard is one directory. `context.json` holds the facts every card binds from,
`layout.yaml` says which cards show and where, and `components/` holds the components
written for this job alone. The server reads all three, runs each card on its own
cadence, and serves the page on a port derived from the dashboard's id, so the link
survives restarts.

Pick the cards for the task. A preset is a starting point, and the owner's question is
the spec. A drive that waits on review leads with the review queue and what an
approval lands. A live bot test leads with the test threads and the bot's latency
percentiles. When no built-in answers the owner's question, write a local component.

## Start one

`live-dashboard` is the plugin's `bin/` entry point.

```bash
live-dashboard init --dir ~/.claude/scratch/bot-test/dashboard --preset live-test --title "Bot latency"
live-dashboard check --dir ~/.claude/scratch/bot-test/dashboard
live-dashboard start --dir ~/.claude/scratch/bot-test/dashboard
```

`init` copies a preset into `layout.yaml` and writes a minimal `context.json` when none
exists. `start` prints the link to give the owner; it is the tailnet URL when Tailscale
runs.

Presets: `drive`, `pr-review`, `live-test`, `incident`, `sweep`, `design-doc`,
`release`.

## More pages

| To | Run | Read first |
| --- | --- | --- |
| Use any other command or flag | `live-dashboard status --dir D`, `card`, `snapshot`, `new`, `stop` | [commands.md](reference/commands.md) when you need a command or flag beyond `init`, `check` and `start` |
| Write or edit the layout | `live-dashboard check --dir D` | [layout.md](reference/layout.md) when you write `layout.yaml`, set a card's keys, or bind a parameter |
| Explain a stale, hung or failing card | `live-dashboard status --dir D` | [engine.md](reference/engine.md) when a card reads stale or hung, a payload drops, or a section repeats a heading |
| Show the board from Cursor | `live-dashboard snapshot --dir D` | [cursor.md](reference/cursor.md) when you run in Cursor IDE or a Cloud Agent, or `live-dashboard` is not on `PATH` |

## Never on the board

The owner reads the page on a phone, through a tailnet link, often beside other people.
These never reach a payload, a card title, a banner, or a note:

- Secrets: keys, tokens, passwords, cookies, signed URLs. The secret scan below drops
  most, but a component must never read one into a row in the first place.
- PR bodies and review comment text. Link the PR and show its state instead.
- Raw log lines. `log-matches` counts named patterns and dates the newest match.
- Slack message text. `slack-feed` shows who posted, when and how fast, and links the
  message, and the words stay in Slack.
- Customer data and anything copied out of a production database.
- Internal identifiers: session UUIDs, Orca dispatch ids, task-list paths. Cards name the
  lane, the task, or `root`.
- Status in the banner. A banner states a standing fact; a status line a source can
  compute goes stale the minute it is written.

A card that needs one of these links to where it lives.

## Read next

| Page | Open it when |
|---|---|
| `reference/picking.md` | Choosing the cards for the owner's question and laying them out |
| `reference/catalog.md` | Looking up a built-in's payload, cadence, and parameters |
| `reference/authoring.md` | Writing a local component or a pack |
| `reference/keeping-live.md` | Keeping the layout honest over the task's life, or briefing the curator desk |
| `reference/release.md` | Reading what the `release.*` cards compute |
