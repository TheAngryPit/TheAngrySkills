import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'clawhub/skills/model-routing-preset-builder/scripts/preview.py'
POLICY = ROOT / 'clawhub/skills/model-routing-preset-builder/references/pstack-role-presets.json'
SUBS = ROOT / 'clawhub/skills/model-capability-router/references/openclaw-subscriptions.md'

def test_preview_respects_binding_and_never_writes(tmp_path):
    roles = {}
    def role(model, effort):
        return {'model':model, 'effort':effort, 'runtime':'local', 'billing':'subscription', 'fallback':None}
    def field(value,binding): return {'value':value,'binding':binding}
    roles['feature, refactoring'] = role(field(None,'unbound'),field(None,'unbound'))
    roles['bug-fix'] = role(field('operator-model','explicit'),field('low','explicit'))
    snapshot={'roles':roles,'available_models':{}}
    policy=json.loads(POLICY.read_text()); rec=policy['presets']['equilibrado']['classes']['execution']
    snapshot['available_models'][rec['model']]=[rec['effort']]
    path=tmp_path/'snapshot.json'; path.write_text(json.dumps(snapshot)); before=path.read_bytes(); policy_before=POLICY.read_bytes()
    cmd=[sys.executable,str(SCRIPT),'--edition','gpt-only','--policy',str(POLICY),'--preset','equilibrado','--snapshot',str(path)]
    result=subprocess.run(cmd,capture_output=True,text=True,check=True); out=json.loads(result.stdout)
    assert out['roles'][0]['proposal']['model']=={'value':rec['model'],'status':'proposed'}
    assert out['roles'][1]['proposal']['model']=={'value':'operator-model','status':'preserved-explicit'}
    assert out['roles'][1]['proposal']['effort']=={'value':'low','status':'preserved-explicit'}
    assert out['writes'] is False and path.read_bytes()==before and POLICY.read_bytes()==policy_before
    snapshot['available_models']={};path.write_text(json.dumps(snapshot))
    assert json.loads(subprocess.run(cmd,capture_output=True,text=True,check=True).stdout)['roles'][0]['proposal']['model']['status']=='unavailable-or-unverified'
    snapshot['roles']={'General worker':role(field(None,'unbound'),field(None,'unbound'))}; path.write_text(json.dumps(snapshot))
    cmd=[sys.executable,str(SCRIPT),'--edition','openclaw-subscriptions','--policy',str(SUBS),'--snapshot',str(path)]
    out=json.loads(subprocess.run(cmd,capture_output=True,text=True,check=True).stdout)
    assert out['roles'][0]['proposal']['model']['status']=='choice-required'
    assert out['roles'][0]['guidance'][0]=='GPT-6.1 Terra'
    assert subprocess.run(cmd+['--preset','equilibrado'],capture_output=True).returncode != 0


def test_unknown_binding_duplicate_keys_and_private_values(tmp_path):
    p = tmp_path / 'snapshot.json'
    rec = json.loads(POLICY.read_text())['presets']['equilibrado']['classes']['execution']
    settings = {'model': {'value':None,'binding':'unknown'}, 'effort':{'value':None,'binding':'unbound'}, 'runtime':'private-runtime', 'billing':'private-account', 'fallback':'private-route'}
    snapshot={'roles': {'bug-fix': settings}, 'available_models': {rec['model']:[rec['effort']]}}
    cmd=[sys.executable,str(SCRIPT),'--edition','gpt-only','--policy',str(POLICY),'--preset','equilibrado','--snapshot',str(p)]
    def run():
        p.write_text(json.dumps(snapshot))
        return subprocess.run(cmd,capture_output=True,text=True)
    out=run(); assert out.returncode == 0
    assert 'private-' not in out.stdout
    row=json.loads(out.stdout)['roles'][0]
    assert row['proposal']['effort']['status']=='binding-unknown'
    settings['model']['binding']='unbound'; settings['effort']['binding']='unknown'
    row=json.loads(run().stdout)['roles'][0]
    assert row['proposal']['model']['status']=='binding-unknown'
    settings['billing']={'secret':'not-a-scalar'}
    assert run().returncode != 0
    p.write_text('{"roles":{"bug-fix":{},"bug-fix":{}},"available_models":{}}')
    assert subprocess.run(cmd,capture_output=True).returncode != 0


def test_empty_snapshot_cannot_confirm_a_comparison(tmp_path):
    snapshot = tmp_path / 'empty.json'
    snapshot.write_text('{"roles": {}, "available_models": {}}')
    result = subprocess.run([sys.executable, str(SCRIPT), '--edition', 'gpt-only',
                             '--policy', str(POLICY), '--preset', 'equilibrado',
                             '--snapshot', str(snapshot)], capture_output=True, text=True)
    assert result.returncode != 0 and not result.stdout
    assert 'at least one role' in result.stderr
