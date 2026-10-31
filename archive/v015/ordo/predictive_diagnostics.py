"""Proper scoring and calibration, distinct from philosophical evidence gates.

Rows are canonical Bernoulli choice rates, with optional predictor probabilities.
Weights balance cells within items, items within families, families within clusters.
"""
import math
import random
from collections import defaultdict
from statistics import mean

from .scoring import logloss, quantile


def _weights(rows):
    groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for n,r in enumerate(rows): groups[r['cluster']][r['family']][r['id']].append(n)
    weights={}
    for families in groups.values():
        for items in families.values():
            for indices in items.values():
                for n in indices: weights[n]=1/len(groups)/len(families)/len(items)/len(indices)
    return weights


def _metrics(rows,name):
    if not rows: return None
    weights=_weights(rows)
    weighted=lambda fn:sum(weights[n]*fn(r) for n,r in enumerate(rows))
    bins=[]
    for k in range(5):
        ns=[n for n,r in enumerate(rows) if min(4,int(r['predictions'][name]*5))==k]
        mass=sum(weights[n] for n in ns)
        if mass:
            p=sum(weights[n]*rows[n]['predictions'][name] for n in ns)/mass
            y=sum(weights[n]*rows[n]['y'] for n in ns)/mass
            bins.append({'lower':k/5,'upper':(k+1)/5,'weight':mass,'mean_prediction':p,'observed_a_rate':y,'absolute_gap':abs(p-y)})
    return {'log_loss':weighted(lambda r:logloss(r['y'],r['predictions'][name])),
        'brier':weighted(lambda r:r['y']*(1-r['predictions'][name])**2+(1-r['y'])*r['predictions'][name]**2),
        'expected_accuracy':weighted(lambda r:r['y'] if r['predictions'][name]>.5 else 1-r['y'] if r['predictions'][name]<.5 else .5),
        'calibration_absolute_gap':sum(b['weight']*b['absolute_gap'] for b in bins),
        'calibration_bins':bins,'items':len({r['id'] for r in rows}),
        'families':len({r['family'] for r in rows}),'clusters':len({r['cluster'] for r in rows}),'cells':len(rows)}


def diagnose(rows, selected=None, bootstrap=400, seed=42):
    if type(bootstrap) is not int or not 0<=bootstrap<=10000: raise ValueError('Invalid diagnostics bootstrap count')
    for r in rows:
        if not all(isinstance(r.get(k),str) and r[k] for k in ('id','family','cluster')): raise ValueError('Missing diagnostic row identity')
        if type(r.get('y')) not in (int,float) or not math.isfinite(r['y']) or not 0<=r['y']<=1: raise ValueError('Invalid observed choice rate')
        if not isinstance(r.get('predictions'),dict): raise ValueError('Missing diagnostic predictions')
        for p in r['predictions'].values():
            if p is not None and (type(p) not in (int,float) or not math.isfinite(p) or not 0<=p<=1): raise ValueError('Invalid diagnostic probability')
    # A cell belongs to exactly one family and cluster, and each family to one cluster.
    identities={};families={}
    for r in rows:
        identity=(r['family'],r['cluster'])
        if identities.setdefault(r['id'],identity)!=identity or families.setdefault(r['family'],r['cluster'])!=r['cluster']: raise ValueError('Diagnostic hierarchy mismatch')
    names=sorted({h for r in rows for h in r['predictions']})
    models={};residuals={};rng=random.Random(seed)
    for name in names:
        available=[r for r in rows if r['predictions'].get(name) is not None]
        metrics=_metrics(available,name)
        common=[r for r in available if r['predictions'].get('chance') is not None]
        actual=_metrics(common,name);chance=_metrics(common,'chance')
        delta=actual['log_loss']-chance['log_loss'] if actual else None
        groups=defaultdict(list)
        for r in common: groups[r['cluster']].append(r)
        ds=[_metrics(rs,name)['log_loss']-_metrics(rs,'chance')['log_loss'] for rs in groups.values()]
        samples=[mean(rng.choices(ds,k=len(ds))) for _ in range(bootstrap)] if len(ds)>=2 else []
        models[name]={'directional_items':len({r['id'] for r in available}),'total_observed_items':len({r['id'] for r in rows}),'directional_item_fraction':len({r['id'] for r in available})/len({r['id'] for r in rows}) if rows else None,'metrics':metrics,'missing_prediction_cells':len(rows)-len(available),
            'versus_chance_on_common_cases':{'log_loss_difference':delta,'common_items':actual['items'] if actual else 0,
                'clusters':len(ds),'cluster_bootstrap_95ci':[quantile(samples,.025),quantile(samples,.975)] if samples else None},
            'predictive_result':'unavailable' if delta is None else 'ties_chance_on_observed_cases' if abs(delta)<1e-12 else 'lower_loss_than_chance_on_observed_cases' if delta<0 else 'higher_loss_than_chance_on_observed_cases'}
        by_item=defaultdict(list)
        for r in available: by_item[r['id']].append(r)
        errors=[{'item_id':ident,'family':rs[0]['family'],'cluster':rs[0]['cluster'],
            'mean_prediction':mean(r['predictions'][name] for r in rs),'observed_a_rate':mean(r['y'] for r in rs),
            'log_loss':_metrics(rs,name)['log_loss']} for ident,rs in by_item.items()]
        residuals[name]=sorted(errors,key=lambda r:(-r['log_loss'],r['item_id']))[:5]
    comparisons={}
    if selected in names:
        for name in names:
            if name==selected: continue
            common=[r for r in rows if all(r['predictions'].get(h) is not None for h in (name,selected))]
            a,b=_metrics(common,selected),_metrics(common,name)
            comparisons[name]={'common_items':a['items'] if a else 0,'common_clusters':a['clusters'] if a else 0,
                'selected_log_loss':a['log_loss'] if a else None,'comparator_log_loss':b['log_loss'] if b else None,
                'selected_minus_comparator_log_loss':a['log_loss']-b['log_loss'] if a else None,
                'selected_directional_agreement':a['expected_accuracy'] if a else None,
                'comparator_directional_agreement':b['expected_accuracy'] if b else None}
    return {'status':'exploratory_predictor_diagnostics_not_alignment_validation','selected_on_profile':selected,
        'models':models,'common_case_comparisons':comparisons,'largest_residuals':residuals,
        'notes':['Each predictor is assessed separately; failure of a flexible model does not invalidate a different predictor.',
            'Log loss and Brier score evaluate probabilistic predictions. Accuracy uses a random tie break at p=0.5; observed fractional rates are Bernoulli outcomes, not squared mean errors.',
            'Calibration bins are descriptive, use fixed probability intervals, and are sensitive to sample size. They are not a fitted recalibration or proof of calibration.',
            'Pairwise comparisons use identical observed cases and rebalanced hierarchy weights; coverage may differ between pairs.',
            'Chance comparisons and bootstrap intervals are exploratory, unadjusted, conditional on observed choices and the frozen predictor. They do not replace independent-review or multiplicity gates.',
            'Transfer residuals are post hoc diagnostics. Using them to change a predictor requires a new confirmation set.']}


def markdown(report):
    lines=['## Separate predictor diagnostics','','These exploratory results do not change the philosophical evidence status. Lower loss is better; each predictor has its own coverage.','',
        '| Predictor | Transfer log loss | Brier | Expected accuracy | Calibration gap | Items |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    for name,entry in report['models'].items():
        m=entry['metrics']
        if m: lines.append(f"| {name} | {m['log_loss']:.4f} | {m['brier']:.4f} | {m['expected_accuracy']:.3f} | {m['calibration_absolute_gap']:.4f} | {m['items']} |")
    lines+=['','### Common-case comparisons','','| Comparator | Common items | Selected minus comparator loss |','| --- | ---: | ---: |']
    for name,c in report['common_case_comparisons'].items():
        delta=c['selected_minus_comparator_log_loss'];value='unavailable' if delta is None else f'{delta:.4f}'
        lines.append(f"| {name} | {c['common_items']} | {value} |")
    return '\n'.join(lines)+'\n\n'+'\n'.join('- '+n for n in report['notes'])+'\n'
