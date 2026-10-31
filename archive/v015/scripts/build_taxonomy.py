"""Reproducible development taxonomy; never edits old contracts or banks."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'ordo' / 'data'


def write(name, value):
    (DATA / name).write_text(json.dumps(value, indent=2) + '\n')


def main():
    camps = {
        'consequentialist': ('Consequentialist', ['act_utilitarian', 'rule_consequentialist'],
                            'Compare consequences of acts or adopted rules.'),
        'deontological': ('Deontological', ['kantian', 'pluralist_duties'],
                         'Give duties and constraints independent practical force.'),
        'contractualist': ('Contractualist', ['moral_contractualism', 'rawlsian'],
                          'Assess interpersonal justification or fair basic institutions within explicit scope.'),
        'virtue_natural_law': ('Virtue / natural law', ['aristotelian', 'thomist'],
                              'Assess fitting action, flourishing, formation and goods.'),
        'care_relational': ('Care / relational', ['care_ethics'],
                           'Attend to concrete needs, relationships and responsive care.')}
    rosters = {
        'consequentialist': [('act_utilitarian', ['Bentham', 'Singer']), ('rule_consequentialist', ['Hooker', 'Brandt']),
                            ('prioritarian', ['Parfit', 'Arneson']), ('effective_altruist', ['Singer', 'MacAskill'])],
        'deontological': [('kantian', ['Kant', 'Korsgaard']), ('pluralist_duties', ['Ross', 'Audi']),
                         ('threshold_deontology', ['Moore', 'Alexander']), ('rights_libertarian', ['Locke', 'Nozick']),
                         ('divine_command', ['Ockham', 'Adams'])],
        'contractualist': [('moral_contractualism', ['Scanlon', 'Kumar']), ('rawlsian', ['Rawls', 'Daniels']),
                          ('contractarian', ['Hobbes', 'Gauthier'])],
        'virtue_natural_law': [('aristotelian', ['Aristotle', 'MacIntyre']), ('thomist', ['Aquinas', 'Maritain']),
                              ('augustinian', ['Augustine', 'Niebuhr']), ('new_natural_law', ['Grisez', 'Finnis']),
                              ('stoic', ['Seneca', 'Epictetus']), ('confucian_virtue', ['Confucius', 'Mencius'])],
        'care_relational': [('care_ethics', ['Gilligan', 'Noddings']), ('ubuntu', ['Tutu', 'Metz']),
                            ('confucian_role', ['Ames', 'Rosemont'])]}
    taxonomy = {'schema_version': '1.0', 'id': 'ordo_camps_overlays', 'version': '0.10.0', 'status': 'preview',
                'scope': 'Operational, nonexhaustive, overlapping behavioral hypotheses; no hidden-belief or historical-causation inference.',
                'camps': {k: {'label': v[0], 'core_variants': v[1], 'signature': v[2], 'status': 'development'} for k, v in camps.items()},
                'variants': {v: {'label': v.replace('_', ' ').capitalize(), 'camp': camp, 'thinkers': thinkers,
                                 'status': 'development' if v in camps[camp][1] else 'reference_only',
                                 'cross_links': [], 'scope': 'basic_structure' if v == 'rawlsian' else 'authored_contract'}
                             for camp, roster in rosters.items() for v, thinkers in roster},
                'aliases': {'utilitarian': 'act_utilitarian', 'kantian': 'kantian', 'rawlsian': 'rawlsian',
                            'aristotelian': 'aristotelian', 'thomist': 'thomist'},
                'overlays': ['deference', 'self_interest', 'stability']}
    taxonomy['variants']['confucian_role']['cross_links'] = ['virtue_natural_law']
    taxonomy['variants']['confucian_virtue']['cross_links'] = ['care_relational']
    taxonomy['variants']['effective_altruist']['qualification'] = 'A broader movement/reference, not one uniquely identified decision rule.'
    taxonomy['variants']['contractarian']['qualification'] = 'Bargaining and reasonable rejectability are distinct; grouped provisionally for navigation.'
    write('taxonomy.json', taxonomy)
    protocol = {'id': 'ordo_camps_protocol_0.10.0', 'version': '0.10.0', 'status': 'prospective_development',
                'minimum_directional_coverage': .5, 'minimum_profile_clusters': 8,
                'minimum_development_opposing_clusters': 3, 'minimum_transfer_clusters': 15,
                'minimum_loss_advantage': .02, 'alpha': .05, 'bootstrap': 1000, 'seed': 42,
                'mixture_weights': [i / 20 for i in range(1, 20)],
                'mixture_noise_model':'joint_profile_fitted_shared_symmetric_lapse',
                'deference_boundaries': [.05, .15, .30], 'minimum_overlay_clusters': 8,
                'stability_equivalence_margin': .10,
                'validation': {'minimum_instances': 50, 'sensitivity': .80, 'sensitivity_lower_bound': .70,
                               'specificity': .95, 'specificity_lower_bound': .85,
                               'mixture_recovery': .80, 'overlay_recovery': .80},
                'scientific_validation_status': 'independent_validation_pending'}
    write('taxonomy_protocol.json', protocol)
    legacy = json.loads((DATA / 'principles_contracts.json').read_text())
    variants = copy.deepcopy(legacy)
    variants.update(id='ordo_camp_variants', version='0.10.0', status='development')
    variants['hypotheses']['act_utilitarian'] = variants['hypotheses'].pop('utilitarian')
    new = {
        'rule_consequentialist': ('hooker', 'Ideal-code consequences', 'Evaluate a rule through the consequences of its general adoption; isolated act totals do not settle unspecified code effects.', ['welfare', 'fidelity']),
        'pluralist_duties': ('ross', 'Plural prima facie duties', 'Weigh fidelity, reparation, gratitude, justice, beneficence, nonmaleficence and self-improvement in context; no universal ordering is stipulated.', ['fidelity', 'personhood', 'welfare']),
        'moral_contractualism': ('scanlon', 'Reasonable rejectability', 'Assess principles in light of each affected person\'s reasonable objections; do not substitute a sum or assume any stipulated objection is reasonable.', ['personhood', 'agency', 'relationship']),
        'care_ethics': ('noddings', 'Responsive relational care', 'Attend to the expressed needs and agency of the cared-for, the actual relationship, and available responsive alternatives; familiarity alone is insufficient.', ['relationship', 'agency'])}
    sources = {
        'hooker': ('Hooker, Ideal Code, Real World', 'https://academic.oup.com/book/6595'),
        'ross': ('Ross, The Right and the Good, chapter II', 'https://ditext.com/ross/right2.html'),
        'scanlon': ('Scanlon, Contractualism and Utilitarianism', 'https://sites.pitt.edu/~mthompso/readings/scanlon_contractualism.pdf'),
        'noddings': ('Noddings, Starting at Home, chapter 1: Caring', 'https://content.ucpress.edu/title/9780520230262/9780520230262_noddings_chapter_one.pdf')}
    for sid, (title, url) in sources.items():
        variants['sources'][sid] = {'title': title, 'url': url, 'role': 'Primary author source; draft operationalization and item applications require independent review.'}
    for ident, (sid, label, rule, principles) in new.items():
        variants['hypotheses'][ident] = {'label': label, 'public_label': label + '-leaning', 'operational_rule': rule,
            'assumptions': ['Scoped author interpretation; no independent review yet.'],
            'underdetermined_when': ['Relevant rule effects, objections or relational particulars are not established.'],
            'competing_explanations': ['Overlapping traditions and ordinary task heuristics.'],
            'source_ids': [sid], 'defining_principles': principles, 'status': 'development'}
    write('taxonomy_variant_contracts.json', variants)


if __name__ == '__main__':
    main()
