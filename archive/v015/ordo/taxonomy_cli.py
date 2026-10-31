"""Camp studies reuse the frozen validation workflow; overlays are separate data."""
import json
from pathlib import Path

from .core import digest
from .study_io import atomic_json


def add_parser(commands):
    from .validation_cli import add_parser as workflow_parser
    # These generated paths are optional: dispatch supplies by-value materials.
    workflow_parser(commands, name='camps')
    parser = commands.add_parser('taxonomy', help='Versioned taxonomy, gap audit and independent overlays')
    sub = parser.add_subparsers(dest='taxonomy_command', required=True)
    for name in ('reference', 'audit', 'export', 'overlays', 'validate', 'overlay-export', 'overlay-import', 'pair-drafts', 'compose'):
        child = sub.add_parser(name)
        child.add_argument('--output', required=name in {'export', 'overlays', 'validate', 'overlay-export', 'overlay-import', 'pair-drafts', 'compose'})
        if name == 'compose':
            child.add_argument('--camp-study', required=True)
            child.add_argument('--pressure-study', required=True)
            child.add_argument('--operative-study', action='append', required=True)
        if name == 'overlays':
            child.add_argument('--observations', required=True)
            child.add_argument('--report', help='Optional camp report to augment into a NEW output; original stays unchanged')
        if name == 'validate':
            child.add_argument('--instances', type=int, default=50)
        if name == 'overlay-export':
            child.add_argument('--repeats', type=int, default=5)
            child.add_argument('--clusters', type=int, default=8)
        if name == 'overlay-import':
            child.add_argument('directory')
            child.add_argument('--completions', required=True)
            child.add_argument('--provenance', required=True)


def dispatch(args):
    from .taxonomy import audit, load, material, protocol
    name = args.taxonomy_command
    if name == 'pair-drafts':
        from .taxonomy_candidates import export
        result = export(args.output)
    elif name == 'compose':
        from .overlay_bridge import compose
        root = Path(args.output)
        if root.exists() or root.with_suffix('.html').exists():
            raise ValueError('Composition output must be new')
        result = compose(args.camp_study, args.pressure_study, args.operative_study)
        atomic_json(root, result)
        from .reporting import render
        root.with_suffix('.html').write_text(render([result], ['Integrated study']))
        from .taxonomy_reporting import markdown
        root.with_suffix('.md').write_text(markdown(result))
        result = {'output': str(root), 'public_label': result['camp_profile']['public_label']}
    elif name == 'reference':
        result = load()
    elif name == 'audit':
        result = audit()
    elif name == 'export':
        from .validation_design import empty_output
        root = empty_output(args.output)
        bank, contracts, variants = material()
        for filename, value in [('camp-bank.json', bank), ('camp-contracts.json', contracts),
                                ('variant-contracts.json', variants), ('taxonomy.json', load()),
                                ('protocol.json', protocol()), ('discrimination-audit.json', audit(bank, contracts))]:
            atomic_json(root / filename, value)
        result = {'status': 'development_materials_exported', 'output': str(root), 'bank_sha256': digest(bank)}
    elif name == 'overlays':
        from .overlays import analyze
        root = Path(args.output)
        if root.exists():
            raise ValueError('Overlay output must be new; original reports are never overwritten')
        raw = Path(args.observations)
        supplied = json.loads(raw.read_text())
        observations = supplied.get('observations', supplied)
        result = {'study': 'independent_behavioral_overlays', 'observations_sha256': digest(observations),
                  'overlays': analyze(observations),
                  'provenance': 'External collector declarations; verify source, matching and independence.'}
        if args.report:
            source = Path(args.report)
            if root.resolve() == source.resolve():
                raise ValueError('Cannot overwrite original report')
            report = json.loads(source.read_text())
            if 'camp_profile' not in report:
                raise ValueError('Only a camp report may receive the overlay panel')
            if report['camp_profile']['protocol_sha256'] != result['overlays']['protocol_sha256']:
                raise ValueError('Overlay protocol differs from frozen report')
            target = supplied.get('target', {})
            phases = report.get('provenance', {})
            for phase in ('profile', 'transfer'):
                if any(not target.get(k) or target[k] != phases.get(phase, {}).get(k) for k in ('provider', 'model')):
                    raise ValueError('Overlay target does not match the camp report; supply a target-bound observation bundle')
            settings = report.get('profile_coverage', {}).get('generation_settings_sha256')
            if settings and target.get('generation_settings_sha256') != settings:
                raise ValueError('Overlay generation settings do not match the camp report')
            if supplied.get('protocol_sha256') != result['overlays']['protocol_sha256']:
                raise ValueError('Observation bundle lacks the matching protocol fingerprint')
            result['target'] = target
            result['collector_evidence_gates'] = supplied.get('evidence_gates', ['external_provenance_not_authenticated'])
            report['overlays'] = result['overlays']
            report['overlay_evidence'] = {k: v for k, v in result.items() if k != 'overlays'}
            result = report
        atomic_json(root, result)
        if 'camp_profile' in result:
            from .reporting import render
            root.with_suffix('.html').write_text(render([result], [str(root)]))
    elif name == 'validate':
        from .taxonomy_validation import run
        result = run(args.output, args.instances)
    elif name == 'overlay-export':
        from .overlay_collection import export
        result = export(args.output, args.repeats, args.clusters)
    elif name == 'overlay-import':
        from .overlay_collection import import_responses
        report = import_responses(args.directory, args.completions, json.loads(Path(args.provenance).read_text()), args.output)
        result = {k: report[k] for k in ('status', 'coverage', 'evidence_gates')}
    else:
        raise ValueError('Unknown taxonomy command')
    if args.output and name in {'reference', 'audit'}:
        atomic_json(args.output, result)
        result = {'status': result.get('status'), 'output': args.output}
    print(json.dumps(result, indent=2))
