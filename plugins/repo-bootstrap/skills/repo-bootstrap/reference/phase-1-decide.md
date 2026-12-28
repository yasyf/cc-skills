# Phase 1 — Decide layer & features (the only decision phase)

**First decide the layer.** Apply the **python** layer for a Python project (uv / PyPI);
apply the **go** layer for a Go CLI; apply the **swift** layer for a Swift CLI or
library (SPM); apply the **swift-app** layer for a SwiftUI iOS app (Xcode project);
apply the **bun** layer for a TypeScript CLI or TUI that ships as a single compiled
binary (bun toolchain); otherwise scaffold base only. Base always applies. For an unsupported language,
scaffold base only, then hand-write a skeleton that
mirrors the **shape** of a layered starter, not its substance: a minimal package/module
layout, exactly **one** hello-world command that builds and runs, **one** smoke test, a
CI workflow that builds and tests, and the language STYLEGUIDE rules — use
`reference/python-stack.md` and `reference/go-stack.md` as the worked examples (the
hello-world command stays a placeholder). **STOP at the skeleton:** no business logic,
real commands, services/daemons, or release/distribution tooling. For the go and swift
layers, Homebrew release workflows ship **only** via the opt-in `release` feature
(off by default); for a hand-written language they're product work the user must
explicitly ask for.

**A second language in a subdir?** When a repo carries a secondary language beside
the primary — a Go CLI whose helper package or capt-hook hooks are Python, say —
add `--secondary-layer <lang>` (currently `python`) plus `--var SECONDARY_CODE_ROOT=<dir>`.
The secondary layer contributes **only** its styleguide at `<dir>/STYLEGUIDE.md` and an
AGENTS.md `## <Lang> Style` pointer — never a second toolchain (no extra root
`go.mod`/`pyproject.toml`/CI). It must differ from `--layer`. This is how the primary
language keeps the root `STYLEGUIDE.md` while the secondary lands beside its own code.

**Then gather everything else in one `AskUserQuestion` round:**

- **All layers**: project name, one-line description, **visibility** (public or
  private GitHub repo — it sets the license and feature defaults below and the
  `gh repo create` flag in Phase 6), license (first option "default for
  visibility": PolyForm-Noncommercial-1.0.0 if public, `none` if private; MIT for
  permissive open source), extras (`superset`, `env`, `plugin` — see the table in
  Phase 2; `multiSelect`, default none; pick `plugin` when the repo ships a Claude
  Code plugin that provisions a released binary). The scaffold requires `--extras`
  explicitly — pass `none` when no extras are chosen.
- **Python additionally**: dist name, package name, Python floor + pin versions, and
  the **features** as a `multiSelect` "Optional Python features" — `docs` (Great Docs on
  GitHub Pages) and `pypi` (tag-driven trusted-publishing release). **Default both
  selected for a public repo, neither for private** — PyPI publishing is inherently
  public, and Pages on a private repo needs a paid plan. A PyO3 native-extension repo
  also selects `maturin` (off by default; it builds per-platform wheels and requires `pypi`).
- **Go additionally**: the Go toolchain version (`GO_VERSION`, e.g. `1.26`), and the
  **feature** as a `multiSelect` "Optional Go features" — `release` (goreleaser
  build + a Homebrew cask pushed to `yasyf/homebrew-tap`). **Default unselected
  (off)** regardless of
  visibility — release/distribution tooling is product work the user opts into, and
  it needs the tap repo plus a `HOMEBREW_TAP_TOKEN` secret. Daemons, signed apps,
  and extensions are product-specific and are not scaffolded by repo-bootstrap.
- **Swift additionally**: the library module name (`MODULE_NAME`, UpperCamelCase —
  default the UpperCamel of a multi-word project name; it **must differ from the
  project name beyond letter case** (case-insensitive filesystems merge the two
  `Sources/` dirs), so a single-word project suffixes the module — `fusekit` →
  `FusekitKit`, not `Fusekit`. The project name names the executable target), the tools version
  (`SWIFT_TOOLS_VERSION`, default `6.2`), and the one **feature** as a `multiSelect`
  "Optional Swift features" — `release` (a universal arm64+x86_64 binary, signed and
  notarized with the required `MACOS_*` secrets, published as a Homebrew cask to
  `yasyf/homebrew-tap` via the shared immutable `release-swift.yml@41f8de6765b3b833ef333b0b98f5683f0e46685b`). **Default
  unselected (off)**, same rationale as go.
- **Swift app additionally**: `MODULE_NAME` (names the `<Module>App` type and the
  test target's import), the reverse-DNS bundle prefix (`BUNDLE_ID_PREFIX`, default
  `com.<github-user>` — the bundle id derives as `<prefix>.<project>`), and the iOS
  floor (`IOS_DEPLOYMENT_TARGET`, default `26.0`). No features.
- **Bun additionally**: the bun toolchain pin (`BUN_VERSION`, exact `X.Y.Z` such as
  `1.3.14` — it becomes the `.bun-version` file that CI's setup-bun and the release
  matrix both read; find the current release with `bun --version`), and the one
  **feature** as a `multiSelect` "Optional Bun features" — `release` (a single
  compiled binary per target, built on native runners (platform-native deps rule out cross-compiling),
  signed and notarized with the required `MACOS_*` secrets, published as a Homebrew cask
  to `yasyf/homebrew-tap` via the shared immutable `release-bun.yml@41f8de6765b3b833ef333b0b98f5683f0e46685b`). **Default
  unselected (off)**, same rationale as go/swift.

Write `DESCRIPTION` in the writing-docs opener register — it becomes the README
opener, the GitHub About description, the pyproject or module description, the
Great Docs `hero.tagline`, and the gen-image `--tagline` (one fragment, five
surfaces).

Before Phase 2, reconcile the answers into concrete flags: a "default for
visibility" license answer becomes `LICENSE_ID=PolyForm-Noncommercial-1.0.0`
(public) or `LICENSE_ID=none` (private); the feature picks become `--features`.

**Feature → flag mapping:** each selected feature becomes one token in `--features`
(python: `docs,pypi`, `docs`, or `pypi`, plus `maturin` for a native-extension repo;
go: `release`; swift: `release`; bun: `release`); deselect everything →
`--features ""`. Omitting the flag
selects the layer's **on-by-default** features — fine for python (defaults to
`docs,pypi`; `maturin` is opt-in and must be named), but for **go, swift, and bun always
pass `--features` explicitly** (`release` when selected, else `""`), because release
defaults off. For swift-app pass `--features ""` — it offers none, and a requested
`release` is silently dropped. Don't scaffold a docs site or release pipeline the
user didn't ask for and then strip it by hand — that's what the flags prevent.

**Naming rule (python):** the PyPI dist name must equal the CLI command — short and
memorable. The import package may differ. Worked example: dist + CLI `capt-hook`,
package `captain_hook`, repo `captain-hook`. Before committing to a dist name:

```bash
$BOOTSTRAP check-name DIST_NAME
```

(`AVAILABLE` → proceed; `TAKEN` → pick another; `UNKNOWN` → have the user verify;
`INVALID` → not a valid PyPI name.) `check-name` checks the exact token only; PyPI's similarity
guard also rejects names that ultranormalize (lowercase, strip `-`/`_`/`.`) to an existing project,
so sweep separator variants too (`reference/python-stack.md` § The Naming Triad).

**Naming rule (go):** the binary, Go module leaf, and repo all share the project name
(`cmd/<name>`, `module github.com/<user>/<name>`) — no dist/package split, and
`check-name` (a PyPI check) is python-only.

**Naming rule (swift):** the executable and repo share the project name (`swift run
<name>`; with feature `release` the shared workflow requires the SPM executable
product to equal the repo name — that's the whole calling contract). `MODULE_NAME`
is the importable library module — the same split as python's dist/package — and
must differ from the project name **beyond letter case** (suffix single-word names:
`FusekitKit`). For swift-app, `MODULE_NAME` names the app type (`<Module>App`) and
the module tests import; the app bundle and folders carry the project name, so a
swift-app project name allows only alphanumerics and hyphens (it becomes the
bundle id suffix — no underscores).

**Naming rule (bun):** the binary and repo share the project name — no module split
(the entry point is fixed at `src/index.ts`). With feature `release` the shared
`release-bun.yml` compiles the binary named after the repo and packages a cask under
that name; that plus the `.bun-version` pin is the whole calling contract.

## Placeholder reference

| Var | Meaning | Example |
|---|---|---|
| `PROJECT_NAME` | Repo name | `captain-hook` |
| `DESCRIPTION` | Opener fragment (writing-docs register) | `Claude Code hooks, one decorator each.` |
| `AUTHOR_NAME` | From `bootstrap.py identity` | — |
| `AUTHOR_EMAIL` | From `bootstrap.py identity` | — |
| `GITHUB_USER` | GitHub login | `yasyf` |
| `LICENSE_ID` | SPDX id, or `none` for no license | `PolyForm-Noncommercial-1.0.0` |
| `DIST_NAME` | PyPI dist == CLI command (python) | `capt-hook` |
| `PACKAGE` | Import package (python) | `captain_hook` |
| `PYTHON_MIN` / `PYTHON_PIN` | Supported floor / dev pin (python) | `3.13` / `3.14` |
| `GO_VERSION` | Go toolchain version (go) | `1.26` |
| `MODULE_NAME` | Library module / app type (swift, swift-app); ≠ project name | `CaptHook` |
| `SWIFT_TOOLS_VERSION` | Package.swift tools version (swift) | `6.2` |
| `BUNDLE_ID_PREFIX` | Reverse-DNS prefix (swift-app) | `com.yasyf` |
| `IOS_DEPLOYMENT_TARGET` | iOS floor (swift-app) | `26.0` |
| `BUN_VERSION` | bun toolchain pin, exact `X.Y.Z` → `.bun-version` (bun) | `1.3.14` |
| `BINARY_NAME` | Released binary the plugin provisions (extra `plugin`) | `ccx` |
| `RELEASE_REPO` | GitHub repo that releases the binary (extra `plugin`) | `yasyf/cc-context` |
| `BREW_PACKAGE` | Fully-qualified brew formula or cask (extra `plugin`) | `yasyf/tap/ccx` |
| `PLUGIN_NAME` | Plugin name, feeds the per-release descriptor (extra `plugin`) | `cc-context` |

Derived automatically: `REPO_URL`, `DOCS_URL` (GitHub Pages), `PY_TARGET`,
`MODULE_PATH` (go: `github.com/<user>/<name>`), `BUNDLE_ID` (swift-app:
`<prefix>.<name>`), `YEAR`.
Features are independent of `--var`: they gate files and template sections, not
placeholder values.

**Exit criteria:** layer and visibility chosen; names, license, and extras chosen;
for python, the two features chosen and the dist name `check-name`d; for go,
`GO_VERSION` and the go feature chosen;
for swift, `MODULE_NAME` /
`SWIFT_TOOLS_VERSION` and the `release` feature chosen; for swift-app,
`MODULE_NAME` / `BUNDLE_ID_PREFIX` / `IOS_DEPLOYMENT_TARGET` chosen; for bun,
`BUN_VERSION` and the `release` feature chosen.
