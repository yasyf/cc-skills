"""Packaging regression: Grok manifest hooks omit Setup while Claude hooks keep it."""

from __future__ import annotations

import json
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]


def test_grok_manifest_hooks_omit_setup_while_claude_hooks_keep_it() -> None:
    manifest = json.loads((PLUGIN_ROOT / ".grok-plugin" / "plugin.json").read_text())
    grok_hooks_path = (PLUGIN_ROOT / manifest["hooks"]).resolve()
    assert grok_hooks_path.is_relative_to(PLUGIN_ROOT.resolve())
    grok_hooks = json.loads(grok_hooks_path.read_text())["hooks"]
    assert "Setup" not in grok_hooks

    claude_hooks = json.loads((PLUGIN_ROOT / "hooks" / "hooks.json").read_text())["hooks"]
    assert "Setup" in claude_hooks
