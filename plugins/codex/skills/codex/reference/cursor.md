# Cursor (IDE, Cloud Agents, cursor-agent)

Under `.cursor-plugin/`, the bundled executable lives at `"${CURSOR_PLUGIN_ROOT}/bin/codex-ask"`.

Cursor's `Task` tool also supports non-Claude model slugs for single-pass cross-model second opinions or reviews when `codex` CLI / ChatGPT OAuth is unavailable (common on Cloud Agent VMs). Keep `codex-ask` when you need disk-recorded multi-lane fan-outs (`--mint-run`, `--collect`, `--ps`), strict JSON output schemas (`--schema`), or hosted `$imagegen`.
