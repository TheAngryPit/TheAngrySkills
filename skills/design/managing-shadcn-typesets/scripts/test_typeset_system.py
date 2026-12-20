#!/usr/bin/env python3

import importlib.util
import json
import os
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("typeset_system.py")
SPEC = importlib.util.spec_from_file_location("typeset_system", SCRIPT)
assert SPEC and SPEC.loader
TYPESET_SYSTEM = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TYPESET_SYSTEM)


class TypesetSystemTests(unittest.TestCase):
    def run_cli(self, *args: str, expected: int = 0) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            ["python3", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        return result

    def test_registry_validates(self) -> None:
        payload = json.loads(self.run_cli("validate").stdout)
        self.assertTrue(payload["valid"])

    def test_install_is_dry_run_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli("install", "--project", directory, "--preset", "chat")
            payload = json.loads(result.stdout)
            self.assertTrue(payload["apply_required"])
            self.assertFalse((Path(directory) / "styles" / "typeset.css").exists())

    def test_apply_materializes_project_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.run_cli("install", "--project", directory, "--preset", "docs", "--apply")
            target = Path(directory) / "styles"
            self.assertIn("Copyright (c) 2023 shadcn", (target / "typeset.css").read_text())
            self.assertTrue((target / "typeset-presets.css").is_file())
            provenance = json.loads((target / "typeset-provenance.json").read_text())
            registry = json.loads(TYPESET_SYSTEM.PROVENANCE_PATH.read_text())
            self.assertEqual(provenance["registry_version"], registry["registry_version"])
            self.assertEqual(provenance["selected_preset"], "docs")
            current = json.loads(self.run_cli("check-project", "--project", directory).stdout)
            self.assertTrue(current["current"])

    @unittest.skipIf(sys.platform == "win32", "requires unprivileged symlinks")
    def test_install_rejects_linked_destinations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "site"
            project.mkdir()
            styles = project / "styles"
            styles.symlink_to(root, target_is_directory=True)
            args = ("install", "--project", str(project), "--preset", "docs", "--apply", "--overwrite")
            self.run_cli(*args, expected=2)
            self.assertFalse((root / "typeset.css").exists())
            styles.unlink()
            styles.mkdir()
            (styles / "typeset.css").symlink_to(root / "absent")
            self.run_cli(*args, expected=2)
            self.assertFalse((root / "absent").exists())

    def test_collision_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "styles"
            target.mkdir()
            (target / "typeset.css").write_text("local", encoding="utf-8")
            self.run_cli("install", "--project", directory, "--preset", "docs", "--apply", expected=2)
            self.assertEqual((target / "typeset.css").read_text(), "local")

    def test_project_drift_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.run_cli("install", "--project", directory, "--preset", "chat", "--apply")
            for name in ("typeset.css", "typeset-presets.css"):
                with self.subTest(name=name):
                    target = Path(directory) / "styles" / name
                    contents = target.read_bytes()
                    target.write_bytes(contents + b"\n.local-change {}\n")
                    result = self.run_cli("check-project", "--project", directory, expected=1)
                    self.assertIn(f"drift detected in {name}", result.stdout)
                    target.write_bytes(contents)

    def test_new_preset_is_candidate_and_dry_run(self) -> None:
        result = self.run_cli(
            "create-preset",
            "--name", "release-notes",
            "--surface", "release notes",
            "--size", "14px",
            "--leading", "1.6",
            "--flow", "1em",
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["catalog_entry"]["status"], "candidate")
        self.assertTrue(payload["apply_required"])

    def test_check_upstream_exposes_review_gate_flag(self) -> None:
        result = self.run_cli("check-upstream", "--help")
        self.assertIn("--fail-on-update", result.stdout)

    def test_vendored_css_matches_pinned_sha256(self) -> None:
        provenance = json.loads(TYPESET_SYSTEM.PROVENANCE_PATH.read_text())
        self.assertEqual(
            TYPESET_SYSTEM.sha256(TYPESET_SYSTEM.UPSTREAM_CSS),
            provenance["upstream"]["css_sha256"],
        )

    def test_each_upstream_path_is_pinned_to_its_own_commit(self) -> None:
        upstream = {
            "css_path": "css",
            "css_commit": "aaa",
            "docs_path": "docs",
            "docs_commit": "bbb",
        }
        unchanged = {"css": "aaa", "docs": "bbb"}
        self.assertFalse(TYPESET_SYSTEM.upstream_status(upstream, unchanged.get)["update_available"])

        css_changed = TYPESET_SYSTEM.upstream_status(upstream, {"css": "ccc", "docs": "bbb"}.get)
        self.assertTrue(css_changed["update_available"])
        self.assertEqual(css_changed["changed_paths"], ["css"])

        repinned = {**upstream, "css_commit": "ccc"}
        self.assertFalse(
            TYPESET_SYSTEM.upstream_status(repinned, {"css": "ccc", "docs": "bbb"}.get)["update_available"]
        )

    def test_upstream_request_uses_github_token(self) -> None:
        with patch.dict(os.environ, {"GITHUB_TOKEN": "test-token"}, clear=True):
            request = TYPESET_SYSTEM.upstream_request("apps/v4/path with spaces/typeset.css")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertIn("path=apps%2Fv4%2Fpath+with+spaces%2Ftypeset.css", request.full_url)


if __name__ == "__main__":
    unittest.main()
