# Run the prose command

Read this when you select, steer, batch, or rerun prose fields, or a run is refused or blocked.

```bash
$TOOL prose <dir> --list
$TOOL prose <dir> --record
$TOOL prose <dir> --record --field C1.text --field C1.p
$TOOL prose <dir> --detach
$TOOL prose <dir> --await
$TOOL prose <dir> --field C1.text --field C1.p
$TOOL prose <dir> --field meta.title \
  --note "meta.title=lead with the disk filling up"
```

`--note "[ADDR=]TEXT"` is repeatable. `ADDR=text` steers one field; bare text
steers every selected field. A later note replaces an earlier note for the
same field. Notes direct the writing without supplying it and do not change
field selection. The work order marks each note `REQUIRED` and tells gemini-4-argon
that returning the current text unchanged does not answer it. The disk
note changed "Read failures and resource exhaustion" to "A full disk,
failed reads, and exhausted executors" in a measured run.

`--stale` selects nonempty fields without matching provenance, empty
headlines and subtitles, and required short names `h` that are absent or
empty. It leaves absent optional prose alone. The field list includes
`meta.title` as `headline`, `meta.subtitle`
as `subtitle`, action titles and notes, decision titles and alternatives,
hypothesis titles, and sub-incident titles.

`PROSE_BATCH = 0` sends every selected field in one call by default.
`--batch N` splits the fields into calls that run side by side; the command
writes accepted fields to disk when all calls finish.

`--timeout` defaults to `PROSE_TIMEOUT = 1800` seconds per call.
`--dry-run` prints the first call's
work order without calling the model. The field list and token-preservation
limits are in
[reference/schema.md](schema.md#prose-authored-fields-and-provenance).
The command writes accepted fields even when it refuses others, so inspect
the report before continuing. After a later edit, record the affected field
again with `prose --record --field`; a changed hash fails `check --strict`.

The work order names the writing contract and the full rule catalog from
`slop-cop rules --pretty`, so gemini-4-argon writes to the rules in the first draft.

The command runs deterministic lint per accepted reply field with
`--llm-effort=off`; omitting the flag lets slop-cop enable its model pass
when the Codex CLI is on `PATH`. Model lint runs once per batch over fields
joined with delimiters, and character offsets attribute each finding to
its field. The command returns the rule id, matched text, directive, and
suggested change to gemini-4-argon. It allows two revision rounds per batch
(`SLOP_ROUNDS = 2`), asking only for flagged fields. No other model edits
the text.

A measured 12-field batch took 0.26 seconds for deterministic lint
and 4.32 seconds for model lint, against roughly 40 seconds before, with
identical findings.

Work orders, schemas, and the rule catalog live under
`~/.cache/incident-retro/prose/<slug>/`, keyed by `meta.slug`. Replies and
logs (`reply.json`, the `gemini` JSON envelope) stay in each round's
directory under that lane; the lock records their paths. `prose.lock.json` stays beside `retro.json`; the atomic-write scratch files are
transient. The retro directory is
published as a static site.

Before model calls and writes, the command takes an exclusive, nonblocking
`fcntl.flock` on a claim file under `~/.cache/incident-retro/claims/`, named
for the retro directory, and holds it until writing ends. A competing claim exits nonzero and names the holder's pid. Two
concurrent runs used to lose each other's fields because each wrote back a
whole file it had read before the other's batch landed. The initial record
read still precedes the claim; the command rereads the record under the
claim. The claim file sits outside the retro directory, so `publish` never
stages it, and a killed run releases its flock when the process exits.
Writes to `retro.json` and `prose.lock.json` each use a
`<filename>.<pid>.part` sibling followed by `Path.replace`, which uses
`os.replace`; successful replacement leaves no scratch file.
