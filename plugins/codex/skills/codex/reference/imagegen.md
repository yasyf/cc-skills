# Generating Images (`$imagegen`)

Codex ships a built-in `$imagegen` skill backed by a hosted `image_gen` tool (model `gpt-image-2`). Mentioning `$imagegen` anywhere in the prompt loads the skill; it works with non-interactive `codex-ask`.

## Availability

The hosted tool mounts only when Codex is signed in with a ChatGPT plan — check `codex login status`. With API-key auth it never mounts, and Codex will quietly draw a fake image with PIL/ImageMagick instead. `codex-ask` unsets `OPENAI_API_KEY` on logged-in hosts for this reason; hosts without a ChatGPT login (such as Sprites) fall back to API-key auth and never mount `image_gen`.

Use two defenses together:

1. **Pass `--image`** — adds `--disable shell_tool`, so Codex cannot draw or write into the repo; it either calls `image_gen` or reports the tool unavailable.
2. **Ask for an explicit sentinel**: `"If the image_gen tool is unavailable, reply IMAGE_GEN_UNAVAILABLE and stop."`

Generations land in `$CODEX_HOME/generated_images/` (default `~/.codex/generated_images/`). Have the reply list the saved paths, then copy and post-process them locally.

```bash
"${CLAUDE_SKILL_DIR}/../../bin/codex-ask" --image - <<'PROMPT'
Use $imagegen to create a square 1024x1024 logo for [project]: [subject], flat
illustration, bold clean shapes, on a solid bright-green background (it will be
chroma-keyed out locally). If the image_gen tool is unavailable, reply
IMAGE_GEN_UNAVAILABLE and stop. End your reply with the absolute path of the
saved file on its own line.
PROMPT
```

Chroma-key post-processing (reads the path from `REPLY_FILE:`):

```bash
uv run --with pillow "${CODEX_HOME:-$HOME/.codex}/skills/.system/imagegen/scripts/remove_chroma_key.py" \
  --input <saved path> --out assets/logo.png --auto-key border --soft-matte --despill
```

Inspect saved files with `Read` (which renders images) and iterate if needed.

## Model limits

1. **No native transparency** — `gpt-image-2` always paints a background. Generate on a solid chroma-key background and remove it locally with `remove_chroma_key.py`.
2. **Fixed native sizes** — `1024x1024`, `1536x1024` (landscape), `1024x1536` (portrait). For other ratios, compose within a target band and crop locally (`sips -c H W` on macOS or ImageMagick `magick -gravity center -crop`).
3. **Text rendering** — quote exact names and taglines in the prompt.
4. **Style consistency** — generate related assets in one session so palette and style stay aligned.
5. **Fallback CLI for API-key hosts** — `${CODEX_HOME:-$HOME/.codex}/skills/.system/imagegen/scripts/image_gen.py` (uses `OPENAI_API_KEY`) supports explicit sizes and `gpt-image-1.5 --background transparent` directly without a Codex session.
