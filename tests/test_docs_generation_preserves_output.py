import hashlib
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / 'skills/engineering/docs-skill-builder/scripts/create-docs-skill.sh'


def snapshot(directory):
    return {
        str(path.relative_to(directory)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in directory.rglob('*') if path.is_file()
    }


@pytest.mark.parametrize('case', [
    'normal', 'scaffold', 'missing', 'empty', 'filtered', 'all', 'collision',
    'overlap', 'nested', 'refresh', 'repeat', 'omission', 'symlink_source',
    'symlink_output',
])
def test_generation(tmp_path, case):
    source = tmp_path / 'original'
    source.mkdir()
    output = tmp_path / 'output'
    files = {
        'README.md': 'start', 'site/v2/index.mdx': 'details',
        'site/v2/guide.md': 'use', 'api/ref.md': 'api',
    }
    for name, content in files.items():
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def git(*args):
        subprocess.run(['git', '-C', str(source), *args], check=True, capture_output=True)

    git('init', '-q')
    git('add', '.')
    git('-c', 'user.name=Local', '-c', 'user.email=local@example.invalid',
        '-c', 'commit.gpgsign=false', 'commit', '-qm', 'docs')
    paths = ['README.md', 'site/v2', 'api']
    if case == 'overlap':
        paths.append('api/ref.md')
    if case == 'omission':
        paths = ['README.md']
    arguments = [item for path in paths for item in ('--doc-path', path)]
    subprocess.run([
        'bash', str(HELPER), '--name', 'orchard', '--tool-name', 'Orchard',
        '--source-url', 'https://example.invalid/orchard.git', '--output', str(output),
        *arguments,
    ], check=True, capture_output=True)
    dest = output / 'skills/orchard'
    refs = dest / 'references'

    def generate():
        return subprocess.run(
            ['bash', str(output / 'scripts/generate-docs-skill.sh')],
            env=dict(os.environ, DOCS_SOURCE_DIR_OVERRIDE=str(source)),
            capture_output=True, text=True,
        )

    if case == 'scaffold':
        assert not (dest / 'SKILL.md').exists()
        return
    initial = generate()
    if case == 'overlap':
        assert initial.returncode != 0 and 'duplicate_mirror_path' in initial.stderr
        return
    assert initial.returncode == 0, initial.stderr
    if case == 'omission':
        assert 'review_unselected_root: api' in initial.stderr
        assert 'review_unselected_root: site' in initial.stderr
        assert not (refs / 'api/ref.md').exists()
        return
    previous = snapshot(dest)
    page = source / 'api/ref.md'
    if case in ('missing', 'empty'):
        page.unlink()
        if case == 'missing':
            page.parent.rmdir()
    elif case == 'filtered':
        page.rename(page.with_suffix('.png'))
    elif case == 'all':
        shutil.rmtree(source / 'api')
        shutil.rmtree(source / 'site')
        (source / 'README.md').unlink()
    elif case == 'collision':
        (source / 'api/SKILL.md').write_text('one')
        (source / 'api/SKILL.source.md').write_text('two')
    elif case == 'refresh':
        page.rename(source / 'api/new.md')
    elif case == 'nested':
        (source / 'api/SKILL.md').write_text('nested')
    elif case == 'symlink_source':
        page.unlink()
        page.symlink_to(source / 'README.md')
    elif case == 'symlink_output':
        dest.rename(output / 'saved')
        dest.symlink_to(output / 'saved', target_is_directory=True)

    result = generate()
    if case in ('missing', 'empty', 'filtered', 'all', 'collision', 'symlink_source', 'symlink_output'):
        assert result.returncode != 0
        assert snapshot(dest) == previous
        return
    assert result.returncode == 0, result.stderr
    if case == 'refresh':
        assert (refs / 'api/new.md').read_text() == 'api'
        assert not (refs / 'api/ref.md').exists()
    elif case == 'nested':
        assert (refs / 'api/SKILL.source.md').read_text() == 'nested'
        assert not (refs / 'api/SKILL.md').exists()
    elif case == 'repeat':
        assert snapshot(dest) == previous
    elif case == 'normal':
        assert all((refs / name).read_text() == content for name, content in files.items())
        assert (dest / 'SKILL.md').is_file()
        assert not (dest / 'scripts').exists()
