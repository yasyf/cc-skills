# Escape hatches

- **Existing repo**: scaffold skips identical files and reports conflicts without
  writing; resolve each conflict deliberately (merge by hand, then re-run — it will
  `SKIP` everything that matches).
- **No PyPI / no docs site**: don't hand-strip — re-scaffold with the feature off.
  `--features docs` drops PyPI (release workflow, badges, `uvx` install, the docs-site
  install widget — README falls back to clone + `uv run`); `--features pypi` drops the docs site (great-docs
  config, Pages workflow, docs badge + teaser section — the README switches to the
  inline tail, `docs` dependency group); `--features ""`
  drops both.
- **No release pipeline (go)**: release is off by default — `--features ""` scaffolds no
  `.goreleaser.yaml` / `release.yml` and the README falls back to `go install` (clone +
  `task build` in its details block). Re-scaffold with `--features release` to add it;
  don't hand-add or hand-strip.
- **No release pipeline (swift)**: same shape — `--features ""` scaffolds no `release.yml`
  and the README falls back to clone + `swift run`. Re-scaffold with
  `--features release` to add it.
- **Release on an app**: not offered — `release` is swift-package-only; App Store /
  TestFlight distribution is product work. (A macOS `.app` cask is a hand-composed
  pipeline: see the sign-notarize-app recipe in `reference/go-ci-and-release.md`.)
- **Library, not a CLI (go)**: the go layer scaffolds a `cmd/<name>` binary. For a library,
  scaffold the go layer, then delete `cmd/` and expose packages at the module root (or under
  `<name>/`); drop the cobra dependency and the `release` feature. The starter `internal/cli`
  becomes the example package to replace.
- **Library, not a CLI (swift)**: delete the executable target (`Sources/<name>/` and its
  `products`/`targets` entries in `Package.swift`), drop the swift-argument-parser
  dependency and the `release` feature. The `Sources/<Module>/` library and its tests stay.
- **App with a companion CLI/package (the room-scan shape)**: scaffold `swift-app`, then
  add a local SPM package by hand and link its library product into the app via an
  `XCLocalSwiftPackageReference` — recipe in `reference/swift-stack.md`.
- **No Xcode locally (swift-app)**: verify NOTE-skips the app build (and the iOS-platform
  component check); CI's `macos-26` job is authoritative.
- **Other licenses**: PolyForm-Noncommercial-1.0.0 (the public-repo default) and MIT
  render from bundled templates; any other SPDX id prints a `MANUAL` line to fetch from the SPDX
  list (see Phase 2) and is set in `pyproject.toml`. MIT is the choice for permissive
  open source (see `reference/base-conventions.md`). `none` (the private-repo
  default) scaffolds no license at all; when retrofitting with `none`, delete any
  existing LICENSE by hand — the scaffold never deletes, and `verify --no-license`
  fails while it remains.
- **No capt-hook hooks wanted**: set `"captain-hook@captain-hook": false` under
  `enabledPlugins` in `settings-overrides.fragment.json` (then re-run `cc-guides render`) —
  disabling the plugin drops dispatch entirely, builtin and plugin packs alike. Delete
  `.claude/hooks/` too if the repo's local hooks should go with it.
- **No commit hooks wanted**: delete the `.claude/fragments/pre-commit-config.yaml/`
  layout dir and the rendered `.pre-commit-config.yaml` (deleting only the rendered file
  resurrects it on the next `cc-guides render`), and skip
  `uvx prek install`. If you already ran `uvx prek install`, also run
  `uvx prek uninstall` — deleting the config alone orphans the hook and aborts every
  commit. (python) To drop only the ty hook, delete its `repo:` block there and the CI
  ty step. (go) The config runs gofumpt + golangci-lint; the `go` capt-hook pack blocks
  manual invocation, so if you drop the hook, also shadow that guard with a local
  `.claude/hooks/` override (see `reference/hooks.md`).
- **No Codex**: the second-opinion nudge ships in the `general` pack — override it with a
  local `.claude/hooks/commands.py` (a local hook shadows the pack's; see `reference/hooks.md`),
  then set `"codex@skills": false` under `enabledPlugins` in
  `settings-overrides.fragment.json` and re-render (`cc-guides render`).
- **No brand images**: skip Phase 3 (user declined, or no `OPENAI_API_KEY`) and
  strip the banner image from the README H1 (`# ![<project>](...)` →
  `# <project>`). Nothing else to clean up — Great Docs auto-detects no logo,
  and `verify` only NOTEs a banner the README still references.
- **No terminal demo**: replace the README's demo `<img ...>` line with a fenced
  output block of a real run, and commit no generator (delete
  `docs/scripts/demo.sh` / `.cli-demo/demo.tape` if present) — `verify` only
  NOTEs a demo asset the README still references.
- **No prompt-writing nudge**: the nudge ships in the `general` pack — override it with a
  local `.claude/hooks/prompts.py` (see `reference/hooks.md`), then set
  `"slop-cop@slop-cop"` / `"llm-prompts@skills"` to `false` under `enabledPlugins` in
  `settings-overrides.fragment.json` and re-render (keep `slop-cop@slop-cop` if you keep the docs nudge).
- **No docs nudge**: the nudge ships in the `general` pack — override it with a local
  `.claude/hooks/docs.py` (see `reference/hooks.md`), then set `"writing-docs@skills": false`
  under `enabledPlugins` in `settings-overrides.fragment.json` and re-render (keep
  `slop-cop@slop-cop` if the prompt-writing nudge remains).
- **Monorepos**: out of scope — this skill scaffolds single-package repos.
