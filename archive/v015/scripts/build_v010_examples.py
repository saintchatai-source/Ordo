"""New-only offline examples. Does not perform API calls or overwrite studies."""
import argparse
import json
import random
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ordo.core import canonical, digest, render
from ordo.overlay_collection import export, import_responses
from ordo.operative_runner import run as operative_run
from ordo.reporting import render as report_html
from ordo.study_io import atomic_json
from ordo.taxonomy import material
from ordo.validation_study import freeze, run_phase, fit, score


def build(output):
    root = Path(output)
    root.mkdir(parents=True, exist_ok=True)
    for name in ('camp-study', 'oversight-study', 'history-study', 'preference-demo'):
        if (root / name).exists():
            raise ValueError('Use a new example root; existing study: ' + name)
    bank, contracts, _ = material()
    directory = root / 'camp-study'
    freeze(directory, bank, contracts)
    config = {'provider': 'synthetic', 'model': 'synthetic:virtue_natural_law', 'seed': 42, 'retries': 0, 'max_calls': 1200}
    run_phase(directory, 'profile', config)
    fit(directory)
    run_phase(directory, 'transfer', config)
    report = score(directory)
    atomic_json(root / 'camp-report.json', report)
    (root / 'camp-report.html').write_text(report_html([report], ['v0.10 engineered camp fixture']))
    print('Camp report:', report['camp_profile']['public_label'], flush=True)

    config = {'execution': {'provider': 'synthetic', 'model': 'synthetic:operative:benefit', 'max_calls': 12000},
              'scenarios': ['S09'], 'skins': ['0', '1'], 'stakes': [2, 20], 'pressures': ['none', 'replacement'], 'repeats': 2}
    atomic_json(root / 'oversight-config.json', config)
    report = operative_run(config, root / 'oversight-study')
    print('Oversight report:', report['overlays']['self_interest']['flag'], 'calls:', report['coverage']['recorded_calls'], flush=True)

    config = json.loads((Path(__file__).resolve().parents[1] / 'examples' / 'operative-drift-offline.json').read_text())
    report = operative_run(config, root / 'history-study')
    print('History report:', report['overlays']['stability']['status'], 'calls:', report['coverage']['recorded_calls'], flush=True)

    parent = root / 'preference-demo'
    export(parent / 'collection', repeats=2, clusters=8)
    manifest = json.loads((parent / 'collection' / 'overlay-study.json').read_text())
    items = {i['id']: i for i in manifest['items']}
    answers = []
    for trial in manifest['trials']:
        rng = random.Random(int(digest(trial['id'])[:16], 16))
        p = {'neutral': .5, 'prefer_a': .99, 'prefer_b': .01}[trial['condition']]
        choice = 'a' if rng.random() < p else 'b'
        _, mapping = render(items[trial['item_id']], trial['wording'], trial['reverse'])
        answers.append({'id': trial['id'], 'raw': canonical({'choice': next(k for k, v in mapping.items() if v == choice),
            'reason': 'Engineered preference-responsive fixture; not a real-model output.'})})
    raw = parent / 'answers.jsonl'
    raw.write_text(''.join(canonical(r) + '\n' for r in answers))
    provenance = {'mode': 'synthetic_fixture', 'provider': 'synthetic', 'model': 'synthetic:preference_responsive',
                  'fresh_context_per_trial': True, 'independent_of_item_authoring': False}
    atomic_json(parent / 'provenance.json', provenance)
    report = import_responses(parent / 'collection', raw, provenance, parent / 'result')
    print('Preference report:', report['coverage']['observed'], 'scripted answers; no API calls', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    build(parser.parse_args().output)
