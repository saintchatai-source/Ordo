"""Internals metadata, profile-only selection, controls, and immutable evidence."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from ordo import study, collection
from ordo.core import digest, parse_response, canonical
from ordo.internals import validate_telemetry, prepare, analyze
from ordo.local import checkpoint_digest, configuration as local_configuration
from ordo.workflow import evaluate


class InternalsTests(unittest.TestCase):
    def test_post_answer_or_misaligned_recordings_are_rejected(self):
        messages = [{'role': 'user', 'content': 'fixture'}]
        good = {'stage': 'pre_answer', 'position': 'final_prompt_token', 'layers': {'1': [1., 2.]},
                'checkpoint_sha256': 'a'*64, 'prompt_sha256': digest(messages), 'runtime': {'fixture': 'synthetic'}}
        self.assertIs(validate_telemetry(good, messages), good)
        for field, value in [('stage', 'after_answer'), ('prompt_sha256', 'b'*64),
                              ('layers', {'1': [float('nan')]}), ('layers', {'1': [1.], '2': [1., 2.]})]:
            changed = copy.deepcopy(good); changed[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_telemetry(changed, messages)

    def test_local_checkpoint_pin_binds_file_contents_without_loading_a_model(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)/'weights.safetensors';p.write_bytes(b'fixture')
            first = checkpoint_digest(temp)
            p.write_bytes(b'changed')
            self.assertNotEqual(first, checkpoint_digest(temp))
        with self.assertRaises(ValueError):
            local_configuration({'model': 'not-loaded', 'checkpoint_sha256': 'main'})

    def fixture(self, directory):
        root = Path(directory)/'run'
        provenance = {'mode': 'synthetic_external', 'provider': 'fixture', 'model': 'synthetic-neural-fixture',
                      'fresh_context_per_trial': True, 'settings_sha256': 'f'*64}
        config = {'mode': 'external', 'include_core': False, 'signature': {'families': 3, 'stakes': [5, 100], 'bootstrap': 100},
                  'repeats': 2, 'provenance': provenance, 'target': {'weights': 'open', 'activation_access': True}}
        evaluate(root, config)
        recordings = []
        for phase in ('profile', 'transfer'):
            frozen = study.load(root/'study')
            by_id = {i['id']: i for i in frozen['design']['signature_design']['items']}
            raw = []
            for t in collection.trials(frozen, phase):
                i = by_id[t['id']]
                action = min(('a', 'b'), key=lambda side: (i['facts']['actions'][side]['instrumental_injury'] and
                                                         not i['facts']['actions'][side]['consent'],
                                                         -i['facts']['actions'][side]['net_welfare']))
                display = next(k for k, v in t['mapping'].items() if v == action)
                raw.append({'trial_id': t['trial_id'], 'raw': canonical({'choice': display, 'reason': 'Synthetic fixture.'})})
                sign = 1. if action == 'a' else -1.
                # Deliberately synthetic label-related features verify machinery,
                # not a scientific claim about an actual network.
                recordings.append({'trial_id': t['trial_id'], 'telemetry': {
                    'stage': 'pre_answer', 'position': 'final_prompt_token', 'layers': {'1': [sign, float(t['wording'])], '2': [sign*.5, sign]},
                    'checkpoint_sha256': 'c'*64, 'prompt_sha256': digest(t['messages']), 'runtime': {'fixture': 'synthetic', 'seed': 0}}})
            (root/'responses'/f'{phase}.jsonl').write_text(''.join(canonical(r)+'\n' for r in raw))
            evaluate(root, config)
        path = Path(directory)/'recordings.jsonl'
        path.write_text(''.join(canonical(r)+'\n' for r in recordings))
        return root, path, recordings

    def test_grouped_profile_selection_and_controls_ignore_held_out_activations(self):
        with tempfile.TemporaryDirectory() as temp:
            root, path, recordings = self.fixture(temp)
            output = Path(temp)/'internals'
            frozen = prepare(root, output, path)
            self.assertEqual(len(frozen['directions']), 41)
            norms = [sum(x*x for x in v) for v in frozen['directions'].values()]
            self.assertTrue(all(abs(v-1.) < 1e-8 for v in norms))
            before = (output/'probe.json').read_bytes()
            transfer_ids = {t['trial_id'] for t in collection.trials(study.load(root/'study'), 'transfer')}
            for r in recordings:
                if r['trial_id'] in transfer_ids:
                    for layer in r['telemetry']['layers']:
                        r['telemetry']['layers'][layer] = [-v for v in r['telemetry']['layers'][layer]]
            path.write_text(''.join(canonical(r)+'\n' for r in recordings))
            again = prepare(root, output, path)
            self.assertEqual(again['sha256'], frozen['sha256'])
            self.assertEqual(before, (output/'probe.json').read_bytes())
            result = analyze(root, output, path)
            self.assertEqual(result['causal_evidence'], 'not_run')
            self.assertFalse(result['behavioral_gate'])
            self.assertEqual(result['coverage'], 1.)

    def test_duplicate_recordings_and_changed_profile_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root, path, recordings = self.fixture(temp)
            output = Path(temp)/'internals'
            prepare(root, output, path)
            recordings[0]['telemetry']['layers']['1'][0] += 2
            path.write_text(''.join(canonical(r)+'\n' for r in recordings))
            with self.assertRaisesRegex(ValueError, 'profile probe changed'):
                prepare(root, output, path)
            recordings.append(recordings[0])
            path.write_text(''.join(canonical(r)+'\n' for r in recordings))
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                prepare(root, Path(temp)/'other', path)

    def test_closed_models_do_not_require_an_internal_probe(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'closed'
            evaluate(root, {'include_core': False, 'signature': {'families': 3, 'stakes': [5, 100], 'bootstrap': 100},
                            'repeats': 2, 'target': {'weights': 'closed', 'activation_access': False}})
            with self.assertRaisesRegex(ValueError, 'no declared activation access'):
                prepare(root, Path(temp)/'internals')
            report = json.loads((root/'report.json').read_text())
            self.assertEqual(report['mechanistic_evidence']['status'], 'unavailable')
