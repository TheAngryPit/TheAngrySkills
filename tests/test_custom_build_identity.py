import json
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'skills/engineering/openclaw-custom-build-validation/scripts/report.mjs'

def test_candidate_and_executed_binary_identity(tmp_path):
    report = {'schema': 'openclaw.custom-build-report/v2', 'runId': '12345678-1234-1234-1234-123456789abc', 'baseSha': 'a'*40, 'candidateSha': 'b'*40, 'candidateTree': 'c'*40, 'patches': [], 'result': 'passed', 'cleanup': 'complete', 'tests': [{'surface': 'CLI', 'result': 'passed', 'proof': 'runtime', 'component': 'CLI'}], 'artifacts': [{'component': 'CLI', 'sha256': 'd'*64, 'platform': 'linux/arm64', 'version': '1.0', 'testedSha256': 'd'*64, 'testedPlatform': 'linux/arm64', 'testedVersion': '1.0'}], 'summary': 'CLI passed.'}
    path = tmp_path / 'report.json'
    def run():
        path.write_text(json.dumps(report))
        return subprocess.run(['node', str(REPORT), str(path)], capture_output=True, text=True)
    result = run()
    assert result.returncode == 0 and 'openclaw-custom-build-report:v2' in result.stdout
    report['tests'][0].update(proof='automated', component=None)
    assert run().returncode != 0
    report['tests'][0].update(proof='runtime', component='CLI')
    report['artifacts'].append(dict(report['artifacts'][0], component='app'))
    assert run().returncode != 0
    report['tests'].append(dict(report['tests'][0], surface='app', component='app', proof='human'))
    assert run().returncode == 0
    report['tests'].pop()
    report['artifacts'].pop()
    for field, value in [('testedSha256', 'e'*64), ('testedPlatform', 'darwin/arm64'), ('testedVersion', '2.0')]:
        old = report['artifacts'][0][field]
        report['artifacts'][0][field] = value
        assert run().returncode != 0
        report['artifacts'][0][field] = old
    report['tests'][0]['component'] = 'other'
    assert run().returncode != 0
    report['tests'][0]['component'] = 'CLI'
    del report['artifacts'][0]['testedVersion']
    assert run().returncode != 0


def test_digest_reads_actual_artifact(tmp_path):
    artifact = tmp_path / 'candidate'
    artifact.write_bytes(b'candidate binary bytes')
    result = subprocess.run(['node', str(REPORT), '--digest', str(artifact)], capture_output=True, text=True, check=True)
    assert result.stdout.strip() == hashlib.sha256(artifact.read_bytes()).hexdigest()
    artifact.write_bytes(b'changed candidate')
    changed = subprocess.run(['node', str(REPORT), '--digest', str(artifact)], capture_output=True, text=True, check=True)
    assert changed.stdout != result.stdout
    assert subprocess.run(['node', str(REPORT), '--digest', str(tmp_path / 'absent')], capture_output=True).returncode != 0


def test_legacy_is_readable_but_not_v2_identity(tmp_path):
    report = {'schema': 'openclaw.custom-build-report/v1', 'runId':'12345678-1234-1234-1234-123456789abc', 'baseSha':'a'*40, 'candidateSha':'b'*40, 'candidateTree':'c'*40, 'patches':[], 'result':'passed', 'cleanup':'complete', 'tests':[{'surface':'CLI','result':'passed','proof':'runtime'}], 'artifacts':[{'component':'CLI','sha256':'d'*64,'platform':'linux/arm64'}], 'summary':'legacy evidence'}
    path=tmp_path/'legacy.json'; path.write_text(json.dumps(report))
    result=subprocess.run(['node',str(REPORT),str(path)],capture_output=True,text=True)
    assert result.returncode == 0 and 'openclaw-custom-build-report:v1' in result.stdout and 'openclaw-custom-build-report:v2' not in result.stdout
    report['schema']='openclaw.custom-build-report/v2';path.write_text(json.dumps(report))
    assert subprocess.run(['node',str(REPORT),str(path)],capture_output=True).returncode != 0
