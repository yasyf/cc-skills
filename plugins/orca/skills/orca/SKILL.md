---
name: orca
description: Launch and supervise Orca workers through the canonical remote prepare-and-attach entrypoint (boat by default, or Sprites/namespace via config), with an explicit local route for Opus roots and the rare Fable assignment for the most sensitive work, and reclaim what a settled Dispatch left behind. Use for worker dispatch, native Run messaging, remote diagnosis, ending a done lane, or source return.
---

# Orca workers

Load the version-matched guides first: `orca skills get orca-cli` and
`orca skills get orchestration`. This skill defines the worker entrypoint and
source-return contract.

Every `orca orchestration` command here passes `--full`: since Orca 1.4.246 it
prints a concise view without it, which drops the fields these steps read.
`orca-worker-launch.sh` and `orca-reclaim.py`, on PATH through this plugin's
`bin/`, pass `--full --json` themselves. Run both from the checkout root.

## Tools

| To | Run | Read first |
| --- | --- | --- |
| Launch a worker on the remote route, the default | `WORKER_RUN="<owned-run-id>" WORKER_REF=<branch> orca-worker-launch.sh "<lane>" "<model>" "<effort>" "<brief.md>"` | [launch.md](reference/launch.md) for `.orca.json`, any `WORKER_*` variable, the local route or lane settings |
| Launch a local Opus root or Fable lane | the same with `WORKER_LOCAL=1` | [launch.md](reference/launch.md#refs-workspaces-tiers-and-the-local-route) |
| Act on a launch that failed, exited 75 or 76, or is relaunched | the same launch again, as its reason says | [launch-internals.md](reference/launch-internals.md) |
| Prepare and attach in two inspected steps, or on a recorded workspace | `cc-remote orca prepare`, `orca-sprite-tools.sh`, `orca orchestration worker-start` | [prepare-attach.md](reference/prepare-attach.md) |
| Message a worker or answer its question | `orca orchestration send --to "dispatch:<dispatch-id>"` / `reply --id "<original-home-question-id>"` | [dispatch.md](reference/dispatch.md) |
| Diagnose a Dispatch | `orca orchestration worker-show` / `worker-read` / `worker-list`, then `orca terminal read --screen --environment "<server.name>"` | [dispatch.md](reference/dispatch.md#diagnose-the-saved-dispatch) |
| End a done lane | `orca-reclaim.py --run <run> --done <ctx>` , after `--dry-run` prints its plan | [reclaim.md](reference/reclaim.md) |
| Sweep a Dispatch that settled through `worker_done` | `orca-reclaim.py --run <run> --dispatch <ctx>` | [reclaim.md](reference/reclaim.md) |
| Read, save, destroy or wake a remote workspace | `orca-reclaim.py --held <workspace>`, `--save <workspace> <lane>`, `--destroy <workspace> <lane>`, `--wake <workspace>` | [reclaim-sprite.md](reference/reclaim-sprite.md) |
| Run the recurring reclaim pass from a scheduler, never a root, or pause and resume it | `orca-reclaim.py --new --shells` | [reclaim.md](reference/reclaim.md#scheduled-pass-and-remote-reclaim) |
| Write a VM brief, or collect a worker's returned source | `cc-remote orca collect` | [source-return.md](reference/source-return.md) |
| Pick a model, effort or service tier | the hard rules in the next section | [models.md](reference/models.md) |

## Hard rules

- Implementation beyond a few edits does not launch here: it runs on
  gemini-4-neon as a Cursor cloud agent through the repo's Cursor skill, or,
  where the repo has none, through the Sonnet `orca:cursor-local` subagent.
  Never run its steps inline. [launch.md](reference/launch.md#launch-command-and-routing)
  covers a session whose agent list lacks that subagent.
- Launch from the terminal that already owns the named native Run. A missing or
  different Run binding is a refusal: do not create or rebind a Run, open
  another coordinator terminal, or start another reader to make it pass.
- Every Claude lane starts through `orca-worker-launch.sh`, in bypass
  permissions. Change what a lane runs without in `lib/lane.json`, never in a
  launch command.
- Process every message in a delivered batch before acknowledging it, and start
  no consuming check beside the inbox owner. A reply uses the original home
  question ID; sending guidance does not answer an `ask`.
- An `orca terminal send --enter` that warns no turn start was observed, with
  the prompt visible on screen, was delivered: never resend it; at most reissue
  it with `--retry-request <id>`.
- Contact loss or an empty read does not prove a worker stopped: record an
  unanswering host as unreachable, never stopped or stuck. Do not replay
  prepare and attach, type into a remote terminal, or substitute a local launch.
- Keep every attempt's receipts on every outcome, and never replay an ambiguous
  attempt or invent a receipt. Never shorten the full brief or substitute its
  local path.
- Only the root that coordinates the Run ends its lanes. A lane never stops
  another Dispatch, and nobody uses `pkill`, signals, `run-stop`, or bulk
  terminal closes.
- Remote workers return source and the root ships it; only a long-running
  drive's remote builder owns its PR. Never automatically retry an old task or
  restart its session.
- Keep API credentials in the remote actor and its permitted descendants. Do
  not set API-key variables globally, replace local interactive authentication,
  or copy OAuth refresh tokens or whole authentication caches to a worker.
- Every Orca lane runs at `high` effort or below. The fast tier is for incident
  lanes only (`WORKER_SERVICE_TIER=fast` with `WORKER_INCIDENT=1`). Fable runs
  local only, for the most sensitive implementation; never use it as a general
  fallback or set `fallbackModel`.
- A freshly installed signed release that stalls on a Mac is yours to recover,
  never a question for the owner; follow
  [launch.md](reference/launch.md#select-the-cc-remote-cli-and-config) and
  never pass `xattr -r`, name a directory, or change Gatekeeper's system policy.
