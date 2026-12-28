---
name: apple-certs
description: Mint and stash the Apple release credentials a signed-app repo needs — a Developer ID Application signing certificate (local CSR, portal upload via agent-browser-with-cookies, full-chain .p12) and an App Store Connect notary API key — verify the identity actually signs, then push both into 1Password and the repo's GitHub secrets. Use when a signed-app release (release-app.yml / wrap-daemon-bundle) needs MACOS_SIGN_P12 / MACOS_SIGN_PASSWORD / MACOS_NOTARY_* filled, when renewing an expiring Developer ID cert, or when setting up notarization for a new signed macOS app. macOS; you must be signed in to developer.apple.com as the Account Holder.
allowed-tools: Bash(bash:*, openssl:*, security:*, codesign:*, curl:*, gh:*, op:*, base64:*, cookiesync:*, open:*, pkill:*), Read
effort: medium
---

# apple-certs

This skill mints the two Apple release credentials a signed-app repo consumes — a Developer ID Application certificate and an App Store Connect notary API key — proves each actually works, and stashes both where CI can reach them. Portal navigation runs through the `agent-browser-with-cookies` skill on the user's existing desktop session; nothing here automates a login or guesses at the UI.

The moving parts:

- **Two independent flows**, run as needed: (A) the **Developer ID Application signing certificate** (§1–§5) and (B) the **App Store Connect notary API key** (§6). A repo needs both to ship a signed + notarized `.app`.
- **Scripts** (this skill, `${CLAUDE_PLUGIN_ROOT}/skills/apple-certs/scripts/`):
  - `gen-csr.sh` — RSA-2048 key + CSR; key never leaves the machine.
  - `assemble-p12.sh` — full-chain `.p12` (leaf + Developer ID intermediate + Apple Root CA), Apple certs fetched + SHA-256-pinned; `--self-test` proves the guard offline.
  - `check-p12-chain.sh` — the hard full-chain guard (also run standalone).
  - `verify-signing-identity.sh` — throwaway-keychain import + `find-identity` + scratch codesign + `codesign --verify`.
- **Sibling script** (repo-bootstrap skill): `${CLAUDE_PLUGIN_ROOT}/skills/repo-bootstrap/scripts/set-release-secrets.sh <owner>/<repo>` — pushes all six release secrets from 1Password to the repo.
- **Target secrets** (op layout `op://<VAULT>/<NAME>/credential`, default vault `OpenClaw`): `MACOS_SIGN_P12` (base64 full-chain p12), `MACOS_SIGN_PASSWORD`, `MACOS_NOTARY_ISSUER_ID`, `MACOS_NOTARY_KEY_ID`, `MACOS_NOTARY_KEY` (base64 `.p8`). (`HOMEBREW_TAP_TOKEN` is out of scope here.)

## Steps

| To | Run | Read first |
| --- | --- | --- |
| Generate the key and CSR (§1) | `gen-csr.sh --out-dir ./devid --common-name "Developer ID Application"` | [signing-cert.md](reference/signing-cert.md#1-generate-the-csr-private-key-stays-local) for renewal with `--key` and the outputs |
| Get the `.cer` from the portal (§2) | `agent-browser-with-cookies` on `developer.apple.com` | [signing-cert.md](reference/signing-cert.md#2-portal-cert-flow-via-agent-browser-with-cookies) before you open the portal |
| Build the full-chain `.p12` (§3) | `assemble-p12.sh --cert <cer> --key <key> --out ./developer-id.p12` | [signing-cert.md](reference/signing-cert.md#3-assemble-the-full-chain-p12) for the chain, password and `--self-test` |
| Prove the identity signs (§4) | `verify-signing-identity.sh --p12 ./developer-id.p12 --password "$MACOS_SIGN_PASSWORD"` | [signing-cert.md](reference/signing-cert.md#4-verify-the-signing-identity) when a check fails |
| Stash the signing secrets (§5) | `op item create`, then `set-release-secrets.sh <owner>/<repo>` | [signing-cert.md](reference/signing-cert.md#5-stash-the-signing-secrets-op-item-create--set-release-secretssh) for the item paths and flags |
| Create and stash the notary key (§6) | `agent-browser-with-cookies` on `appstoreconnect.apple.com`, then `op item create` | [notary-key.md](reference/notary-key.md) before you generate the key: its `.p8` downloads only once |
| Handle a dead session, UI drift, missing role or the cert cap (§7) | stop and report | [failure-modes.md](reference/failure-modes.md) when the portal blocks a step |

## Hard rules

### Never auto-revoke
- **Never revoke an existing certificate to free a slot.** Revocation invalidates every signature already made with it (shipped, notarized apps break in the field). Revoking is always a human decision, surfaced with the consequence — never an automated step.
