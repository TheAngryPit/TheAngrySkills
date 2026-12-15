"""Exercise the packaged CLI against a pinned upstream fixture and real TLC."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

cli = Path(__file__).resolve().parents[1]/'plugins/pstack/skills/pstack-statechart/scripts/statechart.ts'
sample = Path(sys.argv[1]).resolve()/'pstack/skills/statechart/scripts/test/corpus/MediaPlayer'
if not os.environ.get('TLA2TOOLS'):
    sys.exit('Set TLA2TOOLS to a verified TLC jar and JAVA to the Java executable.')

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    bad = root/'bad.mjs'
    bad.write_text('throw null;\n')
    def run(view, out):
        return subprocess.run(['node','--disable-warning=ExperimentalWarning',cli,sample/'MediaPlayer.tla',
                               '--config',sample/'MediaPlayer.cfg','--view',view,'--out',out],
                              cwd=root,capture_output=True,text=True,timeout=60)
    failure = run(bad,'invalid')
    if failure.returncode!=2 or failure.stderr!='null\n' or (root/'invalid').exists():
        sys.exit(f'Unexpected failure behavior: {failure}')
    result = run(sample/'view.mjs','actual')
    if result.returncode!=1 or 'LoudWhenStopped breaks' not in result.stdout:
        sys.exit(f'Missing expected counterexample: {result}')
    if (root/'actual/chart.mmd').read_bytes()!=(sample/'chart.mmd').read_bytes():
        sys.exit('Chart differs from the upstream fixture.')
    print('Invalid view rejected cleanly. Real TLC counterexample and Mermaid chart match.')
