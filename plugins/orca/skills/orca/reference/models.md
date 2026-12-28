# Models

Root orchestrators and Claude workers run Opus; implementation beyond a few
edits runs on gemini-4-neon in Cursor, outside Orca. Codex review,
diagnosis, sweeps and shell-heavy lanes run `gpt-6.1-sol` on the standard tier;
only an incident lane adds `WORKER_SERVICE_TIER=fast` with `WORKER_INCIDENT=1`.
Every Orca lane runs at `high` effort or below, Claude and Codex alike, by the
owner's Nov 15 words "nothing should be running at xhigh": launch with `high`
where a brief or older page says `xhigh`. His Dec 2 pick sets gemini-4-neon
Cursor runs, which are not Orca lanes, by decision density: `xhigh` for
decision-dense work, `high` otherwise. Fable is for exceptional cases only:
local, for the most sensitive implementation, using the machine's existing
interactive authentication. Preserve explicitly requested models and effort
within these roles. Never use Fable as a general fallback or set
`fallbackModel`.

| Alias | Model ID | Placement |
| --- | --- | --- |
| `opus` | `claude-opus-5-5` | Root orchestrators and Claude implementation where no Cursor route applies |
| `sonnet` | `claude-sonnet-5-5` | Explicitly selected Claude worker |
| `fable` | `claude-fable-5-2` | Exceptional: explicit local, most sensitive implementation only |
| `gpt-6.1-sol` | `gpt-6.1-sol` | Codex review, diagnosis, sweeps and shell-heavy lanes on the standard tier; incident lanes add the fast tier |

On the remote route, full `claude-*` and `gpt-*` model IDs pass through unchanged
to Claude and Codex respectively; other prefixes refuse. The local route accepts
Claude only. Preserve requested effort and Codex service tier; the root's model
does not select a worker's model. The launcher passes effort through unchanged.
