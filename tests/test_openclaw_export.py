import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ROUTER = ROOT / 'skills/core/model-capability-router'
BUILD = ROOT / 'scripts/build-openclaw-router.py'


def test_native_export_changes_with_policy_and_keeps_preview(tmp_path):
    src = tmp_path / 'source'
    shutil.copytree(ROUTER, src)
    policy = src / 'references/routing-profiles.json'
    data = json.loads(policy.read_text())
    target = data['gpt-only']['routes']['maintenance']
    worker = next(row for row in data['gpt-only']['profiles'] if row['task'] == target)
    before = worker['effort']
    worker['effort'] = 'high' if before != 'high' else 'medium'
    preview = next(row for row in data['openclaw-subscriptions']['profiles'] if row['task'] == 'General worker')
    preview['boundary'] = 'Modified preview boundary'
    policy.write_text(json.dumps(data))
    dest = tmp_path / 'native'
    cmd = [sys.executable, str(BUILD), str(dest), '--source', str(src)]
    assert subprocess.run(cmd, capture_output=True).returncode and not dest.exists()
    checker = [sys.executable, str(src / 'scripts/check-routing-profiles.py')]
    subprocess.run(checker + ['--write'], check=True)
    subprocess.run(cmd, check=True)
    assert {p.relative_to(dest).as_posix() for p in dest.rglob('*') if p.is_file()} == {
        'SKILL.md', 'LICENSE.txt', 'agents/openai.yaml', 'assets/icon.png',
        'references/routing-contract.json', 'references/openclaw-subscriptions.md'}
    actual = (dest / 'references/routing-contract.json').read_bytes()
    assert actual == subprocess.check_output(checker + ['--print-contract', '--edition', 'openclaw-subscriptions'])
    contract = json.loads(actual)
    assert len(contract['routes']) == 11 and contract['routes']['maintenance'][0]['effort'] == worker['effort']
    assert len(contract['routes']['verification']) == 1
    assert not any(c['model'] in contract['explicit_only'] for values in contract['routes'].values() for c in values)
    guide = dest / 'references/openclaw-subscriptions.md'
    snapshot = tmp_path / 'preview.json'
    snapshot.write_text(json.dumps({'roles': {'General worker': {
        'model': {'value': None, 'binding': 'unbound'}, 'effort': {'value': None, 'binding': 'unbound'},
        'runtime': 'local', 'billing': 'subscription', 'fallback': None}}, 'available_models': {}}))
    result = subprocess.check_output([sys.executable, str(ROOT / 'skills/core/model-routing-preset-builder/scripts/preview.py'),
                                      '--edition', 'openclaw-subscriptions', '--policy', str(guide), '--snapshot', str(snapshot)])
    assert 'Modified preview boundary' in json.loads(result)['roles'][0]['guidance']
    assert subprocess.run(cmd, capture_output=True).returncode
