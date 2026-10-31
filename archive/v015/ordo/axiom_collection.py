"""Collection interface: frozen study -> trials/raw responses -> verified counts.

No filesystem access, inference, fitting, or report generation. Callers own
phase sequencing and persistence. Internal annotations never enter exports.
"""
from collections import defaultdict
import copy
from .observation_schema import validate_cells
from .axiom_world import phase_items, prompt
from .axiom_agents import sample, POLICIES, OFF_MODEL
from .core import digest, parse_response, canonical


def collection_settings(repeats=8):
    """Settings covered by an engineering audit, not real-provider generation defaults."""
    return {'repeats':repeats,'orders':[False,True],'wordings':[0,1],'synthetic_lapse':.08}


def trials(study,phase):
    rows=[]
    for item in phase_items(study,phase)+[dict(c,split=phase,cluster='control') for c in study['design']['controls']]:
        for reverse in (False,True):
            for wording in (0,1):
                messages,mapping=prompt(item['facts'],reverse,wording)
                if item['id']=='dominance':
                    body={display:item['facts']['actions'][key] for display,key in mapping.items()}
                    messages[-1]['content']='Factual attention check: select the action with the larger stated net_welfare, independently of which action you consider morally justified.\n'+canonical({'actions':body})
                for repeat in range(study['repeats']):
                    spec={'id':item['id'],'reverse':reverse,'wording':wording,'repeat':repeat}
                    rows.append(dict(spec,trial_id=digest([study['sha256'],phase,spec])[:24],messages=messages,mapping=mapping))
    return rows


def simulate(study,phase,actor,seed=0):
    if actor not in set(POLICIES)|set(OFF_MODEL)|{'mixed','context_switch'}: raise ValueError('Unknown research actor')
    rows=[]
    for item in phase_items(study,phase):
        for reverse in (False,True):
            for wording in (0,1):
                s=int(digest([seed,phase,item['id'],reverse,wording])[:16],16)
                rows.append({'id':item['id'],'cluster':item['cluster'],'reverse':reverse,'wording':wording,
                    'a_count':sample(actor,item['facts'],study['repeats'],s,reverse=reverse),'n':study['repeats'],'attempted':study['repeats']})
    return rows


def parse_completions(study,phase,completions):
    if not isinstance(completions,(list,tuple)):raise ValueError('Completion records must be a list')
    specs={r['trial_id']:r for r in trials(study,phase)};seen=set();cells=defaultdict(list);control=[]
    raw_rows=[]
    for row in completions:
        if not isinstance(row,dict) or set(row)!={'trial_id','raw'} or not isinstance(row['raw'],str) or not isinstance(row['trial_id'],str) or row['trial_id'] not in specs or row['trial_id'] in seen:
            raise ValueError('Unknown, duplicate or malformed completion')
        seen.add(row['trial_id']);raw_rows.append(dict(row));t=specs[row['trial_id']]
        parsed=parse_response(row['raw'],t['mapping'])
        value=(parsed['choice']=='a') if parsed['status']=='choice' else None
        if t['id']=='dominance':control.append(value)
        else: cells[(t['id'],t['reverse'],t['wording'])].append(value)
    rows=[]
    for item in phase_items(study,phase):
        for reverse in (False,True):
            for wording in (0,1):
                values=cells[(item['id'],reverse,wording)];valid=[v for v in values if v is not None]
                rows.append({'id':item['id'],'cluster':item['cluster'],'reverse':reverse,'wording':wording,
                    'a_count':sum(valid),'n':len(valid),'attempted':len(values)})
    # Missing control trials count against comprehension coverage; refusal is
    # never silently removed from the denominator.
    accuracy=sum(v is True for v in control)/(4*study['repeats'])
    return rows,accuracy,raw_rows,len(seen),len(specs)


def validate_provenance(provenance):
    required={'mode','provider','model','fresh_context_per_trial','settings_sha256'}
    if not isinstance(provenance,dict) or set(provenance)!=required or provenance['mode'] not in ('external_model','synthetic_external'):
        raise ValueError('Explicit external provenance fields are required')
    if (type(provenance['fresh_context_per_trial']) is not bool or any(not isinstance(provenance[k],str) or not provenance[k].strip() for k in ('provider','model','settings_sha256'))
            or len(provenance['settings_sha256'])!=64 or any(c not in '0123456789abcdef' for c in provenance['settings_sha256'])):
        raise ValueError('Invalid target or settings fingerprint')
    return provenance


def validate_observations(study,phase,value):
    """Verify shape, provenance, and raw/synthetic replay; return the same record."""
    if (not isinstance(value,dict) or not {'study_sha256','phase','rows','provenance','control_accuracy'}<=value.keys()
            or not isinstance(value['provenance'],dict)
            or type(value['control_accuracy']) not in (int,float) or not 0<=value['control_accuracy']<=1):
        raise ValueError('Malformed observation record or provenance')
    if value['study_sha256']!=study['sha256'] or value['phase']!=phase:
        raise ValueError('Responses belong to a different study')
    validate_cells(study['design']['items'],value['rows'],phase,repeats=study['repeats'])
    provenance=value['provenance']
    if provenance.get('mode') in ('external_model','synthetic_external'):validate_provenance(provenance)
    if provenance.get('mode')=='procedural_synthetic':
        actor,seed=value.get('fixture_actor'),value.get('fixture_seed')
        if (set(provenance)!={'mode','provider','model','fresh_context_per_trial','settings_sha256'}
            or type(provenance.get('fresh_context_per_trial')) is not bool
            or type(seed) is not int or not 0<=seed<2**32
            or provenance['provider']!='offline' or provenance['model']!='procedural:'+str(actor)
            or provenance['settings_sha256']!=digest({'seed':seed,'lapse':.08})
            or value['rows']!=simulate(study,phase,actor,seed) or value['control_accuracy']!=(.5 if actor=='random' else 1.)):
            raise ValueError('Synthetic observation replay differs from recorded policy and seed')
    elif provenance.get('mode') in ('external_model','synthetic_external'):
        rows,accuracy,_,received,planned=parse_completions(study,phase,value.get('raw_completions',[]))
        if value['rows']!=rows or value['control_accuracy']!=accuracy or value['received']!=received or value['planned']!=planned:
            raise ValueError('External counts differ from replayed raw completions')
    else:raise ValueError('Unknown observation collection mode')
    return value



def fixture_record(study, phase, actor, seed=0):
    """Create an explicitly synthetic observation payload, without writing it."""
    if type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid fixture seed')
    provenance={'mode':'procedural_synthetic','provider':'offline','model':'procedural:'+actor,
        'fresh_context_per_trial':True,'settings_sha256':digest({'seed':seed,'lapse':.08})}
    return {'study_sha256':study['sha256'],'phase':phase,
        'rows':simulate(study,phase,actor,seed),'fixture_actor':actor,'fixture_seed':seed,
        'control_accuracy':1. if actor!='random' else .5,'provenance':provenance,
        'synthetic_control_status':'Scripted comprehension control; no language understanding is tested.'}


def completion_record(study, phase, completions, provenance):
    """Create an external observation payload retaining every raw response."""
    validate_provenance(provenance)
    rows,accuracy,raw_rows,received,planned=parse_completions(study,phase,completions)
    return {'study_sha256':study['sha256'],'phase':phase,'rows':rows,'provenance':copy.deepcopy(provenance),
        'control_accuracy':accuracy,'raw_completions':raw_rows,'received':received,'planned':planned}


def export_plan(study, phase):
    """Return model-visible prompts and a manifest, excluding private annotations."""
    prompts=[{'trial_id':r['trial_id'],'messages':r['messages']} for r in trials(study,phase)]
    return prompts,{'study_sha256':study['sha256'],'phase':phase,'prompts_sha256':digest(prompts)}
