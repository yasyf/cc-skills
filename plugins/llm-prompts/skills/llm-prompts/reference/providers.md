# Provider knobs at a glance

| Provider | Reasoning / effort (default) | Verbosity | Thinking default |
|---|---|---|---|
| Anthropic Opus 5 / 5.5 | `effort`: `low`–`max`, default `high`; `low`/`medium` for cost, `xhigh` for demanding coding/agentic | prompt for length explicitly; effort tunes thinking, not prose length | adaptive thinking **on** by default; avoid explicit reasoning scaffolds on 5.5+ |
| OpenAI GPT-5.x / 6.x | `reasoning_effort`: `none`–`xhigh`, default `medium` | `verbosity`, default `medium`; `low` is often a good start | internal reasoning; no explicit CoT prompt |
| Google Gemini 3 / 4 | `thinkingLevel`: `minimal`–`high` | — | thinking on; keep `temperature` at `1.0` |

Defer per-model detail to `reference/`.

## Reference

- `reference/claude.md` — Anthropic Claude Opus 5 / 5.5: effort levels, adaptive thinking, Opus 5.5 reasoning-refusal risk, budget signals, scope/verbosity tuning, and API constraints.
- `reference/openai.md` — OpenAI GPT-5.x+: reasoning effort, verbosity, and legacy agentic XML contract blocks.
- `reference/gemini.md` — Google Gemini: thinkingLevel, temperature, few-shot-over-instructions, thought signatures.
- `reference/research.md` — the findings table behind the core principles, with sources.
