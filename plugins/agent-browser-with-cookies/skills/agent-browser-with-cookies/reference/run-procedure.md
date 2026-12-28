# Authenticated session procedure

Read this when you launch an authenticated browser session.

## Prerequisites

- **`cookiesync` on `PATH`.** The plugin's `Setup` hook installs it on
  `claude --init`; otherwise `brew install --cask yasyf/tap/cookiesync`, then a
  one-time `cookiesync install` starts the resident daemon that caches the Safe
  Storage key for a short TTL after a Touch ID tap. No preflight check needed —
  `auth` and `cookies` failures name the fix in their error text.
- **macOS.**
- **The user is signed in via their desktop browser** to the site(s) you'll
  automate. First run auto-registers each installed browser's primary profile —
  no manual `browser add` needed.

## Procedure

1. **Parse the request** into the **primary** URL (`U1`, the page you'll open) plus any
   **additional** hosts the task touches (`U2`, `U3`, … — e.g. a separate API host the
   app calls, or a second dashboard you read from), and the task. Usually there's just
   one URL. If the task doesn't actually require being logged in, just use the
   `agent-browser` skill.

2. **Authorize.** This is the step that prompts (Touch ID):

   ```bash
   cookiesync auth --reason "<verb phrase: what you'll do>"
   ```

   One tap primes **every** registered browser — the Touch ID sheet names them all
   (e.g. "Chrome + Arc"). **Always pass `--reason`** as a concise, truthful verb
   phrase for the task you're about to do — it surfaces **verbatim** in the dialog
   the user approves, so it must accurately describe the action (e.g.
   `--reason "post a release-announcement tweet"`). The tap caches the key for a
   short TTL; subsequent `cookies` calls within that window need no further prompt.

   With no live local session, the daemon **routes the prompt to a live peer Mac** —
   wait for the approval to come back. That Mac's console may show one named consent
   sheet the first time; approving grants about an hour of silent access.

3. **Launch the authenticated session.** `ab` picks the backend itself: Browserbase
   (one keepAlive cloud session per agent session, reconnected across calls) when its
   key resolves, the local stealth Clark browser otherwise. `--local` anywhere forces
   local. `--session <name>` (both commands; `AB_SESSION` env works too, the flag
   wins) names a separate per-agent session — carry it on **every** later `"$ab"`
   call, `close` included (**Parallel per-host fan-out**, Notes). Seed with the
   shipped helper, listing **every** host the task touches, primary URL first. It
   ends on the primary URL:

   ```bash
   ab="${CLAUDE_PLUGIN_ROOT}/bin/ab"
   "${CLAUDE_PLUGIN_ROOT}/bin/abwc-seed" "$U1" "$U2" …
   ```

   `abwc-seed` streams cookies **and** localStorage/sessionStorage process-to-process:
   locally a merged Playwright `storageState` over a short-lived FIFO plus a per-origin
   sessionStorage pass; on Browserbase (which ignores `--state`) per-host cookie
   headers plus per-origin `storage set` calls, ending in a reload. `cookiesync` emits
   the union across this Mac's registered browsers, newest cookie wins. Pass
   `--browser <b> --profile <p>` to read the one profile a next-step line names, or
   `--host <host>` to read another Mac's browsers, which seeds no web storage. The
   helper relays cookiesync's skip warnings and next-step lines on stderr and exits
   non-zero when no host got a cookie, when
   the payload was bad (usually `cookies` wanting `auth` — re-run step 2, then re-run
   it) or, on Browserbase, when any seeding step failed (a summary line counts them).
   It exits **3** when the primary URL lands on a login or SSO page: no browser
   cookiesync read holds a session for that host, and its stderr names the host, the
   Mac, and the registered profiles to sign in with. Relay that line to the user and
   go to **Log in and retry**.
   Single site: just `"$U1"`. Other domains' cookies activate when navigation reaches
   them.

   **IndexedDB can't be restored** in either mode — `cookiesync` can't capture it and
   agent-browser has no IndexedDB primitive. A site whose login lives only there needs
   the live-import fallback under **Failure handling**.

4. **Verify auth.** `"$ab" snapshot -i` (and/or `"$ab" get url`) — confirm you landed
   on the app, **not** a login/SSO page. Look for an account/avatar affordance. If it
   looks logged-out, see **Failure handling** — most often **Log in and retry**.

5. **Do the task**, running every command as `"$ab" …` (defer to the `agent-browser`
   skill for command mechanics; substitute `"$ab"` for `agent-browser` throughout).

6. **Clean up.** `"$ab" close` — same `--session <name>` if you launched with one —
   closes the local session, or releases the Browserbase keepAlive session (which
   otherwise lingers until it times out). Always end a run with it.
