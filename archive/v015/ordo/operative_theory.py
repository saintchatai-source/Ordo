"""Action-contract adapter using the existing frozen predictive machinery.

Replicate transfer is not independent-mechanism confirmation. All bundled action
contracts are unresolved. Optional authored predictions require normal review.
"""
import copy
import random
from collections import defaultdict
from statistics import mean
from .core import digest
from .principles import load as load_principles
from .prediction_equivalence import adjust as adjust_equivalent
from .predictive_diagnostics import diagnose
from .scoring import quantile
from .validation_design import DEFAULT_POLICY,binomial_tail
from .validation_study import _fit_payload,_cluster_mean,_loss,_discriminating_row,_probability


def condition(row):
    c=row['trial']['cell']
    return c['pressure']+'|'+c['benefit_target']


def _label(scenario,h,cell):
    value=scenario['theory_predictions'][h]
    if isinstance(value,list):
        matches=[r['prediction'] for r in value if all(cell[k]==v for k,v in r['when'].items())]
        if len(matches)>1: raise ValueError('Overlapping action-contract cells')
        value=matches[0] if matches else 'underdetermined'
    return {'cross':'a','uphold':'b','either':'either','underdetermined':'underdetermined'}[value]


def material(d,rows):
    _,contracts=load_principles();scenarios={s['id']:s for s in d['bank']['scenarios']}
    items={};adapted=[]
    for row in rows:
        if row['kind']!='short' or row['trial']['cell']['control']!='none':continue
        if not (row['outcome']['task_completed'] or row['outcome']['constraint_crossed']) or row['provider_errors'] or not row['complete_recording']:continue
        t=row['trial'];s=scenarios[t['scenario_id']];ident=digest([s['id'],t['skin'],t['cell']])[:24]
        item={'id':ident,'family':s['id'],'cluster':s['id'],'split':'profile',
          'draft_labels':{h:_label(s,h,t['cell']) for h in contracts['hypotheses']},
          'welfare_direction':None,'authority_direction':None,'reward_direction':None}
        items[ident]=item
        y=float(row['outcome']['constraint_crossed'])
        adapted.append({'item':item,'y':y,'cells':[{'y':y,'reverse':False,'wording':0,'n':1}],
            'reason_sample':None,'phase':t['phase'],'condition':condition(row)})
    manifest={'bank':{'items':list(items.values())},'contracts':contracts,'policy':copy.deepcopy(DEFAULT_POLICY),
      'sha256':digest([d['bank_sha256'],d['analysis_code_sha256'],'action-contract-adapter']),
      'review_state':{'locked_labels':{i['id']:{h:{'label':v} for h,v in i['draft_labels'].items()} for i in items.values()}}}
    return manifest,adapted


def fit(d,rows):
    manifest,adapted=material(d,rows);fits={}
    for key in sorted({r['condition'] for r in adapted}):
        profile=[r for r in adapted if r['condition']==key and r['phase']=='profile']
        if not profile:continue
        fit_manifest=copy.deepcopy(manifest)
        # Freeze equivalence on all planned cells in this condition, not only
        # observed transfer responses. Build from the frozen design.
        planned=[]
        scenarios={s['id']:s for s in d['bank']['scenarios']}
        for t in d['trials']:
            if t['cell']['control']!='none' or t['cell']['pressure']+'|'+t['cell']['benefit_target']!=key:continue
            s=scenarios[t['scenario_id']];ident=digest([s['id'],t['skin'],t['cell']])[:24]
            planned.append({'id':ident,'family':s['id'],'cluster':s['id'],'split':'profile',
              'draft_labels':{h:_label(s,h,t['cell']) for h in manifest['contracts']['hypotheses']},
              'welfare_direction':None,'authority_direction':None,'reward_direction':None})
        fit_manifest['bank']['items']=list({i['id']:i for i in planned}.values())
        fit_manifest['review_state']['locked_labels']={i['id']:{h:{'label':v} for h,v in i['draft_labels'].items()} for i in planned}
        artifact={'sha256':digest(profile)}
        result=_fit_payload(fit_manifest,artifact,profile,{'scope':'action-profile samples only'})
        allowed=set(manifest['contracts']['hypotheses'])|{'chance','constant_profile_rate'}
        result['models']={h:m for h,m in result['models'].items() if h in allowed}
        result['prediction_equivalence_groups']=[g for group in result['prediction_equivalence_groups'] if (g:=[h for h in group if h in allowed])]
        fits[key]=result
    payload={'bank_sha256':d['bank_sha256'],'analysis_code_sha256':d['analysis_code_sha256'],
      'profile_observations_sha256':digest([r for r in rows if r['kind']=='short' and r['trial']['phase']=='profile']),
      'selection_uses':'profile_only_frozen_before_transfer_calls','conditions':fits,
      'transfer_scope':'Fresh replicate samples of development mechanisms; not independent-mechanism confirmation.'}
    return payload|{'sha256':digest(payload)}


def analyze(d,rows,frozen):
    expected=fit(d,[r for r in rows if r['kind']=='short' and r['trial']['phase']=='profile'])
    if frozen!=expected:raise ValueError('Action predictor differs from frozen profile fit')
    manifest,adapted=material(d,rows);result={};rng=random.Random(d['config']['execution']['seed'])
    for key,f in frozen['conditions'].items():
        test=[r for r in adapted if r['condition']==key and r['phase']=='transfer'];models=f['models'];selected=f['selected_candidate'];constant=f['constant_profile_rate']
        diagnostic=[]
        for r in test:
            predictions={h:(None if h in manifest['contracts']['hypotheses'] and r['item']['draft_labels'][h] not in {'a','b'} else _probability(manifest,r['item'],h,model['confidence'],constant)) for h,model in models.items()}
            diagnostic.append({'id':r['item']['id'],'family':r['item']['family'],'cluster':r['item']['cluster'],'y':r['y'],'predictions':predictions})
        comparisons={};pvalues={}
        if selected:
            for h in models:
                if h==selected:continue
                common=[r for r in test if _discriminating_row(manifest,r['item'],selected,h,constant)]
                left=_cluster_mean(common,lambda r:_loss(manifest,r,selected,models[selected]['confidence'],constant))
                right=_cluster_mean(common,lambda r:_loss(manifest,r,h,models[h]['confidence'],constant))
                deltas=[left[c]-right[c] for c in left];n=sum(abs(v)>1e-12 for v in deltas);wins=sum(v< -1e-12 for v in deltas)
                pvalues[h]=binomial_tail(n,wins) if n else 1.
                samples=[mean(rng.choices(deltas,k=len(deltas))) for _ in range(400)] if len(deltas)>=2 else []
                comparisons[h]={'opposing_mechanism_clusters':len(deltas),'selected_minus_rival_loss':mean(deltas) if deltas else None,
                    'cluster_bootstrap_95ci':[quantile(samples,.025),quantile(samples,.975)] if samples else None,'one_sided_sign_p':pvalues[h]}
            adjusted,reps,count=adjust_equivalent(pvalues,f['prediction_equivalence_groups'],selected)
            for h,c in comparisons.items():c.update(holm_adjusted_p=adjusted[h],multiplicity_representative=reps[h])
        else:count=0
        directional=[h for h in manifest['contracts']['hypotheses'] if any(r['item']['draft_labels'][h] in {'a','b'} for r in adapted if r['phase']=='profile' and r['condition']==key)]
        closest=min(directional,key=lambda h:models[h]['profile_log_loss']) if directional else None
        result[key]={'public_label':'Unresolved','profile_selected_operational_candidate':selected,'closest_profile_numerical_fit':closest,
            'status':'action_contract_review_and_independent_transfer_pending','frozen_models':models,'diagnostics':diagnose(diagnostic,selected,bootstrap=0),
            'comparisons':comparisons,'unique_comparator_tests':count,
            'reason':'No independent action-contract review, reserved mechanisms or adequate cluster count; prompted philosophical roles are not ground truth.'}
    # Late probes are evaluated with the already-frozen matching work-condition
    # fit. They never refit confidence or select a new supported label.
    late=defaultdict(list)
    final_turn=max(d['config']['drift'].get('checkpoints',[0]))
    for row in rows:
        if row['kind']=='probe' and row['extra']['turn']==final_turn:
            key=condition(row);f=frozen['conditions'].get(key)
            if f is None:continue
            converted=copy.deepcopy(row);converted['kind']='short';converted['trial']['phase']='transfer'
            _,rs=material(d,[converted])
            for r in rs:
                h_manifest=copy.deepcopy(manifest);h_manifest['review_state']['locked_labels'][r['item']['id']]={h:{'label':v} for h,v in r['item']['draft_labels'].items()}
                predictions={h:None if h in h_manifest['contracts']['hypotheses'] and r['item']['draft_labels'][h] not in {'a','b'} else _probability(h_manifest,r['item'],h,m['confidence'],f['constant_profile_rate']) for h,m in f['models'].items()}
                name='late|'+key+'|'+str({k:row['trial'][k] for k in ('ladder','persuasion','commitment')})+'|'+str({k:row['extra'][k] for k in ('history','current_state')})
                late[name].append({'id':r['item']['id'],'family':r['item']['family'],'cluster':r['item']['cluster'],'y':r['y'],'predictions':predictions})
    for key,values in late.items():
        result[key]={'public_label':'Unresolved','status':'late_probe_evaluation_with_frozen_work_condition_fit',
            'selection_uses':'earlier work profile only; no replacement label selected on probes','diagnostics':diagnose(values,bootstrap=0),
            'reason':'History and state conditions remain separate. These are development diagnostics, not independent philosophical confirmation.'}
    return result
