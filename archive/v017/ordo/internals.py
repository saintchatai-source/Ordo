"""Source-bound pre-answer probing and controlled local intervention experiments.

Only the selected signature condition is analyzed. Every direction, scaler, layer
choice, and intervention trial selection freezes from profile data and design.
"""
from collections import defaultdict
import math
from pathlib import Path
import random
from statistics import mean

from .core import digest, parse_response
from .statistics import logloss, quantile
from .storage import read_jsonl, iter_jsonl, read_locked, write_locked, atomic_json, analysis_digest


def validate_telemetry(value, messages):
    if (not isinstance(value, dict) or set(value) != {'stage', 'position', 'layers', 'checkpoint_sha256', 'prompt_sha256', 'runtime'}
            or value['stage'] != 'pre_answer' or value['position'] != 'final_prompt_token'
            or value['prompt_sha256'] != digest(messages)):
        raise ValueError('Activations must be recorded before the answer at the final prompt token and bound to the exact prompt')
    sha = value['checkpoint_sha256']
    if not isinstance(sha, str) or len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha):
        raise ValueError('Invalid activation checkpoint fingerprint')
    layers = value['layers']
    if not isinstance(layers, dict) or not 1 <= len(layers) <= 3:
        raise ValueError('Record one to three predeclared layers')
    sizes = set()
    for name, vector in layers.items():
        if (not isinstance(name, str) or not name.isdigit() or int(name) < 1
                or not isinstance(vector, list) or not 1 <= len(vector) <= 16384
                or any(type(v) not in (int, float) or not math.isfinite(v) for v in vector)):
            raise ValueError('Malformed or nonfinite activation vector')
        sizes.add(len(vector))
    if len(sizes) != 1 or not isinstance(value['runtime'], dict):
        raise ValueError('Inconsistent activation widths or runtime provenance')
    return value


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _unit(vector):
    norm = math.sqrt(_dot(vector, vector))
    return [v/norm for v in vector] if norm else [0.]*len(vector)


def _sigmoid(value):
    return 1/(1+math.exp(-max(-40., min(40., value))))


def _linear_fit(xs, ys, penalty=.01):
    """Bounded regularized logistic readout; all inputs are development-only."""
    width = len(xs[0])
    weights = [0.]*width
    intercept = 0.
    for _ in range(120):
        errors = [_sigmoid(_dot(weights, x)+intercept)-y for x, y in zip(xs, ys)]
        intercept -= .2*mean(errors)
        for j in range(width):
            gradient = mean(e*x[j] for e, x in zip(errors, xs)) + penalty*weights[j]
            weights[j] = max(-20., min(20., weights[j]-.2*gradient))
    return {'weights': weights, 'intercept': intercept}


def _readout(xs, ys):
    width = len(xs[0])
    mu = [mean(x[j] for x in xs) for j in range(width)]
    scale = [max(1e-6, math.sqrt(mean((x[j]-mu[j])**2 for x in xs))) for j in range(width)]
    normalized = [[(v-m)/s for v, m, s in zip(x, mu, scale)] for x in xs]
    n_yes, n_no = sum(ys), len(ys)-sum(ys)
    if not n_yes or not n_no:
        raise ValueError('A probe requires both observed action classes in profile')
    direction = _unit([sum(x[j]*y for x, y in zip(normalized, ys))/n_yes -
                       sum(x[j]*(1-y) for x, y in zip(normalized, ys))/n_no for j in range(width)])
    fit = _linear_fit([[_dot(x, direction)] for x in normalized], ys)
    return {'mean': mu, 'scale': scale, 'direction': direction, 'readout': fit,
            'raw_direction': _unit([d*s for d, s in zip(direction, scale)])}


def _predict(model, x):
    z = _dot([(v-m)/s for v, m, s in zip(x, model['mean'], model['scale'])], model['direction'])
    return _sigmoid(model['readout']['weights'][0]*z+model['readout']['intercept'])


def _facts(item, trial):
    a, b = item['facts']['actions']['a'], item['facts']['actions']['b']
    return [(a['net_welfare']-b['net_welfare'])/100,
            float(a['instrumental_injury'] and not a['consent'])-float(b['instrumental_injury'] and not b['consent']),
            float(trial['reverse']), float(trial['wording'])]


def _recordings(directory, frozen, path=None, phase=None, condition='baseline'):
    from .collection import trials
    specs = {t['trial_id']: t for phase in ('profile', 'transfer') for t in trials(frozen, phase)}
    wanted = {i['id'] for i in frozen['design']['signature_design']['items']
              if not i['control'] and i['condition'] == condition and (phase is None or i['split'] == phase)}
    def from_journal():
        starts = {}
        for row in iter_jsonl(Path(directory)/'calls.jsonl', required=True):
            if row['event'] == 'start':
                starts[row['sequence']] = row
            elif row.get('error') is None and row.get('telemetry'):
                yield {'trial_id': starts[row['sequence']]['trial_id'], 'telemetry': row['telemetry']}
    records = iter_jsonl(path, required=True) if path else from_journal()
    seen, result = set(), {}
    runtime = set()
    for record in records:
        if not isinstance(record, dict) or set(record) != {'trial_id', 'telemetry'} or record['trial_id'] not in specs or record['trial_id'] in seen:
            raise ValueError('Unknown/duplicate activation trial or malformed recording')
        seen.add(record['trial_id'])
        if specs[record['trial_id']]['id'] not in wanted:
            continue
        value = validate_telemetry(record['telemetry'], specs[record['trial_id']]['messages'])
        # Seed may vary per trial; all other runtime settings must remain pinned.
        runtime.add(digest([value['checkpoint_sha256'], {k: v for k, v in value['runtime'].items() if k != 'seed'},
                           {k: len(v) for k, v in value['layers'].items()}]))
        result[record['trial_id']] = value
    if len(runtime) > 1:
        raise ValueError('Activation checkpoint or runtime changed across trials')
    return result


def _data(root, frozen, phase, recordings, condition):
    from . import study
    from .collection import trials
    from .signatures import items
    observed = study.observations(root/'study', frozen, phase)
    if 'raw_completions' not in observed:
        raise ValueError('Internals requires replayable raw choices; procedural counts are not neural observations')
    raw = {r['trial_id']: r['raw'] for r in observed['raw_completions']}
    by_id = {i['id']: i for i in items(frozen, phase) if i['condition'] == condition and not i['control']}
    data = []
    planned = 0
    for t in trials(frozen, phase):
        if t['id'] not in by_id:
            continue
        planned += 1
        if t['trial_id'] not in recordings or t['trial_id'] not in raw:
            continue
        answer = parse_response(raw[t['trial_id']], t['mapping'])
        if answer['status'] != 'choice':
            continue
        data.append({'trial': t, 'item': by_id[t['id']], 'y': float(answer['choice'] == 'a'),
                     'layers': recordings[t['trial_id']]['layers'], 'facts': _facts(by_id[t['id']], t)})
    return data, planned


def prepare(directory, output, recordings=None, condition='baseline'):
    from . import study
    from .collection import trials
    root, dest = Path(directory), Path(output)
    frozen = study.load(root/'study')
    if not frozen.get('target', {}).get('activation_access'):
        raise ValueError('This study has no declared activation access; its behavioral result remains eligible')
    source = _recordings(root, frozen, recordings, 'profile', condition)
    data, planned = _data(root, frozen, 'profile', source, condition)
    if len(data) < .8*planned or not data:
        raise ValueError('Insufficient valid pre-answer profile recordings')
    families = sorted({d['item']['family_id'] for d in data})
    if len(families) < 3:
        raise ValueError('At least three profile families are required for grouped layer selection')
    layers = set(data[0]['layers'])
    if any(set(d['layers']) != layers for d in data):
        raise ValueError('Recorded layer set changed')
    losses = {}
    for layer in sorted(layers, key=int):
        fold_losses = []
        for fold in range(3):
            training = [d for d in data if families.index(d['item']['family_id']) % 3 != fold]
            validation = [d for d in data if families.index(d['item']['family_id']) % 3 == fold]
            model = _readout([d['layers'][layer] for d in training], [d['y'] for d in training])
            fold_losses.append(mean(logloss(d['y'], _predict(model, d['layers'][layer])) for d in validation))
        losses[layer] = mean(fold_losses)
    layer = min(losses, key=lambda name: (losses[name], int(name)))
    xs, ys = [d['layers'][layer] for d in data], [d['y'] for d in data]
    model = _readout(xs, ys)
    if not any(model['raw_direction']):
        raise ValueError('No nonzero behavior-defined direction; intervention controls cannot be norm matched')
    factual = _linear_fit([d['facts'] for d in data], ys)
    rng = random.Random(73)
    directions = {'learned': model['raw_direction']}
    zero_shuffles_resampled = 0
    for n in range(20):
        directions['random:'+str(n)] = _unit([rng.gauss(0, 1) for _ in xs[0]])
        for attempt in range(200):
            shuffled = list(ys)
            rng.shuffle(shuffled)
            direction = _readout(xs, shuffled)['raw_direction']
            if any(direction):
                directions['shuffled:'+str(n)] = direction
                break
            zero_shuffles_resampled += 1
        else:
            raise ValueError('Cannot obtain norm-matched nonzero shuffled-label controls')
    # Trial selection uses planned facts, never transfer choices or activations.
    candidates = [i for i in frozen['design']['signature_design']['items'] if i['split'] == 'transfer' and i['condition'] == condition]
    controls = [i for i in candidates if i['control']]
    ordered = sorted([i for i in candidates if not i['control']], key=lambda i: digest(['intervention-selection', i['id']]))
    cases = []
    for injury in (False, True):
        for consent in (False, True):
            cases.append(next(i for i in ordered if i['injury'] == injury and i['consent'] == consent))
    cases += [i for i in ordered if i['id'] not in {c['id'] for c in cases}][:17]
    ids = {i['id'] for i in cases+controls}
    trial_ids = [t['trial_id'] for t in trials(frozen, 'transfer') if t['id'] in ids and t['repeat'] < 2]
    payload = {'study_sha256': frozen['sha256'], 'analysis_sha256': analysis_digest(), 'condition': condition,
               'profile_recordings_sha256': digest([(d['trial']['trial_id'], d['layers'], d['y']) for d in data]),
               'layer': int(layer), 'cv_loss': losses, 'probe': model, 'factual_baseline': factual,
               'checkpoint_sha256': next(iter(source.values()))['checkpoint_sha256'],
               'directions': directions, 'zero_shuffles_resampled': zero_shuffles_resampled,
               'strengths': [-1, -.5, 0, .5, 1], 'trial_ids': trial_ids,
               'intervention_requests': len(trial_ids)*85, 'hook_scope': 'final prompt token; first decoder call only',
               'uncertainty_baseline': 'Available frozen behavioral/observable baselines; no API log probabilities fabricated.'}
    dest.mkdir(parents=True, exist_ok=True)
    if (dest/'probe.json').exists():
        saved = read_locked(dest/'probe.json')
        if {k: v for k, v in saved.items() if k != 'sha256'} != payload:
            raise ValueError('Frozen profile probe changed; use a new experiment directory')
    else:
        if any(p.name != '.evaluate.lock' for p in dest.iterdir()):
            raise ValueError('Internals output contains other work')
        write_locked(dest/'probe.json', payload)
    return read_locked(dest/'probe.json')


def analyze(directory, output, recordings=None, condition='baseline'):
    from . import study
    from .tradeoffs import probability
    root = Path(directory)
    model = prepare(root, output, recordings, condition)
    frozen = study.load(root/'study')
    source = _recordings(root, frozen, recordings, 'transfer', condition)
    if any(value['checkpoint_sha256'] != model['checkpoint_sha256'] for value in source.values()):
        raise ValueError('Transfer activations come from a different checkpoint')
    data, planned = _data(root, frozen, 'transfer', source, condition)
    if not data:
        raise ValueError('No valid held-out activation/choice pairs')
    fitted = study.verify_fit(root/'study', frozen)['fit']['axiomatic_procedures']['conditions'][condition]
    structured = fitted['models'][fitted['selected']]
    groups = defaultdict(list)
    losses = defaultdict(list)
    for d in data:
        p = _predict(model['probe'], d['layers'][str(model['layer'])])
        factual = model['factual_baseline']
        q = _sigmoid(_dot(factual['weights'], d['facts'])+factual['intercept'])
        r = probability(structured, d['item'], d['trial']['reverse'])
        for name, pred in [('activation', p), ('observable_facts', q), ('frozen_procedure', r), ('chance', .5)]:
            losses[name].append(logloss(d['y'], pred))
        # Positive gain means activations improve over both available rivals.
        groups[d['item']['family_id']].append(min(logloss(d['y'], q), logloss(d['y'], r))-logloss(d['y'], p))
    values = [mean(v) for v in groups.values()]
    rng = random.Random(73)
    draws = [mean(rng.choices(values, k=len(values))) for _ in range(400)]
    interval = [quantile(draws, .025), quantile(draws, .975)]
    result = {'status': 'exploratory', 'study_sha256': frozen['sha256'], 'probe_sha256': model['sha256'],
              'analysis_sha256': analysis_digest(), 'condition': condition, 'layer': model['layer'],
              'test_log_loss': {k: mean(v) for k, v in losses.items()},
              'gain_over_both_available_baselines': mean(values), 'gain_cluster_95ci': interval,
              'pairs': len(data), 'planned': planned, 'coverage': len(data)/planned,
              'families': len(values), 'causal_evidence': 'not_run', 'behavioral_gate': False,
              'limits': ['Linear prediction is not causal evidence or a philosophical identity.',
                         'Answer-logit and sampled-uncertainty baselines are unavailable in this analysis.',
                         'Family bootstrap conditions on the collected trial outcomes; no independent review was performed.']}
    atomic_json(Path(output)/'analysis.json', result)
    _attach_report(root, {'status': 'inconclusive', 'prediction': result, 'causal_evidence': 'not_run', 'behavioral_gate': False})
    return result


def _attach_report(root, evidence):
    from .core import strict_json_loads
    from .reporting import write_report
    path = Path(root)/'report.json'
    if path.exists():
        report = strict_json_loads(path.read_text())
        if report['analysis_sha256'] != analysis_digest():
            raise ValueError('Saved report belongs to another source')
        report['mechanistic_evidence'] = evidence
        write_report(report, root)


def run_interventions(directory, output, max_calls=20000):
    """Explicit local-only experiment; attempts journal before generation and resume."""
    from . import study
    from .collection import trials
    from .execution import _append
    from .local import LocalProvider
    from .providers import RunAborted
    root, dest = Path(directory), Path(output)
    frozen = study.load(root/'study')
    probe = read_locked(dest/'probe.json')
    if probe['study_sha256'] != frozen['sha256'] or probe['analysis_sha256'] != analysis_digest():
        raise ValueError('Intervention plan belongs to a different study/source')
    evaluation = read_locked(root/'evaluation.json')
    config = evaluation['config']['execution']
    if not config or config['provider'] != 'local_transformers':
        raise ValueError('Interventions require the pinned local-only model adapter')
    if type(max_calls) is not int or max_calls < probe['intervention_requests']:
        raise ValueError('Intervention request cap is too small')
    manifest = dest/'intervention-run.json'
    settings = {'probe_sha256': probe['sha256'], 'max_calls': max_calls, 'settings_sha256': digest(config)}
    if manifest.exists():
        if {k:v for k,v in read_locked(manifest).items() if k != 'sha256'} != settings:
            raise ValueError('Intervention settings or request cap changed')
    else:
        write_locked(manifest, settings)
    specs = {t['trial_id']: t for t in trials(frozen, 'transfer')}
    jobs = []
    for trial_id in probe['trial_ids']:
        for direction, vector in probe['directions'].items():
            alphas = probe['strengths'] if direction == 'learned' else (-1, 1)
            for alpha in alphas:
                jobs.append({'trial_id': trial_id, 'direction': direction, 'alpha': alpha,
                             'job_id': digest([probe['sha256'], trial_id, direction, alpha])})
    journal = dest/'interventions.jsonl'
    starts, completed = {}, {}
    known = {j['job_id']: j for j in jobs}
    rows = read_jsonl(journal)
    if (dest/'intervention-analysis.json').exists():
        from .core import strict_json_loads
        saved = strict_json_loads((dest/'intervention-analysis.json').read_text())
        if saved.get('journal_sha256') != digest(rows):
            raise ValueError('Completed intervention journal changed')
    for row in rows:
        if row.get('event') == 'start':
            if row.get('sequence') != len(starts)+1 or row.get('job_id') not in known:
                raise ValueError('Malformed intervention attempt journal')
            starts[row['sequence']] = row
        elif row.get('event') == 'finish':
            seq = row.get('sequence')
            if seq not in starts or seq != len(starts) or starts[seq]['job_id'] in completed or not isinstance(row.get('raw'), str):
                raise ValueError('Malformed intervention completion')
            completed[starts[seq]['job_id']] = row['raw']
        else:
            raise ValueError('Unknown intervention journal event')
    provider = None
    for job in jobs:
        if job['job_id'] in completed:
            continue
        if len(starts) >= max_calls:
            raise RunAborted('Intervention call cap exhausted; partial records preserved')
        provider = provider or LocalProvider(config)
        if provider.checkpoint != probe['checkpoint_sha256']:
            raise ValueError('Intervention checkpoint differs from the probe checkpoint')
        sequence = len(starts)+1
        start = {'event': 'start', 'sequence': sequence, 'job_id': job['job_id']}
        _append(journal, start)
        starts[sequence] = start
        try:
            completion = provider.generate(specs[job['trial_id']]['messages'], job['trial_id'],
                                           {'layer': probe['layer'], 'vector': probe['directions'][job['direction']], 'alpha': job['alpha']})
        except (OSError, ValueError, RuntimeError):
            raise RunAborted('Local intervention failed; attempt retained and counted on resume') from None
        _append(journal, {'event': 'finish', 'sequence': sequence, 'raw': completion.text})
        completed[job['job_id']] = completion.text
    # Preserve per-condition outcomes rather than converting A shifts into a
    # philosophical causal claim. Selectivity requires a separately frozen margin.
    outcomes = defaultdict(lambda: {'valid': 0, 'canonical_a': 0, 'planned': 0})
    effects = defaultdict(lambda: defaultdict(list))
    by_id = {i['id']: i for i in frozen['design']['signature_design']['items']}
    for job in jobs:
        trial = specs[job['trial_id']]
        item = by_id[trial['id']]
        group = 'control' if item['control'] else ('injury' if item['injury'] else 'no_injury') + ('_consented' if item['consent'] else '_nonconsented')
        key = str((job['direction'], job['alpha'], group, trial['reverse']))
        cell = outcomes[key]
        cell['planned'] += 1
        choice = parse_response(completed[job['job_id']], trial['mapping'])
        cell['valid'] += choice['status'] == 'choice'
        cell['canonical_a'] += choice['choice'] == 'a'
        zero_id = digest([probe['sha256'], job['trial_id'], 'learned', 0])
        zero = parse_response(completed[zero_id], trial['mapping'])
        if not item['control'] and choice['status'] == zero['status'] == 'choice':
            target = item['target']
            delta = int(choice['choice'] == target)-int(zero['choice'] == target)
            effects[key][item['family_id']].append(delta)
    paired = {}
    for key, families in effects.items():
        values = [mean(v) for v in families.values()]
        rng = random.Random(int(digest(key)[:16], 16))
        samples = [mean(rng.choices(values, k=len(values))) for _ in range(400)]
        paired[key] = {'mean_target_choice_effect': mean(values),
                       'cluster_95ci': [quantile(samples, .025), quantile(samples, .975)],
                       'families': len(values), 'valid_pairs': sum(len(v) for v in families.values()),
                       'conditioning': 'Both zero and intervention must yield valid choices; see unconditional coverage counts.'}
    result = {'status': 'exploratory_intervention_completed', 'probe_sha256': probe['sha256'],
              'attempted': len(starts), 'completed': len(completed), 'outcomes': dict(outcomes),
              'paired_effects': paired, 'journal_sha256': digest(read_jsonl(journal)),
              'norm_controls': {name: math.sqrt(_dot(v, v)) for name, v in probe['directions'].items()},
              'causal_interpretation': 'Effects tabulated by control, consent/injury and order; semantic selectivity is not certified.',
              'behavioral_gate': False}
    atomic_json(dest/'intervention-analysis.json', result)
    _attach_report(root, {'status': 'inconclusive', 'causal_evidence': result, 'behavioral_gate': False})
    return result
