# Run ownership, messaging and diagnosis

## Keep one Run owner and one inbox consumer

The launch inherits the existing native coordinator identity. A missing or
different Run binding is a refusal; do not create or rebind a Run, open another
coordinator terminal, or start another reader to make the launch pass.

The selected home-inbox owner keeps its existing cursor. Process every message
in a delivered batch before acknowledging it; a wake filter does not discard
other messages in that batch. Do not start another consuming check beside that
owner. A worker reads only its own Dispatch mailbox using the exact terminal
identity in its live preamble.

Route follow-ups through the saved home Dispatch ID:

```sh
orca orchestration send --to "dispatch:<dispatch-id>" --subject "Follow-up" --body "<guidance>" --full --json
orca orchestration reply --id "<original-home-question-id>" --body "<answer>" --full --json
```

A reply uses the original home relay question ID. Sending guidance does not
answer an `ask`, and durable enqueue does not prove consumption. For questions
and completion, match authoritative `from_handle` to `dispatch:<dispatch-id>`
and cross-check the payload Task/Dispatch IDs. Workers use their live preamble
for `ask`, status, heartbeat, checks, and `worker_done`; copied IDs or terminal
titles confer no authority. An ask timeout resumes the same message ID.

An `orca terminal send --enter` that warns no turn start was observed, with the
prompt visible on screen in the composer or under queued messages, was
delivered: never resend it; at most reissue it with `--retry-request <id>`.

## Diagnose the saved Dispatch

Start with the native receipt and the exact home Dispatch:

```sh
orca orchestration worker-show --dispatch "<dispatch-id>" --full --json
orca orchestration worker-read --dispatch "<dispatch-id>" --limit 50 --full --json
orca orchestration worker-list --run "<owned-run-id>" --include-remote --full --json
```

Follow returned pagination cursors. Preserve `live`, `exited`, and
`unverifiable` as distinct observations; contact loss or an empty read does not
prove a worker stopped. Keep raw receipts when input was accepted but the
outcome is unknown. Do not replay prepare/attach, type into a remote terminal,
or substitute a local launch. The `orca-doctor` agent assumes local terminals
and worktrees; it is not the remote default's diagnostic path.
For `orca-doctor`: Pass a lane name, terminal handle, dispatch id (ctx_…), or Orca Run id, plus the lane's brief path when you have it. The agent reads the lane's launch attempt, its terminals and screen, its Run mail, its worktree, and machine load, then returns a fixed-shape report naming the lane's state and one next step for the orchestrator.

A host running Orca's managed server installs no agent hook, so `agentWait`
stays unset for its workers and `worker-read` falls back to the terminal with
`fallbackReason: session_not_reported`. A null `agentWait` on a remote worker is
therefore no evidence that it is working. Read its rendered screen through the
server the receipt names:

```sh
orca terminal read --terminal "<handle>" --screen --environment "<server.name>" --json
```

Without `--environment` the handle reads `terminal_handle_stale`. A host that
does not answer reads `remote_runtime_unavailable`: record the worker as
unreachable, never as stopped and never as stuck. `agentWait` on a local
terminal can stay set after its prompt was answered, so it is a reason to read
the screen and never authority to answer one.
