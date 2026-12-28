# Check a retro

`publish` runs `check --strict`, `render-check`, and a whole-page slop-cop
count with `--llm-effort=off` before refreshing the cards, committing, or
pushing. It prints the check timings and lint count. A failed check exits 1
and pushes nothing. Use `publish` for these checks once the owner's picks
and Remediation are recorded and the prose is recorded in the lock.

Generate the PDF separately:

```bash
$TOOL pdf <dir>
```

Fix every structural error. Triage every prose finding against [reference/writing.md](writing.md). Inspect the generated PDF; file existence does not prove that its layout and charts read correctly across page breaks.

`render-check` measures the initial page, with disclosures closed by default. Its visible-word budget is 1500 unless `--words` overrides it. It rejects visible Slack messages and the notebook, monitor, and transcript body selectors documented in the schema. Height and open-disclosure count are reported without a limit. It does not force `open: true` components closed.

Visibility follows what the browser paints, using `Element.checkVisibility()`
and `getClientRects()` and excluding `[aria-hidden=true]` content as
decorative. A closed disclosure whose body paints because of a CSS `display`
rule is counted and can fail these gates.

Open the served page as a reader who did not take part in the response. Confirm that the initial view explains the failure and its cause, with enough evidence to assess the impact.

When changing the prose pipeline, run its tests from this skill
directory:

```bash
python3 scripts/test_retro_prose.py
```

The suite checks the exclusive claim and its release, recovery after a
process exits while holding the lock, and the record read under the claim.
It checks atomic replacement, scratch cleanup, the stale-field rule,
attribution of batched lint findings, and legacy provenance that cannot
re-pin hand edits.
It also checks headline budgets and grounding, addressed and global notes,
unknown note addresses, and notes surviving the record reread. The
fact-freeze cases cover code-span markup and identifiers with underscores
as well as changed numbers, invented facts, and headline compression.
