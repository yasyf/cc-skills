"""release_tag: the next version from the subjects of commits touching the
release paths since the latest v* tag, the skip verdicts, and the tag push
plus release dispatch."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".github" / "scripts" / "release_tag.py"
AUTOBUMP_SCRIPT = REPO_ROOT / ".github" / "scripts" / "plugin_autobump.py"

_spec = importlib.util.spec_from_file_location("release_tag", SCRIPT)
release_tag = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = release_tag
_spec.loader.exec_module(release_tag)

_ab_spec = importlib.util.spec_from_file_location("plugin_autobump_for_release_tag", AUTOBUMP_SCRIPT)
plugin_autobump = importlib.util.module_from_spec(_ab_spec)
sys.modules[_ab_spec.name] = plugin_autobump
_ab_spec.loader.exec_module(plugin_autobump)


def _run(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


def _out(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def _commit(repo: Path, msg: str) -> None:
    _run(repo, "commit", "--allow-empty", "-m", msg)


def _commit_file(repo: Path, path: str, msg: str) -> None:
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(msg)
    _run(repo, "add", path)
    _run(repo, "commit", "-m", msg)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    work = tmp_path / "work"
    work.mkdir()
    _run(work, "init", "-b", "main")
    _run(work, "config", "user.name", "Test")
    _run(work, "config", "user.email", "test@example.com")
    _run(work, "config", "commit.gpgsign", "false")
    _run(work, "config", "tag.gpgsign", "false")
    _commit(work, "init")
    _run(work, "tag", "v1.4.2")
    return work


def test_patch_bump_for_a_plain_change(repo: Path) -> None:
    _commit(repo, "cli: 🐛 fix the lease")
    assert release_tag.plan(repo, []) == release_tag.Plan("v1.4.3", "1 change(s) since v1.4.2")


def test_sparkles_bump_minor(repo: Path) -> None:
    _commit(repo, "cli: 🐛 fix the lease")
    _commit(repo, "cli: ✨ add stack rebase")
    assert release_tag.plan(repo, []).tag == "v1.5.0"


def test_collision_bumps_major(repo: Path) -> None:
    _commit(repo, "cli: ✨ add stack rebase")
    _commit(repo, "cli: 💥 drop the old verb")
    assert release_tag.plan(repo, []).tag == "v2.0.0"


def test_latest_tag_is_the_highest_version_not_the_newest(repo: Path) -> None:
    _run(repo, "tag", "v1.10.0")
    _commit(repo, "cli: 🐛 fix")
    _run(repo, "tag", "v1.9.9")
    _commit(repo, "cli: 🐛 fix again")
    assert release_tag.plan(repo, []).tag == "v1.10.1"


def test_release_bookkeeping_alone_is_not_a_release(repo: Path) -> None:
    _commit(repo, "chore(release): sync ccx.binrun + manifest")
    _commit(repo, "chore(plugins): bump cc-context to 0.72.24")
    assert release_tag.plan(repo, []).tag is None


def test_a_change_outside_the_release_paths_is_not_a_release(repo: Path) -> None:
    _commit_file(repo, "docs/guide.md", "docs: 📝 explain the lease")
    _commit_file(repo, "internal/lease_test.go", "lease: ✅ cover expiry")
    assert release_tag.plan(repo, ["internal", ":(exclude,glob)**/*_test.go"]).tag is None


def test_only_source_commits_set_the_bump(repo: Path) -> None:
    _commit_file(repo, "docs/guide.md", "docs: ✨ add a guide")
    _commit_file(repo, "internal/lease.go", "lease: 🐛 renew before expiry")
    _commit_file(repo, "README.md", "readme: 💥 rename the project")
    assert release_tag.plan(repo, ["internal"]) == release_tag.Plan("v1.4.3", "1 change(s) since v1.4.2")


def test_already_tagged_head_is_skipped(repo: Path) -> None:
    assert release_tag.plan(repo, []) == release_tag.Plan(None, "HEAD is already released as v1.4.2")


def test_no_version_tag_is_skipped(repo: Path) -> None:
    _run(repo, "tag", "-d", "v1.4.2")
    _commit(repo, "cli: 🐛 fix")
    assert release_tag.plan(repo, []).tag is None


def test_ci_run_pushes_the_tag_and_dispatches_the_release(repo: Path, tmp_path: Path, monkeypatch) -> None:
    remote = tmp_path / "remote.git"
    _run(tmp_path, "init", "--bare", str(remote))
    _run(repo, "remote", "add", "origin", str(remote))
    _commit(repo, "cli: 🐛 fix the lease")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    calls = tmp_path / "gh-calls"
    gh = bin_dir / "gh"
    gh.write_text(f'#!/bin/sh\necho "$@" >> {calls}\n')
    gh.chmod(0o755)

    monkeypatch.chdir(repo)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("RELEASE_WORKFLOW", "release.yml")
    monkeypatch.setenv("RELEASE_DRY_RUN", "false")
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)

    assert release_tag.main() == 0
    assert _out(remote, "rev-parse", "v1.4.3^{commit}") == _out(repo, "rev-parse", "HEAD")
    assert calls.read_text() == "workflow run release.yml --ref v1.4.3\n"


def test_dry_run_tags_nothing(repo: Path, monkeypatch, capsys) -> None:
    _commit(repo, "cli: 🐛 fix the lease")
    monkeypatch.chdir(repo)
    monkeypatch.setenv("RELEASE_WORKFLOW", "release.yml")
    monkeypatch.setenv("RELEASE_DRY_RUN", "true")
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)

    assert release_tag.main() == 0
    assert "would tag v1.4.3" in capsys.readouterr().out
    assert _out(repo, "tag", "--points-at", "HEAD") == ""


def _push_trigger(text: str) -> tuple[list[str], list[str]]:
    in_on = in_push = False
    field: str | None = None
    found: dict[str, list[str]] = {"branches": [], "paths": []}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            in_on = stripped == "on:"
            in_push = False
            field = None
        elif in_on and indent == 2:
            in_push = stripped == "push:"
            field = None
        elif in_push and indent == 4:
            key, _, rest = stripped.partition(":")
            if key in found:
                rest = rest.strip()
                if rest.startswith("[") and rest.endswith("]"):
                    found[key].extend(v.strip().strip("'\"") for v in rest[1:-1].split(",") if v.strip())
                    field = None
                else:
                    field = key
            else:
                field = None
        elif in_push and field and stripped.startswith("- "):
            found[field].append(stripped[2:].strip().strip("'\""))
    return found["branches"], found["paths"]


def _gh_path_matches(pattern: str, rel_path: str) -> bool:
    parts: list[str] = []
    i = 0
    while i < len(pattern):
        if pattern[i : i + 3] == "**/":
            parts.append("(?:.*/)?")
            i += 3
        elif pattern[i : i + 2] == "**":
            parts.append(".*")
            i += 2
        elif pattern[i] == "*":
            parts.append("[^/]*")
            i += 1
        else:
            parts.append(re.escape(pattern[i]))
            i += 1
    return re.fullmatch("".join(parts), rel_path) is not None


def _release_paths(text: str) -> list[str]:
    paths: list[str] = []
    collecting = False
    for line in text.splitlines():
        if line == "      paths: |":
            collecting = True
        elif collecting and line.startswith("        "):
            paths.append(line.split()[0])
        else:
            collecting = False
    return paths


def test_every_plugin_with_agents_or_grok_plugin_triggers_its_release_path(repo: Path) -> None:
    workflows = REPO_ROOT / ".github" / "workflows"
    autobump_text = (workflows / "autobump.yml").read_text()
    ab_branches, ab_paths = _push_trigger(autobump_text)
    assert "main" in ab_branches
    guard_match = re.search(r'^\s*guard-plugins:\s*"([^"]*)"', autobump_text, re.M)
    guarded = set(guard_match.group(1).split()) if guard_match else set()

    checked_plugins: set[str] = set()
    for plugin_dir in sorted((REPO_ROOT / "plugins").iterdir()):
        manifest = plugin_dir / ".claude-plugin" / "plugin.json"
        if not manifest.is_file():
            continue
        tracked = [
            f.relative_to(REPO_ROOT).as_posix()
            for sub in ("agents", ".grok-plugin")
            if (plugin_dir / sub).is_dir()
            for f in sorted((plugin_dir / sub).rglob("*"))
            if f.is_file()
        ]
        if not tracked:
            continue
        name = json.loads(manifest.read_text())["name"]
        checked_plugins.add(name)

        if name in guarded:
            wf_path = workflows / f"{name}-release-tag.yml"
            assert wf_path.is_file(), f"guarded plugin {name} with agents/.grok-plugin lacks {wf_path.name}"
            wf_text = wf_path.read_text()
            branches, push_paths = _push_trigger(wf_text)
            assert "main" in branches
            wf_rel = wf_path.relative_to(REPO_ROOT).as_posix()
            if push_paths:
                for rel in [*tracked, wf_rel]:
                    assert any(_gh_path_matches(p, rel) for p in push_paths), f"{wf_path.name} push.paths omits {rel}"
            gate_block = wf_text.split("  release:", 1)[0]
            assert f"enable: {name}-release-hourly.yml" in gate_block
            assert "[release]" not in gate_block.split("  gate:", 1)[1]
            assert "contains(github.event.head_commit.message, '[release]')" in wf_text.split("  release:", 1)[1]

            rel_paths = _release_paths(wf_text)
            assert rel_paths
            for rel in tracked:
                _run(repo, "reset", "--hard", "v1.4.2")
                _commit_file(repo, rel, f"{name}: update {rel}")
                assert release_tag.plan(repo, rel_paths).tag == "v1.4.3", f"{wf_path.name} paths omit {rel}"
            _run(repo, "reset", "--hard", "v1.4.2")
            _commit_file(repo, f"plugins/{name}/sample_test.go", f"{name}: test only")
            assert release_tag.plan(repo, rel_paths).tag is None
        else:
            for rel in tracked:
                assert any(_gh_path_matches(p, rel) for p in ab_paths), f"autobump.yml push.paths omits {rel}"
                _run(repo, "reset", "--hard", "v1.4.2")
                _commit_file(repo, rel, f"{name}: update {rel}")
                assert plugin_autobump.tree_drift(repo, "v1.4.2", f"plugins/{name}", [], []), (
                    f"plugin_autobump excludes {rel}"
                )

    assert {"codex", "long-running", "open-pr", "orca", "agent-browser-with-cookies"} <= checked_plugins
    codex_ci = (workflows / "codex-ci.yml").read_text()
    assert "release-owed:" not in codex_ci or "main" in _push_trigger(codex_ci)[0]
