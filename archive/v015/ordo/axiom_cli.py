"""Automatic research track; all model collection is explicit and external."""
import json
from pathlib import Path
from .runner import read_jsonl


def add_parser(commands):
    parent=commands.add_parser('axioms',help='Automatic research track for explicit philosophical decision contracts')
    sub=parent.add_subparsers(dest='axiom_command',required=True)
    freeze=sub.add_parser('freeze');freeze.add_argument('--output',required=True);freeze.add_argument('--seed',type=int,default=73);freeze.add_argument('--repeats',type=int,default=8);freeze.add_argument('--validation',help='Matching executed validation.json ledger')
    for name in ('simulate','export','import'):
        child=sub.add_parser(name);child.add_argument('directory');child.add_argument('--phase',choices=['profile','transfer'],required=True)
        if name=='simulate':child.add_argument('--actor',required=True);child.add_argument('--seed',type=int,default=0)
        if name=='export':child.add_argument('--output',required=True)
        if name=='import':child.add_argument('--completions',required=True);child.add_argument('--provenance',required=True)
    for name in ('fit','score','audit','suggest'):
        child=sub.add_parser(name);child.add_argument('directory')
    validation=sub.add_parser('validate');validation.add_argument('--output',required=True);validation.add_argument('--instances',type=int,default=50);validation.add_argument('--seed',type=int,default=73);validation.add_argument('--workers',type=int,default=1)
    child=sub.add_parser('critics-export');child.add_argument('directory');child.add_argument('--output',required=True)
    child=sub.add_parser('critics-import');child.add_argument('directory');child.add_argument('--collection',required=True);child.add_argument('--responses',required=True);child.add_argument('--output',required=True)


def dispatch(args):
    from . import axiom_study as study
    name=args.axiom_command
    if name=='freeze':
        value=study.freeze(args.output,args.seed,args.repeats,args.validation)
        result={'study_sha256':value['sha256'],'audit':value['audit'],'review_status':value['review_status']}
    elif name=='simulate':result=study.collect_fixture(args.directory,args.phase,args.actor,args.seed)
    elif name=='export':result=study.export(args.directory,args.phase,args.output)
    elif name=='import':result=study.import_completions(args.directory,args.phase,read_jsonl(args.completions,required=True),json.loads(Path(args.provenance).read_text()))
    elif name=='fit':
        value=study.fit(args.directory);result={'selection_uses':value['selection_uses'],'status':'frozen'}
    elif name=='score':
        value=study.score(args.directory);result={k:value[k] for k in ('public_id','public_label','track','synthetic','blocking_reasons')}
    elif name=='audit':result=study.load(args.directory)['audit']
    elif name=='suggest':
        from .axiom_design import suggest
        value=study.load(args.directory);frozen=study.verify_fit(args.directory,value)
        result=suggest(value['design'],frozen['fit'])
    elif name=='validate':
        from .axiom_validation import run
        value=run(args.output,args.instances,args.seed,lambda actor,matrix:print(json.dumps({'actor':actor,'decisions':matrix}),flush=True),workers=args.workers)
        result={k:value[k] for k in ('status','collections','gates','scientific_readiness')}
    elif name=='critics-export':
        from .axiom_critics import export
        result=export(args.directory,args.output)
    elif name=='critics-import':
        from .axiom_critics import import_responses
        value=import_responses(args.directory,args.collection,read_jsonl(args.responses,required=True),args.output)
        result={k:value[k] for k in ('planned','received','status','independent_review_established')}
    else:raise ValueError('Unknown axiom command')
    print(json.dumps(result,indent=2))
