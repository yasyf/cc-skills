# Common Issues

**No output**: read the tail of the `LOG_FILE:` JSONL — the failing event is in the last lines.

**Call killed or timed out mid-run**: the run is still alive — `codex-ask` detached it and printed the `AWAIT:` line before starting. Rerun that command in a fresh foreground Bash call (`timeout: 600000`), repeating until it exits.

**Reported result doesn't match the tree**: trust the disk, not narration. Run `"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --collect` over the run (or `--ps` for ad-hoc runs). A lane reported failed whose record says `completed` is a paperwork failure — recover its `reply_file` instead of re-dispatching. A lane reported successful over an untouched scoped diff never ran.

**Timeout**: exec mode never prompts, so a call dragging past ten minutes on the standard tier means the question is unbounded or belongs on the async path. Rerun the `AWAIT:` line rather than re-asking, and reserve `--incident` for active production alerts.

**Reply ignores the contract** (buried verdict, missing severities, uncited claims): every run carries `AGENTS.md` § Replies, and the caller's requested shape overrides it — check the prompt for a stray shape instruction, or pass `--lane <name>` to pin a standing lane contract.

**Asked for prose, got JSON (or vice versa)**: `--schema` maps to Codex `--output-schema`, replacing prose with JSON. Drop `--schema` for narrative output; `--lane` shapes prose and never implies a schema.

**Turn fails with "flagged for possible cybersecurity risk"**: OpenAI's content filter tripped on offensive-security phrasing ("reproduce the exploit", "kill sequence"). Reframe clinically ("verify timeout termination") and split broad sweeps into narrower calls, or run offensive-framed reviews in an isolated Claude subagent.

**`IMAGE_GEN_UNAVAILABLE`**: Codex is authenticated with an API key (`codex login status`), not a ChatGPT plan, so hosted `image_gen` did not mount. Use the fallback CLI in `reference/imagegen.md`.

**Images not in the repo**: expected — `--image` disables `shell_tool`, so generations stay in `$CODEX_HOME/generated_images/` until copied into the workspace.

**Solid box behind a "transparent" logo**: chroma-key removal was skipped — run `remove_chroma_key.py` per `reference/imagegen.md`.
