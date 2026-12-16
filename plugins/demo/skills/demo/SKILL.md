---
name: demo
description: Record a demo video of a change someone can watch work and link it from the change's pull request after the PR is open, never holding the PR open or unmerged for it, and keep one live cc-ui demo page per project, with its latest video, a numbered path to try it, an architecture diagram, and a card for each of its PRs, current as those PRs land. Use when writing a PR body for a change with visible behavior (a screen, a command and its output, a request and its response, a job's effect), after opening or merging such a PR, when a feature or tool spanning several PRs first becomes usable or gains a PR, and when the user asks for a demo, a video, a walkthrough, or how to try something.
allowed-tools: Bash, Read, Write, Edit, Skill
---

# Demo: show the change working

A reviewer trusts a change they have watched work, and the owner of a project
wants one place that shows what it does today and how to try it. So every
change someone can watch gets a short video linked from its pull request, and
every project gets one live page. Both follow the PR: open it, get it reviewed
and merge it on the usual schedule, and attach the demo whenever it is ready,
before or after the merge.

## Which changes get a demo

A change is demonstrable when someone can watch it do something: a screen or
page, a command and its output, an API call and its response, a job and the
effect it leaves. The video shows that behavior.

<examples>
<example label="demonstrable">
"Adds a filter bar to the runs list."
A viewer can watch the filter narrow the list, so the PR gets a video.
</example>
<example label="not demonstrable">
"Moves the runs-list query into its own module."
Nothing anyone sees changes, so the PR's example stays code and gets no video.
</example>
</examples>

## Record it

Film one path from the first action to the visible result, short enough to
watch in full, with a caption or chapter per step when there are several.

| Surface | Recorder |
| --- | --- |
| A page in a browser, local or deployed | `agent-browser record start demo.webm <url>`, drive the page, then `agent-browser record stop` |
| A CLI or terminal flow | the `cli-demo` skill, whose animated SVG links like an image |
| A desktop app or any surface the repo films its own way | the recorder its `AGENTS.md` or PR skill names |

When the repo's CI already records the change, link that recording instead of
filming it again.

A demo link opens without a sign-in, so film a test account and fixture data
only: never production, a real customer's or team's name, a secret, or a
token on screen. A take that hits an error, a refusal or a hang is a bug report:
fix it or report it, then film the working path.

## Attach it to the PR

1. Upload the file with the attach command or to the host that the repo's
   `AGENTS.md` or PR skill names. Where a recording is published is the
   repo's choice, so that is the only place it goes.
2. Put the link on its own line in the body's example section, `## Show me`
   or whichever section the repo's PR template uses to show the change, as a
   bare URL with a caption line under it, so a reader opens it in one click
   and a PR card that embeds that section's media can play it.
3. Edit the body of the open or merged PR in place: `gh pr view <n> --json
   body -q .body > body.md`, add the link, then `gh pr edit <n> --body-file
   body.md`. An attach command that writes the link itself replaces this step.

When the repo names no host, or the change cannot be filmed yet (such as one
not deployed anywhere a recorder can reach), write `Demo owed:` in that section
with what the video will show and what it waits on: a host for the file, or a
place to film it. Keep any recording you made, say where it is in your report,
and leave it unpublished: no release asset, no commit to the branch, no other
upload. Whoever next works on the PR sees what is owed, and replaces the line
with the link once the repo has a host and the video exists.

## Keep the project's demo page

A project is a body of work toward one outcome, such as a feature or a tool,
usually spanning several PRs. Build its page without being asked once the
project first does something a person can try, and update it in the same turn
one of its PRs lands.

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
    { "kind": "video", "title": "Filtering runs", "src": "https://demos.acme.dev/pr-412-filter-bar.webm",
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
