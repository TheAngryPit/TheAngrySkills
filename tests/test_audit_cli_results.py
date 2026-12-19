import os
from pathlib import Path
import subprocess
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/theangry-skills.mjs"


class AuditResults(unittest.TestCase):
    def test_bad_evidence_does_not_replace_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            proof = directory / "proof.md"
            proof.write_text("verified")
            command = ["node", CLI, "check", "--strict", "--root", directory, "--emit-proof", proof]
            for root in (directory, directory / "absent"):
                command[5] = root
                self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
                self.assertEqual(proof.read_text(), "verified")
            command[5] = directory
            fake = directory / "python3"
            fake.write_text('#!/bin/sh\necho "$EVIDENCE"\n')
            fake.chmod(0o700)
            env = dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"])
            for invalid in ("{}", '{"profile":"shared","results":[]}',
                            '{"profile":"shared","results":[{"counts":{"warning":0}}]}'):
                result = subprocess.run(command, env=dict(env, EVIDENCE=invalid), capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(proof.read_text(), "verified")
            for evidence, ok in [('{"checks":[]}', False), ('{"checks":[{"ok":false}]}', False),
                                 ('{"checks":[{"ok":true,"package":"example","version":"1"}]}', True)]:
                result = subprocess.run(["node", CLI, "check-external-auditors", "--json"],
                                        env=dict(env, EVIDENCE=evidence), capture_output=True)
                self.assertEqual(result.returncode == 0, ok)
