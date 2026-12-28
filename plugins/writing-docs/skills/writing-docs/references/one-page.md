# Picking the job and writing one page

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
