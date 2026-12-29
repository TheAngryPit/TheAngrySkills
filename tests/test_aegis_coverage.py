import json
from pathlib import Path
import subprocess
import sys
import unittest
from tempfile import TemporaryDirectory

CLI = Path(__file__).resolve().parents[1] / "skills/core/aegis-html-ledger/scripts/ledger.py"


class Coverage(unittest.TestCase):
    def read(self, text, flag="--coverage", code=0):
        with TemporaryDirectory() as root:
            path = Path(root) / "ISA.md"
            path.write_text(text, encoding="utf-8")
            result = subprocess.run([sys.executable, "-IB", str(CLI), root, flag],
                                    cwd=root, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, code, result.stderr)
            self.assertEqual(list(Path(root).iterdir()), [path])
            self.assertEqual(path.read_text(encoding="utf-8"), text)
            return json.loads(result.stdout) if result.stdout else result.stderr

    def test_judgment_and_commands_are_data(self):
        value = self.read("""## Criteria
- ISC-1: result — `touch unexpected` => `ok`
## Open
- ISC-2: clarification
## Only Pit can judge
- ISC-3: title — yes: "yes" (chat-4)
- ISC-4: colors
""")
        self.assertEqual(value["criteria"][0]["expect"], "ok")
        self.assertEqual(value["open"][0]["id"], "ISC-2")
        self.assertEqual(value["human"][0]["source"], "chat-4")
        self.assertIsNone(value["human"][1]["recorded_yes"])
        self.assertEqual(value["declared"], "0/1")
        self.assertIsNone(value["criteria"][0]["verified"])

    def test_declared_is_not_verified(self):
        doc = "## Criteria\n- [x] ISC-1: delivery\n## Verification\n- ISC-1: "
        self.assertIn("ISC-1", self.read(doc + "not verified yet", "--audit", 1))
        self.assertIn("ISC-1", self.read(doc + "por verificar", "--audit", 1))
        result = self.read(doc + "lab only")
        self.assertEqual(result["declared"], "1/1")
        self.assertIsNone(result["criteria"][0]["verified"])
        self.assertEqual(set(self.read(doc + "lab only", "--summary")),
                         {"schema", "sha256", "progress", "pending", "conflicts"})

    def test_links_and_cycles(self):
        doc = "## Criteria\n- ISC-1: upload (after: ISC-2) — `test -e a`\n- ISC-2: build"
        self.assertEqual(self.read(doc)["criteria"][0]["after"], ["ISC-2"])
        self.assertFalse(self.read(doc)["findings"])
        self.assertTrue(self.read(doc.replace("(after:", "(after: ISC-9) (after:"), code=1)["findings"])
        self.assertTrue(self.read(doc + " (after: ISC-1)", code=1)["findings"])
        self.assertTrue(self.read(doc + " (after: ISC-3)", code=1)["findings"])
        self.read(doc + "\n## Open\n- ISC-2: wrong", code=1)

    def test_table_and_unsupported_rows(self):
        doc = """## Criteria
- [~] ISC-1: compare
## Test Strategy
| type | isc | threshold | tool | check |
| --- | --- | --- | --- | --- |
| compare | ISC-1 | zero | diff | sort \\| diff |
"""
        report = self.read(doc)
        self.assertEqual(report["criteria"][0]["strategy"]["threshold"], "zero")
        self.assertFalse(report["findings"])
        self.assertTrue(self.read(doc + "| broken |\n", code=1)["findings"])
        self.assertTrue(self.read(doc + "| assert | ISC-1 | zero | diff | duplicate |\n", code=1)["findings"])
        self.assertTrue(self.read("## Open\n- ISC-1: text", code=1)["findings"])

    def test_partial_input_and_interruption(self):
        doc = "## Criteria\n- ISC-1: upload\n"
        self.assertTrue(self.read(doc + "??", code=1)["findings"])
        record = "operation: job-3\noperation_state: interrupted\ninspect: check ticket\n"
        self.assertTrue(self.read(record + doc, code=1)["pending"])


if __name__ == "__main__":
    unittest.main()


def test_receipt_scope_and_work_drift(tmp_path):
    import hashlib
    project = tmp_path / "work"
    project.mkdir()
    isa = project / "ISA.md"
    content = "## Criteria\n- ISC-1: build\n- ISC-2: ship (after: ISC-1)\n"
    isa.write_text(content)
    task = project / "output"
    task.write_bytes(b"first")
    index = tmp_path / "receipts.json"

    def report(*options, status=0):
        proc = subprocess.run([sys.executable, "-IB", str(CLI), str(project), "--coverage", *options],
                              capture_output=True, timeout=10)
        assert proc.returncode == status, proc.stderr
        return json.loads(proc.stdout)

    fp = report()["criteria"][0]["fingerprint"]
    entry = dict(criterion=fp, files={"output": hashlib.sha256(b"first").hexdigest()},
                 scope="lab", revision="rev1", ref="receipt1", result="pass")
    options = ["--receipts", str(index), "--scope"]

    def save():
        index.write_text(json.dumps({"schema":"aegis.receipts.v1","receipts":{"ISC-1":entry},
                                     "requirements":{"REQ-1":["ISC-1","ISC-2"]}}))
    save()
    assert "ISC-2" not in report(*options, "production")["ready"]
    r = report(*options, "lab")
    assert r["ready"] == ["ISC-2"]
    assert r["requirements"]["REQ-1"] == ["ISC-1", "ISC-2"]
    isa.write_text(content.replace("ship", "deploy"))
    assert report(*options, "lab")["criteria"][0]["verified"]["passed"]
    isa.write_text(content.replace("build", "rebuild"))
    assert report(*options, "lab", status=1)["criteria"][0]["verified"] is None
    isa.write_text(content)
    entry["expires"] = "2020-01-01T00:00:00Z"
    save()
    assert report(*options, "lab", status=1)["criteria"][0]["receipt"]["state"] == "expired"
    del entry["expires"]
    save()
    task.unlink()
    assert report(*options, "lab", status=1)["criteria"][0]["receipt"]["state"] == "unavailable"
    task.write_bytes(b"other")
    assert report(*options, "lab", status=1)["criteria"][0]["receipt"]["state"] == "changed"
    task.write_bytes(b"first")
    isa.write_text("## Criteria\n- ISC-1: build\n")
    assert "REQ-1" in str(report(*options, "lab", status=1)["findings"])


def test_hook_render_cannot_downgrade_evidence(tmp_path, monkeypatch):
    import hashlib
    import os
    project = (tmp_path / "work").resolve()
    project.mkdir()
    home = tmp_path.resolve() / "operator"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    (project / "ISA.md").write_text("## Criteria\n- ISC-1: result\n")
    output = project / "receipt.json"
    output.write_bytes(b"passed")
    index = home / "approved.json"
    key = hashlib.sha256(os.fsencode(str(project))).hexdigest()
    profile = home / ".config/aegis-ledger/profiles" / (key + ".json")
    profile.parent.mkdir(parents=True)
    cmd = [sys.executable, "-IB", str(CLI), str(project)]

    def run(*extra, status=0):
        proc = subprocess.run(cmd + list(extra), capture_output=True, timeout=12)
        assert proc.returncode == status, proc.stderr
        return proc.stdout

    def binding(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    fp = json.loads(run("--coverage"))["criteria"][0]["fingerprint"]
    entry = dict(criterion=fp, files={output.name: binding(output)}, revision="r1",
                 scope="lab", ref="reviewed", result="pass")
    index.write_text(json.dumps({"schema":"aegis.receipts.v1","receipts":{"ISC-1":entry}}))
    profile.write_text(json.dumps(dict(project=str(project), scope="lab", engine=None,
                                       index=dict(path=str(index), sha256=binding(index)))))
    profile.chmod(0o600)
    assert str(output) in json.loads(run("--watch-paths"))
    run()
    run("--check")
    views = [project / name for name in ("ledger.html", "aegis-web.html")]
    original = list(map(binding, views))
    if os.name == "posix":
        import runpy
        monkeypatch.syspath_prepend(str(CLI.parent))
        bindings = runpy.run_path(str(CLI.parent / "bindings.py"))
        stamp = bindings["stamp"]
        before = stamp(project / "ISA.md", None)
        output.unlink()
        output.symlink_to(index)
        assert before != stamp(project / "ISA.md", None)
        run("--watch-paths", status=1)
        run()
        assert "unavailable" in views[0].read_text()
        output.unlink()
    output.write_bytes(b"failed")
    run()
    assert all(binding(path) != old for path, old in zip(views, original))
    run("--check", status=1)
    assert json.loads(run("--coverage", status=1))["criteria"][0]["verified"] is None
    output.write_bytes(b"passed")
    run()
    run("--check")
    profile.unlink()
    run(status=1)
    run("--check", status=1)
    assert original == list(map(binding, views))


def test_watch_recovers_from_incomplete_index(tmp_path):
    import time
    project = tmp_path / "work"
    project.mkdir()
    (project / "ISA.md").write_text("## Criteria\n- ISC-1: result\n")
    index = tmp_path / "receipts.json"
    index.write_text("{}")
    cmd = [sys.executable, "-IB", str(CLI), str(project), "--watch", "--receipts", str(index)]
    with subprocess.Popen(cmd, stderr=subprocess.PIPE, text=True) as proc:
        try:
            time.sleep(0.5)
            assert proc.poll() is None, proc.stderr.read()
            assert not (project / "ledger.html").exists()
            index.write_text(json.dumps({"schema":"aegis.receipts.v1","receipts":{}}))
            deadline = time.monotonic() + 8
            while not (project / "ledger.html").exists() and time.monotonic() < deadline:
                time.sleep(0.1)
            assert (project / "aegis-web.html").exists()
        finally:
            proc.terminate()
            proc.wait(timeout=5)


def test_watch_retries_blood_without_a_file_change(tmp_path, monkeypatch):
    import runpy
    from types import SimpleNamespace
    import pytest
    monkeypatch.syspath_prepend(str(CLI.parent))
    main = runpy.run_path(str(CLI))["main"]
    project = tmp_path / "work"
    project.mkdir()
    pins = {"a": "0" * 64}
    (project / "ISA.md").write_text("## Criteria\n- ISC-1: result\n## Evidence bindings\n```json\n"
                                    + json.dumps(dict(files=[], pins=pins)) + "\n```\n")
    clock = [0]
    calls = []

    def advance(seconds):
        clock[0] += seconds
        if clock[0] > 28:
            raise StopIteration

    def observe(*args):
        calls.append(clock[0])
        if clock[0] < 8:
            raise OSError()
        return dict(observed=1, changed=[])

    monkeypatch.setattr(sys, "argv", [str(CLI), str(project), "--watch", "--blood", sys.executable])
    monkeypatch.setitem(main.__globals__, "time", SimpleNamespace(monotonic=lambda: clock[0], sleep=advance))
    namespace = main.__globals__["review"].__globals__
    reviewer = namespace["blood_review"]
    monkeypatch.setitem(namespace, "blood_review", observe)
    with pytest.raises(StopIteration):
        main()
    assert any(8 <= t <= 22 for t in calls)
    assert len(calls) < 10
    assert "Blood observation unavailable" not in (project / "ledger.html").read_text()

    (project / "ISA.md").write_text("## Criteria\n- ISC-1: result\n")
    monkeypatch.setitem(namespace, "blood_review", reviewer)
    clock[0] = 28
    with pytest.raises(StopIteration):
        main()
    assert "Blood observation unavailable" in (project / "ledger.html").read_text()
