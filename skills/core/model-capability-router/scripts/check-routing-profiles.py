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

def check(root, policy, write=False):
    check_ladder(policy['claude-subscription'])
    for name in EDITIONS:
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
    args = parser.parse_args()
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
