#!/usr/bin/env python3
"""Check a draft against the locally maintained editorial skeletons."""
import argparse
import re
import sys
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / 'SKILL.md'
TITLES = {'bug': 'Bug report', 'pr': 'Pull request', 'feature': 'Feature request', 'umbrella': 'Dependent work'}
HEADING = re.compile(r'^##\s+(.+?)\s*#*\s*$')
FENCE = re.compile(r'^\s*(`{3,}|~{3,})')


def template(kind):
    text = REFERENCE.read_text(encoding='utf-8')
    match = re.search(r'^### ' + re.escape(TITLES[kind]) + r'\s*$.*?^```markdown\s*$\n(.*?)^```\s*$', text, re.M | re.S)
    if not match:
        raise ValueError('Template not found: ' + kind)
    headings = [m.group(1) for line in match.group(1).splitlines() if (m := HEADING.match(line))]
    if not headings:
        raise ValueError('Missing template headings: ' + kind)
    return headings


def check(kind, body, unknown_cause=False):
    expected = template(kind)
    sections = []
    fence = None
    for line in body.splitlines():
        marker = FENCE.match(line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token.startswith(fence) and line.strip() == token:
                fence = None
            if sections:
                sections[-1][1].append(line)
            continue
        heading = HEADING.match(line) if fence is None else None
        if heading:
            sections.append([heading.group(1), []])
        elif sections:
            sections[-1][1].append(line)
    names = [name for name, _ in sections]
    if names and names[-1] == 'Worked on by':
        names = names[:-1]
    if kind == 'bug':
        if 'Impact' not in names:
            expected.remove('Impact')
        if 'Next check' in names or unknown_cause:
            expected[expected.index('Suggested fix')] = 'Next check'
    errors = []
    if names != expected:
        errors.append('Expected headings in order: ' + ', '.join(expected))
    if fence:
        errors.append('Unclosed code fence')
    for name, lines in sections:
        content = '\n'.join(lines).strip()
        if not content or re.search(r'^(?:- \[ \] )?\[[A-Za-z][^\]\n]*\]$', content, re.M):
            errors.append('Empty or unfilled section: ' + name)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=TITLES)
    parser.add_argument('--unknown-cause', action='store_true')
    args = parser.parse_args()
    if args.unknown_cause and args.kind != 'bug':
        parser.error('--unknown-cause applies to bug reports')
    try:
        errors = check(args.kind, sys.stdin.read(), args.unknown_cause)
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + '\n')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('Draft headings and sections pass.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
