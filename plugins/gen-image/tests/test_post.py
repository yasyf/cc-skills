"""post: offline tests for crop geometry and the size-capped encoders. Pure PIL, no network."""

from __future__ import annotations

from io import BytesIO

import pytest
from genimage_lib import post, presets
from PIL import Image

MARKER = (255, 0, 0)


def _banner_source() -> bytes:
    """A 1536x1024 banner source with a red marker row at the vertical center."""
    image = Image.new("RGB", (1536, 1024), (13, 17, 23))
    for x in range(1536):
        image.putpixel((x, 512), MARKER)
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


@pytest.mark.parametrize(
    ("height", "marker_row"),
    [(presets.BANNER_HEIGHT, 256), (presets.SOCIAL_HEIGHT, 384)],
    ids=["banner", "social"],
)
def test_crop_band_is_centered(height, marker_row):
    band = post.crop_band(_banner_source(), height)
    assert band.size == (1536, height)
    assert band.getpixel((0, marker_row)) == MARKER
    assert band.getpixel((0, marker_row - 1)) != MARKER


def _noise_with_clear_half() -> Image.Image:
    """Worst-case noise on the right half, fully transparent on the left."""
    image = Image.effect_noise((1536, 768), 64).convert("RGBA")
    image.paste((0, 0, 0, 0), (0, 0, 768, 768))
    return image


@pytest.mark.parametrize(
    ("fmt", "transparent", "mode"),
    [("WEBP", False, "RGB"), ("JPEG", False, "RGB"), ("WEBP", True, "RGBA")],
    ids=["webp", "jpeg", "webp-transparent"],
)
def test_encode_under_limit_steps_down_quality(fmt, transparent, mode, monkeypatch):
    image = _noise_with_clear_half()
    at_q92 = BytesIO()
    image.convert(mode).save(at_q92, format=fmt, quality=92)
    monkeypatch.setattr(post, "MAX_BYTES", at_q92.tell())  # force at least one step-down
    encoded = post.encode_under_limit(image, fmt, transparent=transparent)
    assert len(encoded) < at_q92.tell()
    reopened = Image.open(BytesIO(encoded))
    assert (reopened.format, reopened.mode) == (fmt, mode)


@pytest.mark.parametrize("fmt", ["WEBP", "JPEG"])
def test_encode_under_limit_holds_real_limit_for_noise(fmt):
    """Random noise is the worst case for lossy encoders — still lands under 1 MiB."""
    image = Image.effect_noise((1536, 768), 100).convert("RGB")
    encoded = post.encode_under_limit(image, fmt)
    assert len(encoded) < post.MAX_BYTES
    assert Image.open(BytesIO(encoded)).format == fmt


def test_encode_under_limit_exits_when_impossible(monkeypatch):
    monkeypatch.setattr(post, "MAX_BYTES", 100)
    with pytest.raises(SystemExit) as exc:
        post.encode_under_limit(Image.effect_noise((1536, 768), 64), "JPEG")
    assert exc.value.code == "ERROR: could not encode JPEG under 1 MiB even at quality 47"


def _clear_with_opaque_square() -> Image.Image:
    image = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    image.paste((200, 40, 40, 255), (256, 256, 768, 768))
    return image


def _png_bytes(image: Image.Image) -> bytes:
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


@pytest.mark.parametrize(
    ("encode", "fmt"),
    [
        (lambda image: post.encode_under_limit(image, "WEBP", transparent=True), "WEBP"),
        (lambda image: post.reencode_under_limit(_png_bytes(image), "WEBP", transparent=True), "WEBP"),
        (lambda image: post.encode_logo(_png_bytes(image)), "PNG"),
    ],
    ids=["encode-under-limit-webp", "reencode-under-limit-webp", "encode-logo-png"],
)
def test_alpha_survives_post_processing(encode, fmt):
    encoded = encode(_clear_with_opaque_square())
    assert len(encoded) < post.MAX_BYTES
    reopened = Image.open(BytesIO(encoded))
    assert reopened.format == fmt
    rgba = reopened.convert("RGBA")
    assert rgba.getpixel((10, 10))[3] == 0
    assert rgba.getpixel((512, 512))[3] == 255


def test_reencode_under_limit_accepts_bytes():
    encoded = post.reencode_under_limit(_banner_source(), "WEBP")
    assert len(encoded) < post.MAX_BYTES
    assert Image.open(BytesIO(encoded)).format == "WEBP"


def _gradient_logo_png() -> BytesIO:
    image = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    for x in range(256):
        for y in range(256):
            image.putpixel((x + 384, y + 384), (x, y, 128, 255))
    raw = BytesIO()
    image.save(raw, format="PNG")
    return raw


def test_encode_logo_is_quantized_png_under_limit():
    raw = _gradient_logo_png()
    encoded = post.encode_logo(raw.getvalue())
    assert len(encoded) < post.MAX_BYTES
    assert len(encoded) < raw.tell()  # quantization actually shrank it
    reopened = Image.open(BytesIO(encoded))
    assert reopened.format == "PNG"
    converted = reopened.convert("RGBA")
    assert converted.getpixel((0, 0))[3] == 0  # transparency preserved
    assert converted.getpixel((512, 512))[3] == 255


def test_encode_logo_exits_when_still_over_limit(monkeypatch):
    monkeypatch.setattr(post, "MAX_BYTES", 100)
    with pytest.raises(SystemExit, match="still >= 1 MiB"):
        post.encode_logo(_gradient_logo_png().getvalue())
