# Phase 4 — Replace TODO(bootstrap) markers

Every `TODO(bootstrap):` marker is judgment work for you. Find them all with
`rg -n 'TODO\(bootstrap\)'`, and read the matching reference before editing.
For prose markers — anything a human reads rather than a tool parses — apply the
`writing-docs` skill before drafting: its technical-builder voice governs the
README opener and use cases and the great-docs hero tagline. Run
`slop-cop check <file> --lang=markdown` on each prose file you fill (slop-cop is a Go binary; if it's not on PATH, use the `/slop-cop-check` skill — never `uvx slop-cop`).

- `README.md` (opener, get-started demo, agent block, use cases, previews) →
  read the writing-docs skill's `references/readme.md` first, then
  `reference/base-conventions.md` for the bootstrap-only mechanics.
- **Demo** — once the starter CLI runs, capture the get-started demo: freeze a
  real run of the exact command the README shows and record the one-liner in
  `docs/scripts/demo.sh` (commit both). When the tool is flow-shaped (TUI,
  progress, multi-step), offer the cli-demo skill's animated SVG instead and
  commit `.cli-demo/demo.tape`. No tooling → the **No terminal demo** escape
  hatch (fenced output block).
- `AGENTS.md` (repository structure tree) → read `reference/base-conventions.md`
  first.
- `great-docs.yml` (navbar color, accent color, hero tagline — keep the tagline
  equal to the README opener fragment) → read `reference/docs-site.md` first.
  *(Only present with feature `docs`.)*

**Exit criteria:** `rg -n 'TODO\(bootstrap\)'` returns nothing.
