# What changed for frontier models

## Outcome-first prompting

State the destination, not the route. Define the expected outcome, completion criteria, allowed side effects, evidence rules, and output shape; let the model pick the path. Prescribe step order only when order or completeness genuinely matters (a fixed audit order, a required safety sequence).

```text
Resolve the request end to end.
Success: the decision follows from the provided data; any allowed action is
completed before responding; the reply includes completed_actions and blockers.
Allowed side effects: read-only lookups, and the single action named above.
```

## Effort first, structure second

Use `effort` as the first lever. When work looks shallow on a frontier model, try higher `effort` before adding prompt instructions, checklists, or scaffolding. Add targeted prompt structure only when evals show a specific failure mode that effort alone does not fix, and strip carried-over scaffolding whenever you upgrade model generations.

## Literal instruction-following and explicit scope

Modern models follow instructions literally and will not silently generalize one item's rule to all items. State scope explicitly: "apply this to every section, not just the first." On a mid-conversation change, say which earlier rules still hold:

```text
<task_update>
For the next response only: [instruction].
All earlier instructions still apply unless they conflict with this update.
</task_update>
```
