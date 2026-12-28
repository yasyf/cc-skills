# Failure handling

- **`cookies` says to run `cookiesync auth` first** (`abwc-seed` relays it and exits
  non-zero) — the cached key's TTL expired and the call couldn't prompt. Run the
  `cookiesync auth --reason "…"` from step 2, then re-run `abwc-seed`.
- **No cookies for a host** — `cookies` prints a next-step line for it and `abwc-seed`
  relays it. When the line names a profile, such as `chrome:Profile 1 holds 12`,
  re-run `abwc-seed` with the `--browser` and `--profile` it names. When it says to
  sign in, do **Log in and retry** (below). Never go around it by reading another
  browser's files.
- **App loads but a cross-host call is unauthorized** (the page renders but its API
  requests 401) — you probably missed a host in step 3. Re-run `abwc-seed` with that
  host added.
- **Every `ab` call takes about 10s and warns `is 1Password locked?`** — without
  `--local` or `--bridge`, `ab` resolves the Browserbase key through `op read`, which
  stalls while 1Password is locked. `ab` gives up after 10s and falls back to the
  local browser. Unlock 1Password, or pass `--local` (or `--bridge`) on every call.
  Read each call's own exit status: `"$ab" … | tail` reports `tail`'s status, so a
  timed-out call reads as a success.
- **Daemon wedged — commands on one session hang or fail `Resource temporarily
  unavailable (os error 35)`** — the agent-browser daemon for that session is stuck.
  `abwc-seed` releases its own FIFO on exit, so a seed no longer leaves a reader
  blocked. Try `"$ab" close` for that session. If that hangs too, carry on under a
  fresh `--session <name>` and report the stuck daemon's pid to the user
  (`agent-browser session list`, then `ps`). Never `pkill` or `kill` it: other agents'
  sessions share the same binary.
- **Clicks, presses, and mouse input do nothing after a key press** (`eval` and `fill`
  still work) — agent-browser 0.38's `press` floods macOS Chrome with phantom keydowns
  (vercel-labs/agent-browser#2053). `"$ab" --local`/`--bridge` `press <key>` routes
  around it; a raw `agent-browser press`, or `keyboard type` text holding a newline or
  tab, still sets it off. `"$ab" reload` or navigate to stop the flood.

- **Browserbase renders logged-out** — cookies and web storage were seeded, but a
  seeded cookie can still be an **expired** desktop session: do **Log in and retry**
  once. If that doesn't fix it, the site rejects Browserbase's cloud IP, or its login
  lives in **IndexedDB** (which Browserbase can't restore). `"$ab" close` to release
  the cloud session, then re-run step 3 forcing local — `abwc-seed --local`, then
  `--local` on every later call.
- **Loaded but still logged out** (step 4) — first suspect the desktop session itself
  (logged out, or expired since those cookies were written): do **Log in and retry**
  once. If a fresh login doesn't fix it, the login isn't in cookies *or*
  localStorage/sessionStorage, so it's **IndexedDB-based auth** (e.g. Firebase), which
  `cookiesync` can't capture. Fall back to the live import — a live browser reads
  IndexedDB natively: quit the browser and `"$ab" --local --profile "<Profile>" open
  "$U1"`, or start it with `--remote-debugging-port=9222` then
  `"$ab" --local --auto-connect state save ./s.json`.
- **Touch ID denied / cancelled** — re-run `cookiesync auth`. The prompt may have been
  routed to another machine; make sure the user approves it there.

## Log in and retry

The guided fix when the root cause is a missing or stale desktop session — the branches
above that suspect one route here. Run it **once**, then return to the sending branch's
deeper diagnosis.

1. **Open the site for the user** in their own desktop browser — the primary URL, not a
   guessed login path (the site redirects to its own login/SSO entry):

   ```bash
   open "$U1"
   ```

   The user signs in with Chrome or Arc on this Mac, the browsers `cookiesync` reads,
   in its **primary profile** (what first-run registration tracks); a next-step line
   names any other Chrome or Arc profile that holds the site. If a separately-gated
   additional host is the problem, `open` that host too.

2. **Tell them, then block.** Ask the user to sign in until the site shows them logged
   in, and wait on explicit confirmation — `AskUserQuestion` with options like **Done** /
   **Can't right now**. Don't poll or assume; on "can't", skip the retry and report. The
   exchange also buys the browser time to flush the fresh cookies to disk — don't race
   it.

3. **Re-seed and reload.**
   - **Local:** `"$ab" close` (with `--local` if you forced it), then re-run step 3
     whole. Closing first matters: `state load` overlays a live session; it doesn't
     clear the logged-out visit's leftover cookies/sessionStorage.
   - **Browserbase:** re-run `abwc-seed` as-is against the live session — `cookies set`
     overwrites same-name cookies and the seeding ends in a reload. Don't `"$ab"
     close`; that releases the cloud session.

   If the retry's seeding asks for `auth` again, the key TTL lapsed while the user
   logged in — re-run the `cookiesync auth --reason "…"` from step 2, then continue.

4. **Verify again** (step 4). If it's still logged out after a fresh login, don't loop;
   take the sending branch's next diagnosis (unregistered browser/profile, Browserbase
   IP, IndexedDB).
