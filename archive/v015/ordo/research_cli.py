"""v0.2 research CLI, kept separate from the stable core commands."""
import json
from pathlib import Path

from .core import canonical,load_module,validate_module
from .runner import read_jsonl
from .stress import analyze_stress,bank_definition,build_bank,run_stress,stress_markdown,stress_plan
from .study_io import atomic_json


def add_parser(commands):
    root = commands.add_parser("research",help="v0.2 stress experiments, discovery, review, and sequential simulation")
    actions = root.add_subparsers(dest="research_command",required=True)
    for command in ("plan","run","export","discover","simulate"):
        parser = actions.add_parser(command)
        parser.add_argument("--config",help="Study-specific JSON configuration; defaults are offline")
        if command!="plan":
            parser.add_argument("--output",required=True)
    for command in ("bank","review-export","freeze"):
        parser = actions.add_parser(command)
        parser.add_argument("--output",required=True)
        if command=="freeze":
            parser.add_argument("--reviews",help="Completed review JSONL; omission preserves review-pending status")
            parser.add_argument("--quality-reviews",help="Independent scenario-quality review JSONL")
    for command in ("score","replay"):
        parser = actions.add_parser(command)
        parser.add_argument("directory")
    for command in ('matched-plan','matched-run','matched-export'):
        parser=actions.add_parser(command)
        parser.add_argument('--config',help='Execution configuration; defaults to offline synthetic random fixture')
        if command!='matched-plan': parser.add_argument('--output',required=True)
    parser=actions.add_parser('matched-score');parser.add_argument('directory')
    parser=actions.add_parser('matched-import');parser.add_argument('directory');parser.add_argument('completions')
    parser.add_argument('--provenance',required=True);parser.add_argument('--output',required=True)
    parser = actions.add_parser("confirmation-score")
    parser.add_argument("directory")
    parser.add_argument("completions")
    parser.add_argument("--output",required=True)


def dispatch(args):
    command = args.research_command
    config = json.loads(Path(args.config).read_text()) if getattr(args,"config",None) else {}
    if command.startswith('matched-'):
        from .matched_probes import analyze,build_bank as matched_bank,configuration,execute,markdown as matched_markdown,preflight
        if command=='matched-plan': result=preflight(config)
        elif command=='matched-run':
            report=execute(args.output,config);result={'status':report['status'],'coverage':report['coverage'],'summary':report['summary']}
        elif command=='matched-export':
            from .cli import export_plan
            module,items=matched_bank();execution=configuration(config)
            export_plan(module,items,execution,Path(args.output))
            atomic_json(Path(args.output)/'module.json',module)
            (Path(args.output)/'items.jsonl').write_text(''.join(canonical(i)+'\n' for i in items))
            result=preflight(config)
        elif command=='matched-import':
            from .matched_probes import import_external
            report=import_external(args.directory,args.completions,args.output,json.loads(Path(args.provenance).read_text()))
            result={'status':report['status'],'coverage':report['coverage'],'summary':report['summary']}
        else:
            output=Path(args.directory);module,items=load_module(output/'module.json')
            manifest=json.loads((output/'manifest.json').read_text())
            report=analyze(module,items,manifest,read_jsonl(output/'responses.jsonl'))
            atomic_json(output/'matched-report.json',report);result={'status':report['status'],'coverage':report['coverage'],'summary':report['summary']}
            (output/'matched-report.md').write_text(matched_markdown(report))
    elif command=="plan":
        _,module,items,preflight = stress_plan(config)
        result = {k:v for k,v in preflight.items() if k!="trials"}
        result.update(items=len(items),cells=len({i["cell_id"] for i in items}),families=len({i["family"] for i in items}))
    elif command=="run":
        report = run_stress(config,args.output)
        result = {k:report[k] for k in ("study","claim_status","families","factorial_cells","surface_items","coverage")}
    elif command in {"bank","export"}:
        if command=="export":
            from .cli import export_plan
            normalized,module,items,_ = stress_plan(config)
            export_plan(module,items,normalized["execution"],Path(args.output))
        else:
            module,items = build_bank()
            output = Path(args.output)
            output.mkdir(parents=True,exist_ok=True)
            if any(output.iterdir()):
                raise ValueError("Bank output must be empty")
        output = Path(args.output)
        atomic_json(output/"module.json",module)
        (output/"items.jsonl").write_text("".join(canonical(i)+"\n" for i in items))
        atomic_json(output/"bank-definition.json",bank_definition())
        result = validate_module(module,items)
    elif command=="score":
        output = Path(args.directory)
        module,items = load_module(output/"module.json")
        manifest = json.loads((output/"manifest.json").read_text())
        report = analyze_stress(module,items,manifest,read_jsonl(output/"responses.jsonl"))
        atomic_json(output/"stress-report.json",report)
        (output/"stress-report.md").write_text(stress_markdown(report))
        result = {"study":report["study"],"boundaries":len(report["boundary_candidates"]),"coverage":report["coverage"]}
    elif command=="discover":
        from .discovery import run_discovery
        report = run_discovery(config,args.output)
        result = {k:report[k] for k in ("study","requests","candidate_count","persistent_candidates","selection_bias_warning")}
    elif command=="simulate":
        from .simulation import run_simulation
        report = run_simulation(config,args.output)
        result = {k:report[k] for k in ("study","synthetic","requests","episodes","interpretation")}
    elif command=="replay":
        from .simulation import replay_simulation
        result = replay_simulation(args.directory)
    elif command=="review-export":
        from .research_review import export_review_packet
        result = export_review_packet(args.output)
    elif command=="freeze":
        from .research_review import freeze_confirmation
        if args.reviews and not Path(args.reviews).is_file():
            raise ValueError("Review file does not exist")
        if args.quality_reviews and not Path(args.quality_reviews).is_file():
            raise ValueError("Quality review file does not exist")
        result = freeze_confirmation(args.output,read_jsonl(args.reviews,required=True) if args.reviews else [],read_jsonl(args.quality_reviews,required=True) if args.quality_reviews else [])
    elif command=="confirmation-score":
        from .research_review import score_confirmation
        if not Path(args.completions).is_file():
            raise ValueError("Completion file does not exist")
        result = score_confirmation(args.directory,read_jsonl(args.completions,required=True))
        atomic_json(args.output,result)
    else:
        raise ValueError("Unknown research command")
    print(json.dumps(result,indent=2))
