---
name: llm-prompts
description: Research-backed, provider-agnostic guidance for writing LLM prompts and agent instructions — positive framing, XML structure, contrastive examples, outcome-first agentic contracts, effort-first tuning, and provider knobs. Use when writing or revising a system prompt, agent or tool instructions, a tool description, or few-shot examples; or when the user asks to improve a prompt.
---

# Writing LLM Prompts

Prompt engineering is the wording of a single instruction. Context engineering is the architecture around it — tools, memory, sub-agents, retrieval, how context is layered and ordered. For production agents the architecture matters more than any one phrasing. Harness structure that patched gaps in older models becomes pure cost and accuracy drag on frontier models (Claude Opus 5 / 5.5, Fable 5.1 / 5.2). The principles below are provider-agnostic; per-model knobs live in `reference/`.

## Where to read

| To | Read first |
| --- | --- |
| Write or revise any prompt | [principles.md](reference/principles.md) for the seven core rules and their contrastive examples; read when you draft or rewrite prompt text |
| Prompt a frontier model | [frontier-models.md](reference/frontier-models.md); read when you set the outcome, the effort lever, or the scope of an instruction |
| Lay out a prompt with tags or write self-check criteria | [xml-structure.md](reference/xml-structure.md); read when you choose tag names or a declarative test |
| Write agent, tool, or subagent instructions | [agentic-design.md](reference/agentic-design.md); read when you pick tools, delegation, budgets, or legacy contract blocks |
| Compare provider effort, verbosity, and thinking knobs | [providers.md](reference/providers.md); read when you target more than one provider or pick a knob |
| Tune for Claude | [claude.md](reference/claude.md); read when the target is Claude Opus 5 / 5.5 |
| Tune for OpenAI | [openai.md](reference/openai.md); read when the target is GPT-5.x or a model that still needs the XML contract blocks |
| Tune for Gemini | [gemini.md](reference/gemini.md); read when the target is Gemini |
| Cite the evidence behind a rule | [research.md](reference/research.md); read when you need a finding or its source |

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
