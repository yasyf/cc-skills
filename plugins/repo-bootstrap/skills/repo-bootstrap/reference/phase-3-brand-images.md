# Phase 3 — Brand images (mascot + banner + social card)

Every repo gets three generated brand assets, produced by the **`gen-image`
skill's** brand pipeline — apply that skill for this phase; it owns the image
CLI, API-key resolution, model choice, and compression. If the gen-image plugin
is not installed, install it from this marketplace (`gen-image@skills`,
marketplace `yasyf/cc-skills`) or apply the **No brand images** escape hatch.

- `docs/assets/logo.png` — square 1024x1024 mascot character, transparent
  background. With feature `docs`, Great Docs auto-detects it as the navbar logo
  and favicon — zero config (`reference/docs-site.md`). Stays PNG: Great Docs
  detection only matches svg/png.
- `docs/assets/readme-banner.webp` — wide 1536x512 dark banner: project name and
  tagline on the left, the same mascot on the right. The scaffolded README
  already references it.
- `docs/assets/social-preview.jpg` — 1536x768 (2:1) social card from the same
  banner generation; Phase 6 uploads it as the repo's GitHub social preview
  (GitHub accepts only PNG/JPG/GIF under 1 MB there — hence JPEG).

gen-image compresses every output to under 1 MiB locally — small enough for
jj's snapshot limit and GitHub's upload cap.

Default-on for every layer. Skip only when the user declines or gen-image's key
resolution comes up empty (its SKILL.md owns the chain) — then apply the **No
brand images** escape hatch instead of leaving a dangling README reference.

Pick the mascot concept first: a cute character that puns on the project's name or
purpose (a crab for a fleet tool, an octopus for an orchestrator). Then invoke the
gen-image skill's `brand` pipeline from the repo root:

```
brand --name PROJECT_NAME --tagline "DESCRIPTION" --concept "MASCOT_CONCEPT" \
  --out-dir docs/assets
```

It generates the mascot first, composes the banner from it so the character
matches, writes all three files above, and prints every output path.

**View all three files with Read** — re-run with a refined `--concept` if the
mascot misses, or regenerate if the in-image name/tagline text is wrong. On a
re-run where all three files already exist, skip unless the user asked for a
regeneration. Retrofitting a repo that already has a logo but no social card?
Re-run with `--from-logo` — it reuses the existing `logo.png` and regenerates
only banner + social card (`--concept` not needed).

**Exit criteria:** `docs/assets/logo.png` (square, transparent),
`docs/assets/readme-banner.webp` (1536x512), and `docs/assets/social-preview.jpg`
(1536x768) exist and look right when viewed with Read — or the escape hatch was
applied and the README banner line removed.
