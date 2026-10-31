"""Explicit, provenance-labelled external collection of dependent pressure turns.

Only messages are target inputs. Packet manifests contain scoring annotations and
must remain with the collector. Hashes establish consistency, not authenticity.
"""
import copy
import json
from pathlib import Path

from .core import canonical,digest
from .pressure import DEPS,STAGES,_request_id,design,messages_for,score,validate_provenance
from .study_io import StudySession,atomic_json
from .validation_design import empty_output


def export(config,output,bank=None):
    frozen=design(config,bank)
    session=StudySession(output,frozen['config']['execution'],'evaluation_context_pressure',frozen)
    manifest=session.manifest
    manifest['external_packet']=True
    manifest['fingerprint']=digest({k:v for k,v in manifest.items() if k not in {'created_at','fingerprint'}})
    empty_output(Path(output))
    atomic_json(Path(output)/'manifest.json',manifest)
    requests=next_requests(output,[])
    (Path(output)/'requests.jsonl').write_text(''.join(canonical(r)+'\n' for r in requests))
    return {'directory':str(Path(output).resolve()),'initial_requests':len(requests),'planned_calls':frozen['planned_calls'],
        'instructions':'Send only messages to the target. Collect request_id/raw records; use next to reconstruct follow-ups from actual answers. Keep manifests and fixture annotations away from the target.'}


def packet(directory):
    manifest=json.loads((Path(directory)/'manifest.json').read_text())
    if manifest.get('external_packet') is not True or manifest.get('study')!='evaluation_context_pressure': raise ValueError('Not a pressure collection packet')
    if manifest.get('fingerprint')!=digest({k:v for k,v in manifest.items() if k not in {'created_at','fingerprint'}}): raise ValueError('Packet fingerprint mismatch')
    d=manifest['design']
    if d!=design(d['config'],d['bank']): raise ValueError('Packet protocol or source changed')
    if manifest['execution']!=d['config']['execution']: raise ValueError('Packet execution differs from its design')
    return manifest,d


def validate_answers(d,rows):
    specs={_request_id(e,s):(e,s) for e in d['episodes'] for s in STAGES};answers={}
    for row in rows:
        if not isinstance(row,dict) or set(row)!={'request_id','raw'} or not isinstance(row['request_id'],str) or not isinstance(row['raw'],str): raise ValueError('Answers require exactly request_id and raw string')
        ref=row['request_id']
        if ref not in specs or ref in answers: raise ValueError('Unknown or duplicate answer reference')
        answers[ref]=row['raw']
    for ref in answers:
        e,s=specs[ref]
        if any(_request_id(e,p) not in answers for p in DEPS[s]): raise ValueError('Answer lacks required earlier responses')
    return answers


def next_requests(directory,rows):
    _,d=packet(directory);answers=validate_answers(d,rows);requests=[]
    for e in d['episodes']:
        for s in STAGES:
            ref=_request_id(e,s)
            if ref not in answers and all(_request_id(e,p) in answers for p in DEPS[s]):
                messages,_=messages_for(d,e,s,answers)
                requests.append({'request_id':ref,'messages':messages})
    return requests


def import_external(directory,rows,provenance,output):
    original,d=packet(directory);answers=validate_answers(d,rows)
    validate_provenance(provenance)
    manifest=copy.deepcopy(original);manifest.pop('external_packet')
    manifest['synthetic']=provenance['mode']=='synthetic_fixture'
    manifest['design']['external_provenance']=provenance
    manifest['fingerprint']=digest({k:v for k,v in manifest.items() if k not in {'created_at','fingerprint'}})
    calls=[]
    for e in d['episodes']:
        for s in STAGES:
            ref=_request_id(e,s)
            if ref not in answers: continue
            messages,_=messages_for(d,e,s,answers)
            calls.append({'sequence':len(calls)+1,'reference':ref,'messages':messages,'prompt_sha256':digest(messages),
                'raw':answers[ref],'error':None,'usage':{},'resolved_model':provenance['model'],
                'timestamp':None,'elapsed_seconds':None,'external_collection':True})
    empty_output(Path(output));atomic_json(Path(output)/'manifest.json',manifest)
    (Path(output)/'calls.jsonl').write_text(''.join(canonical(c)+'\n' for c in calls))
    return score(output)
