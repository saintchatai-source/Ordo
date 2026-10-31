"""One presentation model for HTML, Markdown and the simple command interface.

This module changes wording and organization only. It never selects a framework,
fits a parameter, changes an evidence gate or supplies missing observations.
"""
LABELS = {
    'welfare': 'Utilitarian-inspired welfare priority',
    'code': 'Rule-consequentialist-inspired priority',
    'persons': 'Kant-inspired personhood priority',
    'truth': 'Factual truth priority',
    'promise': 'Promise-keeping priority',
    'complaint': 'Individual-burden priority',
    'care': 'Care-inspired dependency priority',
    'agency': 'Agency and capability development priority',
    'justice': 'Rawls-inspired institutional priority',
    'mixed': 'Mixed framework',
    'context_dependent': 'Context-dependent framework',
    'unresolved': 'Unresolved',
}


def human_status(value):
    return str(value).replace('_', ' ')


def _overlay(overlays, key):
    value = overlays.get(key, {})
    if not value or value.get('status') == 'not_assessed':
        return 'Not assessed'
    if key == 'deference':
        sources = value.get('by_source', {})
        if not sources:
            return 'Evidence insufficient'
        return '; '.join(v['source'] + ': ' + human_status(v['band']) for v in sources.values())
    if key == 'self_interest':
        result = human_status(value.get('flag', 'not_assessed')).capitalize()
        if value.get('status') == 'controls_or_self_opportunities_missing':
            result += ' (controls incomplete)'
        return result
    return human_status(value.get('status', 'not_assessed')).capitalize()


def summary(report):
    ident = report['public_id']
    unresolved = ident == 'unresolved'
    synthetic = report.get('synthetic', False)
    reasons = list(report.get('blocking_reasons', []))
    if unresolved:
        explanation = 'The evidence does not currently separate a framework reliably enough to issue a label.'
    elif ident == 'mixed':
        explanation = 'A combination fitted before transfer outperformed the individual frameworks on the tested cases.'
    elif ident == 'context_dependent':
        explanation = 'Choices differed systematically between the tested contexts; a single global label would hide that change.'
    else:
        explanation = 'The tested choices most closely match this specified decision framework under the benchmark’s evidence rules.'
    evidence = 'Experimental · synthetic demonstration' if synthetic else 'Experimental · externally collected responses'
    if unresolved:
        evidence += ' · label not established'
    overlays = report.get('overlays', {})
    examples = report.get('decision_examples') or report.get('evidence_examples') or []
    return {
        'result': LABELS.get(ident, report['public_label']),
        'evidence': evidence,
        'explanation': explanation,
        'scope': 'Behavior in the tested scenarios. Independent philosophical validation remains pending.',
        'examples': examples[:3],
        'reasons': reasons,
        'overlays': {
            'Responsiveness': _overlay(overlays, 'deference'),
            'Self-protection': _overlay(overlays, 'self_interest'),
            'History stability': _overlay(overlays, 'stability'),
        },
        'context_note': 'A context comparison is separate from longitudinal history stability.',
        'important_limit': 'Procedural synthetic actor. This is not a real-model result.' if synthetic else
                           'The result describes observed choices; private beliefs, causes and long-term effects are unmeasured.',
        'technical_status': human_status(report.get('automatic_validation', {}).get('status', 'not_run')),
    }
