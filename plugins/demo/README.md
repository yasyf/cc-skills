# demo

A reviewer trusts a change they have watched work. `demo` decides whether a short video would show a reviewer something the diff cannot, records it once the PR is open, attaches it where the repo keeps recordings, and keeps one live cc-ui page per project with that video, numbered steps to try it, an architecture diagram, and a card for each PR. The demo follows the PR and never holds it open or unmerged.

## Install

```text
/plugin marketplace add yasyf/cc-skills
/plugin install demo@skills
```

Prerequisites:

- `gh`, signed in, to edit PR bodies and to upload recordings in a repo that names a host
- `agent-browser` with `ffmpeg` to film browser flows; the `cli-demo` plugin to film terminal flows
- The `cc-present` plugin to show a project's page on a board, or `ccu` when the work runs under it
- The `cc-notes` plugin to keep each page's source document between sessions

## Use it

After opening a PR that adds a visible feature, ask:

```text
Record a demo of the filter bar and attach it to the PR
```

`demo` films the feature from its first action to the visible result. In a repo that names an attach command or host, it uploads the file there and links it from the PR body's Show me section; in one that names none, the file stays local, the project's demo page shows it, and Show me says so.

When a feature spanning several PRs becomes usable, ask:

```text
Put together a demo page for the runs-list filters
```

`demo` composes a cc-ui page with the latest video, a "Try it" path, a diagram of how the parts connect, and the PRs as change cards, stores its source in cc-notes, and opens it with `cc-present show`. Each later PR in the project updates the page when it lands.

## What's inside

| Component | Kind | What it does |
| --- | --- | --- |
| `demo:demo` | Skill | Triggers on PR bodies for changes with visible behavior, on opened or merged PRs for them, on a project's first usable state, and on requests for a demo, video, walkthrough, or how to try something. It decides whether the change is demonstrable, records and attaches the video, and builds or updates the project's demo page. |

Part of [cc-skills](../../README.md).
