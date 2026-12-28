"""Schema and consistency checks for Cursor plugin marketplace manifests."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
CLAUDE_MARKETPLACE = REPO_ROOT / ".claude-plugin" / "marketplace.json"
CURSOR_MARKETPLACE = REPO_ROOT / ".cursor-plugin" / "marketplace.json"
WORKFLOWS = REPO_ROOT / ".github" / "workflows"

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CURSOR_HOOK_EVENTS = {
    "sessionStart",
    "sessionEnd",
    "preToolUse",
    "postToolUse",
    "postToolUseFailure",
    "subagentStart",
    "subagentStop",
    "beforeShellExecution",
    "afterShellExecution",
    "beforeMCPExecution",
    "afterMCPExecution",
    "beforeReadFile",
    "afterFileEdit",
    "beforeSubmitPrompt",
    "preCompact",
    "stop",
    "afterAgentResponse",
    "afterAgentThought",
    "beforeTabFileRead",
    "afterTabFileEdit",
}


def _is_safe_relative(value: str) -> bool:
    return bool(value) and not value.startswith("/") and ".." not in Path(value).parts


def test_cursor_marketplace_matches_claude_plugin_set() -> None:
    claude = json.loads(CLAUDE_MARKETPLACE.read_text())
    cursor = json.loads(CURSOR_MARKETPLACE.read_text())

    assert KEBAB_RE.match(cursor["name"])
    assert cursor["owner"]["name"]
    assert cursor["metadata"]["description"]

    claude_names = [entry["name"] for entry in claude["plugins"]]
    cursor_names = [entry["name"] for entry in cursor["plugins"]]
    assert cursor_names == claude_names

    for entry in cursor["plugins"]:
        source = entry["source"]
        assert _is_safe_relative(source), f"{entry['name']}: unsafe source {source!r}"
        plugin_dir = REPO_ROOT / source
        assert plugin_dir.is_dir(), f"{entry['name']}: missing {plugin_dir}"
        assert entry["description"]
        assert entry["version"]


def test_each_plugin_has_valid_cursor_manifest_sharing_components() -> None:
    cursor = json.loads(CURSOR_MARKETPLACE.read_text())

    for entry in cursor["plugins"]:
        plugin_dir = REPO_ROOT / entry["source"]
        claude_manifest = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text())
        cursor_manifest_path = plugin_dir / ".cursor-plugin" / "plugin.json"
        assert cursor_manifest_path.is_file(), f"missing {cursor_manifest_path}"
        manifest = json.loads(cursor_manifest_path.read_text())

        assert manifest["name"] == entry["name"] == claude_manifest["name"]
        assert KEBAB_RE.match(manifest["name"])
        assert manifest["version"] == entry["version"] == claude_manifest["version"]
        assert manifest["description"]
        assert manifest["author"]["name"]

        # Shared components must resolve without duplicating directories under .cursor-plugin/.
        for component in ("skills", "agents", "commands", "rules", "hooks"):
            if component not in manifest:
                continue
            rel = manifest[component]
            assert _is_safe_relative(rel), f"{manifest['name']}.{component}: unsafe {rel!r}"
            target = (plugin_dir / rel).resolve()
            assert target.exists(), f"{manifest['name']}.{component}: missing {target}"

        assert (plugin_dir / "skills").is_dir()
        assert manifest.get("skills") == "./skills/"
        if (plugin_dir / "agents").is_dir():
            assert manifest.get("agents") == "./agents/"
        else:
            assert "agents" not in manifest

        for dup in ("skills", "agents", "commands", "bin", "scripts"):
            assert not (plugin_dir / ".cursor-plugin" / dup).exists(), (
                f"{manifest['name']}: duplicated {dup}/ under .cursor-plugin/"
            )


@pytest.mark.parametrize(
    ("workflow", "plugin"),
    [
        pytest.param("codex-release.yml", "codex", id="codex"),
    ],
)
def test_a_release_workflow_moves_and_stages_the_cursor_versions_with_the_claude_manifest(workflow: str, plugin: str) -> None:
    text = (WORKFLOWS / workflow).read_text()

    for manifest in (f"plugins/{plugin}/.claude-plugin/plugin.json", f"plugins/{plugin}/.cursor-plugin/plugin.json"):
        assert f"""jq --arg v "$version" '.version = $v' {manifest} > """ in text
    assert (
        f"""jq --arg v "$version" '(.plugins[] | select(.name == "{plugin}") | .version) = $v' .cursor-plugin/marketplace.json > """
        in text
    )
    (staged,) = [line.split() for line in text.splitlines() if line.lstrip().startswith("git add ")]
    assert {
        f"plugins/{plugin}/.claude-plugin/plugin.json",
        f"plugins/{plugin}/.cursor-plugin/plugin.json",
        ".cursor-plugin/marketplace.json",
    } <= set(staged)


def test_cc_format_hooks_are_overridden_with_cursor_hooks_json() -> None:
    cursor = json.loads(CURSOR_MARKETPLACE.read_text())

    for entry in cursor["plugins"]:
        plugin_dir = REPO_ROOT / entry["source"]
        manifest = json.loads((plugin_dir / ".cursor-plugin" / "plugin.json").read_text())

        # Any plugin with CC-format hooks/hooks.json MUST specify manifest.hooks
        # so Cursor does not auto-discover incompatible PascalCase hook events.
        if (plugin_dir / "hooks" / "hooks.json").is_file():
            assert manifest.get("hooks") == "./.cursor-plugin/hooks.json", (
                f"{entry['name']}: must override CC hooks/hooks.json via .cursor-plugin/hooks.json"
            )

        if "hooks" not in manifest:
            continue
        hooks_path = plugin_dir / manifest["hooks"]
        hooks_doc = json.loads(hooks_path.read_text())
        assert hooks_doc.get("version") == 1
        assert isinstance(hooks_doc.get("hooks"), dict)
        for event, entries in hooks_doc["hooks"].items():
            assert event in CURSOR_HOOK_EVENTS, f"{entry['name']}: invalid Cursor hook event {event!r}"
            assert isinstance(entries, list)
            for item in entries:
                assert isinstance(item.get("command"), str) and item["command"]


def test_slop_cop_duplicate_listing_and_refresh_retired() -> None:
    for path in (CLAUDE_MARKETPLACE, CURSOR_MARKETPLACE):
        names = {entry["name"] for entry in json.loads(path.read_text())["plugins"]}
        assert "slop-cop" not in names, f"{path.name} must not carry duplicate slop-cop@skills listing"
    assert not (WORKFLOWS / "slop-cop-descriptor.yml").exists()
