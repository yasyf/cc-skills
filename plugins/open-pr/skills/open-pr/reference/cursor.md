# Cursor Cloud Agents

Inside a Cursor Cloud Agent, where `ManagePullRequest` and `cursor-subscriptions` are present, keep the research, template, house-style, and slop-cop passes intact and switch the ship and watch mechanics:

- Create and update PRs with `ManagePullRequest`, never `gh pr create` or `ccx vcs ship` PR creation. Commit on the feature branch, push with `git push -u origin <branch>`, then call `ManagePullRequest` with `action: "create_pr"`, `title`, `body`, `branch_name`, and `base_branch`. For an existing PR, call `action: "update_pr"` and pass `stack_on` when stacking. `ManagePullRequest` honors the repository's source-of-truth forge and records the PR on the agent.
- Skip `open-pr:pr-watcher` and `pr-poll.sh` loops. Subscribe through `cursor-subscriptions` using `subscribe_github_pr` for reviews, comments, and merge state and `subscribe_github_ci` for check runs and workflows, so GitHub events wake the agent without polling.
- Use `AskQuestion` wherever this skill names `AskUserQuestion` — issue-first drafts, `open-pr.on-ready`, and judgment calls.
- In Cursor IDE and `cursor-agent` on a local checkout without `ManagePullRequest`, run the standard `ccx vcs ship` flow above, resolve bundled scripts from `${CURSOR_PLUGIN_ROOT}/scripts/`, and use `AskQuestion` for user prompts.
