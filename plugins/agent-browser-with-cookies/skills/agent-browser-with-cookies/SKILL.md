---
name: agent-browser-with-cookies
description: Run AUTHENTICATED agent-browser automation against one or more sites by reusing your existing local browser login — stream those sites' cookies straight out of the local browser store (one Touch ID tap via the `cookiesync` CLI and its resident daemon) into a fresh agent-browser session, then do the task. Use when a browser task needs you to be logged in (dashboards, gated pages, account settings, an app that calls a separate API host, "do X on <site> as me", "use my session/cookies") and the user is already signed in via their desktop browser. macOS; authorized local use on the user's own machine.
allowed-tools: Bash(cookiesync:*), Bash(bash:*), Bash(open:*), Bash(brew install:*), Read
effort: medium
---

# agent-browser-with-cookies

Authenticated browser automation without re-logging-in or disturbing the user's
running browser. This skill pulls the cookies for one or more sites out of the local
browser store via the `cookiesync` CLI and streams them straight into an isolated
`agent-browser` session, then hands off to the normal `agent-browser` skill for the
task itself.

It's authorize once (`cookiesync auth`, one Touch ID tap), then one `abwc-seed` call
streams the sites' cookies **and web storage** (localStorage/sessionStorage) into the
session. The payload never lands on disk. Every browser command — launch, seed,
verify, task, cleanup, recovery — goes through **`ab`**, the plugin's universal entry
point; never call `agent-browser` raw.

## One site's cookies: one call

When a task needs a site's cookies and no browser, this is the whole job:

```bash
cookiesync cookies https://app.slack.com --format playwright
```

It reads the registered Chrome and Arc profiles on this Mac and prints a Playwright
`storageState`; `--format header`, `netscape` or `json` print the other shapes. It
reads no other Mac: `--host <host>`, as `cookiesync browser ls` prints it, reads that
host's registered browsers instead. When a URL gets no cookie, a stderr line says what
to do next:

- `…; chrome:Profile 1 holds 12: run cookiesync cookies --browser chrome --profile "Profile 1" <url>`:
  an untracked profile on this Mac holds the site. Run that command.
- `…: sign in at <url> in Chrome or Arc on <host>, then run this again`: no profile on
  this Mac holds it. Do **Log in and retry** (below).

When no URL gets a cookie, the command exits 1 with those lines. That is the answer:
never read, copy or `sqlite3` a browser's `Cookies` file, look in another browser, or
ask another Mac for its whole profile to find the site some other way.

## Tools

Read a page only when its row applies.

| To | Run | Read first |
| --- | --- | --- |
| Run an authenticated browser task | `cookiesync auth --reason "<truthful verb phrase>"`, then `ab="${CLAUDE_PLUGIN_ROOT}/bin/ab"`, `"${CLAUDE_PLUGIN_ROOT}/bin/abwc-seed" "$U1" "$U2" …`, `"$ab" snapshot -i`, the task as `"$ab" …`, `"$ab" close` | [run-procedure.md](reference/run-procedure.md#procedure) before step 1 of any browser run: parse, authorize, seed, verify, task, clean up |
| Install or start `cookiesync` | `brew install --cask yasyf/tap/cookiesync`, then `cookiesync install` | [run-procedure.md](reference/run-procedure.md#prerequisites) when `cookiesync` is missing or its daemon is not running |
| Drive a throwaway local Chrome that cookiesync seeds | `"$ab" --bridge open "$U1"`, `--bridge` on every later call | [bridge-mode.md](reference/bridge-mode.md) before you pass `--bridge` |
| Recover from a failed seed, a logged-out page, a hang, a 1Password stall or dead clicks | as the matching branch says | [failure-handling.md](reference/failure-handling.md) when any step errors, hangs, or lands on a login page; never `pkill` or `kill` a stuck daemon |
| Have the user sign in, then re-seed | `open "$U1"` | [failure-handling.md](reference/failure-handling.md#log-in-and-retry) when a next-step line says to sign in or `abwc-seed` exits 3 |
| Seed several hosts, fan out parallel agents, pick a browser or profile, or pin the requestor | `abwc-seed --session <slug> <host>`, `--browser <b> --profile <p>`, `--host <host>` | [notes.md](reference/notes.md) when the task touches more than one host, runs parallel agents, runs outside Claude Code, or a second Touch ID tap appears |
