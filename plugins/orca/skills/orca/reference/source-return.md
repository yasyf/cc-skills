# VM brief, source return and layout

## Write the complete VM brief

The brief must stand alone inside the VM. Include the exact task and source
scope, requested branch/tag policy, constraints and owner rulings, verification,
output paths, and the source-return contract below. Do not paste a local-only
lane brief unchanged when it assumes local paths, local stack metadata, or
worker PR shipping. Remote workers return source; the root integrates and ships
it. The one exception is a long-running drive's remote builder, which
`drive job launch` starts with a brief that makes it the owner of its PR: it
ships from the VM through the repository's own tooling and reports through
`ask` and `worker_done`.

Prepare copies the complete brief unchanged outside the checkout and records
its absolute VM path, SHA-256, and byte count. The launcher sends only a pointer
telling the worker to read and verify that file.
Never shorten the full brief, invent a receipt, or substitute its local path.

Workers read their Dispatch follow-ups at natural checkpoints and immediately
before completion. They process every row in the returned batch, acknowledge its
`deliveryId` with `check --terminal <their-handle> --ack <delivery-id>`, and then
read the next batch. `replayed:true` means the previous batch is still
unacknowledged. Later guidance stays queued until that batch is acknowledged. After
processing the queued guidance, they send one honest explicit-outcome
`worker_done` and idle.

## Return source for root review

For a source task, leave HEAD at the actual prepared `baseCommit` and source
edits uncommitted. Do not stage, commit, push, open a PR, close the root task,
or clean up resources. Produce a complete patch containing every tracked and
untracked change with file modes, and a strict collection report beside the VM
brief, outside the checkout. Use regular files, not links or an archive.

The report is one JSON document with only these fields:

| Field | Value |
| --- | --- |
| `schemaVersion` | `1` |
| `baseCommit` | Actual prepared checkout commit, unchanged at completion |
| `patch` | Actual absolute patch `path`, lowercase `sha256`, and integer `bytes` |
| `files` | Every changed repository-relative `path` with its actual lowercase `sha256`, or `deleted:true` for a deletion |

Do not put extra provenance keys in this strict report. Report unrun tests and
other task facts through native status/completion. Include real modified paths
and the actual report path in `worker_done` metadata.

The root collects the two named files into a new local directory:

```sh
"<selected-cc-remote>" orca collect "<workspace>" --config "<same-config>" \
  --report-file "<vm-brief-dir>/report.json" \
  --patch-file "<vm-brief-dir>/source.patch" --output "<new-local-directory>"
```

Use the same selected CLI/config as prepare. The collector checks the recorded
runtime, unchanged HEAD, report/patch hashes, and bounded status. It does not
prove patch completeness or correctness. Reconcile all status paths, including
untracked files, with the report and full patch; require no status overflow or
staged diff, and verify returned file hashes in isolated review. Apply the
accepted source in a root-owned checkout and ship through the repository's own
tooling.

## Layout

A prepared VM checkout is the worker's source workspace, not the root's local
worktree. Give each editing lane its own checkout. Keep the brief, report,
patch, and native attempt receipts outside source checkouts. The root
integrates accepted remote patches in an isolated local branch and owns PR
registration, pushes, and queue decisions; the remote source worker does not
inherit a local lane's shipping obligations.
