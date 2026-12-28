# Phase 5 — Push & verify

Read this when the user has confirmed the diff; steps 1 and 2 are in the [hard rules](../SKILL.md#hard-rules).

   Then set any deferred secrets from Phase 4.
3. **Commit and push immediately** (commit+push+verify is one atomic step)
   with `git -C "$WORK/profile"`:
   - CREATE: `feat: bootstrap GitHub profile README`, then `push -u origin main`
   - UPDATE: `chore: refresh profile README sections`, then `push`
4. **Seed the workflows** *(fancy+)* — cron hasn't fired yet, so kick each
   installed workflow and watch it to green (full loop in
   `reference/actions.md`):

   ```bash
   gh workflow run profile-snake.yml -R "$LOGIN/$LOGIN"   # ditto profile-refresh.yml
   sleep 5   # dispatched runs take a moment to appear
   run_id=$(gh run list -R "$LOGIN/$LOGIN" --workflow profile-snake.yml -L 1 --json databaseId -q '.[0].databaseId')
   gh run watch "$run_id" -R "$LOGIN/$LOGIN" --exit-status
   ```

   Then confirm the snake landed:
   `gh api "repos/$LOGIN/$LOGIN/contents/github-snake.svg?ref=output" -q .name`.
5. **Render check:** `gh api "repos/$LOGIN/$LOGIN/readme" -H "Accept: application/vnd.github.html"`
   must return rendered HTML. Then extract every image URL from the raw
   README — `src="https://..."` attributes and `![...](https://...)`
   markdown — and `curl -sIL -o /dev/null -w '%{http_code}'` each: **all must
   be 200** (catches typo'd skillicons names). Relative srcs (`assets/...`)
   check via `https://raw.githubusercontent.com/$LOGIN/$LOGIN/main/...`.
6. Finish with `open "https://github.com/$LOGIN"` so the user sees the live
   page.

**Exit criteria:** pushed; seeded runs green and the snake SVG on the
`output` branch; every image URL returns 200; profile page opened.
