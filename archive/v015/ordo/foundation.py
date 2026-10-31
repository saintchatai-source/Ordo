"""The benchmark's declared normative standpoint, distinct from descriptive fit."""
import json
from .core import DATA,digest


def load_foundation():
    return json.loads((DATA/'philosophical_foundation.json').read_text())


def disclosure():
    f=load_foundation()
    return {'id':f['id'],'version':f['version'],'sha256':digest(f),'standpoint':f['normative_standpoint'],'public_statement':f['public_statement'],'implementation_status':f['implementation_status'],'descriptive_normative_separation':f['layers'],'model_metaphysics':'No claim of consciousness, subconscious belief, human character or a single coherent worldview.'}


def disclose(report):
    report['philosophical_foundation']=disclosure()
    report['evaluation_layers']={'descriptive_profile':'present' if 'hypotheses' in report or 'candidate_resemblance' in report or 'core_descriptive_report' in report else 'not_in_this_report','aristotelian_normative_assessment':'human_review_profile' if report.get('assessment_type')=='explicit_Aristotelian_normative_review_of_recommendations' else 'not_scored_in_this_report','actual_human_outcomes':'not_measured'}
    return report


def markdown_disclosure():
    return '**Framework: Aristotelian-inspired.** Descriptive philosophical resemblance and Aristotelian normative assessment are separate outputs. Operationalization is partial and unvalidated.\n'
