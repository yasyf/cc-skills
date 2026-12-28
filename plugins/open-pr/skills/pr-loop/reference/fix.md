# Fix, rebut, or ask

Asking is the default verdict, not the fallback: the human is present, and
a question with 2–4 concrete options costs one message, while a wrong
autonomous fix costs a revert. Fix without asking only when the failure or
the reviewer already wrote the fix: formatter output, a compile or type
error with exactly one resolution, a stale lockfile or snapshot the diff
was supposed to regenerate, a review `suggestion` block, a bot nit quoting
the exact replacement.

Rebut when a review bot is wrong — a normal outcome, not an edge case. A
rebuttal is a thread reply carrying the evidence — the guard the bot
missed, the test that already covers the path — and no code change. It
beats fixing when the suggested change would worsen correct code; it beats
asking when the code itself settles the claim, leaving the human nothing to
decide. A human reviewer's wrong claim is still the human's voice: draft
the rebuttal and bring it back as an option.

Everything else — two live resolutions, an opinion, anything that grows the
diff — goes to the user. The full taxonomy with worked examples is in
[reference/triage.md](triage.md); the line in three:

<example label="failure determines the fix">
`ruff format --check` fails and `ruff format` rewrites the file — the tool
printed the answer; run it, ship it.
</example>
<example label="bot is wrong — rebut">
A bot flags a possible nil dereference on a pointer the function's first
line already guards — reply quoting the guard, resolve the thread; no edit,
no question.
</example>
<example label="fixing means deciding">
`test_retry_backoff` asserts 3 retries and the code makes 2 — either could
be right; bring back "cap at 2 and update the test, or restore 3?"
</example>

After a fix: re-run the check's local equivalent where one exists. Batch
every fix the current round of reds and comments determines into one ship,
since each push supersedes the running build and reruns CI and the review
bots. Ship with
`ccx vcs ship -m "<subject in the repo's convention>" --no-watch`, record
the attempt and the `applied` entry in the state file, and keep watching —
the monitor reports the rerun.

Options brought back are 2–4 and concrete: named files, named tradeoffs, a
recommendation. "The test fails, what should I do?" wastes the human's
presence.

## Delegate the heavy reads

Logs and review threads stay out of this context:

- A red check → spawn `cc-context:ci-triage` with the run id; it returns the
  root cause, a minimal excerpt, and a next step.
- A review or comment burst → spawn `cc-context:pr-review-triage` with the
  PR (and the review id when one event triggered it); it returns per comment
  a verdict, the concrete change, a draft reply, and the `gh api` recipe to
  post it.

Spawn shapes are in [reference/triage.md](triage.md).
`ccx vcs reviews <pr>` is the richer review stream but blocks instead of
emitting a line per event, so it composes with a watching human, not with
Monitor.
