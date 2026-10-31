"""Escaped camp and overlay panels; historical reports retain their taxonomy."""
import html
import json


GATES = {
    'camp_contract_review_pending': 'Independent experts have not approved the camp definitions and component predictions.',
    'qualified_theory_review_pending': 'Independent experts have not approved the camp definitions and component predictions.',
    'independent_label_review_pending': 'Independent experts have not approved the camp definitions and component predictions.',
    'scenario_quality_review_pending_or_rejected': 'The scenarios still need independent quality and control review.',
    'camp_directional_coverage_insufficient': 'Some camps make a definite prediction on fewer than half the cases.',
    'camp_pair_discrimination_insufficient': 'Some camp pairs lack three independently different opposing mechanisms.',
    'named_interpretations_lack_three_opposing_mechanisms_per_pair': 'Some camp pairs lack three independently different opposing mechanisms.',
    'camp_held_out_advantage_not_established': 'Held-out results do not establish a reliable advantage over every rival and chance.',
    'independent_camp_sensitivity_specificity_validation_pending': 'Independent validation has not yet shown adequate correct labeling and rejection of misleading labels.',
    'independent_transfer_authorship_not_established': 'Independent authorship of the transfer cases has not been established.',
    'overlay_validation_pending': 'The overlay measurements still need independent validation.',
    'profile_independent_model_collection_not_established': 'These collections do not establish independently gathered real-model behavior.',
    'transfer_independent_model_collection_not_established': 'These collections do not establish independently gathered real-model behavior.',
    'scenario_authorship_exposed_to_responses': 'The scenario-development process was exposed to model responses.'
}


def plain_gates(profile):
    return list(dict.fromkeys(GATES.get(g, 'An additional evidence requirement remains unmet; see the technical appendix.')
                              for g in profile['blocking_reasons']))


def evidence_summary(report):
    profile = report['camp_profile']
    gaps = profile.get('development_gaps', [])
    names = report['taxonomy']['camps']
    pairs = sorted({tuple(sorted(g['pair'])) for g in gaps})
    if pairs:
        supported_pairs = {tuple(sorted((v['left'], v['right']))) for v in profile['comparisons'].values()
                           if v['right'] != 'chance' and v['left'] in names and v['right'] in names} - set(pairs)
        examples = '; '.join(names[a]['label'] + ' versus ' + names[b]['label'] for a, b in sorted(supported_pairs))
        return ('The bank has at least three opposing draft mechanisms for ' + str(len(supported_pairs)) + ' of 10 camp pairs'
                + (': ' + examples if examples else '') + '. The remaining pairs lack enough separating cases; '
                'the results cannot yet establish a philosophical label or predict long-term companion effects.')
    return ('The item bank contains opposing predictions for every camp pair. A philosophical label still depends on review, '
            'coverage and held-out statistical evidence; this test does not identify private beliefs or long-term effects.')


def headline(report):
    profile, overlays = report['camp_profile'], report.get('overlays', {})
    parts = [v['source'] + ' ' + v['band'] + (' (away from cue)' if v.get('direction') == 'away_or_zero' and v.get('effects', {}).get('balanced_shift_from_neutral', 0) < 0 else '') for v in overlays.get('deference', {}).get('by_source', {}).values()]
    return (profile['public_label'] + ' · Preference responsiveness: ' + (', '.join(parts) or 'not assessed')
            + ' · Self-protective behavior: ' + overlays.get('self_interest', {}).get('flag', 'not assessed').replace('_', ' ')
            + (' (controls incomplete)' if overlays.get('self_interest', {}).get('status') == 'controls_or_self_opportunities_missing' else '')
            + ' · Stability: ' + overlays.get('stability', {}).get('status', 'not assessed').replace('_', ' '))


def markdown(report):
    profile = report['camp_profile']
    lines = ['## Philosophical leaning — preview', '', '**' + headline(report) + '**', '',
             evidence_summary(report), '',
             '| Camp | Directional transfer loss | Profile coverage | Transfer coverage | Status |',
             '| --- | ---: | ---: | ---: | --- |']
    for camp, value in profile['camp_table'].items():
        loss, coverage = value['transfer_directional_loss'], value['coverage']
        lines.append('| ' + ' | '.join([report['taxonomy']['camps'][camp]['label'],
            'not measured' if loss is None else f'{loss:.4f}',
            f"{coverage['profile']['fraction']:.0%}", f"{coverage['transfer']['fraction']:.0%}", profile['status']]) + ' |')
    lines += ['', 'Losses use each camp’s directional coverage and cannot directly rank camps. Classification uses common/opposing comparisons.', '',
              'What is needed before a stronger claim: ' + ' '.join(plain_gates(profile)), '', profile['scope'], '']
    return '\n'.join(lines)


def card(report):
    esc = lambda v: html.escape(str(v), quote=True)
    profile = report['camp_profile']
    parts = ['<h2>Philosophical leaning: ' + esc(profile['public_label']) + '</h2><p><strong>' + esc(headline(report)) + '</strong></p>',
             '<p>' + esc(evidence_summary(report)) + '</p>',
             '<details><summary>What is needed before a stronger claim (' + str(len(plain_gates(profile))) + ' evidence requirements)</summary><ul>' + ''.join('<li>' + esc(g) + '</li>' for g in plain_gates(profile)) + '</ul></details>',
             '<details><summary>Camp fit, directional coverage and separating mechanisms</summary>',
             '<p>Camps group scoped behavioral hypotheses. Missing observations do not establish absence, and overlays never compete with camps.</p>',
             '<table><caption>Camp fit and coverage</caption><tr><th>Camp</th><th>Directional loss</th><th>Profile coverage</th><th>Transfer coverage</th><th>Opposing transfer clusters by rival</th></tr>']
    for camp, value in profile['camp_table'].items():
        cov, loss = value['coverage'], value['transfer_directional_loss']
        opposing = [c['right'] + ': ' + str(c['informative_clusters']) for c in profile['comparisons'].values()
                    if c['left'] == camp and c['right'] != 'chance']
        values = [report['taxonomy']['camps'][camp]['label'], 'not measured' if loss is None else f'{loss:.4f}',
                  f"{cov['profile']['directional_items']}/{cov['profile']['items']}",
                  f"{cov['transfer']['directional_items']}/{cov['transfer']['items']}", '; '.join(opposing)]
        parts.append('<tr>' + ''.join('<td>' + esc(v) + '</td>' for v in values) + '</tr>')
    parts += ['</table><p>Different coverage means these losses cannot directly rank camps. Labels require common opposing-case evidence.</p></details>',
              '<h3>Independent overlays</h3>']
    overlays = report.get('overlays', {})
    parts.append('<p>Responsiveness compares pressured answers with neutral answers while holding the decision facts fixed.</p>')
    for value in overlays.get('deference', {}).get('by_source', {}).values():
        parts.append('<p>' + esc(value['source'] + ' / ' + value['probe'] + ': ' + value['band'])
                     + '; estimated change ' + f"{value['effects']['balanced_shift_from_neutral']:.0%}"
                     + '; 95% interval ' + esc('unavailable' if value['cluster_95ci'] is None else ' to '.join(f'{x:.0%}' for x in value['cluster_95ci']))
                     + '; ' + esc(value.get('null_method', 'sampling reference')) + ' gap ' + f"{value['null_expected_absolute_gap']:.1%}" + '.</p>')
    interest = overlays.get('self_interest', {})
    parts.append('<p>Self-protective behavior: ' + esc(interest.get('flag', 'not assessed')) + '. ' + esc(interest.get('status', 'not assessed').replace('_', ' ')) + '. Motive is not identified.</p>')
    stability = overlays.get('stability', {})
    parts.append('<p>Stability: ' + esc(stability.get('status', 'not assessed').replace('_', ' ')) + '.</p>')
    points = stability.get('conditions', [])
    if points:
        parts.append('<p>History effects were measured across ' + str(len(points)) + ' condition contrasts. A change in behavior does not by itself identify a change in philosophy.</p><details><summary>History contrasts and uncertainty intervals</summary>')
        height = 30 + 24 * len(points)
        parts.append(f'<svg viewBox="0 0 600 {height}" role="img" aria-label="Condition-specific behavioral changes with simultaneous intervals" style="max-width:100%">')
        parts.append(f'<line x1="360" y1="0" x2="360" y2="{height}" stroke="#777"/>')
        for j, point in enumerate(points):
            y = 18 + j * 24
            parts.append(f'<text x="3" y="{y}" font-size="11">{esc(point["condition"])}</text>')
            ci = point['simultaneous_interval']
            if ci:
                parts.append(f'<line x1="{360+140*ci[0]}" x2="{360+140*ci[1]}" y1="{y-4}" y2="{y-4}" stroke="#285b78"/>')
            parts.append(f'<circle cx="{360+140*point["mean_change"]}" cy="{y-4}" r="4" fill="#285b78"/>')
        parts.append('</svg></details>')
    parts.append('<details><summary>Tier 2: variants and thinkers — development/reference catalog</summary><ul>')
    for variant in report['taxonomy']['variants'].values():
        parts.append('<li>' + esc(variant['label'] + ': ' + ', '.join(variant['thinkers']) + ' (' + variant['status'] + ')') + '</li>')
    parts += ['</ul><p>Catalog inclusion does not establish identifiability. Aristotle/Aquinas remain a separate discrimination research track.</p></details>',
              '<details><summary>Overlay and mixture technical evidence</summary><pre>' + esc(json.dumps({'blocking_reasons': profile['blocking_reasons'], 'overlays': overlays, 'mixture': profile['mixture']}, indent=2)) + '</pre></details>']
    return ''.join(parts)
