import re
import sys
import tempfile
import unittest
from pathlib import Path
from build_pstack import build

root = Path(__file__).resolve().parents[1]
base = root/'plugins/pstack/skills'
extras = root/'plugins/pstack-extras/skills'
up, mirror = map(Path, sys.argv[1:])

def inventory(folder):
    return {f.parent.name for f in folder.glob('*/SKILL.md')}

class Pstack(unittest.TestCase):
    def test_distribution(self):
        import json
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
        self.assertEqual(len(inventory(base)),63)
        self.assertEqual(len(inventory(extras)),37)
        self.assertFalse(inventory(base) & inventory(extras))
        self.assertEqual(len(list((base/'pstack-poteto-mode/playbooks').glob('*.md'))),22)

    def test_principles(self):
        leaves = list((up/'pstack/skills').glob('principle-*/SKILL.md'))
        self.assertEqual(len(leaves),24)
        for leaf in leaves:
            text = (base/('pstack-'+leaf.parent.name)/'SKILL.md').read_text()
            self.assertEqual(leaf.read_text(),text.replace('name: pstack-', 'name: ',1).replace('../pstack-benchmark-checklist/', '../benchmark-checklist/'))

    def test_links(self):
        for folder in (base,extras):
            for f in folder.rglob('*.md'):
                text = f.read_text()
                if f.name=='SKILL.md':
                    self.assertIn('name: '+f.parent.name+'\n',text)
                self.assertNotRegex(text,r'\bT3\b|cursor-principle-|ralph-loop')
                for link in re.findall(r'\]\(([^)# ]+)',text):
                    if ':' not in link:
                        self.assertTrue((f.parent/link).exists(),(f,link))
                if folder==base:
                    self.assertFalse(set(re.findall(r'pstack-[a-z-]+',text)) & inventory(extras),f)

    def test_rebuild(self):
        def files(path):
            return {f.relative_to(path):f.read_bytes() for f in path.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
        with tempfile.TemporaryDirectory() as temp:
            build(up,mirror,Path(temp))
            for folder in (base.parent,extras.parent):
                self.assertEqual(files(folder),files(Path(temp)/'plugins'/folder.name))

unittest.main(argv=[sys.argv[0]])
