# Terminology

- **Profile repo** — the public repo named exactly the user's login
  (`<login>/<login>`); its README renders on the profile page. A private one
  renders nothing.
- **Dossier** — the normalized JSON harvest of the user's GitHub data
  (`reference/data.md` has the schema). The single source of truth: every
  name, number, and date on the page must trace to it.
- **Managed section** — a block delimited by `<!-- gh-profile:start:<id> -->`
  / `<!-- gh-profile:end:<id> -->` with ids `featured`, `shipped`, `activity`,
  `languages`. The committed updater owns and rewrites the interiors every
  cron run; everything outside is **sacred content** it never touches, byte
  for byte.
- **Intensity** — how fancy: `polished`, `fancy` (default), `max`. See
  Intensity levels below.
- **Flattery gates** — pure threshold checks: a stat renders only when it
  impresses. Defaults: star counts at ≥ 30 stars, contribution total at
  ≥ 750/yr, releases within 6 months. Hidden numbers are never explained.
- **Meta comment** — README line 1: `<!-- gh-profile:meta {json} -->`,
  recording intensity, skill version, last refresh, and the gate thresholds
  (`min_stars_badge`, `min_contributions`, `shipped_window_months`).
  Thresholds persist; verdicts are re-judged against fresh data every run —
  a star count appears by itself the day a repo crosses 30.
- **Summaries sidecar** — `.github/profile-summaries.json`: Claude-written
  one-line summaries keyed by event (`PushEvent:owner/repo`) and release
  (`repo@tag`). The updater appends them to activity/shipped lines while the
  file is fresh (≤ 10 days old); absent or stale, lines render plain. The
  machinery comes from the **repo-summaries** plugin (a sibling in this
  marketplace): its `summaries.py` template is committed next to the updater,
  which imports it, and `.github/summaries.config.json` describes the groups.
  The sibling `refresh` skill (the daily Claude workflow) maintains the
  sidecar; this skill seeds it at compose time.

## Reference map

Read these on demand — each is self-contained:

- `reference/blueprint.md` — the 10-section house style with worked markup
  per section, and where each managed marker lives.
- `reference/widgets.md` — the vetted widget catalog: exact URL forms, the
  green/red-light reliability table, the dark/light `<picture>` pattern.
- `reference/actions.md` — each workflow explained (triggers, secrets,
  seeding, output-branch snake mechanics) plus the `ANTHROPIC_API_KEY` and
  `METRICS_TOKEN` walkthroughs.
- `reference/data.md` — the dossier JSON schema, the verbatim gh commands
  with `--cache` flags, and flattery-gate semantics with threshold defaults.

