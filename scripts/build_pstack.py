import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

UPSTREAM = 'd457567332aa6989e753ea289f30ea2bfbc80bc0'
CUSTOM = {
    'make-bot-ui': ('Build a web interface for an agent action on any backend.', """Identify the supported trigger and its input schema. Start with one action and a local mock. Bind the server to loopback. Keep the webhook address and credentials server-side. Accept only named actions with validated inputs, authenticated callers and checked origins. Never forward arbitrary commands.
Show the proposed effect and ask before consequential actions. Disable duplicate submissions and use a request ID for retries. Show receipt and completion separately. Test unauthorized callers, invalid data, replay, timeout and success. Inspect browser traffic for leaked secrets. Get approval before enabling remote access or sending a real event."""),
    'create-plugin-scaffold': ('Complete a Codex plugin scaffold with a working first task.', """Use the native create-plugin skill when available. Otherwise follow the current Codex plugin specification. Start with one realistic request and define what should stay outside the plugin. Reuse an existing integration when it already owns the capability.
Inspect the generated manifest and package contents. Add only missing task instructions, fixtures and a minimal user example. Install in a disposable Codex home. Verify discovery, run the example and check an adjacent request does not trigger it. Report missing prerequisites. Leave publication to the owner."""),
    'review-plugin-submission': ('Review a Codex plugin from the perspective of a first-time user.', """Use native prepare-plugin-submission for directory checks when available. Review the actual installable archive. Compare its requested authority, network destinations and bundled files to the listing. Check provenance and licenses. Start in an empty profile without the author’s global skills. Try the advertised example, missing credentials and a similar unrelated prompt. Check uninstall leaves user data intact. Report reproducible blockers by file, expected result and actual result. Skip checks already evidenced by the native review. Do not submit."""),
    'docs-canvas': ('Explain a workflow or architecture visually using Visualize.', """Identify the reader’s decision. Trace one real example through the source and verify each transition. Use Visualize when available to show the main path, with failure cases and source links on demand. Keep observed behavior distinct from proposals. Inspect labels, keyboard navigation and narrow layouts. If Visualize is unavailable, provide the same relationships in a compact table with source links.""")
}

IMPLICIT = {
    'control-cli', 'control-ui', 'deslop',
    'check-agent-compatibility', 'check-compiler-errors', 'cli-for-agents',
    'create-learning-path', 'create-plugin-scaffold', 'docs-canvas', 'get-pr-comments',
    'pr-review-canvas', 'review-plugin-submission', 'run-learning-retrospective',
    'verify-this', 'weekly-review', 'what-did-i-get-done',
}

EXPLICIT = {
    'fix-ci': 'Pushes and repeats until checks pass.',
    'run-smoke-tests': 'Can edit the app and repeat until stable.',
    'build-figma': 'Requires implementation and an independent visual judge.',
    'make-pr-easy-to-review': 'Can rewrite history and prepare a force push.',
    'setup-pstack': 'Changes persistent role settings. Preserve the reviewed setup overlay.',
    'advisor': 'Can request extra model calls at each decision.',
    'loop-on-ci': 'Runs an autonomous repair loop.',
    'new-branch-and-pr': 'Creates a branch and publishes a pull request.',
    'review-and-ship': 'Can commit, push and ship the change.',
    'fix-merge-conflicts': 'Can finalize a merge without interaction.',
    'workflow-from-chats': 'Reads conversation history and creates durable instructions.',
}

def invocation_sources(src, mirror, entries, aliases, names):
    paths = {aliases[e['published_name']][7:]: mirror/'sources/cursor-plugins/upstream-tree'/e['path']
             for e in entries if e['published_name'] in aliases}
    paths.update({f.parent.name:f for f in (src/'skills').glob('*/SKILL.md')})
    result = {}
    for n in names:
        key = aliases['cursor-'+n][7:]
        if key in result:
            raise ValueError(f'duplicate public skill {key}')
        if key not in paths:
            raise ValueError(f'missing invocation source for {key}')
        path = paths[key]
        parts = path.read_text().split('---\n', 2)
        if len(parts) != 3 or parts[0] or (path.parent/'agents/openai.yaml').exists():
            raise ValueError(f'review native metadata for {key}')
        flags = [line for line in parts[1].splitlines() if 'disable-model-invocation' in line]
        if flags not in ([], ['disable-model-invocation: true'], ['disable-model-invocation: false']):
            raise ValueError(f'review invocation flag for {key}')
        result[key] = flags == ['disable-model-invocation: true']
    if not EXPLICIT.keys() <= result.keys() or any(result[k] or not v.strip() for k,v in EXPLICIT.items()):
        raise ValueError('review stale invocation exceptions')
    unreviewed = {key for key, explicit in result.items() if not explicit} - EXPLICIT.keys() - IMPLICIT
    if unreviewed:
        raise ValueError(f'review implicit invocation for {sorted(unreviewed)}')
    return result

def write_metadata(skill, upstream_explicit, title):
    key = skill.name[7:]
    metadata = skill/'agents/openai.yaml'
    policy = 'policy:\n  allow_implicit_invocation: false\n'
    explicit = upstream_explicit or key in EXPLICIT
    if metadata.exists() and (not explicit or metadata.read_text() != policy):
        raise ValueError(f'conflicting invocation policy for {key}')
    metadata.parent.mkdir(exist_ok=True)
    metadata.write_text((policy if explicit else '') + f'interface:\n  display_name: "{title}"\n')


def build(up, mirror, out):
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=up,text=True).strip()!=UPSTREAM:
        raise ValueError(f'Unreviewed source at {up}')
    with tempfile.TemporaryDirectory() as tmp:
        inputs = Path(tmp)/'inputs'
        subprocess.run([sys.executable, mirror/'scripts/sync-cursor-plugin-skills.py',
                        '--render-inputs', inputs], check=True)
        package_plugins(up, mirror, inputs, out)


def package_plugins(up, mirror, inputs, out):
    src = up/'pstack'
    core = {p.parent.name for p in (src/'skills').glob('*/SKILL.md')} | {'deslop','control-cli','control-ui'}
    entries = json.loads((mirror/'sources/cursor-plugins/manifest.json').read_text())['skills']
    names = {e['published_name'][7:] for e in entries if e['publish'] and not e['family'].startswith('third_party') and e['family'] not in {'origin-apps','cursor-sdk','ralph-loop'}} | core
    aliases = {'cursor-'+n:'pstack-'+n.removeprefix('cursor-') for n in names}
    aliases['cursor-pr-review-canvas-pr-review-canvas'] = 'pstack-pr-review-canvas'
    policy_by_name = invocation_sources(src, mirror, entries, aliases, names)
    pattern = re.compile(r'(?<![\w-])('+'|'.join(map(re.escape,sorted(aliases,key=len,reverse=True)))+r')(?![\w-])')
    def rewrite(s):
        s = re.sub(r'## Runtime selection.*?## Native Codex branch\s*','',s,flags=re.S)
        s = s.replace("cursor-principle-*","pstack-principle-*")
        return pattern.sub(lambda m: aliases[m[0]],s).replace('**principle-<title>','**pstack-principle-<title>')
    for package, selection, description in [
        ('pstack',core,'Poteto mode, full principles and engineering playbooks for Codex.'),
        ('pstack-extras',names-core,'Additional workflows for Pstack. Install the base plugin first.')]:
        root = out/'plugins'/package
        (root/'.codex-plugin').mkdir(parents=True)
        manifest = dict(name=package, version='0.1.2',description=description, skills='./skills/',interface=dict(displayName=package.replace('-',' ').title()))
        url = 'https://github.com/TheAngryPit/TheAngrySkills'
        manifest['author'] = dict(name='TheAngryPit',url='https://github.com/TheAngryPit')
        manifest['interface'].update(
            developerName='TheAngryPit', category='Productivity', capabilities=['Read','Write'],
            shortDescription=description, websiteURL=url,
            longDescription=('Pick a playbook for a bug, feature or review. Read the original principles and verify the result in Codex.' if package=='pstack' else 'Extend Pstack with Dyl and Thermos review, learning paths, PR walkthroughs and plugin checks. Requires Pstack.'),
            defaultPrompt=(['Which playbook fits a flaky test? Explain without editing files.'] if package=='pstack' else ['Walk me through this diff in order of risk.']))
        (root/'.codex-plugin/plugin.json').write_text(json.dumps(manifest,indent=2)+'\n')
        shutil.copy(src/'LICENSE',root/'LICENSE.pstack')
        for n in sorted(selection):
            old = 'cursor-'+n
            new = aliases[old]
            dest = root/'skills'/new
            orig = (n in core and n.startswith('principle-')) or n in {'statechart','make-bot-ui'}
            source = src/'skills'/n if orig else inputs/old
            if n in CUSTOM:
                dest.mkdir(parents=True)
                desc,body = CUSTOM[n]
                (dest/'SKILL.md').write_text(f'---\nname: {new}\ndescription: {desc}\n---\n\n{body}\n')
                continue
            shutil.copytree(source,dest,ignore=shutil.ignore_patterns('runtime','MIRROR.md','test','.DS_Store'))
            for f in dest.rglob('*'):
                if f.suffix not in {'.md','.yaml','.ts','.toml','.py'} or not f.is_file(): continue
                s = f.read_text()
                if orig:
                    s = s.replace('name: '+n+'\n','name: '+new+'\n',1).replace('../benchmark-checklist/','../pstack-benchmark-checklist/')
                    s = re.sub(r'\]\((\.\./)?principle-', r'](\1pstack-principle-', s)
                else:
                    s = rewrite(s)
                if n=='poteto-help' and f.name=='01-setup.md':
                    s = """# Set up Pstack in Codex

With the TheAngrySkills marketplace registered, run `codex plugin add pstack@theangryskills`. Start a fresh session and select `pstack: pstack-poteto-help` in the skill picker. Ask which playbook fits a small change.

Use pstack-setup-pstack to review available models and routing. Keep existing selections. Use pstack-poteto-mode with the task you want to run. Extras are installed separately with `codex plugin add pstack-extras@theangryskills`.
""".replace('pstack: ', 'pstack:')
                if n=='poteto-help' and 'guide' in f.parts:
                    s = s.replace('.cursor/skills/', '.agents/skills/')
                    s = re.sub(r'^One situational skill is for Grok Bot users.*', 'Use pstack-make-bot-ui with any backend that exposes an authorized trigger.',s,flags=re.M)
                    s = re.sub(r'(?<![\w:/])/(\w[\w-]*)',lambda m: '$'+aliases['cursor-'+m[1]] if m[1] in core else m[0],s)
                    if f.name=='07-overnight.md':
                        s = '# Codex scheduling\n\nUse the autonomous-run and pause-safely playbooks. Only promise a future wake when an authorized scheduler confirms it. Record the stop condition, cancellation route and next checkpoint. Otherwise leave a resumable handoff.\n'
                s = s.replace('exact `cursor-*` names','exact `pstack-*` names')
                if n=='pr-review-canvas-pr-review-canvas' and f.name=='SKILL.md':
                    s = s.replace('as a Cursor Canvas','as a visual walkthrough')
                    s = s[:s.index('## Codex adaptation')] + """# PR review walkthrough

Use the supplied PR or local diff. For a PR, read its description and diff through the authorized GitHub connection or gh. Check the head revision and whether any files were truncated. Ask for the target only when the change is ambiguous.

Use Visualize when available. For a project-local diff file, scripts/cursor_canvas_adapters.py provides render_pr_review_canvas(project_root, diff_source) to generate HTML and Markdown. Inspect the result against the original diff. Label partial coverage and keep the review local unless asked to publish.

""" + s[s.index('## Group changes'):s.index('The canvas SDK')].rstrip() + '\n'
                if n=='check-agent-compatibility':
                    s = s.replace('.cursor-plugin/', '.codex-plugin/').replace('".cursor-plugin"', '".codex-plugin"')
                if n=='statechart':
                    if f.name=='worker.ts':
                        s = s.replace('  console.error(messageOf(error));',
                            '  fs.writeFileSync(path.join(stage, "failure.txt"), messageOf(error), { flag: "wx" });')
                    if f.name=='statechart.ts':
                        s = s.replace('stdio: ["ignore", "inherit", "inherit"]', 'stdio: ["ignore", "inherit", "pipe"]')
                        s = s.replace('    janitor = spawn(', """    const diagnostics = new Promise<string>((resolve) => {
      let tail = "";
      worker.stderr!.setEncoding("utf8").on("data", (chunk) => {
        tail = (tail + chunk).slice(-65536);
      }).on("close", () => resolve(tail));
    });
    janitor = spawn(""")
                        s = s.replace('    if (stop) {\n      console.error(', """    const failure = path.join(stage, "failure.txt");
    if (verdict === 2 && fs.existsSync(failure)) {
      console.error(fs.readFileSync(failure, "utf8"));
    } else {
      process.stderr.write(await diagnostics);
    }
    if (stop) {
      console.error(""")
                    s = re.sub(r'    const r = await mise\("install".*?    found = await where\(\);','    throw new Error("Provide TLA2TOOLS and Java 11+ or preinstall the pinned mise tools.");',s,flags=re.S)
                    s = re.sub(r'    if \(where.status !== 0 && !where.error\).*?(?=    if \(where.status === 0)', '',s,flags=re.S)
                    s = s.replace('The first TLA+ run installs TLC and Java with mise and needs network access.', 'Provide TLA2TOOLS and Java 11+ or preinstall TLC and Java with mise.').replace('then a pinned','then an existing pinned')
                if not n.startswith('principle-'):
                    s = s.replace('../poteto-mode/', '../pstack-poteto-mode/').replace('cursor-principle-*','pstack-principle-*').replace('$cursor-verify-', '$verify-')
                    if package == 'pstack-extras':
                        s = s.replace('`cursor-team-kit`', 'the bundled Team Kit skills').replace('the bundled Team Kit skills plugin','the bundled Team Kit skills')
                f.write_text(s)
            if n=='poteto-mode':
                for profile in ['poteto-agent','comment-sicko']:
                    path = mirror/'skills/core/model-capability-router/assets/agents'/(profile+'.toml')
                    (dest/'agents'/path.name).write_text(rewrite(path.read_text()))
                with (dest/'SKILL.md').open('a') as f:
                    f.write('\n## Codex delegation\n\nUse model-capability-router when available for authorized worker selection. Otherwise respect native defaults. Use registered roles when available. For an equivalent authorized native worker, supply the matching instructions from agents/poteto-agent.toml or agents/comment-sicko.toml. These files do not register roles. Keep work local if delegation is unavailable and identify any independent review still needed.\n')
        casing = {word.lower(): word for word in ('API', 'CI', 'CLI', 'PR', 'TDD', 'TypeScript', 'UI')}
        for skill in (root/'skills').iterdir():
            words = skill.name.removeprefix('pstack-').split('-')
            title = ' '.join(casing.get(word, word.title()) for word in words)
            write_metadata(skill, policy_by_name[skill.name[7:]], title)
        print(package,len(selection))

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
