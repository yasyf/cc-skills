---
name: gh-profile
description: Create or non-destructively refresh a fancy GitHub profile README — the special <username>/<username> public repo that renders at github.com/<username>. Driven by real GitHub data (repos, stars, pinned items, languages, releases, recent activity), never invented; marker-delimited sections stay fresh via a committed cron updater, flattery gates hide numbers that don't impress, and the default "fancy" intensity adds an AI banner (dark/light), snake animation, and cron Actions. Use when asked to "make my GitHub profile fancy", create/update/refresh a profile README, set up the github.com/<me> page, or work on the <username>/<username> repo.
allowed-tools: Bash(gh:*, git:*, python3:*, uv:*, mktemp:*, op:*, ls:*, cat:*, curl:*, open:*), Read, Write, Edit, Glob, Grep
---

# Fancy GitHub Profile README

Build the page that renders at `github.com/<login>` from the user's **real**
GitHub data — repos, stars, pinned items, languages, releases, recent events —
styled creative-and-fancy by default, with cron GitHub Actions that keep the
dynamic sections fresh without Claude. The whole skill is driven by a single
command:

```bash
PROFILE="python3 ${CLAUDE_PLUGIN_ROOT}/skills/gh-profile/scripts/profile.py"
$PROFILE preflight | harvest [--login X] [--out F] | render --target DIR [--with metrics,claude] [--force]
```

Work the phases below in order. Each ends with an **Exit criteria** line —
don't advance until it holds.

## Phases

| To | Run | Read first |
| --- | --- | --- |
| Look up a term (dossier, managed section, flattery gates, meta comment, sidecar) | none | [terminology.md](reference/terminology.md) when a term or page is unfamiliar |
| Phase 0: check auth and scopes, pick the mode | `$PROFILE preflight` | [preflight.md](reference/preflight.md) for the output keys, a `MISSING` line and the mode table |
| Phase 1: harvest the dossier and show the user what it says | `$PROFILE harvest --out "$WORK/dossier.json"` | [harvest.md](reference/harvest.md); [data.md](reference/data.md) for the dossier schema, gh commands and gate semantics |
| Phase 2: run the single interview round | `AskUserQuestion` | [interview.md](reference/interview.md) for the questions and the UPDATE variants; [intensity.md](reference/intensity.md) when choosing an intensity |
| Phase 3: compose the README, run the updater, seed the summaries sidecar | `update_profile.py update --readme "$WORK/profile/README.md" --login "$LOGIN" [--check]` | [compose.md](reference/compose.md) for the rules, section order and taste budget; [blueprint.md](reference/blueprint.md) for section markup |
| Phase 4: banner and workflows | gen-image `banner`, `$PROFILE render --target "$WORK/profile" [--with claude,metrics]` | [assets-actions.md](reference/assets-actions.md); [widgets.md](reference/widgets.md) before adding any widget; [actions.md](reference/actions.md) for a workflow or secret |
| Phase 5: commit, push, seed the workflows, check the render | `git -C "$WORK/profile" push`, `gh workflow run`, `gh run watch` | [push-verify.md](reference/push-verify.md) once the user has confirmed the diff |
| Work around a blocked step (no key, no Actions, thin dossier, markers declined) | none | [intensity.md](reference/intensity.md#escape-hatches) |
| Fix an error, a rejected push, or a stale or empty section | none | [troubleshooting.md](reference/troubleshooting.md) |

## Hard rules

The profile's prose runs on gemini-4-argon: the session hands the facts to
`gemini -m gemini-4-argon --skip-trust -p` and lands the reply verbatim, never to codex or
a Claude writer.

`LOGIN` comes from preflight — **never ask the user for their username**.

Set up the workspace — always a temp dir, always `git -C` (never `cd`):

```bash
WORK=$(mktemp -d)
gh repo clone "$LOGIN/$LOGIN" "$WORK/profile"     # UPDATE modes
git init -b main "$WORK/profile"                  # CREATE
```

CREATE defers `gh repo create` to Phase 5 push time — nothing public appears
until the content is ready.

**Stat-widget gate:** trophies and metrics render only when the numbers
flatter — a C-rank trophy case hurts more than it helps; skip and say so.
Hard rule: **never embed the public Vercel instances of github-readme-stats,
github-profile-trophy, or github-readme-activity-graph** (rate-limited, with
outages as of Jan 2026). Actions-generated or static (shields.io,
skillicons.dev) only; the `featured` section already covers the stats-card
use case. Full green/red-light table: `reference/widgets.md`.

1. **Show the diff, always.** `git -C "$WORK/profile" diff` (CREATE: the full
   README and file list). State which managed sections changed. On a
   data-only UPDATE run, state — and verify in the diff — that **zero bytes
   outside marker interiors changed**. The user confirms before push,
   **always**.
2. **CREATE only:** now make the repo public and wire the remote:

   ```bash
   gh repo create "$LOGIN" --public --description "GitHub profile"
   git -C "$WORK/profile" remote add origin "https://github.com/$LOGIN/$LOGIN.git"
   ```
