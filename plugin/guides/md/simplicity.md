## Simplicity

The best code is no code. Start from the actual need, design the simplest correct thing from first principles, and delete everything else; never derive a design from the code that is already there.

- **The default change is a deletion.** Add code only when no deletion fixes the bug.
- **Nothing the plan does not name.** No marker, registry, table, state, retry, wait, gate or fallback the approved plan lacks. When the plan seems to miss a case, stop and ask the owner.
- **No code for a failure nobody has seen.** One that has happened goes to the owner with its run; a rare one is usually accepted.
- **One mechanism per job.** A second way to decide the same thing is a defect: delete one.
- **A new abstraction is the owner's pick first.** The one worth proposing is the single path everything goes through, which replaces several and deletes more than it adds.
- **Revisit a decision that makes no sense; never patch over it.**
