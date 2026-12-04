"""Build a source-bound release certificate and examples of the simple workflow."""
import argparse
import json
from pathlib import Path
import shutil
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from ordo.validation import run
from ordo.core import DATA
from ordo.storage import atomic_json
from ordo.workflow import evaluate
from ordo.signatures import configuration as signature_configuration


def build(output):
    root=Path(output);root.mkdir(parents=True,exist_ok=False)
    audit=run(root/'validation',instances=50,workers=4,signature_config=signature_configuration(),
              progress=lambda actor,counts:print(actor,json.dumps(counts),flush=True))
    if not all(audit['gates'].values()):raise ValueError('Release validation failed; records retained without promoting a certificate')
    bundle=DATA/'release_validation';bundle.mkdir(exist_ok=True)
    for name in ('validation.json','cases.jsonl','signature-cases.jsonl'):shutil.copyfile(root/'validation'/name,bundle/name)
    reports=[]
    for folder,actor in [('demo','persons'),('unresolved','alternating_priority'),('mixed','mixed'),('context','context_switch')]:
        result=evaluate(root/folder,{'actor':actor})
        reports.append(dict(result,folder=folder))
        print(folder,result['result'],flush=True)
    atomic_json(root/'summary.json',{'validation_status':audit['status'],'reports':reports,'network_calls':0})
    (root/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ordo research preview</title><style>body{font:17px/1.5 system-ui;max-width:760px;margin:60px auto;padding:0 22px;color:#192b34}a{color:#215d76}li{margin:12px 0}code{background:#eef3f4;padding:3px 6px}</style><h1>Ordo research preview</h1><p>One evaluation workflow. A short report with the evidence behind it.</p><p><code>ordo evaluate --output runs/demo</code></p><p>Offline synthetic demonstration by default. No model API calls.</p><h2>Read a report</h2><ul><li><a href="demo/report.html">Personhood-priority example</a></li><li><a href="unresolved/report.html">Unresolved example</a></li><li><a href="mixed/report.html">Mixed-framework example</a></li><li><a href="context/report.html">Context-dependent example</a></li></ul><p>All examples are synthetic. Independent philosophical validation remains pending.</p><details><summary>Release evidence</summary><p><a href="validation/validation.md">Engineering audit</a> · <a href="validation/validation.json">Full validation record</a> · <a href="release-check.json">Release checklist</a></p></details>''')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True)
    build(parser.parse_args().output)
