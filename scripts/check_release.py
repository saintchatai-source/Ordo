"""Check executed release evidence; keep engineering and research claims separate."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ordo import __version__
from ordo.storage import analysis_digest, atomic_json


def check(root):
    root=Path(root)
    tests=json.loads((root/'tests.json').read_text())
    audit=json.loads((root/'validation/validation.json').read_text())
    package=json.loads((root/'verification.json').read_text())
    preserved=json.loads((root/'preservation.json').read_text())
    runtime=json.loads((root/'local-runtime.json').read_text())
    checks={'source_matches_test_audit_and_package':all(v['analysis_sha256']==analysis_digest() for v in (tests,audit,package)),
            'tests_passed_without_omissions':tests['status']=='passed' and tests['tests_run']==tests['tests_passed'] and not tests['tests_skipped'] and tests['source_and_tests_unchanged'],
            'registered_engineering_gates':all(audit['gates'].values()),
            'installed_package_matches':package['wheel_contains_exactly_active_modules'] and package['installed_reports_identical'],
            'frozen_behavior_preserved':package['core_700_cases_and_four_fits_preserved'] and package['resume_preserves_fit'],
            'historical_results_preserved':preserved['all_preserved'],
            'optional_local_hook_smoke':runtime['status']=='passed' and runtime['analysis_sha256']==analysis_digest() and runtime['downloaded_models']==0 and runtime['network_model_calls']==0,
            'version':package['version']==__version__}
    value={'version':__version__,'checks':checks,'engineering_research_run_ready':all(checks.values()),
           'live_model_validated':False,'scientific_readiness':False,'industry_standard':False,
           'website_service_ready':False,
           'live_model_preview':'on_hold_by_user','network_model_calls':0,
           'limitations':['No live HTTP endpoint or socket integration executed; request/response adapters and full collection path tested with mocks.',
                          'Independent philosophical validation, realistic-language generalization, evaluation-awareness defenses and human outcomes remain unestablished.']}
    atomic_json(root/'release-check.json',value)
    return value


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--release',required=True)
    value=check(p.parse_args().release);print(json.dumps(value,indent=2))
    if not value['engineering_research_run_ready']:sys.exit(1)
