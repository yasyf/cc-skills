# Ship details

Read this when ship refuses, the PR is already open, one submit creates several PRs, or the work spans more than one PR.

Write the title to a one-line file beside the body file and pass `--pr-title-file`, never an inline `--pr-title`. A worktree-isolated agent's Bash sandbox refuses any argument that pairs a quote with the word git or a shell name, such as `GitHub's ... git`, and a title in a file never reaches the command line. Ship takes the commit subject from that title and the commit body from the PR body, so `-m` is needed only for a subject that differs from the title.

`--no-watch` because ship's built-in watch blocks until CI concludes — right when you're waiting, wrong when the watch is about to be handed off. Ship owns PR create-and-update in every lane: a hand-rolled `gh pr create` alongside it produces a PR the gt lane cannot reconcile with its own stack.

On a PR that is already open, ship warns and keeps the title and body it has, so an amendment carries neither flag, and a PR whose text should change takes `--replace-pr-text`.

On the gt lane one submit can create several PRs, and every PR in the submit that has no body yet gets one. `--pr-title-file` and `--pr-body-file` repeat and scope by branch (`--pr-body-file <branch>=<path>`; a bare value applies to the tip); `ccx vcs lane --json` is what tells you which downstack PRs are bodyless.

A refusal is information, not a retry: `nothing to commit` means a prior ship already landed this; ship replays a gt `needs_restack` itself. When ship still refuses because a branch is off its parent or trunk moved, run `ccx vcs stack submit` (or hand the refusal verbatim to the stack's owner when another lane owns it), then re-run ship.

## One stack per session

Related work from one session goes in one chained stack, never independent
siblings off trunk — even when the diffs are provably disjoint. "The files
don't overlap" is not a reason to split: siblings erase the review order a
chain states, and forfeit the mid-stack machinery — one restack carries an
amend through every branch above it, where siblings each rebase alone.
Chain in dependency order, what consumes above what it consumes; a lane
still in flight goes at the tip, so the finished branches below it never
get re-rebased under its churn. Mechanics in
[reference/stack.md](stack.md).

A PR is a feature-sized unit of work. Follow-ups, fixes, and review
responses are commits on the open PR, never a stacked child. Ship them with
`ccx vcs ship`, adding `--amend` to fold into its commit or `--tip-only`
when only a stack's tip changed. Stack only when a parent must land before
other work can proceed, or when review needs the split. Push at coherent
checkpoints, never per edit, because each push supersedes the running
build and reruns CI and the review bots. Still push within the hour,
since origin is the backup.
