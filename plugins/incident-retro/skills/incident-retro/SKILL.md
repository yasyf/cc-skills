---
name: incident-retro
description: Build a blameless incident retrospective from structured facts and committed evidence snapshots, then render the same record as HTML, Markdown, and PDF. Use when asked to "write a retro", create an "incident retrospective" or "postmortem", "import this Google Doc postmortem", run a "blameless review", or turn an incident timeline and its evidence into a reviewable record.
allowed-tools: Bash(python3:*, ls:*, cat:*, pdftoppm:*, wrangler:*, npm:*, open:*, wlm:*, slop-cop:*, uvx:*, ssh:*, rsync:*, cc-present:*), Bash(aws:*), Read, Write, Edit, Glob, Grep, AskUserQuestion
---

# incident-retro

While `meta.status` is `ongoing`, the live commands derive the record from
incident state without producing LLM-authored prose. After `live finalize`,
gemini-4-argon writes and revises all new prose, including headlines,
subtitles, summaries, plain twins, handles, revision notes, and publication
text. `retro.py prose --detach` sends the enumerated fields in `retro.json`
and `summary.html` to `gemini -m gemini-4-argon --skip-trust -p` in read-only plan mode,
lands the reply verbatim, and stamps each field's digest and the model in
`prose.lock.json`. `retro.py prose --record` lints a hand edit with
slop-cop and stamps it the same way without calling a model. `check` accepts every writer model a lock records, so a
lock written by an earlier model stays valid as history. For a retro written
before 0.3.0, use the `--quick` migration below to retain eligible existing
prose.

For prose outside that field list, the lane hands the facts and the rules
(the writing contract, the slop-cop rules, the length caps) to `gemini -m
gemini-4-argon --skip-trust -p` and lands the reply verbatim; it collects evidence and
publishes the result itself. Tags remain operator-chosen data: they are a
controlled vocabulary for filtering, not writing. `meta.tags` is outside
the prose field list.

Use one driver for every mechanical step:

```bash
TOOL="python3 ${CLAUDE_PLUGIN_ROOT}/skills/incident-retro/scripts/retro.py"
```

Read [reference/writing.md](reference/writing.md) before Draft, [reference/evidence.md](reference/evidence.md) before Gather, and [reference/schema.md](reference/schema.md) whenever a field is unclear.

## Tools

| To | Run | Read first |
| --- | --- | --- |
| Run a retro end to end | `$TOOL new --incident "<source>" --docs "<checkout>" ...`, then `board`, `prose`, `publish` | [fast-path.md](reference/fast-path.md) for the ordered steps |
| Follow an ongoing incident, then finalize it | `$TOOL live init` / `sync` / `finalize <incident-dir> --docs <checkout>` | [live.md](reference/live.md) before all-clear or when you finalize |
| Collect evidence the records lack | `$TOOL evidence fetch <dir> ...`, `$TOOL evidence slack new` | [gather.md](reference/gather.md) when you fetch Datadog or Slack snapshots or add images |
| Fill facts, draft, present the board | `$TOOL board <dir> --out <board.json>` | [writing.md](reference/writing.md#phase-2-draft) before you fill a field |
| Write the prose | `$TOOL prose <dir> --detach`, then the printed `AWAIT:` | [prose.md](reference/prose.md) when you pick fields, add notes, record a hand edit, or a run refuses |
| Migrate a retro written before 0.3.0 | `$TOOL prose <dir> --quick` | [migrate.md](reference/migrate.md) before the first run on it |
| Place evidence beside its claims | `$TOOL evidence slack check <dir>` | [evidence.md](reference/evidence.md#phase-3-evidence) when you declare a component |
| Check the record, make the PDF | `$TOOL publish <dir>` gates; `$TOOL pdf <dir>` | [check.md](reference/check.md) when a gate fails or you change the prose pipeline |
| Record a revision | `$TOOL snapshot <dir> --note ... --item ...`, `$TOOL links <dir> --fetch` | [writing.md](reference/writing.md#phase-5-publish) when you write the note |
| Publish and deploy | `$TOOL publish <dir>`; on exit 75, the printed `AWAIT:` | [publish.md](reference/publish.md) for the wait, exit codes and status |
| Vet a Slack or comms draft | `$TOOL comms-check <draft-file> --url <rendered-url>` | [publish.md](reference/publish.md) when it rejects a draft |
| Import a Google Docs postmortem | `$TOOL import-gdoc <md> --out <dir>` | [import.md](reference/import.md#import-mode) before you review the report |
| Run in Cursor | the driver under `${CURSOR_PLUGIN_ROOT}` | [cursor.md](reference/cursor.md) when installed as a Cursor plugin |

## Hard rules

A retro PR is never draft. A PR link is never posted. The final output is
the rendered page URL from the successful `publish` command's `RENDERED:` line.

> Never background `prose` or wait on a `Monitor`: neither notification wakes an idle in-process teammate.

Follow [reference/writing.md](reference/writing.md). Mark a required answer as not recorded when the sources do not provide it. Never invent connective events to make the story read more smoothly.

## Reference files

[reference/schema.md](reference/schema.md) defines the `retro.json` fields and
validator behavior. [reference/writing.md](reference/writing.md) governs the
blameless voice, tense, numbers, citations, twins, and handles.
[reference/evidence.md](reference/evidence.md) documents the Datadog and Slack
snapshot formats and capture flow. [reference/import.md](reference/import.md)
covers Google Docs conversion and the manual finish checklist.
[reference/components.md](reference/components.md) defines component placement,
options, and Markdown flattening.
