# Phase 0 — Preflight & mode

```bash
$PROFILE preflight
```

Prints KEY=VALUE lines: `GH_VERSION`, `AUTH`, `LOGIN`, `SCOPES`,
`SCOPE_WORKFLOW=ok|MISSING|UNKNOWN`, `PROFILE_REPO=exists|absent`,
`VISIBILITY`, `DEFAULT_BRANCH`, `HAS_MARKERS`, `RATE_REMAINING` — and exits 1
with a `MISSING:` line on stderr per problem, each carrying its fix. Resolve
every `MISSING` first: pushing `.github/workflows/*.yml` fails without the
`workflow` token scope. `SCOPE_WORKFLOW=UNKNOWN` means a fine-grained token
whose scopes gh can't report — proceed, but the push may fail (Common
issues).

Decide the mode from the output:

| Mode | Condition | Meaning |
|---|---|---|
| **CREATE** | `PROFILE_REPO=absent` | No profile repo yet; build from scratch |
| **UPDATE-managed** | exists + `HAS_MARKERS=true` | This skill ran before; refresh it |
| **UPDATE-foreign** | exists + `HAS_MARKERS=false` | Hand-written README; migrate carefully |

**Exit criteria:** preflight clean (or every `MISSING` resolved), `LOGIN`
known, mode decided, working clone or fresh repo under `$WORK/profile`.
