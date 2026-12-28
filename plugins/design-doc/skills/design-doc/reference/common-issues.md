# Common issues

- **PDF step fails with "no Chrome found"** — install Chrome/Chromium or set `CHROME=/path/to/chrome`. `$TOOL pdf` and `$TOOL render-check` exit 2 with instructions.
- **Diagram host says "Diagrams need a network connection"** — the doc imports Mermaid from jsdelivr at a pinned version and the import failed. The rest of the doc works; `$TOOL pdf` and `$TOOL render-check` need the same network and say so when it is missing.
- **Doc shows a "Data not loaded" screen** — it was opened as `file://`; browsers block local-file fetch. Serve the folder over HTTP as the screen says.
- **Doc opens on the tl;dr with no Summary section** — `summary.html` is missing beside `registers.json`, or wasn't copied into `dist/`. `$TOOL check` warns about the first.
- **`check` warns "hand-drawn diagram"** — the project still carries a `sysd.svg` and no Mermaid source. Move the diagram into `diagram.source`, or set `diagram.kind: "svg"` to keep the file; the migration sequence is in `reference/publish.md`.
- **wlm voice profile absent** — the fallback voice contract in `reference/writing.md` applies. A missing profile excuses the style card, not the `wlm profile list` check that discovered it.
- **No Ask bar at the bottom right, no Cmd-K AI row** — the page found no `ai.json` beside `index.html` or one directory up, or it holds `{"disabled": true}`. Local work sets the `design-doc-ai` key in `localStorage`; a deploy writes the file from a secret, per `reference/publish.md`.
- **Link chips show no state dot, no hover card, no progress bar** — the site config carries no `github.token`, or the token cannot see the repository, which renders as unknown. Local work sets the `design-doc-github` key in `localStorage` to `{"token": "…"}`; a deploy writes that half from its own secret. `$TOOL links <dir> --fetch` reads the same states from the command line.
- **`check` errors on a `data-component`** — the host names an id the `components` map lacks, or the entry's props fail its kind's schema under `reference/components/`. Declare the entry, then place it.
