# Common issues

**`ERROR: OPENAI_API_KEY is not set`**: walk the key chain in step 1; the
script intentionally never prompts.

**`Images API returned 4xx`**: 401 — bad or expired key; 400 mentioning size,
quality, complexity, or background — the chosen `--model` lacks that option;
drop the flag or use the default model; 429 — the env key
may be billing-capped; prefer the 1Password key over a stale env var.

**`quantized logo is N bytes, still >= 1 MiB`**: the mascot came out
photographic or noisy — regenerate with "flat illustration, bold clean shapes"
wording in the concept.

**`could not encode ... under 1 MiB`**: same cause for banners — regenerate
with a flatter, less textured prompt. A large custom `--size` such as
3840x2160 can exceed 1 MiB as WEBP even at the lowest quality; regenerate at a
smaller `--size`, or write a `.png` `--out`, which skips re-encoding.

**Wrong text in the image**: quote the exact name/tagline strings in the
prompt and regenerate; text accuracy varies per generation.

**`uv: command not found`**: install uv (https://docs.astral.sh/uv/) — the
script declares its own dependencies inline, so uv is the only prerequisite.
