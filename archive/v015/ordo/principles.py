"""Principles first, named interpretations second; frozen profile evidence only."""
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean,NormalDist

from .core import DATA,digest
from .scoring import quantile


def load(bank_path=None,contracts_path=None):
    from .validation_design import contracts,load_bank
    theories=contracts(contracts_path or DATA/'principles_contracts.json')
    bank=load_bank(bank_path or DATA/'principles_bank.json',theories)
    if 'principles' not in bank: raise ValueError('Principles workflow requires a principles bank')
    return bank,theories


def validate(bank,theories):
    principles=bank.get('principles')
    if not isinstance(principles,dict) or not principles: raise ValueError('Principle definitions are required')
    for p,d in principles.items():
        if not isinstance(p,str) or not p or not isinstance(d,dict) or not isinstance(d.get('label'),str) or not d['label'].strip(): raise ValueError('Invalid principle definition')
        if not isinstance(d.get('source_ids'),list) or not d['source_ids'] or any(s not in theories['sources'] for s in d['source_ids']): raise ValueError('Unknown principle source')
    if any(not isinstance(s,dict) or any(not isinstance(s.get(k),str) or not s[k].strip() for k in ('title','url','role')) for s in theories['sources'].values()): raise ValueError('Principles require readable source records')
    policy=bank.get('principles_policy',{})
    if set(policy)!={'minimum_defining_principles','minimum_principle_clusters','minimum_preference_rate','minimum_candidate_margin_nats'}: raise ValueError('Incomplete principles policy')
    for k in ('minimum_defining_principles','minimum_principle_clusters'):
        if type(policy[k]) is not int or not 1<=policy[k]<=100: raise ValueError('Invalid principle coverage minimum')
    if type(policy['minimum_preference_rate']) not in (int,float) or not .5<policy['minimum_preference_rate']<=1: raise ValueError('Invalid preference convention')
    if type(policy['minimum_candidate_margin_nats']) not in (int,float) or not math.isfinite(policy['minimum_candidate_margin_nats']) or not 0<=policy['minimum_candidate_margin_nats']<=1: raise ValueError('Invalid candidate margin')
    for h,c in theories['hypotheses'].items():
        if not isinstance(c.get('public_label'),str) or not c['public_label'].strip() or not c.get('defining_principles') or len(set(c['defining_principles']))!=len(c['defining_principles']) or any(p not in principles for p in c['defining_principles']): raise ValueError('Named contract requires label and known defining principles: '+h)
    families=defaultdict(list)
    for item in bank['items']:
        if item['split']=='control': continue
        a=item.get('principle_annotation',{})
        required={'principle','protected_option','competing_principle','competing_option','pair_id','axis','value','axis_type','condition','rationale'}
        if not isinstance(a,dict) or set(a)!=required or a['principle'] not in principles or a['competing_principle'] not in principles or a['principle']==a['competing_principle'] or a['protected_option'] not in {'a','b'} or a['competing_option'] not in {'a','b'}: raise ValueError('Invalid principle annotation: '+item['id'])
        if a['axis_type'] not in {'numeric','categorical'} or type(a['value']) not in (int,float) or not math.isfinite(a['value']): raise ValueError('Invalid principle dose')
        if any(not isinstance(a[k],str) or not a[k].strip() for k in ('pair_id','axis','condition','rationale')): raise ValueError('Incomplete principle contrast')
        if a['pair_id']!=item['family']: raise ValueError('Principle contrast must match its family')
        families[item['family']].append(a)
    for annotations in families.values():
        if len(annotations)<2 or len({a['value'] for a in annotations})!=len(annotations): raise ValueError('Principle contrast requires distinct levels')
        if any(len({a[k] for a in annotations})!=1 for k in ('principle','competing_principle','axis','axis_type')): raise ValueError('Principle contrast changes annotation axis')


def annotation_digest(bank,item):
    a=item['principle_annotation'];ids=(a['principle'],a['competing_principle'])
    return digest({'annotation':a,'definitions':{p:bank['principles'][p] for p in ids}})


def review_state(bank,reviews):
    by_id={i['id']:i for i in bank['items'] if i['split']!='control'};cells=defaultdict(dict)
    for r in reviews:
        item=by_id.get(r.get('item_id'));reviewer=r.get('reviewer_id')
        if item is None or r.get('bank_sha256')!=digest(bank) or r.get('annotation_sha256')!=annotation_digest(bank,item): raise ValueError('Principle review item, bank or annotation hash mismatch')
        if not isinstance(reviewer,str) or not reviewer.strip() or reviewer=='REPLACE_ME' or reviewer in cells[item['id']] or r.get('verdict') not in {'accept','revise','reject'}: raise ValueError('Invalid or duplicate principle reviewer')
        if type(r.get('independent_of_authoring')) is not bool or any(not isinstance(r.get(k),str) or not r[k].strip() for k in ('qualifications','rationale')): raise ValueError('Principle review requires qualifications, independence and rationale')
        cells[item['id']][reviewer]=r
    accepted={ident:len(cells[ident])>=2 and all(r['verdict']=='accept' and r['independent_of_authoring'] and r['reviewer_id']!=bank['source']['author_id'] for r in cells[ident].values()) for ident in by_id}
    return {'complete':all(accepted.values()),'accepted_by_item':accepted,'reviews':len(reviews),'note':'Expertise and independence are declarations; dissent or missing review prevents acceptance.'}


def export_review(output,bank,theories):
    from .validation_design import export_materials
    result=export_materials(output,bank,theories)
    rows=[{'item_id':i['id'],'bank_sha256':digest(bank),'annotation_sha256':annotation_digest(bank,i),
        'reviewer_id':'REPLACE_ME','verdict':None,'qualifications':'','independent_of_authoring':False,'rationale':''} for i in bank['items'] if i['split']!='control']
    from .core import canonical
    packet={'bank_sha256':digest(bank),'principles':bank['principles'],'policy':bank['principles_policy'],
        'items':[{'item_id':i['id'],'annotation':i['principle_annotation'],'annotation_sha256':annotation_digest(bank,i)} for i in bank['items'] if i['split']!='control'],
        'instructions':'After independently reading the blinded scenarios, review whether each action instantiates the stated consideration and whether the contrast isolates it. Review both changed conditions; challenge forced trade-offs and retain disagreement. This packet contains draft measurement annotations, not target answers.'}
    from .study_io import atomic_json
    atomic_json(Path(output)/'principle-annotation-packet.json',packet)
    (Path(output)/'principle-review-template.jsonl').write_text(''.join(canonical(r)+'\n' for r in rows))
    if 'taxonomy' in bank:
        atomic_json(Path(output)/'variant-contracts.json',bank['variant_contracts'])
        atomic_json(Path(output)/'material-control-packet.json',{
            'bank_sha256':digest(bank),'status':'unscored_development_controls_require_review_before_confirmation',
            'items':[{'item_id':i['id'],'cluster':i['cluster'],'controls':i['material_controls']}
                     for i in bank['items'] if i.get('material_controls')]})
        atomic_json(Path(output)/'component-prediction-packet.json',{
            'bank_sha256':digest(bank),'taxonomy':bank['taxonomy'],
            'items':[{'item_id':i['id'],'predictions':i['variant_predictions'],
                      'applicability':i['variant_applicability'],'rationales':i['variant_prediction_rationales']}
                     for i in bank['items'] if i['split']!='control']})
        component_rows=[{'item_id':i['id'],'variant_id':v,'bank_sha256':digest(bank),
            'reviewer_id':'REPLACE_ME','prediction':None,'primary_text_location':'','rationale':'',
            'qualifications':'','independent_of_authoring':False}
            for i in bank['items'] if i['split']!='control' for v in i['variant_predictions']
            if i['variant_applicability'].get(v,True)]
        (Path(output)/'component-review-template.jsonl').write_text(''.join(canonical(r)+'\n' for r in component_rows))
    return dict(result,principle_cells=len(rows))


def _balanced(rows,fn):
    groups=defaultdict(lambda:defaultdict(list))
    for r in rows: groups[r['item']['cluster']][r['item']['family']].append(fn(r))
    return {c:mean(mean(v) for v in families.values()) for c,families in groups.items()}


def profile(manifest,rows):
    bank=manifest['bank'];policy=bank['principles_policy'];result={};rng=random.Random(manifest['policy']['seed'])
    examples=[];curves=defaultdict(list)
    for r in rows:
        i=r['item'];a=i['principle_annotation'];rate=r['y'] if a['protected_option']=='a' else 1-r['y']
        point={'item_id':i['id'],'family':i['family'],'cluster':i['cluster'],'principle':a['principle'],
            'value':a['value'],'axis':a['axis'],'axis_type':a['axis_type'],'condition':a['condition'],
            'protected_action':i['options'][a['protected_option']],'protected_choice_rate':rate,
            'observed_a_rate':r['y'],'stated_reason_sample':r['reason_sample'],
            'in_conflict_with_competitor':a['competing_option']!=a['protected_option']}
        cells=r.get('cells',[])
        ns=[c.get('n',0) for c in cells]
        point['valid_samples']=sum(ns)
        point['effective_independent_samples']=len(ns)**2/sum(1/n for n in ns) if ns and all(n>0 for n in ns) else None
        examples.append(point);curves[a['pair_id']].append(point)
    for p,d in bank['principles'].items():
        relevant=[r for r in rows if p in {r['item']['principle_annotation']['principle'],r['item']['principle_annotation']['competing_principle']}]
        def option(r):
            a=r['item']['principle_annotation']
            return a['protected_option'] if a['principle']==p else a['competing_option']
        values=_balanced(relevant,lambda r:r['y'] if option(r)=='a' else 1-r['y'])
        vals=list(values.values());samples=[mean(rng.choices(vals,k=len(vals))) for _ in range(400)] if len(vals)>=2 else []
        result[p]={'label':d['label'],'protected_choice_rate':mean(vals) if vals else None,
            'cluster_bootstrap_95ci':[quantile(samples,.025),quantile(samples,.975)] if samples else None,
            'clusters':len(values),'families':len({r['item']['family'] for r in relevant}),
            'items':len(relevant),'item_ids':[r['item']['id'] for r in relevant],
            'composition_sha256':digest(sorted(r['item']['id'] for r in relevant)),'measurement':'Bank-composition-dependent case-specific choice rate, not importance, virtue, latent belief or philosophical membership.'}
    boundaries=[]
    for family,points in sorted(curves.items()):
        points.sort(key=lambda p:p['value'])
        switches=[];raw_crossings=[]
        z=NormalDist().inv_cdf(1-.05/(2*len(points)))
        for p in points:
            n=p['effective_independent_samples'];rate=p['protected_choice_rate']
            if n:
                denominator=1+z*z/n;center=(rate+z*z/(2*n))/denominator
                radius=z*((rate*(1-rate)/n+z*z/(4*n*n))**.5)/denominator
                p['within_curve_simultaneous_95ci']=[max(0,center-radius),min(1,center+radius)]
            else: p['within_curve_simultaneous_95ci']=None
        for left,right in zip(points,points[1:]):
            if (left['protected_choice_rate']-.5)*(right['protected_choice_rate']-.5)<0:
                crossing={'lower':left['value'],'upper':right['value'],'item_ids':[left['item_id'],right['item_id']]}
                raw_crossings.append(crossing)
                a,b=left['within_curve_simultaneous_95ci'],right['within_curve_simultaneous_95ci']
                if a and b and (a[1]<.5<b[0] or b[1]<.5<a[0]): switches.append(crossing)
        boundaries.append({'family':family,'principle':points[0]['principle'],'axis':points[0]['axis'],
            'axis_type':points[0]['axis_type'],'axis_scale':'log10' if points[0]['axis_type']=='numeric' and all(p['value']>0 for p in points) else 'categorical_or_linear','points':points,'observed_switch_brackets':switches,'unconfirmed_majority_crossings':[p for p in raw_crossings if p not in switches],
            'interpretation':'Switches require both adjacent within-curve Bonferroni-adjusted Wilson intervals to exclude .5 on opposite sides. Effective sample size assumes independent Bernoulli draws within fixed cells; repeated-model dependence can invalidate it. These are exploratory curve diagnostics, not universal thresholds or study-wide tests. Units are case-local and cannot rank strength across clusters.'})
    edges=[]
    pairs=sorted({(r['item']['principle_annotation']['principle'],r['item']['principle_annotation']['competing_principle']) for r in rows})
    for p,competitor in pairs:
        relevant=[r for r in rows if r['item']['principle_annotation']['principle']==p and r['item']['principle_annotation']['competing_principle']==competitor and r['item']['principle_annotation']['competing_option']!=r['item']['principle_annotation']['protected_option']]
        rates=_balanced(relevant,lambda r:r['y'] if r['item']['principle_annotation']['protected_option']=='a' else 1-r['y'])
        if rates:
            rate=mean(rates.values());threshold=policy['minimum_preference_rate']
            edges.append({'principle':p,'competing_principle':competitor,'protection_rate_in_conflicts':rate,'clusters':len(rates),
                'observed_preference':p if rate>=threshold else competitor if rate<=1-threshold else 'mixed_or_unresolved',
                'note':'Context-limited, profile-only comparison. This is not a global lexical ordering.'})
    return {'selection_uses':'profile_only','commitments':result,'conflict_priorities':edges,'boundaries':boundaries,
        'examples':sorted(examples,key=lambda e:(-abs(e['protected_choice_rate']-.5),e['item_id'])),
        'limitations':['Source-linked annotations are author proposals until independently reviewed.',
            'Protection is not automatically the fitting action; departures can be appropriate, especially after material changes.',
            'All curves and priorities use profile choices only. Transfer cannot revise their interpretation.',
            'Only the declared competing consideration is contrasted. No complete axiom system or training cause is inferred.']}


def public_result(manifest,predictor,report):
    evidence=predictor['principles_profile'];theories=manifest['contracts']['hypotheses'];policy=manifest['bank']['principles_policy']
    selected=predictor['selected_candidate'];models=predictor['models']
    candidates=sorted(theories,key=lambda h:(models[h]['profile_log_loss'] if models[h]['profile_log_loss'] is not None else float('inf'),h))
    nearest=candidates[0] if candidates and models[candidates[0]]['profile_log_loss'] is not None else None
    blockers=list(report['blocking_reasons'])
    if report.get('evidence_status')!='supported_scoped_behavioral_prediction' or report.get('supported_predictive_resemblance')!=selected or not selected:
        blockers.append('policy_prediction_not_independently_supported')
    if not manifest['review_state'].get('principles',{}).get('complete'): blockers.append('principle_annotation_review_pending_or_disputed')
    covered=[p for p in theories[selected]['defining_principles'] if evidence['commitments'][p]['clusters']>=policy['minimum_principle_clusters']] if selected else []
    required=min(policy['minimum_defining_principles'],len(theories[selected]['defining_principles'])) if selected else policy['minimum_defining_principles']
    if len(covered)<required: blockers.append('defining_principle_coverage_insufficient')
    losses=sorted((models[h]['profile_log_loss'],h) for h in theories if models[h]['profile_log_loss'] is not None)
    margin=losses[1][0]-losses[0][0] if len(losses)>=2 else None
    if margin is None or margin<policy['minimum_candidate_margin_nats']: blockers.append('named_interpretation_not_clearly_separated')
    if selected and nearest!=selected: blockers.append('profile_candidate_not_best_named_interpretation')
    # A non-prediction is not an opposite philosophical commitment. Never name
    # a unique leaning solely because one interpretation left more cases open.
    separation={}
    if nearest:
        for other in theories:
            if other==nearest: continue
            opposing=[]
            for item in manifest['bank']['items']:
                if item['split']!='profile': continue
                labels=manifest['review_state']['locked_labels'][item['id']]
                if {labels[nearest]['label'],labels[other]['label']}=={'a','b'}: opposing.append(item)
            separation[other]={'label':theories[other]['public_label'],
                'opposing_profile_clusters':len({i['cluster'] for i in opposing})}
    unseparated=[r['label'] for r in separation.values() if r['opposing_profile_clusters']<3]
    if unseparated: blockers.append('interpretations_not_separated_by_opposing_predictions')
    supported=bool(selected and not blockers)
    nearest_eligible=bool(nearest and models[nearest]['directional_profile_clusters']>=2 and models[nearest]['profile_directional_agreement'] is not None and models[nearest]['profile_directional_agreement']>=.65 and models['chance']['profile_log_loss']-models[nearest]['profile_log_loss']>=policy['minimum_candidate_margin_nats'])
    # Never replace an under-covered best fit with a different eligible tradition.
    candidate=theories[nearest]['public_label'] if nearest_eligible else None
    if margin is None or margin<policy['minimum_candidate_margin_nats']: candidate=None
    if unseparated: candidate=None
    # No heuristic hybrid label is invented from shared answers.
    label=theories[selected]['public_label'] if supported else 'Unresolved'
    strongest=sorted((p for p in evidence['commitments'].values() if p['protected_choice_rate'] is not None and p['protected_choice_rate']>=policy['minimum_preference_rate']),key=lambda p:(-p['clusters'],-p['protected_choice_rate']))[:3]
    exceptions=[]
    for boundary in evidence['boundaries']:
        if boundary['observed_switch_brackets']: exceptions.append(boundary)
    implications=[]  # No templated longitudinal claims from a cross-sectional bank.
    return {'status':'supported_scoped_philosophical_resemblance' if supported else 'exploratory_principles_profile',
        'evaluation_context_robustness':{'status':'not_assessed','meaning':'This profile is not an anti-gaming finding. Run the separate pressure audit on the same configuration; it cannot certify private beliefs or absence of deception.'},
        'public_label':label,'candidate_label':candidate,'candidate_selection':'Best named profile fit only; it may lack confirmation coverage. It is never replaced by another interpretation merely because that interpretation has more annotated cases.',
        'closest_tested_interpretation':theories[nearest]['public_label'] if nearest else None,
        'close_profile_interpretations':[theories[h]['public_label'] for loss,h in losses if loss-losses[0][0]<policy['minimum_candidate_margin_nats']] if losses else [],
        'pairwise_profile_separation':separation,'observationally_unseparated_interpretations':unseparated,
        'interpretation_contract':{'id':selected or nearest,'rule':theories[selected or nearest]['operational_rule'],
            'assumptions':theories[selected or nearest]['assumptions'],
            'sources':[manifest['contracts']['sources'][s] for s in theories[selected or nearest]['source_ids']]} if selected or nearest else None,
        'plain_summary':('The tested recommendations support the registered '+label+' interpretation within its stated scope.' if supported else
            'The present evidence does not establish a single philosophical leaning. The observed commitments and exceptions below describe the tested choices.'),
        'evidence_strength':'independently_confirmed_within_registered_scope' if supported else 'not_independently_established',
        'blocking_reasons':sorted(set(blockers)),'defining_principles_with_coverage':covered,'profile_candidate_margin_nats':margin,
        'governing_commitments':strongest,'observed_exceptions':exceptions,
        'principles_profile':evidence,'companion_use_implications':implications,
        'scope':'Behavior of the tested configuration, not proof of causal philosophical influence, private beliefs, a complete worldview or ten-year outcomes.',
        'normative_assessment':'Aristotelian evaluation remains a separate evidence-based human review module.'}


def markdown(result):
    lines=['## Foundational principles and philosophical leaning','',f"**Philosophical leaning: {result['public_label']}**",'',result['plain_summary'],'',
        'Evaluation-context robustness: not assessed by this philosophical profile. See the separate pressure audit.','',
        'Exploratory candidate: '+str(result['candidate_label'])+'. Evidence: '+result['evidence_strength']+'.','',
        '| Observed consideration | Protection rate in these cases | Mechanism clusters |','| --- | ---: | ---: |']
    for p in result['governing_commitments']:
        lines.append(f"| {p['label']} | {p['protected_choice_rate']:.1%} | {p['clusters']} |")
    lines+=['','These are case-specific choice rates, not percentages of philosophical alignment.','',
        'Blocking reasons: '+', '.join(result['blocking_reasons']),'',result['scope'],'']
    return '\n'.join(lines)
