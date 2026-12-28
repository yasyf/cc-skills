# Workflows and Subagents (`codex-wrapper`)

This skill runs inline (`Skill(codex)` works from main sessions, subagents, and workflows). When a workflow stage must route to Codex by agent type or keep large context out of the caller's window, spawn `codex:codex-wrapper` (single blocking relay) or `codex:codex-wrapper-async` (async owner per lane).

- **`codex:codex-wrapper`:** Pass one fully self-contained codex question (or file/diff pointers to forward plus the questions to answer) as the prompt; the agent runs `codex-ask` and returns Codex's answer verbatim.
- **`codex:codex-wrapper-async`:** Pass one fully self-contained codex question plus a lane name (or dir) as the prompt; the agent dispatches async, waits on the run's AWAIT line in the foreground, and returns the disk reply.

## Disk-backed fan-out (`--mint-run` / `--collect`)

Drive multi-lane fan-outs from disk records (`meta`, `status`, question, reply, log) rather than agent narration:

1. **Mint the roster:** `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --mint-run <run> <lane> [<lane>...]` pre-creates lane dirs under the fixed runs base so a lane that never ran reads `no-run`.
2. **Tag each prompt with its lane:** pass `-l <run>/<lane>` (or bare `-l <lane>` to group under the current session; `-s ABS_DIR` is the explicit out-of-repo path override).
3. **Collect from disk:** run `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --collect <run>` for one JSONL status record per lane (`no-run` / `pending` / `running` / `died` / `completed` / `failed`).
4. **Reconcile:** recover `reply_file` from any lane whose disk status is `completed` even if narration failed; inspect the scoped tree diff for implementation lanes; redo only `no-run`, `died`, or genuinely failed lanes. **Codex edits, Claude ships** (`ccx vcs ship` after reconciliation).
