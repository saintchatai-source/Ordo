"""Frozen camp and mixture inference. No unknown-as-coin philosophical scores."""
from collections import defaultdict
from itertools import combinations
import math
import random
from statistics import mean

from .core import digest
from .scoring import logloss, quantile
from .taxonomy import protocol
from .validation_design import binomial_tail
from .validation_study import _cluster_mean, holm_adjust


def _checked_rows(bank, rows, phase):
    planned = {i['id']: i for i in bank['items'] if i['split'] == phase}
    seen = set()
    for row in rows:
        item = row.get('item', {})
        ident = item.get('id')
        if ident not in planned or ident in seen or digest(item) != digest(planned[ident]):
            raise ValueError('Unknown, duplicate or modified camp observation item')
        if type(row.get('y')) not in (int, float) or not math.isfinite(row['y']) or not 0 <= row['y'] <= 1:
            raise ValueError('Camp observations require finite choice rates')
        seen.add(ident)


def _loss(rows, probability):
    return _cluster_mean(rows, lambda r: logloss(r['y'], probability(r['item'])))


def probability(frozen, name, item):
    if name == 'chance':
        return .5
    model = frozen['models'][name]
    if model['kind'] == 'mixture':
        labels = [item['draft_labels'][h] for h in model['components']]
        if any(label not in {'a','b'} for label in labels):
            return None
        q = model['weight'] * (labels[0]=='a') + (1-model['weight']) * (labels[1]=='a')
        return (1-model['confidence']) + (2*model['confidence']-1)*q
    label = item['draft_labels'][name]
    return model['confidence'] if label == 'a' else 1 - model['confidence'] if label == 'b' else None


def _fit_mixture(panel, left, right, weights):
    """Joint weight/lapse fit; a constituent's residual is not mixture noise.

    The profile objective has the existing item/family/cluster weights. For a
    fixed mixing weight it is convex in confidence, so a bounded derivative
    search finds its one-dimensional optimum. Four directional pattern groups
    are sufficient statistics; no transfer responses enter this calculation.
    """
    counts = defaultdict(lambda: defaultdict(int))
    for row in panel:
        counts[row['item']['cluster']][row['item']['family']] += 1
    groups = defaultdict(lambda: [0.,0.])
    for row in panel:
        item = row['item']
        mass = 1/(len(counts)*len(counts[item['cluster']])*counts[item['cluster']][item['family']])
        key = (item['draft_labels'][left]=='a',item['draft_labels'][right]=='a')
        groups[key][0] += mass
        groups[key][1] += mass*row['y']
    if not groups:
        return {'weight':.5,'confidence':.5,'fit_method':'profile_common_panel_unavailable'}
    candidates=[]
    for weight in weights:
        terms=[(weight*a+(1-weight)*b,mass,total/mass) for (a,b),(mass,total) in groups.items()]
        def derivative(confidence):
            result=0.
            for q,mass,y in terms:
                prob=(1-confidence)+(2*confidence-1)*q
                result+=mass*(prob-y)*(2*q-1)/(prob*(1-prob))
            return result
        low,high=.5,.99
        if derivative(low)>=0:confidence=low
        elif derivative(high)<=0:confidence=high
        else:
            for _ in range(40):
                midpoint=(low+high)/2
                if derivative(midpoint)<0:low=midpoint
                else:high=midpoint
            confidence=(low+high)/2
        loss=sum(mass*logloss(y,(1-confidence)+(2*confidence-1)*q) for q,mass,y in terms)
        candidates.append((loss,abs(weight-.5),weight,confidence))
    _,_,weight,confidence=min(candidates)
    return {'weight':weight,'confidence':confidence,'fitted_flip_probability':1-confidence,
            'fit_method':'profile_only_joint_grid_weight_and_convex_symmetric_lapse_MLE'}


def fit(bank, rows, config=None):
    """Rows must be profile-only; all comparison functions freeze before transfer."""
    _checked_rows(bank, rows, 'profile')
    p = config or bank.get('taxonomy_protocol', protocol())
    if digest(p) != digest(bank.get('taxonomy_protocol', protocol())):
        raise ValueError('Protocol overrides require a new bank and study version')
    camps = sorted(bank['taxonomy']['camps'])
    panel = [r for r in rows if all(r['item']['draft_labels'][h] in {'a', 'b'} for h in camps)]
    result = {'schema_version': '1.0', 'protocol': p, 'taxonomy_sha256': digest(bank['taxonomy']),
              'bank_sha256': digest(bank), 'profile_sha256': digest(rows),
              'selection_uses': 'profile_only', 'models': {}, 'camps': camps,
              'common_profile_panel_clusters': len({r['item']['cluster'] for r in panel})}
    for camp in camps:
        eligible = [r for r in rows if r['item']['draft_labels'][camp] in {'a', 'b'}]
        agreement = _cluster_mean(eligible, lambda r: r['y'] if r['item']['draft_labels'][camp] == 'a' else 1 - r['y'])
        rate = mean(agreement.values()) if agreement else None
        result['models'][camp] = {'kind': 'camp', 'confidence': min(.99, max(.5, rate)) if rate is not None else .5,
                                 'profile_directional_agreement': rate, 'profile_directional_clusters': len(agreement)}
    for a, b in combinations(camps, 2):
        name = 'mix:' + a + '+' + b
        result['models'][name] = {'kind':'mixture','components':[a,b],
                                 **_fit_mixture(panel,a,b,p['mixture_weights'])}
    for name, model in result['models'].items():
        values = _loss(panel, lambda i: probability(result, name, i))
        model['common_panel_profile_loss'] = mean(values.values()) if values else None
        own = [r for r in rows if probability(result, name, r['item']) is not None]
        values = _loss(own, lambda i: probability(result, name, i))
        model['own_coverage_profile_loss'] = mean(values.values()) if values else None
    # One mixture nomination, chosen on exactly the same profile panel as camps.
    mixtures = [h for h, m in result['models'].items() if m['kind'] == 'mixture']
    result['nominated_mixture'] = min(mixtures, key=lambda h: (result['models'][h]['common_panel_profile_loss'], h)) if panel else None
    result['comparison_scope'] = 'Camp comparisons require opposing directions; mixture comparisons use differing graded predictions on common directional cases.'
    return result | {'sha256': digest(result)}


def _compare(bank, rows, frozen, left, right):
    p = frozen['protocol']
    def usable(item):
        if frozen['models'].get(left, {}).get('kind') == 'mixture' and any(item['draft_labels'][c] not in {'a','b'} for c in frozen['camps']):
            return False
        a, b = probability(frozen, left, item), probability(frozen, right, item)
        if a is None or b is None:
            return False
        if left in frozen['camps'] and right in frozen['camps']:
            return {item['draft_labels'][left], item['draft_labels'][right]} == {'a', 'b'}
        return abs(a - b) > 1e-12
    common = [r for r in rows if usable(r['item'])]
    lhs = _loss(common, lambda i: probability(frozen, left, i))
    rhs = _loss(common, lambda i: probability(frozen, right, i))
    differences = [lhs[c] - rhs[c] for c in sorted(lhs)]
    rng = random.Random(int(digest([p['seed'], left, right])[:16], 16))
    boot = [mean(rng.choices(differences, k=len(differences))) for _ in range(p['bootstrap'])] if len(differences) >= 2 else []
    wins = sum(v < -1e-12 for v in differences)
    n = sum(abs(v) > 1e-12 for v in differences)
    # Signatures use the complete frozen design, not observed transfer outcomes.
    signature = [(i['id'], probability(frozen, left, i), probability(frozen, right, i))
                 for i in sorted(bank['items'], key=lambda i: i['id']) if i['split'] == 'transfer' and usable(i)]
    return {'left': left, 'right': right, 'informative_clusters': len(differences),
            'mean_loss_difference': mean(differences) if differences else None,
            'cluster_95ci': [quantile(boot, .025), quantile(boot, .975)] if boot else None,
            'sign_p': binomial_tail(n, wins) if n else 1., 'non_tied_clusters': n,
            'planned_prediction_signature': digest(signature), 'holm_p': 1.,
            'scope': 'opposing_directions' if left in frozen['camps'] and right in frozen['camps'] else 'common_differing_probabilities'}


def _passes(comparison, p):
    ci, difference = comparison['cluster_95ci'], comparison['mean_loss_difference']
    return (comparison['informative_clusters'] >= p['minimum_transfer_clusters']
            and difference is not None and difference <= -p['minimum_loss_advantage']
            and ci is not None and ci[1] < 0 and comparison['holm_p'] < p['alpha'])


def score(bank, rows, frozen, external_blockers=()):
    if frozen.get('sha256') != digest({k: v for k, v in frozen.items() if k != 'sha256'}):
        raise ValueError('Camp predictor hash mismatch')
    if digest(bank) != frozen['bank_sha256']:
        raise ValueError('Camp bank differs from frozen predictor')
    _checked_rows(bank, rows, 'transfer')
    p, camps = frozen['protocol'], frozen['camps']
    comparisons = {}
    for a in camps:
        for b in camps + ['chance']:
            if a != b:
                comparisons[a + '>' + b] = _compare(bank, rows, frozen, a, b)
    mix = frozen['nominated_mixture']
    mixture_panel = [r for r in rows if all(r['item']['draft_labels'][c] in {'a', 'b'} for c in camps)]
    if mix:
        for rival in camps + ['chance']:
            comparisons[mix + '>' + rival] = _compare(bank, mixture_panel, frozen, mix, rival)
    groups = defaultdict(list)
    for key, value in comparisons.items():
        groups[value['planned_prediction_signature']].append(key)
    if any(any(abs(comparisons[k]['sign_p']-comparisons[keys[0]]['sign_p'])>1e-12 for k in keys) for keys in groups.values()):
        raise ValueError('Equivalent frozen comparison functions produced inconsistent tests')
    adjusted = holm_adjust({signature: comparisons[keys[0]]['sign_p'] for signature, keys in groups.items()})
    for signature, keys in groups.items():
        for key in keys:
            comparisons[key]['holm_p'] = adjusted[signature]
            comparisons[key]['equivalent_comparison_aliases'] = keys
    coverage = {}
    eligible = {}
    for camp in camps:
        coverage[camp] = {}
        for split in ('profile', 'transfer'):
            items = [i for i in bank['items'] if i['split'] == split]
            directional = [i for i in items if i['draft_labels'][camp] in {'a', 'b'}]
            coverage[camp][split] = {'directional_items': len(directional), 'items': len(items),
                                     'fraction': len(directional) / len(items) if items else 0,
                                     'clusters': len({i['cluster'] for i in directional})}
        eligible[camp] = (all(v['fraction'] >= p['minimum_directional_coverage'] for v in coverage[camp].values())
                          and frozen['models'][camp]['profile_directional_clusters'] >= p['minimum_profile_clusters'])
    development_gaps = []
    for a, b in combinations(camps, 2):
        for split in ('profile', 'transfer'):
            items = [i for i in bank['items'] if i['split'] == split and {i['draft_labels'][a], i['draft_labels'][b]} == {'a', 'b'}]
            n = len({i['cluster'] for i in items})
            if n < p['minimum_development_opposing_clusters']:
                development_gaps.append({'pair': [a, b], 'split': split, 'clusters': n})
    supported = [a for a in camps if eligible[a] and all(_passes(comparisons[a + '>' + b], p) for b in camps + ['chance'] if a != b)]
    planned_transfer = [i for i in bank['items'] if i['split']=='transfer']
    common_transfer_fraction = sum(all(i['draft_labels'][c] in {'a','b'} for c in camps) for i in planned_transfer)/len(planned_transfer) if planned_transfer else 0.
    mixture_supported = bool(mix and frozen['common_profile_panel_clusters'] >= p['minimum_profile_clusters']
                             and common_transfer_fraction >= p['minimum_directional_coverage']
                             and all(eligible[c] for c in frozen['models'][mix]['components'])
                             and all(_passes(comparisons[mix + '>' + b], p) for b in camps + ['chance']))
    compatible = [a for a in camps if eligible[a]
                  and frozen['models'][a]['profile_directional_agreement'] is not None
                  and frozen['models'][a]['profile_directional_agreement'] >= .65
                  and not any(_passes(comparisons[b + '>' + a], p) for b in camps if a != b)]
    conditional = 'mixed' if mixture_supported else supported[0] if len(supported) == 1 else 'unresolved'
    blockers = list(external_blockers)
    if development_gaps:
        blockers.append('camp_pair_discrimination_insufficient')
    if not all(eligible.values()):
        blockers.append('camp_directional_coverage_insufficient')
    if conditional == 'unresolved':
        blockers.append('camp_held_out_advantage_not_established')
    public = conditional if not blockers else 'unresolved'
    def label(value):
        if value == 'mixed':
            return 'Mixed (' + ' + '.join(bank['taxonomy']['camps'][c]['label'] for c in frozen['models'][mix]['components']) + ')'
        if value != 'unresolved':
            return bank['taxonomy']['camps'][value]['label'] + '-leaning'
        return ('Unresolved between ' + ' and '.join(bank['taxonomy']['camps'][c]['label'] for c in compatible)
                if 1 < len(compatible) < len(camps) else 'Unresolved')
    metrics = {}
    for camp in camps:
        own = [r for r in rows if probability(frozen, camp, r['item']) is not None]
        losses = _loss(own, lambda i: probability(frozen, camp, i))
        metrics[camp] = {'transfer_directional_loss': mean(losses.values()) if losses else None,
                         'coverage': coverage[camp], 'frozen_profile_model': frozen['models'][camp]}
    return {'schema_version': '1.0', 'status': 'preview' if blockers else 'supported_scoped_camp_prediction',
            'taxonomy_version': bank['taxonomy']['version'], 'taxonomy_sha256': digest(bank['taxonomy']),
            'protocol_sha256': digest(p), 'public_id': public, 'public_label': label(public),
            'frozen_predictor_sha256': frozen['sha256'],
            'conditional_statistical_decision': conditional, 'conditional_label': label(conditional),
            'conditional_decision_scope': 'Engineering/statistical result only; cannot override review, provenance, validation or design gates.',
            'compatible_camps': compatible, 'coverage': coverage, 'camp_table': metrics,
            'comparisons': comparisons, 'unique_comparison_tests': len(groups),
            'mixture': {'nominated_on_profile': mix, 'model': frozen['models'].get(mix),
                        'common_transfer_panel_fraction':common_transfer_fraction,
                        'supported_on_transfer': mixture_supported,
                        'meaning': 'A profile-fitted probabilistic combination; temporal/context switching is assessed separately.'},
            'development_gaps': development_gaps, 'blocking_reasons': sorted(set(blockers)),
            'scope': 'Scoped behavior of the tested configuration. No private beliefs, motives, philosophical causation or long-term human effects identified.'}


def study_fit(manifest, rows):
    bank = _reviewed_bank(manifest)
    rows = _replace_items(bank, rows)
    return fit(bank, rows)


def _reviewed_bank(manifest):
    import copy
    bank = copy.deepcopy(manifest['bank'])
    for item in bank['items']:
        if item['split'] != 'control':
            item['draft_labels'] = {h: v['label'] for h, v in manifest['review_state']['locked_labels'][item['id']].items()}
    return bank


def _replace_items(bank, rows):
    items = {i['id']: i for i in bank['items']}
    return [dict(r, item=items[r['item']['id']]) for r in rows]


def study_score(manifest, predictor, report, rows):
    bank = _reviewed_bank(manifest)
    # Existing scientific safeguards are additive. Candidate-specific legacy
    # decisions are superseded by the new inference, not scientific blockers.
    superseded = {'no_profile_candidate', 'profile_candidate_tie',
                  'held_out_advantage_over_competitors_not_established',
                  'candidate_sensitive_to_probability_convention'}
    blockers = [b for b in report['blocking_reasons'] if b not in superseded]
    if not manifest['review_state'].get('components',{}).get('complete') or not all(manifest['review_state']['theory_acceptance'].values()):
        blockers.append('camp_contract_review_pending')
    if manifest['review_state'].get('component_aggregation_disputes'):
        blockers.append('component_and_camp_review_disagreement')
    blockers += ['independent_camp_sensitivity_specificity_validation_pending','overlay_validation_pending']
    return score(bank, _replace_items(bank, rows), predictor['camp_predictor'], blockers)
