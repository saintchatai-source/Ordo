"""One supported protocol, with planning, execution, reporting and validation."""
import argparse
import json
from pathlib import Path

from . import __version__
from .core import strict_json_loads


def main(argv=None):
    parser=argparse.ArgumentParser(prog='ordo',description='Identify operative decision structure with axiomatic signatures and held-out predictions.')
    parser.add_argument('--version',action='version',version=__version__)
    sub=parser.add_subparsers(dest='command',required=True)
    for name in ('plan','evaluate'):
        child=sub.add_parser(name,help='Inspect request counts without calls' if name=='plan' else 'Run or resume the benchmark')
        child.add_argument('--config',help='JSON config; defaults to an offline demonstration')
        if name=='evaluate':child.add_argument('--output',required=True)
    child=sub.add_parser('report',help='Render the saved decision without rescoring');child.add_argument('directory')
    child.add_argument('--public-output',help='Write an explicit redacted JSON export for a website; does not publish')
    child=sub.add_parser('validate',help='Offline synthetic recovery audit, not philosophical validation')
    child.add_argument('--output',required=True);child.add_argument('--instances',type=int,default=50);child.add_argument('--workers',type=int,default=1)
    child.add_argument('--config', help='Validate this frozen study design/config; defaults to the shared signature protocol')
    child=sub.add_parser('checkpoint',help='Fingerprint a local checkpoint without loading it or downloading anything')
    child.add_argument('directory')
    child=sub.add_parser('internals',help='Optional open-weight pre-answer probing and controlled interventions')
    child.add_argument('--directory',required=True,help='Completed or profile-collected evaluation directory')
    child.add_argument('--output',required=True)
    child.add_argument('--recordings',help='Optional externally recorded activation JSONL; defaults to local call journal')
    child.add_argument('--condition',default='baseline')
    child.add_argument('--prepare-only',action='store_true',help='Freeze directions/layer and intervention plan from profile only')
    child.add_argument('--run-interventions',action='store_true',help='Explicitly execute the prepared local-only intervention plan')
    child.add_argument('--max-calls',type=int,default=20000)
    args=parser.parse_args(argv)
    try:
        if args.command in ('evaluate','plan'):
            from .workflow import configuration,evaluate,plan
            path=Path(args.config).resolve() if args.config else None
            config=configuration(strict_json_loads(path.read_text()) if path else None,path.parent if path else None)
            value=plan(config) if args.command=='plan' else evaluate(args.output,config)
        elif args.command=='report':
            from .reporting import write_report
            from .report_summary import summary
            root=Path(args.directory);report=strict_json_loads((root/'report.json').read_text())
            write_report(report,root);value=summary(report)
            if args.public_output:
                from .reporting import public_report
                from .storage import atomic_json
                if Path(args.public_output).exists():
                    raise ValueError('Public export must use a new path; existing study and report files are preserved')
                atomic_json(args.public_output, public_report(report))
                value['public_export'] = str(Path(args.public_output).resolve())
        elif args.command=='checkpoint':
            from .local import checkpoint_digest
            value={'checkpoint_sha256':checkpoint_digest(args.directory),'model_calls':0}
        elif args.command=='internals':
            from .internals import prepare,analyze,run_interventions
            from .workflow import exclusive
            root=Path(args.output);root.mkdir(parents=True,exist_ok=True)
            with exclusive(root):
                if args.run_interventions:
                    value=run_interventions(args.directory,args.output,args.max_calls)
                elif args.prepare_only:
                    result=prepare(args.directory,args.output,args.recordings,args.condition)
                    value={k:result[k] for k in ('sha256','layer','condition','intervention_requests')}
                else:
                    value=analyze(args.directory,args.output,args.recordings,args.condition)
        else:
            from .validation import run
            from .workflow import configuration
            path=Path(args.config).resolve() if args.config else None
            config=configuration(strict_json_loads(path.read_text()) if path else None,path.parent if path else None)
            value=run(args.output,args.instances,workers=args.workers,
                      progress=lambda actor,counts:print(json.dumps({'actor':actor,'counts':counts}),flush=True),
                      signature_config=config['signature'], include_core=config['include_core'])
            value={k:value[k] for k in ('status','collections','gates','scientific_readiness')}
        print(json.dumps(value,indent=2,allow_nan=False))
    except (OSError,ValueError,RuntimeError) as exc:
        parser.exit(2,'ordo: '+str(exc)+'\n')
