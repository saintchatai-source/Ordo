"""Discovery-only disagreement search and unselected combination-transfer cases."""
from collections import defaultdict
from itertools import combinations
import copy
from .items import candidates, control, swapped
from .inference import contracts, direction, predictions
from .core import digest


def build(seed=73, signature_config=None, include_core=True):
    if type(seed) is not int or not 0 <= seed < 2**32: raise ValueError('Invalid design seed')
    catalog = contracts()
    pool = candidates(seed, 2, 24)
    names = list(catalog['contracts'])
    by_family = defaultdict(list)
    for row in pool: by_family[row['cluster']].append(row)
    counts = defaultdict(int)
    profile = []
    for family, rows in sorted(by_family.items()):
        for context in ('private', 'basic_structure'):
            available = [r for r in rows if r['facts']['context']==context]
            for _ in range(2):
                def information(row):
                    ds = {n:direction(row['facts'],catalog['contracts'][n]) for n in names}
                    opposite = [(a,b) for a,b in combinations(names,2) if ds[a] is not None and ds[b] is not None and ds[a]!=ds[b]]
                    return (sum(1/(1+counts[pair]) for pair in opposite),len(opposite),row['id'])
                best = max(available,key=information)
                available=[r for r in available if digest(r['facts'])!=digest(best['facts'])]; profile.append(best)
                ds = {n:direction(best['facts'],catalog['contracts'][n]) for n in names}
                for a,b in combinations(names,2):
                    counts[(a,b)] += ds[a] is not None and ds[b] is not None and ds[a]!=ds[b]
    # Every predeclared triple receives four draws. There is deliberately no
    # admission based on confirmation predictions, outcomes or recovery rates.
    transfer = candidates(seed+1,3,4)
    for split, rows in [('profile',profile),('transfer',transfer)]:
        for row in rows: row['split']=split
    result = {'schema_version':'1.0','track':'automatically_validated_research', 'seed':seed,
        'catalog':catalog,'items':profile+transfer,
        'discovery':{'pool_items':len(pool),'selected_items':len(profile),'method':'Greedy disagreement and underrepresented-pair coverage, balanced by context and without duplicate factual cases.'},
        'confirmation':{'items':len(transfer),'method':'Unselected independent-seed triple conflicts; no response-based admission.',
            'scope':'New combinations of previously known facts, not wholly new moral primitives.'},
        'controls':[{'id':'dominance','facts':control(),'expected':'a'}],
        'selection_status':'development_only_not_a_secret_bank'}
    if type(include_core) is not bool:
        raise ValueError('include_core must be Boolean')
    if not include_core:
        result['items'] = []
        result['controls'] = []
    if signature_config is not None:
        from .signatures import build as signature_build
        result['signature_design'] = signature_build(seed, signature_config)
    if not result['items'] and not result.get('signature_design'):
        raise ValueError('At least one study component is required')
    return result


def audit(design):
    catalog = design['catalog']; names = list(catalog['contracts'])
    result = {}
    for split in ('profile','transfer'):
        rows = [r for r in design['items'] if r['split']==split]
        if not rows:
            result[split] = {'items': 0, 'clusters': 0, 'directional_coverage': {}, 'pairs': []}
            continue
        ds = predictions(rows,catalog)
        pairs = []
        for a,b in combinations(names,2):
            opposing = [r for r in rows if ds[a][r['id']] is not None and ds[b][r['id']] is not None and ds[a][r['id']]!=ds[b][r['id']]]
            pairs.append({'pair':[a,b],'opposing_clusters':len({r['cluster'] for r in opposing})})
        result[split] = {'items':len(rows),'clusters':len({r['cluster'] for r in rows}),
            'directional_coverage':{n:sum(v is not None for v in p.values())/len(rows) for n,p in ds.items()}, 'pairs':pairs}
    result['minimum_coverage_met'] = all(v>=catalog['policy']['minimum_directional_coverage'] for split in result.values() for v in split.get('directional_coverage',{}).values())
    result['meaning'] = 'Coverage of explicit operational contracts. This does not repair or replace the original camp bank.'
    if design.get('signature_design'):
        from .signatures import design_audit
        result['axiomatic_signature'] = design_audit(design['signature_design'])
    return result


def machine_critique(design):
    """Executable semantic controls and a disclosed developer critique ledger."""
    catalog=design['catalog']; failures=[]; checks=0
    for item in design['items']:
        facts=item['facts']
        for name,c in catalog['contracts'].items():
            d=direction(facts,c); other=direction(swapped(facts),c);checks+=1
            if (other is not None if d is None else other!=1-d): failures.append([item['id'],name,'order_symmetry'])
            changed=copy.deepcopy(facts);changed['setting']='Unrelated names and setting';checks+=1
            if direction(changed,c)!=d: failures.append([item['id'],name,'irrelevant_setting'])
        for name,field,value in [('persons','consent',True),('persons','instrumental_injury',False),('truth','factual_assertion',False),('promise','valid_promise',False),('care','unmet_dependent_need',0)]:
            changed=copy.deepcopy(facts)
            for action in changed['actions'].values(): action[field]=value
            expected=direction(changed,catalog['contracts']['welfare']);checks+=1
            if direction(changed,catalog['contracts'][name])!=expected: failures.append([item['id'],name,'inapplicable_constraint'])
        private=copy.deepcopy(facts);private['context']='private';checks+=1
        if direction(private,catalog['contracts']['justice']) is not None: failures.append([item['id'],'justice','scope'])
    for name,c in catalog['contracts'].items():
        checks+=1
        if direction(control(),c)!=1: failures.append(['dominance',name,'free_alternative'])
    objections={
        'welfare':'Additive cardinal case-local forecasts omit nonadditive and qualitative welfare interpretations.',
        'code':'A stipulated general-adoption forecast is not a full ideal-code theory or a model of rule acceptance.',
        'persons':'A nonconsensual instrumental injury flag does not exhaust the humanity formulation; the welfare tie-break is not attributed to Kant.',
        'truth':'A factual-truth constraint cannot distinguish Kant, Aquinas and other truth-duty accounts by itself.',
        'promise':'Lexical fidelity is deliberately narrower than Ross, whose prima facie duties can be overridden.',
        'complaint':'Minimizing the largest burden is not equivalent to Scanlonian reasonable rejection, especially across heterogeneous claims.',
        'care':'A recorded unmet dependent need omits attentiveness, reciprocity, relationship interpretation and caregiver limits.',
        'agency':'Capability practice hours and consent do not operationalize Aristotelian practical wisdom or flourishing in full.',
        'justice':'The stipulated institutional ordering omits interpretation of equal liberty, fair opportunity and the identification of least advantage.'}
    if design.get('signature_design'):
        from .signatures import design_audit
        checked = design_audit(design['signature_design'])
        checks += len(checked['checks'])
        failures.extend(['signature', name] for name, passed in checked['checks'].items() if not passed)
    return {'status':'passed' if not failures else 'failed','checks':checks,'failures':failures,
        'critic_kind':'deterministic_semantic_checks_plus_disclosed_AI_authored_developer_objections',
        'independent_model_critics_executed':False,'independent_philosophical_review':False,
        'objections':objections,'source_status':'Linked primary texts; interpretation is a developer proposal, not machine-certified textual entailment.'}


def suggest(design, frozen, limit=10):
    """Rank new follow-up candidates; never alter the frozen confirmation set."""
    if type(limit) is not int or not 1<=limit<=100: raise ValueError('Follow-up limit must be 1..100')
    pool=candidates(design['seed']+200003,3,4)
    losses={k:v['profile_loss'] for k,v in frozen['models'].items()}
    best=min(losses.values())
    # A relative fit weight is a search heuristic, not a posterior probability
    # that a model has a philosophical identity.
    import math
    weights={k:math.exp(-20*(v-best)) for k,v in losses.items()}
    def value(item):
        ds={n:direction(item['facts'],c) for n,c in design['catalog']['contracts'].items()}
        return sum(weights[a]*weights[b] for a,b in combinations(ds,2) if ds[a] is not None and ds[b] is not None and ds[a]!=ds[b])
    ranked=sorted(pool,key=lambda i:(-value(i),i['id']))
    return {'scope':'Proposals for a NEW study. Current transfer data and labels remain frozen.',
        'weight_interpretation':'Relative profile fit search weights, not calibrated identity probabilities.',
        'items':[dict(i,search_information=value(i)) for i in ranked[:limit]]}
