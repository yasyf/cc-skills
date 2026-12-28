# Reference map

Read these on demand — each is self-contained:

- `reference/base-conventions.md` — AGENTS/CLAUDE/STYLEGUIDE/README/CHANGELOG
  anatomy, commit conventions, license guidance, `.claude` settings explained.
- `reference/python-stack.md` — every python-layer choice with rationale
  (uv/uv_build, flat layout, Click, loguru, pytest, ruff, ty + pyright, naming triad),
  pyproject walkthrough.
- `reference/go-stack.md` — every go-layer choice with rationale (cmd/+internal layout,
  cobra, slog, golangci-lint + gofumpt, table-driven tests, version stamping, the
  error→exit-code idiom).
- `reference/hooks.md` — what each scaffolded hook does, testing with
  `uvx capt-hook test`, tailoring and removal, version requirements.
- `reference/ci-and-release.md` — the three python workflows, one-time PyPI trusted
  publisher + GitHub Pages setup, release procedure.
- `reference/go-ci-and-release.md` — the go CI workflow, the goreleaser base config,
  the cask-by-default Homebrew publish flow via the shared immutable `release-go.yml` reusable
  workflow, the formula recipe (native `brews:` or render-formula), the two signing
  modes, and opt-in recipes (zig CGO, build tags, universal binaries, embed-prebuild,
  `format: binary`, extra cask, auto-tag-on-push); shared-tap one-time setup.
- `reference/swift-stack.md` — every swift/swift-app choice with rationale (SPM
  logic-in-library layout, swift-argument-parser, Swift Testing, SwiftFormat +
  SwiftLint and the swiftformat-vs-swift-format trap, the synced-folder xcodeproj
  anatomy, MODULE_NAME/bundle-id naming, the no-DEVELOPMENT_TEAM signing story,
  XcodeBuildMCP wiring, the app + local-SPM-package recipe).
- `reference/swift-ci-and-release.md` — the swift CI workflows (macos-26 rationale,
  simulator-destination drift, SPM caching), the `release` feature flow via the shared
  immutable `release-swift.yml@41f8de6765b3b833ef333b0b98f5683f0e46685b` reusable workflow (universal binary, codesign +
  notarytool, synthesized cask), version stamping, one-time setup, and why apps get
  no release feature.
- `reference/bun-ci-and-release.md` — the bun CI workflow (`.bun-version` pin,
  committed `bun.lock`), the `release` feature flow via the shared
  immutable `release-bun.yml` reusable workflow (native-runner matrix and why bun
  can't cross-compile here, codesign + notarytool, synthesized 4-platform cask),
  the JIT entitlements escape hatch, version stamping, one-time setup, and
  runner-label drift.
- `reference/docs-site.md` — Great Docs config, build/preview commands, enabling
  narrative sections and curated reference.
