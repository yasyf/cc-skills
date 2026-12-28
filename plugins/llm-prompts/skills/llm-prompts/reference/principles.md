# Core principles

Seven research-backed rules govern every prompt. Each traces to a finding in `reference/research.md`.

## 1. Positive framing over negation

Tell the model what to do rather than only what to avoid. Models handle negation poorly at the token level, and instruction-following degrades with negative framing. Replace a `<forbidden_patterns>` block with `<preferred_patterns>`. When a negative constraint is unavoidable (safety, data loss), pair it with the positive alternative and the reason.

```text
# Avoid
Do not bundle multiple facts. Avoid unsupported claims.

# Prefer
Each claim is atomic — one verifiable fact, grounded in the source.
This lets downstream systems validate each claim independently.
```

## 2. Contrastive examples over separated good/bad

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

## 3. Clear language over emphasis markers

Replace `CRITICAL:`, `IMPORTANT:`, `MUST:`, and `NEVER:` with a plain statement explaining *why* the constraint exists. ALL-CAPS boosters act as an uncalibrated secondary effort signal on frontier models (+11% cost with no accuracy gain) and overtrigger instruction following. Use `effort` to control depth instead.

```text
# Avoid
IMPORTANT: Each question must ask for ONE value. NEVER ask for comparisons.

# Prefer
Each question asks for one value that can be looked up directly. A question
comparing two values is analytical, not a lookup — it needs interpretation.
```

## 4. Match complexity to model capability

Strong models do worse with over-constrained prompts; instruction-following degrades as the rule list grows. Write the shortest prompt that produces the right output, delete legacy rules when upgrading models, and add a constraint only after observing the specific failure it prevents.

## 5. Reasoning first, structure second

Keep the reasoning step in free text (or rely on native adaptive thinking). A JSON or constrained schema on the reasoning step drops accuracy sharply by forcing answer-before-reasoning ordering. Let the model reason freely, then capture structure in a separate step: a structured-output call, a follow-up request, or a dedicated `format` field. On Opus 5.5+, avoid explicit reasoning scaffolds (`<thinking>` tags, think tools, or "reason out loud" instructions) — interleaved thinking is native and visible-reasoning instructions can trigger request refusals.

## 6. Declarative completion criteria over checklists and verification rituals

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

## 7. Documents at top, query at bottom

For long-context prompts, put reference material first and the instruction or query last. All major providers confirm this ordering; one reports up to 30% quality improvement from it.
