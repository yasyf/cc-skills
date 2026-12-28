# Live incident

At intake, use the incident skill's `state.json` and `slack-log.jsonl` under
`<incident-dir>`. Set `state.retro_slug` to the incident date plus three to
six plain words before scaffolding.

```bash
$TOOL live init <incident-dir> --docs <design-docs-checkout>
```

`init` creates `incident-retros/<slug>/` with `meta.status: "ongoing"`,
records the slug in state, and runs the checkout's
`.claude/skills/update-design-docs/scripts/sync-index.sh`, which regenerates
both index pages' cards from every `retro.json`. It deletes the starter
`summary.html`, so the page opens on the live summary rather than a
placeholder deck. It makes no commit or pull request. Open and merge the shell PR once, with the retro
and both cards in its first commit. Share the resulting page URL as the
incident's status link. Pages deploys only from `main`, about 10 minutes
after merge; that delay applies to the shell, not to each live update.

Run sync on every change to `state.json` or `slack-log.jsonl`:

```bash
$TOOL live sync <incident-dir> --docs <design-docs-checkout>
```

`sync` derives the timeline, windows, causes, actions, and Slack snapshots,
snapshots the `state.notebook` Datadog notebook with `DD_API_KEY` and
`DD_APP_KEY`, writes `summary` from the title, monitors, `severity`,
`commander`, and `status`, updates `live.updatedAt`, and force-pushes
`retro.json`, `evidence/slack/` and `evidence/datadog/` to `live/<slug>`. The checkout's HEAD and index stay in place. Use
`--no-push` to write and check locally. `--notebook-snapshot <path>` publishes
an existing `ir.notebook/1` snapshot of that notebook instead of
fetching it, so a sync with no Datadog keys still works. No live command calls a model;
do not run `prose` or draft narrative while the incident is ongoing.

Every live push must pass `check`; `sync` runs it first, and an error
blocks the push.

While status is `ongoing` and `live.source` is set, the page polls that
branch through the GitHub contents API every 30 seconds. It uses the token
from `ai.json`, redraws on a changed SHA, and preserves scroll position and
open disclosures. A pulsing Live pill marks the page; five minutes without
an update shows a staleness warning. A failed fetch uses the merged record.

The live view groups the timeline into chapters in the browser. Each time the
timeline changes, the page sends its entries and the last chapters to the model
named in `ai.json` and takes the answer only when every chapter starts at an
entry, in time order; a failed or refused call keeps the last grouping. Without
a model, chapters follow the milestones in `timestamps`, with a new chapter
after 15 quiet minutes. The keeper writes no chapters.

At all-clear, sync the final state and stop the updater before finalizing:

```bash
$TOOL live finalize <incident-dir> --docs <design-docs-checkout> \
  --tags "migration,release-pipeline"
```

`finalize` removes `live.source`, sets `meta.status` to `draft`, and fills an
unset `timestamps.resolved` from `state.all_clear_at`. Supply two to six topical
tags; the draft requires them. It changes local files and runs `check`.
Continue through Gather, Draft, Evidence, Check, and Publish in the same
directory and at the same URL. gemini-4-argon writes all prose from this point on
through `retro.py prose --detach`. The published draft no
longer polls the live branch.

An unattended updater adds `--push` to finalize. Nobody reloads the merged
shell, so the draft goes to `live/<slug>` through the same gate as `sync`. A
page still open adopts the draft and stops polling.

The sticky time scrubber under the title block shows the page as of a chosen
instant. Drag its playhead, step between events with the left and right
arrows, or select Live/Now to reset. Link to an instant with `?at=<iso>`.
The existing `?since=` revision-diff parameter is separate and unchanged.

Actions and hypotheses replay only with `history`; causes appear at their
`identifiedAt`. Without those fields, entries show their current state with
a muted "no time data" mark. See [reference/components.md](components.md#the-time-scrubber).
