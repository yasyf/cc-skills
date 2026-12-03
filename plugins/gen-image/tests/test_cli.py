"""CLI: argparse validation, preset prompt assembly, output-name contracts. Zero network —
every command-flow test monkeypatches the api boundary (client/generate/edit)."""

from __future__ import annotations

import sys
from io import BytesIO
from typing import NamedTuple

import genimage
import pytest
from genimage_lib import api, post, presets
from PIL import Image

FLARE = "gpt-image-2.6-flare"

# --- argparse validation ---


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["generate", "--size", "1024x1024", "--out", "x.png"],
        ["generate", "--prompt", "p", "--out", "x.png"],
        ["generate", "--prompt", "p", "--size", "1024x1024"],
        ["logo", "--name", "x", "--out", "x.png"],
        ["logo", "--concept", "c", "--out", "x.png"],
        ["banner", "--name", "x", "--out-dir", "d"],
        ["banner", "--name", "x", "--tagline", "t"],
        ["brand", "--tagline", "t", "--concept", "c"],
    ],
    ids=[
        "no-subcommand",
        "generate-no-prompt",
        "generate-no-size",
        "generate-no-out",
        "logo-no-concept",
        "logo-no-name",
        "banner-no-tagline",
        "banner-no-out-dir",
        "brand-no-name",
    ],
)
def test_missing_required_flags_exit_nonzero(monkeypatch, argv):
    monkeypatch.setattr(sys, "argv", ["genimage.py", *argv])
    with pytest.raises(SystemExit) as exc:
        genimage.main()
    assert exc.value.code == 2


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (
            ["generate", "--prompt", "p", "--size", "1024x1024", "--transparent", "--out", "x.jpg"],
            "--transparent needs a .png or .webp --out (JPEG has no alpha channel)",
        ),
        (["generate", "--prompt", "p", "--size", "1024x1024", "--out", "x.bmp"], "--out must end in"),
        (["logo", "--name", "x", "--concept", "c", "--out", "logo.webp"], "logos stay PNG"),
        (["banner", "--name", "x", "--tagline", "t", "--height", "2048", "--out-dir", "d"], "--height must be"),
        (["brand", "--name", "x", "--tagline", "t"], "--concept is required unless --from-logo"),
    ],
    ids=["transparent-jpeg-out", "bad-out-suffix", "logo-not-png", "height-too-tall", "brand-no-concept"],
)
def test_cross_flag_validation(monkeypatch, capsys, argv, message):
    monkeypatch.setattr(sys, "argv", ["genimage.py", *argv])
    with pytest.raises(SystemExit) as exc:
        genimage.main()
    assert exc.value.code == 2
    assert message in capsys.readouterr().err


def _parse_size(size: str) -> str:
    return genimage._build_parser().parse_args(["generate", "--prompt", "p", "--size", size, "--out", "x.png"]).size


@pytest.mark.parametrize(
    ("size", "message"),
    [
        ("big", "'big' is not WxH, e.g. 1536x1024"),
        ("١٠٢٤x١٠٢٤", "'١٠٢٤x١٠٢٤' is not WxH, e.g. 1536x1024"),
        ("1000x1000", "1000x1000: width and height must both be multiples of 16"),
        ("3856x1296", "3856x1296: each edge must be at most 3840 pixels"),
        ("1296x3856", "1296x3856: each edge must be at most 3840 pixels"),
        ("2048x672", "2048x672: aspect ratio must be between 1:3 and 3:1"),
        ("672x2048", "672x2048: aspect ratio must be between 1:3 and 3:1"),
        ("1024x624", "1024x624: total pixels must be between 655,360 and 8,294,400, got 638,976"),
        ("3840x2176", "3840x2176: total pixels must be between 655,360 and 8,294,400, got 8,355,840"),
    ],
    ids=[
        "not-wxh",
        "non-ascii-digits",
        "edge-not-multiple-of-16",
        "width-over-3840",
        "height-over-3840",
        "wider-than-3-to-1",
        "taller-than-1-to-3",
        "below-min-pixels",
        "above-max-pixels",
    ],
)
def test_size_rejects_each_broken_rule(capsys, size, message):
    with pytest.raises(SystemExit) as exc:
        _parse_size(size)
    assert exc.value.code == 2
    assert f"error: argument --size: {message}\n" in capsys.readouterr().err


@pytest.mark.parametrize(
    "size",
    ["1024x1024", "1536x1024", "1024x1536", "1536x864", "1024x640", "3840x2160", "2160x3840", "3840x1280", "768x2304"],
    ids=[
        "recommended-square",
        "recommended-landscape",
        "recommended-portrait",
        "custom-16-by-9",
        "exactly-min-pixels",
        "exactly-max-pixels-and-max-edge",
        "exactly-max-pixels-portrait",
        "exactly-3-to-1-at-max-edge",
        "exactly-1-to-3",
    ],
)
def test_size_accepts_recommended_and_custom(size):
    assert _parse_size(size) == size


def test_size_strips_leading_zeros():
    assert _parse_size("01024x0864") == "1024x864"


def test_quality_list():
    assert genimage.QUALITIES == ("low", "medium", "high", "xhigh", "max", "auto")


def test_complexity_list():
    assert genimage.COMPLEXITIES == ("low", "medium", "high")


@pytest.mark.parametrize(
    ("flag", "value"),
    [("--quality", "ultra"), ("--quality", "standard"), ("--complexity", "max"), ("--complexity", "auto")],
    ids=["quality-ultra", "quality-legacy-standard", "complexity-max", "complexity-auto"],
)
def test_unsupported_choices_exit_nonzero(monkeypatch, capsys, flag, value):
    monkeypatch.setattr(
        sys, "argv", ["genimage.py", "generate", "--prompt", "p", "--size", "1024x1024", flag, value, "--out", "x.png"]
    )
    with pytest.raises(SystemExit) as exc:
        genimage.main()
    assert exc.value.code == 2
    assert f"argument {flag}: invalid choice: '{value}'" in capsys.readouterr().err


def test_brand_without_key_dies_loudly(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(
        sys, "argv",
        ["genimage.py", "brand", "--name", "x", "--tagline", "y", "--concept", "c", "--out-dir", str(tmp_path)],
    )
    with pytest.raises(SystemExit) as exc:
        genimage.main()
    assert exc.value.code == "ERROR: OPENAI_API_KEY is not set"


def test_brand_from_logo_requires_existing_logo(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)  # must fail on the logo, not the key
    monkeypatch.setattr(
        sys, "argv",
        ["genimage.py", "brand", "--name", "x", "--tagline", "y", "--from-logo", "--out-dir", str(tmp_path)],
    )
    with pytest.raises(SystemExit, match="run without --from-logo first"):
        genimage.main()


# --- preset prompt assembly ---


def test_dark_banner_prompt_matches_brand_pipeline_verbatim():
    """The dark + with_logo assembly must equal repo-bootstrap's original BANNER_PROMPT."""
    expected = (
        'A wide README header banner for the software project "demo". '
        "Very dark background (near #0d1117) with subtle texture. "
        'The project name "demo" in large clean white type on the left, with the '
        'tagline "Does things." in smaller muted type beneath it. The mascot character '
        "from the input image on the right, same flat style. Compose all content "
        "inside the central horizontal band of the image; keep the top quarter and "
        "bottom quarter plain background."
    )
    assert presets.banner_prompt("demo", "Does things.", "dark", with_logo=True) == expected


def test_light_and_dark_banner_prompts_differ_as_specced():
    dark = presets.banner_prompt("demo", "t", "dark", with_logo=False)
    light = presets.banner_prompt("demo", "t", "light", with_logo=False)
    assert "#0d1117" in dark and "white type" in dark
    assert "#ffffff" in light and "dark type" in light
    assert "light background" in light.lower()


def test_banner_prompt_logo_toggle():
    with_logo = presets.banner_prompt("demo", "t", "dark", with_logo=True)
    without = presets.banner_prompt("demo", "t", "dark", with_logo=False)
    assert "input image" in with_logo
    assert "input image" not in without


def test_mascot_prompt_includes_name_and_concept():
    prompt = presets.mascot_prompt("demo", "robot pup")
    assert 'called "demo"' in prompt
    assert "robot pup mascot" in prompt


# --- output-name contracts ---


def test_brand_output_names():
    assert presets.BRAND_OUTPUTS == ("logo.png", "readme-banner.webp", "social-preview.jpg")


def test_variant_filename_mapping():
    assert presets.VARIANT_FILENAMES == {"dark": "banner-dark.webp", "light": "banner-light.webp"}


# --- command flow with the api boundary monkeypatched ---


class Call(NamedTuple):
    endpoint: str
    prompt: str
    size: str
    quality: str
    model: str
    complexity: str | None
    transparent: bool


class _FakeClient:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _png(size: tuple[int, int], *, transparent: bool = False) -> bytes:
    """A flat PNG; transparent ones are clear with an opaque centered square."""
    if transparent:
        image = Image.new("RGBA", size, (0, 0, 0, 0))
        width, height = size
        image.paste((13, 17, 23, 255), (width // 4, height // 4, 3 * width // 4, 3 * height // 4))
    else:
        image = Image.new("RGB", size, (13, 17, 23))
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


@pytest.fixture
def fake_api(monkeypatch):
    """Replace the api boundary with PIL-backed fakes; records every call's arguments."""
    calls: list[Call] = []
    monkeypatch.setenv("OPENAI_API_KEY", "test-key-never-used")

    def _dimensions(size: str) -> tuple[int, int]:
        width, height = size.split("x")
        return int(width), int(height)

    def fake_generate(client, *, prompt, size, quality, model, complexity, transparent=False):
        calls.append(Call("generate", prompt, size, quality, model, complexity, transparent))
        return _png(_dimensions(size), transparent=transparent)

    def fake_edit(client, *, prompt, size, quality, model, complexity, image, transparent=False):
        calls.append(Call("edit", prompt, size, quality, model, complexity, transparent))
        return _png(_dimensions(size), transparent=transparent)

    monkeypatch.setattr(api, "client", lambda: _FakeClient())
    monkeypatch.setattr(api, "generate", fake_generate)
    monkeypatch.setattr(api, "edit", fake_edit)
    return calls


def _run(monkeypatch, argv: list[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["genimage.py", *argv])
    assert genimage.main() == 0


@pytest.mark.parametrize(
    ("argv", "endpoints"),
    [
        (["generate", "--prompt", "p", "--size", "1024x1024", "--out", "{tmp}/art.png"], ["generate"]),
        (
            ["generate", "--prompt", "p", "--size", "1024x1024", "--edit-from", "{tmp}/logo.png", "--out", "{tmp}/a.png"],
            ["edit"],
        ),
        (["logo", "--name", "demo", "--concept", "pup", "--out", "{tmp}/out/logo.png"], ["generate"]),
        (["banner", "--name", "demo", "--tagline", "t", "--out-dir", "{tmp}/out"], ["generate"]),
        (["banner", "--name", "demo", "--tagline", "t", "--logo", "{tmp}/logo.png", "--out-dir", "{tmp}/out"], ["edit"]),
        (["brand", "--name", "demo", "--tagline", "t", "--concept", "pup", "--out-dir", "{tmp}/out"], ["generate", "edit"]),
        (["brand", "--name", "demo", "--tagline", "t", "--from-logo", "--out-dir", "{tmp}"], ["edit"]),
    ],
    ids=["generate", "generate-edit-from", "logo", "banner", "banner-with-logo", "brand", "brand-from-logo"],
)
@pytest.mark.parametrize(
    ("options", "model", "quality", "complexity"),
    [
        ([], api.DEFAULT_MODEL, "high", None),
        (["--model", FLARE, "--quality", "max", "--complexity", "low"], FLARE, "max", "low"),
    ],
    ids=["defaults", "explicit-options"],
)
def test_api_options_reach_every_call_site(
    fake_api, monkeypatch, tmp_path, argv, endpoints, options, model, quality, complexity
):
    (tmp_path / "logo.png").write_bytes(_png((1024, 1024), transparent=True))
    _run(monkeypatch, [arg.format(tmp=tmp_path) for arg in argv] + options)
    assert [call.endpoint for call in fake_api] == endpoints
    assert {(call.model, call.quality, call.complexity) for call in fake_api} == {(model, quality, complexity)}


def test_default_model_is_sunburst():
    assert api.DEFAULT_MODEL == "gpt-image-2.6-sunburst"


@pytest.mark.parametrize("quality", genimage.QUALITIES)
def test_each_quality_reaches_the_api(fake_api, monkeypatch, tmp_path, quality):
    _run(monkeypatch, ["generate", "--prompt", "p", "--size", "1024x1024", "--quality", quality, "--out", str(tmp_path / "a.png")])
    assert fake_api == [Call("generate", "p", "1024x1024", quality, api.DEFAULT_MODEL, None, False)]


@pytest.mark.parametrize("complexity", genimage.COMPLEXITIES)
def test_each_complexity_reaches_the_api(fake_api, monkeypatch, tmp_path, complexity):
    _run(
        monkeypatch,
        ["generate", "--prompt", "p", "--size", "1024x1024", "--complexity", complexity, "--out", str(tmp_path / "a.png")],
    )
    assert fake_api == [Call("generate", "p", "1024x1024", "high", api.DEFAULT_MODEL, complexity, False)]


@pytest.mark.parametrize("transparent", [False, True], ids=["opaque", "transparent"])
def test_generate_writes_png_as_returned(fake_api, monkeypatch, tmp_path, transparent):
    out = tmp_path / "art.png"
    argv = ["generate", "--prompt", "a thing", "--size", "1024x1024", "--out", str(out)]
    _run(monkeypatch, argv + (["--transparent"] if transparent else []))
    assert out.read_bytes() == _png((1024, 1024), transparent=transparent)
    assert fake_api == [Call("generate", "a thing", "1024x1024", "high", api.DEFAULT_MODEL, None, transparent)]


def test_generate_custom_size_reaches_the_api(fake_api, monkeypatch, tmp_path):
    out = tmp_path / "art.png"
    _run(monkeypatch, ["generate", "--prompt", "p", "--size", "1536x864", "--out", str(out)])
    assert fake_api == [Call("generate", "p", "1536x864", "high", api.DEFAULT_MODEL, None, False)]
    with Image.open(out) as image:
        assert image.size == (1536, 864)


@pytest.mark.parametrize(
    ("edit_from", "suffix", "fmt", "endpoint"),
    [
        (False, ".png", "PNG", "generate"),
        (False, ".webp", "WEBP", "generate"),
        (True, ".png", "PNG", "edit"),
        (True, ".webp", "WEBP", "edit"),
    ],
    ids=["generate-png", "generate-webp", "edit-from-png", "edit-from-webp"],
)
def test_generate_transparent_keeps_alpha(fake_api, monkeypatch, tmp_path, edit_from, suffix, fmt, endpoint):
    source = tmp_path / "in.png"
    source.write_bytes(_png((1024, 1024)))
    out = tmp_path / f"art{suffix}"
    argv = ["generate", "--prompt", "p", "--size", "1024x1024", "--transparent", "--out", str(out)]
    _run(monkeypatch, argv + (["--edit-from", str(source)] if edit_from else []))
    assert fake_api == [Call(endpoint, "p", "1024x1024", "high", api.DEFAULT_MODEL, None, True)]
    with Image.open(out) as image:
        assert (image.format, image.mode) == (fmt, "RGBA")
        assert image.getpixel((10, 10))[3] == 0
        assert image.getpixel((512, 512))[3] == 255


def test_generate_edit_from_uses_edits_endpoint(fake_api, monkeypatch, tmp_path):
    source = tmp_path / "in.png"
    source.write_bytes(_png((1024, 1024)))
    out = tmp_path / "art.webp"
    _run(monkeypatch, ["generate", "--prompt", "p", "--size", "1536x1024", "--edit-from", str(source), "--out", str(out)])
    assert fake_api == [Call("edit", "p", "1536x1024", "high", api.DEFAULT_MODEL, None, False)]
    with Image.open(out) as image:
        assert (image.format, image.mode) == ("WEBP", "RGB")
    assert out.stat().st_size < post.MAX_BYTES


def test_logo_preset_writes_quantized_png(fake_api, monkeypatch, tmp_path):
    out = tmp_path / "logo.png"
    _run(monkeypatch, ["logo", "--name", "demo", "--concept", "robot pup", "--out", str(out)])
    assert fake_api == [
        Call("generate", presets.mascot_prompt("demo", "robot pup"), api.LOGO_SIZE, "high", api.DEFAULT_MODEL, None, True)
    ]
    assert Image.open(out).format == "PNG"
    assert out.stat().st_size < post.MAX_BYTES


def test_banner_both_writes_dark_and_light(fake_api, monkeypatch, tmp_path):
    _run(monkeypatch, ["banner", "--name", "demo", "--tagline", "t", "--variant", "both", "--out-dir", str(tmp_path)])
    for name in ("banner-dark.webp", "banner-light.webp"):
        out = tmp_path / name
        assert out.is_file()
        with Image.open(out) as image:
            assert image.format == "WEBP"
            assert image.size == (1536, presets.BANNER_HEIGHT)
        assert out.stat().st_size < post.MAX_BYTES
    prompts = [call.prompt for call in fake_api if call.endpoint == "generate"]
    assert any("#0d1117" in prompt for prompt in prompts)
    assert any("#ffffff" in prompt for prompt in prompts)


def test_banner_with_logo_composes_via_edits(fake_api, monkeypatch, tmp_path):
    logo = tmp_path / "logo.png"
    logo.write_bytes(_png((1024, 1024), transparent=True))
    _run(monkeypatch, ["banner", "--name", "demo", "--tagline", "t", "--logo", str(logo), "--out-dir", str(tmp_path)])
    assert fake_api[0].endpoint == "edit"
    assert "input image" in fake_api[0].prompt
    assert (tmp_path / "banner-dark.webp").is_file()  # dark is the default variant


def test_banner_custom_height(fake_api, monkeypatch, tmp_path):
    _run(monkeypatch, ["banner", "--name", "demo", "--tagline", "t", "--height", "320", "--out-dir", str(tmp_path)])
    with Image.open(tmp_path / "banner-dark.webp") as image:
        assert image.size == (1536, 320)


def test_brand_writes_exact_output_names(fake_api, monkeypatch, tmp_path):
    _run(monkeypatch, ["brand", "--name", "demo", "--tagline", "t", "--concept", "robot pup", "--out-dir", str(tmp_path)])
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(presets.BRAND_OUTPUTS)
    with Image.open(tmp_path / "logo.png") as logo:
        assert logo.format == "PNG"
    with Image.open(tmp_path / "readme-banner.webp") as banner:
        assert banner.format == "WEBP"
        assert banner.size == (1536, presets.BANNER_HEIGHT)
    with Image.open(tmp_path / "social-preview.jpg") as social:
        assert social.format == "JPEG"
        assert social.size == (1536, presets.SOCIAL_HEIGHT)
    for path in tmp_path.iterdir():
        assert path.stat().st_size < post.MAX_BYTES
    assert [(call.endpoint, call.transparent) for call in fake_api] == [("generate", True), ("edit", False)]


def test_brand_from_logo_skips_logo_generation(fake_api, monkeypatch, tmp_path):
    (tmp_path / "logo.png").write_bytes(_png((1024, 1024), transparent=True))
    _run(monkeypatch, ["brand", "--name", "demo", "--tagline", "t", "--from-logo", "--out-dir", str(tmp_path)])
    assert [call.endpoint for call in fake_api] == ["edit"]  # no logo generation
    assert (tmp_path / "readme-banner.webp").is_file()
    assert (tmp_path / "social-preview.jpg").is_file()
