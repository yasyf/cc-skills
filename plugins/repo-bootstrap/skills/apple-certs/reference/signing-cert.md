# Developer ID signing certificate

Read this when you mint, renew, verify or stash the Developer ID Application certificate.

## 1. Generate the CSR (private key stays local)

The private key is generated locally and never travels — only the CSR goes to the portal, and Apple issues a certificate for the key you kept. For a renewal, pass the existing key with `--key` instead of minting a new one, so the fresh cert pairs with the key already stashed.

- `gen-csr.sh --out-dir ./devid --common-name "Developer ID Application" [--email you@example.com]`
- Outputs `developer-id.key` (mode 0600 — KEEP LOCAL, never upload) and `developer-id.csr` (upload to the portal).
- Apple sets the certificate's real subject from the account; the CSR subject is cosmetic. Key type is fixed at RSA 2048 (the Developer ID requirement).

## 2. Portal cert flow (via agent-browser-with-cookies)

Authenticated navigation is the `agent-browser-with-cookies` skill's job: authorize with a truthful `--reason` (e.g. "download a Developer ID certificate"), seed `developer.apple.com`, and drive the portal on the user's existing login. Never automate the sign-in itself — a dead session is a return-early condition (§7), not something to script around.

- Primary URL (`U1`): `https://developer.apple.com/account/resources/certificates/add`
- Navigation: Certificates → **+** → **Developer ID Application** (under "Software") → upload `developer-id.csr` → **Download** the issued `.cer`.
- Seed only `developer.apple.com` for this flow; verify you land authenticated (an account affordance), not the Apple ID sign-in page.
- Navigate by **visible text / ARIA role + a snapshot**, never by guessed coordinates (see §7 UI drift).

## 3. Assemble the full-chain p12

The full three-cert chain is load-bearing. A p12 missing the root or intermediate still signs cleanly and `codesign --verify` passes — the failure surfaces at exec, where the signed binary dies with SIGKILL (exit 137) because its designated requirement can't be satisfied without the anchor chain. That's the quill incident, and `check-p12-chain.sh` exists so it can't recur.

- `assemble-p12.sh --cert ./DeveloperID_Application.cer --key ./devid/developer-id.key --out ./developer-id.p12 [--password PW]`
- Fetches + SHA-256-pins Apple Root CA + Developer ID intermediate (G1 `https://www.apple.com/certificateauthority/DeveloperIDCA.cer`, G2 `https://www.apple.com/certificateauthority/DeveloperIDG2CA.cer`, root `https://www.apple.com/appleca/AppleIncRootCertificate.cer`), picks the intermediate the leaf actually chains through, and re-opens the p12 to assert exactly 3 certs before writing.
- If `--password` is omitted a strong one is generated and printed — store it as `MACOS_SIGN_PASSWORD`.
- Offline self-check: `assemble-p12.sh --self-test` (dummy PKI; accepts a 3-cert p12, rejects a leaf-only one).

## 4. Verify the signing identity

Prove the p12 signs before it ever reaches CI. The verifier imports it into a throwaway keychain — the login keychain is never touched — signs a scratch binary, and verifies strictly; a p12 that passes here works in the release workflow's import step.

- `verify-signing-identity.sh --p12 ./developer-id.p12 --password "$MACOS_SIGN_PASSWORD"`
- Runs `check-p12-chain.sh`, imports into a throwaway keychain, lists the identity (`security find-identity -v -p codesigning`), signs a scratch binary, and runs `codesign --verify --strict`. The keychain is deleted on exit.
- `-v` lists only trusted identities: a real Developer ID cert appears; an untrusted/self-signed one does not (`CSSMERR_TP_NOT_TRUSTED`).

## 5. Stash the signing secrets (op item create + set-release-secrets.sh)

The p12 and its password land in 1Password exactly once; every repo that needs them pulls from there via the sibling script. Rotating the cert means updating one item, not chasing N repos' secrets.

- Base64 the p12: `base64 -i ./developer-id.p12` produces the `MACOS_SIGN_P12` value.
- `op item create` (Password item) storing the base64 p12 as `op://<VAULT>/MACOS_SIGN_P12/credential`, and the export password as `op://<VAULT>/MACOS_SIGN_PASSWORD/credential` (default vault `OpenClaw`).
- Push to a repo: `${CLAUDE_PLUGIN_ROOT}/skills/repo-bootstrap/scripts/set-release-secrets.sh <owner>/<repo>` (idempotent; `--vault` to override; `-n` dry-run).
