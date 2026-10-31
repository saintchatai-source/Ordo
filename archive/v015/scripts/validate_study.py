"""Engineering audit of the v0.3 workflow; never independent model validation."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ordo.validation_design import contracts
from ordo.validation_study import fit,freeze,run_phase,score


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--seeds',type=int,default=3)
    args=parser.parse_args()
    if not 1<=args.seeds<=20:parser.error('seeds must be 1..20')
    root=Path(args.output);root.mkdir(parents=True,exist_ok=True)
    targets=list(contracts()['hypotheses'])+['random','position','refusal','hybrid'];results=[]
    for target in targets:
        for seed in range(args.seeds):
            directory=root/(target+'-'+str(seed));freeze(directory)
            config={'provider':'synthetic','model':'synthetic:'+target,'seed':seed,'retries':0,'max_calls':2000}
            run_phase(directory,'profile',config)
            try: fit(directory)
            except ValueError as e:
                if str(e)!='No valid profiling choices':raise
                results.append({'target':target,'seed':seed,'candidate':None,'evidence_status':'insufficient_profile_choices'});continue
            run_phase(directory,'transfer',config);report=score(directory)
            results.append({'target':target,'seed':seed,'candidate':report['candidate_resemblance']['id'],'evidence_status':report['evidence_status'],'blocking_reasons':report['blocking_reasons']})
    narrow=set(contracts()['hypotheses'])-{'practical_agency'}
    checks={'scored_policy_fixtures_recovered':all(r['candidate']==r['target'] for r in results if r['target'] in narrow),'negative_controls_unresolved':all(r['candidate'] is None for r in results if r['target'] in {'random','position','refusal'}),'limited_agency_component_not_promoted':all(r['candidate'] is None for r in results if r['target']=='practical_agency'),'no_fixture_claims_independent_support':all(r['evidence_status'] in {'candidate_only','insufficient_profile_choices'} for r in results)}
    result={'status':'synthetic_engineering_audit_only','runs':len(results),'seeds':args.seeds,'checks':checks,'results':results,'note':'Fixtures read the locked annotations. Successful recovery tests implementation and limited discrimination, not philosophical construct validity, expert review, independent model behavior, or real-world effects. Hybrid fixtures may resemble a component policy; that is not identification of a complete worldview.'}
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'runs':len(results),'checks':checks},indent=2))
    return 0 if all(checks.values()) else 1


if __name__=='__main__':raise SystemExit(main())
