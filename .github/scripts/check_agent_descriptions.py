# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Enforce valid YAML and <=300 UTF-8 byte descriptions on bounded plugin agents."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

PLUGINS = Path(__file__).resolve().parents[2] / "plugins"
SCOPED_PLUGINS = ("codex", "open-pr", "orca")
DESCRIPTION_MAX = 300
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def main() -> int:
    errors: list[str] = []
    for plugin in SCOPED_PLUGINS:
        agents = sorted((PLUGINS / plugin / "agents").glob("*.md"))
        if not agents:
            errors.append(f"{plugin}: no agent files found")
        for path in agents:
            rel = path.relative_to(PLUGINS)
            match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
            if not match:
                errors.append(f"{rel}: missing YAML frontmatter")
                continue
            try:
                data = yaml.safe_load(match.group(1))
            except yaml.YAMLError as exc:
                errors.append(f"{rel}: invalid YAML frontmatter: {exc}")
                continue
            desc = data.get("description") if isinstance(data, dict) else None
            if not isinstance(desc, str) or not desc.strip():
                errors.append(f"{rel}: missing string description")
                continue
            size = len(desc.encode("utf-8"))
            if size > DESCRIPTION_MAX:
                errors.append(f"{rel}: description is {size} UTF-8 bytes (max {DESCRIPTION_MAX})")
            for pointer in re.findall(r"See ([A-Za-z0-9_./-]+\.md)\.", desc):
                if not (PLUGINS / plugin / pointer).is_file():
                    errors.append(f"{rel}: broken pointer {pointer}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
