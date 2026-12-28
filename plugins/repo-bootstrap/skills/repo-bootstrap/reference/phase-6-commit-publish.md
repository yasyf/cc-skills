# Phase 6 — Commit & publish

Atomic, conventional-prefix commits — one logical change each, conditioned on the
layer and features actually scaffolded:

1. `chore: scaffold repo conventions (AGENTS, STYLEGUIDE, settings, hooks)` (the `capt-hook review enable` / `cc-notes init` registrations are committed later, in the publish step below, since they need `origin`)
2. `feat: initial <package> package and CLI skeleton` *(python)* / `feat: initial CLI skeleton (cmd + internal packages)` *(go — include `go.mod`/`go.sum`)* / `feat: initial Swift package and CLI skeleton` *(swift — include `Package.resolved`)* / `feat: initial iOS app skeleton (xcodeproj + synced folders)` *(swift-app)*
3. `ci: add CI workflow` *(python; append "docs, and PyPI release workflows" per enabled features. go; append "and goreleaser release" with feature `release`. swift; append "and cask release" with feature `release`)*
4. `docs: README and CHANGELOG` *(append "and Great Docs config" with feature `docs`)*
5. `docs: add mascot logo, README banner, and social card` *(skip if Phase 3 was skipped)*

Then, optionally, publish and wire one-time setups:

- `gh repo create --source . --push --description "$DESCRIPTION"` plus `--public`
  or `--private` per the Phase 1 visibility — always set the description, and the
  `--description` string must equal the README opener fragment (one fragment on
  every surface); *(feature
  docs)* also pass `--homepage "$DOCS_URL"` (Pages on a private repo requires a
  paid GitHub plan). For an existing remote, `gh repo edit` with the same flags
  (visibility via `--visibility public|private --accept-visibility-change-consequences`).
- *(any layer, only after `gh repo create` so `origin` exists)* arm the **session reviewer**:
  `uvx capt-hook review enable`. It registers the captain-hook plugin in `.claude/settings.json`,
  wires the SessionEnd `review run` hook, and watches the repo (machine-local) so ended sessions
  mine durable corrections into hook PRs. It needs an authenticated `claude` and `gh` **and an
  `origin` remote** — the reviewer opens PRs against `origin`, so an origin-less repo is rejected.
  `uvx capt-hook review disable` turns it off. See `reference/hooks.md`.
- *(when `cc-notes` is installed: `command -v cc-notes`)* run `cc-notes init` to adopt the
  git-native notes/tasks layer: it installs the `refs/cc-notes/*` refspecs (which target `origin`)
  and the reconcile CI workflow under `.github/`. The cc-notes guard-pack nudges need no
  registration step — they ship inside the `cc-notes@cc-notes` plugin's `capt-hook/` pack, already
  enabled by the scaffolded `.claude/settings.json`, and they gate on the `cc-notes` binary being
  on PATH, so adoption stays **conditional**: without the binary the pack is silent. If `cc-notes`
  isn't installed, skip `init` and mention it as an optional add-on (install the binary, then
  `cc-notes init`); the plugin registration also gives the repo the `using-cc-notes` skill even
  without the binary. See `reference/hooks.md`.
- Commit and push what the two steps above wrote: `chore: arm session reviewer and cc-notes`
  covering the `.claude/settings.json` plugin registration (and, when cc-notes ran, the
  `refs/cc-notes/*` refspecs and reconcile CI), then `git push`. For an
  **unpublished** repo, skip all three steps — the reviewer and cc-notes sync have no `origin` to
  target; adopt them later once you publish.
- *(any layer)* if `reposync` is installed locally (`command -v reposync`), register the
  new repo so it converges across the user's machines: `reposync repo add .` from the repo
  root (repos live under `~/Code`, reposync's `default_location`). reposync reads the
  freshly pushed `origin`, records the repo, propagates it to peer hosts, and clones it
  wherever it's missing. Best-effort — skip silently when reposync isn't on `PATH`, and it
  never blocks the bootstrap. It needs the GitHub remote to exist, so run it after
  `gh repo create --push`; for a repo you didn't publish, either skip it (register later
  once published) or `reposync repo add --local-only .` to track it on this host only.
- *(feature docs)* enable GitHub Pages with the Actions build type:
  `gh api repos/{owner}/{repo}/pages -X POST -f build_type=workflow`
  (`reference/ci-and-release.md`).
- *(feature pypi)* register the PyPI **pending trusted publisher** for `DIST_NAME`,
  then run the first release: CHANGELOG entry → tag `v0.1.0` on a commit that's on
  `main` → push tag → watch it to completion with `scripts/watch-release.sh` (per-job
  results, release assets, PyPI check; see `reference/ci-and-release.md`). The release's
  `verify-tag-on-main` gate refuses tags off `main`.
- *(feature release, go or swift)* ensure the `yasyf/homebrew-tap` repo exists, then set the release
  secrets from 1Password right after the repo is created:
  `bash "${CLAUDE_PLUGIN_ROOT}/skills/repo-bootstrap/scripts/set-release-secrets.sh" <owner>/<repo>`.
  It pushes `HOMEBREW_TAP_TOKEN` (the tap PAT — required for the cask push) plus the five
  `MACOS_*` sign/notarize secrets (`MACOS_SIGN_P12`, `MACOS_SIGN_PASSWORD`,
  `MACOS_NOTARY_ISSUER_ID`, `MACOS_NOTARY_KEY_ID`, `MACOS_NOTARY_KEY`) from
  `op://OpenClaw/<NAME>/credential`. It fails before changing any repo unless all six values
  are present; mint missing macOS credentials once per `reference/go-ci-and-release.md` § macOS
  signing & notarization. Then run the first release: CHANGELOG entry → tag
  `v0.1.0` on a commit that's on `main` → push tag → watch it with `scripts/watch-release.sh`
  (drop `--pypi`; see `reference/ci-and-release.md`). Go: `release.yml` forwards to the shared
  immutable `release-go.yml@41f8de6765b3b833ef333b0b98f5683f0e46685b` reusable workflow, which gates on
  `verify-tag-on-main`, builds and signs once without publishing, verifies the exact assets, publishes
  the GitHub release by numeric ID, and only then publishes a native Homebrew **cask** to the
  tap (`reference/go-ci-and-release.md`). Swift: `release.yml` forwards to the shared
  immutable `release-swift.yml@41f8de6765b3b833ef333b0b98f5683f0e46685b` reusable workflow — same gate, then a universal `swift build`,
  codesign + notarytool, the GitHub release, and a synthesized binary **cask** pushed to the tap
  (`reference/swift-ci-and-release.md`). Bun: `release.yml` forwards to the shared
  immutable `release-bun.yml@41f8de6765b3b833ef333b0b98f5683f0e46685b` reusable workflow — same gate, then a per-target
  `bun build --compile` matrix on native runners, codesign + notarytool on the darwin
  legs, the GitHub release, and a synthesized binary **cask** pushed to the tap
  (`reference/bun-ci-and-release.md`). No PyPI/Pages for any of them.
- Set the repo's social preview to `docs/assets/social-preview.jpg`. GitHub has
  no API for it — use the **`agent-browser-with-cookies`** skill (install
  `agent-browser-with-cookies@skills` from this marketplace if absent) to run an
  authenticated session from the user's existing GitHub login: it extracts the
  github.com cookies (one Touch ID tap) and opens
  `https://github.com/{owner}/{repo}/settings`. Upload the card straight from disk
  into the social-preview file input:
  `agent-browser --session abwc upload '#repo-image-file-input' docs/assets/social-preview.jpg`
  (snapshot the page and find the input if that selector has moved; no need to push
  the image first — the bytes go from disk to GitHub). Verify with
  `gh api graphql -f query='{ repository(owner: "{owner}", name: "{repo}") { usesCustomOpenGraphImage } }'`
  — it flips to `true` (re-check after ~30s for cache) — then
  `agent-browser --session abwc close`. Not logged into github in any local browser
  (or no Touch ID)? Ask the user to upload it by hand (repo Settings → Social preview).

**Exit criteria:** commits made; for a published repo, remote created with description
(and homepage, with feature `docs`) set, and — when `reposync` is installed — the repo
registered for cross-host sync, and any enabled feature's one-time setup done (or
explicitly deferred with the user).
