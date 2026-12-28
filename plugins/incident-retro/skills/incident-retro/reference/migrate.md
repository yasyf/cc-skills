# Migrate a retro written before 0.3.0

Version 0.3.0 required a compact title but `targets()` omitted `meta.title`.
`prose --field meta.title` returned `not a prose field`, leaving migrated
retros with an empty required title and a permanent strict error. Only
Astra, the writer then, could write the title, so the command provided no way to satisfy the
check. Version 0.3.1 makes the headline and subtitle prose fields.

Move the old `meta.title` into `meta.subtitle`, replacing the browser-title
suffix, clear `meta.title`, and supply `meta.tags`. Run `--quick` for the
initial migration:

```bash
$TOOL prose <dir> --quick
```

To write one field on demand, use `--field`, as in `prose --field meta.title`.

`prose --field meta.title` wrote a 5-word, 37-character headline in
71 seconds with zero lint findings on a copy of a real retro whose title
the rollout had left empty.

`--quick` asks gemini-4-argon only for empty or over-budget headlines and subtitles,
missing short names, the five summary panels, narrative section takeaways within
`TAKEAWAY_WORDS = 18`, and timeline or cause text over `ENTRY_WORDS = 25`
or `CAUSE_BODY_WORDS = 90`. Prepare the
panel containers and narrative section objects first. The command skips
fields whose hashes already match and runs deterministic lint only. The
fact freeze stays on.

`grandfather` records other nonempty pre-existing fields with no entry in
`prose.lock.json` with `"kind": "legacy"`, their `sha256`,
and a `grandfathered` stamp naming the plugin version. Matching legacy
hashes satisfy the strict provenance gate for eligible retros. A later
edit breaks its hash; run `prose --field` without `--quick` for that field.

`LEGACY_CUTOFF = "2026-09-19"` prevents legacy provenance on later
incidents. `check` compares the onset date, falling back to `meta.date`,
and errors after that date even without `--strict`. Its error directs the
author to run `prose` without `--quick`. The gate checks the incident date,
not when the retro was written.

Another `--quick` run preserves existing lock entries, so it cannot re-pin
a field after a hand edit. Use this path
only for the initial migration. New writing goes through the full command;
`--quick` is not a general escape hatch.

A measured 0.3.0 migration of an older retro with 15 timeline entries and
4 causes asked Astra for 61 fields against 138 in a full run. It pinned
77 fields as legacy, made 6 model calls, and took about 16 minutes.
