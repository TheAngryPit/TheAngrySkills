import re
from pathlib import Path

import pytest


@pytest.mark.parametrize("name", ["aim-higher-evil", "angry-mode"])
def test_standalone_skill_resources(name):
    root = Path(__file__).resolve().parents[1] / "skills/engineering" / name
    for page in root.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            target = (page.parent / link.split("#")[0]).resolve()
            assert target.is_relative_to(root) and target.is_file(), link
    assert (root / "SKILL.md").stat().st_size <= 8000
