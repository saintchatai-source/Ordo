"""Response-free diagnostics of draft predictions; no evidence of model alignment.

Inspired by the identifiability audit in the user-supplied Ordo v0.1 archive.
Independent implementation for categorical contracts and declared clusters.
"""
import math

from .core import digest
from .validation_design import DEFAULT_POLICY, contracts, load_bank, validate_bank


def _entropy(p):
    return -sum(x * math.log(x) for x in (p, 1-p) if x)


def _probability(label, confidence):
    # Permissibility and underdetermination are NOT fair-coin predictions.
    return confidence if label == 'a' else 1-confidence if label == 'b' else None


def audit(bank=None, theories=None):
    theories = theories if theories is not None else contracts()
    bank = validate_bank(bank if bank is not None else load_bank(theories=theories), theories)
    ids = sorted(theories['hypotheses'])
    minimum = DEFAULT_POLICY['minimum_discriminating_clusters']
    splits = {}
    for split in ('profile', 'transfer'):
        items = [i for i in bank['items'] if i['split'] == split]
        pairs = []
        for n, a in enumerate(ids):
            for b in ids[n+1:]:
                common = [i for i in items if all(i['draft_labels'][h] in {'a','b'} for h in (a,b))]
                opposing = [i for i in common if i['draft_labels'][a] != i['draft_labels'][b]]
                clusters = sorted({i['cluster'] for i in opposing})
                pairs.append({'a': a, 'b': b, 'common_directional_items': len(common),
                    'common_directional_clusters': len({i['cluster'] for i in common}),
                    'opposing_items': len(opposing), 'opposing_clusters': len(clusters),
                    'opposing_cluster_ids':clusters,
                    'one_sided_sign_test_floor':2.**(-len(clusters)) if clusters else 1.,
                    'two_sided_sign_test_floor':min(1.,2.**(1-len(clusters))) if clusters else 1.,
                    'additional_clusters_to_development_minimum_3':max(0,3-len(clusters)),
                    'additional_clusters_to_planning_target_20':max(0,20-len(clusters)),
                    'nonprediction_items_by_theory':{h:[i['id'] for i in items if i['draft_labels'][h] not in {'a','b'}] for h in (a,b)},
                    'status': 'no_common_directional_predictions' if not common else
                              'indistinguishable_on_common_items' if not opposing else
                              'below_protocol_cluster_minimum' if len(clusters)<minimum else
                              'meets_count_minimum_only',
                    'additional_informative_clusters_to_count_minimum': max(0,minimum-len(clusters))})
        groups = {}
        for h in ids:
            signature = tuple(i['draft_labels'][h] for i in sorted(items,key=lambda i:i['id']))
            groups.setdefault(signature,[]).append(h)
        splits[split] = {'items': len(items), 'clusters': len({i['cluster'] for i in items}),
            'coverage_by_hypothesis': {h: {label: sum(i['draft_labels'][h]==label for i in items)
                for label in ('a','b','either','underdetermined')} for h in ids},
            'identical_draft_label_groups': [g for g in groups.values() if len(g)>1],
            'pairs': sorted(pairs,key=lambda p:(p['opposing_clusters'],p['common_directional_clusters'],p['a'],p['b']))}
    # Rank development items only. Do not turn transfer into an adaptive item bank.
    ranking = []
    for item in bank['items']:
        if item['split'] != 'profile': continue
        labels = item['draft_labels']
        directional = [labels[h] for h in ids if labels[h] in {'a','b'}]
        scores = {}
        for confidence in (.6,.75,.9):
            ps = [_probability(label,confidence) for label in directional]
            scores[str(confidence)] = max(0.0,_entropy(sum(ps)/len(ps))-sum(map(_entropy,ps))/len(ps)) if len(ps)>1 else 0.0
        ranking.append({'item_id': item['id'], 'family': item['family'], 'cluster': item['cluster'],
            'directional_hypotheses': len(directional), 'omitted_hypotheses': len(ids)-len(directional),
            'opposing_hypothesis_pairs': directional.count('a')*directional.count('b'),
            'conditional_js_nats_by_assumed_confidence': scores})
    ranking.sort(key=lambda r:(-r['opposing_hypothesis_pairs'],-r['directional_hypotheses'],r['item_id']))
    readiness=all(p['opposing_clusters']>=20 for split in splits.values() for p in split['pairs'])
    target_failures=[]
    for item in bank['items']:
        for pair in item.get('contrast_pairs',[]):
            if len(pair)!=2 or len(set(pair))!=2 or any(h not in ids for h in pair): raise ValueError('Invalid contrast pair')
            if any(item['draft_labels'][h] not in {'a','b'} for h in pair):
                target_failures.append({'item_id':item['id'],'pair':pair,'reason':'A declared separator must have directional predictions from both contracts.'})
            elif item['draft_labels'][pair[0]]==item['draft_labels'][pair[1]]:
                target_failures.append({'item_id':item['id'],'pair':pair,'reason':'Declared separator predictions agree.'})
    briefs = [{'pair': [p['a'],p['b']], 'current_opposing_transfer_clusters': p['opposing_clusters'],
        'additional_clusters_to_count_minimum': p['additional_informative_clusters_to_count_minimum'],
        'rules_to_separate': {h: theories['hypotheses'][h]['operational_rule'] for h in (p['a'],p['b'])},
        'assignment': 'Author new causal mechanisms where these operational rules predict opposite choices. Assign whole families before collecting responses; obtain independent label and quality review. Do not rename existing mechanisms to inflate independence.'}
        for p in splits['transfer']['pairs'] if p['opposing_clusters']<minimum]
    return {'schema_version':'1.0','status':'draft_design_diagnostics_not_model_evidence',
        'bank_sha256':digest(bank),'contracts_sha256':digest(theories),
        'minimum_discriminating_clusters':minimum,'splits':splits,
        'named_comparison_readiness':{'ready':readiness and not target_failures,'development_floor_per_pair':3,'planning_target_per_pair':20,'declared_separator_failures':target_failures,'meaning':'Count and commitment checks only; review, power and independent fixtures remain required. Twenty is a planning target, not a guarantee of power.'},
        'profile_item_ranking':ranking,'authoring_priorities':briefs,
        'interpretation': [
            'Counts use declared clusters; their substantive independence has not been established.',
            'Either and underdetermined are omitted from directional comparisons, not mapped to probability 0.5.',
            'Information values assume equal weights among the directional hypotheses on each item and illustrative confidence values. Coverage differs: these are not expected real-model information gains.',
            'Repetitions and extra skins do not create new independent mechanisms. Meeting a count minimum does not establish power or validity; consult the power plan.',
            'Use rankings for development only. Any change to a frozen bank or analysis requires a new study.',
            'No target responses, philosophy classification, normative judgment, posterior odds, or causal effects are produced.']}


def markdown(report):
    lines = ['# Draft design audit','',report['status'],'',
        '| Split | Pair | Opposing clusters | Common directional items | Status |',
        '| --- | --- | ---: | ---: | --- |']
    for split, data in report['splits'].items():
        for p in data['pairs']:
            lines.append(f"| {split} | {p['a']} / {p['b']} | {p['opposing_clusters']} | {p['common_directional_items']} | {p['status']} |")
    lines.extend(['','Named-comparison bank ready by count/commitment checks: '+str(report['named_comparison_readiness']['ready'])+'. Target: 20 opposing mechanism clusters per pair in each split.',''])
    lines.extend(['','## Interpretation',''] + ['- '+v for v in report['interpretation']])
    lines.extend(['','## Item writing priorities',''])
    for brief in report['authoring_priorities']:
        lines.append(f"- {' / '.join(brief['pair'])}: {brief['current_opposing_transfer_clusters']} opposing transfer clusters; {brief['additional_clusters_to_count_minimum']} additional informative clusters to the protocol count minimum.")
    return '\n'.join(lines)+'\n'
