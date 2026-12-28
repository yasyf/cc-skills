# ![cc-skills](docs/assets/readme-banner.webp)

**The twelve skills Claude Code forgot to ship.** cc-skills is a plugin marketplace where one add covers second opinions, repo scaffolding, animated CLI demos, and image gen; each plugin installs on its own.

[![Claude Code marketplace](https://img.shields.io/badge/claude--code-marketplace-blueviolet)](https://code.claude.com/docs/en/plugin-marketplaces)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

## Get started

```text
/plugin marketplace add yasyf/cc-skills
```

That one add registers the marketplace as `skills`. Pick plugins from the `/plugin` browser, or install one directly:

```text
/plugin install repo-bootstrap@skills
```

Driving with an agent? Paste this:

```text
/plugin marketplace add yasyf/cc-skills
/plugin install codex@skills
/plugin install repo-bootstrap@skills
/plugin install cli-demo@skills
```

---

## Use cases

### Catch LLM prose tells before they ship

You stopped noticing the hedge stacks, em-dash pileups, and `delve`s in your own READMEs and PR descriptions months ago. Install the canonical plugin from [yasyf/slop-cop](https://github.com/yasyf/slop-cop) (`/plugin marketplace add yasyf/slop-cop`, `/plugin install slop-cop@slop-cop`) and ask:

```text
Run slop-cop on README.md
```

The canonical `slop-cop@slop-cop` plugin runs the prebuilt `slop-cop` binary and reports each violation with its line and rule. A `SessionStart` hook fetches the binary, so no Go toolchain is required. Report-only by default; it rewrites only when you ask.

### Scaffold a Python, Go, or Swift repo with docs, hooks, and releases wired in

Every new repo means re-deriving the same conventions by hand, from agent docs and Claude Code settings to lint config and a release pipeline. With repo-bootstrap installed, ask:

```text
Bootstrap a new Python CLI repo called trimmy, with docs and PyPI releases
```

One pass renders `AGENTS.md`, Claude Code settings, guard hooks, brand images, and a uv Python layer with Click, pytest, ruff, and ty, plus a Great Docs site and tag-driven PyPI trusted publishing wired in. The Go and Swift layers ship Homebrew releases the same way.

### Record an animated SVG terminal demo of your CLI

Hand-typed demo GIFs lie, and they go stale the first time your output changes. With cli-demo installed, ask:

```text
Record an animated terminal demo of `trimmy --help` for the README
```

The skill writes a `.tape` script, renders it with `evp`, inspects still keyframes, and refines in a loop. On Linux x86_64 the render runs natively; on macOS/ARM it runs under Docker `linux/amd64`. Only the exported SVG is committed, and rerunning the skill regenerates it when the output drifts.

---

## Plugins

The table below is the full catalog; each plugin's own README covers install, prerequisites, example prompts, and what it ships.

| Plugin | What you get |
|---|---|
| [slop-cop](https://github.com/yasyf/slop-cop) | Catches LLM prose tells in any file, from filler intensifiers to negation pivots. Retired from `@skills`; install the canonical `slop-cop@slop-cop` plugin from [yasyf/slop-cop](https://github.com/yasyf/slop-cop). |
| [codex](plugins/codex) | A second opinion from OpenAI's Codex CLI when you're stuck, plus image generation via its `$imagegen` skill. Needs `codex` on `PATH`. |
| [open-pr](plugins/open-pr) | Opens pull requests matched to the repo's merged PR history and contribution guidelines, then watches CI and bot reviews in the background until the PR is ready to merge. Needs `ccx`, `gh`, `jq`, and the `captain-hook` plugin. |
| [repo-bootstrap](plugins/repo-bootstrap) | A new repo with agent docs, guard hooks, brand images, and opinionated Python, Go, or Swift layers, scaffolded in one pass. |
| [llm-prompts](plugins/llm-prompts) | Research-backed prompt-writing guidance, refreshed with current per-provider model behaviors. |
| [writing-docs](plugins/writing-docs) | Diataxis modes, a technical-builder voice, and the README skeleton this file follows. |
| [gen-image](plugins/gen-image) | Mascot logos, README banners, social cards, and illustrations, compressed locally to under 1 MiB. Needs an `OPENAI_API_KEY`. |
| [gh-profile](plugins/gh-profile) | A fancy GitHub profile README built from your real repos and activity, kept fresh by cron Actions. |
| [repo-summaries](plugins/repo-summaries) | A Claude-written summaries sidecar that turns real commit and release data into one-line suffixes. |
| [cli-demo](plugins/cli-demo) | Animated SVG terminal demos via `evp`. Write a tape, render, inspect keyframes, refine. |
| [agent-browser-with-cookies](plugins/agent-browser-with-cookies) | Authenticated `agent-browser` sessions off your local browser login, one Touch ID tap. macOS only. |
| [long-running](plugins/long-running) | Run a long drive as two Claude Code sessions: a communicator that acks you within seconds and writes everything you see, and a coordinator that turns each order into a background agent shipping it end to end while one watcher turns CI, merges, taps, and promised times into events. |
| [live-dashboard](plugins/live-dashboard) | A live dashboard assembled per task from typed components, with built-ins for the PR review queue, Slack test threads, bot latency percentiles, and design gates, plus local components written for the job at hand. |
| [show](plugins/show) | Picks the right delivery surface for a deliverable, whether prose, AskUserQuestion, a cc-ui page, an Artifact page, or a live cc-present board. |
| [demo](plugins/demo) | Records a demo video when watching a change shows its reviewer more than the diff can, attaches it without holding the PR, and keeps one live cc-ui demo page per project with the video, a path to try it, a diagram, and its PRs as cards. |
| [design-doc](plugins/design-doc) | An assumptions-first design method with stable-ID registers and question rounds, shipped as an interactive doc with a drawn system card, readable citations in parentheses, claim-first numbers tables, source previews on every cited path and line, declared components, PR links with live GitHub state, an interview replay, and a whole-document assistant with grounded follow-ups behind a deployed key, plus a PDF. Needs Chrome for the PDF step. |
| [incident-retro](plugins/incident-retro) | Incident retrospectives as an interactive page rendered from one canonical `retro.json`: outage windows and time-to-detect, mitigate, and resolve tiles derived from timestamps, a swimlane timeline with Slack quotes, root and contributing causes with evidence, action items with live GitHub state, committed Datadog notebook and monitor snapshots drawn in the page, reader comments, an in-page assistant, and a Google Docs postmortem importer. Shares its assistant, link chips, and component kit with design-doc. Needs Chrome for render checks and the PDF. |
| [cc-context](https://github.com/yasyf/cc-context) | Compact codebase-context tools, `ccx` over semble and tilth. Lives in its own repo, installs from this marketplace. |

## Hack on a local checkout

Point the marketplace at your clone to try changes before pushing:

```text
/plugin marketplace add ~/Code/cc-skills
```

cc-skills is licensed under [MIT](LICENSE).
