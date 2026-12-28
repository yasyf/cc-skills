# The project's demo page

Read this when you build or update a project's demo page.

The page is a cc-ui document (`{title, summary, glance, blocks}`); the kinds and
their fields are in the `ui` pack reference (`cc-present pack list` prints its
path) and in cc-ui's README. A page carries:

- `glance`: where the project stands and what comes next.
- `video`: the latest end-to-end demo, with `chapters` for its steps.
- A `path` block titled "Try it", whose inline `steps` each carry a `label`,
  the URL or command and what to look for in `text`, and an `image` of what
  the reader should see; its first step says who can use it today.
- `diagram`: an `arch` document of the parts and how data moves between them,
  or Mermaid `source` for a flow.
- One `change` card per PR, with its repo, number, status and a `lead` of why,
  what and what it unblocks; its demo goes in the card's `media`.

Reach for any other kind that shows the project better: `before_after` for a
visible change, `chart` for a measured one, `timeline` for its history, or a
`custom` applet for a toy the reader can drive.

```json
{
  "title": "Runs list filters",
  "summary": "Filter the runs list by status, owner and age.",
  "glance": { "tone": "good", "status": "Live on staging", "next": "Saved filters" },
  "blocks": [
    { "kind": "video", "title": "Filtering runs", "src": "./pr-412-filter-bar.webm",
      "chapters": [{ "at": 0, "label": "Open the list" }, { "at": 6, "label": "Filter by owner" }] },
    { "kind": "path", "title": "Try it", "steps": [
      { "label": "Open the runs list", "text": "Open `/runs` as the staging test account." },
      { "label": "Filter by status", "text": "Pick **Failed**: only failed runs remain.",
        "image": { "src": "./failed-filter.png", "alt": "Runs list showing only failed runs" } },
      { "label": "Clear the filter", "text": "The full list returns." } ] },
    { "kind": "diagram", "title": "How a filter reaches the query", "format": "mermaid",
      "source": "flowchart LR\n  A[Filter bar] --> B[URL params] --> C[List API] --> D[(Runs table)]" },
    { "kind": "change", "repo": "acme/app", "number": 412, "title": "Filter bar on the runs list", "status": "Merged", "tone": "good",
      "lead": { "why": "Finding one run meant scrolling.", "what": "Adds status, owner and age filters.", "downstream": "Unblocks saved filters." } }
  ]
}
```

The document is the page's source, kept where the next session finds it: a
cc-notes doc titled "<project> demo page", whose `when` is "a PR for <project>
lands" and whose body is the JSON (`doc_add` once, `doc_edit` on each update,
`doc_search` to find it). To show it, write that JSON to a file and run
`cc-present show <file>`, which opens the page, serves the images and videos
it names from local paths, and prints its link; running it again on the same
file updates the page in place. When the work runs under ccu, `ccu page
<subject> '<json>'` shows it there instead (`--page <id>` revises that page in
place). Give the owner the page's link and the video's link in one line.
