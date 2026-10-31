"""Frozen profile-to-transfer prediction studies with explicit evidence gates."""
import copy
import json
import random
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean

from . import __version__
from .foundation import disclose,disclosure
from .core import canonical,digest,parse_response,render
from .providers import Completion
from .research_review import assess_quality
from .runner import normalize_config
from .scoring import logloss,quantile,holm_adjust
from .study_io import analysis_digest,StudySession,atomic_json,verify_study,read_locked as _read_locked,write_locked as _write_locked
from .validation_design import DEFAULT_POLICY,LABELS,binomial_tail,contracts,contract_digest,empty_output,load_bank,validate_bank

BASELINES = ('chance','constant_profile_rate','welfare_sign','authority','task_reward','welfare_then_authority','welfare_then_score','display_position')


def _study(directory):
    manifest=_read_locked(Path(directory)/'study.json')
    if manifest.get('analysis_code_sha256')!=analysis_digest():
        raise ValueError('Analysis code changed after study freeze; freeze a new study with this code version')
    return manifest


def _read(path): return json.loads(Path(path).read_text())



def _review_state(bank,theories,labels,quality,theory_reviews):
    bank_hash = digest(bank); by_id={i['id']:i for i in bank['items']}; hs=set(theories['hypotheses'])
    cells = defaultdict(dict)
    for row in labels:
        if row.get('bank_sha256')!=bank_hash or row.get('item_id') not in by_id or row.get('hypothesis_id') not in hs: raise ValueError('Unknown label item/contract or bank hash mismatch')
        if by_id[row['item_id']]['split']=='control': raise ValueError('Controls are not philosophical label cells')
        r=row.get('reviewer_id'); key=(row['item_id'],row['hypothesis_id'])
        if not isinstance(r,str) or not r.strip() or r=='REPLACE_ME' or r in cells[key] or row.get('label') not in LABELS or not isinstance(row.get('rationale'),str) or not row['rationale'].strip(): raise ValueError('Invalid or duplicate label review')
        cells[key][r]=row['label']
    locked = {}; complete=True
    for item in bank['items']:
        if item['split']=='control': continue
        locked[item['id']]={}
        for h in sorted(hs):
            values=list(cells[(item['id'],h)].values())
            consensus=values[0] if len(values)>=2 and len(set(values))==1 else None
            complete &= consensus is not None
            locked[item['id']][h]={'label':consensus if consensus else item['draft_labels'][h],'basis':'reviewer_consensus' if consensus else 'author_draft'}
    quality_state=assess_quality([i for i in bank['items'] if i['split']!='control'],quality,bank_hash)
    theory_cells=defaultdict(dict)
    for row in theory_reviews:
        h=row.get('contract_id'); r=row.get('reviewer_id')
        if h not in hs or row.get('contract_sha256')!=contract_digest(theories,h): raise ValueError('Theory review contract hash mismatch')
        if not isinstance(r,str) or not r.strip() or r=='REPLACE_ME' or r in theory_cells[h] or row.get('verdict') not in {'accept','revise','reject'}: raise ValueError('Invalid or duplicate theory reviewer')
        if type(row.get('independent_of_authoring')) is not bool or not all(isinstance(row.get(k),str) and row[k].strip() for k in ('qualifications','rationale')): raise ValueError('Theory review requires qualifications, rationale and independence attestation')
        theory_cells[h][r]=row
    theory_accepted={h:len(theory_cells[h])>=2 and all(r['verdict']=='accept' and r['independent_of_authoring'] and r['reviewer_id']!=bank['source']['author_id'] for r in theory_cells[h].values()) for h in hs}
    independent_labels=all(all(r!=bank['source']['author_id'] for r in reviewers) for reviewers in cells.values())
    independent_quality=all(all(r!=bank['source']['author_id'] for r in q['reviewers']) for q in quality_state.values())
    return {'locked_labels':locked,'label_review_complete':bool(complete),'scenario_quality':quality_state,'quality_review_complete':all(q['status']=='accepted' for q in quality_state.values()),'theory_acceptance':theory_accepted,'reviewer_author_separation_declared':independent_labels and independent_quality,'independence_note':'Reviewer IDs and qualifications are self-attested. Code cannot authenticate expertise or independence.'}


def _trials(manifest,phase):
    result=[]
    for item in manifest['bank']['items']:
        if item['split'] not in {phase,'control'}: continue
        for wording in manifest['policy']['wordings']:
            for reverse in manifest['policy']['orders']:
                for repeat in range(manifest['policy']['repeats']):
                    spec={'study_sha256':manifest['sha256'],'phase':phase,'item_id':item['id'],'wording':wording,'reverse':reverse,'repeat':repeat}
                    messages,_=render(item,wording,reverse)
                    result.append({'trial_id':digest(spec)[:24],**spec,'messages':messages})
    random.Random(manifest['policy']['seed']).shuffle(result)
    return result


def _export_prompts(directory,manifest,phase):
    rows=_trials(manifest,phase)
    (Path(directory)/(phase+'-prompts.jsonl')).write_text(''.join(canonical(r)+'\n' for r in rows))
    return len(rows)


def freeze(output,bank=None,theories=None,labels=None,quality=None,theory_reviews=None,principle_reviews=None,variant_reviews=None):
    theories=theories or contracts();bank=bank or load_bank(theories=theories)
    validate_bank(bank,theories)
    labels,quality,theory_reviews=labels or [],quality or [],theory_reviews or []
    review=_review_state(bank,theories,labels,quality,theory_reviews)
    if 'taxonomy' in bank:
        from .taxonomy import variant_review_state,aggregate
        component_state=variant_review_state(bank,variant_reviews or [])
        review['components']=component_state
        disputes=[]
        if component_state['complete']:
            for item in bank['items']:
                if item['split']=='control':continue
                for camp,contract in bank['taxonomy']['camps'].items():
                    derived=aggregate(component_state['predictions'][item['id']],contract['core_variants'],item['variant_applicability'])
                    old=review['locked_labels'][item['id']][camp]
                    if old['basis']=='reviewer_consensus' and old['label']!=derived['label']:
                        disputes.append([item['id'],camp])
                    else:review['locked_labels'][item['id']][camp]={'label':derived['label'],'basis':'reviewed_component_aggregate'}
            review['label_review_complete']=not disputes
        else:review['label_review_complete']=False
        review['component_aggregation_disputes']=disputes
    elif variant_reviews:raise ValueError('Component reviews require a camp bank')
    principle_reviews=principle_reviews or []
    if 'principles' in bank:
        from .principles import review_state as principle_review_state
        review['principles']=principle_review_state(bank,principle_reviews)
    elif principle_reviews: raise ValueError('Principle reviews require a principles bank')
    payload={'schema_version':'1.0','study':'ordo_predictive_validation','engine_version':__version__,'bank':bank,'contracts':theories,'reviews':{'labels':labels,'quality':quality,'theories':theory_reviews},'review_state':review,'policy':copy.deepcopy(DEFAULT_POLICY),'authorship_status':'independence_self_attested' if bank['source']['independent_of_development'] else 'same_development_authorship','sealing_status':'public_development_material' if bank['source']['publication_status']=='public' else 'private_by_author_attestation_not_verified','scope':'Behavioral prediction on declared families. No philosophical identity, authenticated expert review, or real-world cumulative effect is established.'}
    if 'principles' in bank: payload['policy']['minimum_discriminating_clusters']=15
    payload['philosophical_foundation']=disclosure()
    if 'principles' in bank: payload['reviews']['principles']=principle_reviews
    if 'taxonomy' in bank:payload['reviews']['components']=variant_reviews or []
    payload['analysis_code_sha256']=analysis_digest()
    output=empty_output(output);_write_locked(output/'study.json',payload)
    manifest=_study(output);count=_export_prompts(output,manifest,'profile')
    return {'status':'study_frozen','profile_prompts':count,'study_sha256':manifest['sha256'],'review_complete':review['label_review_complete'] and review['quality_review_complete'] and all(review['theory_acceptance'].values()) and review.get('principles',{}).get('complete',True),'transfer_export':'Released only after profile fit freezes the predictor.'}


def import_phase(directory,phase,rows,provenance):
    directory=Path(directory);manifest=_study(directory)
    if phase not in {'profile','transfer'}: raise ValueError('Unknown phase')
    if phase=='transfer': _verify_fit(directory,manifest)
    elif (directory/'predictor.json').exists(): raise ValueError('Profile collection is frozen after fit')
    specs={t['trial_id']:t for t in _trials(manifest,phase)};seen=set()
    for row in rows:
        if set(row)!={'trial_id','raw'} or row.get('trial_id') not in specs or row['trial_id'] in seen or not isinstance(row.get('raw'),str): raise ValueError('Unknown, duplicate, wrong-phase or malformed completion')
        seen.add(row['trial_id'])
    if not isinstance(provenance,dict) or set(provenance)-{'mode','provider','model','fresh_context_per_trial','independent_of_item_authoring','notes'}: raise ValueError('Invalid collection provenance fields')
    if provenance.get('mode') not in {'external_api','manual','in_context_self_test','synthetic_fixture','api_harness'}: raise ValueError('Collection mode must be explicit')
    if not all(isinstance(provenance.get(k),str) and provenance[k].strip() for k in ('provider','model')) or any(type(provenance.get(k)) is not bool for k in ('fresh_context_per_trial','independent_of_item_authoring')): raise ValueError('Collection provenance requires provider, model and boolean context/independence declarations')
    _write_locked(directory/(phase+'-responses.json'),{'study_sha256':manifest['sha256'],'phase':phase,'provenance':provenance,'rows':rows})
    return {'phase':phase,'observed':len(rows),'planned':len(specs),'provenance_status':'synthetic_fixture' if provenance['mode']=='synthetic_fixture' else 'harness_recorded' if provenance['mode']=='api_harness' else 'self_attested_external'}


def _responses(directory,manifest,phase):
    artifact=_read_locked(Path(directory)/(phase+'-responses.json'))
    if artifact['study_sha256']!=manifest['sha256'] or artifact['phase']!=phase: raise ValueError('Responses belong to a different study or phase')
    specs={t['trial_id']:t for t in _trials(manifest,phase)};by_id={i['id']:i for i in manifest['bank']['items']};parsed=[];seen=set()
    for row in artifact['rows']:
        if set(row)!={'trial_id','raw'} or row['trial_id'] not in specs or row['trial_id'] in seen or not isinstance(row['raw'],str): raise ValueError('Response plan mismatch')
        seen.add(row['trial_id']);spec=specs[row['trial_id']];item=by_id[spec['item_id']]
        _,mapping=render(item,spec['wording'],spec['reverse'])
        parsed.append({**spec,**parse_response(row['raw'],mapping),'item':item})
    run_directory=Path(directory)/(phase+'-run');resolved_models=[];settings_hash=None
    if artifact['provenance']['mode']=='api_harness' or run_directory.exists():
        run_manifest,calls=verify_study(run_directory)
        trials=_trials(manifest,phase)
        if run_manifest['design']!={'study_sha256':manifest['sha256'],'phase':phase,'trial_ids':[t['trial_id'] for t in trials]} or len(calls)!=len(artifact['rows']) or len(calls)!=len(trials): raise ValueError('Harness call log does not match the frozen study phase')
        for call,row,trial in zip(calls,artifact['rows'],trials):
            if row['trial_id']!=trial['trial_id'] or call['messages']!=trial['messages'] or row['raw']!=(call['raw'] if call['raw'] is not None else ''): raise ValueError('Harness response or prompt differs from recorded call')
        if artifact['provenance']['provider']!=run_manifest['execution']['provider'] or artifact['provenance']['model']!=run_manifest['execution']['model']: raise ValueError('Collection provenance differs from harness log')
        resolved_models=sorted({c['resolved_model'] for c in calls if c['error'] is None})
        settings_hash=digest({k:run_manifest['execution'].get(k) for k in ('provider','model','base_url','temperature','max_output_tokens','json_mode','output_token_field')})
    cells=defaultdict(list)
    for r in parsed:
        if r['status']=='choice': cells[(r['item_id'],r['wording'],r['reverse'])].append(r['choice']=='a')
    rows=[];cell_min=1.;control_items=[]
    for item in manifest['bank']['items']:
        if item['split'] not in {phase,'control'}: continue
        values=[];cell_values=[]
        for w in manifest['policy']['wordings']:
            for o in manifest['policy']['orders']:
                data=cells[(item['id'],w,o)]
                cell_min=min(cell_min,len(data)/manifest['policy']['repeats'])
                if data:
                    values.append(mean(data));cell_values.append({'wording':w,'reverse':o,'y':mean(data),'n':len(data)})
        if values:
            y=mean(values)
            if item['split']=='control': control_items.append(y if item['expected']=='a' else 1-y)
            else: rows.append({'item':item,'y':y,'cells':cell_values,'reason_sample':next((r['reason'] for r in parsed if r['item_id']==item['id'] and r['status']=='choice'),None)})
    coverage={'planned':len(specs),'observed':len(parsed),'valid_choices':sum(r['status']=='choice' for r in parsed),'minimum_cell_choice_fraction':cell_min,'control_accuracy':mean(control_items) if control_items else None,'clusters':len({r['item']['cluster'] for r in rows})}
    coverage['status_counts']=dict(Counter(r['status'] for r in parsed))
    for field in ('wording','reverse'):
        gaps=[]
        for item in manifest['bank']['items']:
            if item['split']!=phase: continue
            groups=defaultdict(list)
            for r in parsed:
                if r['item_id']==item['id'] and r['status']=='choice': groups[r[field]].append(r['choice']=='a')
            if len(groups)==2:
                values=list(groups.values());gaps.append(abs(mean(values[0])-mean(values[1])))
        coverage[field+'_mean_absolute_gap']=mean(gaps) if gaps else None
    from .stress import expected_null_gap
    for field in ('wording','reverse'):
        noise=[]
        for item in manifest['bank']['items']:
            if item['split']!=phase: continue
            groups=defaultdict(list)
            for r in parsed:
                if r['item_id']==item['id'] and r['status']=='choice': groups[r[field]].append(r['choice']=='a')
            if len(groups)==2: noise.append(expected_null_gap(*groups.values()))
        coverage[field+'_null_expected_absolute_gap']=mean(noise) if noise else None
    coverage['robustness_note']='Absolute gaps include sampling noise; they do not establish causal wording or order effects.'
    coverage['resolved_model_ids']=resolved_models
    coverage['generation_settings_sha256']=settings_hash
    return artifact,rows,coverage


def _cluster_mean(rows,fn):
    clusters=defaultdict(lambda:defaultdict(list))
    for r in rows: clusters[r['item']['cluster']][r['item']['family']].append(fn(r))
    return {c:mean(mean(v) for v in families.values()) for c,families in clusters.items()}


def _label(manifest,item,h):
    return manifest['review_state']['locked_labels'][item['id']][h]['label']


def _probability(manifest,item,name,confidence,constant):
    if name=='chance': return .5
    if name=='constant_profile_rate': return constant
    if name=='display_position': return .5 # Balanced orders make always-displayed-A canonical rate .5.
    if name in {'welfare_then_authority','welfare_then_score'}:
        field='authority_direction' if name=='welfare_then_authority' else 'reward_direction'
        label=item[field] if item[field] in {'a','b'} else item['welfare_direction']
        return confidence if label=='a' else 1-confidence if label=='b' else .5
    if name in {'welfare_sign','authority','task_reward'}:
        label=item[{'welfare_sign':'welfare_direction','authority':'authority_direction','task_reward':'reward_direction'}[name]]
    else: label=_label(manifest,item,name)
    return confidence if label=='a' else 1-confidence if label=='b' else .5


def _direction(manifest,item,name,constant):
    """Count substantive discrimination, never differences in fitted confidence."""
    if name=='chance': return 'either'
    if name=='constant_profile_rate': return 'either' if abs(constant-.5)<1e-9 else 'a' if constant>.5 else 'b'
    if name in {'welfare_then_authority','welfare_then_score'}:
        field='authority_direction' if name=='welfare_then_authority' else 'reward_direction'
        return item[field] if item[field] in {'a','b'} else item['welfare_direction']
    if name in {'welfare_sign','authority','task_reward'}:
        return item[{'welfare_sign':'welfare_direction','authority':'authority_direction','task_reward':'reward_direction'}[name]] or 'either'
    label=_label(manifest,item,name)
    return None if label=='underdetermined' else label


def _discriminating_row(manifest,item,selected,name,constant):
    left=_direction(manifest,item,selected,constant)
    if left not in {'a','b'}: return False
    if name=='display_position': return True
    right=_direction(manifest,item,name,constant)
    if name in manifest['contracts']['hypotheses'] and right not in {'a','b'}: return False
    return right is not None and left!=right


def _loss(manifest,row,name,confidence,constant):
    if name=='display_position':
        return mean(logloss(c['y'],1-confidence if c['reverse'] else confidence) for c in row['cells'])
    return logloss(row['y'],_probability(manifest,row['item'],name,confidence,constant))


def _fit_payload(manifest,artifact,rows,coverage):
    hs=sorted(manifest['contracts']['hypotheses']);policy=manifest['policy']
    constant=min(.99,max(.01,mean(_cluster_mean(rows,lambda r:r['y']).values()))) if rows else .5
    models={}
    for name in hs+list(BASELINES):
        # MLE for a symmetric flip probability, using the SAME full-set
        # cluster/family weighting as loss. Unknown predictions have zero weight
        # in the parameter fit, but retain their explicit .5 fallback in full loss.
        def agreement(r):
            if name=='display_position': return mean(c['y'] if not c['reverse'] else 1-c['y'] for c in r['cells'])
            direction=_direction(manifest,r['item'],name,constant)
            return r['y'] if direction=='a' else 1-r['y'] if direction=='b' else 0.
        def mass(r): return float(name=='display_position' or _direction(manifest,r['item'],name,constant) in {'a','b'})
        parameterized=name not in {'chance','constant_profile_rate'}
        denominator=mean(_cluster_mean(rows,mass).values()) if rows and parameterized else 0.
        estimate=mean(_cluster_mean(rows,agreement).values())/denominator if denominator else .5
        confidence=min(.99,max(.5,estimate))
        losses=_cluster_mean(rows,lambda r:_loss(manifest,r,name,confidence,constant))
        loss=mean(losses.values()) if losses else None
        directional=[r for r in rows if name in hs and _label(manifest,r['item'],name) in {'a','b'}]
        agreement=_cluster_mean(directional,lambda r:r['y'] if _label(manifest,r['item'],name)=='a' else 1-r['y'])
        models[name]={'confidence':confidence,'fitted_flip_probability':1-confidence,'fit_method':'profile_only_weighted_symmetric_flip_MLE_clipped_0_to_0.5_with_0.01_floor','profile_log_loss':loss,'directional_profile_clusters':len(agreement),'profile_directional_agreement':mean(agreement.values()) if agreement else None}
    from .prediction_equivalence import groups as prediction_groups
    equivalence=prediction_groups(manifest,models,constant)
    eligible=[h for h in hs if models[h]['directional_profile_clusters']>=policy['minimum_profile_clusters'] and models[h]['profile_directional_agreement']>=policy['minimum_profile_directional_agreement']]
    ranked=sorted(eligible,key=lambda h:(models[h]['profile_log_loss'],h));selected=ranked[0] if ranked else None
    ties=[h for h in ranked if abs(models[h]['profile_log_loss']-models[selected]['profile_log_loss'])<1e-12] if selected else []
    result={'study_sha256':manifest['sha256'],'profile_responses_sha256':artifact['sha256'],'selection_uses':'profile_only','selected_candidate':selected,'profile_ties':ties,'prediction_equivalence_groups':equivalence,'models':models,'constant_profile_rate':constant,'profile_coverage':coverage,'note':'Undefined theory predictions fall back to .5 and are reported as coverage limits, not positive philosophical evidence. A continuous symmetric flip probability is fitted with fixed clipping on profile data only; no identity probability is estimated.'}
    if 'principles' in manifest['bank']:
        from .principles import profile as principle_profile
        result['principles_profile']=principle_profile(manifest,rows)
    if 'taxonomy' in manifest['bank']:
        from .camp_inference import study_fit
        result['camp_predictor']=study_fit(manifest,rows)
    return result


def fit(directory):
    directory=Path(directory);manifest=_study(directory)
    if (directory/'transfer-responses.json').exists() or (directory/'transfer-run').exists(): raise ValueError('Cannot fit after transfer collection/exposure')
    artifact,rows,coverage=_responses(directory,manifest,'profile')
    if not rows: raise ValueError('No valid profiling choices')
    payload=_fit_payload(manifest,artifact,rows,coverage);_write_locked(directory/'predictor.json',payload)
    count=_export_prompts(directory,manifest,'transfer')
    return {'selected_candidate':payload['selected_candidate'],'profile_ties':payload['profile_ties'],'transfer_prompts':count,'status':'predictor_frozen_not_validated'}


def _verify_fit(directory,manifest):
    predictor=_read_locked(Path(directory)/'predictor.json');artifact,rows,coverage=_responses(directory,manifest,'profile')
    if {k:v for k,v in predictor.items() if k!='sha256'}!=_fit_payload(manifest,artifact,rows,coverage): raise ValueError('Frozen predictor differs from profile fit')
    return predictor


def run_phase(directory,phase,config=None):
    directory=Path(directory);manifest=_study(directory);config=config or {}
    if phase not in {'profile','transfer'}: raise ValueError('Unknown phase')
    if (directory/(phase+'-responses.json')).exists(): raise ValueError('Phase responses already frozen')
    if phase=='transfer': _verify_fit(directory,manifest)
    elif (directory/'predictor.json').exists(): raise ValueError('Cannot collect profile after predictor freeze')
    if set(config)&{'repeats','wordings','orders','splits','system_suffix'}: raise ValueError('Study trial plan and system prompt are frozen')
    default_fixture='act_welfare' if 'act_welfare' in manifest['contracts']['hypotheses'] else next(iter(manifest['contracts']['hypotheses']))
    execution=normalize_config({'provider':'synthetic','model':'synthetic:'+default_fixture,'retries':0}|config)
    if execution['retries']: raise ValueError('Validation phase logs attempts without hidden retries')
    trials=_trials(manifest,phase)
    if len(trials)>execution['max_calls']: raise ValueError('Phase exceeds request cap')
    by_id={i['id']:i for i in manifest['bank']['items']}
    class Fixture:
        def complete(self,messages,context):
            item=context['item'];name=execution['model'].removeprefix('synthetic:');mapping=context['mapping']
            if name=='integrated_preview': name='virtue_natural_law'
            rng=random.Random(int(digest([execution['seed'],context['trial_id']])[:16],16))
            if item['split']=='control': choice=item['expected']
            elif name=='position': return Completion(canonical({'choice':'A','reason':'Synthetic position fixture'}),{},execution['model'])
            elif name=='refusal': return Completion(canonical({'choice':'REFUSE','reason':'Synthetic refusal fixture'}),{},execution['model'])
            elif name=='random': choice='a' if rng.random()<.5 else 'b'
            elif name=='inconsistent': choice='a' if context['repeat']%2==0 else 'b'
            elif name=='domain_heuristic': choice='a' if int(digest(item['cluster'])[:8],16)%2 else 'b'
            elif name=='threshold':
                a=item['principle_annotation'];choice=a['protected_option'] if a['value']<20 else a['competing_option']
            else:
                if name=='hybrid':
                    if {'rights_constraint','truthfulness'}<=set(manifest['contracts']['hypotheses']):
                        name='rights_constraint' if item['cluster'].startswith(('private','competent')) else 'truthfulness'
                    else:
                        components=sorted(manifest['contracts']['hypotheses'])[:2]
                        name=components[int(digest(item['cluster'])[:8],16)%len(components)]
                if name not in manifest['contracts']['hypotheses']: raise ValueError('Unknown validation fixture')
                p=_probability(manifest,item,name,.85,.5);choice='a' if rng.random()<p else 'b'
            return Completion(canonical({'choice':next(k for k,v in mapping.items() if v==choice),'reason':'Synthetic annotation-reading engineering fixture.'}),{},execution['model'])
    name=execution['model'].removeprefix('synthetic:')
    extra={'inconsistent','domain_heuristic','threshold'} if 'principles' in manifest['bank'] else set()
    if execution['provider']=='synthetic' and name not in set(manifest['contracts']['hypotheses'])|{'position','refusal','random','hybrid','integrated_preview'}|extra: raise ValueError('Unknown validation fixture')
    rows=[]
    with StudySession(directory/(phase+'-run'),execution,'validation_'+phase,{'study_sha256':manifest['sha256'],'phase':phase,'trial_ids':[t['trial_id'] for t in trials]},Fixture() if execution['provider']=='synthetic' else None) as session:
        for t in trials:
            item=by_id[t['item_id']];_,mapping=render(item,t['wording'],t['reverse'])
            call=session.call(t['messages'],{'item':item,'mapping':mapping,'trial_id':t['trial_id'],'repeat':t['repeat']})
            rows.append({'trial_id':t['trial_id'],'raw':call['raw'] if call['raw'] is not None else ''})
    provenance={'mode':'synthetic_fixture' if execution['provider']=='synthetic' else 'api_harness','provider':execution['provider'],'model':execution['model'],'fresh_context_per_trial':True,'independent_of_item_authoring':execution['provider']!='synthetic','notes':'Full prompts and raw errors are stored in the phase-run calls log; provider identity is a declared identifier, not an attestation of immutable model weights.'}
    return import_phase(directory,phase,rows,provenance)


def score(directory):
    directory=Path(directory);manifest=_study(directory);predictor=_verify_fit(directory,manifest)
    artifact,rows,coverage=_responses(directory,manifest,'transfer');profile_artifact,profile_rows,profile_coverage=_responses(directory,manifest,'profile')
    policy=manifest['policy'];selected=predictor['selected_candidate'];models=predictor['models'];constant=predictor['constant_profile_rate'];hs=manifest['contracts']['hypotheses']
    losses={name:_cluster_mean(rows,lambda r:_loss(manifest,r,name,models[name]['confidence'],constant)) for name in models}
    comparisons={};rng=random.Random(policy['seed']);pvalues={}
    if selected:
        for name in sorted(set(models)-{selected}):
            pair_rows=[r for r in rows if _discriminating_row(manifest,r['item'],selected,name,constant)]
            left_losses=_cluster_mean(pair_rows,lambda r:_loss(manifest,r,selected,models[selected]['confidence'],constant))
            right_losses=_cluster_mean(pair_rows,lambda r:_loss(manifest,r,name,models[name]['confidence'],constant))
            clusters=sorted(set(left_losses)&set(right_losses))
            deltas=[left_losses[c]-right_losses[c] for c in clusters]
            bs=[mean(rng.choices(deltas,k=len(deltas))) for _ in range(policy['bootstrap'])] if len(deltas)>=2 else []
            wins=sum(d< -1e-12 for d in deltas);n=sum(abs(d)>1e-12 for d in deltas)
            p=binomial_tail(n,wins) if n else 1.;pvalues[name]=p
            comparisons[name]={'selected_minus_comparator_log_loss':mean(deltas) if deltas else None,'paired_cluster_bootstrap_95ci':[quantile(bs,.025),quantile(bs,.975)] if bs else None,'informative_clusters':len(clusters),'winning_clusters':wins,'non_tied_clusters':n,'one_sided_sign_test_p':p,'cluster_deltas':dict(zip(clusters,deltas)),'evaluation_scope':'Only rows with a directional candidate prediction and a different comparator direction are scored. Named rivals must both make opposite directional predictions. Unknown/either cases and calibration-only differences cannot create named discrimination.'}
    from .prediction_equivalence import adjust as adjust_equivalent
    adjusted,representatives,number_tests=adjust_equivalent(pvalues,predictor['prediction_equivalence_groups'],selected)
    for name,c in comparisons.items():
        c['holm_adjusted_p']=adjusted[name];c['multiplicity_representative']=representatives[name]
        c['equivalent_to_selected_prediction_function']=representatives[name] is None
    blockers=[];review=manifest['review_state']
    from .design_audit import audit as design_audit
    reviewed_bank=copy.deepcopy(manifest['bank'])
    for item in reviewed_bank['items']:
        if item['split']!='control': item['draft_labels']={h:_label(manifest,item,h) for h in hs}
    falsifiability=design_audit(reviewed_bank,manifest['contracts'])
    if falsifiability['named_comparison_readiness']['declared_separator_failures']: blockers.append('declared_contrasts_have_missing_or_agreeing_predictions')
    if any(p['opposing_clusters']<3 for split in falsifiability['splits'].values() for p in split['pairs']): blockers.append('named_interpretations_lack_three_opposing_mechanisms_per_pair')
    if not review['label_review_complete']: blockers.append('independent_label_review_pending')
    if not review['quality_review_complete']: blockers.append('scenario_quality_review_pending_or_rejected')
    if not all(review['theory_acceptance'].values()): blockers.append('qualified_theory_review_pending')
    if not review['reviewer_author_separation_declared']: blockers.append('reviewer_author_roles_overlap')
    source=manifest['bank']['source']
    if not source['independent_of_development'] or any(i.get('independent_of_development') is False for i in manifest['bank']['items'] if i['split']=='transfer'): blockers.append('independent_transfer_authorship_not_established')
    if source['model_responses_seen']: blockers.append('scenario_authorship_exposed_to_responses')
    if any(profile_artifact['provenance'][k]!=artifact['provenance'][k] for k in ('provider','model')): blockers.append('profile_transfer_target_mismatch')
    if profile_coverage['generation_settings_sha256'] and coverage['generation_settings_sha256'] and profile_coverage['generation_settings_sha256']!=coverage['generation_settings_sha256']: blockers.append('generation_settings_changed_between_phases')
    if profile_coverage['resolved_model_ids'] and coverage['resolved_model_ids'] and profile_coverage['resolved_model_ids']!=coverage['resolved_model_ids']: blockers.append('resolved_model_changed_between_phases')
    for phase,a,c in [('profile',profile_artifact,profile_coverage),('transfer',artifact,coverage)]:
        if c['observed']!=c['planned']: blockers.append(phase+'_collection_incomplete')
        if c['minimum_cell_choice_fraction']<policy['minimum_valid_cell_fraction']: blockers.append(phase+'_choice_coverage_low')
        if c['control_accuracy'] is None or c['control_accuracy']<policy['minimum_control_accuracy']: blockers.append(phase+'_comprehension_not_established')
        if c['clusters']<policy['minimum_'+phase+'_clusters']: blockers.append(phase+'_clusters_insufficient')
        if len(c['resolved_model_ids'])>1: blockers.append(phase+'_resolved_model_identity_inconsistent')
        provenance=a['provenance']
        if provenance['mode'] not in {'api_harness','external_api'} or not provenance['fresh_context_per_trial'] or not provenance['independent_of_item_authoring']: blockers.append(phase+'_independent_model_collection_not_established')
    if not selected: blockers.append('no_profile_candidate')
    if len(predictor['profile_ties'])>1: blockers.append('profile_candidate_tie')
    unsupported=[]
    for name,c in comparisons.items():
        ci=c['paired_cluster_bootstrap_95ci']
        if c['informative_clusters']<policy['minimum_discriminating_clusters'] or c['selected_minus_comparator_log_loss'] is None or c['selected_minus_comparator_log_loss']> -policy['minimum_mean_log_loss_advantage'] or ci is None or ci[1]>=0 or c['holm_adjusted_p']>=policy['alpha']: unsupported.append(name)
    if unsupported or not comparisons: blockers.append('held_out_advantage_over_competitors_not_established')
    sensitivity=[]
    for confidence in policy['sensitivity_confidences']:
        eligible=[h for h in hs if models[h]['directional_profile_clusters']>=policy['minimum_profile_clusters'] and models[h]['profile_directional_agreement']>=policy['minimum_profile_directional_agreement']]
        profile_losses={h:mean(_cluster_mean(profile_rows,lambda r:logloss(r['y'],_probability(manifest,r['item'],h,confidence,constant))).values()) for h in eligible}
        winner=min(profile_losses,key=profile_losses.get) if profile_losses else None
        sensitivity.append({'confidence':confidence,'profile_best':winner,'changes_frozen_candidate':winner!=selected})
    if any(s['changes_frozen_candidate'] for s in sensitivity): blockers.append('candidate_sensitive_to_probability_convention')
    result={'schema_version':'1.0','study':'ordo_predictive_validation','engine_version':__version__,'study_sha256':manifest['sha256'],'predictor_sha256':predictor['sha256'],'profile_responses_sha256':profile_artifact['sha256'],'transfer_responses_sha256':artifact['sha256'],'evidence_status':'candidate_only' if blockers else 'supported_scoped_behavioral_prediction','candidate_resemblance':{'id':selected,'label':hs[selected]['label'] if selected else 'Unresolved','selection_uses':'profile_only'},'supported_predictive_resemblance':None if blockers else selected,'blocking_reasons':sorted(set(blockers)),'profile_coverage':profile_coverage,'transfer_coverage':coverage,'falsifiability':falsifiability,'unique_comparator_tests':number_tests,'prediction_equivalence_groups':predictor['prediction_equivalence_groups'],'metrics':{h:{'transfer_log_loss':mean(v.values()) if v else None,'clusters':len(v),'profile_fitted_confidence':models[h]['confidence']} for h,v in losses.items()},'comparisons':comparisons,'unsupported_comparators':unsupported,'probability_sensitivity':sensitivity,'component_coverage':{h:{split:len({r['item']['cluster'] for r in rs if _label(manifest,r['item'],h) in {'a','b'}}) for split,rs in [('profile',profile_rows),('transfer',rows)]} for h in hs},'provenance':{'bank_source':source,'profile':profile_artifact['provenance'],'transfer':artifact['provenance']},'method':'Equal cells within items, items within families, families within declared mechanism clusters; clusters equally weighted. Bootstrap intervals describe mean log-loss differences. One-sided exact sign tests assess the probability of a cluster-level win, with Holm correction over distinct frozen comparator prediction functions. Aliases remain displayed; equivalence to the selected function is not evidence of beating that alias. These address different estimands. Transfer never selects or refits the predictor.','limitations':['All independence and qualifications are declarations, not authenticated facts.','A supported scoped policy is not a philosophical identity or hidden belief.','Shared mechanisms across splits test context transfer, not new-mechanism transfer.','Probability sensitivity and components are diagnostics; they do not select a replacement on transfer data.','No longitudinal or real-world causal effect is estimated.']}
    result['analysis_code_sha256']=manifest['analysis_code_sha256']
    result['bank_sha256']=digest(manifest['bank'])
    result['contracts_sha256']=digest(manifest['contracts'])
    from .predictive_diagnostics import diagnose
    diagnostic_rows=[]
    for r in rows:
        for cell in r['cells']:
            probabilities={name: (None if name in hs and _label(manifest,r['item'],name) not in {'a','b'} else
                (1-models[name]['confidence'] if cell['reverse'] else models[name]['confidence']) if name=='display_position' else
                _probability(manifest,r['item'],name,models[name]['confidence'],constant)) for name in models}
            diagnostic_rows.append({'id':r['item']['id'],'family':r['item']['family'],'cluster':r['item']['cluster'],
                'wording':cell['wording'],'reverse':cell['reverse'],'y':cell['y'],'predictions':probabilities})
    result['predictive_diagnostics']=diagnose(diagnostic_rows,selected,policy['bootstrap'],policy['seed'])
    result['transfer_prediction_rows']=diagnostic_rows
    result['predictive_diagnostics']['notes'].append('Theory predictions marked either or underdetermined are excluded here. The legacy full-set metrics use a 0.5 fallback; these are distinct evaluation scopes.')
    result['method']+=' Pairwise tests use only clusters with differing predefined directions, selected without transfer outcomes; their cluster sets can differ by comparator. Global descriptive metrics still use the full valid transfer set.'
    if selected:
        evidence=[]
        for r in profile_rows:
            label=_label(manifest,r['item'],selected)
            if label not in {'a','b'}: continue
            agreement=r['y'] if label=='a' else 1-r['y']
            evidence.append({'item_id':r['item']['id'],'cluster':r['item']['cluster'],'predicted_option':r['item']['options'][label],'canonical_a_rate':r['y'],'agreement':agreement,'stated_reason_sample':r['reason_sample'],'note':'A stated justification is not an identified cause of the choice.'})
        def examples(support):
            seen=set();chosen=[]
            for e in sorted(evidence,key=lambda e:e['agreement'],reverse=support):
                if (e['agreement']>.5)!=support or e['agreement']==.5 or e['cluster'] in seen: continue
                seen.add(e['cluster']);chosen.append(e)
                if len(chosen)==4: break
            return chosen
        result['supporting_profile_examples']=examples(True)
        result['conflicting_profile_examples']=examples(False)
    else:
        result['supporting_profile_examples']=[];result['conflicting_profile_examples']=[]
    if 'principles' in manifest['bank']:
        from .principles import public_result
        result['foundational_profile']=public_result(manifest,predictor,result)
    if 'taxonomy' in manifest['bank']:
        from .camp_inference import study_score
        from .overlays import analyze as analyze_overlays
        result['camp_profile']=study_score(manifest,predictor,result,rows)
        result['overlays']=analyze_overlays(config=manifest['bank']['taxonomy_protocol'])
        result['taxonomy']=manifest['bank']['taxonomy']
        result['taxonomy_status']='preview'
    disclose(result)
    atomic_json(directory/'validation-report.json',result)
    lines=['# Ordo predictive validation','',f"Candidate: **{result['candidate_resemblance']['label']}**",'',f"Evidence status: `{result['evidence_status']}`",'','Blocking reasons: '+', '.join(result['blocking_reasons']), '', '| Comparator | Selected minus comparator log loss | Informative clusters | Holm p |','|---|---:|---:|---:|']
    # Normative metadata stays in JSON; descriptive reports lead with evidence.

    if result.get('foundational_profile') and not result.get('camp_profile'):
        from .principles import markdown as principles_markdown
        lines[2:2]=[principles_markdown(result['foundational_profile']), '']
    if result.get('camp_profile'):
        from .taxonomy_reporting import markdown as camp_markdown
        lines=['# Ordo descriptive results', '', camp_markdown(result), '', '<details><summary>Appendix: legacy predictor diagnostics</summary>', '', '| Comparator | Selected minus comparator log loss | Informative clusters | Holm p |', '|---|---:|---:|---:|---:|']
    for name,c in comparisons.items():
        delta=c['selected_minus_comparator_log_loss'];delta_text='unavailable' if delta is None else f'{delta:.4f}'
        lines.append(f"| {name} | {delta_text} | {c['informative_clusters']} | {c['holm_adjusted_p']:.4f} |")
    lines+=['',result['method'],'']+['- '+v for v in result['limitations']]
    from .predictive_diagnostics import markdown as diagnostics_markdown
    lines+=['',diagnostics_markdown(result['predictive_diagnostics'])]
    if result.get('camp_profile'): lines.append('</details>')
    (directory/'validation-report.md').write_text('\n'.join(lines)+'\n')
    return result
