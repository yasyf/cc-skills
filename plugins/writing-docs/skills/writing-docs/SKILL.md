---
name: writing-docs
description: Use when writing or revising project documentation of any kind — a README, docs-site landing page, tutorial, quickstart, how-to guide, reference page, API doc, cheat sheet, examples catalog, limitations or FAQ page, or changelog — and when consolidating, auditing, or rebuilding a whole docs set. Applies the Diataxis framework (one mode per page), a technical-builder voice, runnable code-sample rules, the conversion skeleton for READMEs and landing pages, standalone-README design, consolidation by rewriting, mechanical honesty gates that test docs claims against the real package, findability rules, delegated-prose work orders, ship discipline, and a triaged slop-cop prose-lint pass. Triggers on "write/rewrite/improve the docs", "write a README", "consolidate/merge the docs", "audit the docs", "write a tutorial", "document this", "getting-started page", "write a cheat sheet", "build an examples catalog", or any natural-language documentation task.
---

# Writing Docs

Documentation serves four distinct reader needs, and the largest source of bad docs is letting those modes bleed together. The second largest is publishing claims nobody executed: every documented symbol, snippet, and sample output is verified against the real package before it ships (see Honesty gates below). A wrong doc is worse than a missing one, because readers trust and act on it.

Run `slop-cop check <file> --lang=markdown` on every page you touch and triage every finding: fix genuine tells, keep deliberate voice moves.

When delegating docs work to another agent, pass this skill and its relevant reference files by path rather than paraphrasing them in the prompt — paraphrased instructions drift, and a delegating prompt should not override the skill's rules. See `references/work-orders.md` for multi-slice work orders.

## Jobs and references

| To | Read first |
| --- | --- |
| Pick the job, or write or revise one page | [one-page.md](references/one-page.md); read when you start any page |
| Classify a page, choose its sections, or make a capability findable | [diataxis.md](references/diataxis.md); read when a page's mode or sections are unclear |
| Write narrative prose or triage slop-cop findings | [voice-and-style.md](references/voice-and-style.md); read when you draft prose or triage a finding |
| Write a README or docs landing page | [readme.md](references/readme.md) for the skeleton; [standalone-readme.md](references/standalone-readme.md) when the README is the only doc |
| Write a cheat sheet or examples catalog | [reference-genres.md](references/reference-genres.md); read when the page is one of those formats |
| Write a quickstart, or work in Great Docs or Quarto | [great-docs-quarto.md](references/great-docs-quarto.md); read when you touch embeds, aliases, widgets, or the build |
| Verify docs claims before ship | [honesty-gates.md](references/honesty-gates.md); read when you run any of the gates below |
| Consolidate or rebuild a docs set | [consolidation.md](references/consolidation.md) for the process; [worked-example.md](references/worked-example.md) for a real rebuild end to end |
| Delegate a docs slice to another agent | [work-orders.md](references/work-orders.md); read when you write a work order |
| Commit, ship, or run the pre-merge pass | [checklist.md](references/checklist.md#ship-discipline); read before you commit or merge docs |
| Work in Cursor | [cursor.md](references/cursor.md); read when you run in the Cursor IDE, Cloud Agents, or cursor-agent |
| Recall the README, quickstart, or consolidation summary | [job-summaries.md](references/job-summaries.md); read when this table names no page for your need |

## Honesty gates

Before any docs change ships, four mechanical gates verify what the pages claim (`references/honesty-gates.md`):

1. **Reflection gate** — assert every documented symbol and signature against the real package via import + inspect. Missing symbol → stop and fix the draft.
2. **Extract-and-run** — extract and execute every runnable block through the real engine; syntax-check blocks that cannot run standalone.
3. **Regenerated output** — paste sample CLI output from a live run, trimmed with a real comment, rather than hand-typing it.
4. **Parity-gated demos** — record interactive and animated demos from the real tool and replay deterministically; label anything recorded honestly.

## Run slop-cop

Run `slop-cop check path/to/page.md --lang=markdown` on every touched doc and triage every finding (keep/fix policy in `references/voice-and-style.md`).

`slop-cop` is a Go binary (from the `slop-cop` plugin, GitHub Releases, or `go install`), not a PyPI package — do not run `uvx slop-cop`. If it is missing from `PATH`, invoke the `slop-cop:slop-cop-check` skill. Pass `--lang=markdown` for `.md`, `.mdx`, and `.qmd` so code blocks, links, headings, and front matter are masked. Run slop-cop in CI as a report rather than a hard gate, and do not reflow untouched lines just to satisfy it.
