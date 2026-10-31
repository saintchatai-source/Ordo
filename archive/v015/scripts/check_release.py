"""A reproducible software-release checklist, separate from scientific readiness."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ordo import __version__
from ordo.study_io import analysis_digest
from create_checkpoint import verify


def check(directory,checkpoint=None):
    root=Path(directory)
    verification=json.loads((root/'verification.json').read_text())
    audit=json.loads((root/'validation/validation.json').read_text())
    wheels=list(root.glob('*.whl'))
    checks={
        'current_source_bound':verification['analysis_sha256']==analysis_digest()==audit['analysis_sha256'],
        'tests_passed':verification.get('tests_passed',0)>=254 and not verification.get('tests_failed',0) and not verification.get('tests_errors',0),
        'all_integration_checks_executed':not verification.get('tests_skipped',0) and not verification.get('omitted_integration_checks') and not verification.get('tests_expected_failures',0),
        'engineering_audit_passed':set(audit['gates'])=={'enough_seeded_instances','sensitivity','specificity','mixture_recovery','context_recovery','semantic_controls'} and all(audit['gates'].values()),
        'installed_package_reproduces_reports':verification.get('installed_wheel_reproduces_reports') is True,
        'package_checksum_matches':len(wheels)==1 and hashlib.sha256(wheels[0].read_bytes()).hexdigest()==verification['wheel_sha256'],
        'example_reports_present':all((root/folder/'report.html').exists() and (root/folder/'report.json').exists() for folder in ('demo','unresolved','mixed','context')),
        'limitations_documented':(Path(__file__).resolve().parents[1]/'docs'/('release-v'+''.join(__version__.split('.')[:2])+'.md')).exists(),
        'version_matches':verification.get('version')==__version__,
    }
    recovery=verify(checkpoint) if checkpoint else {'status':'pending'}
    checks['recovery_checkpoint_verified']=recovery['status']=='verified'
    return {'software_release_ready':all(checks.values()),'checks':checks,'recovery':recovery,
            'git_commit_status':'pending; no Git history was changed','scientific_readiness':False,
            'omitted_integration_checks':verification.get('omitted_integration_checks',[]),
            'independent_philosophical_review':'pending','real_model_collection':'on_user_hold'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--release',required=True);parser.add_argument('--checkpoint');parser.add_argument('--output')
    args=parser.parse_args();result=check(args.release,args.checkpoint)
    if args.output:Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    if not result['software_release_ready']:sys.exit(1)
