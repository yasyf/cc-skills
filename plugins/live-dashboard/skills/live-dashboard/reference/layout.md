# The layout

```yaml
title: Chat memory
banner: Stack lands bottom-up once the owner approves.
sections:
  - title: Review
    components:
      - {use: pr-review-queue, id: review, width: 3, with: {parents: {'31055': '31129'}}}
      - {use: landing-preview, id: land-now, pinned: true}
  - title: Live test
    collapsed: true
    components:
      - use: latency-percentiles
        id: bot-latency
        every: 1m
        with: {files: 'timelines/*.timeline.json', deltas_from: origin, deltas_to: [thread, triage]}
```

Every card is one `use:` plus these optional keys:

| Key | Takes |
|---|---|
| `id` | A unique card id; defaults to the `use` |
| `title` | The card's heading; defaults to the component's title |
| `question` | The one question the card answers, shown under its title; defaults to the component's |
| `every` | `15s`, `30s`, `1m`, `2m`, `5m`, `15m`, or `manual`; defaults to the component's cadence |
| `width` | 1, 2, or 3 columns on a wide screen; a phone shows one column |
| `phone` | The table column keys a phone shows on each row; the rest fold behind a "more" tap. Defaults to the columns the component marks for phones |
| `pinned` | `true` lifts the card above every section and notifies on new rows |
| `fold` | `true` shows the card as its item count, tone pills and a tone bar; a click opens the rows across the full width |
| `with` | The component's parameters |

Each parameter binds from `with`, else the `context.json` key of the same name,
else the component's default; a parameter with none of the three is a `check` error
naming the line. Cards with the same `use` and the same bound parameters share one
run.

Built-ins are bare names. `release.*` reads a Platy release pipeline. A pack named in
`context.json` under `packs` registers as `<name>.*`.
This dir's own components register as `local.*`.
