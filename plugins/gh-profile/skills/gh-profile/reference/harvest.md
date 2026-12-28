# Phase 1 — Harvest

```bash
$PROFILE harvest --out "$WORK/dossier.json"
```

About 20 `gh api` calls, all cached (`--cache 3600s`, events `900s`) — cheap
to re-run. Read the dossier, then show the user a **one-screen "here's what
your data says about you" summary**: top-starred repos, inferred project
categories (cluster by topics and language), top languages, recently shipped
releases, the shape of the last 90 days — and **what the flattery gates will
hide and why** ("hiding star counts: your top repo has 12; the page reads
better without them"), so nothing in Phase 5's diff is a surprise.

Check `excluded` too: it lists quality-floor drops with reasons (`fork`,
`archived`, `no description`). A great repo dropped for a missing description
deserves a fix at the source (`gh repo edit -d "..."`, then re-harvest), not a
silent loss.

**Exit criteria:** dossier on disk; summary shown, including what the gates
hide.
