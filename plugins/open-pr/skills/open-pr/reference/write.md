# Write the PR

Read this when you write the title, body, and commit messages, and on a repo you don't control.

Title, body, and commit subjects follow the style card at its stated confidence; the PR template, where one exists, is the body's skeleton. When watching the change work would show the reviewer something the diff and the example cannot, load the `demo` skill after ship to film it and add it to the body's example section, before or after the merge; a change a reviewer reads faster than they could watch gets no video. A number wherever an adjective would otherwise grade the change: a reviewer verifies "40ms off cold boot" and discounts "much faster".

<examples>
<example label="oversells">
"This PR massively improves config loading! Now it's way more robust."
Grades itself with adjectives the reviewer can't verify, in delight the format doesn't hold.
</example>
<example label="lands">
"Config loading no longer re-reads the file per key — one read at startup, 40ms off cold boot."
States the change and its measured effect; the reviewer verifies instead of trusting.
</example>
</examples>

The body is prose, so it takes the prose gate before it ships: `slop-cop check "$BODY" --lang=markdown`, triaging the flags rather than accepting all of them.

Commit messages get the same treatment: the card records this repo's subject grammar, its length, and which trailers its own merged commits carry — match those trailers and no others. On a repo whose history has no `Co-Authored-By: Claude` or `Generated with Claude Code`, a trailer announcing the tooling is the single line that makes a careful PR read as automated, and maintainers filter on it; on a repo whose history does carry them, keeping them is the convention.

## Repos you don't control

`github.mine: false` changes the register and adds two passes before writing ([reference/oss.md](oss.md)):

- **The politeness register** — direct about the change, deferential about the decision: numbers carry the claims, the maintainer keeps the calls that are theirs.
- **Standards conformance** — walk `ccx vcs diff` against the guidelines card and the checklist: scope, style, tests, docs, commit hygiene, diff size against the repo's merged-PR norm. Each miss is a fix, or a sentence in the body owning the deviation.
- **Issue-first** — when the guidelines card marks an issue as a hard requirement, search before opening: `gh issue list --repo <slug> --search "<keywords>" --state all`. No match → draft the issue, then put the draft in front of the user with `AskUserQuestion` — open as drafted / edit first / link an existing issue / skip the requirement deliberately — and act on their pick. Opening an issue publishes under the user's name on someone else's project; drafting doesn't.
