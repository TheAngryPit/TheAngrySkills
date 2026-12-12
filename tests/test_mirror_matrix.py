import json
import os
from pathlib import Path
import subprocess
import sys

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/mirror-matrix.py"

def test_mirror_revision_and_completeness(tmp_path):
    (tmp_path/"config").mkdir()
    (tmp_path/"config/mirror-sources.json").write_text(json.dumps(
        dict(sources=[dict(id="marketing", destination_root="local")])))
    directory = tmp_path/"local/example"
    directory.mkdir(parents=True)
    (directory/"SKILL.md").touch()
    (directory/"MIRROR.md").write_text("Commit: " + "a"*40 + "\n")
    def verify(plan, unit):
        env = dict(os.environ, PLAN=json.dumps(plan))
        env.pop("UNIT", None)
        if unit:
            env["UNIT"] = unit
        return subprocess.run([sys.executable, SCRIPT, "verify"], cwd=tmp_path, env=env).returncode
    plan = {"marketing":"a"*40, "hyperframes":"b"*40}
    assert verify(plan, "marketing") == 0
    assert verify(plan, None) != 0
    assert verify(dict(plan, marketing="c"*40), "marketing") != 0
    assert verify({"marketing":"a"*40}, "marketing") != 0
