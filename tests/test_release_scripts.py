import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "scripts" / "release-notes.sh"
CHECKS = ROOT / "scripts" / "release-checks.sh"

GIT_IDENTITY = ["-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", *GIT_IDENTITY, *args], cwd=repo, capture_output=True, text=True, check=True)
    return result.stdout


def write(repo: Path, relative: str, text: str = "x\n") -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    return tmp_path


def run_script(script: Path, repo: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "GITHUB_REPOSITORY": "owner/skills"}
    return subprocess.run(["bash", str(script), *args], cwd=repo, capture_output=True, text=True, env=env, check=False)


def test_release_notes_name_added_changed_and_removed_skills_since_the_previous_tag(repo):
    write(repo, "skills/core/kept/SKILL.md")
    write(repo, "skills/core/dropped/SKILL.md")
    write(repo, "skills/core/README.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    git(repo, "tag", "v0.1.0")

    write(repo, "skills/core/kept/SKILL.md", "changed\n")
    write(repo, "skills/mirrors-x/fresh/SKILL.md")
    write(repo, "skills/core/README.md", "changed\n")
    write(repo, "docs/unrelated.md")
    git(repo, "rm", "-q", "-r", "skills/core/dropped")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "two")
    git(repo, "tag", "v0.2.0")

    result = run_script(NOTES, repo, "v0.2.0")

    assert result.returncode == 0, result.stderr
    assert "Skills changed since v0.1.0" in result.stdout
    assert "- changed: `skills/core/kept`" in result.stdout
    assert "- added: `skills/mirrors-x/fresh`" in result.stdout
    assert "- removed: `skills/core/dropped`" in result.stdout
    assert "README" not in result.stdout
    assert "unrelated" not in result.stdout
    assert "https://github.com/owner/skills/tree/v0.2.0" in result.stdout


def test_release_notes_for_the_first_tag_count_skills_instead_of_listing_a_diff(repo):
    write(repo, "skills/core/a/SKILL.md")
    write(repo, "skills/core/b/SKILL.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    git(repo, "tag", "v0.1.0")

    result = run_script(NOTES, repo, "v0.1.0")

    assert result.returncode == 0, result.stderr
    assert "First tagged release, 2 SKILL.md files." in result.stdout


def test_release_notes_refuse_an_unknown_tag(repo):
    write(repo, "skills/core/a/SKILL.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")

    result = run_script(NOTES, repo, "v9.9.9")

    assert result.returncode == 1
    assert "unknown tag" in result.stderr


def test_release_checks_refuse_a_dirty_tree_before_running_anything(repo):
    write(repo, "tracked.txt")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    write(repo, "untracked.txt")

    result = run_script(CHECKS, repo, "--tag", "v1.0.0")

    assert result.returncode == 1
    assert "before checks: working tree is not clean" in result.stderr
    assert "untracked.txt" in result.stderr
    assert git(repo, "tag", "--list") == ""


def test_release_checks_refuse_a_version_that_is_not_semver(repo):
    result = run_script(CHECKS, repo, "--tag", "1.0")

    assert result.returncode == 2
    assert "version must look like" in result.stderr
