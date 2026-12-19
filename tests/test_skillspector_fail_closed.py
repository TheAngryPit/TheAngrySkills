import tempfile
import unittest
from pathlib import Path
from test_security_admission_pipeline import load_pipeline, materialize_fixtures


class SkillspectorFailClosed(unittest.TestCase):
    def test_missing_failed_and_unverified_are_not_clean(self):
        pipeline = load_pipeline()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixtures = materialize_fixtures(root)
            for name, script in [('missing', None), ('failed', '#!/bin/sh\nexit 1\n'), ('zero', '#!/bin/sh\necho nonsense\nexit 0\n')]:
                command = root / name
                if script:
                    command.write_text(script)
                    command.chmod(0o700)
                report = pipeline.run_skillspector(fixtures / 'safe-basic', root / ('report-' + name), str(command), 5)
                self.assertEqual(report['verdict'], 'needs_human_review', name)
                self.assertNotEqual(report['skillspector']['status'], 'passed', name)

    def test_timeout_preserves_partial_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixtures = materialize_fixtures(root)
            command = root / "slow"
            command.write_text("#!/bin/sh\nprintf partial\nexec sleep 3\n")
            command.chmod(0o700)
            report = load_pipeline().run_skillspector(fixtures / "safe-basic", root / "report", str(command), 1)
            self.assertEqual(report["verdict"], "needs_human_review")
            self.assertEqual(report["skillspector"]["status"], "timeout")
            self.assertEqual(Path(report["skillspector"]["stdout_path"]).read_bytes(), b"partial")


if __name__ == '__main__':
    unittest.main()
