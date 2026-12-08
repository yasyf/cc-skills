## Code Review Response (Plan Re-Entry)

When the user sends review feedback on recent changes and re-enters plan mode, draft a plan rather than editing code immediately, and wait for approval before implementing. Account for every review comment verbatim with its anchor (`#N` or `file:line`), extrapolate each pattern to sibling call sites, cluster into themes when there are many comments, and end with a mapping table so nothing is dropped.

When the user responds to a plan with questions rather than approval, answer conversationally, surface choices via `AskUserQuestion`, and edit the plan only after they pick.
