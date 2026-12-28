"""Regression for Grok CLI plugin hook resolution omitting unsupported Setup."""

from __future__ import annotations

import json
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
GROK_MANIFESTS = ("plugin.json", ".grok-plugin/plugin.json", ".claude-plugin/plugin.json")
GROK_EVENTS = {
    "SessionStart",
    "UserPromptSubmit",
    "PreToolUse",
    "PostToolUse",
    "PostToolUseFailure",
    "PermissionDenied",
    "Stop",
    "StopFailure",
    "StopCancelled",
    "Notification",
    "SubagentStart",
    "SubagentStop",
    "SubagentEnd",
    "PreCompact",
    "PostCompact",
    "SessionEnd",
}
GROK_FIELDS = {"type", "command", "args", "url", "timeout", "failClosed", "onFailure", "env"}


def resolve_grok_hooks(plugin_root: Path) -> Path:
    manifest = next(
        json.loads((plugin_root / rel).read_text())
        for rel in GROK_MANIFESTS
        if (plugin_root / rel).is_file()
    )
    assert manifest["name"] == "agent-browser-with-cookies"
    hooks_rel = manifest.get("hooks", "hooks/hooks.json")
    assert isinstance(hooks_rel, str)
    hooks_path = (plugin_root / hooks_rel).resolve()
    assert hooks_path.is_relative_to(plugin_root.resolve()) and hooks_path.is_file()
    return hooks_path


def count_grok_hook_errors(hooks_path: Path) -> int:
    hooks = json.loads(hooks_path.read_text())["hooks"]
    return sum(
        event not in GROK_EVENTS or not handler.keys() <= GROK_FIELDS or handler.get("type") not in {"command", "http"}
        for event, groups in hooks.items()
        for group in groups
        for handler in group["hooks"]
    )


def test_grok_manifest_omits_unsupported_setup_while_preserving_claude_setup(tmp_path: Path) -> None:
    fallback = tmp_path / "plugin"
    (fallback / ".claude-plugin").mkdir(parents=True)
    (fallback / "hooks").mkdir()
    (fallback / ".claude-plugin" / "plugin.json").write_text((PLUGIN_ROOT / ".claude-plugin" / "plugin.json").read_text())
    (fallback / "hooks" / "hooks.json").write_text((PLUGIN_ROOT / "hooks" / "hooks.json").read_text())
    assert count_grok_hook_errors(resolve_grok_hooks(fallback)) == 1

    grok_hooks = resolve_grok_hooks(PLUGIN_ROOT)
    assert grok_hooks == (PLUGIN_ROOT / ".grok-plugin" / "hooks.json").resolve()
    assert count_grok_hook_errors(grok_hooks) == 0
    claude_hooks = json.loads((PLUGIN_ROOT / "hooks" / "hooks.json").read_text())["hooks"]
    assert "Setup" in claude_hooks
