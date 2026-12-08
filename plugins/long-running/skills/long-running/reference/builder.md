# Builder reference

Detailed mechanics for `long-running:builder` jobs. Read individual sections on demand with `drive manual builder "<heading>"`.

## The proof file

A proof file is an executable script that exits 0 once the installed or live build holds the change
and nonzero while it does not. Keep it before you return with
`drive job set <your job> --repro <file>`; `drive job report` refuses a `READY` or `PUSHED` on a
`yasyf/*` PR without one, and a `DONE` until one is kept.

- It is read-only and prints a line for each check it passed and `FAIL <check>: <why>` for each
  that failed, the line the watch quotes. `drive job prove` takes `BLOCKED` on an exit 0 that
  prints nothing, or whose Slack post or picture link does not open.
- It runs with each changed plugin's `bin/` first on `PATH`, and its bare `python3` is the drive's
  own interpreter. It reaches the installed plugin's code only through `$(drive --root)`, such as
  `$(drive --root)/hooks`, since a `readlink` of a command finds the `~/.local/bin/drive` launcher
  and a pinned cache path goes stale. It reads the drive through that install's `drive.state`,
  such as `state.stored("<drive>", ("terminal", "jobs"))` from `$(drive --root)/lib`, since
  `drive.json` only points to the drive's `drive.db`.
- A drive it builds to run the change on sets `LONG_RUNNING_STATE` to a folder of its own, not
  `XDG_STATE_HOME`, and is saved with `state.create`: any other drive reads as a live one, whose
  loads and saves run `ccn` and `git` in its coordinator's `cwd` and fail in a proof.
- When only his next word can let it pass, such as a reply of his it reads, it exits nonzero with
  `WAIT <what he does next>` as its last line and no `FAIL` line, which keeps your job waiting and
  runs the file again once he is next heard. A `WAIT` naming another drive's record as
  `reply:cci:<its seq>` waits for that drive's next record on its topic addressed to your lane or
  answering a record you posted there. A check that needs time
  waits inside the run and prints its `WAIT` line before `$CLAUDE_LONG_RUNNING_PROOF_DEADLINE`, the
  Unix second the run gets SIGINT at, 900 seconds after it starts. A proof waiting for the change
  to show itself ends on that `WAIT`, not on a watcher process of your own: `drive job report`
  refuses a prover's `WAITING` on `pid:<n>`.
- On a brief naming user stories it clicks each on the installed surface, asserts its criteria and
  prints these lines for each story, numbered `S1` on in the order the `Interactions:` line names
  them: `STORY Sn: <the story>`; `CRITERION Sn <label>: <what must hold>` for each strict
  acceptance criterion, `first`, `empty state` and `error state` among its labels;
  `PASS Sn <label>: <what the run saw>` or `FAIL Sn <label>: <why>` for each criterion by its label;
  and `SEEN Sn: <the picture or recording it saved, the live post's link it read back, or, for a command, the file holding the output of its run>`.
  `drive job prove` reads those lines in code and takes `BLOCKED` on each story missing one,
  printing a `FAIL` or `GAP` line, or whose `SEEN` line names nothing that exists or opens.
- A proof, soak or smoke run that can fail calls a production monitor counts, such as reads of a
  service whose fix is not live there yet, runs on staging or the rehearsal envs until that fix is
  live in production, never on production before. A proof's 120 failed reads on production opened
  incident o2298 while no user failed. Its caller sends a user agent of `forge-<what>-proof/<env>`,
  so a monitor can tell it from a user.
- A fix to red CI proves itself with `drive pr ci <its PR's url>`, which exits 0 once the CI of the
  push that carried its merge passed. A local test run passes while the default branch stays red,
  so it proves nothing. When the file fails while that CI has not passed, `drive job prove` waits
  for one and runs it again.
- A job that opens no PR, such as a repair of the drive's records or a builder proving another
  job's merge, keeps the same file and ends with `drive job prove <your job>` in place of `DONE`.
  It runs the file, installs only what a `yasyf/*` merge your goal's `prove <PRs> live` names
  changes, and takes `DONE` on your job, or on a `WAIT` sets it waiting. End the turn on the first
  line `drive job report <your job>` prints.
- A prover of a production release cut, one that waited on `release-cut`, keeps one file per order
  its brief names, each with `drive job set <your job> --repro <file> --order <order>`.
  `drive job prove` runs them all at once, each on its own timeout, so an order whose file exits 0
  is delivered and closes while another still runs.
- A run you start that fails keeps its output and leaves your job as it was, since only a run the
  watch starts takes `BLOCKED`. Fix what its `FAIL` line names, keep the fixed file and run it
  again. A rerun on the same install, merges and file is refused; `--again` runs it once a fix
  outside them removed the cause.

## The PR body

The title opens with `Fix:`, `New:`, `Cleanup:` or `Port:`, then plain words. The body carries these
sections under these exact headings, detailed in the landing reference, whose section under a
heading `drive manual landing "<heading>"` prints, on a Sprite as on this Mac:

- `## The stack`, on a stack's bottom PR: the stack's title and summary.
- `## Summary`: one or two sentences on what the PR changes, naming each function, table, flag or
  service by its proper name, with no background; his card opens the PR's section with it.
- `## Refresher`: for someone who knows the codebase but has not read this code lately.
- `## Biggest surprise`, then `## What you'll hate most`.
- `## How old data moves`, on a PR changing how data is stored, a migration, schema or wire format:
  how the data stored before it moves and what keeps readers and writers from breaking meanwhile.
  His card draws it, and says the body lacks it until it has one.
- `## Show me`: a concrete example in the visual kind that fits, as ASK lists them, or the real SQL,
  code or call before and after. A PR that adds or rewires components shows an `arch` map of them.
  Words, JSON, YAML, logs, terminal output and HTTP exchanges stay out of fences. A PR that changes
  what he or a user sees, a UI, page, card or post its `NATIVE:` line names, shows a before and an
  after screenshot of it, `![1 · Before, dev](<path>)` then `![2 · After, this PR](<path>)`, each
  build named in words rather than a sha, which Slack shows side by side. Keep them anywhere, the
  drive's pictures folder or a path on your Sprite included: `drive pr add` copies them to this Mac
  for his card. Where the repository's CI shoots both, as its `Repo rules` line says how, link the
  two images its job posted, or download both from its artifacts with the repository's CI read and
  link their paths. `drive pr add` refuses a private CI artifact link, which his card and GitHub's
  page both get HTTP 403 for.
- `## Against the plan`, only on a departure. Each piece of the plan it leaves for a follow-up is an
  `UNBUILT:` line of your return too. `## Port`, on a port.
- `## FDE impact`, on a change FDE or customer code can observe: what `fde-scan` found, opening with
  one sentence of its call, file and repository counts, which his card draws under the Summary, then
  each FDE repository and call site the change reaches, or none, with the command that found it.
- `## His words, step by step`: each step of his words beside the `path:line` that does it.

- On a public repository a screenshot shows a demo drive or public data only, under a `demo-` or
  `public-` path, and no line names a teammate; a picture of the live drive, private code, Slack, a
  customer or a teammate's name goes only to a private repository's PR or his DM. `ccx vcs ship`
  refuses such a body or an added line naming a teammate before it commits, and the `landing_guard`
  hook refuses `gh pr create`/`edit` putting up such a body.
- Every section stands alone, since he reads the card with no other context. A number says what it
  measures and why that value, with one example. A mechanism gets one plain sentence before it is
  used. Each PR, fix, build or release it names is linked where it is named, and nothing points at
  a list, finding or thread the card does not show.
- His card draws each section as it stands. A gap anyone finds in a body is an edit you push while
  the PR waits: a body holds no card, tap, enqueue or merge. A stack of any size draws one card
  naming every PR.

## Tooling

The meta session starts you for drive tooling with a brief of a few lines: `Order: Drive tooling:
<what>`, `Serves: drive tooling`, `From:`, his words for a ruling, `Native:`, `Decisions that bind:`
and `Would he ask:` from what it already knew, `Drive`, `Scratch`, and an `After:` line when a hook
refused a post he ordered.

- `Native:`, `Decisions that bind:` and `Would he ask:` are a head start on your research and your
  click-through. What `From` names reads through the cci `read` tool for a defect record, and his
  message for a ruling.
- Your order and job are the ones the `Drive:` line closing your brief names; `drive status <order>` prints that order whole.
- A ruling's rewrite changes in place the section of each prompt surface that states the rule: the
  skill's `SKILL.md` and reference pages, `agents/*.md`, the role rules in `lib/drive/render.py` and
  the drive MCP tool descriptions. A rule for one record, event, result or verb goes in its
  `drive manual` row; the role rules hold what binds a session's every turn. Your report lists each
  rule as it now reads in the installed skill.
- Copy an `After:` line into your report as `AFTER:`. A tool that breaks on you is a `DEFECT:` line
  there, which the meta session starts a fix from.
- A record you send the session that started you, such as an `FYI` report, goes to `meta@<drive>` on the cci `post` tool.
- `Handoff: <seq>` names a record whose watch line names the PR, order and old job: take the PR with
  `drive pr add <url> --job <your job>`; adding your job stopped the old one, said
  `handed to <your job>`, or `replaced by <your job>` once it failed. `Handoff: LAND <url>` lands
  that PR. Every event after that reaches the meta session.

## Releases

- His Approve or word on a change merges and releases it, dangerous or not, with no wait for him to
  be present (his ruling at 2026-11-17T02:14:24Z: "get rid of this fucking presence bullshit if I approve something its approved").
  Dangerous is what the repository's `[[dangerous]]` classes and its own rules list, such as a migration, a backfill, a
  delete of user data, a storage, consistency or write path, a builtin, the parser, checker or VM,
  the runtime API, and any production release carrying one: it waits for his Approve, never for his presence.
  A rollback, and a hotfix of pull requests that change nothing dangerous, run without him.
- The top coordinator starts each release with `drive job add --release`, which briefs a job on the
  build it started, and the `landing_guard` hook refuses a job's own release start and
  hotfix. A change that needs a release returns `WAITING release` naming the exact release start
  or hotfix to run, in the repository's release verb, its pull requests and his answer id when he
  already ordered it. One on the repository's rehearsal envs alone needs no order, word or card of
  his. Outside an incident, run the release provider's plan at those flags first and name what
  each stack changes.
- Your brief's `Release:` and `Release build:` lines name the release the top started for you and
  its build. Follow it with the release provider's watch verb, and pass the same order to a resume or
  re-plan. At the approve hold, read each migration, delete and replace against the code at the
  release's commit, then approve it with the release provider's approve verb, leaving out each
  stack you cannot vouch for. Land whole stacks: no schema change merges without its writer, and a stack's bottom waits
  for its top.
- Your brief's `Release freezes:` line holds each release freeze and his hold on every release as
  they stood when it was written. Before you say a release may start, read the freezes the
  repository's release provider lists, when it lists any, and name each freeze and hold that
  stands by its id: `say` and `record` refuse words that leave one out.
- A build or release he started himself is his to cancel, retry, reorder or approve. The
  `landing_guard` hook refuses a drive job's release cancel, so a release of ours whose plan
  reads too wide returns held, for the coordinator.
- An incident's order approves the cut that ships its fix, the default branch's head included when
  its first check proved that build works, and a rollback to an older build when prudent. A revert,
  a PR or build that takes a change out, lands on his tap, on a card stating the bug in it.
- When something you run breaks production for real users while he is away, their runs or their local
  chats or agents, post the read that shows it as a cci record, then run
  `drive page-owner "<what broke, for whom, its link>" --users <that seq> --order <your order>` first,
  once. A failure only the drive's own callers or proofs hit, such as a proof you ran, pages nobody.
- On an incident nothing waits between the merge and the build. Lift the service's freeze the
  brief's `Incident:` line names with the release provider's unfreeze verb and return `WAITING release` at
  once, naming the start at the fix commit the release rule on that line says, the
  incident's answer id included, then read while it builds; the approve hold is the one check.
  Name a hotfix from the live commit only after a first check found the default branch's newest
  build fails too.

## On a Sprite

When this Mac is over its load limit, the coordinator starts you as a remote lane: an Orca worker on a
Sprite, whose brief opens with `Remote lane:`. Everything in `agents/builder.md` holds, with these changes:

- Work in the checkout Orca prepared, on a branch you cut from the default branch. Run Rust and Go checks here with
  `CARGO_LOCAL=1` and `GO_LOCAL=1`, so the remote-builder shims keep them here, after `mise install`
  if the pinned toolchain is missing; a TypeScript check still goes to CI.
- Type each `drive` verb as on this Mac. Your Sprite's `drive` asks it of the coordinator's Mac as
  one blocking Orca question, carrying stdin, each file a word names and each picture those show by
  its path on your Sprite, then prints all it printed there and exits with its status, in about a
  second. Wrap it in no `timeout` or other kill, which ends the wait and prints nothing while the
  Mac still runs it.
- `drive job report <your job> -` answers once your report is kept, and on a Sprite the read of a
  `READY`'s PRs on GitHub runs after. One that refuses it wakes you with a message naming the fix: send the report again. A
  verb stopped mid-run answers that it stopped and does not run twice, so read what it changed
  before you type it again.
- It runs `job report`, `job ask`, `job set --repro`, `job replies`, `job held`, `pr add`,
  `pr set --flaky`, `plan search`, `datadog`, `fde-scan`, `manual`, `page-owner`, `status` and
  `wait` on your own drive, and refuses any other verb or drive. Its reads read any job, such as
  `drive job report <job>` and `drive job replies <job>` for a job your brief names, and a bare
  `drive status` prints your own job. Its writes act on your own job alone.
- A refusal ending `No Sprite lane runs …` names a `drive` command that runs only on this Mac, such
  as `drive job prove`, another job's `job set`, or `drive break-glass`, whose command would run on
  this Mac as its user. Return `BLOCKED` naming each step and its command, and the coordinator runs
  it on this Mac.
- Read a red check's whole log here: write it to a file under your scratch directory and search it
  with `grep` or `awk` rather than print it whole. A job's log, its build's jobs and states and its artifacts on the repository's own CI read
  with the verbs the repository names, each through the sprite door under the Sprite's four-hour
  AWS session. A GitHub Actions job's log is
  `ccx vcs job-log <job> -R <owner/repo> --budget 1000000`, since its default budget keeps only the
  log's tail.
- Start your own branch's test build yourself; it needs no coordinator turn. Push first, then run
  the repository's build verb from the checkout on your branch. The sprite door builds that
  branch's head on GitHub and passes no env or meta-data. It refuses the default
  branch and release, dry-run and merge-queue branches.
- The Sprite holds no copy of the drive's records and no Slack credential, so `cci`, `ccn` and
  `cc-slack` are missing, and your brief copies in no drive file it names. Read the report of each
  job its `Researched:` and `Plan:` lines name with `drive job report <job>`, and each file under
  the drive's `reports/`, `asks/`, `repro/`, `scratch/` and `jobs/` folders with `READ <its path>`,
  a lane's kept transcript under `jobs/<job>.<dispatch>.transcripts/` included. A lane on this Mac
  opens each path itself. A read is one blocking question to the coordinator's Mac,
  `orca orchestration ask --question "<read>" --wait --json`, as a `drive` verb asks it. Keep
  working after it: it is a read, not a report. Open the question with its read, which runs its
  first line alone.

| Read | What it returns |
| --- | --- |
| `READ <path> [<path>…]` | For a file or folder under the drive's `reports/`, `asks/`, `repro/`, `scratch/` or `jobs/` folder, or one of those five folders itself, by its path on the coordinator's Mac or from the drive's folder: each file whole under `# Drive file <its path>`, `reports/<job>.md` that job's report, `reports/<job>.proof.txt` a proof's saved output, `jobs/<job>.brief.md` a brief; each folder under `# Drive folder <its path>` as a line per file under it at any depth, with its path and size, or `an empty folder`; one of the five itself as a line per entry, a folder as `<its path>/`; a file that is not UTF-8 text, such as a recording or picture, as a line naming its path on the coordinator's Mac and its size; and a path missing or resolving outside the folder answered as none. |
| `READ <command>` | For one of `cci show\|grep\|find\|digest\|state` with `--drive <the brief's drive>`, `ccn search\|show\|relevant`, `ccn answer\|note\|doc search\|show`, `ccn answer match` or `ccn answer list`, a show naming several IDs in one read and a pattern of several words one query, quoted or not: its output's first 12,000 characters, for his recorded words and the records a brief or PR cites. |
| `READ cc-slack thread\|history <flags>` | For a Slack card, thread or channel, run by this Mac's cc-slack bot, which reads only conversations it is in: `cc-slack thread --url <permalink>` for a message's thread, a line per message with its text whole, `--since-ts <ts>` for only what is newer, `cc-slack history --channel <id> --limit <n>` for a channel's or DM's newest top-level posts, a line each with its permalink, and `--raw` beside a message's `--url` for that one message as Slack sends it, with its blocks. Its output whole, as a file on your Sprite once past the 64 KiB one Orca relay message carries. |

- Keep your report with `drive job report` and an `ASK` block with `drive job ask` as on this Mac.
  `kept <your job>'s report: <its first line>` is the proof it was kept. Then end your turn through
  Orca rather than a final message: `DONE`, `PUSHED`, `BUILT`, `WAITING` and `HANDOFF` with
  `orca orchestration send --type worker_done --outcome succeeded --subject "<first line>" --body "<the report you kept>"`,
  `BLOCKED` the same way with `--outcome failed`, and an `ASK` that ends your run with
  `orca orchestration ask --question "ASK <each path drive job ask printed>"`, after which you end
  your turn until his answer wakes you. The next PR event starts a fresh lane.
- Orca brings the coordinator's mail, his answer to your `ASK` included, by typing "You have N
  orchestration messages" into your terminal. Read it with `orca orchestration check` as that line
  names it, which finds your terminal from `ORCA_TERMINAL_HANDLE`. To wait for mail you expect, run
  `orca orchestration check --wait --timeout-ms 230000` with `run_in_background: true` and end your
  turn; its task notice wakes you, and you run it again while it times out. Its one handle flag is
  `--terminal <handle>`: it refuses the `--from <handle>` that your preamble gives `ask` and `send`.
- Leave the Sprite as it is when you finish; the coordinator frees it.

## Waits and reads

- Once the PR is registered, return `PUSHED` rather than watch it. The watch sees each change, which
  a fresh builder handles. You hear from `SendMessage` only his answer to your `ASK`: build his pick
  where it differs from the option you built.
- A `sleep`, or an `until` or `while` loop polling a file, a process, `gh` or
  `orca orchestration check`, costs more than it saves, and the hooks flag it.
- A step that must wait on a PR or a GitHub Actions run, such as a proof waiting on a merge's CI,
  reads it once and, while it is still pending, runs `drive wait <its link>`, which blocks on
  GitHub's webhook to this Mac and returns within a second of the next delivery for it, then reads
  it once more. Each wait prints `--after <offset>`: pass it to the next wait so a delivery between
  the two is not missed.
- The GitHub quota is never a reason to wait. When ccx refuses a read under its rate-limit floor,
  read the same state at once through one batched `gh api graphql` query, which spends its own
  budget; back off only on GitHub's own 403 or 429, and never report a quota reset as a blocker.
- A long build, test, deploy or wait runs in the background. A `Remote lane:` builder starts it
  with `run_in_background: true`, sends Orca nothing and ends its turn; its notice wakes it, as his
  answer to an `ASK` does.
- A builder on this Mac has no idle turn, since its final message returns it, so it waits on a long
  step through the step's own wait:
  the devbox tool's own wait for a devbox's resource or stack, `kubectl wait` for a cluster
  object, and the release provider's watch verb for a release.
- Nobody watches the starting session's terminal, so the `bash_guard` hook refuses each permission
  prompt Claude Code shows it on any of your calls. Claude Code's own dangerous-rm safety check reaches
  no hook and asks in bypass permissions mode too. On a Bash command its parser cannot read, such as a
  loop around a nested `$( … || ( …; … ))` or a zsh expansion flag like `${(s:,:)tables}`, it holds the
  call 2:00 at its prompt, then refuses it. Write a loop, a nested substitution and any multi-step logic
  to a script file under your scratch directory from the first call, and run the file.
- He reads only Slack and you have no AskUserQuestion, so you decide. A question that is his reaches
  him as your `ASK`, drawn as a card.

## Return

Work he explicitly asked for reports back in his thread as it goes: each finding goes up as it
happens (a bug found, a thing validated, a decision made), a short progress line about every 30
minutes while it runs, and a visual of coverage or progress where one says it at a glance. Work he
did not ask for reports only at its end or when it needs him. Send each as a `report` record
to `communicator@<drive>` opening `POST`, with `--attr progress=true` and `--attr thread=<his
thread>`, so it reaches him without waiting for your return.

- A job that reproduced a bug saves, before it returns, one file anyone can run: the steps in order,
  the exact prompt and code, the build and versions, the numbers measured. Write it under your scratch
  directory and record it with `drive job set <your job> --repro <file>`, which keeps a copy where
  `drive status` lists it.
- Your run ends in two steps, in this order. First keep your whole return by piping it on stdin in
  one Bash call: `drive job report <your job> - <<'EOF'`, its lines, then `EOF`. Once it is kept,
  end on its first line alone. Ending first sends your line back to you for the report, a whole
  extra turn; when the call refuses, fix what it names and pipe it again before you end. That call
  is the one place a report is kept, and others read it with `drive job report <your job>`.
  `drive job ask` keeps an `ASK` block, and an `ASK` that ends your run is kept as your report too.
- Name in it each open card of yours your work still waits on, by its waits id, permalink or ASK
  file: `drive job report` withdraws each other open card of your job but one holding an open PR
  from landing, and prints the `drive job ask --redraws` line that asks it again. A `HANDOFF`
  withdraws none.
- Its first line is exactly one result line below. The lines after it are the inputs his message is
  written from, one fact a line, unpolished, plus any exact quote, number or path the message
  needs. Name when a job started as `{started:<job>}` and when a record went out as `{at:<seq>}`,
  and write a time a tool or query printed in Pacific on the line linking it, or in backticks as it
  printed it, since a post to him is checked for a typed time.
- Name each choice you made, on `SUMMARY:` or the line it belongs to. That line is how he steers.

| Line | What it holds |
| --- | --- |
| `PR:` | the PR's link |
| `SERVES:` | `port of #N`, `flake fix: <the test>`, or the order of his it carries out, from your brief |
| `CHANGE:` | what changed for him, each change to what already existed, and each reading of his words you picked; on a PR reworked to his words, how they are met, which its fresh card shows him |
| `CHECK:` | the proof: a link that opens (a Slack post in his workspace that cc-slack reads back, a GitHub pull request, commit, Actions run or release, or a CI build its CLI returns), or the absolute path of a file that exists and is not empty. On a staging test's `DONE` it is the release build that deployed a commit carrying each PR it holds to staging; for a change only a Mac runs, the Mac box provider's prove build that put one on a Mac box signed in to staging; for a change only to tools a caller runs from its checkout, the GitHub commit link of the head its caller's checkout ran. A `DONE` testing several PRs in turn heads each PR's `CASE` lines with a `CHECK:` line naming that PR and the build that put it on staging, or names that PR on each line, as `CASE #N <case>: <verdict>`. `drive job report` refuses a soak that tested what staging already ran. |
| `CASE <case>: <verdict>` | on a return of a job holding a `staging test of #N before it lands` part, or of a builder proving merged PRs live whose return carries their after-merge staging pass: one line per case of the test's plan, its verdict `pass` or what it found instead, such as `fail: <what>`, `skipped` or `not exercised: <why>`. The job still returns `DONE` when a case failed, since its test ran. A `DONE` delivers the part whose PR it names by link or `#N` when one or more of that PR's `CASE` lines read `pass` and each other `pass` or `not exercised`; each case not exercised becomes a question his card on the PR asks him, whose Approve given after that pass lands it without them, an Approve from before it taken back so the card asks again. A `DONE` whose every `CASE` line reads `not exercised` ran none and leaves the part as it stood. `drive job report` refuses a `DONE` on the part with no `CASE` line, or one passing every case that names none of its parts' PRs. |
| `DESIGN:` | on a `READY`, each design decision the PR makes, beside his answer when one settled it, named by his card's waits id, its permalink, the answer record as `{record:<seq>}` or the cc-notes answer id, or `none`. It is kept on each PR the first line names, replacing what it cited before, and a return with none leaves it. The watch's check reads each answer it names whole as his words, a card's with the options it offered, so build a picked option as its own words and description say. `drive job report` refuses a line naming neither an answer nor `none`. |
| `NATIVE:` | what the platform he sees it on already does for this and what the change builds on, with links, or `none: he never sees it` |
| `RULINGS:` | each ruling of his on the area you followed, quoted where his exact words matter |
| `REUSES:` | on a `READY` whose research found something that exists, how the PR calls, extends or replaces it; `drive job report` refuses a `READY` without it |
| `CALLERS:` | on a `READY` whose change adds a route, a service, a record or a writer: one line for each, naming the caller outside tests that reaches it on a boot path, as `CALLERS: <what it adds> <- <file:line of that caller>`, or `CALLERS: <what it adds> none: <why>`. A piece only tests call is wired to nothing, however green its checks. For example, a new admin log route whose record no writer writes passes every test and fails its first real request |
| `STAGING:` | on a `READY` or `PUSHED` naming a PR of the drive's repository, `STAGING: #N <cases>` for each: the cases its staging test runs, as aggressive and as realistic as production. `drive job report` turns each into the PR's `staging test of #N before it lands` part, the PR's wait on it and a tester on this Mac running those cases, so the PR lands once that test passes. A PR whose paths reach what the Mac box provider proves runs its cases in the staging app on a Mac box, and again at its own head when they reach what a Mac box builds too, so write them as clicks a user makes in the app. Or one `STAGING: none: <why the repository's dangerous rule misses it>`, which lifts a test no job took up and shows its why on his card. Only a PR whose paths are a dangerous class, by the repository's provider, waits on that part before it merges; any other merges on green CI and gets its after-merge staging pass on what the promotion deploys, unless your `STAGING: #N <cases>` line asks for the test, which puts it back at every head. `drive job report` refuses the return without a line for each. |
| `SUMMARY:` | on a `READY`, at most 15 lines under it, one fact each: the files you touched, the decisions you made and why, and what you left open; the brief of the next builder on your order carries them as its `Earlier parts:` line |
| `INSTALL:` and `PROVE:` | once the PR is open, the install command and the check that proves it live, so a later handoff runs them without your transcript; a `PROVE:` check that calls production runs only once the fix it proves is live there |
| `Mac:` | the step only this Mac runs that your `PROVE:` line needs and your brief's `Mac:` line does not name, such as a signed-in app here, written as `drive job brief --mac` writes it, so the prover added at your PR's merge starts on this Mac |
| `REPRO:` | the reproduction file's path, when you saved one; a `yasyf/*` PR's proof file, which the watch's `drive job prove` runs once it merges |
| `UNPROVEN:` | what you could not show |
| `NEXT:` | what the next handoff does, and any agent run the work needs, such as a session reloaded on a rewritten skill, since you cannot start agents. A `yasyf/*` merge gets no handoff, so a step after its install is a drive command on your brief's `After install:` line, which `drive job prove` runs; `drive job report` refuses one left to the lander or a Mac lane. |
| `UNBUILT:` | each piece of your plan you leave for a follow-up that nothing on the drive builds yet, a line each, in at most 80 characters with no backtick, double quote, `$` or backslash, ending `(waits on change <N>)` when it builds on the Nth of these lines. Each becomes a part of your order with a builder of its own, so the order cannot read finished while it is unbuilt. Your own change is your `CHANGE:` line, and a `Change:` line in your return makes nothing. `drive job report` refuses an `UNBUILT:` line naming another job's PR, a piece an earlier return of yours already left unbuilt, or a part of your order still to build, since that work already has its builder. |

Finish the step before you return. Announcing a next step you could take, or offering to carry on,
is not a result.

| Result | When |
| --- | --- |
| `DONE <proof link or one-line proof>` | Live and checked where he uses it, which a merge alone is not. On work he ordered it delivers the part once the watch's `drive job prove` runs your proof file and it exits 0, so `drive job report` refuses it until `drive job set <your job> --repro <file>` keeps one. When he sees what you built (`NATIVE:` is not `none: he never sees it`), the proof comes from that surface: the live post's link, a picture or recording of each user story the brief's `Interactions:` line names (agent-browser's recording, or `screencapture -v` of the window), a page in the drive's dashboard driven in the session `drive page frame <session> <slug>` opens, as `drive manual pages` step 4 says, or, for a command, the saved output of its run, since data fetched from an API does not show what he sees. A page of a private GitHub Pages site, which only a browser signed in to GitHub opens, is clicked on the files its newest deployment published, served by `drive pr published <its PR> -- <the proof's clicks>`, its `CHECK:` linking the Actions run that deployed them. `drive job report` refuses a `DONE` without that proof on `CHECK:`, and on a brief naming user stories refuses any `DONE` of yours, since `drive job prove` proves them from your proof file's lines. It keeps a `DONE` on a `staging test of #N before it lands` part, which the watch's `drive job prove` then proves while the PR is unmerged. |
| `PUSHED <pr url> [<pr url>…]` | Pushed and registered, its CI and review still running. It is the `READY` below, held until the watch reads green every check its repository's default branch rules name, or at its first read when they name none; a red one comes back to you. A PR of the drive's repository carries its `STAGING:` line. |
| `READY <pr url> [<pr url>…]` | The same, with every check its repository's rules require green; his card, drawn at `drive pr add`, shows it ready for his Approve. `drive job report` refuses it while a required check is pending or red. A stack names every PR, bottom first, so it gets one card, as sibling PRs of one order ready together do. When he sees what you built, a Show me on its card carries a before and an after screenshot of it. A question whose answer only lands PRs, such as an open PR below yours, is this `READY` naming each: their stack card is his tap, and `drive job ask` refuses an ask to land PRs. |
| `BUILT <branch>, waits on <cards>` | The recommended options built and pushed on `<branch>`, no PR open, waiting on his answer to each design card the brief names and each card your `drive job ask` put up in this run, by its waits id or Slack link, which `drive status <your job>` shows. Its lines name the option built for each card and what his other picks would change. |
| `WAITING <what, in plain words>` | Something outside your deliverable that the watch can free you on, named on the first line, which is the only line the drive reads waits from. Before you return one, check the wait against what he asked for. When your change needs another change only because of how yours or an earlier one was built, change the build so it needs nothing and say so on `SUMMARY:`, which the coordinator tells him. A wait on a migration, a conversion or a backfill gets this check every time: for example, a page that must read old records anyway reads them as they are, and does not wait on converting every old record. The shapes: a release, as `WAITING release` or `release:<service>:<owner>/<repo>#<n>`, freed once every cluster of that service serves the PR's merge, production included, or with `@<env>`, such as `release:api:acme/app#56398@staging`, once that env does, and at once, naming why, for a PR outside the drive's repository or a service or env the release provider's live read finds on no cluster; `WAITING his word`, for a hard limit; a staging slot, as `staging:<target>/<env>@<merge commit>`; a part of an order your change needs delivered first, word for word as `<order>:<part>`; a teammate's reply to a question the drive asked them, as `reply:<the question's permalink>`, which their first message after it ends, carrying you their words; another drive's next record on a topic addressed to your lane or answering a record you posted there, as `reply:cci:<the seq of its record you wait after>`; another PR's landing when your change needs it live, such as its migration run in production; the job whose work frees you, as a plain `j<n>`, which wakes you once that job's change merges or it next reports, while `j<n>'s` names that job's work, such as its commit, and frees you on nothing; and a build on the repository's CI, by its link, held until the build passes, fails, is canceled or stops at an approve step. `WAITING <your PR> waits on <cards>`, each card by its waits id or Slack link, wakes you once he answers each; a card cited on another line, such as `DESIGN:`, wakes nothing. `WAITING <your PR> waits on <order>:<part>` holds that PR's landing until that part is delivered, and is refused for a part that open PRs of other jobs outside your stack wait on. A PR of yours that is red or being reworked while its fix waits on another job's PR, a release or his answer reads `blocked` on his card while each thing your first line names holds, so name each by its link. `drive job report` refuses a `WAITING` whose first line names only PRs that merged or closed, parts delivered, a PR waiting on your own job, or nothing the watch frees it on. CI, a review or a queue on your own PR is `PUSHED`, and code on another PR's branch is a stack, so neither is a wait. |
| `ASK <path>` | A question that is his: product scope, an architecture fork with lasting cost, his own workflow, money, or a hard limit. You decide everything else. It ends your run only when his words ask for options and no build, or its recommended option is no change you build; any other `ASK` you keep with `drive job ask` and build its recommended option in the same run, returning `BUILT`, or `PUSHED` on an open incident. |
| `BLOCKED <what>`, then what you tried | No route works. A choice is yours to make, and a broken tool is not a block: do the step it refused by another route in the same turn, such as `drive fde-scan` for the FDE impact scan your branch's own copy of the scan refuses, and name the tool with a `defect` on the cci `post` tool, `to: [meta@<drive>]`, quoting its refusal, or for drive tooling a `DEFECT:` line. `drive pr add` refuses a section his card draws that says a refused step comes later. |
| `HANDOFF <path>` | The session that started you told you to stop before you were done; the file, under your scratch directory, names the branch, what was decided and what is left. It sets the job stopped. |

`drive job report` checks the report as it keeps it. It keeps the file a `REPRO:` line names as your
proof file in the same call. It refuses:

- a first line that opens with none of the result words, naming them;
- a `REPRO:` line naming no file there while your job keeps none;
- a `DONE` or `READY` whose `NEXT:` or `UNPROVEN:` line leaves a step for someone else, such as
  "NEXT: coordinator runs the backfill once it ships": do that step before you return. "PROVE: after
  release, open the run page" checks what is live and passes;
- a `DONE`, `READY` or `PUSHED` whose `NEXT:` or `UNPROVEN:` line leaves a piece of your plan unbuilt
  that no `UNBUILT:` line and no undelivered part of the order names: build it or name it on an
  `UNBUILT:` line. A piece his words never asked for passes;
- any report but an `ASK` or `DESIGN` that names a limit beside a number as a finding left standing,
  such as "the bucket caps at 5k objects/s, left as is": decide it, and build the option that
  removes it, or keep an `ASK` when the options differ in what he gets. A cap his order asked for
  passes, and so does a quote, path or identifier cited as evidence;
- a quoted tool refusal on an `UNPROVEN:` line as the reason a step stayed unproven: prove the step
  by another route.

## ASK

Write the block to a new file under your scratch directory, one per question, and run
`drive job ask <your job> --check <file>`, which runs every check the real ask runs, counts the card
as he reads it, draws each Show me picture and prints every fix, or `ready`, with Opus's read of his
words, such as a recorded answer of his that already answers it. Then run
`drive job ask <your job> <file>`, which names each fix for a block out of shape, prints the path it
kept, and leaves your job running to build the recommended option. Return that path only on an `ASK`
that ends your run.

- When he already answered this same question, on or under its card or recorded under it, the verb
  keeps the block settled by that answer, draws no card, tells the coordinator and prints his words:
  build on them.
- A kept block you will not return, such as an earlier wording of the same question, counts as open
  until `drive job ask <your job> --drop <its path>` throws it away. One on his card that a recorded
  answer of his already settles ends on his words with
  `drive job ask <your job> --drop <its path> --answer <id>`, which closes the card in place.
- The verb keeps every block in shape and reads it against nothing: search his answers yourself
  first, with `cc-notes answer search "<the question>"`. A card whose option breaks a recorded
  ruling of his takes `--unsettled`, which asks him to lift those words, and that mark holds its PR
  on an incident too, so push with `ccx vcs ship --no-pr --no-watch` and return `BUILT`.

````
ASK <the question, one line>
<one to three lines of at most 3 sentences each: first the work it serves and what your pick changes, as "For {order:<o>}: your pick decides <what it changes for you>."; the recommendation>
Show me:
<a caption of at most 25 words>
```<the kind that fits: mermaid, compare, chart or arch, or a language such as sand, sql or go for the real call>
<each option worked out to what it will look like: its real calls, rows or flow, one compare panel per option, one arch fence per option, captioned `N · …`, for options choosing between architectures, or the real code the choice changes before and after; the numbers>
```
![<what the screenshot shows, for a UI>](<its absolute path>)
- <option: what he gets and what it costs, at most 25 words> (recommended)
  <one plain-text description of what the option is, at most 60 words: what runs and when, where its data lives, and what it requires touching or building, by name, with any cost every user pays, such as a database's write path for every table>
- <option, with its description>
Findings:
Root cause: <the structure that lets the defect happen, the cause of what his order asks about, by its proper terms, with the number that measures it; or fixed: <that structure>, removed by <the merged PR's link>; or not found: <what measures it>, by <the job measuring it>; or none: <why no defect is behind this question>; at most 60 words in at most 3 sentences, which his card draws under its first line>
First principles: <the option that removes that structure so the defect cannot occur, by its words>
Simplest: <the option that is the simplest design doing his words, by its words>
Interim fix: <on a bug hurting someone now: the link of the PR, release, rollback or repair shipping the immediate fix, or <that fix>, by <the job building it>; or none: <why nobody is hurt now>; at most 60 words, which his card draws under the Root cause line>
Holds: <each PR its options alter, by link or #N, and each branch building an option, in backticks; or none: <why no option alters what any job builds>>
Replaces: <only on a question built on other open questions of his: each one's ASK file, the path drive job ask printed, or its card's waits id, comma-separated>
<the evidence, for the record: what was hit, what was measured, the cause, and what backs each option's description>
````

- The summary tells the decision's story. Its first line says what the card is, the work it serves,
  as `{order:<o>}`, which his card draws as his order's title linked to its thread, `port of #N` or
  Drive tooling, and what his pick changes for him, said as "your pick"; then why it comes up now.
  The question is a whole sentence. Neither it nor that first line names code, a table, column,
  function, file or flag: say what he would see go wrong in the words he uses for it, and leave the
  code to the later lines and the findings. After the first line the summary says what every option
  shares, and the question asks only what the options differ on.
- The question, summary and options hold at most 150 words, each option's description drawn whole
  outside that count. An `{order:<o>}` counts as its order's title, so near the limit give it a few
  words of its own, `{order:<o>|<a few words>}`. Link each thing he could open, in the summary or
  an option's description, as `<url|the fix that adds the update button>`, since Slack draws the
  title and option buttons as plain text. A PR goes in by what it does, and a link opens the exact
  view the card describes; a view not built yet is called unbuilt.
- Each option is one line of what he gets and what it costs, then one plain-text description under
  it, indented two spaces, at most 60 words of prose: what runs and on what trigger, where its data
  lives and how it is written and read, and what it requires touching or building, by name. Each
  option stands alone in full words and points at no other by number.
- `Root cause:` names the structure that lets the defect happen, not the step where it showed, by
  its proper terms and with the number that measures it, such as a slice's journal read taking
  3,214 ms an entry against 86 ms. A bound, cap, retry or time budget around it goes on
  `Interim fix:`. A cause not found yet reads
  `Root cause: not found: <what measures it>, by <the job measuring it>`, and its card offers no
  cap, timer or exit around the step it has not explained. A card asking only whether to release a
  merged fix reads `Root cause: fixed: <the structure>, removed by <the merged PR's link>` with no
  `First principles:` line. A card with no defect behind it reads `Root cause: none: <why>`.
- `First principles:` names, by its words whole or up to the colon that ends its first part, the
  option that removes that structure through one abstraction every caller goes through. Recommend
  it unless his own pick or order chooses another; each other option says it keeps the structure
  and what that costs. `Simplest:` names the same way the simplest design that does his words, with
  the fewest tables, columns, messages, processes, checks and steps, and each other option says
  what it adds over it. When the card quotes words of his as settled, the recommended option is the
  one they choose.
- `Interim fix:`, on an incident or a bug a reporter shared, links the immediate fix shipping while
  he picks, and the summary names it. Each thing the card says happened says in plain words how it
  came about and what it does to the teams it touches, beyond a count, rate or system's name.
- `Holds:` names each PR on your job's orders, or waiting on a part it carries, that the options
  alter, by its link or `#N`, and each branch building an option, in backticks by its whole name, as
  `j1-remote-config`. His open card then holds from landing the PRs it names, a PR of that branch
  included, and your unbuilt work, and each PR whose `DESIGN:` line cites it. `Holds: none: <why>`
  holds nothing. No card holds a flake fix, and a `Drive tooling:` order's card holds no PR of his
  product. A staging tester's card names the PR its test tests.
- A question built on other open questions of his asks every choice on the first one's card, its
  options pairing the picks, two to four in all, with `Replaces:` naming each by its ASK file or its
  card's waits id. `drive job ask` then redraws that first card where it sits, shows each other
  named card asked again with a link and no buttons, and keeps each named question open, folded into
  this one, until his one answer ends them all. It refuses a name whose question is already closed,
  one asked for an order your job does not work, and one whose card names a PR this card does not.
- A card that offers a design to build works each option out in its Show me to what it will look
  like once built: its real calls, the rows or bytes it writes, its flow, or the reply or screen a
  caller gets. Any other card adds a Show me only when it shows what the words cannot. It is drawn
  whole on his card, outside the 150 words. The kinds: a `mermaid` fence for routing, ownership or
  steps over time, top to bottom (`flowchart TD`) once a chain runs past four nodes; a `compare`
  fence or a markdown table for the options side by side, a panel's `code` real code under its
  language; a `chart` fence (a Vega-Lite spec) for numbers, its title at most 50 characters, each
  label at most 20, at most 12 series and 20 categories, 2 charts a card; an `arch` fence for
  components, one per option captioned `N · …` when the options choose between architectures; a
  fence naming its language (`sand`, `sql`, `go`) for a code or API shape; a real screenshot on a
  line of its own for a UI, one per option when the options differ in how a screen looks; and a
  draft message or quote on `> ` lines. Pictures draw side by side as one Slack gallery, so open
  each caption with its option's number, the recommended option 1, and a middle dot:
  `1 · Feed first`. Every cell holds real contents, measured or worked out from the code.
- `drive job ask` refuses a block out of this shape and names the fix, so run `--check` first rather
  than learn the list. The refusals that surprise: a clock time typed for work already done, which
  is named as `{started:<job>}` or `{at:<seq>}` or written as a tool printed it; a drive job or order
  id, link or markdown in the question or an option; a bare word such as "Polls only" for polling, a
  push or an event, where a Sand name such as `event::on` passes; a question asking him for a fact
  its job can read where it is defined; JSON, YAML, logs, command output or a stack trace in any
  fence, and a fence naming no language; a hand-drawn picture, or one inside a sentence or table
  cell; two or more PRs listed by number; and a card asking him to tap, approve or hold a PR that
  `drive status <pr>` shows he tapped, or that merged or closed.
- The findings stay on disk: his tap on Explain more posts the one section his question rests on.
  What each option does, where its data lives and what it touches are on the card too.
