# Resolve the PR and settle a closed one

Read this at attach, before calling any PR merged, closed, or abandoned.

Resolve the slug and PR number from the user's words or the current branch
(`gh pr view --json number,url,title,state,headRefOid`). A merged PR needs
no loop. A closed PR is not yet a verdict: a merge queue squash-merges onto
trunk and closes the PR it landed, so a queue-merged PR reports
`state: CLOSED` with `mergedAt: null` and no merge commit — the state field
alone reads a landed PR as an abandoned one. The landing resolves it: the
squash subject on the base branch, or the queue's "Merged by" line. The
closer actor does not — the queue closes what it drops as well.

```bash
git log --format='%H%x09%s' origin/<base> | grep -E '\(#<pr>\)$'
gh api repos/<owner>/<name>/issues/<pr>/comments --paginate \
  --jq '.[] | select((.body // "") | test("Merged by the \\[?Graphite merge queue"; "i")) | .id'
```

Confirm a queue merge in trunk history, anchored to the subject suffix —
`git log --format='%H%x09%s' origin/<trunk> | grep -E '\(#<pr>\)$'` —
because PR-number mentions in commit bodies false-positive. Either way the
loop is over; report merged or abandoned, never bare "closed". Check out
the PR branch when not already on it (`gh pr checkout <pr>`).
