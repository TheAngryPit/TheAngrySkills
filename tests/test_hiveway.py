import re
import runpy
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "skills/engineering"
build = runpy.run_path(str(ROOT / "scripts/package-hiveway.py"))["build"]


def test_hiveway_links_every_method_in_order():
    entry = (GUIDES / "hiveway/SKILL.md").read_text()
    assert re.findall(r"\]\(\.\./([^/]+)/SKILL.md\)", entry) == [
        "zoom-out", "aim-higher", "start-from-now"
    ]
    for name in re.findall(r"\]\(([^)]+)\)", entry):
        assert (GUIDES / "hiveway" / name).is_file()


def test_bundle_uses_reviewed_revision(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    source = repo / "skills/engineering"
    for name in ("zoom-out", "aim-higher", "start-from-now", "hiveway"):
        folder = source / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_bytes((GUIDES / name / "SKILL.md").read_bytes())
    guide = source / "start-from-now/references/decisions.md"
    guide.parent.mkdir()
    guide.write_text("approved")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run(["git", "add", "skills"], cwd=repo, check=True)
    tree = subprocess.check_output(["git", "write-tree"], cwd=repo, text=True).strip()
    rev = subprocess.check_output([
        "git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "-c", "commit.gpgsign=false", "commit-tree", tree, "-m", "fixture"
    ], cwd=repo, text=True).strip()
    guide.write_text("unreviewed")
    monkeypatch.setitem(build.__globals__, "ROOT", repo)
    bundle = tmp_path / "bundle"
    assert build(bundle, rev) == rev
    links = re.findall(r"\]\(([^)]+)\)", (bundle / "SKILL.md").read_text())
    assert links == [f"references/{name}.md" for name in
                     ("zoom-out", "aim-higher", "start-from-now", "decisions")]
    assert (bundle / links[-1]).read_text() == "approved"
    for link in links[:-1]:
        guide = bundle / link
        original = (GUIDES / guide.stem / "SKILL.md").read_text()
        assert guide.read_text() == original.replace("(references/decisions.md)", "(decisions.md)")
        for target in re.findall(r"\]\(([^)]+)\)", guide.read_text()):
            if "://" not in target:
                assert (guide.parent / target).is_file()
    with pytest.raises(FileExistsError):
        build(bundle, rev)
