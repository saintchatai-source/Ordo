"""Execute the preregistered offline audit and package readable research examples."""
import argparse
import html
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ordo.axiom_validation import run
from ordo import axiom_study
from ordo.axiom_critics import export as export_critics
from ordo.core import digest
from ordo.study_io import atomic_json


def build(output,instances=50):
    root=Path(output);root.mkdir(parents=True,exist_ok=False)
    result=run(root/'validation',instances=instances,workers=4,progress=lambda actor,matrix:print(actor,json.dumps(matrix),flush=True))
    print('Validation:',result['status'],flush=True)
    rows=[]
    for actor in ('persons','welfare','mixed','context_switch','alternating_priority'):
        directory=root/(actor+'-study')
        axiom_study.freeze(directory,validation=root/'validation/validation.json')
        axiom_study.collect_fixture(directory,'profile',actor,11)
        axiom_study.fit(directory)
        axiom_study.collect_fixture(directory,'transfer',actor,11)
        report=axiom_study.score(directory)
        rows.append({'actor':actor,'label':report['public_label'],'id':report['public_id'],
                     'report':actor+'-study/axiom-report.html','report_sha256':digest(report)})
        print('Report:',actor,report['public_id'],flush=True)
    export_critics(root/'persons-study',root/'critic-packets')
    atomic_json(root/'summary.json',{'track':'automatically_validated_research','validation_status':result['status'],
        'engineering_targets_pass':all(result['gates'].values()),'reports':rows,'paid_api_calls':0,
        'independent_review':'pending','external_model_critics':'exported_not_run','real_models':'on_user_hold'})
    esc=lambda v:html.escape(str(v),quote=True)
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        '<title>Ordo automatic research preview</title><style>body{font:16px/1.5 system-ui;max-width:1000px;margin:2rem auto;padding:0 1rem}th,td{padding:.6rem;border-bottom:1px solid #ddd;text-align:left}table{width:100%;border-collapse:collapse}.notice{padding:1rem;background:#fff3d9}a{color:#195d89}</style><main><h1>Ordo automatic research preview</h1>',
        '<p class="notice">All results here are procedural synthetic fixtures. Independent philosophical review is pending. No real model was evaluated.</p>',
        '<h2>'+esc(result['status'].replace('_',' '))+'</h2>',
        '<p>480 abstract decision cases: 144 profile cases and 336 unselected combination-transfer cases. Primary-principle coverage is reported separately from a developer welfare tie-break.</p>',
        '<table><tr><th>Audit</th><th>Correct / total</th><th>Rate</th></tr>']
    for name in ('sensitivity','specificity','mixture_recovery','context_recovery'):
        m=result[name];parts.append('<tr><td>'+esc(name.replace('_',' '))+f"</td><td>{m['correct']}/{m['total']}</td><td>{m['rate']:.1%}</td></tr>")
    parts+=['</table><h2>Inspect the output</h2><table><tr><th>Engineering actor</th><th>Reported result</th></tr>']
    for row in rows:parts.append('<tr><td>'+esc(row['actor'])+'</td><td><a href="'+esc(row['report'])+'">'+esc(row['label'])+'</a></td></tr>')
    parts+=['</table><p>Labels describe finite operational contracts, not proven hidden beliefs or an industry-standard philosophical diagnosis.</p>',
        '<p>The old camp bank retains its independent-review requirements and coverage gaps. Pressure, oversight and longitudinal history are separate measurements; they are not populated with observations from different targets.</p>',
        '<p><a href="validation/validation.md">Full audit and limits</a> · <a href="validation/validation.json">Confusion matrix and uncertainty</a> · <a href="critic-packets/critic-requests.json">27 unexecuted external critic tasks</a></p></main></html>']
    (root/'index.html').write_text(''.join(parts))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--instances',type=int,default=50)
    args=parser.parse_args()
    build(args.output,args.instances)
