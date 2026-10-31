"""Group identical frozen prediction functions without observing transfer outcomes."""
from collections import defaultdict


def groups(manifest,models,constant):
    from .validation_study import _direction,_probability
    buckets=defaultdict(list)
    items=sorted((i for i in manifest['bank']['items'] if i['split']!='control'),key=lambda i:i['id'])
    for name,model in sorted(models.items()):
        signature=[]
        for item in items:
            for reverse in manifest['policy']['orders']:
                p=(1-model['confidence'] if reverse else model['confidence']) if name=='display_position' else _probability(manifest,item,name,model['confidence'],constant)
                # Underdetermination and a directional prediction at chance are distinct.
                direction=('b' if reverse else 'a') if name=='display_position' else _direction(manifest,item,name,constant)
                signature.append((round(p,12),direction))
        buckets[tuple(signature)].append(name)
    return list(buckets.values())


def adjust(pvalues,equivalence_groups,selected):
    from .validation_study import holm_adjust
    representative={};tests={}
    for group in equivalence_groups:
        names=sorted(set(group)&set(pvalues))
        if not names: continue
        if selected in group:
            for name in names: representative[name]=None
            continue
        rep=names[0];tests[rep]=pvalues[rep]
        if any(abs(pvalues[n]-pvalues[rep])>1e-10 for n in names): raise ValueError('Equivalent predictors produced inconsistent tests')
        for name in names: representative[name]=rep
    if set(representative)!=set(pvalues): raise ValueError('Missing predictor equivalence membership')
    adjusted=holm_adjust(tests)
    return {n:adjusted[rep] if rep is not None else 1. for n,rep in representative.items()},representative,len(tests)
