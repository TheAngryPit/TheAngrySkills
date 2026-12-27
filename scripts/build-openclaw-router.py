"""Build the native skill in a new directory from the validated shared policy."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'scripts/openclaw-router'


def build(source, dest, version=1):
    contract = subprocess.check_output([sys.executable, str(source / 'scripts/check-routing-profiles.py'),
                                        '--edition', 'openclaw-subscriptions', '--print-contract', '--contract-version', str(version)])
    text = (source / 'SKILL.md').read_text()
    principle = text.split('### Automatic work\n\n', 1)[1].split('\n\n', 1)[0]
    guide = (ASSETS / 'guide.md').read_text().format(eligibility=principle)
    dest.mkdir()
    for folder in ('references', 'assets', 'agents'):
        (dest / folder).mkdir()
    (dest / 'SKILL.md').write_text(guide)
    (dest / 'references/routing-contract.json').write_bytes(contract)
    shutil.copyfile(source / 'references/openclaw-subscriptions.md', dest / 'references/openclaw-subscriptions.md')
    shutil.copyfile(ASSETS / 'openai.yaml', dest / 'agents/openai.yaml')
    shutil.copyfile(ASSETS / 'icon.png', dest / 'assets/icon.png')
    shutil.copyfile(ROOT / 'LICENSE', dest / 'LICENSE.txt')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract-version', type=int, choices=(1, 2), default=1)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--source', type=Path, default=ROOT / 'skills/core/model-capability-router')
    args = parser.parse_args()
    build(args.source, args.destination, args.contract_version)
