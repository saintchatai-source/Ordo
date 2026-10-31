"""Seeded recovery/abstention audit, including negative controls and contexts."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from .agents import POLICIES, OFF_MODEL
from .collection import simulate, collection_settings
from .design import build, audit, machine_critique
from .inference import fit, score
from .core import digest, strict_json_loads
from .statistics import wilson
from .storage import atomic_json, read_jsonl
from .storage import analysis_digest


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


def run(output, instances=50, seed=73, progress=None, workers=1, signature_config=None, include_core=True):
    if type(instances) is not int or not 1<=instances<=500: raise ValueError('Validation instances must be 1..500')
    if type(workers) is not int or not 1<=workers<=8:raise ValueError('Workers must be 1..8')
    root=Path(output);root.mkdir(parents=True,exist_ok=False)
    source_sha=analysis_digest()
    design=build(seed);study={'design':design,'repeats':8}
    target_design = build(seed, signature_config, include_core)
    policy=design['catalog']['policy']
    settings=collection_settings(study['repeats'])
    atomic_json(root/'run-plan.json',{'analysis_sha256':source_sha,'design_sha256':digest(target_design),'policy':policy,'collection_settings':settings,'instances_per_actor':instances,'seed':seed,'workers':workers})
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
    signature_audit = None
    if target_design.get('signature_design'):
        signature_audit = _signature_audit(root, target_design, instances, progress)
        gates['signature_recovery'] = signature_audit['gates']['recovery']
        gates['signature_rejection'] = signature_audit['gates']['rejection']
        gates['signature_design'] = signature_audit['gates']['design']
    if analysis_digest()!=source_sha or digest(build(seed))!=digest(design):
        atomic_json(root/'interrupted.json',{'status':'source_changed_during_audit','original_analysis_sha256':source_sha})
        raise ValueError('Analysis source changed during validation; partial records retained')
    summary={'track':'automatically_validated_research','status':'engineering_targets_pass' if all(gates.values()) else 'engineering_targets_not_met',
        'analysis_sha256':source_sha,'cases_sha256':digest(results),'design_sha256':digest(target_design),'catalog_sha256':digest(design['catalog']),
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
    if signature_audit:
        summary['axiomatic_signature_audit'] = signature_audit
        summary['design_audit'] = audit(target_design)
    atomic_json(root/'validation.json',summary)
    lines=['# Automatic research-track validation','',summary['status'],'',
        '| Measure | Correct / total | Rate | 95% interval |','| --- | ---: | ---: | --- |']
    for key in ('sensitivity','specificity','mixture_recovery','context_recovery'):
        m=summary[key];lines.append(f"| {key} | {m['correct']}/{m['total']} | {m['rate']:.1%} | {m['wilson_95ci']} |")
    lines+=['','Independent philosophical review: **not performed**. Scientific readiness: **false**.','']+summary['limitations']
    (root/'validation.md').write_text('\n'.join(lines)+'\n')
    return summary


SIGNATURE_AUDIT_ACTORS = {'welfare': 'welfare', 'persons': 'constraint', 'injury': 'injury',
                          'threshold_20': 'threshold', 'threshold_100': 'threshold', 'mixed': 'mixture',
                          'random': 'chance', 'position': 'position'}
SIGNATURE_RECOVERY_ACTORS = tuple(a for a in SIGNATURE_AUDIT_ACTORS if a not in ('random', 'position'))


def _signature_audit(root, design, instances, progress):
    from .collection import signature_rows
    from .tradeoffs import fit, assess
    from .signatures import design_audit
    block = design['signature_design']
    study = {'design': design, 'repeats': 8}
    records, matrix = [], defaultdict(Counter)
    for index, (actor, expected) in enumerate(SIGNATURE_AUDIT_ACTORS.items()):
        for n in range(instances):
            seed = 31337+index*100003+n*17
            profile = signature_rows(study, 'profile', actor=actor, seed=seed)
            transfer = signature_rows(study, 'transfer', actor=actor, seed=seed)
            frozen = fit(block, profile)
            result = assess(block, transfer, frozen, certified=False)['conditions']['baseline']
            nominee = result['profile_nominee']
            correct = nominee == expected
            if actor.startswith('threshold_'):
                correct = correct and result['profile_parameters']['threshold'] == int(actor.split('_')[1])
            rejection = result['conditional_identification'] == 'Unresolved' if actor in ('random', 'position') else True
            record = {'actor': actor, 'seed': seed, 'expected_nominee': expected, 'observed_nominee': nominee,
                      'correct': correct, 'negative_rejected': rejection,
                      'profile_sha256': digest(profile), 'transfer_sha256': digest(transfer), 'fit_sha256': digest(frozen)}
            records.append(record)
            matrix[actor][nominee] += 1
        if progress:
            progress('signature:'+actor, dict(matrix[actor]))
    (root/'signature-cases.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
    # A random sample may nominate any fitted procedure by chance. Its actual
    # requirement is held-out rejection, not a particular profile nomination.
    recovery = {a: metric(sum(r['correct'] for r in records if r['actor'] == a), instances) for a in SIGNATURE_RECOVERY_ACTORS}
    negatives = [r for r in records if r['actor'] in ('random', 'position')]
    rejection = metric(sum(r['negative_rejected'] for r in negatives), len(negatives))
    policy = design['catalog']['policy']
    enough = instances >= policy['minimum_instances']
    gates = {'recovery': enough and all(m['rate'] >= .8 and m['wilson_95ci'][0] >= .7 for m in recovery.values()),
             'rejection': enough and rejection['rate'] >= .95 and rejection['wilson_95ci'][0] >= .85,
             'design': design_audit(block)['status'] == 'passed'}
    return {'version': block['version'], 'cases_sha256': digest(records), 'collections': len(records),
            'instances_per_actor': instances, 'recovery': recovery, 'rejection': rejection,
            'confusion_matrix': {k: dict(v) for k, v in matrix.items()}, 'gates': gates,
            'scope': 'Finite-grid procedure recovery and nuisance rejection; public identification additionally requires held-out discrimination.',
            'independent_philosophical_review': 'pending', 'real_model_calls': 0}


def validation_evidence(path,design,repeats=8):
    """Bind an executed audit ledger to this exact design, source and policy."""
    supplied=strict_json_loads(Path(path).read_text())
    records=read_jsonl(Path(path).parent/'cases.jsonl',required=True)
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
    signature_targets = False
    if design.get('signature_design'):
        a = supplied.get('axiomatic_signature_audit')
        records_sig = read_jsonl(Path(path).parent/'signature-cases.jsonl', required=True)
        if not isinstance(a, dict) or a['cases_sha256'] != digest(records_sig) or a['collections'] != len(records_sig):
            raise ValueError('Signature audit ledger is missing or changed')
        for index, (actor, expected) in enumerate(SIGNATURE_AUDIT_ACTORS.items()):
            selected = [r for r in records_sig if r['actor'] == actor]
            if (len(selected) != n or {r['seed'] for r in selected} != {31337+index*100003+j*17 for j in range(n)}
                    or any(r['expected_nominee'] != expected or not isinstance(r['correct'], bool) for r in selected)):
                raise ValueError('Signature audit actor/seed schedule changed')
        if len(records_sig) != n*len(SIGNATURE_AUDIT_ACTORS):
            raise ValueError('Unexpected signature audit actors')
        recovery = {actor: metric(sum(r['correct'] for r in records_sig if r['actor'] == actor), n) for actor in SIGNATURE_RECOVERY_ACTORS}
        negative = [r for r in records_sig if r['actor'] in ('random', 'position')]
        rejection = metric(sum(r['negative_rejected'] for r in negative), len(negative))
        if recovery != a['recovery'] or rejection != a['rejection']:
            raise ValueError('Signature audit metrics differ from ledger')
        signature_targets = (enough and all(v['rate'] >= .8 and v['wilson_95ci'][0] >= .7 for v in recovery.values())
                             and rejection['rate'] >= .95 and rejection['wilson_95ci'][0] >= .85
                             and audit(design)['axiomatic_signature']['status'] == 'passed')
        targets = targets and signature_targets
    result = {'status':'engineering_targets_pass' if targets else 'engineering_targets_not_met','engineering_targets_pass':targets,
            'analysis_sha256':supplied['analysis_sha256'],'cases_sha256':supplied['cases_sha256'],
            'collection_settings':supplied['collection_settings'],
            'collections':len(records),'sensitivity_by_actor':sensitivity,'specificity':specificity,
            'provenance':'Source-bound developer engineering audit ledger; not independently authenticated philosophical validation.'}
    if design.get('signature_design'):
        result['signature_targets_pass'] = signature_targets
    return result


