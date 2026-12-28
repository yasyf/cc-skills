# Agentic and tool-use design

Prefer clean boundaries and general tools over heavy prompt choreography:

- **General tools over narrow wrappers.** Give agents general tools with simple interfaces (shell, file tools, SQL) rather than overlapping single-purpose tools that cap capability. Keep narrow tools only where they enforce a real safety/security boundary or win in evals.
- **Opt-in delegation, not fixed org charts.** Say when spawning subagents is worthwhile (genuinely independent, context-isolated work) and eliminate mandatory delegation to specialist roles (+55% cost from duplicate lookups). A single frontier agent with on-demand skills often outperforms a specialist team.
- **Expose real resource signals.** Give agents actual time limits, token budgets, and speed-vs-thoroughness priorities so they can pace work and parallelize effectively. Avoid undersized output budgets or arbitrary premature handoff caps (e.g., 50-tool-call limits) that force early stops.
- **Avoid carried-over contract bloat.** Legacy blocks like `<verification_loop>`, `<completeness_contract>`, and `<tool_persistence_rules>` patched older/weaker models (full templates remain in `reference/openai.md` for models that still need them). On Opus 5 / 5.5, replace them with clear completion criteria and mechanical verification on finished work.
