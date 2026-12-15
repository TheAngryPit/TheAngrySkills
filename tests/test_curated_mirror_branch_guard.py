import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/sync-curated-mirrors.yml"
BRANCH = "automation/curated-mirrors"
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
HUMAN = ("Maintainer", "maintainer@example.invalid")


def git(cwd: Path, *args: str, who=HUMAN) -> str:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": who[0],
        "GIT_AUTHOR_EMAIL": who[1],
        "GIT_COMMITTER_NAME": who[0],
        "GIT_COMMITTER_EMAIL": who[1],
    }
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()


def step_script(name: str) -> str:
    text = WORKFLOW.read_text()
    body = text.split(f"- name: {name}\n", 1)[1].split("\n      - name: ", 1)[0]
    return textwrap.dedent(body.split("run: |\n", 1)[1])


def commit_file(repo: Path, name: str, content: str, message: str, who) -> str:
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_text(content)
    git(repo, "add", name, who=who)
    git(repo, "commit", "-qm", message, who=who)
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def remote(tmp_path):
    bare = tmp_path / "remote.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    seed = tmp_path / "seed"
    git(tmp_path, "clone", "-q", str(bare), str(seed))
    git(seed, "switch", "-qc", "main")
    commit_file(seed, ".claude-plugin/marketplace.json", "{}\n", "catalog", HUMAN)
    commit_file(seed, "skills/mirrors-demo/x/SKILL.md", "base\n", "base", HUMAN)
    target = seed / "scripts" / "automation-branch-guard.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "scripts" / "automation-branch-guard.py", target)
    git(seed, "add", "scripts")
    git(seed, "commit", "-qm", "guard")
    git(seed, "push", "-q", "origin", "main")
    return bare


def push_to_branch(tmp_path: Path, remote: Path, name: str, who, message: str) -> str:
    clone = tmp_path / f"clone-{name}"
    git(tmp_path, "clone", "-q", str(remote), str(clone))
    if git(clone, "ls-remote", "--heads", "origin", BRANCH):
        git(clone, "switch", "-q", BRANCH)
    else:
        git(clone, "switch", "-qc", BRANCH)
    sha = commit_file(clone, f"skills/mirrors-demo/x/{name}.md", f"{name}\n", message, who)
    git(clone, "push", "-q", "origin", f"HEAD:{BRANCH}")
    return sha


def run_refresh(tmp_path: Path, remote: Path):
    checkout = tmp_path / "runner"
    git(tmp_path, "clone", "-q", str(remote), str(checkout))
    (checkout / "skills/mirrors-demo/x/SKILL.md").write_text("refreshed\n")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    calls = tmp_path / "gh-calls"
    fake_gh = bin_dir / "gh"
    fake_gh.write_text(
        f"#!{sys.executable}\n"
        "import os, sys\n"
        "args = sys.argv[1:]\n"
        "open(os.environ['GH_CALLS'], 'a').write(' '.join(args) + '\\n')\n"
        "if args[:2] == ['pr', 'create']:\n"
        "    print('https://example.invalid/owner/repo/pull/7')\n"
    )
    fake_gh.chmod(0o755)
    if not (bin_dir / "python").exists():
        (bin_dir / "python").symlink_to(sys.executable)
    env = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "GH_CALLS": str(calls),
        "GH_TOKEN": "unused",
        "GITHUB_REPOSITORY": "owner/repo",
    }
    result = subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-c", step_script("Open or update mirror refresh PR")],
        cwd=checkout,
        env=env,
        capture_output=True,
        text=True,
    )
    return result, calls.read_text() if calls.exists() else ""


def test_refresh_refuses_to_erase_a_human_commit_on_the_bot_branch(tmp_path, remote):
    push_to_branch(tmp_path, remote, "day1", BOT, "Refresh curated skill mirrors")
    human = push_to_branch(tmp_path, remote, "fix", HUMAN, "human fix")

    result, calls = run_refresh(tmp_path, remote)

    assert result.returncode != 0
    assert human in result.stderr and "human fix" in result.stderr
    assert git(remote, "rev-parse", BRANCH) == human
    assert calls == ""


def test_refresh_replaces_a_branch_that_holds_only_bot_commits(tmp_path, remote):
    stale = push_to_branch(tmp_path, remote, "day1", BOT, "Refresh curated skill mirrors")

    result, calls = run_refresh(tmp_path, remote)

    assert result.returncode == 0, result.stderr
    tip = git(remote, "rev-parse", BRANCH)
    assert tip != stale
    assert git(remote, "rev-parse", f"{BRANCH}^") == git(remote, "rev-parse", "main")
    assert "pr merge 7 --auto --squash --delete-branch" in calls


def test_refresh_creates_a_missing_branch(tmp_path, remote):
    result, calls = run_refresh(tmp_path, remote)

    assert result.returncode == 0, result.stderr
    assert git(remote, "rev-parse", f"{BRANCH}^") == git(remote, "rev-parse", "main")
    assert "pr create" in calls


def test_security_gate_blocks_before_the_branch_is_pushed():
    text = WORKFLOW.read_text()
    assert "|| true" not in text
    gate = text.index("run: python scripts/security-gate.py skills")
    assert gate < text.index("- name: Open or update mirror refresh PR")
