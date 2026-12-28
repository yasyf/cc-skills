# Gather guidance

Read this when you settle what the demo shows and how the CLI reaches the render environment.

- **Invoke & payoff** — the one command worth showing, and the distinctive output that is
  the demo's "wow" (also handy as a `Wait` pattern if you pace a slow command with `Wait`).
- **How the CLI reaches the render environment** (pick one):
  - *Published tool* → a container install command, e.g.
    `--install "apt-get update && apt-get install -y httpie"`. The image is
    `debian:stable-slim`, so bring the runtime too for language tools
    (`... && apt-get install -y python3-pip && pip3 install --break-system-packages <pkg>`).
  - *This repo's own (unpublished) CLI* → install the runtime via `--install`, then
    install the package from the mounted repo inside a **Hide** block in the tape (the
    repo is mounted at `/work`): `pip3 install --break-system-packages -e /work`,
    `npm link`, `cargo install --path /work`, etc.
  - *Prebuilt linux/amd64 binary* → `--mount-bin ./dist/tool` (must be built for
    linux/amd64 — a macOS build gives `exec format error` in the container).
  - *Native Linux x86_64 host* → nothing; evp uses the host PATH directly.
- **Story & look** — 2–4 beats (setup hidden → action → payoff). Optionally a theme
  (`evp themes` lists them), dimensions, font size.
