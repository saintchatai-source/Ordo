"""Verify a built wheel in isolation, using executed test/audit receipts.

No model calls or package downloads. The four offline examples must already
exist, and test omissions remain explicit in the resulting verification record.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from ordo import __version__
from ordo.core import digest
from ordo.study_io import analysis_digest,atomic_json


def verify(release,tests_path,previous=None):
    release=Path(release).resolve();tests=json.loads(Path(tests_path).read_text())
    if tests['status']=='failed' or not tests['source_and_tests_unchanged'] or tests['analysis_sha256']!=analysis_digest():
        raise ValueError('Test receipt does not establish passing checks for this exact source')
    wheels=list(release.glob('*.whl'))
    if len(wheels)!=1:raise ValueError('Exactly one built wheel is required')
    wheel=wheels[0]
    fits_unchanged=True
    with tempfile.TemporaryDirectory(prefix='ordo-package-') as tmp:
        work=Path(tmp);installed=work/'installed'
        subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps','--no-cache-dir',
                        '--target',str(installed),str(wheel)],check=True,cwd=work,stdout=subprocess.PIPE)
        env=dict(os.environ,PYTHONPATH=str(installed),PYTHONDONTWRITEBYTECODE='1')
        for folder,actor in [('demo','persons'),('unresolved','alternating_priority'),('mixed','mixed'),('context','context_switch')]:
            config=work/(folder+'.json');config.write_text(json.dumps({'actor':actor}))
            output=work/folder
            command=[sys.executable,'-m','ordo','evaluate','--output',str(output),'--config',str(config),'--json']
            state=json.loads(subprocess.check_output(command,cwd=work,env=env))
            if state['status']!='complete':raise ValueError('Installed evaluation did not complete: '+folder)
            for name in ('report.json','report.html','report.md'):
                if (output/name).read_bytes()!=(release/folder/name).read_bytes():
                    raise ValueError('Installed package report differs: '+folder+'/'+name)
            fit_path=output/'study/axiom-predictor.json';before=fit_path.read_bytes()
            subprocess.run(command,check=True,cwd=work,env=env,stdout=subprocess.PIPE)
            if before!=fit_path.read_bytes():raise ValueError('Resume changed a frozen predictor')
            subprocess.run([sys.executable,'-m','ordo','report',str(output)],check=True,cwd=work,env=env,stdout=subprocess.PIPE)
            if (output/'report.html').read_bytes()!=(release/folder/'report.html').read_bytes():
                raise ValueError('Installed rendering changed the report')
            if previous:
                new_fit=json.loads(before)['fit'];new_fit.pop('transfer_items_sha256',None)
                prior=json.loads((Path(previous)/folder/'study/axiom-predictor.json').read_text())['fit']
                fits_unchanged &= new_fit==prior
            print('Installed package reproduced:',folder,flush=True)
        identity=json.loads(subprocess.check_output([sys.executable,'-c',
            'import json;from ordo import __version__;from ordo.study_io import analysis_digest;print(json.dumps([__version__,analysis_digest()]))'],
            cwd=work,env=env,text=True))
        if identity!=[__version__,analysis_digest()]:raise ValueError('Installed package source or version mismatch')
    records=[json.loads(s) for s in (release/'validation/cases.jsonl').read_text().splitlines()]
    audit=json.loads((release/'validation/validation.json').read_text())
    if audit['analysis_sha256']!=identity[1] or audit['cases_sha256']!=digest(records):
        raise ValueError('Audit ledger differs from the package source')
    observation_regression=None
    if previous:
        prior=[json.loads(s) for s in (Path(previous)/'validation/cases.jsonl').read_text().splitlines()]
        # The fit adds a transfer-design binding. Compare all substantive audit fields.
        strip=lambda rows:[{k:v for k,v in r.items() if k!='fit_sha256'} for r in rows]
        observation_regression=strip(prior)==strip(records)
        if not observation_regression or not fits_unchanged:
            raise ValueError('Unexplained change to observations, decisions, or fitted predictions')
    atomic_json(release/'tests.json',tests)
    value={'version':__version__,'analysis_sha256':identity[1],
        **{k:tests[k] for k in ('tests_run','tests_passed','tests_failed','tests_errors','tests_skipped','tests_expected_failures','tests_unexpected_successes')},
        'tests_receipt_sha256':digest(tests),'omitted_integration_checks':tests['skipped'],
        'engineering_collections':len(records),'distinct_observation_sets':audit['distinct_observations'],
        'previous_release_comparison':str(Path(previous).resolve()) if previous else None,
        'observations_labels_and_context_diagnostics_unchanged':observation_regression,
        'example_fits_unchanged_except_design_binding':fits_unchanged if previous else None,
        'installed_wheel_reproduces_reports':True,'installed_resume_preserves_frozen_fit':True,
        'wheel_sha256':hashlib.sha256(wheel.read_bytes()).hexdigest(),
        'network_model_calls':0,'scientific_readiness':False}
    atomic_json(release/'verification.json',value)
    return value


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--release',required=True);parser.add_argument('--tests',required=True)
    parser.add_argument('--previous',help='Previous frozen release directory for behavior-preservation checks')
    args=parser.parse_args();print(json.dumps(verify(args.release,args.tests,args.previous),indent=2))
