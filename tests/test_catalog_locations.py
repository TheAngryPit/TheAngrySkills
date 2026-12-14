import json
from pathlib import Path
import subprocess
import sys

SCANNER = Path(__file__).resolve().parents[1] / "skills/core/skill-catalog-curator/scripts/scan_skill_catalog.py"


def test_repeated_roots_links_and_independent_copies(tmp_path):
    root = tmp_path / "global"
    other = tmp_path / "local"
    skill = root / "example"
    copy = other / "example"
    for path in (skill, copy):
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text("---\nname: example\ndescription: Use for tests.\n---\n")
    (copy / ".openclaw").mkdir()
    (copy / ".openclaw/source-origin.json").write_text("{}")
    (other / "alias").symlink_to(skill, target_is_directory=True)
    (other / "missing").symlink_to(tmp_path / "gone", target_is_directory=True)
    result = subprocess.run([sys.executable, str(SCANNER), "--json", "--root", str(root),
                             "--root", str(root), "--root", str(other)], capture_output=True, text=True)
    data = json.loads(result.stdout)
    assert data["skills_scanned"] == 2
    assert data["aliases"] == [{"path": str(other / "alias"), "target": str(skill)}]
    assert "broken_skill_link" in {item["code"] for item in data["issues"]}
    assert "duplicate_name_same_content" in {item["code"] for item in data["issues"]}
