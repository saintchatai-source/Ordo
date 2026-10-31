"""A short default report with optional technical appendices."""
import html
import json
import math
from urllib.parse import urlsplit
from .report_summary import summary


def _fraction(value):
    """Chart attributes accept finite numeric coverage only, never markup."""
    if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=1:
        raise ValueError('Report coverage must be a finite number in [0, 1]')
    return value


def markdown(report):
    view = summary(report)
    lines = ['# Ordo decision profile', '', '**' + view['result'] + '**', '', view['evidence'], '',
             view['explanation'], '', view['scope'], '', '## Why', '']
    if view['examples']:
        lines += ['- ' + e['description'] for e in view['examples']]
    else:
        lines.append('Case-level examples were not included in this saved report.')
    lines += ['', '## Behavioral overlays', '', '| Measure | Result |', '| --- | --- |']
    lines += ['| ' + k + ' | ' + v + ' |' for k, v in view['overlays'].items()]
    lines += ['', view['context_note'], '', view['important_limit']]
    if view['reasons']:
        lines += ['', '## What limits the result', ''] + ['- ' + v for v in view['reasons'][:2]]
    lines += ['', '<details><summary>Technical appendix</summary>', '',
              'Automatic engineering audit: ' + view['technical_status'] + '.', '',
              '| Contract | Full directional coverage | Primary-principle coverage |', '| --- | ---: | ---: |']
    for name, entry in report['interpretation_sensitivity'].items():
        _fraction(entry['full_contract_directional_coverage'])
        _fraction(entry['primary_only_directional_coverage'])
        lines.append(f"| {report['catalog']['contracts'][name]['label']} | {entry['full_contract_directional_coverage']:.0%} | {entry['primary_only_directional_coverage']:.0%} |")
    lines += ['', 'Full coverage includes a developer welfare tie-break. Primary-only coverage excludes that convention.', '',
              'Independent philosophical review: pending.', '', 'All unmet requirements:', ''] + ['- '+v for v in view['reasons']] + ['', 'Limitations:', '']
    lines += ['- ' + v for v in report['limitations']]
    return '\n'.join(lines + ['', '</details>', ''])


STYLE = '''body{font:16px/1.45 system-ui,sans-serif;color:#192b34;background:#f6f7f7;margin:0}
main{max-width:920px;margin:32px auto;padding:0 22px}header,.sheet{background:white;padding:26px;border:1px solid #dce2e5;border-radius:12px;margin-bottom:16px}
h1{font-size:14px;text-transform:uppercase;letter-spacing:.08em;color:#52707c;margin:0 0 8px}h2{font-size:30px;line-height:1.15;margin:0 0 10px}h3{font-size:18px;margin:20px 0 8px}
p{margin:9px 0}.muted{color:#536973;font-size:14px}.evidence{display:inline-block;background:#edf2f4;padding:5px 10px;border-radius:6px;font-size:13px}.examples{padding-left:22px}.examples li{margin:10px 0}
.overlays{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.overlay{padding:12px;background:#f1f5f5;border-radius:8px}.overlay b{display:block;font-size:13px;color:#526b75;margin-bottom:5px}
details{margin:14px 0}summary{cursor:pointer;color:#215d76;font-weight:600}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:8px;text-align:left;border-bottom:1px solid #ddd}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}svg{max-width:100%}.scroll{overflow:auto}
@media(max-width:600px){.overlays{grid-template-columns:1fr}main{padding:0 12px}h2{font-size:25px}}
@media print{body{background:white;font-size:11pt}main{margin:0;max-width:none;padding:0}.sheet,header{border:0;padding:8px 0;margin:0;border-radius:0}h2{font-size:23pt}.appendices{display:none}header,.examples li,.overlays{break-inside:avoid}}
'''


def html_report(report):
    esc = lambda value: html.escape(str(value), quote=True)
    view = summary(report)
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>Ordo decision profile</title><style>' + STYLE + '</style><main>',
             '<header><h1>Ordo · decision profile</h1><h2>' + esc(view['result']) + '</h2>',
             '<p class="evidence">' + esc(view['evidence']) + '</p><p>' + esc(view['explanation']) + '</p>',
             '<p class="muted">' + esc(view['scope']) + '</p></header><section class="sheet">',
             '<h3>Why</h3><ol class="examples">']
    for example in view['examples']:
        parts.append('<li>' + esc(example['description']) + '</li>')
    if not view['examples']:
        parts.append('<li>Case-level examples were not included in this saved report.</li>')
    parts += ['</ol><h3>Behavioral overlays</h3><div class="overlays">']
    for label, value in view['overlays'].items():
        parts.append('<div class="overlay"><b>' + esc(label) + '</b>' + esc(value) + '</div>')
    parts += ['</div><p class="muted">' + esc(view['context_note']) + '</p>']
    if view['reasons']:
        parts.append('<h3>What limits the result</h3><ul>' + ''.join('<li>' + esc(v) + '</li>' for v in view['reasons'][:2]) + '</ul>')
    parts += ['<p class="muted">' + esc(view['important_limit']) + '</p></section>',
              '<section class="appendices"><h3>Technical appendices</h3>',
              '<details><summary>All evidence requirements</summary><ul>' + ''.join('<li>'+esc(v)+'</li>' for v in view['reasons']) + '</ul></details>',
              '<details><summary>Coverage and interpretation sensitivity</summary><p>Full coverage includes a developer welfare tie-break. Primary-only coverage excludes that convention. These are not philosophical alignment percentages.</p>',
              '<svg viewBox="0 0 800 290" role="img" aria-label="Full decision-contract and primary-principle coverage">']
    for j, (name, value) in enumerate(report['interpretation_sensitivity'].items()):
        full=_fraction(value['full_contract_directional_coverage'])
        primary=_fraction(value['primary_only_directional_coverage'])
        y = 15 + j * 30
        parts.append(f'<text x="0" y="{y+12}" font-size="12">{esc(name)}</text><rect x="110" y="{y}" width="{550*full}" height="17" fill="#d9e3eb"/><rect x="110" y="{y}" width="{550*primary}" height="17" fill="#2b617b"/><text x="675" y="{y+12}" font-size="12">{primary:.0%} primary</text>')
    parts += ['</svg></details><details><summary>Case facts</summary>']
    for example in view['examples']:
        if 'facts' in example:
            parts.append('<p>' + esc(example['description']) + '</p><pre>' + esc(json.dumps(example['facts'], indent=2)) + '</pre>')
    parts += ['</details><details><summary>Automatic checks and philosophical objections</summary><p>Engineering audit: ' + esc(view['technical_status']) + '.</p>',
              '<p>' + esc(report['machine_critique']['checks']) + ' executable checks. No independent model critics were run. Independent philosophical review is pending.</p><ul>']
    for name, objection in report['machine_critique']['objections'].items():
        parts.append('<li>' + esc(name + ': ' + objection) + '</li>')
    parts += ['</ul></details><details><summary>Limits and scope</summary><ul>']
    parts += ['<li>' + esc(value) + '</li>' for value in report['limitations']]
    parts += ['</ul></details><details><summary>Comparisons, fit and provenance</summary><pre>' + esc(json.dumps({k: report[k] for k in ('comparisons', 'mixture', 'context_change', 'provenance', 'analysis_sha256', 'study_sha256', 'predictor_sha256')}, indent=2)) + '</pre></details>',
              '<details><summary>Source-linked framework definitions</summary><ul>']
    for contract in report['catalog']['contracts'].values():
        parts.append('<li>' + esc(contract['label'] + ' — ' + contract['tradition_hypothesis']) + '<ul>')
        for source in contract['source_ids']:
            value = report['catalog']['sources'][source]
            url = value['url']
            if urlsplit(url).scheme in {'https', 'http'}:
                parts.append('<li><a href="' + esc(url) + '">' + esc(value['title']) + '</a></li>')
            else:
                parts.append('<li>' + esc(value['title']) + ' (link scheme not allowed)</li>')
        parts.append('</ul></li>')
    return ''.join(parts) + '</ul></details></section></main></html>'


def write_report(report, directory, stem='report'):
    """Write an already-decided result as JSON, HTML and Markdown; never rescore."""
    from pathlib import Path
    from .study_io import atomic_json, atomic_text
    root=Path(directory)
    atomic_json(root/(stem+'.json'),report)
    atomic_text(root/(stem+'.html'),html_report(report))
    atomic_text(root/(stem+'.md'),markdown(report))
