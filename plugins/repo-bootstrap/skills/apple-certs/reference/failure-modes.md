# Failure modes

Read this when the portal blocks a step.

## 7. Failure modes (return early with findings)

Every branch below ends the same way: stop, report findings with 2-4 concrete options, and let the caller decide. The portal has account-wide blast radius — never improvise around it.

### 2FA / dead session
- When the desktop session is stale or a 2FA challenge blocks navigation, return early; ask the user to sign in to `developer.apple.com` in their desktop browser (agent-browser-with-cookies "Log in and retry"), then re-run.

### UI drift
- When the portal layout has moved, navigate by visible text / ARIA role plus a `snapshot`, capture a screenshot, and report; **never guess-click** coordinates.

### Account Holder requirement + Developer ID cert cap
- Creating a Developer ID Application certificate requires the **Account Holder** role — a Developer/Admin cannot; surface this and stop if the session lacks it.
- Developer ID Application certs are **capped per account** (currently 5). When the cap is hit, surface the existing certs and their expiry and ask how to proceed.
