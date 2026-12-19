import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'skills/core/model-capability-router'
DIST = ROOT / 'clawhub/skills/model-capability-router'
PRESET = ROOT / 'clawhub/skills/model-routing-preset-builder/references/pstack-role-presets.json'


def test_openclaw_guides_match_source_without_shipping_maintenance_tools():
    assert not list(DIST.rglob("*.py"))
    assert not (DIST / "references/routing-profiles.json").exists()
    for skill in (SOURCE, DIST):
        result = subprocess.run([sys.executable, str(SOURCE / "scripts/check-routing-profiles.py"),
                                 "--target", str(skill), "--preset", str(PRESET),
                                 "--variant", "openclaw-authoring"],
                                capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
    policy = json.loads((SOURCE / 'references/routing-profiles.json').read_text())
    assert json.loads((SOURCE / 'references/pstack-role-presets.json').read_text()) == policy['preset_projections']['openclaw-authoring']
