# MCP servers in codex-ask

Every `codex-ask` run mounts `datadog` and `sentry` when `~/.codex/config.toml` configures and enables them, so any lane can read logs, metrics, monitors, spans, and Sentry issues.

## Sentry configuration

Configure `sentry` as Sentry's stdio server `@sentry/mcp-server`, started on a read-only auth token (`event:read`, `org:read`, `project:read`) fetched from your secret store at startup. Avoid the hosted `https://mcp.sentry.dev/mcp`: its OAuth grant expires after 30 days and takes no token, while `codex mcp list --json` still lists the lapsed grant as enabled so every run fails at start naming `sentry`.

```toml
[mcp_servers.sentry]
command = "/bin/sh"
args = ["-c", "SENTRY_AUTH_TOKEN=$(aws ssm get-parameter --name <parameter> --with-decryption --query Parameter.Value --output text) && export SENTRY_AUTH_TOKEN && exec npx -y @sentry/mcp-server"]
startup_timeout_sec = 60.0
```

## Extra MCP servers (`--mcp`)

`--mcp <names>` mounts further servers for the run, comma-separated, from `~/.codex/config.toml`. Every other configured server is disabled via `-c mcp_servers.<name>.enabled=false`, and `--disable apps` drops codex's app-connector tools (`-c mcp_servers={}` merges tables and cannot subtract servers).

- `config.toml` remains the source of truth for each server's command, URL, env, and headers.
- A name missing from `codex mcp list --json`, or present but disabled, exits 2.
- `node_repl` (120s startup) never mounts implicitly.
- Each mounted server starts with `-c mcp_servers.<name>.required=true`. If one fails to initialize before the thread starts, `codex-ask` retries once in the same run directory with no server required so the lane still runs while the first error stays in the log.
- The dispatcher appends a `## MCP` section to `developer_instructions` naming mounted servers; lanes call their tools by full name.

Example observability dispatch:

```bash
"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --lane recon --mcp slack - <<'QUESTION'
Why did checkout-service error rate spike at 14:32 UTC? Check Datadog for the
error surge, Sentry for the matching issue, and #eng-checkout in Slack for
context.
QUESTION
```
