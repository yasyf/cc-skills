# Cursor (IDE, Cloud Agents, cursor-agent)

When installed as a Cursor plugin, resolve the driver at `${CURSOR_PLUGIN_ROOT}/skills/incident-retro/scripts/retro.py`.

Present `$TOOL board <dir> --out <board.json>` through the `cc-present` MCP App inline in Cursor IDE, or through the `cc-present` daemon with its Slack mirror and steer API on Cloud Agents. Fall back to `AskQuestion` in place of `AskUserQuestion` when `cc-present` is unavailable.

For a read-only summary or timeline overview beside chat, publish a companion Cursor Canvas (`WriteCanvas`) while keeping `retro.json` and `incident-retro.html` as the canonical artifact. When a Cursor Cloud Agent opens or updates the retro PR directly, use `ManagePullRequest` and `cursor-subscriptions` (`subscribe_github_pr`, `subscribe_github_ci`) instead of `gh pr` writes or polling loops.
