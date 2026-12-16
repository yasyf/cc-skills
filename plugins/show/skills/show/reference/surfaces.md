# Surface mechanics

One section per surface. The dispatch table in SKILL.md decides which one you're
in; this file is how to execute it well.

## cc-ui page

1. Write the bare document, `{title, summary, glance, blocks}`, to a file.
   cc-ui's README and the cc-ui plugin's skill give each kind's fields; pick
   the kind that draws the content (a `compare` for two options, a `diagram`
   for an architecture, a `chart` for numbers, a `path` for steps to follow, a
   `custom` applet for something the reader should play with) over prose in a
   `text` block.
2. Run `cc-present show <file>` and give the reader the `url:` it prints, or
   the `tailnet:` link for a reader on another device. It opens the page, or
   adds it to the board the session already has open without touching the
   verdicts there, and serves any local image or video the document names.
3. Running it again on the same file updates the page in place, so a page that
   tracks live work stays one link.

A page is right when the content fits cc-ui's kinds. A bespoke visual design
those kinds cannot draw goes to an Artifact page.

## Static Artifact page

1. Load `artifact-design` (Skill tool) before writing any HTML — it calibrates
   treatment (utilitarian vs editorial) and carries the token-system process.
2. Write the page to your scratchpad, then publish with the Artifact tool.
3. Constraints that bite: the CSP blocks every external host, so inline all
   CSS/JS and embed assets as data URIs; style both light and dark themes; wide
   content scrolls inside its own `overflow-x: auto` container, never the body.
4. Keep the `<title>` and favicon stable across redeploys — users find the tab
   by them. Redeploying the same file path updates the same URL.
5. Charts and dashboards: load `dataviz` as well, and give the numbers the same
   design care as the type.

A page is right when the human reads and reacts in chat. The moment they must
act per item, move up to a board.

## Cursor Canvas (`WriteCanvas`)

Cursor's equivalent of the Static Artifact page for Cursor IDE and Cloud Agents:

1. Read the `canvas` skill before authoring a `.canvas.tsx` module — it sets the
   visual kit, layout helpers (`computeDAGLayout`), and bundling rules.
2. Call `WriteCanvas` with `title` for a new canvas or `canvas_id` to update an
   existing one in place, and link the returned URL in chat.
3. Reserve Canvas for durable, read-only deliverables the human revisits or
   shares — reports, comparisons, walkthroughs, and data visualizations. When
   the human must approve, reject, or pick per item, step up to `cc-present`.

## cc-present live board

Owned end to end by the `cc-present:present` skill — trigger it and follow its
loop: compose typed blocks, serve them with `start --doc`, share the printed
URL, watch the event stream, answer feedback with `reply` and patch blocks live
with `update-block`, then drain the round with `outcomes` and `close`. What
matters at dispatch time:

- The document is typed JSON blocks: section, card, approval, choice, input,
  markdown, code, diff, image, table, progress. Never hand-written HTML.
- Human verdicts and agent content live in separate lanes — redrafting a card
  never clobbers a decision already made on it.
- The loop is live: a rejected draft becomes an in-place redraft in the open
  tab. Do not park waiting for clicks; keep working and react to events.
- The board clamps long prose and rewards short option labels, one-line hints,
  and card summaries — the density rules live in the present skill.
- In Cursor IDE, the `cc-present` MCP App renders the same typed blocks inline
  in chat. On Cursor Cloud Agents, the `cc-present` daemon mirrors the board to
  Slack and routes clicks back through the steer API. When neither is
  configured, render the content in `WriteCanvas` and collect choices with
  `AskQuestion`.

## AskUserQuestion / AskQuestion

- Use `AskUserQuestion` in Claude Code and `AskQuestion` in Cursor.
- One call, up to four questions, each with 2–4 concrete options; batch related
  decisions instead of serializing them across turns.
- Recommend by putting the favored option first and suffixing "(Recommended)".
- Use option previews when the choices are visual (mockups, code variants) in
  Claude Code.
- Right for one decision the work is blocked on. Wrong for per-item review of a
  list — that's a board — and wrong for anything the user already decided.

## Chat prose

Still the best surface for a direct answer, a short causal explanation, or a
verdict with its reasoning. If you're formatting more than a screen of structure
into markdown — tables of options, numbered candidate lists, findings with
per-item asks — you've left prose territory; go back to the dispatch table.
