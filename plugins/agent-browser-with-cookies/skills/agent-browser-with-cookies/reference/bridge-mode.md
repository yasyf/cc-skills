# Bridge mode (`--bridge`)

`--bridge` routes every `ab` call through a **local cookiesync CDP bridge** instead
of Browserbase or the stealth browser. `cookiesync` launches a throwaway Chrome
seeded with only the cookies and storage of the sites you name (one consent tap on
the first open, whose Touch ID sheet names those hosts) and hands `ab` its
token-scoped `ws://` DevTools endpoint; `ab` connects agent-browser to it. Because
the bridge is seeded on the `cookiesync` side, **skip `abwc-seed`** — launch and
drive directly:

```bash
ab="${CLAUDE_PLUGIN_ROOT}/bin/ab"
"$ab" --bridge open "$U1"
"$ab" --bridge snapshot -i    # carry --bridge on every call
"$ab" --bridge close          # closes the session and stops the bridge
```

The first call opens the bridge, so it is `open <url>`: the bridge holds that URL's
cookies, plus those of each `--bridge-url=<url>` on the same call, such as the API
host the app calls. Any other first call fails and opens nothing. A later `open` of a
site the bridge was not seeded with lands logged out: `"$ab" --bridge close`, then
open again naming every site the task needs.

Carry `--bridge` on **every** call, `close` included — same rule as `--local` and
`--session`. The bridge defaults to `chrome:Default`; point it at another browser or
profile with `--bridge=<host:browser:profile>` (e.g. `--bridge=arc:Default`).
`"$ab" --bridge mode` prints `bridge`.

Not driving through `ab`? agent-browser's native `--provider cookiesync` (shipped by
a separate cookiesync-side plugin) is the equivalent one-shot bridge for direct
`agent-browser` callers.
