import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

PATH = Path(__file__).resolve().parents[1] / 'skills/core/skill-catalog-curator/scripts/check_external_auditors.py'
spec = importlib.util.spec_from_file_location('external_auditors_test', PATH)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)


class ExternalAuditorTests(unittest.TestCase):
    def test_metadata_validation(self):
        for stdout, expected in [('{"version":"1.0.0"}', True), ('{}', False), ('[]', False), ('invalid', False), ('{"version":""}', False), ('{"version":"1","time":[]}', False)]:
            with self.subTest(stdout=stdout), patch.object(module.subprocess, 'run', return_value=SimpleNamespace(stdout=stdout)):
                self.assertEqual(module.npm_view('example').ok, expected)

    def test_unavailable_and_crash(self):
        for error in (FileNotFoundError(), module.subprocess.CalledProcessError(1, 'npm')):
            with self.subTest(error=error), patch.object(module.subprocess, 'run', side_effect=error):
                self.assertFalse(module.npm_view('example').ok)

if __name__ == '__main__':
    unittest.main()
