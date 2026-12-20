import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'skills/core/model-capability-router'
spec = importlib.util.spec_from_file_location('router', ROOT / 'scripts/check-routing-profiles.py')
router = importlib.util.module_from_spec(spec)
spec.loader.exec_module(router)

class RoutingProfiles(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((ROOT / 'references/routing-profiles.json').read_text())

    def test_existing_tables_match(self):
        router.check(ROOT, self.policy)
        actual = json.loads((ROOT / "references/pstack-role-presets.json").read_text())
        self.assertEqual(self.policy["preset_projections"]["codex"], actual)

    def test_drift_fails_and_write_repairs_only_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'references').mkdir()
            for name in router.EDITIONS:
                source = (ROOT / 'references' / (name + '.md')).read_text()
                (root / 'references' / (name + '.md')).write_text(source)
            path = root / 'references/gpt-only.md'
            original = path.read_text()
            path.write_text(original.replace('`gpt-6.3-astra`', '`wrong`', 1))
            with self.assertRaisesRegex(ValueError, 'drift'):
                router.check(root, self.policy)
            router.check(root, self.policy, write=True)
            self.assertEqual(path.read_text(), original)

    def test_preset_projection_valid_unknown_and_drift(self):
        script = ROOT / 'scripts/check-routing-profiles.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'preset.json'
            projection = self.policy['preset_projections']['codex']
            path.write_text(json.dumps(projection))
            cmd = [sys.executable, str(script), '--preset', str(path), '--variant', 'codex']
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            projection['presets']['equilibrado']['coordinator']['effort'] = 'wrong'
            path.write_text(json.dumps(projection))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            projection = self.policy['preset_projections']['openclaw-authoring']
            projection['unexpected'] = True
            path.write_text(json.dumps(projection))
            cmd[-1] = 'openclaw-authoring'
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_claude_ladder_keeps_explicit_only_models_off_every_rung(self):
        router.check_ladder(self.policy['claude-subscription'])
        for rung in router.RUNGS:
            edition = json.loads(json.dumps(self.policy['claude-subscription']))
            edition['ladder'][rung] = edition['explicit_only'] + edition['ladder'][rung]
            with self.assertRaisesRegex(ValueError, 'explicit-only'):
                router.check_ladder(edition)
        edition = json.loads(json.dumps(self.policy['claude-subscription']))
        del edition['ladder']['low']
        with self.assertRaises(ValueError):
            router.check_ladder(edition)

    def test_fable_stays_explicit_only_whatever_the_config_says(self):
        def broken(change):
            edition = json.loads(json.dumps(self.policy['claude-subscription']))
            change(edition)
            with self.assertRaises(ValueError):
                router.check_ladder(edition)
        broken(lambda e: e['ladder']['max'].insert(0, 'Fable'))
        broken(lambda e: e['ladder']['high'].append('gpt-9-imaginary'))
        broken(lambda e: (e.update(explicit_only=[]), e['ladder']['max'].insert(0, 'fable')))
        broken(lambda e: e.update(explicit_only=[]))
        broken(lambda e: e['effort'].update(max='ultra'))

    def test_claude_profiles_need_canonical_models_and_fable_only_when_named(self):
        for model in ('`fable`', '`Fable`', '`gpt-9-imaginary`', '`Opus`'):
            edition = json.loads(json.dumps(self.policy['claude-subscription']))
            edition['profiles'][0]['model'] = model
            with self.assertRaises(ValueError):
                router.check_ladder(edition)

    def test_target_policy_is_validated_not_the_bundled_one(self):
        script = ROOT / 'scripts/check-routing-profiles.py'
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            shutil.copytree(ROOT / 'references', target / 'references')
            policy = json.loads((target / 'references/routing-profiles.json').read_text())
            policy['claude-subscription']['ladder']['low'].append('fable')
            (target / 'references/routing-profiles.json').write_text(json.dumps(policy))
            run = subprocess.run([sys.executable, str(script), '--target', str(target)], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn('explicit-only', run.stderr)

    def test_duplicate_or_empty_configuration_rejected(self):
        rows = self.policy['gpt-only']['profiles']
        rows.append(rows[0].copy())
        with self.assertRaises(ValueError):
            router.render(self.policy['gpt-only'])
        rows.pop()
        rows[0]['effort'] = ''
        with self.assertRaises(ValueError):
            router.render(self.policy['gpt-only'])

    def test_consumers_can_read_each_checked_edition(self):
        for edition in router.EDITIONS:
            cmd = [sys.executable, str(ROOT / 'scripts/check-routing-profiles.py'),
                   '--target', str(ROOT), '--print-contract', '--edition', edition]
            doc = json.loads(subprocess.check_output(cmd))
            self.assertEqual((doc['version'], doc['transport'], doc['edition']), (1, 'subscription', edition))
            self.assertEqual(set(doc['routes']), set(router.CAPABILITIES))
            self.assertEqual(len(doc['routes']['verification']), 1)
            for name, candidates in doc['routes'].items():
                for c in candidates:
                    self.assertEqual(set(c), {'provider', 'model', 'effort', 'capabilities'})
                    self.assertEqual(c['capabilities'], router.CAPABILITIES[name])
                    self.assertNotIn(c['model'], doc['explicit_only'])
            self.assertEqual([x['provider'] for x in doc['routes']['main']],
                             {'claude-subscription': ['anthropic'], 'gpt-only': ['openai'],
                              'openclaw-subscriptions': ['openai', 'google']}[edition])

    def test_projected_workloads_follow_shared_profile(self):
        edition = self.policy['gpt-only']
        for target in ('gpt-only', 'openclaw-subscriptions'):
            routes = router.contract(self.policy, target)['routes']
            self.assertEqual(routes['utility'][0]['model'], 'gpt-6-luna')
            self.assertEqual(routes['knowledge'][0]['effort'], 'medium')
            self.assertEqual(routes['consolidation'][0]['effort'], 'high')
            self.assertEqual(routes['maintenance'][0]['effort'], 'medium')
        edition['routes']['utility'] = edition['routes']['knowledge']
        self.assertEqual(router.contract(self.policy, 'gpt-only')['routes']['utility'][0]['model'], 'gpt-6.1-terra')

    def test_contract_rejects_bad_routes_and_unsafe_fallback(self):
        for change in (
            lambda p: p['gpt-only']['routes'].pop('utility'),
            lambda p: p['gpt-only']['routes'].update(verification='General worker'),
            lambda p: p['gpt-only']['profiles'][0].update(model='gpt-6.2-sol'),
            lambda p: p['gpt-only']['profiles'][0].update(effort='invalid'),
            lambda p: p['openclaw-subscriptions']['alternates']['google']['purposes'].append('verification'),
            lambda p: p['openclaw-subscriptions']['alternates']['google'].update(api_key='fixture'),
        ):
            policy = json.loads(json.dumps(self.policy))
            change(policy)
            with self.assertRaises(ValueError):
                router.check(ROOT, policy)

if __name__ == '__main__':
    unittest.main()
