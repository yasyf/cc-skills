---
name: cli-demo
description: Generate an animated SVG terminal demo of a CLI using evp — write a .tape, render it, inspect the keyframes, and refine in a loop until it looks good. Use when the user asks to "make/record a terminal demo of <cli>", wants an "animated SVG/GIF demo of a command", a "VHS-style terminal recording", or a demo GIF/SVG for a README. Renders natively on Linux x86_64 and via Docker (linux/amd64) on macOS/ARM.
allowed-tools: Bash, Read, Write, Edit
---
# CLI Demo (evp)

Produce a polished **animated SVG** of a CLI in action, and iterate until it looks
good. Under the hood this drives [`evp`](https://github.com/HalFrgrd/evp): you write a
`.tape` script, render it, look at still keyframes, and refine. It is a **loop**, not a
one-shot — most demos take a few passes.

Two facts shape the workflow: evp ships only a Linux x86_64 binary, so on macOS/ARM the
render runs inside a `linux/amd64` Docker container (handled for you by `evp-run.sh`);
and evp runs the demoed command inside its **own** embedded shell, so the CLI must be
present there — on the host PATH natively, or installed into the container.

## 1 — Gather guidance

Settle these before writing a tape (ask the user what you can't infer — never guess the
install command):

Read [gather-guidance.md](reference/gather-guidance.md) when you settle the invoke and payoff, how the CLI reaches the render environment (`--install`, a Hide-block install from `/work`, `--mount-bin`, or the native host PATH), and the story and look.

## 2 — Resolve evp

The plugin's `SessionStart` hook pre-fetches the binary, and `evp-run.sh` downloads it
lazily if needed, so you usually don't touch this. To get the path directly:

```bash
EVP="$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/install-binary.sh")"   # prints abs path
```

## 3 — Write the tape

Set up the working dir and copy the template:

```bash
mkdir -p .cli-demo
cp "${CLAUDE_PLUGIN_ROOT}/skills/cli-demo/assets/demo.tape.tpl" .cli-demo/demo.tape
```

Read [write-tape.md](reference/write-tape.md) before you edit `.cli-demo/demo.tape`: the template conventions, the evp grammar gotchas (one key per line, `Wait` limits, allowed `Output` and `Screenshot` formats), and sane defaults.

## 4 — Render

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/evp-run.sh" .cli-demo/demo.tape \
  --install "<container install command>"
```

Omit `--install` on a native Linux host or when using `--mount-bin <path>`. Add
`--workdir <dir>` if the demo shouldn't run from the repo root. The first Docker render
builds and **caches** the base image plus a per-install demo image (slow under
emulation); subsequent renders reuse them, so the inspect-and-refine loop is fast.

## 5 — Inspect

You can't watch an animated SVG, so inspect the stills and the file:

```bash
ls -la .cli-demo/demo.svg          # produced? reasonable size?
```

Read [inspect.md](reference/inspect.md) when you check the rendered keyframes and metrics: the checklist for setup leakage, a payoff that actually ran, truncation, the held last frame, duration and SVG size.

## 6 — Refine & repeat

Edit **only the tape** (the install/image is cached, so re-renders are quick) and re-run
step 4. Loop until the checklist passes — cap at ~4–5 iterations, then present the best
result and name any residual issues rather than looping forever on slow rebuilds.

## 7 — Deliver

- The deliverable: `.cli-demo/demo.svg`. Offer to copy it somewhere durable (e.g.
  `docs/demo.svg`) and to wire it into the README.
- An inline preview by `Read`-ing the final keyframe (`f3.png`) — an animated SVG can't
  render inline.
- One line of stats: duration · dimensions · file size.
- The tape path, so the user can hand-tweak and re-render with `evp-run.sh`.

Offer to add `.cli-demo/` to `.gitignore` (keep only the exported SVG). On Windows, run
inside WSL2 with Docker — there is no native path.

Plugin updates reach consumers only on a `plugin.json` version change; CI autobumps content-only pushes.
