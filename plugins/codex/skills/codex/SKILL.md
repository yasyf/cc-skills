---
name: codex
description: Invoke OpenAI Codex CLI via `codex-ask` when a cross-model perspective or tool pays off — code/diff reviews, security reviews/audits, bug diagnosis, second opinions, parallel bounded sweeps (N-unit migrations, test conversions, mechanical refactors), hosted `$imagegen` asset generation, or disposable throwaway scripts. Runs inline in the caller's context (safe from main sessions, subagents, and workflows); workflow stages routing by agent type spawn `codex:codex-wrapper` or `codex:codex-wrapper-async`.
allowed-tools: Bash(cat:*, codex:*, codex-ask:*, echo:*, ls:*, ${CLAUDE_SKILL_DIR}/../../bin/codex-ask:*), Read, Grep, Glob
effort: medium
---

# Codex CLI

Run OpenAI Codex CLI through `codex-ask`, the executable this plugin ships. Invoke it by plugin-root path — `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask"` — so a brew-installed binary on `PATH` cannot shadow the plugin's symlink.

`codex-ask` handles the runtime mechanics: default model (`-m sol`, `xhigh` reasoning, standard tier; `-m luna` for bulk/recon; `-m astra` only on explicit owner ask; `--incident` for active production alerts only), `--sandbox danger-full-access` with `--skip-git-repo-check`, plugin `AGENTS.md` via `developer_instructions` (browser rules via `agent-browser`, § Replies contract, no `ccx` inside lanes), Datadog/Sentry MCP mounting when enabled, OAuth vs API-key credential handling, and durable run state under `${XDG_CACHE_HOME:-~/.cache}/codex-ask/runs/`. A plugin guard hook blocks hand-rolled invocations and backgrounded `codex-ask` calls so subagents never exit before a run settles.

Standard-tier `xhigh` runs can take 10–30 minutes on broad prompts, so dispatch anything past a narrow question async (`--dispatch`, then its `AWAIT:` line) and keep prompts tightly scoped.

## When to Use

Use Codex when a cross-model perspective or tool genuinely helps (delegation is opt-in, not mandatory):

- **Code/diff review & security audits** — finder or adversarial-refuter passes over a diff, or security verification of auth, input validation, paths, crypto, or secrets (running dual-use security payloads here also keeps them out of the root Claude session).
- **Bug diagnosis & second opinions** — subtle races, state corruption, unfamiliar protocols, or breaking a deadlock.
- **Parallel bounded sweeps** — N-unit test conversions, migrations, or mechanical refactors fanned out across parallel lanes.
- **Image generation (`$imagegen`)** — logos, banners, illustrations (see `reference/imagegen.md`).
- **Disposable throwaway scripts** — bulk munging or scratch harnesses out of production paths.

## Workflows and Subagents (`codex-wrapper`)

This skill runs inline (`Skill(codex)` works from main sessions, subagents, and workflows). When a workflow stage must route to Codex by agent type or keep large context out of the caller's window, spawn `codex:codex-wrapper` (single blocking relay) or `codex:codex-wrapper-async` (async owner per lane).

### Disk-backed fan-out (`--mint-run` / `--collect`)

Drive multi-lane fan-outs from disk records (`meta`, `status`, question, reply, log) rather than agent narration:

1. **Mint the roster:** `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --mint-run <run> <lane> [<lane>...]` pre-creates lane dirs under the fixed runs base so a lane that never ran reads `no-run`.
2. **Tag each prompt with its lane:** pass `-l <run>/<lane>` (or bare `-l <lane>` to group under the current session; `-s ABS_DIR` is the explicit out-of-repo path override).
3. **Collect from disk:** run `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --collect <run>` for one JSONL status record per lane (`no-run` / `pending` / `running` / `died` / `completed` / `failed`).
4. **Reconcile:** recover `reply_file` from any lane whose disk status is `completed` even if narration failed; inspect the scoped tree diff for implementation lanes; redo only `no-run`, `died`, or genuinely failed lanes. **Codex edits, Claude ships** (`ccx vcs ship` after reconciliation).

## Async Dispatch (`--dispatch` / `--await` / `--watch`)

1. **Dispatch:** `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --dispatch - <<'QUESTION'` prints `REPLY_FILE:`, `LOG_FILE:`, and `AWAIT:` and returns immediately.
2. **Wait:**
   - **Owner subagent:** run the printed `AWAIT:` line (`codex-ask --await <run-dir>`) in the foreground with `timeout: 600000`, repeating on timeout until it exits (Monitor wakes and background Bash completions do not wake subagents).
   - **Top-level session:** arm `Monitor` on `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --watch <run-or-dir>...` (or run `AWAIT:` with `run_in_background: true`).
3. **Read:** open `REPLY_FILE:` once settled.

## Asking a Question

### 1. Scope the prompt

Codex inspects the repo directly with standard shell tools (`rg`, `sed`, `git`; `ccx` is disabled inside lanes). Provide:

- A concise problem statement or error symptom.
- **Precise pointers** (file paths with line ranges or `path:line#hash`, diff ref, or `git diff` command) rather than pasted walls of text.
- **Narrowest relevant test command** scoped to affected packages.
- What was already tried and the specific questions to answer.
- No commit/push/ship instructions (Codex delivers working-tree edits plus its reply file).

### 2. Run `codex-ask`

Foreground call (`timeout: 600000`), piping stdin or passing a file/inline string:

```bash
"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --lane review - <<'QUESTION'
Review the uncommitted diff in internal/render/ (`git diff -- internal/render`).
Scope: every hunk. Focus: error handling and resource lifetimes.
QUESTION
```

Two orthogonal flags shape output:

- `--lane <name>` appends a standing prose contract (`review`, `refute`, `security`, `diagnose`, `implement`, `recon`).
- `--schema <name|file>` enforces JSON output via `--output-schema` (`verdict`, `findings`, `refutations`, or a JSON Schema file path) in place of prose.

If a foreground Bash call times out or is killed, the detached worker keeps running — rerun its printed `AWAIT:` line in a fresh foreground call instead of re-asking.

### 3. Evaluate the reply

Read `REPLY_FILE:` (or the tail of `LOG_FILE:` JSONL on failure) and verify claims against the codebase before applying.

The codex skill never absorbs a surprise: if the reply invalidates the premise or changes the task's shape, stop rather than improvising a detour — surface findings plus 2–4 concrete options for the user or orchestrator. Return answers in the exact shape requested (a bare artifact stays bare).

## Run Inventory and Control

- `--ps [RUN/LANE...]`: nonblocking JSONL status snapshot of runs under `${XDG_CACHE_HOME:-~/.cache}/codex-ask/runs/` (`CODEX_ASK_RUNS_DIR`). Check `--ps` before re-dispatching anything that looks stalled.
- `--reap [--older-than 1h] [--dry-run]`: cleans up leftover process trees from dead workers (`--collect` runs this automatically). `--sweep` prunes old terminal run directories.
- `--cancel <run-dir>`: stops a live run cleanly via SIGTERM instead of raw `kill`.

## Cursor (IDE, Cloud Agents, cursor-agent)

Under `.cursor-plugin/`, the bundled executable lives at `"${CURSOR_PLUGIN_ROOT}/bin/codex-ask"`.

Cursor's `Task` tool also supports non-Claude model slugs for single-pass cross-model second opinions or reviews when `codex` CLI / ChatGPT OAuth is unavailable (common on Cloud Agent VMs). Keep `codex-ask` when you need disk-recorded multi-lane fan-outs (`--mint-run`, `--collect`, `--ps`), strict JSON output schemas (`--schema`), or hosted `$imagegen`.

## Reference

- `reference/mcp.md` — Datadog/Sentry MCP configuration and `--mcp` mounting rules.
- `reference/imagegen.md` — `$imagegen` asset generation, `--image` guard, chroma-key removal, and API-key fallback.
- `reference/troubleshooting.md` — common failure modes (`LOG_FILE:` triage, timeouts, content filter reframing, schema vs prose).
