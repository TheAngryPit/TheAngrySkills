#!/usr/bin/env python3
"""Render or check profile tables from the reviewed policy; never edits runtime config."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ('gpt-only', 'openclaw-subscriptions', 'claude-subscription')
RUNGS = ('max', 'high', 'medium', 'low')
EFFORTS = {'low', 'medium', 'high', 'xhigh', 'max'}
CLAUDE_MODELS = {'opus', 'sonnet', 'haiku', 'fable'}
CLAUDE_EXPLICIT_ONLY = {'fable'}
EXPLICIT_BOUNDARY = 'Only when the operator names it'
TABLE = re.compile(r'(?m)^\| (?:Profile|Work) \|.*(?:\n\|.*)+')

def render(edition):
    columns = edition['columns']
    if len(columns) != 4:
        raise ValueError('expected four columns')
    profiles = edition['profiles']
    if not profiles or len({p['task'] for p in profiles}) != len(profiles):
        raise ValueError('empty or duplicate profiles')
    lines = ['| ' + ' | '.join(columns) + ' |', '|---|---|---|---|']
    for profile in profiles:
        if set(profile) != {'task', 'model', 'effort', 'boundary'} or any(not isinstance(v, str) or not v.strip() or '|' in v or '\n' in v for v in profile.values()):
            raise ValueError('invalid profile')
        lines.append('| ' + ' | '.join(profile[k] for k in ('task', 'model', 'effort', 'boundary')) + ' |')
    return '\n'.join(lines)

def check_ladder(edition):
    ladder, effort, explicit = edition.get('ladder'), edition.get('effort'), edition.get('explicit_only')
    if not isinstance(ladder, dict) or tuple(ladder) != RUNGS:
        raise ValueError('claude-subscription: ladder must list the rungs max, high, medium, low')
    if not isinstance(effort, dict) or tuple(effort) != RUNGS or not set(effort.values()) <= EFFORTS:
        raise ValueError('claude-subscription: effort must give a known effort for every rung')
    if not isinstance(explicit, list) or not all(isinstance(m, str) and m for m in explicit):
        raise ValueError('claude-subscription: explicit_only must be a list of model names')
    unknown = sorted({m for models in ladder.values() if isinstance(models, list) for m in models} | set(explicit))
    unknown = [m for m in unknown if m not in CLAUDE_MODELS]
    if unknown:
        raise ValueError(f'claude-subscription: not a canonical Claude model id: {", ".join(map(str, unknown))}')
    if not CLAUDE_EXPLICIT_ONLY <= set(explicit):
        raise ValueError('claude-subscription: explicit_only must keep ' + ", ".join(sorted(CLAUDE_EXPLICIT_ONLY)))
    for profile in edition.get('profiles', []):
        model = profile.get('model', '').strip('`')
        if model not in CLAUDE_MODELS:
            raise ValueError(f'claude-subscription: profile {profile.get("task")!r} needs a canonical Claude model id, not {model!r}')
        if model in explicit and not profile.get('boundary', '').startswith(EXPLICIT_BOUNDARY):
            raise ValueError(f'claude-subscription: explicit-only {model} in profile {profile.get("task")!r} must start its use with "{EXPLICIT_BOUNDARY}"')
    for rung, models in ladder.items():
        if not isinstance(models, list) or not models or not all(isinstance(m, str) and m for m in models):
            raise ValueError(f'claude-subscription: rung {rung} needs at least one model')
        leaked = sorted(set(models) & set(explicit))
        if leaked:
            raise ValueError(f'claude-subscription: explicit-only model on rung {rung}: {", ".join(leaked)}')

CAPABILITIES = {
    'main': ['conversation', 'tools'], 'delegation': ['instructions', 'tools'],
    'code': ['coding', 'tools'], 'research': ['analysis', 'tools'],
    'judgment': ['reasoning'], 'verification': ['instructions', 'tools'],
    'utility': ['classification'], 'triage': ['classification', 'reasoning'],
    'knowledge': ['extraction'], 'consolidation': ['synthesis'],
    'maintenance': ['editing'],
}


SUBSCRIPTIONS = {
    'xai': ('xai-oauth', {'grok-4.7', 'grok-4.7-build-fast'}, {'low', 'medium', 'high', 'xhigh'}),
    'anthropic': ('claude-cli', {'claude-sonnet-5-5', 'claude-haiku-5-5', 'claude-opus-5-5', 'claude-sonnet-5-6', 'claude-opus-5-6'}, EFFORTS),
    'google': ('google-plan', {'gemini-4-neon'}, {'medium'}),
}


def native_routes(edition, primary, version):
    catalog, order = edition['candidates'], edition['routes']
    if set(order) != set(CAPABILITIES) or 'primary' in catalog or 'alternates' in edition:
        raise ValueError('invalid route catalog')
    for candidate in catalog.values():
        if set(candidate) != {'provider', 'transport', 'model', 'effort'}:
            raise ValueError('unexpected candidate fields')
        allowed = SUBSCRIPTIONS.get(candidate['provider'])
        if (not allowed or candidate['transport'] != allowed[0] or candidate['model'] not in allowed[1]
                or candidate['effort'] not in allowed[2]):
            raise ValueError('unsupported subscription candidate')
    if order['verification'] != ['primary']:
        raise ValueError('verification must stay pinned')
    routes = {}
    for purpose, names in order.items():
        if not isinstance(names, list) or not names or not set(names) <= {*catalog, 'primary'}:
            raise ValueError('missing or unknown candidate')
        default = dict(primary[purpose][0], transport='codex-subscription')
        row = [default if name == 'primary' else dict(catalog[name], capabilities=CAPABILITIES[purpose])
               for name in names]
        if len({(c['provider'], c['model']) for c in row}) != len(row):
            raise ValueError('duplicate route')
        if version == 1:
            row = [default, *(c for c in row if c['provider'] == 'google')]
            row = [{k: v for k, v in c.items() if k != 'transport'} for c in row]
        routes[purpose] = row
    return routes


def contract(policy, edition, version=1):
    if version != 1 and (version != 2 or edition not in ('openclaw-subscriptions', 'claude-subscription')):
        raise ValueError('unsupported contract version')
    if edition not in EDITIONS:
        raise ValueError('unknown edition')
    claude = edition == 'claude-subscription'
    if claude and version == 2:
        pins = policy['claude-subscription'].get('approved_ids')
        if not isinstance(pins, dict) or set(pins) != {'opus', 'sonnet', 'haiku'}:
            raise ValueError('incomplete automatic Claude versions')
        for family, model in pins.items():
            if not isinstance(model, str) or not model.startswith('claude-' + family + '-') or model not in SUBSCRIPTIONS['anthropic'][1]:
                raise ValueError('unsupported Claude version')
    source = policy['claude-subscription' if claude else 'gpt-only']
    explicit = source['explicit_only']
    if not isinstance(explicit, list) or not all(isinstance(m, str) and re.fullmatch(r'[a-z0-9.-]+', m) for m in explicit):
        raise ValueError('invalid explicit-only list')
    if not claude and not {'gpt-6.1-sol', 'gpt-6.2-sol'} <= set(explicit):
        raise ValueError('keep Sol explicit-only')
    if set(source['routes']) != set(CAPABILITIES):
        raise ValueError('missing or unknown purpose')
    profiles = {p['task']: p for p in source['profiles']}
    routes = {}
    for purpose, ref in source['routes'].items():
        if claude:
            models = source['ladder'][ref]
            effort = source['effort'][ref]
            provider = 'anthropic'
        else:
            models = [profiles[ref]['model'].strip('`')]
            effort = profiles[ref]['effort'].strip('`')
            provider = 'openai'
        if purpose == 'verification' and len(models) != 1:
            raise ValueError('verification must have exactly one candidate')
        routes[purpose] = [{'provider': provider, 'model': model, 'effort': effort,
                            'capabilities': CAPABILITIES[purpose]} for model in models]
    for purpose, candidates in routes.items():
        for item in candidates:
            model = item['model']
            if purpose == 'verification' and source['routes'][purpose] != ('low' if claude else 'Routine checks'):
                raise ValueError('unsupported regression binding')
            if item['effort'] not in EFFORTS or model in explicit:
                raise ValueError('invalid effort or explicit-only candidate')
            if item['provider'] == 'openai' and model not in {'gpt-6.3-astra', 'gpt-6.1-terra', 'gpt-6-luna'}:
                raise ValueError('unknown automatic GPT model')
    if claude and version == 2:
        check_ladder(source)
        for row in routes.values():
            for item in row:
                if item['model'] not in pins:
                    raise ValueError('unapproved automatic alias')
                item['model'] = pins[item['model']]
                item['transport'] = 'claude-cli'
    if edition == 'openclaw-subscriptions':
        routes = native_routes(policy[edition], routes, version)
        if version == 2:
            explicit = [*explicit, *policy['claude-subscription']['explicit_only']]
            for row in routes.values():
                for item in row:
                    if item['model'] in explicit:
                        raise ValueError('explicit-only candidate')
    return {'version': version, 'edition': edition, 'routes': routes, 'explicit_only': explicit,
            'transport': 'subscription', 'speed': 'standard'}


def verification(policy, host):
    edition = 'openclaw-subscriptions'
    source = policy[edition]
    if host != 'grok-build' or set(source['verification_hosts']) != {host}:
        raise ValueError('unknown verification host')
    current = contract(policy, edition, 2)
    candidate = source['candidates'][source['verification_hosts'][host]]
    if candidate['provider'] != 'xai' or candidate['model'] in current['explicit_only']:
        raise ValueError('invalid Grok Build verification candidate')
    return dict(candidate, purpose='verification', host=host, transport='grok-cli-subscription',
                capabilities=CAPABILITIES['verification'], fallback=[])


def check(root, policy, write=False):
    verification(policy, 'grok-build')
    check_ladder(policy['claude-subscription'])
    for name in EDITIONS:
        contract(policy, name)
        if name in ('openclaw-subscriptions', 'claude-subscription'):
            contract(policy, name, 2)
        path = root / 'references' / (name + '.md')
        text = path.read_text()
        matches = list(TABLE.finditer(text))
        if len(matches) != 1:
            raise ValueError(f'{path}: expected one profile table')
        expected = TABLE.sub(lambda _: render(policy[name]), text, count=1)
        if text != expected:
            if not write:
                raise ValueError(f'{path}: profile table drift')
            path.write_text(expected)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', type=Path, default=ROOT, help='skill root to validate')
    parser.add_argument('--preset', type=Path, help='read-only preset projection to validate')
    parser.add_argument('--variant', choices=('codex', 'openclaw-authoring'), help='existing preset projection')
    parser.add_argument('--print-preset', action='store_true', help='print the selected projection; never writes configuration')
    parser.add_argument('--write', action='store_true', help='update documentation tables only')
    parser.add_argument('--print-contract', action='store_true', help='emit the validated subscription routes')
    parser.add_argument('--contract-version', type=int, choices=(1, 2), default=1)
    parser.add_argument('--edition', choices=EDITIONS, help='contract edition (default gpt-only)')
    parser.add_argument('--print-verification', choices=['grok-build'], help='single host-specific subscription test route')
    args = parser.parse_args()
    if args.print_verification and (args.print_contract or args.write or args.variant or args.preset or args.print_preset):
        parser.error('use --print-verification alone or with --target')
    if ((args.edition or args.contract_version != 1) and not args.print_contract) or (args.print_contract and any(
            (args.write, args.variant, args.preset, args.print_preset))):
        parser.error('use --print-contract alone or with --edition and --target')
    try:
        policy = json.loads((args.target / 'references/routing-profiles.json').read_text())
        if set(policy) != {*EDITIONS, 'preset_projections'}:
            raise ValueError('unexpected editions')
        if bool(args.preset or args.print_preset) != bool(args.variant):
            raise ValueError('--variant requires --preset or --print-preset and vice versa')
        projections = policy['preset_projections']
        if set(projections) != {'codex', 'openclaw-authoring'}:
            raise ValueError('unexpected preset projections')
        if args.preset and json.loads(args.preset.read_text()) != projections[args.variant]:
            raise ValueError(f'{args.preset}: preset projection drift or unknown data')
        check(args.target, policy, args.write)
        if args.print_verification:
            print(json.dumps(verification(policy, args.print_verification), indent=2))
            return 0
        if args.print_contract:
            print(json.dumps(contract(policy, args.edition or 'gpt-only', args.contract_version), indent=2))
            return 0
        if args.print_preset:
            print(json.dumps(projections[args.variant], indent=2, ensure_ascii=False))
            return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'routing profiles: {exc}', file=sys.stderr)
        return 1
    print('routing profile tables: PASS')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
