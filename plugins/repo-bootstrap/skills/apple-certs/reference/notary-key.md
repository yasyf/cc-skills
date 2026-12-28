# Notary API key

Read this when you create or stash the App Store Connect notary API key.

## 6. Notary API key flow (App Store Connect)

Notarization uses a credential separate from signing: an App Store Connect API key. The `.p8` private key is offered for download exactly once, at creation — miss it and the key must be recreated.

- URL: `https://appstoreconnect.apple.com/access/integrations/api` (Users and Access → Integrations → App Store Connect API). Seed `appstoreconnect.apple.com` via agent-browser-with-cookies.
- Generate a **Team key** (role: Developer is sufficient for notarization). Capture the **Issuer ID** (page header) and the per-key **Key ID**; **download the `AuthKey_<KEYID>.p8` immediately — it is offered only once.**
- Base64 the key: `base64 -i AuthKey_<KEYID>.p8` produces `MACOS_NOTARY_KEY`. Store `MACOS_NOTARY_ISSUER_ID`, `MACOS_NOTARY_KEY_ID`, `MACOS_NOTARY_KEY` via `op item create`, then `set-release-secrets.sh <owner>/<repo>`.
