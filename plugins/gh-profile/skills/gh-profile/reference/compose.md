# Phase 3 — Compose

The keystone: the updater you run at compose time
(`templates/github/scripts/update_profile.py`) is the **same file** `render`
commits into the profile repo as `.github/scripts/update_profile.py`, where a
cron workflow runs it every 6 hours — first render == every cron render, by
construction.

Write `$WORK/profile/README.md` section by section per the **Content
blueprint** below (worked markup per section in `reference/blueprint.md`).
Rules:

- **Every fact traces to the dossier.** If a number, name, or date isn't in
  `dossier.json`, it doesn't go on the page.
- **Rewrite repo one-liners in the user's voice** — punchy, specific, theirs.
  Never copy `description` strings verbatim into prose.
- **Markers from day one.** Lay down all four marker pairs (empty interiors)
  in their blueprint positions, even in Annex mode.
- **Meta comment on line 1.** Choose gate thresholds now (defaults are right
  for almost everyone) and record them with intensity and skill version:
  `<!-- gh-profile:meta {"intensity": "fancy", "skill_version": "0.3.0", "min_stars_badge": 30, "min_contributions": 750, "shipped_window_months": 6} -->`
- **Run the updater once** so the dynamic sections render — gates included —
  through the same code path as cron:

```bash
UPDATER="python3 ${CLAUDE_PLUGIN_ROOT}/skills/gh-profile/templates/github/scripts/update_profile.py"
$UPDATER update --readme "$WORK/profile/README.md" --login "$LOGIN"
$UPDATER update --readme "$WORK/profile/README.md" --login "$LOGIN" --check   # idempotence: must exit 0
```

`WROTE` means sections populated; `NOMARKER <id>` means that pair is missing
or typo'd — fix and re-run (nothing was touched for that id).

- **Seed the summaries sidecar** so the activity and shipped lines launch
  with real summaries instead of bare event lines: write
  `$WORK/profile/.github/profile-summaries.json` following the sibling
  `refresh` skill (`${CLAUDE_PLUGIN_ROOT}/skills/refresh/SKILL.md`) — the
  shared schema, style core, and flattery law it points to, with the groups
  and raw-material recipes from
  `${CLAUDE_PLUGIN_ROOT}/skills/gh-profile/templates/github/summaries.config.json`
  (fetch commit subjects per push-repo, summarize releases from their real
  content, every word traceable, omit entries with uninformative material).
  Then re-run the updater + `--check`: the activity/shipped lines should now
  carry ` — ` suffixes and `--check` must still exit 0. Without the
  Claude-refresh opt-in the sidecar ages out after 10 days and lines degrade
  to plain — by design.

**Prose gates:** apply the **writing-docs** skill's voice to everything a
human reads, then `slop-cop check README.md` and triage — widget markup is
exempt, prose is not.

**Exit criteria:** README composed with all four marker pairs; summaries
sidecar seeded; updater run once (`WROTE`, no `NOMARKER`) and `--check` exits
0; slop-cop triaged.

## Content blueprint

Fixed order — omit sections (2-item minimum), never reorder. Worked markup
per section in `reference/blueprint.md`.

| # | Section | Source | Dynamic? |
|---|---|---|---|
| 1 | Header — banner `<picture>` dark/light **or** typing-SVG hero, never both | gen-image / interview tagline | static |
| 2 | Social badges — shields `for-the-badge`, max 5 | interview | static |
| 3 | Now — current-focus bullets; recent-activity digest in `<details>` beneath | interview + dossier | managed `activity` |
| 4 | Start Here — 3–5 flagship repos (pinned ∪ top-starred), gated star counts, punched-up one-liners | dossier | managed `featured` |
| 5 | More things I built — topic/language clusters, 4–8 per category | dossier | static prose |
| 6 | Recently shipped — dated release lines | dossier | managed `shipped` |
| 7 | Toolbox — skillicons grid (cap 16); language histogram in `<details>` beneath | dossier | managed `languages` |
| 8 | Writing — blog-post-workflow, **only if a feed exists** | feed | action-managed |
| 9 | `<details>` Random facts | interview | static |
| 10 | Footer — philosophy line + snake `<picture>` | interview + snake Action | static |

## Taste budget & flattery law

The anti-widget-soup law — every README obeys all of it:

- **≤ 1 animated element above the fold** (banner or typing-SVG, not both).
- **≤ 2 stat widgets total**, snake bottom-only.
- Every section clears a **2-item minimum** or is omitted entirely.
- **One emoji per heading**, at most.
- Personality lives in exactly four places: the tagline, the repo one-liners,
  the random facts, and the philosophy line. Everywhere else stays plain.

**Flattery law:** a number appears only if it impresses — hidden, never
explained. The gates make "no numbers" read as a style choice, not a gap.
Never invent a flattering substitute; the only options are show or hide.
