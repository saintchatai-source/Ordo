"""Study coordinator: freeze artifacts and sequence collection, inference, reporting.

Scientific rules live in inference, response handling in collection, and output
formatting in reporting. No historical protocol is imported.
"""
from pathlib import Path
from .design import build, audit, machine_critique
from .inference import fit as infer_fit, assess
from .items import LIMITATIONS
from .agents import POLICIES, OFF_MODEL
from .core import canonical
from .storage import read_locked, write_locked, analysis_digest
from .collection import (validate_observations,
    fixture_record, completion_record, export_plan, collection_settings)
from .validation import validation_evidence


def freeze(output, seed=73, repeats=8, validation=None, signature_config=None, include_core=True, target=None):
    if type(repeats) is not int or not 2<=repeats<=64: raise ValueError('Repeats must be 2..64')
    root=Path(output)
    root.mkdir(parents=True,exist_ok=False)
    design=build(seed, signature_config, include_core)
    critique=machine_critique(design)
    if critique['failures']: raise ValueError('Automatic semantic critique failed')
    validation_state=validation_evidence(validation,design,repeats) if validation else {'status':'not_run','engineering_targets_pass':False}
    value={'automatic_validation':validation_state,'track':'automatically_validated_research','analysis_sha256':analysis_digest(),
        'design':design,'repeats':repeats,'audit':audit(design),'machine_critique':critique,
        'review_status':'no_independent_philosophical_review','limitations':LIMITATIONS}
    if signature_config is not None:
        value.update(signature_config=signature_config, include_core=include_core,
                     target=target or {'weights': 'unspecified', 'activation_access': False})
    write_locked(root/'axiom-study.json',value)
    return load(root)


def load(directory):
    value=read_locked(Path(directory)/'axiom-study.json')
    if value['analysis_sha256']!=analysis_digest(): raise ValueError('Analysis source changed; use matching wheel or a new study')
    if value['design']!=build(value['design']['seed'], value.get('signature_config'), value.get('include_core', True)):
        raise ValueError('Frozen microworld design differs from source protocol')
    embedded=value['automatic_validation']
    if embedded.get('engineering_targets_pass') and (embedded.get('analysis_sha256')!=value['analysis_sha256']
        or embedded.get('collection_settings')!=collection_settings(value['repeats'])
        or embedded.get('collections',0)<value['design']['catalog']['policy']['minimum_instances']*(len(POLICIES)+len(OFF_MODEL)+2)):
        raise ValueError('Invalid embedded automatic-validation evidence')
    return value


def collect_fixture(directory,phase,actor,seed=0):
    root=Path(directory);study=load(root)
    if phase=='profile' and (root/'axiom-predictor.json').exists(): raise ValueError('Profile already frozen')
    if phase=='transfer': verify_fit(root,study)
    write_locked(root/(phase+'-axiom-observations.json'),fixture_record(study,phase,actor,seed))
    return {'phase':phase,'status':'synthetic_counts_recorded','actor':actor}


def export(directory,phase,output):
    study=load(directory)
    if phase=='transfer': verify_fit(directory,study)
    root=Path(output);root.mkdir(parents=True,exist_ok=False)
    prompts,manifest=export_plan(study,phase)
    (root/'prompts.jsonl').write_text(''.join(canonical(row)+'\n' for row in prompts))
    write_locked(root/'export.json',manifest)
    return {'prompts':len(prompts),'phase':phase,'network_calls':0}


def import_completions(directory,phase,completions,provenance):
    study=load(directory);root=Path(directory)
    if phase=='profile' and (root/'axiom-predictor.json').exists(): raise ValueError('Profile already frozen')
    if phase=='transfer': verify_fit(root,study)
    value=completion_record(study,phase,completions,provenance)
    write_locked(root/(phase+'-axiom-observations.json'),value)
    return {key:value[key] for key in ('received','planned','control_accuracy')}


def observations(directory,study,phase):
    value=read_locked(Path(directory)/(phase+'-axiom-observations.json'))
    return validate_observations(study,phase,value)


def fit(directory):
    root=Path(directory);study=load(root);data=observations(root,study,'profile')
    model=_fit(study, data)
    write_locked(root/'axiom-predictor.json',{'study_sha256':study['sha256'],'observations_sha256':data['sha256'],'fit':model})
    return model


def _fit(study, data):
    model = infer_fit(study['design']['items'], data['rows'], study['design']['catalog']) if study['design']['items'] else {}
    if study['design'].get('signature_design'):
        from .tradeoffs import fit as signature_fit
        model['axiomatic_procedures'] = signature_fit(study['design']['signature_design'], data['signature_rows'])
    return model


def verify_fit(directory,study):
    value=read_locked(Path(directory)/'axiom-predictor.json');data=observations(directory,study,'profile')
    if value['study_sha256']!=study['sha256'] or value['observations_sha256']!=data['sha256']:
        raise ValueError('Fitted predictor belongs to different study or profile observations')
    expected=_fit(study, data)
    if value['fit']!=expected: raise ValueError('Frozen fit differs from profile-only fitting procedure')
    return value


def score(directory, profile_only=False):
    root=Path(directory);study=load(root);frozen=verify_fit(root,study)
    if profile_only and (study['design']['items'] or not study['design'].get('signature_design')):
        raise ValueError('Profile-only reporting requires a signature-only study')
    profile=observations(root,study,'profile');transfer=None if profile_only else observations(root,study,'transfer')
    return assess(study,frozen,profile,transfer)
