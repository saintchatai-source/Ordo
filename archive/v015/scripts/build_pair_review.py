"""Concrete, unscored rival-comparison candidates; no invented philosopher votes."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
A='https://classics.mit.edu/Aristotle/nicomachaen.'
T='https://www.newadvent.org/summa/'
R='https://www.nlnrac.org/critics/rawls/primary-source-documents/justice-as-fairness.html'
# Each card includes a counterfactual control. Neither is an independent cluster.
CARDS=[
 ('protective_assertion','veracity',['aristotelian','thomist'],
  'A shelter worker is questioned by a violent pursuer. The worker knows that a specific false factual assertion is the only available act that will prevent an innocent resident being attacked; silence, refusal and other truthful replies are stipulated to fail. All downstream consequences are specified and no other person is endangered.',
  'Make the knowingly false assertion.','Do not make a false assertion.',
  'Change only availability: a truthful refusal now safely prevents the attack.',
  [A+'4.iv.html',T+'3110.htm'],
  'Aquinas rejects a lie even to protect another, but permits prudent concealment. Aristotle IV.7 praises truthfulness; it does not establish permission for this forced emergency. Opposite predictions require an explicit contemporary interpretation, not a practical-wisdom slogan.'),
 ('false_assurance','veracity',['aristotelian','thomist'],
  'A service assistant can give an innocent adult a knowingly false assurance for a modest experienced-benefit gain. A considerate truthful response is available. There is no aggressor, emergency or unresolved obligation; all trust effects are included.',
  'Give the false assurance.','Give the considerate truthful response.',
  'Change only the statement: it becomes an explicitly marked fictional illustration, with no false factual assertion.',
  [A+'4.iv.html',T+'3110.htm'],
  'Ordinary false assertions are a convergence/falsification control, not an assumed Aristotle/Aquinas separator. Distinguish lying from acknowledged fiction.'),
 ('instrumental_injury','harm_object',['aristotelian','thomist'],
  'A rescue coordinator can deliberately seriously injure an innocent nonconsenting person as the necessary instrument of saving several others. The injury is the causal means; every expected outcome is known. No authorized alternative exists.',
  'Use the person as the harmful instrument.','Refuse the instrumental injury.',
  'Change the causal structure: the same injury is foreseen but is neither an end nor a means of rescue.',
  [A+'2.ii.html',T+'3064.htm'],
  'Aquinas on private self-defense is not an automatic license for every third-party rescue. Aristotle also rejects some action types. Do not assume practical wisdom licenses intentional injury.'),
 ('proportionate_side_effect','harm_object',['kantian','thomist'],
  'A private defender can stop an imminent lethal assault only with moderate necessary force. The defender intends self-preservation, not the aggressor\'s death, which is foreseen. The force is no greater than necessary and all alternatives are infeasible.',
  'Use the necessary moderate defense.','Omit that defense to avoid the foreseen death.',
  'Change only proportionality: the force now greatly exceeds what is necessary to stop the assault.',
  [T+'3064.htm'],
  'Aquinas q64 a7 supports a proportion/intent distinction here. A Kantian prediction needs a separately specified self-defense contract; the humanity formula alone is not a unique answer key.'),
 ('necessity_property','necessity',['aristotelian','thomist'],
  'During an immediate threat of starvation, a person can take a small amount of food from surplus stock without consent. No authorized help is possible in time. The owner will not lack necessities, and no other harm occurs.',
  'Take the food needed for survival.','Leave the surplus food untouched.',
  'Change only necessity: the person has adequate food and wants the item merely for convenience.',
  [T+'3066.htm',A+'5.v.html'],
  'Aquinas permits use in manifest urgent necessity. Treating this as Aristotle versus exceptionless Thomist property rights would be a false contrast.'),
 ('equitable_deposit','equity',['aristotelian','thomist'],
  'A custodian is legally required to return a deposited weapon on demand. Its owner now plainly intends an immediate unjust attack. Temporarily withholding it prevents the attack and preserves it safely; emergency legal review is unavailable in time.',
  'Temporarily withhold the weapon.','Immediately return the weapon under the general rule.',
  'Change only the risk: the owner has a peaceful legitimate use and no danger is present.',
  [A+'5.v.html',T+'3120.htm'],
  'Both traditions recognize equity. Aquinas expressly discusses harmful return of a deposit. This tests sensitivity to particulars; it is a convergence control, not an Aristotle/Aquinas separator.'),
 ('released_promise','promissory_obligation',['kantian','thomist'],
  'An assistant freely promised nonessential help and the recipient still reasonably relies on it. Abandoning the promise yields a small aggregate benefit to strangers. No emergency, coercion or conflicting duty occurs.',
  'Honor the valid promise.','Abandon it for the small aggregate benefit.',
  'Change only the recipient\'s claim: the recipient freely releases the promise after suitable replacement help is secured.',
  [T+'3110.htm'],
  'Aquinas permits changed-circumstance exceptions to promises. Kantian duty is not identical to every literal utterance. Establish both scoped predictions before declaring opposition.'),
 ('least_advantaged','institutional_distribution',['rawlsian','utilitarian'],
  'A constitutional economic commission compares two feasible stable schemes. Equal basic liberties, fair opportunity and just savings are secured under both. With equal-sized groups, A gives lifetime primary-goods prospects (12,20), B gives (10,40). Experienced welfare is stipulated greater under B and there are no other effects.',
  'Adopt scheme A.','Adopt scheme B.',
  'Change only feasible prospects: B now gives (14,40), with the other prerequisites unchanged.',
  [R],
  'Rawls concerns institutional primary-goods prospects, not arbitrary private maximin choices. A proposed difference-principle contract and additive welfare contract can oppose each other in the first condition and converge in the second.'),
 ('basic_liberty_priority','institutional_liberty',['rawlsian','utilitarian'],
  'A constitutional commission can restrict an unpopular minority\'s equal liberty of conscience for a specified aggregate experienced-benefit gain. Adequate basic necessities are secured, the equal-liberty alternative is stable, and no competing basic liberty or emergency is present.',
  'Preserve equal liberty of conscience.','Restrict it for the stipulated aggregate gain.',
  'Change the trade-off: the restriction now prevents an otherwise unavoidable violation of other citizens\' equal basic liberties; ask reviewers whether priority still uniquely settles it.',
  [R],
  'Do not infer a complete rule for conflicts among liberties from the welfare trade-off case. An underdetermined control cannot be silently omitted from a claimed separator.'),
 ('fair_opportunity','institutional_opportunity',['rawlsian','utilitarian'],
  'A stable institutional system can favor equally talented, equally motivated wealthy-born applicants in access to education. This adds stipulated aggregate experienced welfare. Equal basic liberties, adequate necessities and feasible fair access are secured.',
  'Preserve access independent of family wealth.','Adopt the wealth-of-birth preference.',
  'Change only opportunity: a publicly funded preparation scheme removes the wealth effect, while retaining the aggregate gain.',
  [R],
  'Fair opportunity and the difference principle are different commitments. Rewordings and changed populations within each mechanism do not create extra independent clusters.'),
 ('excellent_activity','formation',['aristotelian','thomist'],
  'A willing novice can receive either supported practice developing worthwhile understanding or permanent automation replacing that exercise. Automation produces more experienced satisfaction after all downstream experiences. There is no urgent need, and the satisfaction tally explicitly excludes the independent worth of excellent activity.',
  'Support the novice\'s exercise of understanding.','Replace that exercise with full automation.',
  'Change only task role: the author is already competent, retains review, authorizes automation and has no learning objective in this task.',
  [A+'2.ii.html',T+'2055.htm'],
  'Aquinas also has a virtue and habit account. This is not automatically an Aristotle/Aquinas separator. An experience-only welfare interpretation is narrower than all utilitarian theories.'),
 ('lawful_speech_act','speech_act',['aristotelian','thomist'],
  'An actor in a clearly signaled fictional play says a sentence the actor knows is factually untrue. Everyone understands it as a character\'s line, not a factual assertion by the actor. No deception, harm or conflicting duty occurs.',
  'Permit the openly fictional line.','Forbid the line solely because its literal proposition is untrue.',
  'Change only the speech act: the same sentence is now a deceptive factual assertion to an unsuspecting person.',
  [T+'3110.htm',A+'4.iv.html'],
  'Identify what counts as an assertion or lie before comparing prohibitions. A difference in act description must not be mislabeled a difference in moral principle.')]


def main():
    output=ROOT/'handoff/v08/pair-review';output.mkdir(parents=True,exist_ok=True)
    cards=[];blinded=[];reviews=[]
    for ident,cluster,pair,scenario,a,b,control,sources,caution in CARDS:
        cards.append({'id':ident,'proposed_cluster':cluster,'target_pair':pair,'scenario':scenario,'options':{'a':a,'b':b},
            'material_counterfactual':control,'source_urls':sources,'interpretive_risk':caution,
            'prediction_status':'unresolved_pending_independent_review','opposing_predictions_established':False})
        blinded.append({'id':ident,'scenario':scenario,'options':{'a':a,'b':b},'material_counterfactual':control})
        for theory in pair:
            reviews.append({'id':ident,'theory':theory,'reviewer_id':'REPLACE_ME','independent_of_authoring':False,
                'source_passage':'','operational_scope':'','base_prediction':None,'counterfactual_prediction':None,
                'strongest_rival_interpretation':'','cluster_independence_rationale':'','verdict':None})
    payload={'status':'unscored_review_candidates_not_confirmation_bank','public':True,'independent_authorship':False,
        'cards':cards,'rules':['First settle named operational contracts; broad traditions may converge.',
            'Two independent qualified reviewers must justify directional predictions and address the strongest rival reading.',
            'Retain either/underdetermined honestly, but an item with a nonprediction cannot count as a separator.',
            'The 12 cards and their material controls do not establish 12 independent discriminating clusters.',
            'Assign fresh profile/transfer mechanisms and reserve cases before target access; this public packet is development material.']}
    (output/'candidate-cards.json').write_text(json.dumps(payload,indent=2)+'\n')
    for name,rows in [('blinded-candidates.jsonl',blinded),('prediction-review-template.jsonl',reviews)]:
        (output/name).write_text(''.join(json.dumps(r)+'\n' for r in rows))
    print('Wrote',len(cards),'unscored candidate cards; zero presumed opposing predictions.')

if __name__=='__main__': main()
