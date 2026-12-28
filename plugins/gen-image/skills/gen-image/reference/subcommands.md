# Subcommands

Read this when you run a `$GENIMAGE` subcommand beyond its default flags.

## `generate` — raw primitive (any prompt, any valid size)

```bash
$GENIMAGE generate --prompt "..." --size 1536x1024 \
  [--transparent] [--edit-from IMG] [--model M] \
  [--quality low|medium|high|xhigh|max|auto] [--complexity low|medium|high] --out PATH
```

- Generations endpoint by default; `--edit-from IMG` switches to the edits
  endpoint with `IMG` as the input image — use it to keep a character or
  palette consistent across related images.
- `--transparent` asks the chosen model for a transparent background, on
  either endpoint. Pair it with a `.png` or `.webp` `--out`; JPEG has no alpha
  channel, so `.jpg` is refused.
- `--size` takes the recommended 1024x1024, 1536x1024, or 1024x1536, or a
  custom `WxH`: both edges multiples of 16, each edge at most 3840, aspect
  ratio between 1:3 and 3:1, and 655,360 to 8,294,400 total pixels, so
  1536x864 and 3840x2160 both pass. The script rejects a size that breaks a
  rule and names the rule, before any API call.
- `--out` extension picks the encoding: `.png` is written as returned;
  `.webp`/`.jpg` are re-encoded under 1 MiB, and a transparent `.webp` keeps
  its alpha channel.

## `logo` — mascot preset

```bash
$GENIMAGE logo --name PROJECT --concept "robot pup" --out assets/logo.png
```

Square 1024x1024 transparent mascot, quantized to a 256-color PNG under 1 MiB.
Pick a concept that puns on the project's name or purpose (a crab for a fleet
tool, an octopus for an orchestrator).

## `banner` — README banner preset

```bash
$GENIMAGE banner --name PROJECT --tagline "..." \
  [--logo assets/logo.png] [--variant dark|light|both] [--height 512] \
  [--quality low|medium|high|xhigh|max|auto] --out-dir assets
```

Renders a 1536x1024 source per variant, center-crops the middle
1536x`height` band, writes WEBP under 1 MiB:

| `--variant` | Files written | Look |
|---|---|---|
| `dark` (default) | `banner-dark.webp` | near-#0d1117 background, white type |
| `light` | `banner-light.webp` | near-#ffffff background, dark type |
| `both` | both files | pair in a `<picture>` block via `prefers-color-scheme` |

With `--logo`, composition goes through the edits endpoint so the banner's
mascot matches the logo; without it, the banner gets a generic flat motif.

## `brand` — full pipeline (logo + banner + social card)

```bash
$GENIMAGE brand --name PROJECT --tagline "..." --concept "robot pup" --out-dir docs/assets
```

Writes exactly three files into `--out-dir`: `logo.png` (transparent mascot),
`readme-banner.webp` (1536x512), and `social-preview.jpg` (1536x768 — GitHub's
social-preview upload accepts only PNG/JPG/GIF under 1 MB). The mascot is
generated first, then a banner source is composed from it via the edits
endpoint so the character matches, then center-cropped twice. On re-runs,
`--from-logo` reuses the existing `logo.png` (re-encoding it in place if over
1 MiB) and regenerates only banner + social card — `--concept` not needed.
