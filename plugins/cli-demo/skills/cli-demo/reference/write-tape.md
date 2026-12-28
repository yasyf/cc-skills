# Write the tape

Read this before you edit `.cli-demo/demo.tape`.

Edit `.cli-demo/demo.tape`: replace the `<PLACEHOLDERS>`, shape the beats, and keep every
`Output`/`Screenshot` path under `.cli-demo/`. The conventions (already in the template):

- `Hide` every setup line — cd, clear, package install, local `pip/npm/cargo install` —
  and `Show` before the first real command.
- Fixed clean prompt via `Env PS1 "$ "`; `Require <tool>` so a missing CLI fails fast
  instead of hanging.
- Precede each `Screenshot fN.png` with a `Sleep` (deterministic) so the captured frame is
  stable; reach for `Wait` only for unpredictable-timing commands (see gotchas).
- End on the payoff held ~2–3s — a clean loop point — not mid-action.

**evp grammar gotchas** (it runs VHS-format tapes but implements only a subset, so don't
copy VHS examples blindly — verified against evp 0.13.0):

- One key per line: write `Type "..."` then `Enter` on the **next** line. `Type "..." Enter`
  types the literal word "Enter" and the command never runs.
- Wait is only `Wait` or `Wait /regex/` — no `Wait+Screen`, `Wait+Line`, or `Wait@2s`. It
  scans the **visible** screen, so match *trailing* output that's still on screen — never an
  early line of long output (a `--help`'s `Usage:` scrolls off and the Wait then burns the
  whole `WaitTimeout` *into the animation*). The regex must also not appear in the line you
  typed. Prefer `Sleep` for fast commands; use `Wait` for unpredictable ones.
- `Output`: `.svg` / `.gif` / `.json` only. `Screenshot`: `.png` only. No `.stats`/`.svgz`.
- Themes: `Set Theme "<name>"` from `evp themes` (300+ presets). `evp validate <tape>` parses
  a tape without rendering — a cheap syntax check before the slow render.

Typing ~45ms, sleeps 0.5–2s between commands, dimensions ~1200×600 at FontSize 22 are sane
defaults. For the full verified directive matrix, CLI flags, and container/`--install`
gotchas, see [`reference/evp-notes.md`](evp-notes.md).
