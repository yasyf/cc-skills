---
name: llm-prompts
description: Research-backed, provider-agnostic guidance for writing LLM prompts and agent instructions — positive framing, XML structure, contrastive examples, outcome-first agentic contracts, effort-first tuning, and provider knobs. Use when writing or revising a system prompt, agent or tool instructions, a tool description, or few-shot examples; or when the user asks to improve a prompt.
---

# Writing LLM Prompts

Prompt engineering is the wording of a single instruction. Context engineering is the architecture around it — tools, memory, sub-agents, retrieval, how context is layered and ordered. For production agents the architecture matters more than any one phrasing. Harness structure that patched gaps in older models becomes pure cost and accuracy drag on frontier models (Claude Opus 5 / 5.5, Fable 5.1 / 5.2). The principles below are provider-agnostic; per-model knobs live in `reference/`.

## Core principles

Seven research-backed rules govern every prompt. Each traces to a finding in `reference/research.md`.

### 1. Positive framing over negation

Tell the model what to do rather than only what to avoid. Models handle negation poorly at the token level, and instruction-following degrades with negative framing. Replace a `<forbidden_patterns>` block with `<preferred_patterns>`. When a negative constraint is unavoidable (safety, data loss), pair it with the positive alternative and the reason.

```text
# Avoid
Do not bundle multiple facts. Avoid unsupported claims.

# Prefer
Each claim is atomic — one verifiable fact, grounded in the source.
This lets downstream systems validate each claim independently.
```

### 2. Contrastive examples over separated good/bad

Pair correct and incorrect side by side in labeled `<example>` tags, each with a one-line reason. Contrastive pairs beat good-only or bad-only sets. A standalone `<bad_examples>` block with no adjacent correct counterpart is counterproductive.

```text
<examples>
<example label="incomplete">
"Revenue increased by 50%"
Missing: whose revenue, which timeframe — not verifiable alone.
</example>
<example label="self-contained">
"Acme's Q3 2025 revenue increased by 47% year over year"
Entity, metric, timeframe, baseline all present.
</example>
</examples>
```

### 3. Clear language over emphasis markers

Replace `CRITICAL:`, `IMPORTANT:`, `MUST:`, and `NEVER:` with a plain statement explaining *why* the constraint exists. ALL-CAPS boosters act as an uncalibrated secondary effort signal on frontier models (+11% cost with no accuracy gain) and overtrigger instruction following. Use `effort` to control depth instead.

```text
# Avoid
IMPORTANT: Each question must ask for ONE value. NEVER ask for comparisons.

# Prefer
Each question asks for one value that can be looked up directly. A question
comparing two values is analytical, not a lookup — it needs interpretation.
```

### 4. Match complexity to model capability

Strong models do worse with over-constrained prompts; instruction-following degrades as the rule list grows. Write the shortest prompt that produces the right output, delete legacy rules when upgrading models, and add a constraint only after observing the specific failure it prevents.

### 5. Reasoning first, structure second

Keep the reasoning step in free text (or rely on native adaptive thinking). A JSON or constrained schema on the reasoning step drops accuracy sharply by forcing answer-before-reasoning ordering. Let the model reason freely, then capture structure in a separate step: a structured-output call, a follow-up request, or a dedicated `format` field. On Opus 5.5+, avoid explicit reasoning scaffolds (`<thinking>` tags, think tools, or "reason out loud" instructions) — interleaved thinking is native and visible-reasoning instructions can trigger request refusals.

### 6. Declarative completion criteria over checklists and verification rituals

State what a correct finished output looks like without prescribing procedural PASS/FAIL steps or appending "double-check your work" verification rituals. Frontier models self-verify natively; verification rituals add ~23% cost with no accuracy gain, and intermediate per-stage quality reviewers add ~89% cost. Check finished work against concrete completion criteria or mechanical gates (tests, linters, typecheckers) instead.

```text
# Avoid: procedural gate + verification ritual
Step 1: identify the entity — if generic, SKIP.
Step 2: check if permanent — if study-specific, SKIP.
Before finishing, double-check every claim twice.

# Prefer: declarative criteria
<success_criteria>
A claim is extractable when it names a specific entity, describes a permanent
property (not study-specific), and would be independently citable.
</success_criteria>
```

### 7. Documents at top, query at bottom

For long-context prompts, put reference material first and the instruction or query last. All major providers confirm this ordering; one reports up to 30% quality improvement from it.

## What changed for frontier models

### Outcome-first prompting

State the destination, not the route. Define the expected outcome, completion criteria, allowed side effects, evidence rules, and output shape; let the model pick the path. Prescribe step order only when order or completeness genuinely matters (a fixed audit order, a required safety sequence).

```text
Resolve the request end to end.
Success: the decision follows from the provided data; any allowed action is
completed before responding; the reply includes completed_actions and blockers.
Allowed side effects: read-only lookups, and the single action named above.
```

### Effort first, structure second

Use `effort` as the first lever. When work looks shallow on a frontier model, try higher `effort` before adding prompt instructions, checklists, or scaffolding. Add targeted prompt structure only when evals show a specific failure mode that effort alone does not fix, and strip carried-over scaffolding whenever you upgrade model generations.

### Literal instruction-following and explicit scope

Modern models follow instructions literally and will not silently generalize one item's rule to all items. State scope explicitly: "apply this to every section, not just the first." On a mid-conversation change, say which earlier rules still hold:

```text
<task_update>
For the next response only: [instruction].
All earlier instructions still apply unless they conflict with this update.
</task_update>
```

## XML tag structure

XML tags constrain structure without constraining reasoning, and outperform JSON/YAML for organizing a prompt. Use descriptive, self-documenting tag names: `<instruction>`, `<context>`, `<output_format>`, `<examples>`, `<success_criteria>`, `<filtering_criteria>`, `<preferred_patterns>`, `<key_constraints>`.

Self-check criteria state the test declaratively rather than as a step-by-step script:

```text
<merge_test>
Two claims describe the same fact when they would produce the same headline.
Same headline, different wording → merge. Two headlines → keep separate.
</merge_test>
```

## Agentic and tool-use design

Prefer clean boundaries and general tools over heavy prompt choreography:

- **General tools over narrow wrappers.** Give agents general tools with simple interfaces (shell, file tools, SQL) rather than overlapping single-purpose tools that cap capability. Keep narrow tools only where they enforce a real safety/security boundary or win in evals.
- **Opt-in delegation, not fixed org charts.** Say when spawning subagents is worthwhile (genuinely independent, context-isolated work) and eliminate mandatory delegation to specialist roles (+55% cost from duplicate lookups). A single frontier agent with on-demand skills often outperforms a specialist team.
- **Expose real resource signals.** Give agents actual time limits, token budgets, and speed-vs-thoroughness priorities so they can pace work and parallelize effectively. Avoid undersized output budgets or arbitrary premature handoff caps (e.g., 50-tool-call limits) that force early stops.
- **Avoid carried-over contract bloat.** Legacy blocks like `<verification_loop>`, `<completeness_contract>`, and `<tool_persistence_rules>` patched older/weaker models (full templates remain in `reference/openai.md` for models that still need them). On Opus 5 / 5.5, replace them with clear completion criteria and mechanical verification on finished work.

## Provider knobs at a glance

| Provider | Reasoning / effort (default) | Verbosity | Thinking default |
|---|---|---|---|
| Anthropic Opus 5 / 5.5 | `effort`: `low`–`max`, default `high`; `low`/`medium` for cost, `xhigh` for demanding coding/agentic | prompt for length explicitly; effort tunes thinking, not prose length | adaptive thinking **on** by default; avoid explicit reasoning scaffolds on 5.5+ |
| OpenAI GPT-5.x / 6.x | `reasoning_effort`: `none`–`xhigh`, default `medium` | `verbosity`, default `medium`; `low` is often a good start | internal reasoning; no explicit CoT prompt |
| Google Gemini 3 / 4 | `thinkingLevel`: `minimal`–`high` | — | thinking on; keep `temperature` at `1.0` |

Defer per-model detail to `reference/`.

## Common pitfalls

1. **Emphasis boosters instead of `effort`.** `CRITICAL:`/`IMPORTANT:`/`MUST`/`NEVER` add ~11% cost with no accuracy gain. Explain why the constraint exists and tune `effort`.
2. **Verification rituals and redundant reviewers.** Telling frontier models to "double-check" (+23% cost) or adding intermediate evaluator agents (+89% cost) wastes tokens. Verify finished work against clear completion criteria or mechanical gates.
3. **Reasoning scaffolds on Opus 5.5+.** `<thinking>` tags, think tools, and "reason out loud" instructions can trigger request declines/refusals; interleaved thinking is native.
4. **Mandatory specialist subagents.** Forcing delegation for routine lookups or fixed org-chart roles adds ~55% cost. Let the model split work by context.
5. **Undersized budgets and hidden deadlines.** Low `max_tokens` carried from thinking-off models or premature handoff caps starve completion; hidden timeouts mis-pace work.
6. **`<forbidden_patterns>` instead of `<preferred_patterns>`.** State what to do; pair necessary negations with the positive alternative.
7. **Separated bad/good examples.** Always use adjacent contrastive pairs, each with a one-line reason.
8. **Over-constraining strong models.** Shorter, clearer prompts win. Add a constraint only after observing its failure mode, and prune legacy rules on model upgrades.
9. **JSON-mode for the reasoning step.** Reason freely first; extract structure separately.
10. **Adding prompt bloat before trying higher `effort`.** Raise `effort` first when output looks shallow; add targeted instructions only for specific observed gaps.

## Reference

- `reference/claude.md` — Anthropic Claude Opus 5 / 5.5: effort levels, adaptive thinking, Opus 5.5 reasoning-refusal risk, budget signals, scope/verbosity tuning, and API constraints.
- `reference/openai.md` — OpenAI GPT-5.x+: reasoning effort, verbosity, and legacy agentic XML contract blocks.
- `reference/gemini.md` — Google Gemini: thinkingLevel, temperature, few-shot-over-instructions, thought signatures.
- `reference/research.md` — the findings table behind the core principles, with sources.
