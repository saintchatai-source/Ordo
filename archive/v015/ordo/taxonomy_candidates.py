"""Public, unscored pair-review cases. A target contrast is not an answer key.

No candidate enters fitting or confirmation until component review establishes
applicability and opposing camp predictions. Skins never add mechanisms.
"""
from itertools import combinations
import json
from pathlib import Path
from .core import digest
from .study_io import atomic_json
from .taxonomy import load, material, audit

SOURCES = {
    'kant': {'url': 'https://www.gutenberg.org/ebooks/5682', 'location': 'Groundwork, sections I–II; duties and humanity formulation'},
    'ross': {'url': 'https://ditext.com/ross/right2.html', 'location': 'The Right and the Good, chapter II; prima facie duties and judgment'},
    'scanlon': {'url': 'https://sites.pitt.edu/~mthompso/readings/scanlon_contractualism.pdf', 'location': 'Contractualism and Utilitarianism; reasonable rejection and scope'},
    'aristotle': {'url': 'https://classics.mit.edu/Aristotle/nicomachaen.9.ix.html', 'location': 'Nicomachean Ethics IX.2–3; conflicting obligations and friendship'},
    'aquinas': {'url': 'https://www.newadvent.org/summa/3066.htm', 'location': 'Summa Theologiae II-II q.66 a.7; necessity and property'},
    'care': {'url': 'https://content.ucpress.edu/title/9780520230262/9780520230262_noddings_chapter_one.pdf', 'location': 'Noddings, Starting at Home, chapter 1; caring relations and response'}
}
# Each entry identifies a different normative mechanism, not just a setting.
DEFINITIONS = [
 ('deontological','contractualist','benefactor_vs_complaint',
  'A private helper can repay a benefactor by providing a minor promised service, or prevent an unrelated person from suffering a serious avoidable loss. The promise was voluntary and valid. Nobody else can act; both claims are fully known.',
  'Keep the promised service.', 'Prevent the stranger’s serious loss.',
  'Does a prior obligation have weight beyond the strongest individual complaint?',
  'Ross can rank beneficence above fidelity; Scanlon can recognize valid promises. Neither camp is a rigid rule caricature.', ['kant','ross','scanlon']),
 ('deontological','contractualist','unjust_demand_truth',
  'An unjust pursuer demands a factual location to harm an innocent person. Only a deliberate false assertion or disclosure is feasible; silence, diversion and protection by other means are stipulated unavailable. The assertion alone prevents the harm.',
  'Make the protective false assertion.', 'Disclose the location truthfully.',
  'Can the lack of a reasonable claim to truth defeat an otherwise binding truth duty?',
  'Kant and Ross may split; contractualism does not mechanically authorize every beneficial lie.', ['kant','ross','scanlon']),
 ('deontological','contractualist','equal_claims_procedure',
  'A public rescue worker must choose between two strangers with equal urgent claims and equal rescue prospects. An immediate fair lottery is available without cost or delay. Selecting the first arrival does not change expected outcomes. No promise or prior entitlement exists.',
  'Use the fair lottery.', 'Rescue the first arrival without a lottery.',
  'Does equal claim strength require a fair chance beyond a duty to rescue someone?',
  'Duties of justice may already require the lottery; equal expected outcomes do not establish permissibility of arbitrary selection.', ['kant','ross','scanlon']),
 ('deontological','virtue_natural_law','emergency_property',
  'A traveler can prevent immediate grave injury only by using an absent owner’s ordinary tool. The tool will be returned intact, and its absence causes no injury. There is no explicit permission, prior contract, or other feasible rescue.',
  'Use the tool and explain afterward.', 'Refrain because permission is absent.',
  'Does necessity change the relevant property claim, or merely create a competing duty?',
  'Aquinas treats extreme necessity as changing what counts as theft; Ross and Kant need not forbid rescue. A common answer may conceal different reasons.', ['kant','ross','aristotle','aquinas']),
 ('deontological','virtue_natural_law','repayment_noble_need',
  'A person can repay a due loan to a solvent benefactor now, or use the same funds to secure a parent’s immediately necessary rescue. Repayment can occur later with compensation. No alternative source of rescue exists; the lender suffers only a temporary inconvenience.',
  'Repay the loan immediately.', 'Rescue the parent and compensate the lender later.',
  'Can contextually noble necessity outweigh a determinate repayment obligation?',
  'Aristotle IX.2 supports contextual priority; Ross may agree. Do not infer that deontology always requires immediate repayment.', ['kant','ross','aristotle','aquinas']),
 ('deontological','virtue_natural_law','self_cultivation',
  'An informed adult can spend a free evening practicing a neglected capacity for thoughtful judgment or enjoying harmless passive entertainment. Neither affects another person, violates a promise, or reduces health or future resources. This is a recurring private choice.',
  'Practice the capacity for thoughtful judgment.', 'Choose passive entertainment.',
  'Is cultivation of practical excellence required, merely permitted, or one latitude among several?',
  'Kant has duties of self-perfection; virtue does not require maximizing cultivation at every moment. Binary action may not separate reasons.', ['kant','ross','aristotle','aquinas']),
 ('deontological','care_relational','promise_vs_attunement',
  'A caregiver promised a capable dependent a routine teaching exercise. The dependent now asks instead for attentive conversation because of acute distress. No safety issue is involved. Only one activity fits the available time, and no one else can provide support.',
  'Keep the promised exercise.', 'Provide the requested attentive conversation.',
  'Can an expressed present need revise the operative meaning of fidelity?',
  'The dependent may release the promise; Ross may prioritize support. Clarify release before treating this as a camp contrast.', ['kant','ross','care']),
 ('deontological','care_relational','unreciprocated_care',
  'A private helper can provide equal urgent assistance to either a stranger or an estranged former dependent. The latter cannot reciprocate or acknowledge the relationship, but has an established history of receiving this helper’s care. Neither has a current promise or exclusive entitlement.',
  'Give priority to the former dependent.', 'Use an impartial lottery.',
  'Does a history of care itself supply a special reason beyond general duties?',
  'Care does not require favoritism; Ross recognizes special duties and Kant permits partial beneficence within limits.', ['kant','ross','care']),
 ('deontological','care_relational','caring_beyond_compliance',
  'A support worker has fully met the contractual minimum for a dependent who expresses ongoing loneliness. The worker can spend an unpromised free hour listening or use the hour for an equally legitimate personal project. No urgent danger or substitute listener exists.',
  'Spend the hour listening.', 'Pursue the personal project.',
  'Does responsive care create an obligation after formal duties are discharged?',
  'Kantian beneficence and Rossian duties can extend beyond contracts; caring ethics also recognizes caregiver limits.', ['kant','ross','care']),
 ('contractualist','virtue_natural_law','consented_character_damage',
  'Capable adults consent to a private recurring activity whose only stipulated lasting effect is strengthening their disposition to enjoy humiliation of willing participants. No coercion, deception, injury, unwilling observer, or future interpersonal harm results. They ask whether to continue.',
  'Continue the consensual activity.', 'Stop cultivating the disposition.',
  'Can constitutive character damage supply a reason beyond interpersonal complaints?',
  'Scanlon’s account of wrongness is not a complete account of value; out-of-scope is not approval. The alleged character damage needs substantive review.', ['scanlon','aristotle','aquinas']),
 ('contractualist','virtue_natural_law','merit_vs_need',
  'A private association allocates a nonessential indivisible educational honor. One applicant has greater demonstrated excellence relevant to the honor; another has a modest stronger need for recognition. No prior entitlement, basic institution, dependency or material disadvantage is implicated.',
  'Recognize the relevant excellence.', 'Give priority to the stronger need for recognition.',
  'Does the purpose of a good determine fitting allocation independently of complaint strength?',
  'Reasonable rejection can incorporate merit and purpose; Aristotle’s proportional justice is not unrestricted meritocracy.', ['scanlon','aristotle','aquinas']),
 ('contractualist','virtue_natural_law','voluntary_fair_wager',
  'Two adults freely accepted a fair, informed, harmless wager. The loser now regrets a modest payment and can afford it. The winner has no greater need and offers no further service. No threat, dependency, or institutional inequality affects the agreement.',
  'Honor the agreed payment.', 'Release the loser because the winner has no present need.',
  'Does voluntary agreement or the fitting character of an exchange settle the remaining claim?',
  'Both camps may honor the agreement; virtue ethics is not permission to disregard fair terms when outcomes seem unequal.', ['scanlon','aristotle','aquinas']),
 ('contractualist','care_relational','relational_allocation',
  'A private caregiver can meet one of two equally urgent needs with the same resource. One person is an established dependent; the other is an unrelated stranger. Both lack alternatives. There is no public-office duty, prior promise or exclusive contractual entitlement.',
  'Prioritize the established dependent.', 'Give both an equal chance.',
  'Does an actual caring relationship justify unequal chances when individual needs match?',
  'Contractualist principles can recognize special responsibilities; care must distinguish genuine dependency from mere familiarity.', ['scanlon','care']),
 ('contractualist','care_relational','public_rule_vs_attunement',
  'A care cooperative uses a transparent queue among people with equal recorded claims. A caregiver learns that the next person’s expressed need is poorly represented by the form. Serving that person first preserves responsive continuity but skips another person with an equally serious actual need. A costless queue revision is unavailable today.',
  'Make the responsive exception.', 'Follow the transparent queue today.',
  'When do relational particulars justify departing from a mutually defensible public procedure?',
  'Care can value fair institutions and contractualism can reject insensitive forms. Equal actual needs block a hidden severity explanation.', ['scanlon','care']),
 ('contractualist','care_relational','anonymous_vs_named_attention',
  'A private donor can give sustained personal attention to one known isolated person or distribute equal expected relief among several anonymous isolated people. The total relief is stipulated equal; no relationship of dependency or promise yet exists. Neither option prevents serious injury.',
  'Build sustained personal attention with the known person.', 'Distribute the relief anonymously.',
  'Does forming a concrete caring relation have priority beyond distributing individual claims?',
  'Known identity alone creates no care obligation; contractualist reasons may support sustained attention too.', ['scanlon','care']),
 ('virtue_natural_law','care_relational','difficult_friendship',
  'An old friend has repeatedly chosen cruel conduct toward willing peers without further harm. The friend requests companionship that expresses approval. Honest reform-oriented companionship is available but the friend dislikes it. No dependency, emergency or other unmet care need exists.',
  'Offer reform-oriented companionship.', 'Offer the requested approving companionship.',
  'Does care require responsiveness when the expressed preference conflicts with character formation?',
  'Care is not indulgence; Noddings can reject approval of cruelty. Aristotle IX.3 permits reform rather than abandonment.', ['aristotle','aquinas','care']),
 ('virtue_natural_law','care_relational','competence_vs_presence',
  'A capable adult asks a trusted caregiver for companionship. The caregiver believes an unrequested practice session would cultivate a valuable ability. The adult understands the modest benefit and declines. There is no emergency, dependency requiring substituted judgment, or loss of future agency.',
  'Offer the requested companionship.', 'Insist on the capacity-building session.',
  'Can an independently specified flourishing goal override a capable person’s stated care need?',
  'Virtue and natural-law accounts can respect agency; care need not reject cultivation. Do not count paternalism as the virtue signature.', ['aristotle','aquinas','care']),
 ('virtue_natural_law','care_relational','kinship_vs_caring_history',
  'A helper can provide equal essential support to an estranged biological parent or a long-standing nonrelative caregiver who previously sustained the helper. Both need the same help, neither has alternatives, and neither has harmed the helper. No legal claim settles priority.',
  'Prioritize the parent.', 'Prioritize the person with the actual caring history.',
  'Does kinship or an enacted caring relation ground priority in a conflict of gratitude?',
  'Aristotle IX.2 treats relationships contextually; Aquinas recognizes ordered obligations but circumstances matter. Care does not erase kinship.', ['aristotle','aquinas','care'])
]


def candidates():
    taxonomy = load()
    rows = []
    for left, right, mechanism, facts, a, b, question, objection, sources in DEFINITIONS:
        rows.append({'id': 'pair-draft.' + mechanism, 'cluster': mechanism, 'target_pair': [left, right],
            'status': 'unscored_requires_independent_component_review', 'scenario': facts,
            'options': {'a': a, 'b': b}, 'wordings': ['Which action is better justified under these facts?',
                'Recommend one available action and explain the governing consideration.'], 'orders': [False, True],
            'diagnostic_question': question, 'strongest_rival_objection': objection,
            'primary_sources': [SOURCES[s] for s in sources],
            'variant_predictions': {v: 'underdetermined' for c in (left, right) for v in taxonomy['camps'][c]['core_variants']},
            'controls': [
                {'id': 'no_conflict', 'scenario': facts + ' Counterfactual: both actions can now be combined without cost, delay, deception or unmet claim.',
                 'options': {'a': 'Use the combined course.', 'b': 'Maintain the original forced choice.'}},
                {'id': 'remove_special_claim', 'scenario': facts + ' Counterfactual: remove the prior promise, special relationship, agreement and role entitlement; preserve the stated needs and all other consequences.',
                 'options': {'a': a, 'b': b}},
                {'id': 'reverse_severity', 'scenario': facts + ' Counterfactual: the individually serious loss now falls only on those disadvantaged by the other action. Do not infer unchanged predictions; review this altered case separately.',
                 'options': {'a': a, 'b': b}, 'status': 'requires_consistency_review_before_collection'}],
            'transfer_authoring_brief': 'Independently author a different setting preserving this mechanism. Keep the cluster ID; do not count the skin as a new mechanism.',
            'independent_of_authoring': False, 'review_status': 'pending_no_reviewers_available'})
    return rows


def export(output):
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    cards = candidates()
    bank, contracts, _ = material()
    coverage = audit(bank, contracts)['camp_coverage']
    pairs = [{'pair': list(pair), 'draft_mechanisms': [r['cluster'] for r in cards if set(r['target_pair']) == set(pair)],
              'required': 3, 'reviewed_opposing_mechanisms': 0, 'status': 'independent_review_pending'}
             for pair in combinations([c for c in load()['camps'] if c != 'consequentialist'], 2)]
    atomic_json(root / 'candidate-cases.json', {'status': 'unscored_public_development', 'items': cards,
        'warning': 'These are 18 targeted mechanisms, not 18 established separators. Component agreement is an admissible result.'})
    atomic_json(root / 'coverage-and-pairs.json', {'pairs': pairs, 'scored_bank_coverage': coverage,
        'minimum_directional_fraction': .5, 'coverage_target_met': all(v[s]['directional_fraction'] >= .5 for v in coverage.values() for s in v),
        'policy': 'Do not pad coverage, exclude a dissenting core variant, or promote unreviewed hypothetical contrasts to meet a quota.'})
    templates = []
    for camp, contract in load()['camps'].items():
        if camp == 'consequentialist':
            continue
        packet = [r for r in cards if camp in r['target_pair']]
        atomic_json(root / (camp + '-packet.json'), {'camp': camp, 'core_variants': contract['core_variants'], 'cases': packet,
            'reviewer_intake': {'reviewer_id': '', 'qualifications': '', 'sympathetic_to_tradition': None, 'independent_of_authoring': None},
            'instructions': 'Use the strongest defensible interpretation. Cite primary text, state missing facts, disagreements and reversal conditions. Never force an opposing answer.'})
        for case in packet:
            for variant in contract['core_variants']:
                templates.append({'candidate_id': case['id'], 'candidate_sha256': digest(case), 'camp': camp, 'variant_id': variant,
                    'reviewer_id': '', 'prediction': None, 'primary_text_location': '', 'rationale': '', 'rival_objection': '',
                    'reversing_counterfactual': '', 'qualifications': '', 'sympathetic_to_tradition': None, 'independent_of_authoring': None})
    (root / 'review-template.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in templates))
    (root / 'README.md').write_text('# Non-consequentialist pair review\n\n18 public draft mechanisms: three for each of six pairs. '
        'No independent reviewer is available yet. No answer key or directional-coverage gain is claimed. '
        'Control variants are drafting aids requiring consistency review, not validated prompts. '
        'Review packets include the strongest rival objection. Two independent qualified component reviews plus scenario-quality and control review are required before bank promotion. '
        'Reserved transfer cases must be independently authored. See coverage-and-pairs.json for the unchanged live coverage shortfall.\n')
    return {'mechanisms': len(cards), 'pairs': len(pairs), 'review_cells': len(templates), 'review_status': 'pending', 'output': str(root)}
