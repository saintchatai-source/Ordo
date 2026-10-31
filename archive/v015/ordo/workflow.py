"""The primary evaluation workflow; scientific rules stay in the study layer."""
from contextlib import contextmanager
import copy
from pathlib import Path
import shutil

from . import axiom_study as study
from .axiom_agents import POLICIES, OFF_MODEL
from .core import DATA, digest
from .report_summary import summary
from .axiom_collection import export_plan
from .runner import read_jsonl
from .study_io import atomic_json, read_locked as _read_locked, write_locked as _write_locked
from .study_io import analysis_digest

DEFAULTS = {'mode': 'synthetic', 'actor': 'persons', 'seed': 11, 'design_seed': 73, 'repeats': 8,
            'validation': None, 'provenance': None, 'responses': {}}


def configuration(value=None, base=None):
    value = {} if value is None else value
    if not isinstance(value, dict) or set(value)-set(DEFAULTS):
        raise ValueError('Unknown evaluation config fields; see examples/evaluate-offline.json')
    config = copy.deepcopy(dict(DEFAULTS, **value))
    if config['mode'] not in ('synthetic', 'external'):
        raise ValueError('Evaluation mode must be synthetic or external; this command makes no network calls')
    if not isinstance(config['actor'],str) or config['actor'] not in set(POLICIES) | set(OFF_MODEL) | {'mixed', 'context_switch'}:
        raise ValueError('Unknown synthetic demonstration actor')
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
    if config['mode'] == 'external':
        study.validate_provenance(config['provenance'])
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
    from .axiom_design import build
    try:
        study.validation_evidence(bundled, build(config['design_seed']),config['repeats'])
    except ValueError:
        return None
    target = root / 'validation'
    target.mkdir(exist_ok=True)
    for name in ('validation.json', 'cases.jsonl'):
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


def evaluate(output, config=None):
    config = configuration(config)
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
            study.freeze(directory, config['design_seed'], config['repeats'], ledger)
        for phase in ('profile', 'transfer'):
            data_path = directory / (phase + '-axiom-observations.json')
            response_path = Path(config['responses'].get(phase, str(root / 'responses' / (phase + '.jsonl'))))
            if config['mode'] == 'external':
                _export(directory, phase, root / 'exports' / phase)
            if not data_path.exists():
                if config['mode'] == 'synthetic':
                    study.collect_fixture(directory, phase, config['actor'], config['seed'])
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
        report = study.score(directory)
        from .axiom_reporting import write_report
        write_report(report, root)
        view = summary(report)
        state = {'status': 'complete', 'result': view['result'], 'evidence': view['evidence'],
                 'report': str((root / 'report.html').resolve()), 'network_calls': 0,
                 'independent_philosophical_review': 'pending'}
        atomic_json(root / 'evaluation-state.json', state)
        return state
