# Phase 1: Gather

After `live finalize`, use the records in the existing retro directory.
For a retro that did not start live, use `new` from the fast path.

For evidence absent from the records, collect permalinks to incident-channel messages, Datadog notebooks and monitors, pull requests, issues, builds, runs, and images. Prefer a permalink to a pasted claim because the rendered retro can connect the claim to its source.

Fetch missing Datadog snapshots. Repeat `--notebook` and `--monitor` as needed.

```bash
$TOOL evidence fetch <dir> --notebook <id-or-url> --monitor <id-or-url> \
  --from-ssm --ssm-api-key-path <api-key-path> \
  --ssm-app-key-path <app-key-path> --aws-profile <profile> \
  --aws-region <region>
```

The AWS Systems Manager Parameter Store paths come from the caller. The AWS profile and region do too; the plugin supplies no credential path or cloud default.

For each missing Slack snapshot, generate a skeleton from its permalink, fill `messages[]` from the agent's Slack results, record any removals in `redactions[]`, register the file, and validate the set.

```bash
$TOOL evidence slack new --permalink <url> --channel-name <name> [--thread]
$TOOL evidence slack check <dir>
```

Copy publishable screenshots into `evidence/images/`. Give every image useful alt text and a caption backed by a cause or window.
