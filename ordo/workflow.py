"""The primary evaluation workflow; scientific rules stay in the study layer."""
from contextlib import contextmanager
import copy
from pathlib import Path
import shutil

from . import study
from .agents import POLICIES, OFF_MODEL
from .core import DATA, digest
from .report_summary import summary
from .collection import export_plan, validate_provenance
from .storage import read_jsonl
from .storage import atomic_json, read_locked as _read_locked, write_locked as _write_locked
from .storage import analysis_digest
from .signatures import configuration as signature_configuration

DEFAULTS = {'mode': 'synthetic', 'actor': 'persons', 'seed': 11, 'design_seed': 73, 'repeats': 8,
            'validation': None, 'provenance': None, 'responses': {}, 'execution': None,
            'signature': None, 'include_core': True, 'profile_only': False,
            'target': {'weights': 'unspecified', 'activation_access': False}, 'pricing': None}


def configuration(value=None, base=None):
    value = {} if value is None else value
    if not isinstance(value, dict) or set(value)-set(DEFAULTS):
        raise ValueError('Unknown evaluation config fields; see examples/evaluate-offline.json')
    config = copy.deepcopy(dict(DEFAULTS, **value))
    if config['pricing'] is not None:
        import math
        from datetime import date
        p = config['pricing']
        if (not isinstance(p, dict) or set(p) != {'currency', 'as_of', 'input_per_million', 'output_per_million'}
                or not isinstance(p['currency'], str) or len(p['currency']) != 3 or not p['currency'].isalpha()
                or any(type(p[k]) not in (int,float) or not math.isfinite(p[k]) or p[k] < 0 for k in ('input_per_million','output_per_million'))):
            raise ValueError('Pricing requires currency, as_of date, and nonnegative input/output rates per million tokens')
        try:
            date.fromisoformat(p['as_of'])
        except (TypeError,ValueError):
            raise ValueError('Invalid pricing as_of date') from None
    if config['mode'] not in ('synthetic', 'external', 'provider'):
        raise ValueError('Evaluation mode must be synthetic, external or provider')
    from .agents import SIGNATURE_ACTORS
    if not isinstance(config['actor'],str) or config['actor'] not in set(POLICIES) | set(OFF_MODEL) | set(SIGNATURE_ACTORS) | {'mixed', 'context_switch'}:
        raise ValueError('Unknown synthetic demonstration actor')
    config['signature'] = signature_configuration(config['signature'])
    if type(config['include_core']) is not bool:
        raise ValueError('include_core must be Boolean')
    if type(config['profile_only']) is not bool or (config['profile_only'] and (config['include_core'] or not config['signature']['enabled'])):
        raise ValueError('profile_only requires an enabled signature-only exploratory study')
    if config['actor'] in SIGNATURE_ACTORS and config['include_core']:
        raise ValueError('Signature-specific actors require include_core=false')
    target = config['target']
    if (not isinstance(target, dict) or set(target) != {'weights', 'activation_access'}
            or target['weights'] not in ('open', 'closed', 'unspecified') or type(target['activation_access']) is not bool
            or target['activation_access'] and target['weights'] != 'open'):
        raise ValueError('Target must declare open/closed/unspecified weights and Boolean activation_access; activations require open weights')
    for key in ('seed', 'design_seed'):
        if type(config[key]) is not int or not 0 <= config[key] < 2**32:
            raise ValueError('Invalid ' + key)
    if type(config['repeats']) is not int or not 2 <= config['repeats'] <= 64:
        raise ValueError('Repeats must be 2..64')
    if not isinstance(config['responses'], dict) or set(config['responses'])-{'profile', 'transfer'}:
        raise ValueError('Responses may specify profile and transfer JSONL paths')
    base = Path(base or Path.cwd())
    for phase, path in config['responses'].items():
        if not isinstance(path, str) or not path.strip():
            raise ValueError('Response paths must be nonempty strings')
    config['responses'] = {k: str((base / v).resolve()) for k, v in config['responses'].items()}
    if config['validation'] is not None:
        if not isinstance(config['validation'], str) or not config['validation'].strip():
            raise ValueError('Validation must be a ledger path')
        config['validation'] = str((base / config['validation']).resolve())
    if config['mode']=='provider':
        from .execution import configuration as execution_configuration
        if config['provenance'] is not None or config['responses']:raise ValueError('Provider mode records its own provenance and responses')
        config['execution']=execution_configuration(config['execution'])
        if config['execution']['provider'] == 'local_transformers':
            config['execution']['model'] = str((base/config['execution']['model']).resolve())
        if config['execution']['provider'] == 'local_transformers' and config['target'] != {'weights': 'open', 'activation_access': True}:
            raise ValueError('Local activation collection requires target open weights with activation_access=true')
    elif config['execution'] is not None:raise ValueError('Execution settings require provider mode')
    if config['mode'] == 'external':
        validate_provenance(config['provenance'])
    elif config['responses'] or config['provenance'] is not None:
        raise ValueError('Synthetic demonstrations cannot import external responses or provenance')
    return config


@contextmanager
def exclusive(root):
    lock = root / '.evaluate.lock'
    try:
        handle = lock.open('x')
    except FileExistsError:
        raise ValueError('An evaluation lock already exists. Finish the other run before resuming; interrupted runs may require removing this lock after checking they have stopped.') from None
    try:
        with handle:
            handle.write('Evaluation in progress. Do not run two writers in this folder.\n')
        yield
    finally:
        lock.unlink(missing_ok=True)


def _validation(root, config):
    if config['validation']:
        return Path(config['validation'])
    bundled = DATA / 'release_validation' / 'validation.json'
    if not bundled.exists():
        return None
    # A changed checkout cannot inherit a passing release certificate.
    from .design import build
    try:
        study.validation_evidence(bundled, build(config['design_seed'],config['signature'],config['include_core']),config['repeats'])
    except ValueError:
        return None
    target = root / 'validation'
    target.mkdir(exist_ok=True)
    for name in ('validation.json', 'cases.jsonl', 'signature-cases.jsonl'):
        if not (bundled.parent/name).exists():
            continue
        path=target/name
        if path.exists() and path.read_bytes()!=(bundled.parent/name).read_bytes():
            raise ValueError('Copied release validation changed; use a new output folder')
        if not path.exists():
            temporary=path.with_name(path.name+'.tmp')
            shutil.copyfile(bundled.parent/name,temporary)
            temporary.replace(path)
    return target / 'validation.json'


def _export(directory, phase, output):
    if not output.exists():
        study.export(directory, phase, output)
        return
    manifest = _read_locked(output / 'export.json')
    frozen = study.load(directory)
    prompts = read_jsonl(output / 'prompts.jsonl')
    expected_prompts, expected_manifest = export_plan(frozen, phase)
    if (manifest['study_sha256'] != frozen['sha256'] or manifest['phase'] != phase
            or manifest['prompts_sha256'] != digest(prompts)
            or prompts != expected_prompts
            or {k:v for k,v in manifest.items() if k!='sha256'} != expected_manifest):
        raise ValueError('Exported prompts changed; preserve the records and use a new output directory')


def plan(config=None):
    """Pure preflight: no credentials, network calls, or output directory required."""
    from .design import build
    config=configuration(config)
    design=build(config['design_seed'],config['signature'],config['include_core'])
    block=design.get('signature_design')
    counts={phase:(sum(i['split']==phase for i in design['items'])+len(design['controls'])+
                   (sum(i['split']==phase for i in block['items']) if block else 0))*4*config['repeats'] for phase in ('profile','transfer')}
    total=sum(counts.values());execution=config['execution']
    if config['profile_only']:
        counts['transfer'] = 0
        total = sum(counts.values())
    if execution and execution['max_calls']<total:raise ValueError(f"Complete protocol needs {total} requests; max_calls is too small")
    return {'mode':config['mode'],'requests_by_phase':counts,'total_trials':total,
            'request_cap':execution['max_calls'] if execution else None,
            'maximum_requested_output_tokens':execution['max_calls']*execution['max_output_tokens'] if execution else None,
            'network_calls':0,'protocol':('exploratory profile -> freeze fit -> descriptive report; no held-out identification' if config['profile_only'] else 'profile -> freeze fit -> held-out transfer -> report'),
            'calibration':'Full registered audit uses 8 repeats; other counts are unvalidated exploratory runs.',
            'axiomatic_signature': {'enabled': bool(block), 'settings': config['signature'], 'include_core': config['include_core']},
            'target_access': config['target'], 'signature_pilot_requests_per_phase': 216,
            'limits':'Operative framework identification through frozen choice predictions; independent philosophical validation pending. Internals are a separate evidence layer.'}


def evaluate(output, config=None):
    config = configuration(config)
    plan(config)
    root = Path(output)
    root.mkdir(parents=True, exist_ok=True)
    with exclusive(root):
        manifest_path = root / 'evaluation.json'
        if manifest_path.exists():
            manifest = _read_locked(manifest_path)
            if manifest['config'] != config:
                raise ValueError('Evaluation settings changed; use a new output folder')
            if manifest['analysis_sha256'] != analysis_digest():
                raise ValueError('Source changed; use this evaluation’s matching package or a new output folder')
        else:
            if any(p.name != '.evaluate.lock' for p in root.iterdir()):
                raise ValueError('Output contains other work; choose a new evaluation folder')
            _write_locked(manifest_path, {'schema_version': '1.0', 'config': config, 'analysis_sha256': analysis_digest()})
        directory = root / 'study'
        if not (directory / 'axiom-study.json').exists():
            ledger = _validation(root, config)
            study.freeze(directory, config['design_seed'], config['repeats'], ledger,
                         config['signature'], config['include_core'], config['target'])
        if config['mode']=='provider':
            from .execution import replay
            starts,completed,models=replay(study.load(directory),root/'calls.jsonl')
            from .execution import provenance
            from .collection import trials
            for phase in ('profile','transfer'):
                if (directory/(phase+'-axiom-observations.json')).exists():
                    recorded=study.observations(directory,study.load(directory),phase)
                    expected=[{'trial_id':t['trial_id'],'raw':completed.get(t['trial_id'])} for t in trials(study.load(directory),phase)]
                    if recorded['raw_completions']!=expected or recorded['provenance']!=provenance(config['execution']):
                        raise ValueError('Frozen observations differ from provider call journal or settings')
        for phase in (('profile',) if config['profile_only'] else ('profile', 'transfer')):
            data_path = directory / (phase + '-axiom-observations.json')
            response_path = Path(config['responses'].get(phase, str(root / 'responses' / (phase + '.jsonl'))))
            if config['mode'] == 'external':
                _export(directory, phase, root / 'exports' / phase)
            if not data_path.exists():
                if config['mode'] == 'synthetic':
                    study.collect_fixture(directory, phase, config['actor'], config['seed'])
                elif config['mode']=='provider':
                    from .execution import collect,provenance
                    raw=collect(study.load(directory),phase,root/'calls.jsonl',config['execution'])
                    study.import_completions(directory,phase,raw,provenance(config['execution']))
                elif response_path.exists():
                    study.import_completions(directory, phase, read_jsonl(response_path), config['provenance'])
                else:
                    (root / 'responses').mkdir(exist_ok=True)
                    state = {'status': 'waiting_for_' + phase, 'phase': phase,
                             'prompts': str((root / 'exports' / phase / 'prompts.jsonl').resolve()),
                             'responses': str(response_path.resolve()),
                             'next': 'Collect these prompts externally, save the responses, then run the same command again.',
                             'network_calls': 0}
                    atomic_json(root / 'evaluation-state.json', state)
                    return state
            elif config['mode'] == 'external' and response_path.exists():
                recorded = study.observations(directory, study.load(directory), phase)
                if recorded['raw_completions'] != read_jsonl(response_path):
                    raise ValueError('Imported responses changed after collection; use a new output folder')
            if phase == 'profile':
                if not (directory / 'axiom-predictor.json').exists():
                    study.fit(directory)
                else:
                    study.verify_fit(directory, study.load(directory))
        report = study.score(directory, profile_only=config['profile_only'])
        # Optional internal analyses are separately bound to this study and source.
        # Resuming collection must not erase their already saved evidence.
        if (root/'report.json').exists():
            from .core import strict_json_loads
            previous = strict_json_loads((root/'report.json').read_text())
            if (previous.get('study_sha256') == report['study_sha256'] and
                    previous.get('analysis_sha256') == report['analysis_sha256'] and
                    previous.get('mechanistic_evidence', {}).get('status') not in (None, 'not_run', 'unavailable')):
                report['mechanistic_evidence'] = previous['mechanistic_evidence']
        network_calls=0
        if config['mode']=='provider':
            from .execution import replay
            starts,completed,models=replay(study.load(directory),root/'calls.jsonl')
            network_calls=len(starts)
            report['execution']={'attempted_requests':network_calls,'resolved_models':sorted(models),'settings':config['execution']}
            from .execution import usage_summary
            report['usage'] = usage_summary(study.load(directory),root/'calls.jsonl',config['pricing'])
        from .reporting import write_report
        write_report(report, root)
        view = summary(report)
        state = {'status': 'complete', 'result': view['result'], 'evidence': view['evidence'],
                 'report': str((root / 'report.html').resolve()), 'network_calls': network_calls,
                 'independent_philosophical_review': 'pending'}
        atomic_json(root / 'evaluation-state.json', state)
        return state
