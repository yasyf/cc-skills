#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx", "pillow"]
# ///
"""gen-image CLI — one entry point for the whole skill.

    genimage.py generate --prompt P --size WxH [--transparent] [--edit-from IMG] --out PATH
    genimage.py logo     --name N --concept C --out PATH
    genimage.py banner   --name N --tagline T [--logo IMG] [--variant dark|light|both] [--height H] --out-dir DIR
    genimage.py brand    --name N --tagline T --concept C [--from-logo] --out-dir DIR

Every subcommand also takes [--model M] [--quality Q] [--complexity C]. The model
defaults to gpt-image-2.6-sunburst, quality to high, and complexity to the model's
own default (high on Sunburst).

generate is the raw primitive: one prompt, one image (--transparent requests a
transparent background; --edit-from switches to the edits endpoint with an input
image). --size takes 1024x1024, 1536x1024, 1024x1536, or a custom WxH whose edges
are multiples of 16 and at most 3840, with an aspect ratio between 1:3 and 3:1
and 655,360 to 8,294,400 total pixels. logo and banner are presets built on it.
brand is the full pipeline repo-bootstrap uses: mascot logo, 1536x512 README
banner, and 1536x768 social card composed from the same character via the edits
endpoint. Preset outputs and generate's .webp/.jpg outputs are compressed
locally to under 1 MiB; generate writes a .png as returned, with no size cap.
Requires OPENAI_API_KEY.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from genimage_lib import api, post, presets

SIZE_RE = re.compile(r"([0-9]+)x([0-9]+)")
SIZE_EDGE_MULTIPLE = 16
SIZE_MAX_EDGE = 3840
SIZE_MAX_RATIO = 3
SIZE_MIN_PIXELS = 655_360
SIZE_MAX_PIXELS = 8_294_400
QUALITIES = ("low", "medium", "high", "xhigh", "max", "auto")
COMPLEXITIES = ("low", "medium", "high")
GENERATE_SUFFIXES = (".png", ".webp", ".jpg", ".jpeg")
JPEG_SUFFIXES = (".jpg", ".jpeg")


def _size(value: str) -> str:
    match = SIZE_RE.fullmatch(value)
    if not match:
        raise argparse.ArgumentTypeError(f"{value!r} is not WxH, e.g. 1536x1024")
    width, height = int(match[1]), int(match[2])
    if width % SIZE_EDGE_MULTIPLE or height % SIZE_EDGE_MULTIPLE:
        raise argparse.ArgumentTypeError(f"{value}: width and height must both be multiples of {SIZE_EDGE_MULTIPLE}")
    if max(width, height) > SIZE_MAX_EDGE:
        raise argparse.ArgumentTypeError(f"{value}: each edge must be at most {SIZE_MAX_EDGE} pixels")
    if max(width, height) > SIZE_MAX_RATIO * min(width, height):
        raise argparse.ArgumentTypeError(f"{value}: aspect ratio must be between 1:3 and 3:1")
    if not SIZE_MIN_PIXELS <= width * height <= SIZE_MAX_PIXELS:
        raise argparse.ArgumentTypeError(
            f"{value}: total pixels must be between {SIZE_MIN_PIXELS:,} and {SIZE_MAX_PIXELS:,}, "
            f"got {width * height:,}"
        )
    return f"{width}x{height}"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="genimage.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)

    api_options = argparse.ArgumentParser(add_help=False)
    api_options.add_argument(
        "--model", default=api.DEFAULT_MODEL, help=f"Images API model id (default {api.DEFAULT_MODEL})"
    )
    api_options.add_argument("--quality", default="high", choices=QUALITIES)
    api_options.add_argument(
        "--complexity",
        choices=COMPLEXITIES,
        help="planning effort before rendering; omitted, the model uses its default (high on Sunburst)",
    )

    gen = sub.add_parser("generate", parents=[api_options], help="raw primitive: one prompt, one image")
    gen.add_argument("--prompt", required=True, help="full prompt text")
    gen.add_argument(
        "--size",
        required=True,
        type=_size,
        help="WxH: 1024x1024, 1536x1024, 1024x1536, or custom (edges multiples of 16, at most 3840, "
        "aspect 1:3 to 3:1, 655,360 to 8,294,400 pixels)",
    )
    gen.add_argument(
        "--transparent", action="store_true", help="transparent background; needs a .png or .webp --out"
    )
    gen.add_argument("--edit-from", type=Path, metavar="IMG", help="input image; switches to the edits endpoint")
    gen.add_argument(
        "--out", type=Path, required=True, help=".png written as returned; .webp/.jpg re-encoded under 1 MiB"
    )

    logo = sub.add_parser("logo", parents=[api_options], help="mascot preset: transparent quantized PNG under 1 MiB")
    logo.add_argument("--name", required=True, help="project name")
    logo.add_argument("--concept", required=True, help='mascot concept, e.g. "robot pup"')
    logo.add_argument("--out", type=Path, required=True, help="output path (must end in .png)")

    banner = sub.add_parser(
        "banner", parents=[api_options], help="README banner preset: dark/light/both WEBP under 1 MiB"
    )
    banner.add_argument("--name", required=True, help="project or profile name")
    banner.add_argument("--tagline", required=True, help="one-line description")
    banner.add_argument("--logo", type=Path, metavar="IMG", help="existing logo; composes via the edits endpoint")
    banner.add_argument("--variant", default="dark", choices=("dark", "light", "both"))
    banner.add_argument("--height", type=int, default=presets.BANNER_HEIGHT, help="banner height (default 512)")
    banner.add_argument("--out-dir", type=Path, required=True)

    brand = sub.add_parser(
        "brand", parents=[api_options], help="full pipeline: logo.png + readme-banner.webp + social-preview.jpg"
    )
    brand.add_argument("--name", required=True, help="project name")
    brand.add_argument("--tagline", required=True, help="one-line description")
    brand.add_argument("--concept", help='mascot concept, e.g. "robot pup" (required unless --from-logo)')
    brand.add_argument(
        "--from-logo",
        action="store_true",
        help="reuse the existing logo.png and regenerate only banner + social card",
    )
    brand.add_argument("--out-dir", type=Path, default=Path("docs/assets"))

    return parser


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(path)


def _require_file(path: Path) -> bytes:
    if not path.is_file():
        sys.exit(f"ERROR: {path} not found")
    return path.read_bytes()


def cmd_generate(args: argparse.Namespace) -> int:
    edit_from = _require_file(args.edit_from) if args.edit_from else None
    with api.client() as client:
        if edit_from is not None:
            raw = api.edit(
                client,
                prompt=args.prompt,
                size=args.size,
                quality=args.quality,
                model=args.model,
                complexity=args.complexity,
                image=edit_from,
                transparent=args.transparent,
            )
        else:
            raw = api.generate(
                client,
                prompt=args.prompt,
                size=args.size,
                quality=args.quality,
                model=args.model,
                complexity=args.complexity,
                transparent=args.transparent,
            )
    suffix = args.out.suffix.lower()
    if suffix == ".webp":
        raw = post.reencode_under_limit(raw, "WEBP", transparent=args.transparent)
    elif suffix in JPEG_SUFFIXES:
        raw = post.reencode_under_limit(raw, "JPEG")
    _write(args.out, raw)
    return 0


def cmd_logo(args: argparse.Namespace) -> int:
    with api.client() as client:
        raw = api.generate(
            client,
            prompt=presets.mascot_prompt(args.name, args.concept),
            size=api.LOGO_SIZE,
            quality=args.quality,
            model=args.model,
            complexity=args.complexity,
            transparent=True,
        )
    _write(args.out, post.encode_logo(raw))
    return 0


def cmd_banner(args: argparse.Namespace) -> int:
    variants = ("dark", "light") if args.variant == "both" else (args.variant,)
    logo = _require_file(args.logo) if args.logo else None
    with api.client() as client:
        for variant in variants:
            prompt = presets.banner_prompt(args.name, args.tagline, variant, with_logo=logo is not None)
            if logo is not None:
                source = api.edit(
                    client,
                    prompt=prompt,
                    size=api.BANNER_SOURCE_SIZE,
                    quality=args.quality,
                    model=args.model,
                    complexity=args.complexity,
                    image=logo,
                )
            else:
                source = api.generate(
                    client,
                    prompt=prompt,
                    size=api.BANNER_SOURCE_SIZE,
                    quality=args.quality,
                    model=args.model,
                    complexity=args.complexity,
                )
            band = post.crop_band(source, args.height)
            _write(args.out_dir / presets.VARIANT_FILENAMES[variant], post.encode_under_limit(band, "WEBP"))
    return 0


def cmd_brand(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    logo_path = args.out_dir / presets.BRAND_LOGO
    if args.from_logo and not logo_path.is_file():
        sys.exit(f"ERROR: {logo_path} not found — run without --from-logo first")

    with api.client() as client:
        if args.from_logo:
            logo = logo_path.read_bytes()
            if len(logo) >= post.MAX_BYTES:
                logo_path.write_bytes(post.encode_logo(logo))
                print(logo_path)
        else:
            logo = api.generate(
                client,
                prompt=presets.mascot_prompt(args.name, args.concept),
                size=api.LOGO_SIZE,
                quality=args.quality,
                model=args.model,
                complexity=args.complexity,
                transparent=True,
            )
            logo_path.write_bytes(post.encode_logo(logo))
            print(logo_path)

        source = api.edit(
            client,
            prompt=presets.banner_prompt(args.name, args.tagline, "dark", with_logo=True),
            size=api.BANNER_SOURCE_SIZE,
            quality=args.quality,
            model=args.model,
            complexity=args.complexity,
            image=logo,
        )

    _write(args.out_dir / presets.BRAND_BANNER, post.encode_under_limit(post.crop_band(source, presets.BANNER_HEIGHT), "WEBP"))
    _write(args.out_dir / presets.BRAND_SOCIAL, post.encode_under_limit(post.crop_band(source, presets.SOCIAL_HEIGHT), "JPEG"))
    return 0


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "generate":
        if args.out.suffix.lower() not in GENERATE_SUFFIXES:
            parser.error("--out must end in .png, .webp, .jpg, or .jpeg")
        if args.transparent and args.out.suffix.lower() in JPEG_SUFFIXES:
            parser.error("--transparent needs a .png or .webp --out (JPEG has no alpha channel)")
        return cmd_generate(args)
    if args.command == "logo":
        if args.out.suffix.lower() != ".png":
            parser.error("--out must end in .png (logos stay PNG)")
        return cmd_logo(args)
    if args.command == "banner":
        if not 0 < args.height <= 1024:
            parser.error("--height must be between 1 and 1024 (the banner source is 1536x1024)")
        return cmd_banner(args)
    if args.command == "brand":
        if not args.from_logo and not args.concept:
            parser.error("--concept is required unless --from-logo")
        return cmd_brand(args)
    return 2  # unreachable: subparser is required


if __name__ == "__main__":
    sys.exit(main())
