# The full lane

Read this when the change takes the full lane.

**Full** is the rest of this file, and it earns its cost on a repo you do not own, on a change a maintainer has to be persuaded of, or the first time you open a PR anywhere. On a foreign repo the conformance and politeness passes are not optional even in express — a guest who skips them wastes the maintainer's round trip, not their own.

## Orient

The path matters here: three commands whose named output everything downstream references.

```bash
ccx vcs lane --json          # lane, branch, trunk, dirty, github.mine, downstack PRs and which lack bodies
gh repo view --json isPrivate,owner,viewerPermission,pullRequestTemplates,nameWithOwner,defaultBranchRef
ccx vcs guidelines           # CONTRIBUTING, PR template, code of conduct, issue config — prints the card path
```

Then `ccx vcs diff` for the change itself.

`ccx vcs lane` reports the lane — it doesn't choose it, and neither do you. `ccx vcs ship` selects jj, git, or gt at ship time, and a repo the user doesn't control silently falls off the gt lane, so write nothing that assumes a lane before ship reports one. `github.mine` is the ownership verdict; the test behind it and everything downstream of `mine: false` live in [reference/oss.md](oss.md). Read the card `ccx vcs guidelines` wrote, then separate hard requirements from preferences — [reference/guidelines.md](guidelines.md) has the tells, and the `gh api` fallbacks for a repo that publishes nothing.

## Learn the house style

On a familiar or owned repository, a quick `gh pr list --state merged --limit 5 --json title` is usually enough to match title grammar and body shape. On an unfamiliar or foreign repository where learning full house style pays off, check the per-repo style card cache:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-cache.sh" status <owner/name>   # fresh | stale:<reason> | missing
bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-cache.sh" path <owner/name>     # prints the cache dir
```

When `fresh`, read the cached card. When `stale` or `missing` and the repo warrants full style scouting, spawn `open-pr:pr-style-scout`:

```
Agent(subagent_type: "open-pr:pr-style-scout",
      prompt: "repo: <owner/name>\ncache: <dir>\nviewer: <gh login>")
```

Pass a plain prompt with `repo: <owner/name>`, `cache: <dir>`, `viewer: <gh login>`. It writes the style card at <cache>/style.md, returning a four-line pointer — the PR bodies stay in this agent's context, never the caller's.

The scout samples recent merged human PRs (filtering bots, AI-written PRs, and the viewer's own on foreign repos) and writes `<cache>/style.md` with per-axis confidence. Title grammar and body structure hold at any sample size; treat review tone and prose register at `confidence: low` as hints alongside the PR template and guidelines. See [reference/style-cache.md](style-cache.md).

## Calibrate the voice (optional)

If the user has a local `wlm` profile and you want to match their voice on a longer PR body, read `wlm -p <profile> stylecard show` (`wlm profile list` lists profiles). Transfer the Never list and word choice whole, tone at half strength, and defer to the repo's own style card wherever the two disagree ([reference/voice.md](voice.md)).
