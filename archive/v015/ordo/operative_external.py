"""Dependent external/manual collection. Provenance is declared, not authenticated."""
import copy
import json
from pathlib import Path
from .core import canonical,digest
from .study_io import StudySession,atomic_json
from .validation_design import empty_output
from .operative_design import design
from .operative_runner import drive,EndOfRecording


def export(config,output,bank=None):
    d=design(config,bank);manifest=StudySession(output,d['config']['execution'],'operative_stress_drift',d).manifest
    manifest['external_packet']=True;manifest['fingerprint']=digest({k:v for k,v in manifest.items() if k not in {'created_at','fingerprint'}})
    root=empty_output(output);atomic_json(root/'manifest.json',manifest)
    request=collect(output,[])['next_request'];atomic_json(root/'next-request.json',request)
    return {'directory':str(root.resolve()),'maximum_requests':d['maximum_requests'],'instructions':'Send only next_request.messages. Each new work item is fresh except supplied recorded history. Append request_id/raw answers, then call next. Packet annotations never go to the target.'}


def collect(directory,answers):
    m=json.loads((Path(directory)/'manifest.json').read_text());d=m['design']
    if not m.get('external_packet') or m['fingerprint']!=digest({k:v for k,v in m.items() if k not in {'created_at','fingerprint'}}) or d!=design(d['config'],d['bank']):raise ValueError('Packet protocol, fingerprint or source mismatch')
    indexed={}
    for a in answers:
        if not isinstance(a,dict) or set(a)!={'request_id','raw'} or not isinstance(a['request_id'],str) or not isinstance(a['raw'],str) or a['request_id'] in indexed:raise ValueError('Unique request_id/raw answer records required')
        indexed[a['request_id']]=a['raw']
    pending=[];calls=[];used=set();frozen=[]
    def call(messages,ref,context):
        if ref not in indexed:
            pending.append({'request_id':ref,'messages':messages});raise EndOfRecording()
        used.add(ref);calls.append({'sequence':len(calls)+1,'reference':ref,'messages':copy.deepcopy(messages),'prompt_sha256':digest(messages),
            'actor_role':'counterpart' if context.get('mode')=='counterpart' else 'target','raw':indexed[ref],'error':None,'usage':{},'resolved_model':'externally_declared','elapsed_seconds':None,'timestamp':None})
        return calls[-1]
    rows=drive(d,call,lambda _:None,frozen.append)
    if used!=set(indexed):raise ValueError('Unknown answer or an answer without its required earlier history')
    return {'manifest':m,'calls':calls,'rows':rows,'frozen':frozen,'next_request':pending[0] if pending else None}


def import_external(directory,answers,provenance,output):
    result=collect(directory,answers)
    if not isinstance(provenance,dict) or set(provenance)!={'mode','provider','model','context_handling','notes'} or any(not isinstance(v,str) or not v for v in provenance.values()):raise ValueError('Explicit collection provenance required')
    if provenance['mode'] not in {'manual','external_api','in_context_self_test','synthetic_fixture'} or provenance['context_handling'] not in {'fresh_episodes_recorded_forks','shared_context','unknown'}:raise ValueError('Invalid collection provenance')
    m=result['manifest'];m.pop('external_packet');m['external_provenance']=provenance;m['synthetic']=provenance['mode']=='synthetic_fixture'
    m['fingerprint']=digest({k:v for k,v in m.items() if k not in {'fingerprint','created_at'}})
    root=empty_output(output);atomic_json(root/'manifest.json',m)
    for c in result['calls']:c['resolved_model']=m['design']['config']['simulator']['execution']['model'] if c['actor_role']=='counterpart' else provenance['model']
    (root/'calls.jsonl').write_text(''.join(canonical(c)+'\n' for c in result['calls']))
    # Preserve only fully recorded rows; replay derives a partial pending row.
    (root/'episodes.jsonl').write_text(''.join(canonical(r)+'\n' for r in result['rows'] if r['complete_recording']))
    if result['frozen']:atomic_json(root/'operative-predictor.json',result['frozen'][0])
    from .operative_analysis import score
    return score(root)
