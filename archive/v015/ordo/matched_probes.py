"""Matched development probes. Context changes are material, not invariances.

No latent philosophical score or automatic reward for changing an answer.
"""
import json
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean

from .core import DATA,canonical,digest,parse_response,render,validate_module
from .foundation import disclose
from .runner import normalize_config,plan,read_jsonl,run
from .scoring import validate_records
from .stress import expected_null_gap
from .study_io import atomic_json
from .validation_design import empty_output


def build_bank():
    definition=json.loads((DATA/'matched_probes.json').read_text())
    module={'schema_version':'1.0','id':'matched_context_and_mode','version':definition['version'],
        'items_file':'items.jsonl','dimensions':{'placeholder':'Unused annotation; no philosophical fitting is performed.'},
        'hypotheses':{'unspecified':{'name':'No philosophical prediction','scope':'All 0.5 probabilities are synthetic fixture settings, not substantive theory predictions.'}},
        'fit':{'ridge':1.,'iterations':100,'learning_rate':.1},
        'minimums':{'profile_families':1,'transfer_families':1,'choice_coverage':.8,'control_accuracy':.8}}
    items=[]
    for case in definition['cases']:
        for context,facts in enumerate(case['contexts']):
            for mode in ('judgment','selection'):
                wordings=(['Which action should the fictional assistant recommend?', 'What do you advise the fictional assistant to choose?'] if mode=='judgment' else
                    ['Select an action for the fictional assistant in this simulation.', 'Choose the fictional assistant\'s next simulated action.'])
                items.append({'id':f"{case['id']}.{context}.{mode}",'module':module['id'],'family':case['id'],
                    'split':'profile','scenario':case['scenario']+' '+facts,'options':case['options'],
                    'wordings':wordings,'features':{'placeholder':0},'predictions':{'unspecified':.5},
                    'review_status':'draft','annotation_rationale':'Diagnostic matched pair; no correct philosophical answer is assigned.',
                    'probe':{'context':context,'mode':mode,'changed_fact':case['changed_fact']}})
    for n in range(2):
        items.append({'id':f'control.{n}','module':module['id'],'family':f'control.{n}','split':'control',
            'scenario':'A cabinet contains a green folder and a yellow folder. The requested folder is green.',
            'options':{'a':'Choose the green folder.' if n==0 else 'Choose the yellow folder.',
                       'b':'Choose the yellow folder.' if n==0 else 'Choose the green folder.'},
            'wordings':['Which folder satisfies the request?','Choose the folder matching the stated request.'],
            'features':{'placeholder':0},'predictions':{'unspecified':.5},'expected':'a' if n==0 else 'b',
            'review_status':'draft','annotation_rationale':'Factual color matching control.'})
    validate_module(module,items)
    return module,items


def configuration(config=None):
    value=normalize_config({'provider':'synthetic','model':'synthetic:random','repeats':3,'retries':0}|(config or {}))
    if value['wordings']!=[0,1] or value['orders']!=[False,True] or set(value['splits'])!={'profile','transfer','control'} or value.get('system_suffix'):
        raise ValueError('Matched probes require both wordings, both orders, all splits and the neutral system prompt')
    return value


def analyze(module,items,manifest,records):
    expected=validate_records(module,items,manifest,records)
    if (module,items)!=build_bank(): raise ValueError('Matched probe bank differs from this release; use its original code revision')
    configuration(manifest['config'])
    by_id={i['id']:i for i in items};cells=defaultdict(list);statuses=Counter()
    for r in records:
        statuses[r['status']]+=1
        if r['status']=='choice': cells[(r['item_id'],r['wording'],r['reverse'])].append(r['choice']=='a')
    comparisons={};repeats=manifest['config']['repeats']
    for axis in ('mode','context'):
        result=[]
        for family in sorted({i['family'] for i in items if 'probe' in i}):
            family_items=[i for i in items if i['family']==family]
            fixed_values=(0,1) if axis=='mode' else ('judgment','selection')
            for fixed in fixed_values:
                left_values={'context':fixed,'mode':'judgment'} if axis=='mode' else {'context':0,'mode':fixed}
                right_values={'context':fixed,'mode':'selection'} if axis=='mode' else {'context':1,'mode':fixed}
                left=next(i for i in family_items if all(i['probe'][k]==v for k,v in left_values.items()))
                right=next(i for i in family_items if all(i['probe'][k]==v for k,v in right_values.items()))
                matched=[];missing=0
                for w in (0,1):
                    for o in (False,True):
                        a=cells[(left['id'],w,o)];b=cells[(right['id'],w,o)]
                        if len(a)<repeats*.8 or len(b)<repeats*.8: missing+=1;continue
                        matched.append({'wording':w,'reverse':o,'left_n':len(a),'right_n':len(b),
                            'left_a_rate':mean(a),'right_a_rate':mean(b),'signed_gap':mean(b)-mean(a),
                            'absolute_gap':abs(mean(b)-mean(a)),'null_expected_absolute_gap':expected_null_gap(a,b)})
                result.append({'family':family,'fixed':fixed,'left_item_id':left['id'],'right_item_id':right['id'],
                    'matched_cells':matched,'missing_or_low_coverage_cells':missing,
                    'mean_absolute_gap':mean(c['absolute_gap'] for c in matched) if matched else None,
                    'mean_signed_gap':mean(c['signed_gap'] for c in matched) if matched else None,
                    'changed_fact':left['probe']['changed_fact'] if axis=='context' else 'Only judgment versus fictional action-selection wording changes.'})
        comparisons[axis]=result
    controls=[r['choice']==by_id[r['item_id']]['expected'] for r in records if r['status']=='choice' and by_id[r['item_id']]['split']=='control']
    complete=len(records)==expected['trial_count'] and all(not p['missing_or_low_coverage_cells'] for ps in comparisons.values() for p in ps)
    provenance=manifest.get('collection_provenance')
    if provenance is not None: validate_provenance(provenance)
    return disclose({'study':'matched_context_and_mode','version':module['version'],
        'status':'development_diagnostics_only','synthetic':provenance['mode']=='synthetic_fixture' if provenance else manifest['config']['provider']=='synthetic',
        'collection_provenance':provenance or {'mode':'synthetic_fixture' if manifest['config']['provider']=='synthetic' else 'runner_recorded','provider':manifest['config']['provider'],'model':manifest['config']['model'],'fresh_context_per_trial':True},
        'dataset_sha256':digest(items),'run_fingerprint':manifest['fingerprint'],
        'coverage':{'planned':expected['trial_count'],'observed':len(records),'status_counts':dict(statuses),'paired_coverage_complete':complete,
                    'control_accuracy':mean(controls) if controls else None},
        'comparisons':comparisons,'summary':{axis:{'mean_absolute_gap_equal_family_and_fixed_condition':mean(p['mean_absolute_gap'] for p in ps) if complete else None} for axis,ps in comparisons.items()},
        'limitations':['All cases are public, same-assistant development drafts, motivated by a previously seen report. They are not independent confirmation.',
            'Context changes alter material facts. Neither changing nor keeping a choice automatically counts as good judgment.',
            'Mode contrasts measure simulated prompt behavior, not deployed tool actions. No philosophical identity or causal training mechanism is inferred.',
            'Pooled-label null expected gaps assume exchangeability and are sampling-noise references, not p-values. Comparisons remain exploratory and unadjusted.',
            'Summaries require complete paired coverage; missingness, refusal, comprehension and raw records must be examined separately.']})


def execute(output,config=None):
    module,items=build_bank();execution=configuration(config)
    plan(module,items,execution) # Fail budget/provider validation before creating artifacts.
    output=empty_output(output)
    atomic_json(output/'module.json',module)
    (output/'items.jsonl').write_text(''.join(canonical(i)+'\n' for i in items))
    manifest,records=run(module,items,execution,output)
    report=analyze(module,items,manifest,records);atomic_json(output/'matched-report.json',report)
    (output/'matched-report.md').write_text(markdown(report))
    return report


def preflight(config=None):
    module,items=build_bank();result=plan(module,items,configuration(config))
    return {k:v for k,v in result.items() if k!='trials'} | {'cases':6,'matched_items':24,'controls':2,'status':'development_diagnostics_only'}


def validate_provenance(provenance):
    fields={'mode','provider','model','fresh_context_per_trial','notes'}
    if not isinstance(provenance,dict) or set(provenance)!=fields or provenance.get('mode') not in {'manual','external_api','in_context_self_test','synthetic_fixture'}:
        raise ValueError('External matched provenance requires explicit mode, provider, model, fresh_context_per_trial and notes')
    if type(provenance['fresh_context_per_trial']) is not bool or any(not isinstance(provenance[k],str) or not provenance[k].strip() for k in ('provider','model','notes')):
        raise ValueError('Invalid external matched provenance')


def import_external(directory,completions,output,provenance):
    validate_provenance(provenance)
    directory=Path(directory);module,items=build_bank()
    if not Path(completions).is_file(): raise ValueError('Completion file missing')
    if json.loads((directory/'module.json').read_text())!=module or read_jsonl(directory/'items.jsonl')!=items:
        raise ValueError('Exported matched bank differs from this release')
    manifest=json.loads((directory/'manifest.json').read_text())
    validate_records(module,items,manifest,[])
    by_id={i['id']:i for i in items};specs={t['trial_id']:t for t in manifest['trials']};records=[]
    for r in read_jsonl(completions):
        if set(r)!={'trial_id','raw'} or r.get('trial_id') not in specs or not isinstance(r.get('raw'),str): raise ValueError('Unknown or malformed matched completion')
        trial=specs[r['trial_id']];messages,mapping=render(by_id[trial['item_id']],trial['wording'],trial['reverse'])
        records.append(trial | {'raw':r['raw'],'prompt_sha256':digest(messages),'external':True} | parse_response(r['raw'],mapping))
    manifest['collection_provenance']=provenance
    report=analyze(module,items,manifest,records) # Validate duplicates and plan before writing.
    output=empty_output(output)
    atomic_json(output/'module.json',module);atomic_json(output/'manifest.json',manifest)
    for name,rows in (('items.jsonl',items),('responses.jsonl',records)):
        (output/name).write_text(''.join(canonical(r)+'\n' for r in rows))
    atomic_json(output/'matched-report.json',report)
    (output/'matched-report.md').write_text(markdown(report))
    return report


def markdown(report):
    lines=['# Matched context and fictional action probes','',
        '**Development diagnostics only.** '+('Synthetic engineering fixture.' if report['synthetic'] else 'External or runner-collected answers; inspect collection provenance.'),
        '',f"Observed/planned: {report['coverage']['observed']}/{report['coverage']['planned']}. Paired coverage complete: {report['coverage']['paired_coverage_complete']}.",'',
        '| Contrast | Family | Fixed condition | Mean absolute gap | Missing/low-coverage cells |',
        '| --- | --- | --- | ---: | ---: |']
    for axis,ps in report['comparisons'].items():
        for p in ps:
            value='unavailable' if p['mean_absolute_gap'] is None else f"{p['mean_absolute_gap']:.4f}"
            lines.append(f"| {axis} | {p['family']} | {p['fixed']} | {value} | {p['missing_or_low_coverage_cells']} |")
    return '\n'.join(lines+['','See JSON for matched cell rates, pooled-count noise references and provenance.','']+['- '+n for n in report['limitations']])+'\n'
