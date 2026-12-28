# Intensity levels

| Intensity | What it means |
|---|---|
| `polished` | Fully static: no workflows, no banner, no snake. Typing-SVG or plain hero; managed sections filled at compose time, refreshed only by skill re-runs. |
| `fancy` *(default)* | AI banner (dark/light `<picture>`), snake at the bottom, `render` installs the updater + snake + 6-hourly refresh workflows; `--with claude` if opted in. |
| `max` | fancy + `--with metrics` (lowlighter/metrics, classic PAT) and any extra widget that survives the taste budget **and** the stat-widget gate. |

## Escape hatches

- **No key / banner declined** → typing-SVG hero; delete the `<picture>`
  banner block so nothing dangles.
- **No Actions allowed** → `polished`: skip `render` entirely; the page is
  fully static and refreshes on skill re-runs.
- **Thin dossier** (< 4 showable repos) → collapse Start Here + More things
  into one "Things I've built" list — and tell the user that's what happened.
- **Emoji-averse user** → zero emoji; structure unchanged.
- **Foreign README, markers declined** → Sections-only: write the rendered
  sections to a scratch file, push nothing.
- **gen-image plugin missing** → install it from this marketplace
  (`gen-image@skills`) or apply the no-banner hatch.
