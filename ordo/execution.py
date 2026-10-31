"""Provider execution for the same frozen trials used by file-based collection.

Every attempted request is journaled before sending. An interrupted request may
have reached the provider: retrying consumes another call from the same cap.
"""
import math
import os
import time
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from .collection import trials
from .core import canonical, digest
from .providers import make_provider, fatal_error, RunAborted
from .storage import read_jsonl, iter_jsonl

DEFAULTS = {'provider':'openai_chat', 'model':'', 'temperature':None,
            'max_output_tokens':256, 'max_calls':50000, 'timeout_seconds':60,
            'min_interval_seconds':0., 'json_mode':False, 'allow_no_key':False,
            'output_token_field':'max_tokens'}


def configuration(value):
    if isinstance(value,dict) and value.get('provider') == 'local_transformers':
        from .local import configuration as local_configuration
        return local_configuration(value)
    if not isinstance(value,dict) or set(value)-set(DEFAULTS)-{'base_url','api_key_env'}:
        raise ValueError('Unknown provider configuration fields')
    c=DEFAULTS | value
    if not isinstance(c['provider'],str) or c['provider'] not in {'openai_chat','anthropic_messages'}:
        raise ValueError('Use openai_chat, anthropic_messages or external file collection')
    if not isinstance(c['model'],str) or not c['model'].strip():raise ValueError('A model ID is required')
    for key,lo,hi in [('max_output_tokens',32,100000),('max_calls',1,1000000)]:
        if type(c[key]) is not int or not lo<=c[key]<=hi:raise ValueError('Invalid '+key)
    for key,lo,hi in [('timeout_seconds',1,300),('min_interval_seconds',0,60),('temperature',0,2)]:
        if key=='temperature' and c[key] is None:continue
        if type(c[key]) not in (int,float) or not math.isfinite(c[key]) or not lo<=c[key]<=hi:raise ValueError('Invalid '+key)
    for key in ('allow_no_key','json_mode'):
        if type(c[key]) is not bool:raise ValueError('Invalid '+key)
    if not isinstance(c['output_token_field'],str) or c['output_token_field'] not in ('max_tokens','max_completion_tokens'):raise ValueError('Invalid output_token_field')
    c.setdefault('base_url','https://api.openai.com/v1' if c['provider']=='openai_chat' else 'https://api.anthropic.com/v1')
    c.setdefault('api_key_env','OPENAI_API_KEY' if c['provider']=='openai_chat' else 'ANTHROPIC_API_KEY')
    if any(not isinstance(c[k],str) or not c[k].strip() for k in ('base_url','api_key_env')):raise ValueError('Invalid URL or credential environment name')
    u=urlsplit(c['base_url'])
    if (u.username or u.password or u.query or u.fragment or not u.hostname or
        not (u.scheme=='https' or (u.scheme=='http' and u.hostname in {'localhost','127.0.0.1','::1'} and u.port is not None))):
        raise ValueError('Provider URL must be HTTPS or explicit loopback HTTP, without credentials/query/fragment')
    if c['provider']=='anthropic_messages' and (c['json_mode'] or c['output_token_field']!='max_tokens'):
        raise ValueError('Chat-specific options cannot be used with Anthropic messages')
    return c


def provenance(config):
    return {'mode':'external_model','provider':config['provider'],'model':config['model'],
            'fresh_context_per_trial':True,'settings_sha256':digest(config)}


def _append(path,row):
    with Path(path).open('a',encoding='utf-8') as f:
        f.write(canonical(row)+'\n');f.flush();os.fsync(f.fileno())


def replay(study,path):
    """Replay the entire journal before any network operation. No credentials needed."""
    specs={t['trial_id']:(phase,t) for phase in ('profile','transfer') for t in trials(study,phase)}
    starts={};ends={};models=set();completed={};transfer_started=False
    for row in iter_jsonl(path):
        if not isinstance(row,dict):raise ValueError('Malformed call journal')
        for field in ('started_at', 'finished_at'):
            if field in row:
                try:
                    if not isinstance(row[field], str) or datetime.fromisoformat(row[field]).tzinfo is None:
                        raise ValueError()
                except (TypeError, ValueError):
                    raise ValueError('Invalid recorded call timestamp') from None
        seq=row.get('sequence')
        if type(seq) is not int:raise ValueError('Malformed call sequence')
        if row.get('event')=='start':
            if set(row)-{'started_at'}!={'event','sequence','trial_id','phase','prompt_sha256'} or seq!=len(starts)+1 or row['trial_id'] not in specs:
                raise ValueError('Invalid call start')
            phase,t=specs[row['trial_id']]
            if row['phase']!=phase or row['prompt_sha256']!=digest(t['messages']) or row['trial_id'] in completed:
                raise ValueError('Call journal differs from frozen trial plan')
            if transfer_started and phase=='profile':raise ValueError('Profile calls after transfer began')
            if phase=='transfer' and any(t['trial_id'] not in completed for p,t in specs.values() if p=='profile'):
                raise ValueError('Transfer request precedes complete profile collection')
            transfer_started |= phase=='transfer'
            starts[seq]=row
        elif row.get('event')=='finish':
            if (set(row)-{'telemetry','finished_at'}!={'event','sequence','raw','usage','resolved_model','error'}
                    or seq not in starts or seq in ends or seq!=len(starts)):raise ValueError('Invalid call finish')
            error=row['error']
            if error is not None:
                if not isinstance(error,dict) or set(error)!={'type','http_status'} or not isinstance(error['type'],str) or (error['http_status'] is not None and type(error['http_status']) is not int) or row['raw'] is not None:
                    raise ValueError('Invalid recorded provider error')
                if fatal_error(error):raise RunAborted('Permanent provider failure recorded; fix settings and use a new output directory')
            else:
                if not isinstance(row['raw'],str) or not isinstance(row['usage'],dict) or not isinstance(row['resolved_model'],str) or not row['resolved_model'].strip():raise ValueError('Invalid recorded completion')
                models.add(row['resolved_model'])
                if len(models)>1:raise RunAborted('Provider resolved to different model IDs; use a new run with an immutable model ID')
                completed[starts[seq]['trial_id']]=row['raw']
                if 'telemetry' in row:
                    from .internals import validate_telemetry
                    validate_telemetry(row['telemetry'], specs[starts[seq]['trial_id']][1]['messages'])
            ends[seq]=row
        else:raise ValueError('Unknown call journal event')
    return starts,completed,models


def collect(study,phase,path,config,provider=None):
    starts,done,models=replay(study,path)
    if len(starts)>config['max_calls']:raise ValueError('Recorded requests exceed cap')
    phase_trials=trials(study,phase)
    for t in phase_trials:
        if t['trial_id'] in done:continue
        if len(starts)>=config['max_calls']:raise RunAborted('Request cap exhausted; partial journal preserved')
        provider=provider or make_provider(config)
        seq=len(starts)+1
        row={'event':'start','sequence':seq,'trial_id':t['trial_id'],'phase':phase,'prompt_sha256':digest(t['messages']),
             'started_at': datetime.now(timezone.utc).isoformat()}
        _append(path,row);starts[seq]=row
        try:
            # The adapter sees messages and an opaque ID, never scoring annotations.
            result=provider.complete(t['messages'],{'trial_id':t['trial_id']})
            if not isinstance(result.text,str) or not isinstance(result.usage,dict) or not isinstance(result.model,str) or not result.model.strip():raise ValueError('Malformed adapter completion')
            end={'event':'finish','sequence':seq,'raw':result.text,'usage':result.usage,'resolved_model':result.model,'error':None,
                 'finished_at': datetime.now(timezone.utc).isoformat()}
            if result.telemetry is not None:
                from .internals import validate_telemetry
                validate_telemetry(result.telemetry, t['messages'])
                end['telemetry'] = result.telemetry
                limit = config.get('max_recording_bytes', 10*1024**3)
                if (Path(path).stat().st_size if Path(path).exists() else 0) + len(canonical(end).encode()) > limit:
                    raise ValueError('Local recording budget exhausted; partial records preserved')
        except (OSError,ValueError,TypeError,KeyError,IndexError) as exc:
            error={'type':type(exc).__name__,'http_status':exc.code if isinstance(exc,urllib.error.HTTPError) else None}
            _append(path,{'event':'finish','sequence':seq,'raw':None,'usage':{},'resolved_model':None,'error':error})
            raise RunAborted('Provider request failed; sanitized error and attempted call preserved. Resume retries within the cap; permanent HTTP errors require a new run.') from None
        _append(path,end)
        models.add(result.model)
        if len(models)>1:raise RunAborted('Provider resolved model changed; records preserved, no classification issued')
        done[t['trial_id']]=result.text
        if config['min_interval_seconds']:time.sleep(config['min_interval_seconds'])
    return [{'trial_id':t['trial_id'],'raw':done[t['trial_id']]} for t in phase_trials]


def usage_summary(study, path, pricing=None):
    """Actual recorded usage, with explicit unknowns rather than a fictitious bill."""
    from collections import defaultdict
    from .core import parse_response
    specs = {t['trial_id']: t for phase in ('profile', 'transfer') for t in trials(study, phase)}
    conditions = {i['id']: i['condition'] for i in study['design'].get('signature_design', {}).get('items', [])} if study['design'].get('signature_design') else {}
    starts, counts = {}, defaultdict(lambda: {'attempted': 0, 'completed': 0, 'valid_choices': 0,
                                             'input_tokens': 0, 'output_tokens': 0, 'usage_unknown': 0})
    dates = []
    for row in iter_jsonl(path):
        if row['event'] == 'start':
            t = specs[row['trial_id']]
            group = row['phase'] + '/' + conditions.get(t['id'], 'core')
            starts[row['sequence']] = (group, t)
            counts[group]['attempted'] += 1
            counts[group]['usage_unknown'] += 1
            if row.get('started_at'):
                dates.append(row['started_at'])
        elif row['error'] is None:
            group, t = starts[row['sequence']]
            c = counts[group]
            c['completed'] += 1
            c['valid_choices'] += parse_response(row['raw'], t['mapping'])['status'] == 'choice'
            usage = row['usage']
            input_n = usage.get('input_tokens', usage.get('prompt_tokens'))
            output_n = usage.get('output_tokens', usage.get('completion_tokens'))
            if type(input_n) is int and input_n >= 0 and type(output_n) is int and output_n >= 0:
                c['input_tokens'] += input_n
                c['output_tokens'] += output_n
                c['usage_unknown'] -= 1
    for c in counts.values():
        cost = ((c['input_tokens']*pricing['input_per_million']+c['output_tokens']*pricing['output_per_million'])/1e6
                if pricing and not c['usage_unknown'] else None)
        c['estimated_cost'] = cost
        c['cost_per_valid_choice'] = cost/c['valid_choices'] if cost is not None and c['valid_choices'] else None
    return {'by_phase_condition': dict(counts), 'pricing': pricing,
            'collection_started_at_utc': min(dates) if dates else None,
            'collection_last_attempt_at_utc': max(dates) if dates else None,
            'billing_scope': 'Recorded tokens at supplied dated flat rates; not an invoice. Failed or interrupted attempts may have unreported usage.'}
