"""Build the reviewed intermediates once per test process, outside the catalog."""
import subprocess
import sys
import tempfile
from pathlib import Path

_temp = tempfile.TemporaryDirectory()
INPUTS = Path(_temp.name) / "inputs"
_script = Path(__file__).resolve().parents[1] / "scripts/sync-cursor-plugin-skills.py"
subprocess.run([sys.executable, _script, "--render-inputs", INPUTS], check=True)
