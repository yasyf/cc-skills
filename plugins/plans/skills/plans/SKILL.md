---
name: plans
description: The shape of a plan written in plan mode, and how to respond when a code review re-enters plan mode or a user asks questions about a plan. Use before writing or revising any plan, before ExitPlanMode, when the user sends review-shaped feedback and re-enters plan mode, or when the user answers a plan with questions instead of approval.
---

# Plans

## Writing a plan

Keep plans scannable and grounded in code actually read:

- **Context**: the problem, what prompted it, and the intended outcome as a tight problem statement. Diagnosis beyond what the fixes need goes to `cc-notes`.
- **Approach**: the recommended approach as ordered steps naming the critical files and existing utilities to reuse. Every issue raised maps to a code-grounded fix step with named files and symbols. A step that fixes a bug also names its regression test: one that drives the input, sequence or state that triggered the bug as it was observed, asserts the behavior that went wrong, and fails on the code before the fix. A test of the new behavior that would pass on the broken code is not one.
- **Potential Pitfalls**: sharp edges, ordering constraints, and gotchas specific to this work, one bullet each.
- **Workflow Plan** *(only when work fans out across parallel lanes)*: one line on what the main agent handles, then a `Phase | Shape | Agents | Blocks on | Verification` table naming each lane's deliverable, dependency (`Blocks on`), and gating check. Omit this section for single-agent work.
- **Verification**: led by each bug's regression test and the command that runs it, then the other exact commands, tests, and observable behavior.

The deliverable is the fix and the test that proves it, not the finding. If a fix step cannot be written because code has not been read, launch read-only `Agent`s in plan mode to read it and return facts with paths, and write the step from their answers before `ExitPlanMode`; the planning session itself reads only the plan, the owner's words and those answers. Phase intermediates may be broken; only the final state must cohere, so skip throwaway shims and interphase adapters.

## A code review re-enters plan mode

When the user reviews code you wrote (inline diff comments, a numbered list, or review-shaped feedback) and re-enters plan mode:

1. **Inspect the cited code and sibling call sites** — read the cited lines with enough surrounding context to understand the issue and check sibling call sites across the module for the same pattern. (Delegate context gathering only if the review spans a very large number of files.)
2. **Draft a new plan, not a code change**, and wait for approval before implementing.
3. **Preserve every comment verbatim** with a short anchor (`#N`, `file:line`, or quote) so the user can scan the plan and confirm nothing was paraphrased or dropped.
4. **Cluster when many** (roughly >5 comments) into themes, extrapolating each rule to sibling call sites with the same issue.
5. **End with a mapping table** (`# | file:line | verbatim | cluster`) tying every comment to a code-grounded fix step in the Approach. Surface any genuinely ambiguous comment via `AskUserQuestion`.

## Questions instead of approval

When the user responds to a plan with questions rather than approval, answer conversationally, surface concrete options via `AskUserQuestion` (or `AskQuestion` in Cursor), and edit the plan only after they choose.

## Cursor (IDE, Cloud Agents, cursor-agent)

Cursor Plan Mode drafts a Markdown plan and waits for explicit user confirmation instead of calling `ExitPlanMode`. Keep the same plan shape, finish code research before presenting the plan, and use `AskQuestion` wherever this skill names `AskUserQuestion`.

For multi-phase dependency graphs or architecture comparisons, publish a companion Cursor Canvas (`WriteCanvas`, using `computeDAGLayout` for phase DAGs). When a code review needs per-item verdicts across many findings, use the `cc-present` MCP App instead of prose lists.
