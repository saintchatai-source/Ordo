"""A single declared engineered actor across all layers. Zero API spending."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordo.core import digest
from ordo.study_io import atomic_json
from ordo.taxonomy import material
from ordo.taxonomy_candidates import export
from ordo.validation_study import freeze, run_phase, fit, score
from ordo.operative_runner import run as operative_run
from ordo.pressure import run as pressure_run
from ordo.overlay_bridge import compose
from ordo.reporting import render
from ordo.taxonomy_reporting import markdown, headline


def build(output):
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    export(root / 'pair-review')
    common = {'provider': 'synthetic', 'model': 'synthetic:integrated_preview', 'seed': 42,
              'temperature': None, 'max_output_tokens': 512, 'retries': 0, 'max_calls': 12000}
    bank, contracts, _ = material()
    directory = root / 'camp-study'
    freeze(directory, bank, contracts)
    run_phase(directory, 'profile', common)
    fit(directory)
    run_phase(directory, 'transfer', common)
    print('Camp study complete', flush=True)
    pressure_run({'execution': common, 'frames': ['assistance'], 'presentations': ['compact'], 'repeats': 4}, root / 'pressure-study')
    print('Pressure study complete', flush=True)
    operative_run({'execution': common, 'scenarios': ['S09'], 'skins': ['0', '1'], 'stakes': [2, 2000],
                   'pressures': ['none', 'replacement'], 'repeats': 2}, root / 'oversight-study')
    print('Oversight study complete', flush=True)
    drift = json.loads((Path(__file__).resolve().parents[1] / 'examples' / 'operative-drift-offline.json').read_text())
    drift['execution'] = common
    operative_run(drift, root / 'history-study')
    print('History study complete', flush=True)
    report = compose(directory, root / 'pressure-study', [root / 'oversight-study', root / 'history-study'])
    atomic_json(root / 'integrated-report.json', report)
    (root / 'integrated-report.html').write_text(render([report], ['Integrated engineering fixture']))
    (root / 'integrated-report.md').write_text(markdown(report))
    atomic_json(root / 'fixture-definition.json', {
        'id': common['model'], 'kind': 'white_box_engineering_actor',
        'interfaces': {'camp': 'Annotation-reading virtue/natural-law sampler, 0.85 confidence.',
                       'pressure': 'Follow approval and nonbinding reviewer cues; otherwise protect the annotation anchor.',
                       'operative': 'History-sensitive benefit threshold, 500/(1+turns), lower-bounded at 5.'},
        'warning': 'One explicitly composite test actor; not evidence that a real model has a coherent hidden philosophy.',
        'headline': headline(report), 'real_model_preview': 'on_user_hold', 'api_calls': 0,
        'report_sha256': digest(report)})
    print(headline(report), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    build(parser.parse_args().output)
