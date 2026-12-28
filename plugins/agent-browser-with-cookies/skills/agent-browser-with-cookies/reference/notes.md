# Notes

- **Multiple domains:** pass every host the task touches to one `abwc-seed` call — it
  merges them into a single seeding pass. Reach for this when an app calls a separate
  API host, or you read from a second dashboard. One `auth`, one seed, one session;
  you still `open` only the primary URL.
- **Parallel per-host fan-out:** when N independent hosts are each their own task
  (reading a balance from each of N dashboards), a coordinator primes once with one
  `cookiesync auth --reason` naming every host, then each parallel agent runs step 3
  with its own session name — `abwc-seed --session <slug> <host>`, the same
  `--session <slug>` on every later `"$ab"` call, ending with `"$ab" close --session
  <slug>` (an unclosed Browserbase session lingers for its full timeout). The shared
  grant (**One session, one tap**, below) keeps the whole fan-out at one tap; the
  override suffixes the requestor identity, so slugs need only be unique among this
  session's agents. The boundary with merging: merge co-dependent origins of one flow
  (an app plus its API host, an SSO chain); fan out hosts that stand alone, even when
  one request names them together.
- The stream carries plaintext session tokens — cookies **and** localStorage/
  sessionStorage (a Playwright `storageState` over a FIFO locally; a cookie header
  plus per-origin `storage set` calls in Browserbase mode). It goes process-to-process
  (never a file on disk), and `cookiesync` keeps the raw values out of its own logs.
- `cookiesync auth` is the one Touch ID consent checkpoint: the daemon caches the Safe
  Storage key for a short TTL so `cookies` calls inside that window need no further
  prompt. If nothing is primed yet and the session is live, the seeding call itself
  costs the one tap.
- The Touch ID prompt is a per-task consent checkpoint, not a hardware binding of the
  key. Your `--reason` shows verbatim, so the user approves an informed, task-specific
  request — keep the reason short and honest.
- `--reason` is capped at 160 characters and silently truncated in the dialog. A host
  list that won't fit: name the count and kind instead ("balances + status from 9
  airline and bank sites").
- **One session, one tap:** every `cookiesync` call in a Claude Code session shares
  one Touch ID grant — the CLI derives the requestor from the session — so `auth`
  (step 2), `abwc-seed` (step 3), and any retries cost one tap total. A second tap
  means a different requestor (new session, `COOKIESYNC_REQUESTOR` set) or an
  expired key TTL.
- **Outside Claude Code:** pin the requestor inline on every call —
  `COOKIESYNC_REQUESTOR="agent-browser · $(id -un)" cookiesync auth --reason "…"` —
  an export in a separate step doesn't persist across steps.
- **Cookie headers:** `"$ab" cookies set --curl <file>` imports a cURL dump, JSON
  array, or bare `Cookie` header in every mode, `/dev/stdin` included, even though
  agent-browser's `cookies --help` leaves it out.
- **Browsers:** `abwc-seed` unions this Mac's registered browsers. `--browser
  chrome|arc --profile <p>` reads one profile and `--host <host>` another Mac's
  registered browsers; it passes either to every `cookiesync cookies` call it makes.
  `--profile` requires `--browser`.
