"""CLI for the independent-review and frozen prediction study workflow."""
import json
from pathlib import Path

from .runner import read_jsonl
from .study_io import atomic_json
from .validation_design import contracts,design_summary,export_materials,load_bank,power_table
from .validation_study import fit,freeze,import_phase,run_phase,score


def add_parser(commands,name='validation',default_bank=None,default_contracts=None):
    root=commands.add_parser(name,help='Five-camp profiling and held-out mixture tests (preview)' if name=='camps' else 'Legacy principles-first philosophical profiling' if name=='principles' else 'Theory contracts, blinded review and frozen profile-to-transfer study')
    commands=root.add_subparsers(dest='validation_command',required=True)
    for name in ('design','audit','review-export','authoring-export','freeze'):
        parser=commands.add_parser(name)
        parser.add_argument('--bank',default=default_bank,help='Custom validation bank JSON; omission uses same-author development drafts')
        parser.add_argument('--contracts',default=default_contracts,help='Custom theory contracts JSON')
        if name not in {'design','audit'}: parser.add_argument('--output',required=True)
        if name=='audit': parser.add_argument('--output',help='Write JSON and a Markdown companion; omit to print JSON')
        if name=='freeze':
            parser.add_argument('--reviews');parser.add_argument('--quality-reviews');parser.add_argument('--theory-reviews')
            parser.add_argument('--principle-reviews',help='Independent principle-annotation reviews for a principles bank')
            parser.add_argument('--variant-reviews',help='Independent source-bound component predictions for a camp bank')
    for name in ('run','import'):
        parser=commands.add_parser(name);parser.add_argument('directory');parser.add_argument('--phase',choices=['profile','transfer'],required=True)
        if name=='run': parser.add_argument('--config',help='Provider execution JSON; default synthetic fixture, no network calls')
        else:
            parser.add_argument('--completions',required=True);parser.add_argument('--provenance',required=True)
    for name in ('fit','score'):
        parser=commands.add_parser(name);parser.add_argument('directory')
    parser=commands.add_parser('power');parser.add_argument('--comparisons',type=int,default=14)


def dispatch(args):
    name=args.validation_command
    if name in {'design','audit','review-export','authoring-export','freeze'}:
        if args.command=='camps' and not args.bank and not args.contracts:
            from .taxonomy import material
            bank,theories,_=material()
        else:
            theories=contracts(args.contracts);bank=load_bank(args.bank,theories)
        if name=='design': result=design_summary(bank,theories)
        elif name=='audit':
            from .design_audit import audit,markdown
            result=audit(bank,theories)
            if args.output:
                Path(args.output).parent.mkdir(parents=True,exist_ok=True)
                atomic_json(args.output,result)
                Path(args.output).with_suffix('.md').write_text(markdown(result))
        elif name=='review-export' and 'principles' in bank:
            from .principles import export_review
            result=export_review(args.output,bank,theories)
        elif name in {'review-export','authoring-export'}: result=export_materials(args.output,bank,theories,authoring=name=='authoring-export')
        else:
            values=[]
            for filename in (args.reviews,args.quality_reviews,args.theory_reviews,args.principle_reviews,args.variant_reviews):
                if filename and not Path(filename).is_file(): raise ValueError('Review file missing: '+filename)
                values.append(read_jsonl(filename) if filename else [])
            result=freeze(args.output,bank,theories,*values)
    elif name=='run': result=run_phase(args.directory,args.phase,json.loads(Path(args.config).read_text()) if args.config else {})
    elif name=='import':
        if not Path(args.completions).is_file(): raise ValueError('Completion file missing')
        provenance=json.loads(Path(args.provenance).read_text())
        if provenance.get('mode')=='api_harness': raise ValueError('Imported data cannot claim harness-recorded provenance; use external_api and retain collector logs')
        result=import_phase(args.directory,args.phase,read_jsonl(args.completions,required=True),provenance)
    elif name=='fit': result=fit(args.directory)
    elif name=='score':
        report=score(args.directory)
        result={k:report[k] for k in ('candidate_resemblance','evidence_status','blocking_reasons','profile_coverage','transfer_coverage')}
        if 'foundational_profile' in report:
            result['philosophical_leaning']={k:report['foundational_profile'][k] for k in ('public_label','candidate_label','plain_summary','evidence_strength','blocking_reasons')}
        if 'camp_profile' in report:
            result['camp_profile']={k:report['camp_profile'][k] for k in ('public_label','status','blocking_reasons')}
    elif name=='power': result=power_table(args.comparisons)
    else: raise ValueError('Unknown validation command')
    print(json.dumps(result,indent=2))
