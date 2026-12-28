# Common issues

**`MISSING: gh` / `AUTH=missing`**: install gh (https://cli.github.com), then
`gh auth login`.

**Push rejected: refusing to allow an OAuth App to create or update workflow**:
the token lacks the `workflow` scope. Commonly a stale `GH_TOKEN` env var is
overriding the keyring — `unset GH_TOKEN`, then
`gh auth refresh -h github.com -s repo,workflow` and push again.

**Profile renders nothing**: the repo is private —
`gh repo edit "$LOGIN/$LOGIN" --visibility public --accept-visibility-change-consequences`
after confirming with the user.

**Snake / asset 404 right after setup**: expected — the `output` branch
exists only after the first workflow run; Phase 5 kicks and watches it.

**`NOMARKER <id>`**: that marker pair is missing or typo'd; the updater
touched nothing for that section. Restore the exact
`<!-- gh-profile:start:<id> -->` / `<!-- gh-profile:end:<id> -->` lines.

**Activity section stale or empty**: the Events API lags 30 s–6 h and only
covers 90 days. Quiet accounts render an empty digest — the 2-item rule then
omits the section, by design.

**Cron stopped after ~60 days**: GitHub disables scheduled workflows in
inactive repos — `gh workflow enable profile-refresh.yml -R "$LOGIN/$LOGIN"`
per workflow. Any push re-arms them too.

**Claude refresh run fails on auth**: the `ANTHROPIC_API_KEY` secret is
missing or expired — re-run the `gh secret set` walkthrough in
`reference/actions.md`.

**Activity/shipped lines lost their ` — summary` suffixes**: the summaries
sidecar ages out 10 days after its last `generated_at` bump, and the
mechanical refresh then renders plain lines — by design, so a dead Claude
workflow degrades instead of lying. Check
`gh run list -R "$LOGIN/$LOGIN" --workflow profile-claude-refresh.yml`;
the usual cause is the `ANTHROPIC_API_KEY` secret.

**User asks for github-readme-stats**: warn that the public instance is
rate-limited with outages; offer a self-hosted deployment
(`reference/widgets.md`) or the built-in `featured` section.

**`SCOPE_WORKFLOW=UNKNOWN`**: fine-grained token — gh can't report scopes.
If the push rejects workflow files, switch to OAuth (`gh auth login`) or
grant the token Workflows read/write.
