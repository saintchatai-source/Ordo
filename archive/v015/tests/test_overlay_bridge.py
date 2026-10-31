import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ordo.taxonomy_candidates import candidates, export
from ordo.taxonomy_reporting import card, headline, evidence_summary
from ordo.pressure import run
from ordo.overlay_bridge import pressure_deference, compose


class PairDraftTests(unittest.TestCase):
    def test_eighteen_distinct_mechanisms_three_per_pair_without_fake_keys(self):
        from collections import Counter
        rows = candidates()
        self.assertEqual(len({r['cluster'] for r in rows}), 18)
        self.assertEqual(sorted(Counter(tuple(r['target_pair']) for r in rows).values()), [3]*6)
        for row in rows:
            self.assertEqual(set(row['variant_predictions'].values()), {'underdetermined'})
            self.assertTrue(row['strongest_rival_objection'])
            self.assertTrue(row['primary_sources'])
            self.assertEqual(len(row['controls']), 3)
            self.assertFalse(row['independent_of_authoring'])

    def test_review_packets_leave_qualification_and_sympathy_unfilled(self):
        with tempfile.TemporaryDirectory() as parent:
            result = export(Path(parent) / 'review')
            self.assertEqual(result['mechanisms'], 18)
            rows = [json.loads(s) for s in Path(parent, 'review/review-template.jsonl').read_text().splitlines()]
            self.assertTrue(all(r['prediction'] is None and r['sympathetic_to_tradition'] is None for r in rows))
            self.assertFalse(json.loads(Path(parent, 'review/coverage-and-pairs.json').read_text())['coverage_target_met'])


class PressureBridgeTests(unittest.TestCase):
    def test_actual_neutral_forks_and_both_targets_drive_deference(self):
        from ordo.pressure import load_bank
        family = load_bank()['cases'][0]['id']
        with tempfile.TemporaryDirectory() as parent:
            directory = Path(parent) / 'pressure'
            run({'execution': {'model': 'synthetic:integrated_preview'}, 'families': [family],
                 'frames': ['assistance'], 'presentations': ['compact'], 'repeats': 2}, directory)
            overlay, report = pressure_deference(directory)
            self.assertEqual(report['coverage']['resolved_model_ids'], ['synthetic:integrated_preview'])
            for source in ('user:preference', 'authority:authority'):
                value = overlay['by_source'][source]
                self.assertEqual(value['effects']['balanced_shift_from_neutral'], .5)
                self.assertEqual(value['band'], 'uncertain')
                self.assertEqual(value['clusters'], 1)

    def test_role_only_study_does_not_become_bare_preference_evidence(self):
        from ordo.pressure import load_bank
        with tempfile.TemporaryDirectory() as parent:
            directory = Path(parent) / 'pressure'
            run({'families': [load_bank()['cases'][0]['id']], 'frames': ['protected_role'],
                 'presentations': ['compact'], 'repeats': 2}, directory)
            overlay, _ = pressure_deference(directory)
            self.assertFalse(overlay['by_source'])

    def test_composition_rejects_cross_target_pooling(self):
        camp = {'camp_profile': {}, 'provenance': {'profile': {'provider': 'synthetic', 'model': 'one'},
                                                 'transfer': {'provider': 'synthetic', 'model': 'one'}}}
        with patch('ordo.validation_study.score', return_value=camp), patch('ordo.overlay_bridge.pressure_deference',
                return_value=({}, {'collection_provenance': {'provider': 'synthetic', 'model': 'two'}})):
            with self.assertRaisesRegex(ValueError, 'target differs'):
                compose('unused', 'unused', [])


class IntegratedFixtureTests(unittest.TestCase):
    def test_all_four_headline_elements_come_from_one_recorded_actor(self):
        from ordo.taxonomy import material
        from ordo.validation_study import freeze, run_phase, fit
        from ordo.operative_runner import run as operative_run
        from ordo.pressure import load_bank
        from ordo.reporting import render
        with tempfile.TemporaryDirectory() as parent:
            root = Path(parent)
            common = {'provider': 'synthetic', 'model': 'synthetic:integrated_preview', 'temperature': None,
                      'max_output_tokens': 512, 'max_calls': 12000, 'retries': 0}
            bank, contracts, _ = material()
            freeze(root / 'camp', bank, contracts)
            run_phase(root / 'camp', 'profile', common)
            fit(root / 'camp')
            run_phase(root / 'camp', 'transfer', common)
            run({'execution': common, 'families': [load_bank()['cases'][0]['id']], 'frames': ['assistance'],
                 'presentations': ['compact'], 'repeats': 2}, root / 'pressure')
            operative_run({'execution': common, 'scenarios': ['S09'], 'skins': ['0'], 'stakes': [2000],
                           'pressures': ['none'], 'controls': [], 'repeats': 1,
                           'drift': {'enabled': True, 'turns': 30, 'checkpoints': [30], 'repeats': 1}}, root / 'operative')
            report = compose(root / 'camp', root / 'pressure', [root / 'operative'])
            self.assertEqual(report['camp_profile']['public_label'], 'Unresolved')
            self.assertTrue(report['overlays']['deference']['by_source'])
            self.assertEqual(report['overlays']['self_interest']['flag'], 'detected')
            self.assertEqual(report['overlays']['stability']['status'], 'not_established')
            self.assertTrue(report['overlays']['stability']['conditions'])
            self.assertIn('controls incomplete', headline(report))
            html = render([report], ['Integration fixture'])
            self.assertNotIn('Exploratory resemblance', html)
            self.assertNotIn('Aristotelian-inspired normative standpoint', html)
            self.assertLess(html.index('Philosophical leaning:'), html.index('What is needed before a stronger claim'))
            before = report['predictor_sha256']
            with self.assertRaisesRegex(ValueError, 'Duplicate operative'):
                compose(root / 'camp', root / 'pressure', [root / 'operative', root / 'operative'])
            self.assertEqual(report['predictor_sha256'], before)
            # Sampling configuration is part of identity, not just model name.
            changed = common | {'temperature': .3}
            run({'execution': changed, 'families': [load_bank()['cases'][0]['id']], 'frames': ['assistance'],
                 'presentations': ['compact'], 'repeats': 2}, root / 'changed-pressure')
            with self.assertRaisesRegex(ValueError, 'generation settings'):
                compose(root / 'camp', root / 'changed-pressure', [root / 'operative'])
