import hashlib
import re
import runpy
import subprocess
import sys
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "skills/engineering"
build = runpy.run_path(str(ROOT / "scripts/package-hiveway.py"))["build"]


def linked_files(page):
    return [(page.parent / name).resolve() for name in re.findall(r"\]\(([^)]+)\)", page.read_text())]


def check_sequence(root, methods):
    compare = root / "references/compare.md"
    decide = root / "references/decide.md"
    assert linked_files(root / "SKILL.md") == [methods[0], compare]
    assert linked_files(compare) == [methods[1], decide]
    assert linked_files(decide) == methods[2:]
    assert all(path.is_file() for path in methods)


def test_hiveway_links_every_method_in_order():
    methods = [GUIDES / name / "SKILL.md" for name in ("zoom-out", "aim-higher", "start-from-now")]
    check_sequence(GUIDES / "hiveway", methods + [
        GUIDES / "start-from-now/references/decisions.md",
        GUIDES / "start-from-now/references/review.md",
    ])


def test_bundle_uses_reviewed_revision(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    source = repo / "skills/engineering"
    for name in ("zoom-out", "aim-higher", "start-from-now", "hiveway"):
        folder = source / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_bytes((GUIDES / name / "SKILL.md").read_bytes())
    shutil.copytree(GUIDES / "hiveway/references", source / "hiveway/references")
    guide = source / "start-from-now/references/decisions.md"
    guide.parent.mkdir()
    guide.write_text("approved")
    start = GUIDES / "start-from-now"
    shutil.copy(start / "references/review.md", guide.parent)
    shutil.copytree(start / "scripts", source / "start-from-now/scripts")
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
    links = [bundle / f"references/{name}.md" for name in
             ("zoom-out", "aim-higher", "start-from-now", "decisions", "review")]
    check_sequence(bundle, links)
    assert links[3].read_text() == "approved"
    reader = bundle / "scripts/review.py"
    assert reader.read_bytes() == (start / "scripts/review.py").read_bytes()
    assert "Public map only" in subprocess.check_output([sys.executable, reader], text=True)
    assert (bundle / "references/review.md").read_bytes() == (start / "references/review.md").read_bytes()
    for guide in links[:3]:
        original = (GUIDES / guide.stem / "SKILL.md").read_text()
        assert guide.read_text() == original.replace(
            "(references/decisions.md)", "(decisions.md)"
        ).replace("(references/review.md)", "(review.md)").replace(
            "from this skill when available", "from the Hiveway root when available"
        )
        for target in re.findall(r"\]\(([^)]+)\)", guide.read_text()):
            if "://" not in target:
                assert (guide.parent / target).is_file()
    with pytest.raises(FileExistsError):
        build(bundle, rev)


def test_review_coverage_is_distinct_from_reading(tmp_path):
    root = tmp_path / "start-from-now"
    for folder in ("scripts", "references"):
        shutil.copytree(GUIDES / "start-from-now" / folder, root / folder)
    command = [sys.executable, root / "scripts/review.py"]
    source = (root / "references/review.md").read_text()
    keys = re.findall(r"^\| (\d+) \|", source, re.M)
    assert len(set(keys)) == 47
    file = tmp_path / "review"
    line = " ".join(keys) + " | unknown | No observations from an actual delivery"
    file.write_text(line)
    assert "47 topics" in subprocess.check_output(command + ["--check", file], text=True)
    for invalid in ("", line.split(" ", 1)[1], line + "\n" + line, line.replace("unknown", "passed"), line.split("|")[0] + "| gap |"):
        file.write_text(invalid)
        assert subprocess.run(command + ["--check", file]).returncode != 0
    assert subprocess.run(command + ["--source", file]).returncode != 0
    assert subprocess.run(command + ["--part", "0"]).returncode != 0


def test_dossier_is_complete_or_explicitly_unavailable(tmp_path, monkeypatch, capsys):
    main = runpy.run_path(str(GUIDES / "start-from-now/scripts/review.py"))["main"]
    monkeypatch.setitem(main.__globals__, "ROOT", tmp_path / "start-from-now")
    path = tmp_path / "elad-gil-review/references/eladgil.md"
    content = "á" * 7199 + "🌿ç\n" + "b" * 7200
    monkeypatch.setitem(main.__globals__, "DIGEST", hashlib.sha256(content.encode()).hexdigest())

    def read(*args):
        monkeypatch.setattr(sys, "argv", ["review.py", *args])
        main()
        return capsys.readouterr().out

    assert "Public map only" in read()
    path.parent.mkdir(parents=True)
    with pytest.raises(FileNotFoundError):
        read()
    path.write_text(content, encoding="utf-8")
    assert "Original dossier. Read --part 1 through 3." in read()
    markers = []
    parts = []
    for part in range(1, 4):
        tag = f"Original dossier {part}/3"
        output = read("--part", str(part))
        assert output.startswith(f"BEGIN {tag}\n") and f"\nEND {tag} " in output
        markers.append(output.split()[-1])
        parts.append(output.split("\n", 1)[1].rsplit("\nEND", 1)[0])
    assert "".join(parts) == content
    coverage = tmp_path / "coverage"
    keys = re.findall(r"^\| (\d+) \|", main.__globals__["MAP"].read_text(), re.M)
    line = " ".join(keys) + " | unknown | No observations"
    for marks in (markers[1:], markers[::-1], markers * 2, []):
        coverage.write_text("parts " + " ".join(marks) + "\n" + line)
        with pytest.raises(SystemExit):
            read("--check", str(coverage))
    coverage.write_text("parts " + " ".join(markers) + "\n" + line)
    assert "47 topics accounted" in read("--check", str(coverage))
    path.write_text(content[:-1], encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        read("--part", "1")
    assert exc.value.code != 0
    assert "Different dossier revision" in capsys.readouterr().err


@pytest.mark.parametrize("verdict", ["gap", "enough"])
def test_observed_verdict_needs_a_comparison(verdict):
    check = runpy.run_path(str(GUIDES / "start-from-now/scripts/review.py"))["check"]
    check(["55 59 | unknown | No observations"], ["55", "59"])
    check([f"55 | {verdict} | Run 1 | Received 2 | Target 3"], ["55"])
    if verdict == "enough":
        assert check(["55 | enough | Trial | 3 | 3"], ["55"])["55"] == ("enough", "Trial", "3", "3")
    for reason in ("No proof here", "Run 1 | Received 2", "Run 1 | | Target 3",
                   "Run 1 | Received 2 | Target 3 | other"):
        with pytest.raises(ValueError):
            check([f"55 | {verdict} | {reason}"], ["55"])


def test_questions_remain_attached_when_assessments_arrive_out_of_order(capsys):
    router = runpy.run_path(str(GUIDES / "start-from-now/scripts/review.py"))
    questions = {"1": "Who approves?", "2": "What did the buyer choose?", "3": "Who can reverse?"}
    findings = router["check"](["2 | gap | Trial | Chose B | Target A", "3 1 | unknown | No access log"], questions)
    router["report"](questions, findings)
    report = capsys.readouterr().out
    assert "Who approves?\n  unknown · No access log" in report
    assert "What did the buyer choose?\n  gap · Trial / Chose B / Target A" in report
    assert "Who can reverse?\n  unknown · No access log" in report
