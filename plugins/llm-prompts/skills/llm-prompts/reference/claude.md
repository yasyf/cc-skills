# Claude (Anthropic)

Guidance for Claude Opus 5 / 5.5 (`claude-opus-5`, `claude-opus-5-5`). Sourced from Anthropic's Opus 5 prompting guidance and Dec 2026 unhobbling findings. Frontier Claude models self-verify, parallelize tool calls, and use interleaved adaptive thinking natively — remove carried-over scaffolding when upgrading rather than layering new rules on top.

## Effort first

`effort` trades reasoning depth against token spend and latency. On Opus 5 / 5.5 the default is `high`.

- **`low` / `medium`** — strong quality at a fraction of the tokens and latency; primary lever for cost and speed wherever evals hold.
- **`high`** — default baseline; start here and sweep from evals.
- **`xhigh`** — step up for demanding coding and agentic work.
- **`max`** — test where maximum capability outweighs spend; can overthink simple tasks.

If output looks shallow, try higher `effort` before adding prompt instructions, checklists, or verification scaffolding. Avoid ALL-CAPS emphasis boosters (`IMPORTANT`, `MUST`, `CRITICAL`, `NEVER`) — they act as an uncalibrated secondary effort signal (+11% cost, 0 accuracy gain).

## Adaptive thinking and Opus 5.5 reasoning-scaffold refusal risk

Adaptive thinking is **on by default** when no `thinking` field is passed. Keep it on and lower `effort` for cheaper calls rather than disabling thinking (`thinking: {type: "disabled"}` is rejected at `xhigh`/`max`).

**Do not add reasoning scaffolds on Opus 5.5+.** Instructions telling the model to use `<thinking>` tags, call a `think` tool, or "reason out loud" before acting conflict with native interleaved thinking and can trigger **request declines/refusals** on Opus 5.5. Remove all explicit chain-of-thought and `<thinking>` instructions from system prompts.

If an integration keeps `thinking: {type: "disabled"}` at `high` or below and sees leaked tags or plain-text tool calls, use one plain instruction:

```text
When using a tool, keep any preamble to one sentence. If no tool fits the request, say so instead of guessing. Omit internal or system XML tags from your response.
```

## Token budgets and time signals

`max_tokens` caps total output (thinking plus visible response). Budgets carried over from thinking-off models starve late-stage completion (e.g., 6k vs 40k dropped late-shift completion from 100% to 41%). At `xhigh` or `max`, start `max_tokens` at 64k+.

Expose real deadlines, timeouts, and speed-vs-thoroughness priorities in the prompt so Opus 5.5 can pace work and parallelize appropriately. Avoid arbitrary premature handoff limits (like fixed tool-call caps) that force early stops.

## Verification and self-correction

Opus 5 / 5.5 verifies its own work and catches mistakes natively. Strip carried-over verification rituals ("double-check your answer", "verify against these criteria before finishing", "use a subagent to verify") — they add ~23% cost (and intermediate reviewers +89%) with no accuracy gain. Verify finished deliverables against clear completion criteria or mechanical checks (tests, linters, compilers) instead.

To keep self-corrections concise in user-facing products:

```text
Correct an earlier statement only when the error would change the user's code, conclusions, or decisions. State the correction briefly and continue; fix minor slips quietly without narrating them.
```

## Response and deliverable length

`effort` controls how much Claude *thinks*, not how much it *says*. Control visible prose length and written document length explicitly with positive framing:

```text
Keep responses focused and concise, spending most of the response on the main answer. Match written document length to the substance needed without filler sections or redundant summaries.
```

## Task scope and progress updates

For narrow tasks where scope expansion is undesirable, state scope plainly:

```text
Deliver what was asked at the intended scope. Make routine judgment calls yourself, and check in only when different readings would lead to materially different work. If a better approach exists, note it in one sentence and proceed as asked.
```

To tune agentic narration:

```text
Before your first tool call, state your plan in one sentence. While working, update only on meaningful findings or direction changes. Lead the final response with the outcome, followed by supporting detail.
```

## Subagent spawning

Opus 5 / 5.5 delegates readily. Avoid mandatory delegation rules or fixed specialist org-chart roles (+55% cost from duplicate lookups); let Claude handle focused work inline and delegate only when tasks are genuinely independent and parallelizable:

```text
Delegate to a subagent only for large tasks that are genuinely independent and context-isolated, such as a broad multi-file investigation. Handle tasks you can finish in a handful of tool calls directly, and avoid spawning subagents just to double-check your own work.
```

## Default-to-action vs hold

Set the action posture clearly without aggressive language:

```text
<default_to_action>
Implement requested changes directly rather than only suggesting them. Use tools to inspect missing details instead of guessing.
</default_to_action>
```

Or to hold back until confirmed:

```text
<do_not_act_before_instructions>
Default to research, analysis, and recommendations until the user explicitly asks for file edits or side-effecting actions.
</do_not_act_before_instructions>
```

## Grounding and parallel tool calls

Frontier Claude parallelizes independent tool calls and reads code before answering with light guidance — drop older ALL-CAPS blocks:

```text
<parallel_tools>
Call independent tools in parallel in a single turn. Run dependent calls sequentially once prerequisite values are known; avoid guessing missing parameters.
</parallel_tools>
```

```text
<grounded_code_answers>
Read referenced files before making claims about their behavior. Ground explanations in inspected code and note anything left unverified.
</grounded_code_answers>
```

## Code-review harnesses

Opus 5 / 5.5 reviews code with high precision and recall. Avoid qualitative filters like "only report high-severity issues" in the discovery pass (the model follows them literally and under-reports). Collect findings with confidence and severity, or set a concrete behavioral bar ("report bugs that cause wrong behavior, test failures, or misleading results; skip pure style preferences").

## Frontend aesthetics

When building UI, either provide an explicit palette/type/layout spec or ask the model to propose concrete visual directions before implementing. If adding a brief style nudge, keep it calm and positive:

```text
<frontend_aesthetics>
Tailor typography, color palette, layout, and motion to the product's domain rather than defaulting to generic templates or cliched purple-on-white gradients.
</frontend_aesthetics>
```

## Current API constraints (Opus 5+)

- **Adaptive thinking on by default** — revisit `max_tokens` (covers thinking + visible text); `thinking: {type: "disabled"}` returns 400 at `xhigh` or `max`; manual `thinking: {type: "enabled", budget_tokens: N}` returns 400.
- **No non-default sampling params** — passing `temperature`, `top_p`, or `top_k` returns 400.
- **No assistant prefill** — prefilling the final assistant turn returns 400; use structured outputs or `output_config.format`.
- **Caching & context** — 512-token minimum cacheable prompt, 1M-token default context window, mid-conversation `role: "system"` supported, and `stop_reason: "refusal"` handling recommended.
- **Self-identification** — when a prompt needs the model string, state it directly (e.g., `claude-opus-5-5`).
