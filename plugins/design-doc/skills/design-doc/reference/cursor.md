# Cursor (IDE, Cloud Agents, cursor-agent)

When installed as a Cursor plugin, resolve the driver at `${CURSOR_PLUGIN_ROOT}/skills/design-doc/scripts/design.py`.

`cc-present` remains the primary interview surface for question rounds. In Cursor IDE, the `cc-present` MCP App renders `design-doc.fork` blocks inline in chat; on Cloud Agents, the `cc-present` daemon with its Slack mirror and steer API runs the same board. When `cc-present` is unavailable, fall back to `AskQuestion` in place of `AskUserQuestion`.

In Phase 3, Cursor can run the skeptical review pass with `codex-ask` or a native cross-model `Task` subagent such as `gpt-5.6-sol-xhigh`. For an in-session walkthrough beside chat, publish a read-only overview or architecture comparison to Cursor Canvas (`WriteCanvas`). On Cursor Cloud Agents, `publish-app` (`cursor-cloud`) can host `dist/` when Wrangler credentials are absent.
