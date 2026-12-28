---
name: repo-bootstrap
description: Bootstrap or retrofit a new repository with proven agent docs, README and brand assets, Claude Code settings, ccx, capt-hook guards, tests, linting, CI, and release conventions. Supports Python packages and CLIs using uv, Click, pytest, ruff, and ty; Go CLIs using cobra, slog, Task, and golangci-lint; Swift packages and CLIs using SPM, Swift Testing, SwiftFormat, and SwiftLint; and synced-project SwiftUI iOS apps. Optional publishing covers Great Docs on GitHub Pages, trusted PyPI releases, and Homebrew releases for Go and Swift CLIs. Use when creating a repository from scratch, scaffolding a Python, Go, or Swift package, CLI, or iOS app, or applying these conventions to a young repository.
---

# Bootstrap a New Repo

**Scope:** this skill scaffolds conventions and a minimal skeleton only — it does
**not** implement the project's features, in any language. Filling `TODO(bootstrap)`
prose markers (Phase 4) is the only content work; the starter command stays a
hello-world placeholder (the python, go, and swift layers each scaffold one; other
languages get a hand-written equivalent). **STOP at the skeleton:** no business logic,
real commands, services/daemons, or release/distribution tooling beyond basic CI — the
go and swift `release` features (Homebrew tap release workflows) ship only when the
user selects them. Building the product is separate work that begins after Phase 6.

The whole skill is driven by a single command:

```bash
BOOTSTRAP="python3 ${CLAUDE_PLUGIN_ROOT}/skills/repo-bootstrap/scripts/bootstrap.py"
$BOOTSTRAP identity | check-name NAME | scaffold [flags] | verify [flags]
```

Work the phases below in order. Each ends with an **Exit criteria** line — don't
advance until it holds. Every decision is made once, in Phase 1, and then flows
downstream as flags.

## Phases

| To | Run | Read first |
| --- | --- | --- |
| Look up a layer, feature, template, partial or rendered artifact | — | [layers-and-terms.md](reference/layers-and-terms.md) when a term or layer is unclear |
| Phase 0: resolve identity, init git and jj, trust the repo | `$BOOTSTRAP identity`, `git init -b main`, `jj git init --git-repo .`, `$BOOTSTRAP trust --target .` | [phase-0-identity.md](reference/phase-0-identity.md) when you start a bootstrap |
| Phase 1: choose layer, features, names, license and extras | one `AskUserQuestion` round, `$BOOTSTRAP check-name DIST_NAME` (python) | [phase-1-decide.md](reference/phase-1-decide.md) when you draft the questions or map answers to flags and `--var`s |
| Phase 2: scaffold and run the first build | `$BOOTSTRAP scaffold --target . --layer <layer> --extras <extras> --features <features> --var ...` | [phase-2-scaffold.md](reference/phase-2-scaffold.md) when you build the scaffold command or its follow-up steps |
| Find which layer or feature writes a file | — | [what-lands-where.md](reference/what-lands-where.md) when you resolve a `CONFLICT` or edit a scaffolded file |
| Phase 3: generate mascot, banner and social card | the gen-image skill's `brand` pipeline | [phase-3-brand-images.md](reference/phase-3-brand-images.md) when you reach brand images |
| Phase 4: replace `TODO(bootstrap)` markers, capture the demo | `rg -n 'TODO\(bootstrap\)'` | [phase-4-todo-markers.md](reference/phase-4-todo-markers.md) when you fill a marker |
| Phase 5: verify | `$BOOTSTRAP verify --layer <layer> --target .` | [phase-5-verify.md](reference/phase-5-verify.md) when you pick flags or a check prints `FAIL` or `NOTE` |
| Phase 6: commit, publish, one-time setups | `gh repo create --source . --push`, then `uvx capt-hook review enable` | [phase-6-commit-publish.md](reference/phase-6-commit-publish.md) when you make the first commit |
| Retrofit a repo, or drop a feature, hook, plugin, license or brand images | re-scaffold with other flags | [escape-hatches.md](reference/escape-hatches.md) when you would hand-edit scaffolded output |
| Read a stack's rationale, CI, release, hooks or docs site | — | [reference-map.md](reference/reference-map.md) when you need the page for one |

## Hard rules

Rules:

- **Never copy from `templates/` by hand** and never leave a `{{...}}` token in the
  repo. The CLI renders, validates inputs, and fails loudly on leftovers.
- **`cc-guides` is a prerequisite.** After writing files, scaffold runs `cc-guides
  render` in the target to compose each `.claude/fragments/` layout dir
  (AGENTS.md, CLAUDE.md, `.claude/settings.json`, the plugin installer) into its
  artifact; a missing binary is a hard error (`brew install yasyf/tap/cc-guides`).
  A composed artifact is generated — edit the fragments under its
  `.claude/fragments/` layout dir and re-run `cc-guides render` (bootstrap only; in an
  onboarded repo, commit and push the fragment — the Guides workflow renders).
- Idempotent: identical files are `SKIP`ped; differing files are reported as
  `CONFLICT` and nothing is written (resolve per-file, or re-run with `--force`).
- `LICENSE_ID=none` writes no LICENSE and drops every license reference (README
  badge and License section, pyproject `license`/`license-files`). Licenses without
  a bundled template (bundled: `PolyForm-Noncommercial-1.0.0`, `MIT`) print a
  `MANUAL` line — fetch the text from the SPDX list:
  `curl -fsS https://raw.githubusercontent.com/spdx/license-list-data/main/text/<SPDX-ID>.txt > LICENSE`.
- `--dry-run` previews without writing.
