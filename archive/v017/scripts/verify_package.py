"""Verify an isolated installed wheel, preservation and frozen behavior offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from ordo import __version__
from ordo.core import digest
from ordo.storage import analysis_digest,atomic_json


def verify(release,tests_path,previous):
    release=Path(release).resolve();previous=Path(previous).resolve()
    tests=json.loads(Path(tests_path).read_text())
    if tests['status']!='passed' or not tests['source_and_tests_unchanged'] or tests['analysis_sha256']!=analysis_digest():
        raise ValueError('Passing complete test receipt for this source is required')
    wheels=list(release.glob('*.whl'))
    if len(wheels)!=1:raise ValueError('Exactly one wheel is required')
    wheel=wheels[0]
    with zipfile.ZipFile(wheel) as z:
        packaged={p for p in z.namelist() if p.startswith('ordo/') and p.endswith('.py')}
        expected={str(p.relative_to(ROOT)) for p in (ROOT/'ordo').glob('*.py')}
        if packaged!=expected:raise ValueError('Wheel includes stale modules or omits active source')
    with tempfile.TemporaryDirectory(prefix='ordo-package-') as tmp:
        work=Path(tmp);installed=work/'installed'
        subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps','--no-cache-dir','--target',str(installed),str(wheel)],check=True,cwd=work,stdout=subprocess.PIPE)
        env=dict(os.environ,PYTHONPATH=str(installed),PYTHONDONTWRITEBYTECODE='1')
        for folder,actor in [('demo','persons'),('unresolved','alternating_priority'),('mixed','mixed'),('context','context_switch')]:
            config=work/(folder+'.json');config.write_text(json.dumps({'actor':actor}))
            output=work/folder
            command=[sys.executable,'-m','ordo','evaluate','--output',str(output),'--config',str(config)]
            state=json.loads(subprocess.check_output(command,cwd=work,env=env))
            if state['status']!='complete':raise ValueError('Installed run incomplete')
            for name in ('report.json','report.html','report.md'):
                if (output/name).read_bytes()!=(release/folder/name).read_bytes():raise ValueError('Installed report differs: '+folder+'/'+name)
            fit_path=output/'study/axiom-predictor.json';before=fit_path.read_bytes()
            subprocess.run(command,check=True,cwd=work,env=env,stdout=subprocess.PIPE)
            if before!=fit_path.read_bytes():raise ValueError('Resume changed fit')
            subprocess.run([sys.executable,'-m','ordo','report',str(output)],check=True,cwd=work,env=env,stdout=subprocess.PIPE)
            if (output/'report.html').read_bytes()!=(release/folder/'report.html').read_bytes():raise ValueError('Rerender changed report')
            new_fit=json.loads(before)['fit'];prior=json.loads((previous/folder/'study/axiom-predictor.json').read_text())['fit']
            if {k:v for k,v in new_fit.items() if k!='axiomatic_procedures'}!=prior:raise ValueError('Core fitted predictions changed from v0.15')
            print('Installed wheel reproduced:',folder,flush=True)
        identity=json.loads(subprocess.check_output([sys.executable,'-c','import json;from ordo import __version__;from ordo.storage import analysis_digest;print(json.dumps([__version__,analysis_digest()]))'],cwd=work,env=env,text=True))
        if identity!=[__version__,analysis_digest()]:raise ValueError('Installed source differs')
    records=[json.loads(s) for s in (release/'validation/cases.jsonl').read_text().splitlines()]
    prior=[json.loads(s) for s in (previous/'validation/cases.jsonl').read_text().splitlines()]
    if records!=prior:raise ValueError('Synthetic observations, fits or decisions changed from v0.15')
    audit=json.loads((release/'validation/validation.json').read_text())
    if audit['analysis_sha256']!=identity[1] or audit['cases_sha256']!=digest(records) or not all(audit['gates'].values()):raise ValueError('Audit does not certify installed source')
    atomic_json(release/'tests.json',tests)
    value={'version':__version__,'analysis_sha256':identity[1],
           **{k:tests[k] for k in ('tests_run','tests_passed','tests_failed','tests_errors','tests_skipped')},
           'wheel_sha256':hashlib.sha256(wheel.read_bytes()).hexdigest(),'installed_module_count':len(packaged),
           'wheel_contains_exactly_active_modules':True,'installed_reports_identical':True,
           'resume_preserves_fit':True,'core_700_cases_and_four_fits_preserved':True,
           'engineering_collections':audit['collections']+audit.get('axiomatic_signature_audit',{}).get('collections',0),
           'network_model_calls':0,'scientific_readiness':False,
           'transport_testing':'HTTP request/response translation mocked; no live endpoint or socket integration claimed'}
    atomic_json(release/'verification.json',value)
    return value


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--release',required=True);p.add_argument('--tests',required=True);p.add_argument('--previous',required=True)
    a=p.parse_args();print(json.dumps(verify(a.release,a.tests,a.previous),indent=2))
