"""api: the request each endpoint builds, captured by an httpx MockTransport. Zero network."""

from __future__ import annotations

import base64
import json
from email.parser import BytesParser
from email.policy import HTTP

import httpx
import pytest
from genimage_lib import api

IMAGE = b"returned-image-bytes"
INPUT_IMAGE = b"input-image-bytes"
FLARE = "gpt-image-2.6-flare"

OPTION_CASES = [
    pytest.param(api.DEFAULT_MODEL, None, False, {}, id="default-model-opaque"),
    pytest.param(api.DEFAULT_MODEL, None, True, {"background": "transparent"}, id="default-model-transparent"),
    pytest.param(FLARE, None, True, {"background": "transparent"}, id="chosen-model-transparent"),
    pytest.param(api.DEFAULT_MODEL, "low", False, {"complexity": "low"}, id="complexity-low"),
    pytest.param(
        FLARE, "high", True, {"complexity": "high", "background": "transparent"}, id="chosen-model-complexity-transparent"
    ),
]


def _capturing_client(requests: list[httpx.Request]) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"data": [{"b64_json": base64.b64encode(IMAGE).decode()}]})

    return httpx.Client(base_url=api.API_BASE, transport=httpx.MockTransport(handler))


def _multipart(request: httpx.Request) -> dict[str, tuple[str | None, bytes]]:
    header = b"Content-Type: " + request.headers["content-type"].encode() + b"\r\n\r\n"
    message = BytesParser(policy=HTTP).parsebytes(header + request.content)
    return {
        part.get_param("name", header="content-disposition"): (part.get_filename(), part.get_payload(decode=True))
        for part in message.iter_parts()
    }


@pytest.mark.parametrize(("model", "complexity", "transparent", "extra"), OPTION_CASES)
def test_generate_payload(model, complexity, transparent, extra):
    requests: list[httpx.Request] = []
    with _capturing_client(requests) as client:
        result = api.generate(
            client,
            prompt="a fox",
            size="1536x864",
            quality="xhigh",
            model=model,
            complexity=complexity,
            transparent=transparent,
        )
    assert result == IMAGE
    [request] = requests
    assert (request.method, request.url.path) == ("POST", "/v1/images/generations")
    assert json.loads(request.content) == {
        "model": model,
        "prompt": "a fox",
        "size": "1536x864",
        "output_format": "png",
        "quality": "xhigh",
        **extra,
    }


@pytest.mark.parametrize(("model", "complexity", "transparent", "extra"), OPTION_CASES)
def test_edit_payload(model, complexity, transparent, extra):
    requests: list[httpx.Request] = []
    with _capturing_client(requests) as client:
        result = api.edit(
            client,
            prompt="a fox",
            size="1536x1024",
            quality="max",
            model=model,
            complexity=complexity,
            image=INPUT_IMAGE,
            transparent=transparent,
        )
    assert result == IMAGE
    [request] = requests
    assert (request.method, request.url.path) == ("POST", "/v1/images/edits")
    fields = {"model": model, "prompt": "a fox", "size": "1536x1024", "output_format": "png", "quality": "max", **extra}
    assert _multipart(request) == {
        **{name: (None, value.encode()) for name, value in fields.items()},
        "image": ("image.png", INPUT_IMAGE),
    }
