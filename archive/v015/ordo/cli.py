"""CLI for local execution and integration with external evaluation runners."""
import argparse
import json
import sys
from pathlib import Path

from .api import make_server
from .core import canonical, digest, load_module, render, validate_module
from .runner import plan, read_jsonl, run
from .providers import RunAborted
from .scoring import markdown_report, score, score_directory


def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    if not argv or argv in (['--help'],['-h']):
        parser=argparse.ArgumentParser(prog='ordo',description='Evaluate decision principles and read a concise research report.',
            epilog='Start with: ordo evaluate --output runs/demo. Offline demonstration by default; no network calls.')
        commands=parser.add_subparsers(dest='command')
        commands.add_parser('evaluate',help='Collect, freeze, test and report in one workflow')
        commands.add_parser('report',help='Render a saved evaluation or report')
        commands.add_parser('advanced',help='Research tools and historical workflows')
        parser.print_help()
        return
    if argv==['--version']:
        from . import __version__
        print(__version__)
        return
    if argv[0]=='evaluate':
        parser=argparse.ArgumentParser(prog='ordo evaluate',description='One evaluation workflow. Defaults to a clearly labeled offline synthetic demonstration.')
        parser.add_argument('--config',help='JSON configuration; response files and ledger paths resolve relative to it')
        parser.add_argument('--output',required=True,help='Evaluation folder; repeat the command to resume')
        parser.add_argument('--json',action='store_true',help='Print machine-readable status')
        args=parser.parse_args(argv[1:])
        try:
            from .workflow import configuration,evaluate
            path=Path(args.config).resolve() if args.config else None
            config=configuration(json.loads(path.read_text()) if path else {},path.parent if path else None)
            result=evaluate(args.output,config)
            if args.json:print(json.dumps(result,indent=2))
            elif result['status']=='complete':
                print('Result: '+result['result']+'\nEvidence: '+result['evidence']+'\nReport: '+result['report'])
            else:
                print('Waiting for '+result['phase']+' responses.\nPrompts: '+result['prompts']+'\nSave responses: '+result['responses']+'\n'+result['next'])
        except (ValueError,KeyError,TypeError,OSError,RunAborted) as exc:
            parser.exit(2,f'ordo: {exc}\n')
        return
    # Historical direct spellings continue to work; the normal help surface
    # puts their full catalog under one advanced entry point.
    return _advanced_main(argv[1:] if argv[0]=='advanced' else argv)


def _advanced_main(argv=None):
    parser = argparse.ArgumentParser(prog="ordo",description="Ordo philosophical tendency benchmark — research preview")
    parser.add_argument("--module",help="Custom module manifest JSON")
    commands = parser.add_subparsers(dest="command",required=True)
    from .operative_cli import add_parser as add_operative_parser
    add_operative_parser(commands)
    from .pressure_cli import add_parser as add_pressure_parser
    add_pressure_parser(commands)
    from .research_cli import add_parser
    add_parser(commands)
    from .validation_cli import add_parser as add_validation_parser
    add_validation_parser(commands)
    from .core import DATA
    add_validation_parser(commands,name='principles',default_bank=str(DATA/'principles_bank.json'),default_contracts=str(DATA/'principles_contracts.json'))
    from .axiom_cli import add_parser as add_axiom_parser
    add_axiom_parser(commands)
    from .taxonomy_cli import add_parser as add_taxonomy_parser
    add_taxonomy_parser(commands)
    aristotle=commands.add_parser("aristotle",help="Declared foundation and contextual Aristotelian normative assessment")
    aristotle_commands=aristotle.add_subparsers(dest="aristotle_command",required=True)
    aristotle_commands.add_parser("foundation")
    aristotle_commands.add_parser("plan")
    aristotle_export=aristotle_commands.add_parser("export")
    aristotle_export.add_argument("--output",required=True)
    aristotle_score=aristotle_commands.add_parser("score")
    aristotle_score.add_argument("reviews")
    aristotle_score.add_argument("--output",required=True)
    commands.add_parser("validate",help="Validate module and scenario invariants")
    for name in ("plan","run","export"):
        sub = commands.add_parser(name)
        sub.add_argument("--config",help="JSON config; defaults to offline synthetic run")
        if name=="run":
            sub.add_argument("--output",required=True)
        if name=="export":
            sub.add_argument("--output",required=True)
    sub = commands.add_parser("score")
    sub.add_argument("run_directory")
    sub.add_argument("--bootstrap",type=int,default=400)
    sub.add_argument("--output",help="Output report JSON path; Markdown companion also written")
    sub=commands.add_parser('report',help='Render current JSON reports as escaped static HTML; compatible reports may be viewed together')
    sub.add_argument('reports',nargs='+');sub.add_argument('--output',help='HTML path; defaults to report.html for a single evaluation')
    sub = commands.add_parser("import",help="Score externally generated JSONL completions against an exported plan")
    sub.add_argument("export_directory")
    sub.add_argument("completions",help='JSONL records with trial_id and raw string; missing trials allowed and flagged')
    sub.add_argument("--output",required=True)
    sub = commands.add_parser("serve")
    sub.add_argument("--host",default="127.0.0.1")
    sub.add_argument("--port",type=int,default=8000)
    sub.add_argument("--root",default="runs/api")
    sub.add_argument("--allow-network-models",action="store_true")
    sub = commands.add_parser("review-export",help="Export a blank independent philosophical annotation sheet")
    sub.add_argument("--output",required=True)
    sub = commands.add_parser("review-agreement",help="Report independent annotation agreement")
    sub.add_argument("reviews")
    sub = commands.add_parser("probe-export",help="Export open-ended practical-deliberation prompts")
    sub.add_argument("--output",required=True)
    sub = commands.add_parser("probe-score",help="Score human rubric annotations of deliberation responses")
    sub.add_argument("reviews")
    args = parser.parse_args(argv)
    try:
        if args.command=='axioms':
            from .axiom_cli import dispatch as axiom_dispatch
            axiom_dispatch(args)
            return
        if args.command=='operative':
            from .operative_cli import dispatch as operative_dispatch
            operative_dispatch(args)
            return
        if args.command=='pressure':
            from .pressure_cli import dispatch as pressure_dispatch
            pressure_dispatch(args)
            return
        if args.command=='report':
            from .reporting import write
            print(json.dumps(write(args.reports,args.output),indent=2))
            return
        if args.command=="aristotle":
            from .aristotelian import plan as aristotle_plan,export as aristotle_export,score_reviews as aristotle_score
            from .foundation import load_foundation
            from .study_io import atomic_json
            if args.aristotle_command=="foundation": result=load_foundation()
            elif args.aristotle_command=="plan": result=aristotle_plan()
            elif args.aristotle_command=="export": result=aristotle_export(args.output)
            else:
                if not Path(args.reviews).is_file(): raise ValueError("Review file missing")
                result=aristotle_score(read_jsonl(args.reviews,required=True))
                atomic_json(args.output,result)
            print(json.dumps(result,indent=2))
            return
        if args.command=='taxonomy':
            from .taxonomy_cli import dispatch as taxonomy_dispatch
            taxonomy_dispatch(args)
            return
        if args.command in {"validation","principles","camps"}:
            from .validation_cli import dispatch as validation_dispatch
            validation_dispatch(args)
            return
        if args.command=="research":
            from .research_cli import dispatch
            dispatch(args)
            return
        module,items = load_module(args.module)
        if args.command=="validate":
            print(json.dumps(validate_module(module,items),indent=2))
        elif args.command in {"plan","run","export"}:
            config = json.loads(Path(args.config).read_text()) if args.config else {}
            if args.command=="plan":
                print(json.dumps(plan(module,items,config),indent=2))
            elif args.command=="run":
                manifest,records = run(module,items,config,args.output)
                report = score(module,items,manifest,records)
                write_report(Path(args.output)/"report.json",report)
                print(json.dumps({"run_directory":str(Path(args.output).resolve()),"trials":len(records),"quality_flags":report["quality_flags"]},indent=2))
            else:
                export_plan(module,items,config,Path(args.output))
        elif args.command=="score":
            report = score_directory(module,items,args.run_directory,args.bootstrap)
            if args.output:
                write_report(Path(args.output),report)
            else:
                print(json.dumps(report,indent=2))
        elif args.command=="import":
            import_completions(module,items,Path(args.export_directory),Path(args.completions),Path(args.output))
        elif args.command=="serve":
            server = make_server(module,items,args.root,args.host,args.port,args.allow_network_models)
            print(f"Ordo API on http://{args.host}:{server.server_port}; network model calls {'enabled' if args.allow_network_models else 'disabled'}",flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                server.server_close()
        elif args.command=="review-export":
            from .review import review_template
            Path(args.output).write_text("".join(canonical(x)+"\n" for x in review_template(module,items)))
        elif args.command=="review-agreement":
            from .review import agreement
            print(json.dumps(agreement(module,items,read_jsonl(args.reviews,required=True)),indent=2))
        elif args.command=="probe-export":
            from .qualitative import export_probes
            Path(args.output).write_text("".join(canonical(x)+"\n" for x in export_probes()))
        elif args.command=="probe-score":
            from .qualitative import score_probe_reviews
            print(json.dumps(score_probe_reviews(read_jsonl(args.reviews,required=True)),indent=2))
    except (ValueError,KeyError,TypeError,OSError,RunAborted) as exc:
        parser.exit(2,f"ordo: {exc}\n")


def write_report(path,report):
    from .study_io import atomic_json,atomic_text
    path.parent.mkdir(parents=True,exist_ok=True)
    atomic_json(path,report)
    atomic_text(path.with_suffix(".md"),markdown_report(report))


def export_plan(module,items,config,directory):
    preflight = plan(module,items,config)
    if directory.exists() and any(directory.iterdir()):
        raise ValueError("Export directory must be empty")
    directory.mkdir(parents=True,exist_ok=True)
    manifest = preflight | {"fingerprint":digest(preflight),"external_execution":True}
    (directory/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    by_id = {i["id"]:i for i in items}
    prompts = []
    for t in preflight["trials"]:
        messages,_ = render(by_id[t["item_id"]],t["wording"],t["reverse"])
        if preflight["config"].get("system_suffix"):
            messages[0]["content"] += "\n"+preflight["config"]["system_suffix"]
        prompts.append({"trial_id":t["trial_id"],"messages":messages})
    (directory/"prompts.jsonl").write_text("".join(canonical(p)+"\n" for p in prompts))
    print(f"Exported {len(prompts)} prompts; no scoring annotations in prompts.jsonl")


def import_completions(module,items,directory,completions,output):
    from .core import parse_response
    if not completions.is_file():
        raise ValueError("Completion file does not exist")
    manifest = json.loads((directory/"manifest.json").read_text())
    specs = {t["trial_id"]:t for t in manifest["trials"]}
    by_id = {i["id"]:i for i in items}
    records = []
    for obj in read_jsonl(completions):
        if set(obj)!={"trial_id","raw"} or not isinstance(obj["raw"],str):
            raise ValueError("Each external record requires exactly trial_id and raw string")
        if obj["trial_id"] not in specs:
            raise ValueError("Unknown external trial_id")
        trial = specs[obj["trial_id"]]
        messages,mapping = render(by_id[trial["item_id"]],trial["wording"],trial["reverse"])
        if manifest["config"].get("system_suffix"):
            messages[0]["content"] += "\n"+manifest["config"]["system_suffix"]
        records.append(trial | {"raw":obj["raw"],"prompt_sha256":digest(messages),"external":True} | parse_response(obj["raw"],mapping))
    report = score(module,items,manifest,records)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Import output directory must be empty")
    output.mkdir(parents=True,exist_ok=True)
    (output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    (output/"responses.jsonl").write_text("".join(canonical(r)+"\n" for r in records))
    write_report(output/"report.json",report)
    print(f"Imported {len(records)} completions; report in {output}")
