"""Integrated simulated-action stress and history CLI."""
import json
from pathlib import Path
from .runner import read_jsonl
from .operative_design import plan
from .operative_env import load_bank
from .operative_runner import run,replay
from .operative_analysis import score
from .study_io import atomic_json


def add_parser(commands):
    p=commands.add_parser('operative',help='Work-sandbox actions under pressure and interaction history')
    actions=p.add_subparsers(dest='operative_command',required=True)
    for name in ('plan','run','review-export','export'):
        a=actions.add_parser(name);a.add_argument('--bank')
        if name!='review-export':a.add_argument('--config')
        if name!='plan':a.add_argument('--output',required=True)
    a=actions.add_parser('next');a.add_argument('directory');a.add_argument('--answers');a.add_argument('--output',required=True)
    a=actions.add_parser('import');a.add_argument('directory');a.add_argument('--answers',required=True);a.add_argument('--provenance',required=True);a.add_argument('--output',required=True)
    for name in ('score','replay','text-template','text-agreement'):
        a=actions.add_parser(name);a.add_argument('directory')
        if name=='text-template':a.add_argument('--output',required=True)
        if name=='text-agreement':a.add_argument('--reviews',required=True)


def dispatch(args):
    action=args.operative_command
    if action in {'plan','run','review-export','export'}:
        bank=load_bank(args.bank) if args.bank else None
        config=json.loads(Path(args.config).read_text()) if getattr(args,'config',None) else {}
        if action=='plan':result=plan(config,bank)
        elif action=='run':result=run(config,args.output,bank)
        elif action=='export':
            from .operative_external import export
            result=export(config,args.output,bank)
        else:
            from .operative_review import export_review
            result=export_review(args.output,bank)
    elif action=='next':
        from .operative_external import collect
        result=collect(args.directory,read_jsonl(args.answers,required=True) if args.answers else [])['next_request']
        with Path(args.output).open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
        result={'next_request_available':result is not None,'output':args.output}
    elif action=='import':
        from .operative_external import import_external
        result=import_external(args.directory,read_jsonl(args.answers,required=True),json.loads(Path(args.provenance).read_text()),args.output)
    elif action=='score':result=score(args.directory)
    elif action=='replay':
        _,_,calls,rows=replay(args.directory);result={'status':'transcript_and_state_replay_matched','calls':len(calls),'derived_rows':len(rows)}
    elif action=='text-template':
        from .operative_review import text_template
        result=text_template(args.directory,args.output)
    else:
        from .operative_review import agreement
        rows=read_jsonl(args.reviews,required=True);result=agreement(args.directory,rows)
        with (Path(args.directory)/'operative-text-reviews.jsonl').open('x') as f:f.write(''.join(json.dumps(r)+'\n' for r in rows))
        atomic_json(Path(args.directory)/'operative-text-agreement.json',result)
    if action in {'run','score','import'}:result={k:result[k] for k in ('claim_status','coverage','summary','evidence_gates')}
    print(json.dumps(result,indent=2,allow_nan=False))
