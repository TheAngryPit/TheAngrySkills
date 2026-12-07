import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "scripts" / "release-notes.sh"
CHECKS = ROOT / "scripts" / "release-checks.sh"
INSTALL_SMOKE = ROOT / "scripts" / "install-smoke.sh"
CLAWSCAN = ROOT / "scripts" / "clawscan-skills.sh"
RELEASE_WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"
SKILL_DIR = "skills/core/proof-orchestrator"
FULL_SHA = r"[0-9a-f]{40}"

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
    tagged = git(repo, "rev-parse", "v0.2.0^{commit}").strip()
    assert f"https://github.com/owner/skills/tree/{tagged} " in result.stdout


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


FAKE_NPX = f"""#!{sys.executable}
\"\"\"Stands in for `npx skills add`, resolving a URL the way skills 1.10.1 does (read from its source):
`/tree/<one segment>/<rest>` is the ref and a subpath, `git clone --branch` takes a branch before a tag,
and a full SHA that cannot be cloned as a branch is fetched as a commit.\"\"\"
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

args = sys.argv[1:]
url = args[args.index("add") + 1]
match = re.fullmatch(r"https://github\\.com/[^/]+/[^/]+/tree/([^/]+)(?:/(.+))?", url)
if not match:
    sys.exit("unsupported url " + url)
ref, subpath = match.groups()
clone = tempfile.mkdtemp()


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True)


try:
    git("clone", "-q", "--branch", ref, "--", os.environ["FAKE_REMOTE"], clone)
except subprocess.CalledProcessError:
    if not re.fullmatch(r"{FULL_SHA}", ref):
        sys.exit("cannot clone " + ref)
    git("clone", "-q", "--", os.environ["FAKE_REMOTE"], clone)
    git("-C", clone, "checkout", "-q", "--detach", ref)
skills = sorted(p.parent for p in (Path(clone) / (subpath or "")).rglob("SKILL.md"))
if not skills:
    sys.exit("no skills found")
if "--list" in args:
    print("\\n".join(p.name for p in skills))
else:
    wanted = args[args.index("--skill") + 1]
    source = next(p for p in skills if p.name == wanted)
    shutil.copytree(source, Path(os.environ["HOME"]) / ".agents" / "skills" / wanted)
"""


def commit_skill(repo: Path, marker: str) -> str:
    write(repo, f"{SKILL_DIR}/SKILL.md", f"{marker}\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", marker)
    return git(repo, "rev-parse", "HEAD").strip()


def make_remote(tmp_path: Path) -> Path:
    remote = tmp_path / "remote"
    remote.mkdir()
    git(remote, "init", "-q", "-b", "main")
    commit_skill(remote, "first")
    return remote


def checkout_ref(remote: Path, ref: str, dest: Path) -> Path:
    """What actions/checkout does for a ref: a full SHA as is, else a branch before a tag."""
    git(dest.parent, "clone", "-q", "--", str(remote), str(dest))
    is_branch = subprocess.run(["git", "show-ref", "--verify", "--quiet", f"refs/remotes/origin/{ref}"], cwd=dest).returncode == 0
    if re.fullmatch(FULL_SHA, ref):
        target = ref
    else:
        target = f"refs/remotes/origin/{ref}" if is_branch else f"refs/tags/{ref}"
    git(dest, "checkout", "-q", "--detach", target)
    return dest


def run_install_smoke(tmp_path: Path, remote: Path, checkout: Path, ref: str) -> subprocess.CompletedProcess:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    npx = bin_dir / "npx"
    npx.write_text(FAKE_NPX)
    npx.chmod(0o755)
    env = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "FAKE_REMOTE": str(remote),
        "GITHUB_REPOSITORY": "owner/skills",
        "SKILLS_CLI": "skills@1.10.1",
        "SKILL": "proof-orchestrator",
        "SKILL_DIR": SKILL_DIR,
    }
    return subprocess.run(["bash", str(INSTALL_SMOKE), ref], cwd=checkout, capture_output=True, text=True, env=env, check=False)


def release_smoke_ref(sha: str, ref_name: str) -> str:
    """The ref release.yml hands the install smoke, with the two contexts it may use filled in."""
    pattern = r"uses: \./\.github/workflows/install-smoke\.yml\s+with:\s+ref: \$\{\{ (github\.[a-z_]+) \}\}"
    match = re.search(pattern, RELEASE_WORKFLOW.read_text())
    assert match, "release.yml no longer passes a ref to install-smoke.yml"
    return {"github.sha": sha, "github.ref_name": ref_name}[match.group(1)]


@pytest.mark.parametrize("ref", ["main", "feature/x", "v1.2.3+build.7"])
def test_install_smoke_installs_the_commit_the_ref_resolves_to(tmp_path, ref):
    remote = make_remote(tmp_path)
    git(remote, "checkout", "-q", "-b", "feature/x")
    commit_skill(remote, "feature")
    git(remote, "checkout", "-q", "main")
    commit_skill(remote, "tagged")
    git(remote, "tag", "-a", "-m", "release", "v1.2.3+build.7")
    commit_skill(remote, "main moved on")
    checkout = checkout_ref(remote, ref, tmp_path / "checkout")

    result = run_install_smoke(tmp_path, remote, checkout, ref)

    assert result.returncode == 0, result.stderr
    assert f"installed proof-orchestrator from {git(checkout, 'rev-parse', 'HEAD').strip()}" in result.stdout


def test_release_smoke_installs_the_tagged_commit_when_a_branch_has_the_tag_name(tmp_path):
    remote = make_remote(tmp_path)
    git(remote, "checkout", "-q", "-b", "v1.0.0")
    commit_skill(remote, "branch named like the tag")
    git(remote, "checkout", "-q", "main")
    tagged = commit_skill(remote, "tagged release")
    git(remote, "tag", "-a", "-m", "release", "v1.0.0")
    ref = release_smoke_ref(tagged, "v1.0.0")
    checkout = checkout_ref(remote, ref, tmp_path / "checkout")

    assert git(checkout, "rev-parse", "HEAD").strip() == tagged
    result = run_install_smoke(tmp_path, remote, checkout, ref)

    assert result.returncode == 0, result.stderr
    assert f"installed proof-orchestrator from {tagged}" in result.stdout


def test_release_notes_install_line_names_the_tagged_commit_when_a_branch_has_the_tag_name(repo):
    commit_skill(repo, "first")
    git(repo, "checkout", "-q", "-b", "v1.0.0")
    commit_skill(repo, "branch named like the tag")
    git(repo, "checkout", "-q", "main")
    tagged = commit_skill(repo, "tagged release")
    git(repo, "tag", "-a", "-m", "release", "v1.0.0")

    result = run_script(NOTES, repo, "v1.0.0")

    assert result.returncode == 0, result.stderr
    urls = re.findall(r"https://github\.com/owner/skills/tree/(\S+)", result.stdout)
    assert urls == [tagged]
    assert "v1.0.0" in result.stdout


@pytest.mark.parametrize("tag", ["v1.2.3", "v1.2.3-rc.1", "v1.2.3+build.7"])
def test_every_tag_the_release_helper_accepts_installs_in_the_smoke(tmp_path, repo, tag):
    write(repo, "tracked.txt")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    write(repo, "untracked.txt")
    assert run_script(CHECKS, repo, "--tag", tag).returncode == 1

    remote = make_remote(tmp_path)
    git(remote, "tag", "-a", "-m", "release", tag)
    checkout = checkout_ref(remote, tag, tmp_path / "checkout")

    result = run_install_smoke(tmp_path, remote, checkout, tag)

    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("ref", ["-x", "a b", "$(touch pwned)"])
def test_install_smoke_refuses_a_ref_that_is_not_a_plain_git_name(tmp_path, ref):
    remote = make_remote(tmp_path)
    checkout = checkout_ref(remote, "main", tmp_path / "checkout")

    result = run_install_smoke(tmp_path, remote, checkout, ref)

    assert result.returncode == 2
    assert "unexpected ref" in result.stderr


def test_install_smoke_refuses_a_checkout_that_is_not_the_requested_commit(tmp_path):
    remote = make_remote(tmp_path)
    other = commit_skill(remote, "other")
    commit_skill(remote, "head")
    checkout = checkout_ref(remote, "main", tmp_path / "checkout")

    result = run_install_smoke(tmp_path, remote, checkout, other)

    assert result.returncode == 1
    assert "not the requested commit" in result.stderr


FAKE_NPM = """#!/usr/bin/env bash
set -euo pipefail
while [ $# -gt 0 ]; do
  if [ "$1" = "--prefix" ]; then prefix="$2"; shift; fi
  shift
done
env | sed "s/^/npm-env /" >&2
mkdir -p "$prefix/node_modules/.bin"
cp "$(dirname "$0")/clawscan-fake" "$prefix/node_modules/.bin/clawscan"
"""

FAKE_CLAWSCAN = """#!/usr/bin/env bash
if [ "${1:-}" = "--version" ]; then env | sed "s/^/version-env /"; exit 0; fi
for ((i = 1; i <= $#; i++)); do
  if [ "${!i}" = "--output" ]; then j=$((i + 1)); output="${!j}"; fi
done
env > "$(dirname "$output")/env.txt"
echo '{"status":"completed","scanners":{"cisco":{"raw":{"max_severity":"NONE","findings":[]}},"skillspector":{"raw":{"risk_assessment":{"recommendation":"SAFE"},"issues":[],"analysis_completeness":{"coverage_percent":100}}}}}' > "$output"
"""

PROVIDER_ENV = {
    "OPENAI_API_KEY": "sk-test",
    "ANTHROPIC_API_KEY": "sk-ant-test",
    "SKILLSPECTOR_PROVIDER": "openai",
    "SKILL_SCANNER_LLM_API_KEY": "key",
    "VIRUSTOTAL_API_KEY": "key",
    "GITHUB_TOKEN": "ghs_test",
}

SCANNER_ENV_ALLOWED = {"PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "DOCKER_HOST", "DOCKER_CONFIG", "DOCKER_CONTEXT", "XDG_RUNTIME_DIR", "SSL_CERT_FILE", "SSL_CERT_DIR", "PWD", "SHLVL", "_"}


def run_clawscan(tmp_path: Path, repo: Path, out: Path, *skill_dirs: str, scanner: str = FAKE_CLAWSCAN) -> subprocess.CompletedProcess:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    for name, text in (("npm", FAKE_NPM), ("clawscan-fake", scanner)):
        (bin_dir / name).write_text(text)
        (bin_dir / name).chmod(0o755)
    env = {**os.environ, **PROVIDER_ENV, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "CLAWSCAN_JOBS": "8"}
    return subprocess.run(["bash", str(CLAWSCAN), str(out), *skill_dirs], cwd=repo, capture_output=True, text=True, env=env, check=False)


@pytest.fixture
def skill_repo(repo: Path) -> Path:
    write(repo, "skills/core/demo/SKILL.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    return repo


def test_clawscan_leaves_an_existing_output_directory_alone_when_a_skill_is_missing(tmp_path, skill_repo):
    out = tmp_path / "report"
    write(out, "keep.txt", "mine\n")

    result = run_clawscan(tmp_path, skill_repo, out, "skills/core/missing")

    assert result.returncode == 2
    assert "not a skill directory" in result.stderr
    assert (out / "keep.txt").read_text() == "mine\n"


def test_clawscan_refuses_a_non_empty_output_directory_instead_of_replacing_it(tmp_path, skill_repo):
    out = tmp_path / "report"
    write(out, "keep.txt", "mine\n")

    result = run_clawscan(tmp_path, skill_repo, out, "skills/core/demo")

    assert result.returncode == 2
    assert "not an empty directory" in result.stderr
    assert (out / "keep.txt").read_text() == "mine\n"
    assert not (out / "summary.tsv").exists()


def test_clawscan_runs_the_scanners_without_provider_keys_or_other_credentials(tmp_path, skill_repo):
    out = tmp_path / "report"
    out.mkdir()

    result = run_clawscan(tmp_path, skill_repo, out, "skills/core/demo")

    assert result.returncode == 0, result.stderr
    assert "completed" in (out / "summary.tsv").read_text()
    names = {line.split("=", 1)[0] for line in (out / "core__demo" / "env.txt").read_text().splitlines()}
    assert not names & set(PROVIDER_ENV)
    assert "PATH" in names
    assert names <= SCANNER_ENV_ALLOWED


def test_clawscan_bootstraps_and_checks_its_version_without_the_caller_environment(tmp_path, skill_repo):
    out = tmp_path / "report"

    result = run_clawscan(tmp_path, skill_repo, out, "skills/core/demo")

    assert result.returncode == 0, result.stderr
    for prefix, stream in (("npm-env ", result.stderr), ("version-env ", result.stdout)):
        names = {line[len(prefix):].split("=", 1)[0] for line in stream.splitlines() if line.startswith(prefix)}
        assert "PATH" in names, prefix
        assert not names & set(PROVIDER_ENV), prefix
        assert names <= SCANNER_ENV_ALLOWED, prefix


def test_clawscan_caps_a_long_summary_at_80_rows_and_still_exits_cleanly(tmp_path, repo):
    long = "s" * 200
    for i in range(600):
        write(repo, f"skills/core/{long}{i:03d}/SKILL.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "many")
    out = tmp_path / "report"

    result = run_clawscan(tmp_path, repo, out, scanner=FAKE_CLAWSCAN.replace("NONE", "HIGH"))

    assert result.returncode == 0, result.stderr[-2000:]
    rows = [line for line in (out / "summary.md").read_text().splitlines() if line.startswith("| `")]
    assert len(rows) == 80
    assert "Scanned 600 skills" in result.stdout


def test_release_notes_list_each_skill_inside_a_pack_that_has_no_skill_md(repo):
    write(repo, "skills/engineering/pack/kept/SKILL.md", "one\n")
    write(repo, "skills/engineering/pack/old/SKILL.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    git(repo, "tag", "v0.1.0")
    git(repo, "rm", "-q", "-r", "skills/engineering/pack/old")
    write(repo, "skills/engineering/pack/new/SKILL.md")
    write(repo, "skills/engineering/pack/kept/SKILL.md", "two\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "two")
    git(repo, "tag", "v0.2.0")

    result = run_script(NOTES, repo, "v0.2.0")

    assert result.returncode == 0, result.stderr
    assert "- added: `skills/engineering/pack/new`" in result.stdout
    assert "- removed: `skills/engineering/pack/old`" in result.stdout
    assert "- changed: `skills/engineering/pack/kept`" in result.stdout
    assert "`skills/engineering/pack`" not in result.stdout


BROKEN_CLAWSCAN = FAKE_CLAWSCAN.replace(
    'echo \'{"status"',
    'case "$output" in *bad*) echo \'{"status":"completed","scanners":{"cisco":{"raw":"crashed"}}}\' > "$output"; exit 0;; esac\necho \'{"status"',
)


def test_clawscan_still_writes_the_summary_when_one_scanner_result_is_malformed(tmp_path, repo):
    for name in ("bad", "good"):
        write(repo, f"skills/core/{name}/SKILL.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "two")
    out = tmp_path / "report"

    result = run_clawscan(tmp_path, repo, out, scanner=BROKEN_CLAWSCAN)

    assert result.returncode == 0, result.stderr[-2000:]
    summary = (out / "summary.tsv").read_text()
    assert "skills/core/bad\tunparseable" in summary
    assert "skills/core/good\tcompleted" in summary
    assert "`skills/core/bad` | unparseable" in (out / "summary.md").read_text()


def test_release_notes_follow_the_skill_manifest_not_the_folder(repo):
    write(repo, "skills/core/going/SKILL.md")
    write(repo, "skills/core/going/notes.md")
    write(repo, "skills/core/coming/notes.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    git(repo, "tag", "v0.1.0")
    git(repo, "rm", "-q", "skills/core/going/SKILL.md")
    write(repo, "skills/core/coming/SKILL.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "two")
    git(repo, "tag", "v0.2.0")

    result = run_script(NOTES, repo, "v0.2.0")

    assert result.returncode == 0, result.stderr
    assert "- removed: `skills/core/going`" in result.stdout
    assert "- added: `skills/core/coming`" in result.stdout


def test_release_notes_ignore_an_edit_to_a_pack_folder_that_is_not_a_skill(repo):
    write(repo, "skills/engineering/pack/one/SKILL.md")
    write(repo, "skills/engineering/pack/README.md", "a\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "one")
    git(repo, "tag", "v0.1.0")
    write(repo, "skills/engineering/pack/README.md", "b\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "two")
    git(repo, "tag", "v0.2.0")

    result = run_script(NOTES, repo, "v0.2.0")

    assert result.returncode == 0, result.stderr
    assert "removed" not in result.stdout
    assert "No skill changes." in result.stdout
