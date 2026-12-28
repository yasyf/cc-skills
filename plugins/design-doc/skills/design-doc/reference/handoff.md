# Phase 6 — Publish and handoff

Stage a clean deploy folder holding only the files meant to ship:

```bash
$TOOL snapshot . --note "<headline>" --item "<one change, for the reader>"
mkdir -p dist
cp design-doc.html dist/index.html
cp registers.json qa-log.json NOTES.md summary.html dist/
cp -R history dist/
```

A doc with a `components/` directory runs `$TOOL build .` first and copies `components.js` too. The site config is an `ai.json` beside `index.html`, or one directory up for a collection, and it switches on two things: the assistant, from `{endpoint, model, key, reasoning?}`, and the GitHub state on every link chip, from `github: {token}`. Either half stands alone, `{"disabled": true}` turns the assistant off, and both halves are written at deploy from secrets and never committed; the token's scopes are in [reference/publish.md](publish.md).

Nothing else ships. The diagram source is in the registers, the PDF button prints the page on the fly through the template's print stylesheet, and the diagram libraries load from a CDN at pinned versions. So `dist/` carries no `sysd.svg`, no PDF, and no vendored code. A doc that kept a hand-drawn diagram (`diagram.kind: "svg"`) copies `sysd.svg` too. The snapshot stamps this publish as a revision; it hashes `summary.html` with the registers, so an edit to the deck is a revision on its own. From the second one onward, a returning reviewer lands directly in the diff against the revision they last read, unchanged content tucked behind a toggle. The note and `--item` bullets are the first thing that reader sees: write them in plain language for someone coming back after days — what changed and what it means for them, never round numbers or register IDs (the diff panel already lists those). The contract with a worked example is in [reference/publish.md](publish.md), and revision prose passes the same voice gate as the doc — `wlm profile list`, style card, adversary critique over the drafted note — before the snapshot is stamped.

Ask the user where it goes, then follow [reference/publish.md](publish.md): local serving is `python3 -m http.server 8641`; public hosting is `wrangler deploy` when authenticated, or `wrangler deploy --temporary`, which returns a claim URL that expires in 60 minutes; hand that to the user immediately. After deploying, one lightweight check (the page loads with the right title) is enough; exhaustive per-asset probing after a confirmed deploy is noise. Add a changelog entry to NOTES.md naming the deploy name and live URL — later register edits redeploy through the same name to the same URL, with the exact sequence in [reference/publish.md](publish.md).

## After it ships

The register keeps recording once the proposal is accepted. Every pull request or issue that carries a decision or retires an open item goes on that entry's `links[]` the moment it opens, with `closes: true` on the open item it retires. A finding fixed by code takes the same link as its row's fifth element. When the pull request merges, set `s: "closed"` on the item, run `$TOOL links <dir> --fetch` so the states GitHub reports are checked against the register, and snapshot, so a returning reader sees what landed. `$TOOL links <dir> --missing` prints the entries still unlinked; it is the to-do list for a session that shipped the code and skipped the link. One link per entry, on the pull request that lands it, and the handle and twin stay as they were: the contract is in [reference/writing.md](writing.md), the field shapes in [reference/schema.md](schema.md).

**Exit criteria:** the user has the URL or serve command; the changelog records what shipped; the revision snapshot is recorded, its note and items having passed the voice gate first; `$TOOL links <dir> --missing` lists nothing the user did not knowingly leave unlinked.
