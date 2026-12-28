# Phase 4 — The quantitative story

Latency is one axis a design can be measured on, not the default. The doc carries a small library of quantitative components; pick the ones that describe this system, skip the rest (the doc hides empty sections), and skip the phase entirely when the design has no quantitative story:

- **Request paths** (`paths`, plus the `scaleMarks` strip) — for designs whose story is latency: p50/p95 segments per step, summed and traceable.
- **Load ceilings** (`ceilings`) — for designs whose story is load: each resource gets a ceiling, its first observable symptom, and the guard in front of it.
- **Number tables** (`numbers`) — any other axis, each table with its own columns: a throughput budget, storage growth, a cost model, freshness windows.

Two rules hold whichever components are in play. Every unmeasured number is marked `(E)` and gated on a named `V#` spike, because an estimate nobody plans to measure is a guess wearing a costume. And under load the system backpressures, rejects, or goes stale; a design whose overload mode corrupts data is off-design.

**Exit criteria:** no `(E)` without a spike; every ceiling row has a guard.
