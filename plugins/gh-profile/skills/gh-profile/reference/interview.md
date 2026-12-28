# Phase 2 — Interview (the only decision phase)

One `AskUserQuestion` round, every question pre-filled from the dossier as
confirm-or-correct:

- **Tagline** — draft 2–3 options from their bio and top repos.
- **Now / current-focus bullets** — drafted from the last 90 days of events.
- **Badge links** — multiSelect, prefilled from `user.blog`, `user.company`,
  and obvious socials; max 5.
- **Fun facts** — optional; skip the section entirely if they pass.
- **Philosophy / footer line** — one sentence they'd put on a t-shirt.
- **Intensity** — `polished` / **`fancy` (default)** / `max`.
- **Claude-refresh opt-in** — default **off** (needs an `ANTHROPIC_API_KEY`
  repo secret — real friction). Daily pass via `claude-code-action@v1` that
  installs this plugin fresh from the marketplace and runs the sibling
  `refresh` skill: commit/release summaries on the activity and shipped
  lines, prose refresh when activity warrants it; `reference/actions.md`.

**UPDATE-managed re-run:** collapse the round to one question — "refresh data
only, or revisit voice/intensity?". Data-only means no interview and no prose
edits.

**UPDATE-foreign adds a migration choice:**

- **Annex (default)** — keep every byte of their prose; insert marker-wrapped
  data sections around it.
- **Remix** — full blueprint restructure; their old prose pre-fills the
  interview defaults; full diff shown in Phase 5; the old version stays in git
  history.
- **Sections-only** — render the managed sections into a scratch file for them
  to splice by hand; push nothing.

**Exit criteria:** every answer recorded; intensity fixed; for UPDATE-foreign,
the migration choice fixed.
