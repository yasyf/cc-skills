# Cursor (IDE, Cloud Agents, cursor-agent)

Invoke `"${CURSOR_PLUGIN_ROOT}/bin/live-dashboard"` when `live-dashboard` is not on `PATH`.

When the viewer is in Cursor IDE or a Cloud Agent without tailnet access to a local HTTP server, run `live-dashboard snapshot --dir D` or `live-dashboard card --dir D ID --json`. Render those cards in a Cursor Canvas (`WriteCanvas`, following the `canvas` skill) as an in-session point-in-time status view.

When a persistent web dashboard is needed from a Cloud Agent, publish the built web view with `cursor-cloud` `publish-app`, keeping the same "Never on the board" secret and data hygiene rules.
