"""Rebuild both Codex plugins from this checkout and Lauren's pinned upstream."""
import subprocess
import sys
import tempfile
from pathlib import Path
from build_pstack import UPSTREAM

scripts = Path(__file__).resolve().parent
url = 'https://github.com/cursor/plugins.git'
with tempfile.TemporaryDirectory() as temp:
    subprocess.run(['git','init','-q',temp],check=True)
    subprocess.run(['git','fetch','--depth=1',url,UPSTREAM],cwd=temp,check=True)
    subprocess.run(['git','checkout','-q','--detach','FETCH_HEAD'],cwd=temp,check=True)
    subprocess.run([sys.executable,scripts/'test_pstack.py',temp,scripts.parent],check=True)
if '--pinned' not in sys.argv:
    head = subprocess.check_output(['git','ls-remote',url,'HEAD'], text=True).split()[0]
    if head != UPSTREAM:
        sys.exit(f'Review cursor/plugins changes before repinning {UPSTREAM} -> {head}')
