---
name: writing-docs
description: Use when writing or revising project documentation of any kind — a README, docs-site landing page, tutorial, quickstart, how-to guide, reference page, API doc, cheat sheet, examples catalog, limitations or FAQ page, or changelog — and when consolidating, auditing, or rebuilding a whole docs set. Applies the Diataxis framework (one mode per page), a technical-builder voice, runnable code-sample rules, the conversion skeleton for READMEs and landing pages, standalone-README design, consolidation by rewriting, mechanical honesty gates that test docs claims against the real package, findability rules, delegated-prose work orders, ship discipline, and a triaged slop-cop prose-lint pass. Triggers on "write/rewrite/improve the docs", "write a README", "consolidate/merge the docs", "audit the docs", "write a tutorial", "document this", "getting-started page", "write a cheat sheet", "build an examples catalog", or any natural-language documentation task.
---

# Writing Docs

Documentation serves four distinct reader needs, and the largest source of bad docs is letting those modes bleed together. The second largest is publishing claims nobody executed: every documented symbol, snippet, and sample output is verified against the real package before it ships (see Honesty gates below). A wrong doc is worse than a missing one, because readers trust and act on it.

Run `slop-cop check <file> --lang=markdown` on every page you touch and triage every finding: fix genuine tells, keep deliberate voice moves.

When delegating docs work to another agent, pass this skill and its relevant reference files by path rather than paraphrasing them in the prompt — paraphrased instructions drift, and a delegating prompt should not override the skill's rules. See `references/work-orders.md` for multi-slice work orders.

## Pick the job

- **Write or revise one page.** Identify the reader and goal, pick one Diataxis mode below, front-load substance in the builder voice with a runnable example, verify claims with the honesty gates, and run `slop-cop`.
- **Write or rebuild a README or landing page.** `references/readme.md` owns the skeleton and conversion craft; `references/standalone-readme.md` owns the no-docs-site branch.
- **Consolidate or rebuild a docs set.** `references/consolidation.md` owns the process (audit, merge map, rewrite, aliases, link sweep); `references/work-orders.md` owns how slices delegate; `references/worked-example.md` walks a real 22-to-10-page rebuild end to end.

Hold every draft to Write the Docs fundamentals: skimmable, exemplary (always an example), consistent, current, nearby, unique, cumulative, complete. Prefer ARID over strict DRY — a task page may restate a key fact, but link instead of duplicating whole sections.

## Diataxis: one mode per page

Classify the page before writing. The mode dictates what belongs on the page:

| Mode | Serves | Contains | Keeps out |
|------|--------|----------|-----------|
| **Tutorial** | Learning by doing | One guaranteed-to-work path from zero to a first result | Alternatives, options, "you could also", deep why |
| **How-to** | Doing one real task | The shortest correct path for a competent reader | Concept teaching, exhaustive option lists |
| **Reference** | Looking a fact up | Accurate, complete, neutral tables and signatures | Narrative, opinion, step-by-step |
| **Explanation** | Understanding | Concepts, tradeoffs, history, the why | Step-by-step instructions, first statement of a fact |

If a tutorial makes you want to explain a concept, link out to an explanation page instead of inlining it. Map repo directories to modes and assign each existing page one mode without building empty four-folder scaffolding. `references/diataxis.md` carries required sections per page type plus findability rules (task-phrased headings, narrative home for every "where do I…" question). Cheat sheets and examples catalogs are formats of reference and how-to — see `references/reference-genres.md`.

## Voice and style

Write as a technical builder: someone who built the thing, explains it clearly, and has clear opinions about tradeoffs. The voice governs narrative prose; procedure steps stay imperative; reference pages stay neutral. Lead with the point, then elaborate; use first person freely ("we" only for shared technical reality); assert cleanly without hedging; use active voice, present tense, one term per concept; open on substance (no "This page explains", no pre-announced structure, no pre-emptive nannying — reserve flat warning callouts for genuine footguns); keep internals, packaging, and history out of task pages, reference pages, and the README. Full rules, opener register, and slop-cop triage policy live in `references/voice-and-style.md`.

## Code samples

- Complete and copy-pasteable: imports, setup, no fragment that errors. One intro sentence before each sample.
- Mark omissions with a real language comment, not a bare ellipsis.
- Show real, verified output; normalize variable values (ports, session IDs, timestamps) to visible placeholders — regenerate output via Gate 3 in `references/honesty-gates.md`.
- Safe fictional placeholders only (`example.com`, RFC-reserved IPs, `USER_ID`) — no real PII, secrets, or credentials.
- Real code in the target language, contrasting success against error when behavior differs (no pseudocode in user-facing docs).

## Runnable and tested docs

Keep example code in real source files under test and embed it into the page instead of retyping, so the page and tested code cannot diverge; run examples in CI so a stale example fails the build. Demo media follows the same rule: recorded from a real run of the exact command it sits under, with its generator committed.

State the run convention once and use it verbatim everywhere (e.g., `uvx <tool> ...`). Name one canonical, live-today install method with no release-timeline narration or stacked alternates; every later command runs the exact artifact the install produced. A genuinely distinct path (auto-installing plugin, real `[extra]`) earns one line; a redundant alternate earns zero.

## Honesty gates

Before any docs change ships, four mechanical gates verify what the pages claim (`references/honesty-gates.md`):

1. **Reflection gate** — assert every documented symbol and signature against the real package via import + inspect. Missing symbol → stop and fix the draft.
2. **Extract-and-run** — extract and execute every runnable block through the real engine; syntax-check blocks that cannot run standalone.
3. **Regenerated output** — paste sample CLI output from a live run, trimmed with a real comment, rather than hand-typing it.
4. **Parity-gated demos** — record interactive and animated demos from the real tool and replay deterministically; label anything recorded honestly.

## READMEs, quickstarts, and consolidation

- **READMEs & landing pages** (`references/readme.md`, `references/standalone-readme.md`): convert a visitor in one screenful — pain-naming opener, one get-started path with demonstrated output, use cases showing real code and observed behavior, an agent-paste block, and a funnel ending. Raw GitHub Markdown (no shortcodes or embed markers).
- **Quickstarts & tutorials** (`references/great-docs-quarto.md`): one language, one use case, zero branches, destination and time budget up front, first success under five minutes, ≤10 steps, driven by the repo's committed runnable example.
- **Consolidating a docs set** (`references/consolidation.md`, `references/worked-example.md`): set a reduction target, pick each page's one job, audit defects and gems, build an explicit merge map (`merge` / `stay-standalone` / `kill`), rewrite merged pages coherently with `aliases:` frontmatter for killed URLs, and sweep links so dead references hit zero.

## Ship discipline

Docs CI on the pushed commit is the gate, not a local build. Commit atomically per concern (one merge, one page family, or one link sweep per commit), and verify dead killed-page references are zero (`git grep`). Keep changelogs in Keep a Changelog format and verify accessibility (one H1, no skipped heading levels, alt text, descriptive links).

## Run slop-cop

Run `slop-cop check path/to/page.md --lang=markdown` on every touched doc and triage every finding (keep/fix policy in `references/voice-and-style.md`).

`slop-cop` is a Go binary (from the `slop-cop` plugin, GitHub Releases, or `go install`), not a PyPI package — do not run `uvx slop-cop`. If it is missing from `PATH`, invoke the `slop-cop:slop-cop-check` skill. Pass `--lang=markdown` for `.md`, `.mdx`, and `.qmd` so code blocks, links, headings, and front matter are masked. Run slop-cop in CI as a report rather than a hard gate, and do not reflow untouched lines just to satisfy it.

## Cursor (IDE, Cloud Agents, cursor-agent)

When `slop-cop` is not on `PATH`, run `"${CURSOR_PLUGIN_ROOT}/../slop-cop/bin/slop-cop"` or invoke the `slop-cop-check` skill (still not `uvx slop-cop`).

Present read-only multi-page audit tables and merge maps in Cursor Canvas (`WriteCanvas`) instead of wide chat tables. Use `AskQuestion` for single editorial picks (mode, audience, framing), and `cc-present` when a consolidation needs per-page keep/merge/kill verdicts.

## Reference map

| Reference | Open it when |
|---|---|
| `references/diataxis.md` | Classifying a page, choosing its required sections, or making a capability findable |
| `references/voice-and-style.md` | Writing narrative prose or triaging slop-cop findings |
| `references/readme.md` | Writing a README or docs landing page — skeleton and conversion craft |
| `references/standalone-readme.md` | The README is the only documentation (no docs site) |
| `references/reference-genres.md` | Writing a cheat sheet or examples catalog |
| `references/honesty-gates.md` | Verifying docs claims before ship — symbols, snippets, output, demos |
| `references/consolidation.md` | Merging, killing, or rebuilding many pages |
| `references/work-orders.md` | Delegating a docs slice to another agent |
| `references/worked-example.md` | Walking a real multi-slice rebuild end to end |
| `references/great-docs-quarto.md` | Great Docs / Quarto embeds, aliases, widgets, build |
| `references/checklist.md` | Pre-merge pass covering gates and anti-patterns |
