# Publish a retro

The initial retro PR includes what stops the incident, the owner's prevention
picks with owners and PR links or named follow-up lanes, and the follow-up
lanes themselves. Complete the board and Remediation in Phase 2 before
the prose and publication.

```bash
$TOOL publish <dir>
```

After the Phase 4 gates pass, `publish` fetches the docs repository's default
branch and rebases the retro branch onto it, so the cards count every retro that
landed first. A conflict confined to the two index pages takes the default
branch's copy; any other conflict aborts the rebase and exits nonzero. It then
runs the checkout's `sync-index.sh`, which regenerates both index pages' cards
from every `retro.json`. It commits only the retro directory and the two index pages
as `incident retros: 📝 <meta.title>`, then pushes with a lease. It edits the branch's
open PR and marks it ready, or opens a ready PR when the branch has none open, such as
a revision of a retro whose PR already merged.
The PR body contains the summary panels rendered as Markdown with gemini-4-argon's
text verbatim, plus the page URL from `CNAME`.

`publish` merges the PR itself, with the merge method the repository allows,
as soon as it is clean and every check is green. When another retro lands
first, the PR falls behind or fails its stale-cards check; the wait rebases,
resyncs the cards, pushes, and keeps waiting. It then waits for a
successful `github-pages` deployment to contain the merge commit. The site requires GitHub sign-in,
so the deployment record proves that the merged revision is served; an
anonymous fetch does not. On success, the last line is
`RENDERED: https://<CNAME>/incident-retros/<slug>/`, and the command exits 0.
For Forge-AI/design-docs, that page is on docs.poetic.design.

A failed check, a PR closed without merging, or a merged PR whose base branch lacks
this revision of the retro directory exits 1. After `--seconds`
(default 540), an unfinished wait exits 75 with an `AWAIT:` command. Run
that command to resume the wait:

```bash
$TOOL publish <dir> --await <pr-url> --seconds 540
```

The PR URL in `AWAIT:` is only an input to the wait command. Return only
the URL from `RENDERED:` as the final output and hand that URL to comms.
Every Slack or comms draft about the retro passes this check before posting:

```bash
$TOOL comms-check <draft-file> --url <rendered-url>
```

Use `-` for a draft on stdin. `comms-check` exits 1 if the draft contains
any `github.com/<owner>/<repo>/pull/<n>` or Graphite PR link, or omits the
rendered URL. Fix the draft and rerun the check before posting.

Move `meta.status` through this lifecycle:

- `ongoing` from intake through the live response, before prose drafting.
- `draft` while evidence and prose are incomplete.
- `in-review` when the strict checks pass and the retro is ready for comments.
- `reviewed` after the retro meeting confirms the record and action items.
- `resolved` after every action is `done` or `dropped`.

As actions land, add their pull requests or issues to `links[]`, mark the link that completes an action with `closes: true`, and rerun `links --fetch` before the next snapshot.
