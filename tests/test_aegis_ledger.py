import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/core/aegis-html-ledger/scripts/ledger.py"
WRITER = ROOT / "skills/engineering/continuity-handoff/scripts/write-continuity-packet.mjs"
SOURCE = """Step: Cutover
Owner: Sam
Revision: r17
Last proof: 8 imports passed
Blocker: none
Next action: Monitor
## Decisions
D1: Replace bulk import with batches because bulk exceeded memory.
D2: Proposal only: change storage.
"""


def run(*cmd, success=True):
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    assert (result.returncode == 0) == success, result.stderr
    return result.stdout if success else result.stdout + result.stderr


@pytest.fixture
def project(tmp_path):
    (tmp_path / "ISA.md").write_text(SOURCE)
    return tmp_path


def ledger(project, *flags, **kwargs):
    return run(sys.executable, "-B", CLI, project, *flags, **kwargs)


def test_refresh_is_deterministic_and_rebuilds_without_history(project):
    view = project / "ledger.html"
    ledger(project)
    old = view.read_bytes()
    stamp = view.stat().st_mtime_ns
    ledger(project)
    assert view.stat().st_mtime_ns == stamp
    view.unlink()
    ledger(project)
    assert view.read_bytes() == old
    source = project / "ISA.md"
    assert source.read_text() == SOURCE
    source.write_text(SOURCE.replace("Sam", "Jo <script>alert(1)</script>"))
    ledger(project, "--check", success=False)
    assert view.read_bytes() == old
    ledger(project)
    ledger(project, "--check")
    page = view.read_text()
    assert "Sam" not in page and "&lt;script&gt;" in page and "<script>" not in page
    assert page.count("bulk exceeded memory") == 1
    assert page.index("Proposals</h2>") < page.index("change storage")


def test_git_identity_and_handoff(project):
    def git(*args):
        return run("git", "-C", project, "-c", "user.name=Local", "-c",
                   "user.email=local@example.invalid", "-c", "commit.gpgsign=false", *args).strip()
    git("init", "-q")
    git("commit", "--allow-empty", "-qm", "Initialize")
    assert json.loads(ledger(project, "--json"))["git_status"] == "Local changes"
    git("add", "ISA.md")
    assert json.loads(ledger(project, "--json"))["git_status"] == "Local changes"
    git("commit", "-qm", "Checkpoint")
    ledger(project)
    info = json.loads(ledger(project, "--json"))
    assert info["git_object"] == git("rev-parse", "HEAD") + ":ISA.md"
    assert git("show", info["git_object"]) == SOURCE.strip()
    digest = info["sha256"]
    assert digest == hashlib.sha256((project / "ISA.md").read_bytes()).hexdigest()
    assert f'href="#source-{digest}"' in (project / "ledger.html").read_text()
    draft = project / "draft.md"
    cmd = ["node", WRITER, "--project-root", project, "--packet-file", draft,
           "--work-slug", "orchard", "--isa-sha256", digest]
    draft.write_text("Old checkpoint")
    run(*cmd, success=False)
    draft.write_text("ISA.md " + digest)
    packet = Path(json.loads(run(*cmd))["path"])
    assert packet.read_text() == draft.read_text()
    (project / "ISA.md").write_text(SOURCE.replace("Sam", "Lee"))
    draft.write_text("Stale draft " + digest)
    run(*cmd, success=False)
    assert packet.read_text() == "ISA.md " + digest
    assert json.loads(ledger(project, "--json"))["git_object"] is None
    ledger(project, "--check", success=False)


def test_preserve_manual_view_and_last_good_output(project):
    view = project / "ledger.html"
    view.write_text("manual")
    ledger(project, success=False)
    assert view.read_text() == "manual"
    view.unlink()
    ledger(project)
    old = view.read_bytes()
    source = project / "ISA.md"
    source.write_text("Owner: A\nOwner: B")
    ledger(project, success=False)
    assert view.read_bytes() == old
    source.unlink()
    ledger(project, success=False)
    assert not source.exists() and view.read_bytes() == old


def test_foreign_symlinks_are_never_written(project):
    outside = project / "other"
    outside.write_text(SOURCE)
    view = project / "ledger.html"
    try:
        view.symlink_to(outside)
    except OSError:
        pytest.skip("Symlink creation unavailable")
    ledger(project, success=False)
    assert outside.read_text() == SOURCE
    view.unlink()
    (project / "ISA.md").unlink()
    (project / "ISA.md").symlink_to(outside)
    ledger(project, success=False)
    assert not view.exists()


def test_watch_updates_existing_page(project):
    view = project / "ledger.html"
    process = subprocess.Popen([sys.executable, "-B", CLI, project, "--watch"])
    try:
        for name in ("Sam", "Jo"):
            (project / "ISA.md").write_text(SOURCE.replace("Sam", name))
            for _ in range(80):
                if view.exists() and f"<dd>{name}</dd>" in view.read_text():
                    break
                time.sleep(0.1)
            else:
                pytest.fail("No automatic refresh")
    finally:
        process.terminate()
        process.wait(timeout=10)
    ledger(project, "--check")


def test_lifeos_projection_and_recovery(project):
    source = project / "ISA.md"
    source.write_text("""<!-- teaching example -->
---
task: "Orchard"
phase: climbing
progress: 2/2
operation: import-41
operation_state: started
inspect: Look for import-41 in receipts
next_action: Trigger import
---
## Ideal State
### L3 · One sentence
Every order arrives once.
## Features
### F1 · Imports
Owner: Lee
- [x] ISC-1: Imports work
- [ ] ISC-2: Anti: duplicate rows [DEFERRED-VERIFY]
- [ ] ISC-3: [DROPPED — see Decisions]
## Verification
- ISC-1: 8 receipts
## Articulation Log
Private draft
""")
    ledger(project)
    ledger(project, "--check")
    report = json.loads(ledger(project, "--json"))
    assert report["progress"] == "1/2" and report["declared_progress"] == "2/2"
    assert report["criteria"][1]["state"] == "deferred"
    assert report["criteria"][1]["owner"] == "Lee"
    assert report["criteria"][1]["anti"]
    assert report["criteria"][0]["proof"] == "8 receipts"
    assert report["goal"] == "Every order arrives once."
    page = (project / "ledger.html").read_text()
    assert "Private draft" not in page and "Trigger import" not in page
    assert "Look for import-41" in page and "2/2" in page
    assert "import-41" in ledger(project, "--resume", report["sha256"], success=False)
    assert source.read_text().count("import-41") == 2
    source.write_text(source.read_text().replace("operation_state: started", "operation_state: interrupted"))
    assert "changed" in ledger(project, "--resume", report["sha256"], success=False)


def test_lifeos_audit_and_resume(project):
    source = project / "ISA.md"
    source.write_text("""---
phase: complete
progress: 1/1
task: One check
---
## Criteria
- [x] ISC-1: Readable
## Verification
- ISC-2: Wrong reference
""")
    ledger(project, "--audit", success=False)
    report = json.loads(ledger(project, "--json"))
    assert any("ISC-1" in w for w in report["warnings"])
    assert any("ISC-2" in w for w in report["warnings"])
    source.write_text(source.read_text().replace("ISC-2: Wrong reference", "ISC-1: passed"))
    ledger(project, "--audit")
    digest = json.loads(ledger(project, "--json"))["sha256"]
    ledger(project, "--resume", digest)
    assert not (project / "ledger.html").exists()


def test_nested_criteria_and_fenced_examples(project):
    (project / "ISA.md").write_text("""---
task: "Nested"
phase: climbing
progress: 1/2
---
## Criteria
- [ ] ISC-1: [container] Import
  - [x] ISC-1.1: First
  - [ ] ISC-1.2: Next
~~~~
## Decisions
- fake
~~~~
## Log
- ISC-1.1: Receipt A
## Remaining Work
- [ ] Schedule migration
""")
    info = json.loads(ledger(project, "--json"))
    assert info["progress"] == "1/2"
    assert info["criteria"][0]["proof"] == "Receipt A"
    assert not info["decisions"] and info["remaining"] == ["Schedule migration"]


def test_private_summary_and_protected_mirror(project):
    source = project / "ISA.md"
    summary = json.loads(ledger(project, "--summary"))
    assert set(summary) == {"schema", "sha256", "progress", "pending", "conflicts"}
    assert summary["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
    mirror = project / "ISA.html"
    mirror.write_text("native view")
    run("node", WRITER, "--project-root", project, "--packet-file", source,
        "--output", mirror, success=False)
    assert mirror.read_text() == "native view"
    source.write_text("Operation: unknown-effect\nNext action: run again")
    ledger(project, "--json", success=False)


def test_interrupted_effect_is_inspected_once_without_replay(project):
    source = project / "ISA.md"
    receipt = project / "receipts.txt"
    source.write_text("Operation: batch-7\nOperation state: started\nInspect: Read receipts.txt\n" + SOURCE)
    digest = json.loads(ledger(project, "--json"))["sha256"]
    run(sys.executable, "-c",
        "import os,sys; f=open(sys.argv[1],'a'); f.write('batch-7\\n'); f.close(); os._exit(9)",
        receipt, success=False)
    for _ in range(2):
        result = ledger(project, "--resume", digest, success=False)
        assert "Read receipts.txt" in result
    assert receipt.read_text().splitlines() == ["batch-7"]
    source.write_text(SOURCE.replace("8 imports passed", "batch-7 confirmed in receipts.txt"))
    ledger(project, "--resume", digest, success=False)
    refreshed = json.loads(ledger(project, "--json"))
    ledger(project, "--resume", refreshed["sha256"])
    assert receipt.read_text().splitlines() == ["batch-7"]


def test_web_and_portable_are_one_checkpoint(project):
    import base64

    source = project / "ISA.md"
    source.write_text(SOURCE + "\nD3: </script><script>unexpected()</script>")
    ledger(project)
    web = project / "aegis-web.html"
    plain = project / "ledger.html"
    html = web.read_bytes()
    assert hashlib.sha256(source.read_bytes()).hexdigest().encode() in html
    assert base64.b64encode(plain.read_bytes()) in html
    assert base64.b64encode(CLI.with_name("ledger.wasm").read_bytes()) in html
    assert b"unexpected()" not in html
    assert b"<script" not in plain.read_bytes()
    stamp = web.stat().st_mtime_ns
    ledger(project)
    assert web.stat().st_mtime_ns == stamp
    web.write_bytes(html[:-1])
    assert "aegis-web.html" in ledger(project, "--check", success=False)
    ledger(project)
    assert web.read_bytes() == html
    ledger(project, "--check")


def test_foreign_web_view_prevents_partial_refresh(project):
    web = project / "aegis-web.html"
    plain = project / "ledger.html"
    web.write_text("manual")
    ledger(project, success=False)
    assert not plain.exists() and web.read_text() == "manual"
    web.unlink()
    try:
        web.symlink_to(project / "ISA.md")
    except OSError:
        pytest.skip("Symlinks unavailable")
    ledger(project, success=False)
    assert not plain.exists() and web.is_symlink() and web.read_text() == SOURCE
