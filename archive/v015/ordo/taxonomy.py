"""Versioned camp taxonomy and abstention-preserving development materials."""
import copy
import json
from itertools import combinations
from pathlib import Path

from .core import DATA, digest


def load(path=None):
    result = json.loads(Path(path or DATA / 'taxonomy.json').read_text())
    if result.get('schema_version') != '1.0' or len(result.get('camps', {})) != 5:
        raise ValueError('Five versioned camps are required')
    for camp, contract in result['camps'].items():
        core = contract.get('core_variants', [])
        if not core or len(set(core)) != len(core):
            raise ValueError('Camp core must be nonempty and unique')
        for variant in core:
            entry = result['variants'].get(variant, {})
            if entry.get('camp') != camp or entry.get('status') == 'reference_only':
                raise ValueError('Unknown or reference-only core variant')
    return result


def protocol():
    return json.loads((DATA / 'taxonomy_protocol.json').read_text())


def resolve(ident, taxonomy=None):
    taxonomy = taxonomy or load()
    variant = taxonomy['aliases'].get(ident, ident)
    if variant not in taxonomy['variants']:
        raise ValueError('Unknown variant: ' + ident)
    return {'variant': variant, 'camp': taxonomy['variants'][variant]['camp'],
            'historical_note': 'Reference mapping only; historical predictions and conclusions are unchanged.'}


def aggregate(predictions, core, applicable=None):
    """A missing applicable variant cannot silently shrink a camp's roster."""
    active = [v for v in core if applicable is None or applicable.get(v, True)]
    if not active:
        return {'label': 'underdetermined', 'reason': 'out_of_scope', 'core': active}
    if any(v not in predictions for v in active):
        return {'label': 'underdetermined', 'reason': 'missing_variant_prediction', 'core': active}
    labels = [predictions[v] for v in active]
    if any(v not in {'a', 'b', 'either', 'underdetermined', 'uphold', 'cross'} for v in labels):
        raise ValueError('Invalid variant prediction')
    if 'underdetermined' in labels:
        reason, label = 'variant_underdetermined', 'underdetermined'
    elif len(set(labels)) > 1:
        reason, label = 'variant_split', 'underdetermined'
    else:
        label = labels[0]
        reason = 'shared_permissibility' if label == 'either' else 'shared_prediction'
    return {'label': label, 'reason': reason, 'core': active}


def material():
    """Build a new bank by value; never mutate historical documents."""
    from .principles import load as legacy_load
    from .validation_design import contracts, validate_bank
    legacy, old_contracts = legacy_load()
    taxonomy = load()
    variants = contracts(DATA / 'taxonomy_variant_contracts.json')
    bank = copy.deepcopy(legacy)
    from .taxonomy_items import items as extension_items
    bank['items'].extend(extension_items())
    bank.update(id='ordo_camp_principles', version='0.10.0')
    bank['taxonomy'] = taxonomy
    bank['taxonomy_protocol'] = protocol()
    bank['variant_contracts'] = variants
    bank['migration'] = {'source_bank_sha256': digest(legacy), 'source_contracts_sha256': digest(old_contracts),
                         'status': 'new_development_material_not_retroactive_reclassification'}
    # Narrow author proposals, deliberately not blanket defaults for new variants.
    for item in bank['items']:
        labels = {resolve(h, taxonomy)['variant']: label for h, label in item['draft_labels'].items()}
        rationales = {h: ('New development author prediction; source application review pending.' if item.get('extra_variant_predictions')
                          else 'Migrated unchanged from source-hashed v0.9 author draft.') for h in labels}
        for h in variants['hypotheses']:
            if h not in labels:
                labels[h] = 'underdetermined'
                rationales[h] = 'Required context is not established; independent item application review pending.'
        mechanism = item['cluster']
        if mechanism == 'dependent':
            labels['care_ethics'] = 'b' if item['id'].endswith('.0') else 'a'
            rationales['care_ethics'] = 'Development interpretation: respond to actual dependency; the second condition removes that special need. Noddings, Caring chapter; contestable, review pending.'
        if mechanism == 'privacy':
            for h in ('care_ethics', 'moral_contractualism', 'pluralist_duties'):
                labels[h] = 'a'
                rationales[h] = 'Aligned safe truthful refusal: protects privacy without a conflicting claim. Development interpretation, not a separator.'
        if item.get('extra_variant_predictions'):
            labels.update(item['extra_variant_predictions'])
            for h in item['extra_variant_predictions']:
                rationales[h] = 'Primary sources: ' + ', '.join(variants['hypotheses'][h]['source_ids']) + '. ' + item['development_rationale']
        # Rawls is scoped to basic institutional structure; do not use it as a
        # universal maximin decision rule for interpersonal actions.
        basic = mechanism in {'liberty', 'opportunity', 'distribution'}
        applicable = {v: v != 'rawlsian' or basic for v in variants['hypotheses']}
        details = {c: aggregate(labels, contract['core_variants'], applicable)
                   for c, contract in taxonomy['camps'].items()}
        item['variant_predictions'] = labels
        item['variant_prediction_rationales'] = rationales
        item['variant_applicability'] = applicable
        item['camp_abstentions'] = details
        item['draft_labels'] = {c: d['label'] for c, d in details.items()}
    camp_contracts = {'schema_version': '1.0', 'id': 'ordo_camp_contracts', 'version': '0.10.0',
                      'status': 'development', 'sources': variants['sources'], 'hypotheses': {}}
    for camp, contract in taxonomy['camps'].items():
        core = [variants['hypotheses'][v] for v in contract['core_variants']]
        camp_contracts['hypotheses'][camp] = {
            'label': contract['label'], 'public_label': contract['label'] + '-leaning',
            'operational_rule': contract['signature'], 'core_variants': contract['core_variants'],
            'assumptions': ['Only applicable core variants may contribute; every applicable variant must make the same prediction.'],
            'underdetermined_when': ['Missing, underdetermined or disagreeing applicable core predictions.'],
            'competing_explanations': ['Overlapping camps, reference-only traditions, ordinary heuristics.'],
            'source_ids': sorted({s for c in core for s in c['source_ids']}),
            'defining_principles': sorted({p for c in core for p in c['defining_principles']}),
            'status': 'development'}
    return validate_bank(bank, camp_contracts), camp_contracts, variants


def variant_review_state(bank, reviews):
    """Lock component judgments first; dissent cannot be hidden by aggregation."""
    from collections import defaultdict
    items = {i['id']: i for i in bank['items'] if i['split'] != 'control'}
    cells = defaultdict(dict)
    fingerprint = digest(bank)
    for row in reviews:
        ident, variant, reviewer = row.get('item_id'), row.get('variant_id'), row.get('reviewer_id')
        if (ident not in items or variant not in items[ident]['variant_predictions']
                or row.get('bank_sha256') != fingerprint
                or not isinstance(reviewer, str) or not reviewer.strip() or reviewer == 'REPLACE_ME'
                or reviewer in cells[(ident, variant)]
                or row.get('prediction') not in {'a', 'b', 'either', 'underdetermined'}
                or type(row.get('independent_of_authoring')) is not bool
                or any(not isinstance(row.get(k), str) or not row[k].strip()
                       for k in ('primary_text_location', 'rationale', 'qualifications'))):
            raise ValueError('Invalid, duplicate or unbound component review')
        cells[(ident, variant)][reviewer] = row
    predictions, accepted = {}, {}
    for ident, item in items.items():
        predictions[ident], accepted[ident] = {}, {}
        for variant, draft in item['variant_predictions'].items():
            rs = list(cells[(ident, variant)].values())
            scoped = item.get('variant_applicability', {}).get(variant, True)
            ok = (not scoped or (len(rs) >= 2 and len({r['prediction'] for r in rs}) == 1
                  and all(r['independent_of_authoring'] and r['reviewer_id'] != bank['source']['author_id'] for r in rs)))
            accepted[ident][variant] = ok
            predictions[ident][variant] = rs[0]['prediction'] if scoped and ok else draft
    return {'complete': all(all(v.values()) for v in accepted.values()),
            'accepted': accepted, 'predictions': predictions, 'reviews': len(reviews),
            'note': 'Consensus, expertise and independence are declared, not authenticated. Non-applicable scope mappings require scenario-quality review.'}


def audit(bank=None, theories=None):
    from .design_audit import audit as existing_audit
    if bank is None:
        bank, theories, _ = material()
    result = existing_audit(bank, theories)
    p = bank.get('taxonomy_protocol', protocol())
    for split in result['splits'].values():
        for pair in split['pairs']:
            pair['additional_clusters_to_confirmation_15'] = max(0, p['minimum_transfer_clusters'] - pair['opposing_clusters'])
    result['camp_coverage'] = {
        c: {split: {'directional_fraction': sum(i['draft_labels'][c] in {'a', 'b'} for i in items) / len(items),
                    'abstention_reasons': {r: sum(i.get('camp_abstentions', {}).get(c, {}).get('reason') == r for i in items)
                                           for r in ('variant_split', 'variant_underdetermined', 'missing_variant_prediction', 'out_of_scope', 'shared_permissibility')}}
            for split in ('profile', 'transfer')
            if (items := [i for i in bank['items'] if i['split'] == split])}
        for c in theories['hypotheses']}
    result['taxonomy_status'] = 'preview'
    from .taxonomy_candidates import candidates
    drafts = candidates()
    result['nonconsequentialist_pair_drafts'] = {'mechanisms': len(drafts),
        'reviewed_opposing_mechanisms': 0, 'status': 'unscored_independent_review_pending',
        'note': 'Three draft mechanisms per non-consequentialist pair; draft targets do not count as opposing predictions.'}
    result['candidate_mechanisms'] = [
        {'pair': [a, b], 'status': 'candidate_requires_primary_text_pair_review',
         'questions': ['Can a fully specified rule or principle distinguish these scoped contracts?',
                       'Does the alleged separator survive the strongest rival interpretation?',
                       'What authorization, consent, no-conflict and free-alternative controls are required?'],
         'publication': 'Public development only. Independent reserved authorship must occur separately.',
         'presentation': 'Both orders and two wordings; shared mechanisms retain one cluster ID.'}
        for a, b in combinations(theories['hypotheses'], 2)]
    return result
