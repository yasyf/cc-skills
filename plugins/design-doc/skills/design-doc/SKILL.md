---
name: design-doc
description: Run an assumptions-first architecture design and ship it as an interactive design doc. Ground truths land in a register with stable IDs, every design fork goes through a question round with a recorded escape hatch, an adversarial review attacks the middle draft, and every estimate is gated on a named spike. The deliverable is a registers.json-driven single-file HTML doc that opens on a hand-written executive summary, cites every entry by a human-readable handle, carries declared interactive components, and answers questions in the page when an AI config is deployed beside it, plus a generated PDF, written as a humble proposal that explains and asks for feedback. Use when asked to "write a design doc", "architecture proposal", "help me design <system>", "redesign <system>", "assumptions-first design", or to turn a systems discussion into a reviewable design document.
allowed-tools: Bash(python3:*, ls:*, cat:*, pdftoppm:*, wrangler:*, npm:*, open:*, wlm:*, slop-cop:*, uvx:*, ssh:*, rsync:*, cc-present:*), Read, Write, Edit, Glob, Grep, AskUserQuestion
---

# design-doc

gemini-4-argon writes and revises all prose, including summaries, plain
twins, handles, revision notes, and publication text. The session hands it the
facts and the rules (the writing contract, the slop-cop rules, the length caps)
through `gemini -m gemini-4-argon --skip-trust -p`, lands the reply verbatim, and collects
evidence and publishes the result itself. Prose helpers call the same model
through `gemini --skip-trust -p`, with no fallback model.

An architecture design is a stack of decisions on top of a stack of assumptions. This skill runs the design as a conversation — the user decides everything — and renders the result as a document where every claim traces back to an assumption, a decision, and the question round that produced it.

One command drives the mechanical parts:

```bash
TOOL="python3 ${CLAUDE_PLUGIN_ROOT}/skills/design-doc/scripts/design.py"
$TOOL scaffold --title <name>   # fresh ./<slug>/ directory for this one design doc
$TOOL scaffold --example        # ./tinyq/, a small filled-in worked example
$TOOL check <dir>               # lint the registers, the plain twins, the diagram source and the summary deck; errors exit non-zero, --strict makes the publish-blocking warnings errors too
$TOOL summary-text <dir>        # the deck as Markdown, one ## section per panel; the gates' input
$TOOL plainify <dir> [--only DQ3,A2] [--dry-run]
$TOOL glossary <dir>            # terms the prose uses and the glossary lacks, as candidate entries
$TOOL build <dir>               # compile components/*.tsx into components.js; only for a doc with a components/ directory
$TOOL render-check <dir>        # render every Mermaid block in headless Chrome; fail on a parse error or a page exception
$TOOL pdf <dir>                 # print the doc through the template's print stylesheet into <dir>/design-doc.pdf
$TOOL snapshot <dir> --note "…" --item "…" # stamp a revision the changes-since view diffs against; note is the reader-facing headline, each --item one change
$TOOL links <dir> [--fetch] [--missing] # every decision and open item with its pull-request links and status; --fetch asks GitHub whether each link merged and reports drift, --missing lists the entries still unlinked
```

Read [reference/method.md](reference/method.md) before Phase 1, [reference/writing.md](reference/writing.md) before Phase 5, and [reference/publish.md](reference/publish.md) before Phase 6 — the method file is the round/register protocol, the writing file is the voice contract, the publish file is the hosting flow. [reference/schema.md](reference/schema.md) is the field-by-field contract for the JSON files; scaffold the tinyq example when you want a filled register next to the schema.

## Scope

This skill stops at the design. Its outputs are a decision record and a document; implementation code is a different task that starts after the proposal survives review. Four gates keep the record honest:

- Design forks are the user's to decide. Every fork goes through a round, even when one option looks obviously right: the record of *why* is worth more than the saved exchange.
- `qa-log.json` is verbatim and append-only. Clean up spelling in answers, change nothing of substance, and skip explain-only exchanges; it is a decision log, not a transcript.
- The adversarial review artifact stays out of the rendered doc. Only the decisions it drove ship; a findings section reads as self-congratulation and tells the reader nothing.
- The doc carries no vanity counts ("27 entries", "9 spikes pending"). Numbers appear when they describe the system, not the effort.

## Steps

| To | Run | Read first |
| --- | --- | --- |
| Look up a term or status | | [terminology.md](reference/terminology.md) when one is unclear |
| Scaffold, diagnose (Phase 0) | `$TOOL scaffold --title <name>` | [diagnosis.md](reference/diagnosis.md) before the interview |
| Assumptions, fork rounds (Phases 1–2) | `cc-present:present`; AskUserQuestion only without it | [rounds.md](reference/rounds.md) before the first round |
| Review, twins, handles (Phase 3) | `codex`; `$TOOL plainify` in the foreground, `timeout: 600000` | [review.md](reference/review.md) before the review |
| Numbers (Phase 4) | | [quantitative.md](reference/quantitative.md) when the design has a numbers story |
| Deck, figures, five gates, PDF (Phase 5) | `summary-text`, `slop-cop`, `check --strict`, `render-check`, `pdf` | [document.md](reference/document.md) before drafting `summary.html` |
| Publish, snapshot, links (Phase 6) | `snapshot`, `wrangler deploy`, `links --fetch` | [handoff.md](reference/handoff.md) before staging `dist/`; never commit `ai.json` |
| Cursor | | [cursor.md](reference/cursor.md) when running as a Cursor plugin |
| Fix a failure | | [common-issues.md](reference/common-issues.md) when a command or the page fails |
