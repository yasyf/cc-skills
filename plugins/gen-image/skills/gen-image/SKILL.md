---
name: gen-image
description: Generate project images — mascot logos, README banners (dark/light variants), GitHub social-preview cards, and arbitrary illustrations — via the OpenAI Images API, compressed locally to under 1 MiB. Use when asked to generate a logo, mascot, banner, hero image, social card, brand images, or any illustration for a repo, docs site, or profile; also invoked by repo-bootstrap and gh-profile for their image phases.
---

# Generate Project Images

Generate brand and illustration images through one CLI; all post-processing
(center-crops, format choice, <1 MiB compression) happens locally. The whole
skill is driven by a single command:

```bash
GENIMAGE="uv run ${CLAUDE_PLUGIN_ROOT}/skills/gen-image/scripts/genimage.py"
$GENIMAGE generate | logo | banner | brand [flags]
```

## 1 — Resolve the API key

Every subcommand needs `OPENAI_API_KEY`. Resolve it in order:

1. Already in the environment — use it.
2. 1Password: `export OPENAI_API_KEY=$(op read "op://OpenClaw/OpenAI API Key/notesPlain")`
3. Neither works — ask the user for a key, or use the codex fallback below.

The script never prompts; without a key it dies with
`ERROR: OPENAI_API_KEY is not set`.

**No key at all?** Use the **codex** skill's "Generating Images ($imagegen)"
workflow instead — it needs codex signed in with a ChatGPT plan, no API key.
You still own placement, naming, and the compression conventions below
(codex's output is raw; run it through `sips`/Pillow per that skill's notes).

**Exit criteria:** `OPENAI_API_KEY` exported, or the codex fallback chosen.

## 2 — Generate

Every subcommand takes the same three API options:

| Flag | Values | Default |
|---|---|---|
| `--model` | any Images API model id | `gpt-image-2.6-sunburst` |
| `--quality` | `low`, `medium`, `high`, `xhigh`, `max`, `auto` | `high` |
| `--complexity` | `low`, `medium`, `high` — planning before rendering, separate from quality | omitted: the model's default (`high` on Sunburst) |

| To | Run | Read first |
| --- | --- | --- |
| Render any prompt or size | `$GENIMAGE generate` | [subcommands.md](reference/subcommands.md#generate--raw-primitive-any-prompt-any-valid-size) when you set `--size`, `--transparent`, `--edit-from` or `--out` |
| Make a mascot logo | `$GENIMAGE logo` | [subcommands.md](reference/subcommands.md#logo--mascot-preset) when you pick its concept |
| Make a README banner | `$GENIMAGE banner` | [subcommands.md](reference/subcommands.md#banner--readme-banner-preset) when you set `--variant`, `--height` or `--logo` |
| Make logo, banner and social card | `$GENIMAGE brand` | [subcommands.md](reference/subcommands.md#brand--full-pipeline-logo--banner--social-card) when you need its output files or re-run with `--from-logo` |
| Fix a failed run or off-spec image | the same command | [troubleshooting.md](reference/troubleshooting.md) when a command exits non-zero or an image misses its spec |

**Exit criteria:** the command exited 0 and printed every output path.

## 3 — Review with Read

**View every output with Read** (it renders images) and judge: is the mascot
on concept? Is the in-image name/tagline text exactly right? Is the
composition centered? On a miss, re-run with a refined `--concept`/`--prompt`;
wrong text usually fixes itself on a regeneration (accuracy varies per
attempt — always quote the exact strings in the prompt). Never ship an image
you haven't looked at.

**Exit criteria:** every generated file viewed and on-spec.

## Conventions

- Every preset output, and every `generate` output ending in `.webp` or
  `.jpg`, is lossy-compressed locally to **under 1 MiB** — quantized PNG
  logos, quality-stepping WEBP banners, JPEG social cards. Small enough for
  jj's snapshot limit and GitHub's upload caps, visually identical for flat
  illustration. A `generate` `.png` is written as returned with no size cap,
  so give anything headed for a repo a `.webp` or `.jpg` `--out`.
- Logos stay **PNG** (Great Docs logo auto-detection matches only svg/png);
  banners are **WEBP**; social cards are **JPEG**.
- Generate related images in one run — or chain them with `--edit-from` /
  `--logo` — so the character and palette stay consistent.

## Calling from other skills

repo-bootstrap and gh-profile invoke this skill instead of bundling image
code. Exact invocations and the files that come back:

| Caller | Invocation | Files written |
|---|---|---|
| repo-bootstrap (brand images) | `$GENIMAGE brand --name N --tagline "T" --concept "C" --out-dir docs/assets` | `docs/assets/logo.png`, `docs/assets/readme-banner.webp`, `docs/assets/social-preview.jpg` |
| repo-bootstrap (re-run) | `$GENIMAGE brand --name N --tagline "T" --from-logo --out-dir docs/assets` | banner + social regenerated; existing logo reused |
| gh-profile (hero banner) | `$GENIMAGE banner --name LOGIN --tagline "T" --variant both --out-dir assets` | `assets/banner-dark.webp`, `assets/banner-light.webp` |

These filenames are a contract — callers reference them in READMEs and verify
steps. Never rename the outputs.
