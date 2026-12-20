import runpy
from types import SimpleNamespace
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/engineering/theangry-contribution-writing/scripts/check_draft.py'
checker = SimpleNamespace(**runpy.run_path(str(SCRIPT)))


def draft(kind):
    return '\n'.join(f'## {h}\nConcrete evidence.' for h in checker.template(kind))


def test_templates_and_order():
    for kind in checker.TITLES:
        assert checker.check(kind, draft(kind)) == []
        assert checker.check(kind, draft(kind).replace('## ', '## Changed ', 1))


def test_bug_variants_and_unknown_cause():
    body = draft('bug').replace('## Impact\nConcrete evidence.\n', '').replace('Suggested fix', 'Next check')
    assert checker.check('bug', body, True) == []
    assert checker.check('bug', draft('bug'), True)


def test_empty_placeholder_and_fenced_heading():
    body = draft('pr')
    assert checker.check('pr', body.replace('Concrete evidence.', '', 1))
    assert checker.check('pr', body.replace('Concrete evidence.', '[fill this]', 1))
    assert checker.check('pr', body + '\n```\n## ignored\n```') == []
    assert checker.check('pr', body + '\n## Worked on by\n- @someone — testing') == []


def test_real_markdown_and_broken_fence():
    body = draft('pr').replace('Concrete evidence.', 'See [logs](https://example.org) and `rows[0]`.', 1)
    assert checker.check('pr', body) == []
    assert checker.check('pr', body + '\n~~~text\nopen fence')
    assert checker.check('pr', body + '\n## Extra\nUnsupported section')
    assert checker.check('bug', '**Summary:** Saved twice.', True)


def test_skeletons_are_in_the_skill_once():
    root = SCRIPT.parents[1]
    reference = (root / 'references/editorial-structure.md').read_text(encoding='utf-8')
    assert checker.REFERENCE == root / 'SKILL.md'
    assert all('### ' + title not in reference for title in checker.TITLES.values())
    assert checker.template('pr') == ['What Problem This Solves', 'User Impact', 'Why This Change Was Made', 'Evidence']
    assert checker.template('bug') == ['Summary', 'Reproduction', 'Expected', 'Actual', 'Impact', 'Suggested fix']
