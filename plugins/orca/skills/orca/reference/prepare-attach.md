# Prepare and attach separately

Use the selected CLI and config described in [Launch a worker](launch.md#select-the-cc-remote-cli-and-config) when preparation and
first-task attachment need separate inspection. This explicit
fresh remote agents example returns a plain prepared task (`<provider>` is
`boat` by default, or `sprites` / `namespace`). `<lane.json>` is this
plugin's `lib/lane.json`, `"$(dirname "$(readlink -f "$(command -v orca-worker-launch.sh)")")/../lib/lane.json"`,
whose `env` a Claude lane exports, one `--env` flag per variable, and whose
`settings` and `deniedTools` it starts on in one `--settings`:

```sh
"<selected-cc-remote>" orca prepare "<lane>" --config "<configured-yaml>" \
  --provider "<provider>" --profile agents --agent claude \
  --model claude-opus-5-5 --effort high --ref "<branch-or-tag>" \
  $(jq -r '.env | to_entries[] | "--env=\(.key)=\(.value)"' "<lane.json>") \
  --settings "$(jq -c '.settings + {permissions: {deny: .deniedTools}}' "<lane.json>")" \
  --brief-file "<complete-brief.md>" >"<new-prepared.json>"
```

Prepare starts the selected agent and stops at native idle without sending its
task. Require command exit zero, `prepared:true`, the requested model/effort,
actual `baseCommit`, and exact brief hash and length before attachment. For a
Codex assignment, preserve its requested agent kind, model, effort, and explicit
service tier. Keep API credentials in the configured process-only callbacks.

Put the released tools on the remote workspace before attaching, from the prepared
record's `task` object, and require exit zero (an optional second `<provider>`
argument overrides `.provider` from `<task.json>`):

```sh
jq .task "<new-prepared.json>" >"<task.json>"
orca-sprite-tools.sh "<task.json>"
```

From the coordinator that already owns the Run, attach once with the prepared
record's fields and a new receipt file:

```sh
orca orchestration worker-start --run "<owned-run-id>" --on "<environment>" \
  --worktree "id:<worktreeId>" --terminal "<terminal>" --task-title "<lane>" \
  --spec "Lane <lane>: read the whole brief at <brief.path>, verify its SHA-256 is <brief.sha256> and its size is <brief.bytes> bytes, then follow it exactly." \
  --full --json >"<new-receipt.json>"
```

This reuses the prepared terminal and worktree and creates the native Task with
a pointer to the complete brief. Pass no agent, model, effort, or service tier,
so the prepared process keeps its own. The ready receipt names the Task and
Dispatch. The existing inbox owner handles their messages; do not send a
second task pointer or start another consumer. On accepted completion, retain
the session and use the [source-return and collection contract](source-return.md#return-source-for-root-review).
Retain receipts on every outcome. A fresh-create failure can run the normal
CLI rollback; report the actual remaining resources and never replay an
ambiguous attempt.

## Worker on a recorded workspace

`--existing` prepares a worker on the exact recorded workspace and retained
checkout:

```sh
"<selected-cc-remote>" orca prepare "<recorded-workspace>" --existing \
  --config "<same-config>" --provider "<provider>" --profile agents --agent claude \
  --model claude-opus-5-5 --effort high \
  $(jq -r '.env | to_entries[] | "--env=\(.key)=\(.value)"' "<lane.json>") \
  --settings "$(jq -c '.settings + {permissions: {deny: .deniedTools}}' "<lane.json>")" \
  --brief-file "<complete-brief.md>" >"<new-prepared.json>"
```

Do not pass `--ref`; this mode preserves the checkout and reports its actual
base. It requires the recorded provider/profile/machine. With no task recorded
it also requires no prior Orca runtime. A recorded task is continued: prepare
closes its forward, removes its Orca environment, restarts the Sprite's Orca
runtime service, which ends the earlier worker, and replaces the task record and
brief. A busy task refuses.

Normal resume preparation still runs and may repair changed tools or configure
services. Verify those effects before calling a measurement preinstalled. Report
one-time setup, same-identity cold-to-agent readiness, and native Task completion
separately. `--existing` preserves the retained checkout of the named workspace.
The canonical `--warm` route refreshes the requested shallow ref on an unused
pool workspace.
