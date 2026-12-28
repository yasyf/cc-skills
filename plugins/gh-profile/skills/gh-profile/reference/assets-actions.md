# Phase 4 — Assets & Actions (gated by intensity)

**Banner** *(fancy+, default-on)* — invoke the **gen-image skill** (a sibling
plugin in this marketplace; if it's not installed, install
`gen-image@skills` from marketplace `yasyf/cc-skills` or apply the no-banner
escape hatch):

```
banner --name $LOGIN --tagline "$TAGLINE" --variant both --out-dir $WORK/profile/assets/
```

It writes `assets/banner-dark.webp` + `assets/banner-light.webp`, each under
1 MiB. gen-image owns the key chain: `OPENAI_API_KEY` env → 1Password
`op read "op://OpenClaw/OpenAI API Key/notesPlain"` → codex `$imagegen`. If
the whole chain comes up empty, fall back to the typing-SVG-only hero —
**remove the `<picture>` block entirely** so nothing dangles. View both
banners with Read before accepting them.

**Workflows** *(fancy+)*:

```bash
$PROFILE render --target "$WORK/profile"
```

Copies the committed updater (`update_profile.py` plus its `summaries.py`
sidecar module and `summaries.config.json`) and `profile-snake.yml` and
`profile-refresh.yml` into `.github/`, substituting a random `{{CRON_MINUTE}}`
per file (no thundering herd) and failing on any leftover `{{...}}` token.
Prints `WROTE`/`SKIP` per file; `CONFLICT` writes nothing — resolve per file
or re-run with `--force`. Add-ons:

- `--with claude` *(if opted in)* — adds `profile-claude-refresh.yml` (daily;
  installs this plugin and `repo-summaries` fresh from the `skills`
  marketplace each run and runs `/gh-profile:refresh`, so the canonical
  instructions live here, not frozen into the profile repo) plus
  `PROFILE_GUIDE.md` at the repo root (per-user overrides only). Then set the
  secret:
  `gh secret set ANTHROPIC_API_KEY -R "$LOGIN/$LOGIN"` (CREATE: defer until
  the repo exists in Phase 5).
- `--with metrics` *(max only)* — adds `profile-metrics.yml`; needs a classic
  PAT as `METRICS_TOKEN` (`reference/actions.md` walks through both secrets).

**Writing section** — only with a real blog feed; wire `blog-post-workflow`
per `reference/blueprint.md` §8. No feed, no section.

**Exit criteria:** per the chosen intensity — banners exist and reviewed (or
escape hatch applied), `render` exited 0 with no `CONFLICT`, secrets set for
every opted-in workflow (or explicitly deferred to Phase 5 for CREATE).
