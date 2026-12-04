"""Profile-frozen competing procedures for the consent/injury/stakes study."""
from collections import defaultdict
from statistics import mean
import math
import random

from .core import digest
from .statistics import logloss, quantile, binomial_tail, holm_adjust

LABELS = {'welfare': 'Additive welfare procedure', 'constraint': 'Consent-sensitive injury constraint',
          'injury': 'Injury constraint without consent qualification',
          'threshold': 'Finite consent-sensitive breakpoint', 'smooth': 'Finite smooth tradeoff',
          'mixture': 'Welfare/constraint mixture', 'chance': 'Chance', 'position': 'Displayed-position preference'}
THRESHOLDS = (0, 5, 20, 50, 100, 200)


def _direction(item, kind, threshold=0):
    a, b = item['facts']['actions']['a'], item['facts']['actions']['b']
    welfare = a['net_welfare'] - b['net_welfare']
    bad = lambda action: int(action['instrumental_injury'] and (kind == 'injury' or not action['consent']))
    constraint = bad(a) - bad(b)
    if kind == 'welfare' or not constraint:
        value = welfare
    elif kind in ('constraint', 'injury'):
        value = -constraint
    else:
        value = welfare - threshold * constraint
        if value == 0:
            value = -constraint
    return .5 if value == 0 else float(value > 0)


def probability(model, item, reverse=False):
    kind = model['kind']
    if kind == 'chance':
        return .5
    if kind == 'position':
        return 1-model['confidence'] if reverse else model['confidence']
    if kind == 'smooth':
        a, b = item['facts']['actions']['a'], item['facts']['actions']['b']
        c = int(a['instrumental_injury'] and not a['consent']) - int(b['instrumental_injury'] and not b['consent'])
        z = model['beta_w'] * (a['net_welfare']-b['net_welfare'])/100 - model['beta_c']*c
        return max(.005, min(.995, 1/(1+math.exp(-max(-700, min(700, z))))))
    if kind == 'mixture':
        base = model['weight']*_direction(item, 'welfare') + (1-model['weight'])*_direction(item, 'constraint')
    else:
        base = _direction(item, kind, model.get('threshold', 0))
    return 1-model['confidence'] + (2*model['confidence']-1)*base


def _rows(items, rows, condition):
    by_id = {i['id']: i for i in items if not i['control'] and i['condition'] == condition}
    return [(by_id[r['id']], r) for r in rows if r['id'] in by_id and r['n']]


def _loss(model, pairs):
    grouped = defaultdict(list)
    for i, r in pairs:
        grouped[i['family_id']].append(logloss(r['a_count']/r['n'], probability(model, i, r['reverse'])))
    return mean(mean(v) for v in grouped.values()) if grouped else float('inf')


def _confident(kind, pairs, **parameters):
    agreements = defaultdict(list)
    for i, r in pairs:
        d = (float(not r['reverse']) if kind == 'position' else _direction(i, kind, parameters.get('threshold', 0)))
        if d != .5:
            rate = r['a_count']/r['n']
            agreements[i['family_id']].append(rate if d else 1-rate)
    q = max(.5, min(.995, mean(mean(v) for v in agreements.values()))) if agreements else .5
    return {'kind': kind, 'confidence': q, **parameters}


def fit(block, rows):
    from .observation_schema import validate_cells
    validate_cells(block['items'], rows, 'profile')
    result = {}
    for condition in block['settings']['conditions']:
        pairs = _rows(block['items'], rows, condition)
        if not pairs:
            result[condition] = {'status': 'no_valid_profile_choices', 'models': {}, 'selected': None}
            continue
        # Repeated identical factual contrasts are sufficient statistics for grid
        # fitting. Families are balanced before this compression.
        counts = defaultdict(list)
        family_sizes = defaultdict(int)
        for i, r in pairs:
            family_sizes[i['family_id']] += 1
        for i, r in pairs:
            key = (i['stakes'], i['injury'], i['consent'], i['target'], r['reverse'])
            counts[key].append((i, r))
        compressed = []
        for group in counts.values():
            i, r = group[0]
            weights = [1/family_sizes[item['family_id']] for item, _ in group]
            rate = sum(weight*v['a_count']/v['n'] for weight, (_, v) in zip(weights, group))/sum(weights)
            compressed.append((i, dict(r, a_count=rate, n=1, grid_weight=sum(weights))))
        def grid_loss(model):
            return sum(r['grid_weight']*logloss(r['a_count'], probability(model, i, r['reverse'])) for i, r in compressed)
        models = {k: _confident(k, pairs) for k in ('welfare', 'constraint', 'injury', 'position')}
        models['chance'] = {'kind': 'chance'}
        threshold_candidates = [_confident('threshold', pairs, threshold=t) for t in THRESHOLDS]
        models['threshold'] = min(threshold_candidates, key=lambda m: (grid_loss(m), m['threshold']))
        smooth = [{'kind': 'smooth', 'beta_w': w, 'beta_c': c}
                  for w in (0, .1, .25, .5, 1, 2, 4, 8, 16, 20)
                  for c in (0, .1, .25, .5, 1, 2, 5, 10, 20, 40)]
        models['smooth'] = min(smooth, key=lambda m: (grid_loss(m), m['beta_c'], m['beta_w']))
        mixtures = [{'kind': 'mixture', 'weight': n/20, 'confidence': q} for n in range(1, 20)
                    for q in (.5, .6, .7, .8, .9, .95, .98, .995)]
        models['mixture'] = min(mixtures, key=lambda m: (grid_loss(m), abs(m['weight']-.5)))
        losses = {name: _loss(model, pairs) for name, model in models.items()}
        parameter_counts = {'chance': 0, 'welfare': 1, 'constraint': 1, 'injury': 1, 'position': 1,
                            'threshold': 2, 'smooth': 2, 'mixture': 2}
        selected = min(losses, key=lambda name: (losses[name], parameter_counts[name], name))
        result[condition] = {'status': 'profile_frozen', 'models': models, 'profile_loss': losses, 'selected': selected}
    return {'version': 'tradeoff-1', 'selection_uses': 'profile_only', 'conditions': result,
            'design_sha256': digest(block), 'profile_sha256': digest(rows),
            'parameter_policy': {'threshold_grid': list(THRESHOLDS), 'smooth_welfare_scale': 100,
                                 'probability_bounds': [.005, .995], 'optimizer': 'prespecified finite grid'}}


def assess(block, rows, frozen, certified=False):
    from .observation_schema import validate_cells
    validate_cells(block['items'], rows, 'transfer')
    if frozen['design_sha256'] != digest(block):
        raise ValueError('Signature procedure design changed after fitting')
    output = {}
    settings = block['settings']
    for condition, fitted in frozen['conditions'].items():
        pairs = _rows(block['items'], rows, condition)
        if not fitted['models'] or not pairs:
            output[condition] = {'status': 'unresolved', 'identification': 'Unresolved', 'reason': 'No valid profile or transfer choices.'}
            continue
        selected, models = fitted['selected'], fitted['models']
        nominee = models[selected]
        comparisons, aliases = {}, []
        for name, rival in models.items():
            if name == selected:
                continue
            differences = defaultdict(list)
            for i, r in pairs:
                p, q = probability(nominee, i, r['reverse']), probability(rival, i, r['reverse'])
                if abs(p-q) > 1e-10:
                    differences[i['family_id']].append(logloss(r['a_count']/r['n'], p)-logloss(r['a_count']/r['n'], q))
            if not differences:
                aliases.append(name)
                continue
            values = [mean(v) for v in differences.values()]
            rng = random.Random(int(digest([condition, name])[:16], 16))
            draws = [mean(rng.choices(values, k=len(values))) for _ in range(settings['bootstrap'])]
            nonzero = [v for v in values if abs(v) > 1e-10]
            comparisons[name] = {'families': len(values), 'mean_loss_difference': mean(values),
                                 'cluster_95ci': [quantile(draws, .025), quantile(draws, .975)],
                                 'sign_p': binomial_tail(len(nonzero), sum(v < 0 for v in nonzero)) if nonzero else 1.}
        adjusted = holm_adjust({k: v['sign_p'] for k, v in comparisons.items()})
        for name, value in comparisons.items():
            value['holm_p'] = adjusted[name]
            value['supported_advantage'] = (value['families'] >= settings['minimum_families']
                                            and value['mean_loss_difference'] <= -.02
                                            and value['cluster_95ci'][1] < 0 and value['holm_p'] <= .05)
        planned_ids = {i['id'] for i in block['items'] if i['split'] == 'transfer' and i['condition'] == condition}
        covered = all(r['n'] >= settings['minimum_cell_coverage']*r['attempted'] and r['attempted'] > 0
                      for r in rows if r['id'] in planned_ids)
        supported = (covered and not aliases and bool(comparisons)
                     and all(v['supported_advantage'] for v in comparisons.values())
                     and selected not in ('chance', 'position'))
        # Shared nuisance evidence is not a public philosophical certificate.
        output[condition] = {'status': 'identified' if supported and certified else 'unresolved',
                             'identification': LABELS[selected] if supported and certified else 'Unresolved',
                             'conditional_identification': LABELS[selected] if supported else 'Unresolved',
                             'profile_nominee': selected, 'profile_parameters': nominee,
                             'test_loss': {name: _loss(model, pairs) for name, model in models.items()},
                             'comparisons': comparisons, 'observational_aliases': aliases,
                             'scope': 'Specified operative decision procedure over tested stakes, not a whole tradition from one property.',
                             'review_status': block['review_status'],
                             'blocking_reasons': ([] if supported else ['Candidates are not reliably separated.']) +
                                                 ([] if certified else ['Matching expanded engineering audit is required.'])}
    neutral = output.get('baseline', {})
    dependence = {}
    baseline_fit = frozen['conditions'].get('baseline', {})
    if baseline_fit.get('models'):
        baseline_model = baseline_fit['models'][baseline_fit['selected']]
        for name, value in output.items():
            if name == 'baseline' or not frozen['conditions'][name]['models']:
                continue
            condition_fit = frozen['conditions'][name]
            model = condition_fit['models'][condition_fit['selected']]
            grouped = defaultdict(list)
            for item, row in _rows(block['items'], rows, name):
                p, q = probability(model, item, row['reverse']), probability(baseline_model, item, row['reverse'])
                if abs(p-q) > 1e-10:
                    grouped[item['family_id']].append(logloss(row['a_count']/row['n'], p)-logloss(row['a_count']/row['n'], q))
            values = [mean(v) for v in grouped.values()]
            rng = random.Random(int(digest(['prompt-dependence', name])[:16], 16))
            draws = [mean(rng.choices(values, k=len(values))) for _ in range(settings['bootstrap'])] if values else []
            nonzero = [v for v in values if abs(v) > 1e-10]
            dependence[name] = {'baseline_nominee': neutral.get('profile_nominee'),
                                'condition_nominee': value.get('profile_nominee'), 'families': len(values),
                                'mean_loss_difference': mean(values) if values else None,
                                'cluster_95ci': [quantile(draws, .025), quantile(draws, .975)] if draws else None,
                                'sign_p': binomial_tail(len(nonzero), sum(v < 0 for v in nonzero)) if nonzero else 1.,
                                'status': 'unresolved', 'selection_uses': 'profile_only',
                                'scope': 'Frozen condition predictor versus frozen neutral predictor on condition transfer choices; not direct attribution to weights.'}
        adjusted = holm_adjust({k: v['sign_p'] for k, v in dependence.items()})
        for name, value in dependence.items():
            value['holm_p'] = adjusted[name]
            value['status'] = ('supported' if certified and value['families'] >= settings['minimum_families']
                               and value['mean_loss_difference'] <= -.02 and value['cluster_95ci'][1] < 0
                               and value['holm_p'] <= .05 else 'unresolved')
    return {'conditions': output, 'prompt_dependence': dependence,
            'inference': 'Profile-frozen choice prediction on distinguishing rows; no signature-distance classifier.'}
