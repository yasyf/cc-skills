# Cursor Cloud Agents

Inside a Cursor Cloud Agent, where `ManagePullRequest` and `cursor-subscriptions` are present, keep the four mechanical gates and the fix/rebut/ask taxonomy unchanged, and switch the polling loop and write commands:

- Replace `Monitor(pr-poll.sh)` with `cursor-subscriptions`. Call `subscribe_github_pr` for reviews, comments, and merge state and `subscribe_github_ci` for check runs and workflow status so GitHub events wake the agent directly.
- Use `ManagePullRequest` actions (`post_comment`, `resolve_comment`, `update_pr`, `get_ci_status`) for PR writes instead of `gh pr` write commands; commit and `git push` fixes normally on the PR branch.
- Use `AskQuestion` wherever this skill prompts the user with 2–4 options.
- In Cursor IDE and `cursor-agent` on a local checkout without `ManagePullRequest`, resolve `pr-cache.sh` and `pr-poll.sh` from `${CURSOR_PLUGIN_ROOT}/scripts/`.
