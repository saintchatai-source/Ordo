"""Offline critic-request export/import. No implicit external model execution."""
from pathlib import Path
from .core import digest, canonical
from .validation_study import _write_locked, _read_locked
from .axiom_study import load
from .study_io import atomic_json

ROLES={'defender':'Give the strongest source-grounded defense of this narrow operationalization; identify where it stops representing the tradition.',
       'adversary':'Find a counterexample, missing premise or rival interpretation that defeats the proposed separation. Agreement is not required.',
       'source_checker':'Check the cited source locations and distinguish a text-supported claim from a developer assumption. Say unverified when source text is unavailable.'}


def export(directory,output):
    study=load(directory);root=Path(output);root.mkdir(parents=True,exist_ok=False);tasks=[]
    for name,c in study['design']['catalog']['contracts'].items():
        sources={k:study['design']['catalog']['sources'][k] for k in c['source_ids']}
        for role,instruction in ROLES.items():
            material={'contract':c,'sources':sources,'known_objection':study['machine_critique']['objections'][name]}
            task={'contract_id':name,'role':role,'material':material,'request_id':digest([study['sha256'],name,role,material])[:24],
                'prompt':instruction+'\nReview the following developer proposal. Source URLs are references, not supplied full text; do not claim verification unless you read them. Return verdict supported, challenged or unverified, a rationale, and source_ids.\n'+canonical(material)}
            tasks.append(task)
    _write_locked(root/'critic-requests.json',{'study_sha256':study['sha256'],'tasks':tasks,
        'note':'Use separate model runs if available. Distinct roles or agreement do not establish model independence or expert approval.'})
    return {'requests':len(tasks),'api_calls':0,'status':'exported_not_executed'}


def import_responses(directory,collection,rows,output):
    study=load(directory);requests=_read_locked(Path(collection)/'critic-requests.json')
    if requests['study_sha256']!=study['sha256']: raise ValueError('Critic requests belong to another study')
    specs={t['request_id']:t for t in requests['tasks']};seen=set();records=[]
    for row in rows:
        required={'request_id','provider','model','verdict','rationale','source_ids'}
        if not isinstance(row,dict) or set(row)!=required or not isinstance(row['request_id'],str) or row['request_id'] not in specs or row['request_id'] in seen:
            raise ValueError('Unknown, duplicate or malformed critic response')
        if not isinstance(row['verdict'],str) or row['verdict'] not in {'supported','challenged','unverified'} or any(not isinstance(row[k],str) or not row[k].strip() for k in ('provider','model','rationale')):
            raise ValueError('Invalid critic verdict or provenance')
        task=specs[row['request_id']]
        if not isinstance(row['source_ids'],list) or any(not isinstance(s,str) or s not in task['material']['sources'] for s in row['source_ids']):
            raise ValueError('Critic cited an unknown source identifier')
        seen.add(row['request_id']);records.append(dict(row,contract_id=task['contract_id'],role=task['role']))
    result={'study_sha256':study['sha256'],'requests_sha256':requests['sha256'],'planned':len(specs),'received':len(records),
            'critic_responses':records,'status':'external_critic_declarations_only','independent_review_established':False,
            'warning':'No automatic bank promotion, truth certification or expert approval follows from model agreement. Identity and source-reading declarations are not authenticated.'}
    path=Path(output)
    if path.exists(): raise ValueError('Critic output must be new')
    atomic_json(path,result)
    return result
