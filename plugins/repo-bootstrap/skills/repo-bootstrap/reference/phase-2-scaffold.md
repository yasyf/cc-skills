# Phase 2 — Scaffold

```bash
$BOOTSTRAP scaffold \
  --target . --layer python --extras env --features docs,pypi \
  --var PROJECT_NAME=... --var "DESCRIPTION=..." \
  --var "AUTHOR_NAME=..." --var AUTHOR_EMAIL=... --var GITHUB_USER=... \
  --var LICENSE_ID=PolyForm-Noncommercial-1.0.0 \
  --var DIST_NAME=... --var PACKAGE=... \
  --var PYTHON_MIN=3.13 --var PYTHON_PIN=3.14
```

For the **go** layer:

```bash
$BOOTSTRAP scaffold \
  --target . --layer go --extras none --features "" \
  --var PROJECT_NAME=... --var "DESCRIPTION=..." \
  --var "AUTHOR_NAME=..." --var AUTHOR_EMAIL=... --var GITHUB_USER=... \
  --var LICENSE_ID=MIT --var GO_VERSION=1.26
```

For the **swift** layer (SPM package/CLI):

```bash
$BOOTSTRAP scaffold \
  --target . --layer swift --extras none --features "" \
  --var PROJECT_NAME=... --var "DESCRIPTION=..." \
  --var "AUTHOR_NAME=..." --var AUTHOR_EMAIL=... --var GITHUB_USER=... \
  --var LICENSE_ID=MIT --var MODULE_NAME=... --var SWIFT_TOOLS_VERSION=6.2
```

For the **swift-app** layer (SwiftUI iOS app):

```bash
$BOOTSTRAP scaffold \
  --target . --layer swift-app --extras none --features "" \
  --var PROJECT_NAME=... --var "DESCRIPTION=..." \
  --var "AUTHOR_NAME=..." --var AUTHOR_EMAIL=... --var GITHUB_USER=... \
  --var LICENSE_ID=none --var MODULE_NAME=... \
  --var BUNDLE_ID_PREFIX=com.... --var IOS_DEPLOYMENT_TARGET=26.0
```

For the **bun** layer (single-binary TypeScript CLI/TUI):

```bash
$BOOTSTRAP scaffold \
  --target . --layer bun --extras none --features "" \
  --var PROJECT_NAME=... --var "DESCRIPTION=..." \
  --var "AUTHOR_NAME=..." --var AUTHOR_EMAIL=... --var GITHUB_USER=... \
  --var LICENSE_ID=MIT --var BUN_VERSION=1.3.14
```

Set `--features` from Phase 1 — python: `docs,pypi` (both), `pypi`/`docs` (one), or
`""` (neither; omitting the flag equals `docs,pypi` — `maturin` is opt-in, name it
explicitly); go, swift, and bun: `release` or `""` — **always pass it explicitly** (release
is off by default, so omitting selects no features); swift-app: `""`. For
base layer, drop the language `--var`s and `--features`. `--extras` is always
required; pass `--extras none` if none were chosen. To add a second language beside
the primary, append `--secondary-layer python --var SECONDARY_CODE_ROOT=<dir>` (see
Phase 1).

For python, follow the scaffold with `uv sync --extra dev` (creates `uv.lock` —
commit it), `uv run pytest`, and `uvx prek install` to activate the commit hooks
(`.pre-commit-config.yaml`; ruff auto-formats and fixes import order, ty prints
whole-project type warnings — never blocking — on every commit).

For go, follow the scaffold with `go mod tidy` (resolves cobra and writes `go.sum` —
commit it), then `go vet ./...`, `task build`, and `task test` (`go test -race ./...`);
run `uvx prek install` to activate the gofumpt + golangci-lint commit hooks.

For swift, follow the scaffold with `swift build` (resolves swift-argument-parser and
writes `Package.resolved` — **commit it**, the go.sum/uv.lock analogue), `swift test`,
and `uvx prek install` to activate the SwiftFormat + SwiftLint commit hooks (they call
the brew binaries — `brew install swiftformat swiftlint` once per machine).

For swift-app there is no generation step — **the committed pbxproj IS the project**
(synced folders mean new `.swift` files need no project edit, ever). Sanity-build with
`xcodebuild build -project <name>.xcodeproj -scheme <name> -destination
'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO`, then `uvx prek install`
as above.

For bun, follow the scaffold with `bun install` once — it resolves `@types/bun` +
`typescript` and writes `bun.lock` (**commit it**, the go.sum/uv.lock analogue: CI runs
`bun install --frozen-lockfile` and fails without it). Then `bun run typecheck` and
`bun test`. There are no commit hooks (bun ships no formatter here), so no `uvx prek
install` step.

Two integrations are armed **after** the repo is published (Phase 6), because they
need an `origin` remote: the **session reviewer** (`uvx capt-hook review enable`) and,
when `cc-notes` is installed, **cc-notes** (`cc-notes init`). Do not run them here —
`capt-hook review enable` rejects a repo with no `origin`, and cc-notes' refspecs have
nothing to target until the remote exists. See `reference/hooks.md`.

**Exit criteria:** `scaffold` exited 0 (no `CONFLICT`s, no leftover `{{...}}`, the
post-write `cc-guides render` composed `AGENTS.md`/`CLAUDE.md`/`.claude/settings.json`
from their `.claude/fragments/` layout dirs);
LICENSE present (or `MANUAL` line resolved, or license `none`); for python,
`uv sync --extra dev` succeeded and `uv.lock` is committed; for go, `go mod tidy`
succeeded and `go build ./...` passes (`go.sum` committed); for swift,
`swift build` and `swift test` pass (`Package.resolved` committed); for bun,
`bun install` succeeded and `bun.lock` is committed (`bun run typecheck` + `bun test`
pass); for swift-app,
the `xcodebuild build … generic/platform=iOS Simulator` sanity build passes (or
Xcode/the iOS platform is absent locally and CI owns it).
