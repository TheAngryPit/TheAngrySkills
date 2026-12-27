import json
from pathlib import Path
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/core/model-capability-router'
EDITION = 'openclaw-subscriptions'


def test_v1_exports_only_legacy_routes_without_transport():
    script = [sys.executable, SKILL / 'scripts/check-routing-profiles.py', '--print-contract', '--edition', EDITION]
    default = json.loads(subprocess.check_output(script))
    legacy = json.loads(subprocess.check_output(script + ['--contract-version', '1']))
    current = json.loads(subprocess.check_output(script + ['--contract-version', '2']))
    assert default == legacy
    assert legacy['version'] == 1
    assert len(legacy['routes']) == 11
    for purpose, choices in current['routes'].items():
        primary = next(item for item in choices if item['provider'] == 'openai')
        compatible = [primary, *(item for item in choices if item['provider'] == 'google')]
        assert legacy['routes'][purpose] == [
            {key: value for key, value in item.items() if key != 'transport'} for item in compatible
        ]


def test_native_v2(tmp_path):
    dest = tmp_path / 'native'
    subprocess.run([sys.executable, ROOT / 'scripts/build-openclaw-router.py', dest, '--contract-version', '2'], check=True)
    data = json.loads((dest / 'references/routing-contract.json').read_bytes())
    assert data['version'] == 2 and len(data['routes']) == 11
    routes = data['routes']
    assert [c['provider'] for c in routes['code']] == ['openai', 'anthropic', 'xai']
    expected = {
        'main':['xai','google'], 'delegation':['xai','google'], 'code':['anthropic','xai'], 'research':['anthropic','google'],
        'judgment':['xai'], 'verification':[], 'utility':['google'], 'triage':[], 'knowledge':['xai','google'],
        'consolidation':['xai'], 'maintenance':['google'],
    }
    for purpose, choices in routes.items():
        assert choices[0]['provider']=='openai'
        assert [c['provider'] for c in choices[1:]]==expected[purpose]
        assert all(c['effort']==choices[0]['effort'] for c in choices)
        assert not any('opus' in c['model'] or 'haiku' in c['model'] for c in choices)
    assert routes['code'][1]['transport'] == 'claude-cli'
    assert len(routes['verification']) == 1
    assert routes['verification'][0]['model'] == 'gpt-6-luna'
    assert all(c['capabilities'] for row in routes.values() for c in row)


def test_validate_policy(tmp_path):
    import runpy
    router = runpy.run_path(str(SKILL / 'scripts/check-routing-profiles.py'))
    policy = json.loads((SKILL / 'references/routing-profiles.json').read_bytes())
    oc = policy[EDITION]
    aliases = oc['candidates']
    for key, value in [('model', 'claude-fable-5-5'), ('model', 'carbon'), ('provider', 'openrouter'),
                       ('model', 'gpt-6.2-sol'), ('transport', 'api'), ('effort', 'invalid'),
                       ('account', 'untrusted'), ('transport', 'google-plan')]:
        good = aliases['sonnet']
        aliases['sonnet'] = {**good, key: value}
        with pytest.raises(ValueError):
            router['contract'](policy, EDITION, 2)
        aliases['sonnet'] = good
    for purpose, bad in [('verification', ['primary','grok']), ('main', ['primary', 'primary']),
                         ('utility', []), ('main', ['unknown']), ('code', ['primary','sonnet','sonnet'])]:
        good = oc['routes'][purpose]
        oc['routes'][purpose] = bad
        with pytest.raises(ValueError):
            router['contract'](policy, EDITION, 2)
        oc['routes'][purpose] = good
    oc['routes']['code'] = ['grok-high','primary']
    assert router['contract'](policy, EDITION, 2)['routes']['code'][0]['provider'] == 'xai'


def test_v2_tracks_source_and_does_not_change_other_readers(tmp_path):
    import shutil
    src = tmp_path / 'source'
    shutil.copytree(SKILL, src)
    script = [sys.executable, src / 'scripts/check-routing-profiles.py']
    legacy = {edition: subprocess.check_output(script + ['--print-contract', '--edition', edition])
              for edition in ('gpt-only', 'claude-subscription', EDITION)}
    path = src / 'references/routing-profiles.json'
    data = json.loads(path.read_text())
    data[EDITION]['candidates']['grok-high']['model'] = 'grok-4.7-build-fast'
    path.write_text(json.dumps(data))
    for edition, old in legacy.items():
        assert old == subprocess.check_output(script + ['--print-contract', '--edition', edition])
    dest = tmp_path / 'new'
    subprocess.run([sys.executable, ROOT / 'scripts/build-openclaw-router.py', dest,
                    '--source', src, '--contract-version', '2'], check=True)
    routes = json.loads((dest / 'references/routing-contract.json').read_bytes())['routes']
    assert routes['judgment'][1]['model'] == routes['code'][2]['model'] == 'grok-4.7-build-fast'
    assert routes['main'][1]['model'] == 'grok-4.7'
    assert subprocess.run(script + ['--print-contract','--edition','gpt-only','--contract-version','2'],
                          capture_output=True).returncode


def test_claude_exact_subscription_candidates_preserve_tier_and_effort():
    import runpy
    script = SKILL / 'scripts/check-routing-profiles.py'
    contract = runpy.run_path(str(script))['contract']
    data = json.loads((SKILL / 'references/routing-profiles.json').read_bytes())
    name = 'claude-subscription'
    legacy = contract(data, name)
    current = contract(data, name, 2)
    assert current['explicit_only'] == legacy['explicit_only'] and 'fable' in current['explicit_only']
    pins = {'opus':'claude-opus-5-6', 'sonnet':'claude-sonnet-5-6', 'haiku':'claude-haiku-5-5'}
    assert current['routes'] == {
        purpose: [dict(row, model=pins[row['model']], transport='claude-cli') for row in choices]
        for purpose, choices in legacy['routes'].items()
    }
    assert current['routes']['maintenance'][0]['model'] == pins['haiku']
    for alias in ['sonnet', 'claude-fable-5-6', 'claude-opus-5-6', 'claude-sonnet-latest']:
        data[name]['approved_ids']['sonnet'] = alias
        with pytest.raises(ValueError):
            contract(data, name, 2)


def test_grok_build_verification_is_explicit_and_never_a_gateway_fallback():
    import runpy
    script = SKILL / 'scripts/check-routing-profiles.py'
    module = runpy.run_path(str(script))
    data = json.loads((SKILL / 'references/routing-profiles.json').read_bytes())
    policy = data[EDITION]
    command = [sys.executable, script, '--print-verification', 'grok-build']
    selected = json.loads(subprocess.check_output(command))
    assert selected == dict(policy['candidates']['grok'], host='grok-build', purpose='verification',
                            transport='grok-cli-subscription', capabilities=['instructions','tools'], fallback=[])
    assert subprocess.run(command+['--print-contract'],capture_output=True).returncode
    assert subprocess.run(command[:-1]+['codex'],capture_output=True).returncode
    gateway = module['contract'](data, EDITION, 2)['routes']['verification']
    assert [r['provider'] for r in gateway] == ['openai']
    policy['candidates']['grok']['effort'] = 'low'
    assert module['verification'](data,'grok-build')['effort'] == 'low'
    for k in ['sonnet', 'unknown', 'primary']:
        policy['verification_hosts']['grok-build'] = k
        with pytest.raises((KeyError,ValueError)):
            module['verification'](data,'grok-build')
    policy['verification_hosts']['grok-build'] = 'grok'
    policy['candidates']['grok']['transport'] = 'api'
    with pytest.raises(ValueError):
        module['verification'](data,'grok-build')
