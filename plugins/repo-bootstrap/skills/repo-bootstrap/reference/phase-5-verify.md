# Phase 5 — Verify

```bash
$BOOTSTRAP verify --layer python --target .
```

Set `--layer go` for a go repo, `--layer swift` / `--layer swift-app` for the swift
layers, `--layer bun` for a bun repo. Add `--no-license` when license `none` was chosen —
the LICENSE check inverts to require the file absent. Runs every check and reports
`PASS`/`FAIL` per check: leftover-token scan, LICENSE presence (or absence), hook
inline tests, and either (python) `uv sync` → `pytest` → `uv build` → wheel smoke,
(go) `go vet` → golangci-lint (skipped with a NOTE if not installed) → `go build`
→ `go test -race` → binary smoke, (swift) `swift build` → `swift test` →
swiftformat/swiftlint (NOTE-skipped if not installed) → a `swift run <name> --help`
smoke, (bun) `bun install` → `bun run typecheck` → `bun test`, or (swift-app) swiftformat/swiftlint → an `xcodebuild build` against the
generic iOS Simulator destination (NOTE-skipped without Xcode or with the iOS
platform component not downloaded; the simulator **test** suite is CI's job and is
NOTEd, not run). Fix failures and re-run; **never skip a `FAIL`.**
Remaining `TODO(bootstrap)` markers are listed as a `NOTE` — clear them before calling
the repo done — and so is a README banner reference whose image is missing (Phase 3 was
dropped: generate the images, or apply the escape hatch), a banner without
`social-preview.jpg` beside it (generate it with `--from-logo`), or a README demo
reference whose asset or committed generator (`docs/scripts/demo.sh` /
`.cli-demo/demo.tape`) is missing (Phase 4's demo step, or the **No terminal
demo** escape hatch). For base layer,
drop the `--layer` flag (it defaults to base).

**Exit criteria:** `verify` prints `All checks passed`.
