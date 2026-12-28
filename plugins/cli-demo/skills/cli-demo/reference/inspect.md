# Inspect the render

Read this when you check the rendered keyframes and metrics.

`Read` `.cli-demo/f1.png`, `f2.png`, `f3.png` and check:

- **No setup leakage** — no cd/clear/install/prompt churn visible (all should be `Hide`n).
- Prompt is the clean `$ `; the typed command isn't clipped by `Width`.
- **Payoff actually rendered** — no `command not found`, no traceback, not empty/half-streamed,
  and the command actually *ran* (a stray literal `Enter` on screen means a `Type "..." Enter`
  one-liner — split it onto two lines).
- Output isn't truncated vertically or ugly-wrapped; theme is legible (this catches
  headless-render problems early).
- `f3` is a clean held frame, not mid-animation.
- **Metrics**: keep total duration ~8–20s (estimate from the tape: sum of `Sleep`s plus
  roughly `TypingSpeed` × characters typed). SVG size reasonable — warn >1 MB, flag >2 MB →
  trim duration, lower `Set Framerate`, shrink `Width`/`Height`, or as a last resort render
  with embedded fonts dropped (`evp-run.sh … -- --no-embed-fonts`). A `wait timed out` line in
  the render output (or an unexpected multi-second freeze in the animation) means a `Wait`
  pattern never appeared — switch that `Wait` to `Sleep` or fix the pattern.
