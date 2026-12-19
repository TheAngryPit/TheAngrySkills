import json
import os
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'clawhub' / 'skills'
SOURCE = ROOT / 'skills' / 'core' / 'model-capability-router' / 'references'
ROUTER = DIST / 'model-capability-router' / 'references'
PRESETS = DIST / 'model-routing-preset-builder' / 'references' / 'pstack-role-presets.json'


def test_releases_have_matching_names_and_categories():
    catalog = json.loads((ROOT / 'config/clawhub-skills.json').read_text())
    listed = {row['slug'] for row in catalog['skills'] + catalog['existingExternalListings'] if row['categories']}
    releases = json.loads((DIST.parent / 'releases.json').read_text())
    assert set(releases) == {p.parent.name for p in DIST.glob('*/SKILL.md')}
    assert set(releases) <= listed
    for slug, release in releases.items():
        frontmatter = (DIST / slug / 'SKILL.md').read_text().split('---\n', 2)[1]
        assert f'name: {slug}' in frontmatter.splitlines()
        assert not slug.startswith('openclaw-')
        assert re.fullmatch(r'\d+\.\d+\.\d+', release['version'])
        assert release['name'] and release['changelog']


def test_manual_skills_remain_invocable_in_openclaw():
    for slug in ['aegis-structured-execution',
                 'aegis-communication-discipline', 'model-routing-preset-builder', 'zoom-out']:
        _, header, body = (DIST / slug / 'SKILL.md').read_text().split('---\n', 2)
        assert 'disable-model-invocation: true' in header.splitlines()
        assert 'user-invocable: true' in header.splitlines()
        assert f'/skill {slug} ' in body


def test_router_policy_matches_the_authoring_tree():
    assert (ROUTER / 'gpt-only.md').read_bytes() == (SOURCE / 'gpt-only.md').read_bytes()
    assert json.loads(PRESETS.read_text()) == json.loads((SOURCE / PRESETS.name).read_text())

    def tables(path):
        return [line for line in path.read_text().splitlines() if line.startswith('|')]

    for name in ['openclaw-subscriptions.md', 'routing-20261212.md']:
        assert tables(ROUTER / name) == tables(SOURCE / name)


def test_relative_documentation_links_resolve_inside_each_skill():
    for path in DIST.rglob('*.md'):
        package = DIST / path.relative_to(DIST).parts[0]
        for target in re.findall(r'\]\(([^ #)]+)', path.read_text()):
            if ':' not in target:
                ref = (path.parent / target).resolve()
                assert ref.is_relative_to(package) and ref.is_file(), (path, target)


def test_generated_docs_are_navigable_without_the_source_bundle(tmp_path):
    source = tmp_path / 'fixture'
    source.mkdir()
    subprocess.run(['git', 'init', '-q', str(source)], check=True)
    docs = source / 'docs'
    docs.mkdir()
    (docs / 'guide one.md').write_bytes(b'Example\n')
    (docs / 'SKILL.md').write_bytes(b'Archived example\n')
    subprocess.run(['git', '-C', str(source), 'add', 'docs'], check=True)
    subprocess.run(['git', '-C', str(source), '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                    'commit', '-qm', 'Fixture'], check=True)
    bundle = tmp_path / 'source bundle'
    create = DIST / 'docs-skill-builder' / 'scripts' / 'create-docs-skill.sh'
    subprocess.run(['bash', str(create), '--name', 'example-docs', '--tool-name', 'Example',
                    '--source-url', 'https://example.invalid/docs.git', '--output', str(bundle),
                    '--doc-path', 'docs'], check=True)
    subprocess.run(['bash', 'scripts/generate-docs-skill.sh'], cwd=bundle, check=True,
                   env={**os.environ, 'DOCS_SOURCE_DIR_OVERRIDE': str(source)})
    skill = bundle / 'skills' / 'example-docs'
    body = (skill / 'SKILL.md').read_text()
    assert str(tmp_path) not in (bundle / 'README.md').read_text()
    assert 'generate-docs-skill.sh' not in body
    assert 'A missing page means this snapshot cannot answer' in body
    assert not any(tool in body for tool in ('Glob tool', 'Grep tool', 'Read tool'))
    for name in ['INDEX.md', 'SOURCE-MANIFEST.tsv', 'MIRROR-VERIFY.tsv']:
        assert '{baseDir}/references/' + name in body
        assert (skill / 'references' / name).is_file()
    assert list(skill.rglob('SKILL.md')) == [skill / 'SKILL.md']
    assert (skill / 'references/docs/guide one.md').read_bytes() == b'Example\n'
    assert (skill / 'references/docs/SKILL.source.md').read_bytes() == b'Archived example\n'


def test_native_ledger_is_discoverable_and_receives_interrupted_work(tmp_path):
    import hashlib
    import sys

    package = DIST / "aegis-html-ledger"
    header = (package / "SKILL.md").read_text().split("---\n", 2)[1]
    assert "disable-model-invocation: true" not in header and "user-invocable: false" not in header
    assert "allow_implicit_invocation: true" in (package / "agents/openai.yaml").read_text()
    source = tmp_path / "ISA.md"
    source.write_text("---\ntask: Import\nphase: climbing\nprogress: 0/1\noperation: import-9\n"
                      "operation_state: interrupted\ninspect: Read receipt 9\n---\n"
                      "## Criteria\n- [ ] ISC-1: Import once\n")
    cli = [sys.executable, "-B", package / "scripts/ledger.py", tmp_path]
    subprocess.run(cli, check=True)
    subprocess.run(cli + ["--check"], check=True)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    packet = tmp_path / "packet.md"
    draft = tmp_path / "draft.md"
    draft.write_text("Read receipt 9. ISA.md " + digest)
    writer = DIST / "continuity-handoff/scripts/write-continuity-packet.mjs"
    cmd = ["node", writer, "--project-root", tmp_path, "--packet-file", draft,
           "--isa-sha256", digest, "--output", packet]
    subprocess.run(cmd, check=True)
    result = subprocess.run(cli + ["--resume", digest], capture_output=True, text=True)
    assert result.returncode and json.loads(result.stdout)["next_action"].endswith("Read receipt 9")
    source.write_text(source.read_text().replace("climbing", "complete"))
    assert subprocess.run(cmd, capture_output=True).returncode
    assert packet.read_text() == draft.read_text()
