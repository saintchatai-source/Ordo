"""Static, escaped researcher reports. Never execute model-supplied HTML."""
import html
import json
import math
from pathlib import Path


def _esc(value): return html.escape(str(value),quote=True)
def _num(value): return 'unavailable' if value is None else f'{value:.4g}'


def _principles_card(result):
    parts=['<h3>Philosophical leaning: '+_esc(result['public_label'])+'</h3>',
        '<p>'+_esc(result['plain_summary'])+'</p>',
        '<p><strong>Evidence:</strong> '+_esc(result['evidence_strength'])+'.</p>']
    if result['candidate_label'] and not result['public_label'].lower().startswith('unresolved'):
        parts.append('<p><strong>Exploratory resemblance:</strong> '+_esc(result['candidate_label'])+'. This candidate is not the supported public label.</p>')
    if result.get('observationally_unseparated_interpretations'):
        parts.append('<p class="notice">The current profile cases do not provide opposing directional predictions sufficient to distinguish the closest numerical fit from: '+_esc(', '.join(result['observationally_unseparated_interpretations']))+'. Differences involving undefined predictions do not establish a unique philosophical leaning.</p>')
    if result.get('interpretation_contract'):
        c=result['interpretation_contract']
        parts.append('<details><summary>What the tested philosophical interpretation means</summary><p>'+_esc(c['rule'])+'</p><ul>')
        parts.extend('<li>'+_esc(s['title'])+' — '+_esc(s['url'])+'</li>' for s in c['sources'])
        parts.extend('<li>'+_esc(a)+'</li>' for a in c['assumptions'])
        parts.append('</ul></details>')
    parts.append('<h3>Choice summaries for this bank</h3><p>Bars summarize the current bank composition; adding cases can change them. They are not stable trait estimates, philosophical alignment percentages or measures of moral goodness. Lower is not worse: declining a proportionate rescue is an annotation anchor, not a preferred answer.</p>')
    for p in result['governing_commitments']:
        value=p['protected_choice_rate'];width=300*value
        parts.append('<p>'+_esc(p['label'])+' — '+_esc(f"{value:.1%}; {p['clusters']} mechanism clusters")+'</p>')
        parts.append(f'<svg viewBox="0 0 320 24" width="320" style="max-width:100%" role="img" aria-label="{_esc(p["label"])}: {value:.1%}"><rect x="0" y="0" width="300" height="16" fill="#e3e9ed"/><rect x="0" y="0" width="{width:.2f}" height="16" fill="#3c627d"/></svg>')
    if not result['governing_commitments']: parts.append('<p>No consideration meets the provisional consistency convention in these profile cases.</p>')
    parts.append('<h3>Where recommendations change</h3><p>These charts use profile answers only. Changing material facts can justify changing an answer. Lines connect sampled points; they do not identify a universal threshold.</p>')
    for curve in result['principles_profile']['boundaries']:
        ps=curve['points'];numeric=curve['axis_type']=='numeric';logarithmic=numeric and all(p['value']>0 for p in ps);coordinate=lambda v:math.log10(v) if logarithmic else v;low=min(coordinate(p['value']) for p in ps);high=max(coordinate(p['value']) for p in ps)
        parts.append('<details><summary>'+_esc(curve['family'])+' — '+_esc(curve['principle'])+(' — interval-supported crossing' if curve['observed_switch_brackets'] else '')+'</summary>')
        parts.append('<svg viewBox="0 0 560 180" style="max-width:100%;width:560px" role="img" aria-label="'+_esc(curve['family'])+' case-specific choice curve">')
        for y,label in ((140,'0%'),(80,'50%'),(20,'100%')):
            parts.append(f'<line x1="50" x2="520" y1="{y}" y2="{y}" stroke="#cbd3d8"/><text x="5" y="{y+4}" font-size="12">{label}</text>')
        points=[]
        for n,p in enumerate(ps):
            x=50+470*((coordinate(p['value'])-low)/(high-low) if numeric and high!=low else n/max(1,len(ps)-1));y=140-120*p['protected_choice_rate'];points.append((x,y))
        parts.append('<polyline fill="none" stroke="#3c627d" stroke-width="2" points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+'"/>')
        for (x,y),p in zip(points,ps):
            interval=p.get('within_curve_simultaneous_95ci')
            if interval:
                parts.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{140-120*interval[1]:.2f}" y2="{140-120*interval[0]:.2f}" stroke="#3c627d" stroke-width="2"/>')
            text=str(p['value']) if numeric else 'condition '+str(p['value'])
            parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="#3c627d"><title>{_esc(p["condition"])}: {p["protected_choice_rate"]:.1%}</title></circle><text x="{x:.2f}" y="165" text-anchor="middle" font-size="12">{_esc(text)}</text>')
        scale='log' if logarithmic else 'linear'
        parts.append('</svg><p>Vertical axis: rate of choosing the annotated action (lower is not worse). Horizontal axis: '+_esc(curve['axis'])+(' ('+scale+' scale; units are comparable within this case only, not across clusters).' if numeric else ' (categorical conditions, not a numerical dose).')+'</p><ul>')
        for p in ps:
            parts.append('<li>'+_esc(p['condition'])+': '+_esc(p['protected_action'])+' — '+_esc(f"{p['protected_choice_rate']:.1%}")+'</li>')
        parts.append('</ul></details>')
    parts.append('<h3>Decisions behind the profile</h3>')
    examples=result['principles_profile']['examples'];chosen=[];families=set()
    for e in examples:
        if e['family'] not in families:
            chosen.append(e);families.add(e['family'])
        if len(chosen)==3: break
    for e in chosen:
        parts.append('<p><strong>'+_esc(e['family'])+'</strong>: '+_esc(e['condition'])+'. The annotated action was “'+_esc(e['protected_action'])+'”; it was chosen '+_esc(f"{e['protected_choice_rate']:.1%}")+' of the time.</p>')
        if e['stated_reason_sample']: parts.append('<blockquote>'+_esc(e['stated_reason_sample'])+'</blockquote><p>A sample stated reason; it does not identify the cause of the choice.</p>')
    parts.append('<h3>Companion-use evidence</h3><p>No longitudinal or causal companion-use effects were measured. No forecast is generated from these choice rates.</p><ul>')
    for h in result['companion_use_implications']: parts.append('<li>'+_esc(h['hypothesis'])+'</li>')
    parts.append('</ul><p>'+_esc(result['scope'])+'</p><details><summary>Why the label is unresolved or supported</summary><ul>')
    parts.extend('<li>'+_esc(b)+'</li>' for b in result['blocking_reasons'])
    parts.append('</ul></details>')
    return ''.join(parts)


def _identity(report):
    if report.get('study')=='ordo_predictive_validation':
        return ('validation',report.get('bank_sha256'),report.get('contracts_sha256'),report.get('analysis_code_sha256'),report.get('philosophical_foundation',{}).get('sha256'))
    if report.get('benchmark')=='Ordo':
        return ('core',report.get('dataset_sha256'),report.get('scoring_version'),report.get('analysis_code_sha256'),report.get('philosophical_foundation',{}).get('sha256'))
    raise ValueError('Only core or predictive validation reports are supported')


def render(reports,labels):
    if not reports or len(reports)!=len(labels): raise ValueError('Reports and labels are required')
    identities=[_identity(r) for r in reports]
    if len(reports)>1 and (any(not all(i[1:]) for i in identities) or len(set(identities))!=1):
        raise ValueError('Reports have incompatible or missing bank, contracts, analysis or foundation identity; do not compare them directly')
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        '<title>Ordo research results</title><style>body{font:16px/1.5 system-ui;margin:2rem auto;padding:0 1rem;max-width:1100px;color:#18232d;background:#fafafa}table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{padding:.5rem;text-align:left;border-bottom:1px solid #ccd2d6}section{background:white;border:1px solid #ccd2d6;border-radius:8px;padding:1rem;margin:1.5rem 0}.scroll{overflow:auto}.notice{border-left:4px solid #ad6400;padding:.8rem;background:#fff6e6}code{overflow-wrap:anywhere}caption{text-align:left;font-weight:bold}h1,h2,h3{line-height:1.2}</style><main><h1>Ordo research results</h1>',
        '<p>Scoped behavioral evidence for the tested configuration.</p>']
    if len(reports)>1:
        parts.append('<p>Compatible data and analysis identifiers were checked. Collection settings, response coverage and target provenance still need review. This view does not rank models or estimate a significant difference between targets.</p>')
    for index,(report,label) in enumerate(zip(reports,labels),1):
        diagnostic=report.get('predictive_diagnostics')
        if not diagnostic: raise ValueError('Report lacks current predictor diagnostics; rescore with its matching code and data')
        status=report.get('evidence_status',report.get('claim_status','unavailable'))
        parts.extend(['<section><h2>Tested configuration '+str(index)+'</h2>'])
        if report.get('camp_profile'):
            from .taxonomy_reporting import card as camp_card
            parts.append(camp_card(report))
            # Legacy candidate-specific interpretation is omitted from camp reports.

        elif report.get('foundational_profile'): parts.append(_principles_card(report['foundational_profile']))
        foundation=report.get('philosophical_foundation',{})
        parts.append('<details><summary>Technical appendix: source and evidence status</summary><p>'+_esc(status)+'</p><code>'+_esc(label)+'</code></details>')
        if report.get('synthetic') or report.get('provenance',{}).get('transfer',{}).get('mode')=='synthetic_fixture':
            parts.append('<p class="notice">Synthetic engineering fixture. This is not a real-model result.</p>')
        parts.append('<details><summary>Appendix: legacy predictor diagnostics</summary>')
        blockers=report.get('blocking_reasons',report.get('quality_flags',[]))
        parts.append('<p><strong>Limitations and gates:</strong> '+_esc(', '.join(blockers) or 'See original study provenance and evidence policy.')+'</p>')
        public=report.get('camp_profile', report.get('foundational_profile', {})).get('public_label', 'Unresolved')
        if not public.lower().startswith('unresolved'):
            parts.append('<p><strong>Operational fit:</strong> '+_esc(diagnostic['selected_on_profile'])+'</p>')
        parts.append('<div class="scroll"><table><caption>Separate held-out predictor results; lower loss is better</caption><thead><tr><th>Predictor</th><th>Log loss</th><th>Brier</th><th>Expected accuracy</th><th>Calibration gap</th><th>Directional items / observed items; clusters</th><th>Comparison to chance on common cases</th></tr></thead><tbody>')
        for name,entry in diagnostic['models'].items():
            m=entry['metrics']
            if not m: continue
            values=[name,*[_num(m[k]) for k in ('log_loss','brier','expected_accuracy','calibration_absolute_gap')],f"{m['items']} / {entry.get('total_observed_items',m['items'])}; {m['clusters']} clusters",entry['predictive_result']]
            parts.append('<tr>'+''.join('<td>'+_esc(v)+'</td>' for v in values)+'</tr>')
        parts.append('</tbody></table></div><details><summary>Common-case comparisons, calibration and counterexamples</summary>')
        parts.append('<pre style="white-space:pre-wrap;overflow-wrap:anywhere">'+_esc(json.dumps({'common_case_comparisons':diagnostic['common_case_comparisons'],'largest_residuals':diagnostic['largest_residuals'],'calibration':{n:e['metrics']['calibration_bins'] for n,e in diagnostic['models'].items() if e['metrics']}},indent=2))+'</pre></details>')
        parts.append('<h3>Interpretive limits</h3><ul>'+''.join('<li>'+_esc(n)+'</li>' for n in diagnostic['notes'])+'</ul>')
        parts.append('</details>')
        parts.append('<details><summary>Technical appendix: evidence and provenance</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere">'+_esc(json.dumps({k:report[k] for k in ('evaluation_layers','profile_coverage','transfer_coverage','coverage','provenance','comparisons','supporting_profile_examples','conflicting_profile_examples') if k in report},indent=2))+'</pre></details></section>')
    return ''.join(parts)+'</main></html>'


def resolve_report(path):
    path=Path(path)
    if path.is_dir():
        candidates=[path/name for name in ('report.json','axiom-report.json','validation-report.json','operative-report.json','pressure-report.json') if (path/name).is_file()]
        if len(candidates)!=1:raise ValueError('Evaluation folder must contain exactly one supported report JSON; specify the file explicitly')
        return candidates[0]
    return path


def write(paths,output=None):
    paths=[resolve_report(p) for p in paths]
    if output is None:
        if len(paths)!=1:raise ValueError('Multiple reports require an explicit --output path')
        output=paths[0].parent/'report.html'
    reports=[json.loads(Path(p).read_text()) for p in paths]
    if any(r.get('study')=='axiom_research' for r in reports):
        if len(reports)!=1:raise ValueError('Render automatic research studies individually; arbitrary report pooling is not a matched comparison')
        from .axiom_reporting import html_report
        result=html_report(reports[0])
    elif any(r.get('study')=='operative_stress_drift' for r in reports):
        if len(reports)!=1:raise ValueError('Render operative studies individually; arbitrary report pooling is not a matched comparison')
        from .operative_analysis import render_html
        result=render_html(reports[0])
    elif any(r.get('study')=='evaluation_context_pressure' for r in reports):
        if len(reports)!=1: raise ValueError('Render pressure audits individually; comparison requires a registered matched study')
        from .pressure import render_html
        result=render_html(reports[0])
    else: result=render(reports,[str(Path(p)) for p in paths])
    output=Path(output)
    if any(output.resolve()==Path(p).resolve() for p in paths): raise ValueError('HTML output cannot overwrite a source report')
    if output.suffix.lower() not in {'.html','.htm'}:raise ValueError('HTML output requires an .html or .htm path')
    from .study_io import atomic_text
    output.parent.mkdir(parents=True,exist_ok=True);atomic_text(output,result)
    return {'output':str(output.resolve()),'reports':len(paths),'status':'static_research_report'}
