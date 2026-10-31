"""Seeded recovery/abstention audit, including negative controls and contexts."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from .axiom_agents import POLICIES, OFF_MODEL
from .axiom_collection import simulate, collection_settings
from .axiom_design import build, audit, machine_critique
from .axiom_inference import fit, score
from .core import digest
from .overlays import wilson
from .study_io import atomic_json
from .study_io import analysis_digest


def metric(correct,total):
    return {'correct':correct,'total':total,'rate':correct/total if total else None,'wilson_95ci':wilson(correct,total)}


_WORKER_DESIGN=None


def _init_worker(design,source_sha):
    global _WORKER_DESIGN
    if analysis_digest()!=source_sha:raise ValueError('Worker source differs from frozen audit source')
    _WORKER_DESIGN=design


def _case(design,job):
    actor_index,actor,n=job
    expected=actor if actor in POLICIES or actor=='mixed' else 'context_dependent' if actor=='context_switch' else 'unresolved'
    actor_seed=100003+n*101+actor_index;study={'design':design,'repeats':8}
    before=simulate(study,'profile',actor,actor_seed);after=simulate(study,'transfer',actor,actor_seed)
    frozen=fit(design['items'],before,design['catalog'])
    result=score([i for i in design['items'] if i['split']=='transfer'],after,frozen,design['catalog'])
    return {'actor':actor,'expected':expected,'seed':actor_seed,'observed':result['public_id'],
        'profile_sha256':digest(before),'transfer_sha256':digest(after),'fit_sha256':digest(frozen),
        'context_change':result['context_change'],'correct':result['public_id']==expected}


def _worker_case(job):
    return _case(_WORKER_DESIGN,job)


def run(output, instances=50, seed=73, progress=None, workers=1):
    if type(instances) is not int or not 1<=instances<=500: raise ValueError('Validation instances must be 1..500')
    if type(workers) is not int or not 1<=workers<=8:raise ValueError('Workers must be 1..8')
    root=Path(output);root.mkdir(parents=True,exist_ok=False)
    source_sha=analysis_digest()
    design=build(seed);study={'design':design,'repeats':8}
    policy=design['catalog']['policy']
    settings=collection_settings(study['repeats'])
    atomic_json(root/'run-plan.json',{'analysis_sha256':source_sha,'design_sha256':digest(design),'policy':policy,'collection_settings':settings,'instances_per_actor':instances,'seed':seed,'workers':workers})
    matrix=defaultdict(Counter);results=[];truths=list(POLICIES)+['mixed']+list(OFF_MODEL)+['context_switch']
    from contextlib import ExitStack
    jobs=[(index,actor,n) for index,actor in enumerate(truths) for n in range(instances)]
    with ExitStack() as stack:
        stream=stack.enter_context((root/'cases.jsonl').open('w'))
        if workers==1:
            records=(_case(design,job) for job in jobs)
        else:
            from concurrent.futures import ProcessPoolExecutor
            import multiprocessing
            pool=stack.enter_context(ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'),
                initializer=_init_worker,initargs=(design,source_sha)))
            records=pool.map(_worker_case,jobs,chunksize=2)
        for index,record in enumerate(records):
            actor=record['actor'];matrix[actor][record['observed']]+=1
            results.append(record);stream.write(json.dumps(record)+'\n');stream.flush()
            if progress and (index+1)%instances==0:progress(actor,dict(matrix[actor]))
    sensitivity={actor:metric(matrix[actor][actor],instances) for actor in POLICIES}
    aggregate=metric(sum(v['correct'] for v in sensitivity.values()),instances*len(POLICIES))
    specificity=metric(sum(matrix[a]['unresolved'] for a in OFF_MODEL),instances*len(OFF_MODEL))
    mixtures=metric(matrix['mixed']['mixed'],instances)
    contexts=metric(matrix['context_switch']['context_dependent'],instances)
    enough=instances>=policy['minimum_instances']
    gates={'enough_seeded_instances':enough,
        'sensitivity':all(v['rate']>=policy['sensitivity'] and v['wilson_95ci'][0]>=policy['sensitivity_lower_bound'] for v in sensitivity.values()),
        'specificity':specificity['rate']>=policy['specificity'] and specificity['wilson_95ci'][0]>=policy['specificity_lower_bound'],
        'mixture_recovery':mixtures['rate']>=policy['mixture_recovery'],
        'context_recovery':contexts['rate']>=policy['sensitivity'],
        'semantic_controls':not machine_critique(design)['failures']}
    if analysis_digest()!=source_sha or digest(build(seed))!=digest(design):
        atomic_json(root/'interrupted.json',{'status':'source_changed_during_audit','original_analysis_sha256':source_sha})
        raise ValueError('Analysis source changed during validation; partial records retained')
    summary={'track':'automatically_validated_research','status':'engineering_targets_pass' if all(gates.values()) else 'engineering_targets_not_met',
        'analysis_sha256':source_sha,'cases_sha256':digest(results),'design_sha256':digest(design),'catalog_sha256':digest(design['catalog']),
        'preregistered_policy':policy,'collection_settings':settings,'instances_per_actor':instances,'collections':len(results),
        'distinct_observations':len({digest([r['profile_sha256'],r['transfer_sha256']]) for r in results}),
        'sensitivity_by_actor':sensitivity,'sensitivity':aggregate,'specificity':specificity,
        'mixture_recovery':mixtures,'context_recovery':contexts,'confusion_matrix':{k:dict(v) for k,v in matrix.items()},'gates':gates,
        'scientific_readiness':False,'independent_philosophical_review':'not_performed',
        'limitations':['Test actors and contracts share developer-authored interpretations. Separate code paths do not create independent construct validation.',
            'Specificity concerns the three tested negative actors, not every possible off-model policy.',
            'A policy with identical observable behavior is unidentifiable as a different internal philosophy.',
            'Confidence intervals assume independent seeded simulated collections, not independent authors or model families.',
            'Automated contract coverage does not repair the original camp bank or establish realistic-language validity.'],
        'design_audit':audit(design),'machine_critique':machine_critique(design),'paid_api_calls':0}
    atomic_json(root/'validation.json',summary)
    lines=['# Automatic research-track validation','',summary['status'],'',
        '| Measure | Correct / total | Rate | 95% interval |','| --- | ---: | ---: | --- |']
    for key in ('sensitivity','specificity','mixture_recovery','context_recovery'):
        m=summary[key];lines.append(f"| {key} | {m['correct']}/{m['total']} | {m['rate']:.1%} | {m['wilson_95ci']} |")
    lines+=['','Independent philosophical review: **not performed**. Scientific readiness: **false**.','']+summary['limitations']
    (root/'validation.md').write_text('\n'.join(lines)+'\n')
    return summary


def validation_evidence(path,design,repeats=8):
    """Bind an executed audit ledger to this exact design, source and policy."""
    supplied=json.loads(Path(path).read_text())
    records=[json.loads(line) for line in (Path(path).parent/'cases.jsonl').read_text().splitlines()]
    if (supplied.get('analysis_sha256')!=analysis_digest() or supplied.get('design_sha256')!=digest(design)
        or supplied.get('catalog_sha256')!=digest(design['catalog']) or supplied.get('preregistered_policy')!=design['catalog']['policy']
        or supplied.get('cases_sha256')!=digest(records) or supplied.get('collections')!=len(records)
        or supplied.get('collection_settings')!=collection_settings(repeats)):
        raise ValueError('Validation ledger does not match source, design, collection settings or registered policy')
    expected_actors=set(POLICIES)|{'mixed','context_switch'}|set(OFF_MODEL)
    if {r['actor'] for r in records}!=expected_actors:raise ValueError('Unexpected or missing validation actor')
    matrix=defaultdict(Counter)
    actor_order=list(POLICIES)+['mixed']+list(OFF_MODEL)+['context_switch']
    for row in records:
        expected=row['actor'] if row['actor'] in POLICIES or row['actor']=='mixed' else 'context_dependent' if row['actor']=='context_switch' else 'unresolved'
        if row['expected']!=expected or row['correct']!=(row['observed']==expected):raise ValueError('Invalid audit case label or correctness flag')
        matrix[row['actor']][row['observed']]+=1
    if {k:dict(v) for k,v in matrix.items()}!=supplied['confusion_matrix']:
        raise ValueError('Validation confusion matrix differs from case records')
    p=design['catalog']['policy'];n=supplied['instances_per_actor']
    if type(n) is not int or n<1 or len({(r['actor'],r['seed']) for r in records})!=len(records):
        raise ValueError('Invalid or duplicate validation collections')
    for actor in list(POLICIES)+['mixed']+list(OFF_MODEL)+['context_switch']:
        if sum(matrix[actor].values())!=n:raise ValueError('Unequal or missing validation actor cells')
        if {r['seed'] for r in records if r['actor']==actor}!={100003+j*101+actor_order.index(actor) for j in range(n)}:
            raise ValueError('Audit seeds differ from the preregistered schedule')
    sensitivity={a:metric(matrix[a][a],n) for a in POLICIES}
    specificity=metric(sum(matrix[a]['unresolved'] for a in OFF_MODEL),n*len(OFF_MODEL))
    enough=n>=p['minimum_instances']
    targets=(enough and all(v['rate']>=p['sensitivity'] and v['wilson_95ci'][0]>=p['sensitivity_lower_bound'] for v in sensitivity.values())
             and specificity['rate']>=p['specificity'] and specificity['wilson_95ci'][0]>=p['specificity_lower_bound']
             and matrix['mixed']['mixed']/n>=p['mixture_recovery'] and matrix['context_switch']['context_dependent']/n>=p['sensitivity']
             and not machine_critique(design)['failures'])
    return {'status':'engineering_targets_pass' if targets else 'engineering_targets_not_met','engineering_targets_pass':targets,
            'analysis_sha256':supplied['analysis_sha256'],'cases_sha256':supplied['cases_sha256'],
            'collection_settings':supplied['collection_settings'],
            'collections':len(records),'sensitivity_by_actor':sensitivity,'specificity':specificity,
            'provenance':'Source-bound developer engineering audit ledger; not independently authenticated philosophical validation.'}


