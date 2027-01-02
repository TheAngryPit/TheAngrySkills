import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from build_pstack import EXPLICIT, IMPLICIT, UPSTREAM, build, invocation_sources, write_metadata

root = Path(__file__).resolve().parents[1]
base = root/'plugins/pstack/skills'
extras = root/'plugins/pstack-extras/skills'
up, mirror = map(Path, sys.argv[1:])

def inventory(folder):
    return {f.parent.name for f in folder.glob('*/SKILL.md')}

class Pstack(unittest.TestCase):
    def test_distribution(self):
        self.assertFalse((root/'skills/mirrors-cursor').exists())
        catalog = json.loads((root/'.agents/plugins/marketplace.json').read_text())
        for folder in (base.parent,extras.parent):
            paths = [item['source']['path'] for item in catalog['plugins'] if item['name']==folder.name]
            self.assertEqual(paths, ['./plugins/'+folder.name])

    def test_picker_titles(self):
        for folder in (base, extras):
            for name in inventory(folder):
                metadata = (folder/name/'agents/openai.yaml').read_text()
                titles = re.findall(r'^  display_name: "([^"]+)"$', metadata, re.M)
                self.assertEqual([title.lower().replace(' ', '-') for title in titles],
                                 [name.removeprefix('pstack-')])

    def test_inventory(self):
        required = inventory(up/'pstack/skills') | {'control-cli','control-ui','deslop'}
        self.assertEqual(inventory(base), {'pstack-'+n for n in required})
        self.assertEqual(len(inventory(base)),59)
        self.assertEqual(len(inventory(extras)),38)
        self.assertFalse(inventory(base) & inventory(extras))
        self.assertEqual(len(list((base/'pstack-poteto-mode/playbooks').glob('*.md'))),23)

    def test_principles(self):
        leaves = list((up/'pstack/skills').glob('principle-*/SKILL.md'))
        self.assertEqual(len(leaves),24)
        for leaf in leaves:
            text = (base/('pstack-'+leaf.parent.name)/'SKILL.md').read_text()
            reversed = (text.replace('name: pstack-', 'name: ',1)
                        .replace('../pstack-benchmark-checklist/', '../benchmark-checklist/')
                        .replace('../pstack-principle-', '../principle-'))
            self.assertEqual(leaf.read_text(), reversed)

    def test_links(self):
        for folder in (base,extras):
            for f in folder.rglob('*.md'):
                text = f.read_text()
                if f.name=='SKILL.md':
                    self.assertIn('name: '+f.parent.name+'\n',text)
                self.assertNotRegex(text,r'\bT3\b|cursor-principle-|ralph-loop')
                for link in re.findall(r'\]\(([^)# ]+)',text):
                    if link in {'url'} or ':' in link:
                        continue
                    target = f.parent/link
                    if not target.exists() and link.endswith('/SKILL.md'):
                        skill = Path(link).parts[-2]
                        target = next((root/skill/'SKILL.md' for root in (base, extras)
                                       if (root/skill/'SKILL.md').exists()), target)
                    self.assertTrue(target.exists(),(f,link))
                if folder==base:
                    self.assertFalse(set(re.findall(r'pstack-[a-z-]+',text)) & inventory(extras),f)

    def test_invocation_policy(self):
        selected = {}
        for folder in (base, extras):
            for path in folder.glob('*/SKILL.md'):
                name = path.parent.name.removeprefix('pstack-')
                self.assertNotIn(name, selected)
                meta = (path.parent/'agents/openai.yaml').read_text()
                restricted = 'policy:\n  allow_implicit_invocation: false\n'
                expected_title = re.escape(name.replace('-', ' '))
                self.assertRegex(meta, r'\A(?:'+re.escape(restricted)+r')?interface:\n  display_name: "(?i:'+expected_title+r')"\n\Z')
                selected[name] = (folder.parent.name, meta.startswith(restricted))
        self.assertEqual(len(selected), 97)
        self.assertEqual(sum(explicit for _, explicit in selected.values()), 81)
        self.assertEqual({name for name, (_, explicit) in selected.items() if not explicit}, IMPLICIT)
        self.assertEqual(len(EXPLICIT), 11)
        for key in EXPLICIT:
            self.assertTrue(selected[key][1], key)
        snapshot = '\n'.join(f'{pkg}/{key} {int(restricted)}' for key,(pkg,restricted) in sorted(selected.items()))
        self.assertEqual(hashlib.sha256(snapshot.encode()).hexdigest(),
                         '28028a91df5d9b1091211fd7d7e12ab79550da5221d094296e3185f1e5758484', snapshot)

    def test_pinned_invocation_parity(self):
        manifest = json.loads((mirror/'sources/cursor-plugins/manifest.json').read_text())
        paths = {e['published_name'].removeprefix('cursor-').removeprefix('cursor-'): e['path']
                 for e in manifest['skills'] if e['publish']}
        paths['pr-review-canvas'] = paths['pr-review-canvas-pr-review-canvas']
        tree = set(subprocess.check_output(
            ['git', 'ls-tree', '-r', '--name-only', UPSTREAM], cwd=up, text=True).splitlines())
        upstream_mirror = mirror/'sources/cursor-plugins/upstream-tree'
        for folder in (base, extras):
            for skill in inventory(folder):
                name = skill.removeprefix('pstack-')
                source = f'pstack/skills/{name}/SKILL.md'
                if source not in tree:
                    source = paths[name]
                with self.subTest(source=source, skill=skill):
                    self.assertNotIn(source.removesuffix('SKILL.md')+'agents/openai.yaml', tree)
                    if source in tree:
                        content = subprocess.check_output(
                            ['git', 'show', f'{UPSTREAM}:{source}'], cwd=up, text=True)
                    else:
                        content = (upstream_mirror/source).read_text()
                    frontmatter = content.split('---\n', 2)[1]
                    native = 'disable-model-invocation: true' in frontmatter.splitlines()
                    metadata = (folder/skill/'agents/openai.yaml').read_text()
                    self.assertEqual('allow_implicit_invocation: false' in metadata,
                                     native or name in EXPLICIT)

    def test_metadata_conflict(self):
        with tempfile.TemporaryDirectory() as root:
            skill = Path(root)/'pstack-architect'
            metadata = skill/'agents/openai.yaml'
            metadata.parent.mkdir(parents=True)
            metadata.write_text('policy:\n  allow_implicit_invocation: true\n')
            with self.assertRaises(ValueError):
                write_metadata(skill, True, 'Architect')
            self.assertIn('true', metadata.read_text())

    def test_upstream_change_requires_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)

            def add(name, flags=''):
                folder = src/'skills'/name
                folder.mkdir(parents=True, exist_ok=True)
                (folder/'SKILL.md').write_text(f'---\nname: {name}\ndescription: Test.\n{flags}---\n')
                return folder

            def inspect():
                names = inventory(src/'skills')
                aliases = {'cursor-'+n: 'pstack-'+n for n in names}
                return invocation_sources(src, src, [], aliases, names)

            for name in EXPLICIT:
                add(name)
            add('control-ui', 'disable-model-invocation: false\n')
            self.assertFalse(inspect()['control-ui'])
            add('unreviewed')
            with self.assertRaisesRegex(ValueError, 'unreviewed'):
                inspect()
            add('unreviewed', 'disable-model-invocation: true\n')
            self.assertTrue(inspect()['unreviewed'])
            case = add('setup-pstack', 'disable-model-invocation: true\n')
            with self.assertRaisesRegex(ValueError, 'stale'):
                inspect()
            add('setup-pstack', 'disable-model-invocation: true\ndisable-model-invocation: false\n')
            with self.assertRaisesRegex(ValueError, 'invocation flag'):
                inspect()
            add('setup-pstack')
            (case/'agents').mkdir()
            (case/'agents/openai.yaml').write_text('policy:\n  allow_implicit_invocation: true\n')
            with self.assertRaisesRegex(ValueError, 'native metadata'):
                inspect()

    def test_rebuild(self):
        def files(path):
            return {f.relative_to(path):f.read_bytes() for f in path.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
        with tempfile.TemporaryDirectory() as temp:
            build(up,mirror,Path(temp))
            for folder in (base.parent,extras.parent):
                self.assertEqual(files(folder),files(Path(temp)/'plugins'/folder.name))

unittest.main(argv=[sys.argv[0]])
