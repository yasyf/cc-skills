# Fast path to the rendered retro

The target is a final retro in under 30 minutes. In the measured replay,
importing 84 timeline rows from three sources takes 4 seconds. One model call
(measured on GPT-6 Astra) wrote all 258 prose fields in 526 seconds (about 9 minutes), followed by a
137-second lint round for one field, with no refused fields. The `publish`
gates take 15 seconds, and the final ready retro takes 17 minutes from the
order. The replay uses a prepared facts script; authoring those facts live
adds time. These timings do not measure the merge and Pages deployment wait.

1. Create the retro branch's worktree and run `new` there:

   ```bash
   $TOOL new --incident "<source>" --docs "<design-docs-checkout>" \
     --title "<working headline>" --date YYYY-MM-DD \
     --tags "migration,release-pipeline" --team "<customer name>" \
     --since 8h --tz America/Los_Angeles
   ```

   Repeat `--incident` for each source and `--team` for each affected
   customer.
   A source is an incident directory, `cci:<regex>`, or a cc-notes id for
   a note, answer, investigation, or log. A directory's `state.json` is
   rebuilt as live sync does; each `*.md` file contributes time-led bullets
   such as `- 9:18 PM: ...`. `cci:` queries once per record kind because
   each reply is capped at 16000 bytes, newest first. A full page prints a
   warning; narrow the pattern or `--since` when records are missing.

   The command lifts links into `refs`, stores times with the display zone's offset, and guesses event kinds
   from markers such as `FIX-LIVE`, `INCIDENT`, `MECHANISM`, `OPENED`, and
   release builds. It stamps detected, engaged, and mitigated times from
   the first matching rows, marks up to eight alert, mitigation, or deploy
   rows as key, and adds a Sources list to `NOTES.md`. Review those guesses.

2. Fill the facts from the records only. Prune the scaffolded timeline to
   the rows the story needs and correct their text. Fill timestamps,
   windows, causes, impact, resolution, detection, decisions, actions,
   lessons, `recognize`, `prevention`, section `takeaway` fields, and `summary.html`.
   Leave `h` and `p` empty; gemini-4-argon writes them from the entry. Never grep
   transcripts or re-derive a fact a record already holds. Put a fact no
   record carries in `unknowns`.
3. Run `$TOOL board <dir> --out <board.json>`. The root presents the file
   to the owner through cc-present without rewriting it. Record the owner's
   choices in `prevention[].options[]` with `picked: true`, `owner`, and
   PR `links` or a `lane` named in `remediation.lanes`. Fill `remediation.done`
   with what stops the incident and `remediation.lanes` with the follow-up
   lanes carrying the picks. The initial retro PR includes this Remediation
   section and the owner's picks.
4. Finish every fact, then run one `$TOOL prose <dir> --detach` and await it
   with the printed `AWAIT:` command. A later fact edit means running
   `prose --field` again on the affected fields.
5. Run `$TOOL publish <dir>`. It runs the gates before pushing, refreshes
   both cards, opens or updates a ready PR, merges it once it is clean and green with the
   merge method the repository allows, and waits for a successful Pages
   deployment containing the merge commit. If it exits 75, resume with the printed `AWAIT:` command until
   it succeeds or reports a failure. Phase 5 gives the wait and exit rules.
6. Return only the URL from the final `RENDERED:` line. Every Slack or comms
   draft about the retro passes `$TOOL comms-check <draft-file|-> --url <rendered-url>`
   before posting. It rejects GitHub or Graphite PR links and a missing
   rendered URL. Comms receives only the rendered page URL.
