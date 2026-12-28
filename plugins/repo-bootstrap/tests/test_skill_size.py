"""Byte bounds on every plugin SKILL.md entry and its listing description."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

PLUGINS = Path(__file__).resolve().parents[3] / "plugins"
DESCRIPTION_MAX = 300
ENTRY_MAX = {
    "agent-browser-with-cookies/skills/agent-browser-with-cookies": 4070,
    "cli-demo/skills/cli-demo": 3886,
    "codex/skills/codex": 5598,
    "demo/skills/demo": 4217,
    "design-doc/skills/design-doc": 5375,
    "gen-image/skills/gen-image": 4951,
    "gh-profile/skills/gh-profile": 4725,
    "gh-profile/skills/refresh": 4724,
    "incident-retro/skills/incident-retro": 5417,
    "live-dashboard/skills/live-dashboard": 3902,
    "llm-prompts/skills/llm-prompts": 3797,
    "long-running/skills/long-running": 7979,
    "open-pr/skills/open-pr": 5337,
    "open-pr/skills/pr-loop": 4012,
    "orca/skills/orca": 5761,
    "plans/skills/plans": 3910,
    "repo-bootstrap/skills/apple-certs": 4365,
    "repo-bootstrap/skills/repo-bootstrap": 5031,
    "repo-summaries/skills/refresh": 5267,
    "show/skills/show": 5556,
    "slop-cop/skills/slop-cop": 3247,
    "writing-docs/skills/writing-docs": 4939,
}


def test_every_skill_has_a_ceiling() -> None:
    found = {str(p.parent.relative_to(PLUGINS)) for p in PLUGINS.glob("*/skills/*/SKILL.md")}
    assert found == set(ENTRY_MAX)


@pytest.mark.parametrize(("skill", "ceiling"), ENTRY_MAX.items())
def test_skill_within_byte_bounds(skill: str, ceiling: int) -> None:
    entry = (PLUGINS / skill / "SKILL.md").read_bytes()
    description = re.search(rb"^description: (.+)$", entry, re.M).group(1)
    assert len(entry) <= ceiling
    assert len(description) <= DESCRIPTION_MAX
