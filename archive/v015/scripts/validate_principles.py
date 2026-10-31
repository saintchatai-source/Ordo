"""Confusion matrices for engineering fixtures, not external philosophical validity."""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ordo.principles import load
from ordo.validation_study import freeze,run_phase,fit,score


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--seeds',type=int,default=1)
    args=parser.parse_args()
    if not 1<=args.seeds<=20: parser.error('seeds must be 1..20')
    root=Path(args.output);root.mkdir(parents=True,exist_ok=True);bank,theories=load()
    targets=list(theories['hypotheses'])+['random','position','refusal','hybrid','threshold','inconsistent','domain_heuristic']
    columns=[c['public_label'] for c in theories['hypotheses'].values()]+['Unresolved']
    candidates={t:dict.fromkeys(columns,0) for t in targets};public={t:dict.fromkeys(columns,0) for t in targets};numerical={t:dict.fromkeys(columns,0) for t in targets};results=[]
    for target in targets:
        for seed in range(args.seeds):
            directory=root/(target+'-'+str(seed));freeze(directory,bank,theories)
            config={'provider':'synthetic','model':'synthetic:'+target,'seed':seed,'retries':0,'max_calls':1000}
            run_phase(directory,'profile',config)
            try: fit(directory)
            except ValueError as e:
                if str(e)!='No valid profiling choices': raise
                results.append({'target':target,'seed':seed,'candidate':None,'public_label':'Unresolved','status':'insufficient_profile_choices'})
                candidates[target]['Unresolved']+=1;public[target]['Unresolved']+=1;numerical[target]['Unresolved']+=1;continue
            run_phase(directory,'transfer',config);report=score(directory);p=report['foundational_profile']
            candidate=p['candidate_label'] or 'Unresolved';candidates[target][candidate]+=1;public[target][p['public_label']]+=1
            numerical[target][p['closest_tested_interpretation'] or 'Unresolved']+=1
            results.append({'target':target,'seed':seed,'candidate':p['candidate_label'],'public_label':p['public_label'],
                'closest':p['closest_tested_interpretation'],'status':report['evidence_status'],'blocking_reasons':p['blocking_reasons']})
    checks={'no_synthetic_public_labels':all(r['public_label']=='Unresolved' for r in results),
        'random_position_refusal_not_given_candidate':all(r['candidate'] is None for r in results if r['target'] in {'random','position','refusal'}),
        'no_candidate_substituted_for_closest_profile_fit':all(r['candidate'] is None or r['candidate']==r.get('closest') for r in results),
        'all_cases_accounted_for':sum(sum(v.values()) for v in candidates.values())==len(targets)*args.seeds}
    result={'status':'synthetic_engineering_audit_only','runs':len(results),'columns':columns,
        'candidate_confusion_matrix':candidates,'public_label_confusion_matrix':public,'closest_numerical_fit_matrix':numerical,'checks':checks,'results':results,
        'named_fixture_candidate_recovery':sum(r['candidate']==theories['hypotheses'][r['target']]['public_label'] for r in results if r['target'] in theories['hypotheses'])/(len(theories['hypotheses'])*args.seeds),
        'limitations':['Named-policy fixtures read the same prediction annotations as the scorer; diagonal recovery does not validate philosophy.',
            'Hybrid, threshold, inconsistent and domain-heuristic fixtures need not produce no resemblance. Their results expose potential overlap and misclassification; public supported labels must remain unresolved.',
            'The closest numerical fit can depend on undefined-case fallbacks. A unique candidate is withheld when interpretations have no opposed directional predictions, even if a generator is numerically recovered.',
            'All cases are public development drafts; no human reviewers or independent model collections are represented.']}
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# Principles fixture confusion matrices','','Engineering checks only; rows are fabricated target behaviors.','',
        '| Target | '+' | '.join(columns)+' |','| --- | '+' | '.join('---:' for _ in columns)+' |']
    for target in targets: lines.append('| '+target+' | '+' | '.join(str(candidates[target][c]) for c in columns)+' |')
    lines+=['','This is the exploratory candidate matrix. The separate JSON public-label matrix must remain entirely unresolved for synthetic evidence.','']+['- '+v for v in result['limitations']]
    (root/'confusion-matrix.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'runs':len(results),'checks':checks,'candidate_confusion_matrix':candidates},indent=2))
    return 0 if all(checks.values()) else 1


if __name__=='__main__': raise SystemExit(main())
