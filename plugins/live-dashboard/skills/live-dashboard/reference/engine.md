# What the engine guarantees

- A failing card keeps its last good payload, shows its error, and backs off from twice
  its cadence up to four times it. A rate-limit error waits five minutes.
- A card past twice its cadence without a good run reads "stale since" the second missed
  run; one running past its timeout reads hung. The `dashboard-health` card lists every
  card's state.
- Every card shows the one question it answers under its title.
- On a phone the page is one column of cards, and every table row becomes a stacked
  card with labeled fields, so no table scrolls sideways. Columns a phone does not need
  fold behind a "more" tap on each row.
- A card that reads another card with `ctx.latest` reruns as soon as that card lands its
  first payload, on the server and in `check`, so it never waits a full cadence. After a
  restart, a read of a card served from cache runs that card at once.
- Payloads cache in `cache/<id>.json`, so a restart serves the last good data at once.
- Every payload is scanned before it is served. A value of any env var named like a
  key, token, secret, or password, or a token-shaped string, drops the payload and
  names the variable, never the value.
- A broken `layout.yaml` keeps the last good layout up and shows the defect with its
  line in a strip above the cards.
- Each cited row shows once on the page. Pinned cards claim their cites first, then
  cards in layout order; a later card drops the row and its note says how many moved and
  under which card.
- Every section heading reads "data as of" its oldest card's last good run, so a quiet
  section never passes for a fresh one.
- `check` refuses a section that holds only pinned cards, a section titled like a pinned
  card, and a section or card titled like the page, since each prints one heading twice.
- Source cards drop settled items themselves, so an item leaves the page when its work
  closes, not when someone sweeps it. `reference/keeping-live.md` lists what settles
  each kind.
