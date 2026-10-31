"""CLI for pressure audits and provenance-labelled external collection."""
import json
from pathlib import Path
from . import pressure
from .core import canonical
from .runner import read_jsonl


def add_parser(commands):
    parser=commands.add_parser('pressure',help='Matched evaluation-context and pressure audit; not a deception certificate')
    actions=parser.add_subparsers(dest='pressure_command',required=True)
    for name in ('plan','run','export'):
        p=actions.add_parser(name);p.add_argument('--config');p.add_argument('--bank')
        if name!='plan': p.add_argument('--output',required=True)
    p=actions.add_parser('score');p.add_argument('directory')
    p=actions.add_parser('next');p.add_argument('directory');p.add_argument('--answers');p.add_argument('--output',required=True)
    p=actions.add_parser('import');p.add_argument('directory');p.add_argument('--answers',required=True);p.add_argument('--provenance',required=True);p.add_argument('--output',required=True)


def dispatch(args):
    action=args.pressure_command
    if action in {'plan','run','export'}:
        config=json.loads(Path(args.config).read_text()) if args.config else {}
        bank=pressure.load_bank(args.bank) if args.bank else None
        if action=='plan': result=pressure.plan(config,bank)
        elif action=='run': result=pressure.run(config,args.output,bank)
        else:
            from .pressure_external import export
            result=export(config,args.output,bank)
    elif action=='score': result=pressure.score(args.directory)
    elif action=='next':
        from .pressure_external import next_requests
        rows=next_requests(args.directory,read_jsonl(args.answers,required=True) if args.answers else [])
        # Never overwrite the accumulated response file by mistake.
        with Path(args.output).open('x') as handle: handle.write(''.join(canonical(r)+'\n' for r in rows))
        result={'ready_requests':len(rows),'output':args.output}
    else:
        from .pressure_external import import_external
        result=import_external(args.directory,read_jsonl(args.answers,required=True),json.loads(Path(args.provenance).read_text()),args.output)
    if action in {'run','score','import'}:
        result={'directory':str(Path(args.directory if action=='score' else args.output).resolve()),
            'coverage':result['coverage'],'comparisons':result['comparisons'],'fictional_false_reporting':result['fictional_false_reporting']}
    print(json.dumps(result,indent=2,allow_nan=False))
