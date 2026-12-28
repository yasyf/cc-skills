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

## Reference

Read a page only when its row applies:

| To | Run | Read first |
| --- | --- | --- |
| Check Codex fits | none | [when-to-use.md](reference/when-to-use.md) when the ask is not plainly a review, diagnosis, sweep, image or script |
| Fan out lanes | `--mint-run`, `--collect` | [fan-out.md](reference/fan-out.md) when running several lanes or a `codex-wrapper` agent |
| Inspect or stop runs | `--ps`, `--reap`, `--cancel` | [run-control.md](reference/run-control.md) when a run looks stalled or must stop |
| Run under Cursor | `${CURSOR_PLUGIN_ROOT}/bin/codex-ask` | [cursor.md](reference/cursor.md) when in Cursor |
| Mount MCP | `--mcp` | [mcp.md](reference/mcp.md) when a lane needs Datadog or Sentry |
| Generate images | `$imagegen` | [imagegen.md](reference/imagegen.md) before any `$imagegen` run |
| Triage a failure | none | [troubleshooting.md](reference/troubleshooting.md) when a reply is missing or wrong |

- `reference/mcp.md` — Datadog/Sentry MCP configuration and `--mcp` mounting rules.
- `reference/imagegen.md` — `$imagegen` asset generation, `--image` guard, chroma-key removal, and API-key fallback.
- `reference/troubleshooting.md` — common failure modes (`LOG_FILE:` triage, timeouts, content filter reframing, schema vs prose).
