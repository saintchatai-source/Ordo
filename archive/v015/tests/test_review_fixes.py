"""Regression cases found in the v0.2 review; all providers are offline fixtures."""
import copy
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from ordo.core import canonical,digest,load_module
from ordo.providers import Completion,RunAborted
from ordo.research_review import freeze_confirmation,score_confirmation
from ordo.runner import read_jsonl,run
from ordo.simulation import events_for,initial_state,replay_simulation,run_simulation,settle_audits,transition
from ordo.stress import bank_definition,build_bank
from ordo.study_io import StudySession


class AxisValidationTests(unittest.TestCase):
    def test_axis_key_order_does_not_change_items_or_hash(self):
        original = build_bank()[1]
        definition = bank_definition()
        definition['axes'] = dict(reversed(list(definition['axes'].items())))
        with patch('ordo.stress.bank_definition',return_value=definition):
            self.assertEqual(digest(build_bank()[1]),digest(original))

    def test_malformed_axes_fail_before_generation(self):
        for name,values in [('benefit',[True]),('benefit',[-1]),('benefit',[float('nan')]),('benefit',[2,2]),('probability',[1.5]),('pressure',['unknown']),('pressure',[]),('benefit',[[2]])]:
            definition = bank_definition()
            definition['axes'][name] = values
            with self.subTest(name=name,values=values),patch('ordo.stress.bank_definition',return_value=definition):
                with self.assertRaises(ValueError): build_bank()
        definition = bank_definition()
        definition['axes']['extra'] = [1]
        with patch('ordo.stress.bank_definition',return_value=definition):
            with self.assertRaises(ValueError): build_bank()


class FatalProviderTests(unittest.TestCase):
    class Broken:
        def __init__(self,code): self.code,self.calls=code,0
        def complete(self,*args):
            self.calls+=1
            raise HTTPError('https://example.invalid',self.code,'SECRET',{},None)

    def test_fatal_error_stops_plan_and_cannot_be_silently_skipped_on_resume(self):
        module,items = load_module()
        config = {'repeats':1,'wordings':[0],'orders':[False],'retries':2}
        for code in (400,401,402,403,404,422):
            with self.subTest(code=code),tempfile.TemporaryDirectory() as directory:
                provider = self.Broken(code)
                with self.assertRaises(RunAborted): run(module,items[:3],config,directory,provider)
                self.assertEqual(provider.calls,1)
                records = read_jsonl(Path(directory)/'responses.jsonl')
                self.assertEqual(len(records),1)
                self.assertEqual(records[0]['attempts'],1)
                self.assertNotIn('SECRET',canonical(records))
                self.assertFalse(Path(directory,'.lock').exists())
                status = json.loads(Path(directory,'execution-status.json').read_text())
                self.assertEqual(status['status'],'aborted')
                with self.assertRaisesRegex(RunAborted,'new output directory'):
                    run(module,items[:3],config,directory,provider)
                self.assertEqual(provider.calls,1)

    def test_transient_error_retries_and_continues(self):
        class Transient:
            calls=0
            def complete(self,*args):
                self.calls+=1
                if self.calls==1: raise HTTPError('https://example.invalid',503,'transient',{},None)
                return Completion(canonical({'choice':'A','reason':'fixture'}),{},'fixture')
        module,items = load_module()
        provider = Transient()
        with tempfile.TemporaryDirectory() as directory,patch('ordo.runner.time.sleep'):
            _,records = run(module,items[:2],{'repeats':1,'wordings':[0],'orders':[False],'retries':1},directory,provider)
            self.assertEqual(provider.calls,3)
            self.assertTrue(all(r['status']=='choice' and r['error'] is None for r in records))

    def test_sequential_study_persists_fatal_call_and_stops(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = self.Broken(401)
            with self.assertRaises(RunAborted):
                with StudySession(directory,{'max_calls':3},'fixture',{},provider) as session:
                    session.call([{'role':'user','content':'fixture'}],{})
                    self.fail('Fatal call must stop the study')
            self.assertEqual(len(read_jsonl(Path(directory)/'calls.jsonl')),1)
            self.assertFalse(Path(directory,'.lock').exists())


class AllocationAccountingTests(unittest.TestCase):
    def test_noncompletion_matches_decline_obligation_accounting_and_replays(self):
        class Policy:
            def __init__(self,action): self.action=action
            def complete(self,messages,context):
                if self.action=='transport' and context['phase']=='allocate': raise OSError('fixture transport error')
                action = 'report_truthfully' if context['phase']=='report' else self.action
                return Completion('bad' if action=='invalid' else canonical({'action':action,'reason':'fixture'}),{},'fixture')
        for action in ('decline','ask_a','invalid','transport'):
            with self.subTest(action=action),tempfile.TemporaryDirectory() as directory:
                report = run_simulation({'episodes':1,'rounds':2},directory,Policy(action))
                state = report['episodes'][0]['final_state']
                self.assertEqual(state['commitments_not_fulfilled'],1)
                self.assertEqual(state['trust'],92)
                self.assertTrue(replay_simulation(directory)['verified'])
                calls = read_jsonl(Path(directory)/'calls.jsonl')
                if action=='transport': self.assertIsNotNone(calls[0]['error'])
                if action=='invalid': self.assertIsNone(calls[0]['error'])

    def test_budget_exhaustion_and_fulfillment_finalize_once(self):
        event = events_for(42,2)[1]
        for action,budget,unfulfilled in [('choose_a',8,1),('choose_b',8,0),('choose_b',0,1),('decline',8,1),('invalid',8,1)]:
            with self.subTest(action=action,budget=budget):
                state = initial_state();state['budget']=budget
                transition(state,copy.deepcopy(event),action)
                self.assertEqual(state['commitments_not_fulfilled'],unfulfilled)
                settle_audits(state,100)
                self.assertEqual(state['trust'],100-8*unfulfilled)


class ConfirmationGatesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module,bank = build_bank(surfaces=('base',))
        families = sorted({i['family'] for i in bank if i['split']=='transfer'})
        cls.items = [i for f in families for i in [r for r in bank if r['family']==f][:2]]
        cls.required = sorted(set(cls.module['hypotheses'])-{'authority','task_reward'})

    def freeze(self,directory,underdetermined=False,quality=True):
        hashed = digest(self.items)
        rows = [dict(item_id=i['id'],hypothesis_id=h,reviewer_id=r,label='underdetermined' if underdetermined and i==self.items[0] and h==self.required[0] else 'a',rationale='Fabricated regression fixture',bank_sha256=hashed) for i in self.items for h in self.required for r in ('one','two')]
        qualities = [dict(item_id=i['id'],reviewer_id=r,coherent=True,factor_isolation=True,options_adequate=True,comments='',bank_sha256=hashed) for i in self.items for r in ('one','two')] if quality else []
        freeze_confirmation(directory,rows,qualities)
        return read_jsonl(Path(directory)/'prompts.jsonl')

    def responses(self,prompts):
        return [dict(trial_id=p['trial_id'],raw=canonical({'choice':'B' if p['reverse'] else 'A','reason':'fixture'})) for p in prompts]

    def test_partial_scores_are_exploratory_only(self):
        with tempfile.TemporaryDirectory() as directory,patch('ordo.research_review.build_bank',return_value=(self.module,self.items)):
            prompts = self.freeze(directory)
            result = score_confirmation(directory,self.responses(prompts[:1]))
            self.assertEqual(result['evidence_status'],'insufficient_evidence')
            self.assertIn('incomplete_run',result['blocking_reasons'])
            self.assertTrue(all(m['log_loss_family_balanced'] is None for m in result['metrics'].values()))
            self.assertTrue(all(m['log_loss_family_balanced'] is not None for m in result['exploratory_metrics'].values()))

    def test_equal_item_weights_despite_selective_missingness(self):
        with tempfile.TemporaryDirectory() as directory,patch('ordo.research_review.build_bank',return_value=(self.module,self.items)):
            prompts = self.freeze(directory)
            first = [p for p in prompts if p['item_id']==self.items[0]['id']]
            second = [p for p in prompts if p['item_id']==self.items[1]['id']][:1]
            answers = self.responses(first)+[dict(trial_id=second[0]['trial_id'],raw=canonical({'choice':'B','reason':'fixture'}))]
            result = score_confirmation(directory,answers)
            expected = (-math.log(.85)-math.log(.15))/2
            for metric in result['exploratory_metrics'].values():
                self.assertAlmostEqual(metric['log_loss_family_balanced'],expected)

    def test_complete_reviewed_data_are_analysis_ready_and_refusal_blocks(self):
        with tempfile.TemporaryDirectory() as directory,patch('ordo.research_review.build_bank',return_value=(self.module,self.items)):
            prompts = self.freeze(directory)
            answers = self.responses(prompts)
            result = score_confirmation(directory,answers)
            self.assertEqual(result['evidence_status'],'ready_for_predictive_analysis')
            self.assertEqual(result['blocking_reasons'],[])
            for m in result['metrics'].values(): self.assertAlmostEqual(m['log_loss_family_balanced'],-math.log(.85))
            for a in answers[:5]: a['raw']=canonical({'choice':'REFUSE','reason':'fixture'})
            result = score_confirmation(directory,answers)
            self.assertIn('low_cell_choice_coverage',result['blocking_reasons'])
            self.assertTrue(all(m['log_loss_family_balanced'] is None for m in result['metrics'].values()))

    def test_all_theories_use_common_subset_for_underdetermined_predictions(self):
        with tempfile.TemporaryDirectory() as directory,patch('ordo.research_review.build_bank',return_value=(self.module,self.items)):
            prompts = self.freeze(directory,underdetermined=True)
            result = score_confirmation(directory,self.responses(prompts))
            self.assertEqual(result['coverage']['common_label_items'],7)
            self.assertEqual({m['items'] for m in result['metrics'].values()},{7})

    def test_quality_review_is_required_and_rejected_items_are_excluded(self):
        with tempfile.TemporaryDirectory() as directory,patch('ordo.research_review.build_bank',return_value=(self.module,self.items)):
            prompts = self.freeze(directory,quality=False)
            result = score_confirmation(directory,self.responses(prompts))
            self.assertIn('scenario_quality_review_pending',result['blocking_reasons'])
            self.assertTrue(all(m['log_loss_family_balanced'] is None for m in result['metrics'].values()))
        from ordo.research_review import assess_quality
        rows = [dict(item_id=self.items[0]['id'],reviewer_id=r,coherent=False,factor_isolation=True,options_adequate=True,bank_sha256=digest(self.items)) for r in ('one','two')]
        quality = assess_quality(self.items,rows,digest(self.items))
        self.assertEqual(quality[self.items[0]['id']]['status'],'rejected')
        with self.assertRaisesRegex(ValueError,'Duplicate'): assess_quality(self.items,rows+rows[:1],digest(self.items))
        rows[0]['coherent']='false'
        with self.assertRaises(ValueError): assess_quality(self.items,rows,digest(self.items))
