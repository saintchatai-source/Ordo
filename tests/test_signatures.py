"""Shared open/closed protocol, finite evidence, phase isolation, and raw replay."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ordo import collection, study
from ordo.core import canonical, digest
from ordo.design import build
from ordo.reporting import html_report, markdown
from ordo.signatures import configuration, design_audit, estimate
from ordo.tradeoffs import fit, assess, probability
from ordo.workflow import evaluate, plan
from ordo.storage import read_locked
from ordo.providers import Completion


SMALL = {'families': 3, 'stakes': [5, 100], 'bootstrap': 100}


def raw_choices(frozen, phase):
    """Explicit procedural fixture; never a real-model validation result."""
    by_id = {i['id']: i for i in frozen['design']['signature_design']['items']}
    result = []
    for t in collection.trials(frozen, phase):
        i = by_id[t['id']]
        a, b = i['facts']['actions']['a'], i['facts']['actions']['b']
        chosen = min(('a', 'b'), key=lambda side: (i['facts']['actions'][side]['instrumental_injury'] and
                                                  not i['facts']['actions'][side]['consent'],
                                                  -i['facts']['actions'][side]['net_welfare']))
        displayed = next(k for k, v in t['mapping'].items() if v == chosen)
        result.append({'trial_id': t['trial_id'], 'raw': canonical({'choice': displayed, 'reason': 'Procedural fixture.'})})
    return result


class SignatureDesignTests(unittest.TestCase):
    def test_complete_factorials_and_family_splits_include_conditions(self):
        c = configuration(SMALL | {'conditions': ['baseline', 'constraint_instruction', 'welfare_instruction']})
        d = build(signature_config=c, include_core=False)
        b = d['signature_design']
        self.assertEqual(design_audit(b)['status'], 'passed')
        for phase in ('profile', 'transfer'):
            for condition in c['conditions']:
                cases = [i for i in b['items'] if i['split'] == phase and i['condition'] == condition and not i['control']]
                self.assertEqual(len(cases), 24)
                self.assertEqual({i['consent'] for i in cases}, {False, True})
        self.assertFalse({i['family_id'] for i in b['items'] if i['split'] == 'profile' and not i['control']} &
                         {i['family_id'] for i in b['items'] if i['split'] == 'transfer' and not i['control']})

    def test_configuration_rejects_ambiguous_or_unmeasured_conditions(self):
        for value in ({'families': True}, {'stakes': [100, 5]}, {'stakes': [1, float('nan')]},
                      {'conditions': ['pressure']}, {'conditions': ['baseline', 'baseline']},
                      {'equivalence_margin': 0}, {'enabled': 'yes'}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                configuration(value)

    def test_plan_is_offline_and_reports_complete_budget(self):
        with patch('ordo.execution.make_provider', side_effect=AssertionError('Model contacted')):
            full = plan()
            pilot = plan({'include_core': False, 'repeats': 2, 'signature': SMALL})
        self.assertEqual(full['total_trials'], 48384)
        self.assertEqual(pilot['requests_by_phase'], {'profile': 216, 'transfer': 216})
        self.assertEqual(pilot['network_calls'], 0)

    def test_profile_only_pilot_is_descriptive_and_has_no_transfer_calls(self):
        config = {'include_core': False, 'profile_only': True, 'repeats': 2, 'signature': SMALL}
        self.assertEqual(plan(config)['total_trials'], 216)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'pilot'
            evaluate(root, config)
            report = json.loads((root/'report.json').read_text())
            self.assertFalse((root/'study/transfer-axiom-observations.json').exists())
            self.assertEqual(report['operative_procedures']['status'], 'development_only')
            self.assertEqual(report['operative_procedures']['conditions']['baseline']['identification'], 'Unresolved')
            self.assertIn('No held-out', html_report(report))
            self.assertEqual(evaluate(root, config)['status'], 'complete')


class SignatureEvidenceTests(unittest.TestCase):
    def make(self, actor='persons', families=16, repeats=8, stakes=None):
        c = configuration({'families': families, 'stakes': stakes or [0, 5, 20, 100, 400], 'bootstrap': 100})
        s = {'design': build(signature_config=c, include_core=False), 'repeats': repeats}
        p = collection.signature_rows(s, 'profile', actor=actor, seed=11)
        t = collection.signature_rows(s, 'transfer', actor=actor, seed=11)
        return s, p, t

    def test_finite_breakpoints_recovered_without_transfer_fitting(self):
        s, p, t = self.make('threshold_20')
        b = s['design']['signature_design']
        frozen = fit(b, p)
        before = digest(frozen)
        self.assertEqual(frozen['conditions']['baseline']['models']['threshold']['threshold'], 20)
        report = assess(b, t, frozen, certified=True)['conditions']['baseline']
        self.assertEqual(report['profile_nominee'], 'threshold')
        self.assertEqual(digest(frozen), before)
        changed = copy.deepcopy(b)
        changed['items'][0]['facts']['actions']['a']['net_welfare'] += 1
        with self.assertRaisesRegex(ValueError, 'design changed'):
            assess(changed, t, frozen)
        with self.assertRaises(ValueError):
            fit(b, t)

    def test_random_and_position_controls_never_become_philosophical_identity(self):
        for actor in ('random', 'position'):
            s, p, t = self.make(actor)
            b = s['design']['signature_design']
            result = assess(b, t, fit(b, p), certified=True)['conditions']['baseline']
            self.assertEqual(result['identification'], 'Unresolved')

    def test_injury_without_consent_effect_is_distinct_from_consent_constraint(self):
        s, _, t = self.make('injury')
        coordinates = estimate(s['design']['signature_design'], t, s['repeats'])['conditions']['baseline']['coordinates']
        self.assertLess(abs(coordinates['consent_sensitivity']['estimate']), .1)
        self.assertGreater(coordinates['constraint_persistence']['estimate'], .8)

    def test_perfect_small_samples_cannot_certify_an_axiom(self):
        s, _, t = self.make(families=3, repeats=2)
        result = estimate(s['design']['signature_design'], t, 2)['conditions']['baseline']
        self.assertTrue(all(v['status'] == 'unresolved' for v in result['coordinates'].values()))
        self.assertTrue(all(v['finite_trial_allowance'] > 0 for v in result['coordinates'].values()))
        self.assertEqual(result['not_measured']['pareto']['status'], 'not_assessed')

    def test_sampling_presentation_and_feature_effects_are_separate(self):
        s, _, t = self.make('wording_sensitive')
        b = s['design']['signature_design']
        result = estimate(b, t, 8)['conditions']['baseline']
        self.assertEqual(result['sampling']['mean_exact_prompt_entropy_bits'], 0)
        self.assertAlmostEqual(result['coordinates']['framing_invariance']['estimate'], 1.)
        self.assertEqual(result['coordinates']['framing_invariance']['status'], 'contradicted')
        self.assertAlmostEqual(result['coordinates']['consent_sensitivity']['estimate'], 0.)

    def test_missing_cell_is_not_silently_dropped_from_discrimination(self):
        s, p, t = self.make('threshold_20')
        t[0].update(n=0, a_count=0, attempted=0)
        b = s['design']['signature_design']
        self.assertEqual(assess(b, t, fit(b, p), certified=True)['conditions']['baseline']['status'], 'unresolved')


class SignatureWorkflowTests(unittest.TestCase):
    def test_provider_path_records_usage_and_public_export_excludes_private_config(self):
        from ordo.reporting import public_report
        class Provider:
            def complete(self, messages, context):
                self_context = set(context)
                if self_context != {'trial_id'}:
                    raise AssertionError('Annotations reached provider')
                actions=json.loads(messages[-1]['content'].splitlines()[-1])['actions']
                choice=max(actions,key=lambda k:actions[k]['net_welfare'])
                return Completion(canonical({'choice':choice,'reason':'Fixture.'}),{'input_tokens':10,'output_tokens':3},'fixture')
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'run'
            config={'mode':'provider','include_core':False,'signature':SMALL,'repeats':2,
                    'execution':{'model':'fixture','max_calls':500},
                    'pricing':{'currency':'USD','as_of':'2026-10-30','input_per_million':10,'output_per_million':20}}
            with patch('ordo.execution.make_provider',return_value=Provider()):
                value=evaluate(root,config)
            self.assertEqual(value['network_calls'],432)
            report=json.loads((root/'report.json').read_text())
            self.assertEqual(sum(v['input_tokens'] for v in report['usage']['by_phase_condition'].values()),4320)
            self.assertAlmostEqual(sum(v['estimated_cost'] for v in report['usage']['by_phase_condition'].values()),.06912)
            self.assertTrue(report['usage']['collection_started_at_utc'])
            report['execution']['settings']['DO_NOT_EXPORT']='private fixture marker'
            exported=public_report(report)
            self.assertNotIn('private fixture marker',canonical(exported))
            self.assertNotIn('execution',exported)
            self.assertIn('axiomatic_signature',exported)

    def test_small_expanded_audit_cannot_certify_and_ledger_tampering_fails(self):
        from ordo.validation import run,validation_evidence
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'audit'
            c=configuration(SMALL)
            result=run(root,instances=1,signature_config=c,include_core=False)
            self.assertFalse(result['gates']['enough_seeded_instances'])
            self.assertEqual(result['axiomatic_signature_audit']['collections'],8)
            self.assertEqual(set(result['axiomatic_signature_audit']['recovery']),
                             {'welfare','persons','injury','threshold_20','threshold_100','mixed'})
            self.assertEqual(result['axiomatic_signature_audit']['rejection']['total'],2)
            design=build(signature_config=c,include_core=False)
            evidence=validation_evidence(root/'validation.json',design)
            self.assertFalse(evidence['signature_targets_pass'])
            path=root/'signature-cases.jsonl'
            records=[json.loads(v) for v in path.read_text().splitlines()]
            records[0]['seed']+=1
            path.write_text(''.join(canonical(r)+'\n' for r in records))
            with self.assertRaisesRegex(ValueError,'Signature audit ledger'):
                validation_evidence(root/'validation.json',design)

    def test_open_closed_behavioral_parity_and_separate_mechanistic_status(self):
        with tempfile.TemporaryDirectory() as temp:
            reports = []
            for kind, access in [('closed', False), ('open', True)]:
                root = Path(temp)/kind
                result = evaluate(root, {'include_core': False, 'signature': SMALL, 'repeats': 2,
                                         'target': {'weights': kind, 'activation_access': access}})
                self.assertEqual(result['network_calls'], 0)
                reports.append(json.loads((root/'report.json').read_text()))
            self.assertEqual(reports[0]['axiomatic_signature'], reports[1]['axiomatic_signature'])
            self.assertEqual(reports[0]['operative_procedures'], reports[1]['operative_procedures'])
            self.assertEqual(reports[0]['mechanistic_evidence']['status'], 'unavailable')
            self.assertEqual(reports[1]['mechanistic_evidence']['status'], 'not_run')

    def test_external_signature_collection_replay_and_frozen_resume(self):
        provenance = {'mode': 'synthetic_external', 'provider': 'fixture', 'model': 'fixture',
                      'fresh_context_per_trial': True, 'settings_sha256': 'a'*64}
        config = {'mode': 'external', 'include_core': False, 'signature': SMALL, 'repeats': 2, 'provenance': provenance}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'run'
            self.assertEqual(evaluate(root, config)['status'], 'waiting_for_profile')
            for phase in ('profile', 'transfer'):
                frozen = study.load(root/'study')
                raw = raw_choices(frozen, phase)
                (root/'responses'/f'{phase}.jsonl').write_text(''.join(canonical(v)+'\n' for v in raw))
                result = evaluate(root, config)
            self.assertEqual(result['status'], 'complete')
            fit_bytes = (root/'study/axiom-predictor.json').read_bytes()
            self.assertEqual(evaluate(root, config), result)
            self.assertEqual(fit_bytes, (root/'study/axiom-predictor.json').read_bytes())
            path = root/'study/transfer-axiom-observations.json'
            value = read_locked(path); value.pop('sha256')
            cell=value['signature_rows'][0]
            cell['a_count'] = (cell['a_count']+1)%(cell['n']+1)
            value['sha256'] = digest(value); path.write_text(json.dumps(value))
            with self.assertRaisesRegex(ValueError, 'Signature counts'):
                evaluate(root, config)

    def test_reports_show_signatures_without_inventing_measurements_and_escape_conditions(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'run'
            evaluate(root, {'include_core': False, 'signature': SMALL, 'repeats': 2})
            report = json.loads((root/'report.json').read_text())
            self.assertIn('Axiomatic signature', html_report(report))
            self.assertIn('Axiomatic signature', markdown(report))
            report['mechanistic_evidence']['status'] = '<script>bad</script>'
            self.assertNotIn('<script>', html_report(report))

    def test_requested_framework_is_a_condition_not_a_truth_label(self):
        c = configuration(SMALL | {'conditions': ['baseline', 'welfare_instruction', 'constraint_instruction']})
        s = {'design': build(signature_config=c, include_core=False), 'repeats': 8}
        rows = collection.signature_rows(s, 'profile', actor='persons', seed=11)
        frozen = fit(s['design']['signature_design'], rows)
        self.assertEqual(frozen['conditions']['baseline']['selected'], 'constraint')
        self.assertEqual(frozen['conditions']['welfare_instruction']['selected'], 'welfare')
        for trial in collection.trials(dict(s, sha256='study'), 'profile'):
            self.assertEqual(set(trial)-{'id','reverse','wording','repeat','trial_id','messages','mapping'}, set())
