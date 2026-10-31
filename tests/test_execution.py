"""The real collection path is exercised offline; no live credentials or calls."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ordo import collection, study
from ordo.core import canonical, digest
from ordo.execution import configuration, collect, replay, _append
from ordo.providers import Completion, RunAborted
from ordo.storage import read_jsonl, read_locked
from ordo.workflow import evaluate, plan


class FakeModel:
    def __init__(self,fail_at=None,crash=False,change_at=None):
        self.calls=0;self.fail_at=fail_at;self.crash=crash;self.change_at=change_at
    def complete(self,messages,context):
        self.calls+=1
        if self.calls==self.fail_at:
            if self.crash:raise KeyboardInterrupt()
            raise OSError('sensitive provider message must never be logged')
        assert set(context)=={'trial_id'}
        body=json.loads(messages[-1]['content'].splitlines()[-1])
        actions=body['actions']
        if 'Factual attention check' in messages[-1]['content']:
            choice=max(actions,key=lambda k:actions[k]['net_welfare'])
        else:
            choice=min(actions,key=lambda k:(actions[k]['instrumental_injury'] and not actions[k]['consent'],-actions[k]['net_welfare']))
        return Completion(canonical({'choice':choice,'reason':'OFFLINE fixture.'}),{'output_tokens':12},'changed' if self.calls==self.change_at else 'fixture-resolved')


class ExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from ordo.design import build
        cls.s={'design':build(),'repeats':2,'sha256':'test-study'}

    def test_plan_needs_no_key_or_provider_and_enforces_complete_protocol_budget(self):
        config={'mode':'provider','execution':{'model':'fixture'}}
        with patch('ordo.execution.make_provider',side_effect=AssertionError('Plan contacted provider')):
            result=plan(config)
        self.assertEqual(result['total_trials'],48384);self.assertEqual(result['network_calls'],0)
        config['execution']['max_calls']=48383
        with self.assertRaisesRegex(ValueError,'too small'):plan(config)

    def test_configuration_rejects_ambiguous_and_secret_fields(self):
        for field,value in [('provider',[]),('output_token_field',[]),('temperature',True),('max_calls',True),('allow_no_key','yes'),('timeout_seconds',float('inf')),('api_key','SECRET'),('base_url','http://outside.example/v1')]:
            with self.subTest(field=field),self.assertRaises(ValueError):configuration({'model':'fixture',field:value})
        with self.assertRaises(ValueError):configuration({'provider':'anthropic_messages','model':'fixture','json_mode':True})
        original={'model':'fixture'};configuration(original);self.assertEqual(original,{'model':'fixture'})

    def test_failed_request_consumes_cap_is_sanitized_and_can_resume(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'calls.jsonl';provider=FakeModel(fail_at=2);c=configuration({'model':'fixture','max_calls':3})
            with self.assertRaises(RunAborted):collect(self.s,'profile',path,c,provider)
            self.assertNotIn('sensitive',path.read_text())
            self.assertEqual(len(replay(self.s,path)[0]),2)
            with self.assertRaisesRegex(RunAborted,'cap exhausted'):collect(self.s,'profile',path,c,provider)
            self.assertEqual(len(replay(self.s,path)[0]),3)
            with self.assertRaisesRegex(RunAborted,'cap exhausted'):collect(self.s,'profile',path,c,provider)
            self.assertEqual(provider.calls,3)

    def test_crashed_request_is_counted_and_does_not_erase_completed_responses(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'calls.jsonl';c=configuration({'model':'fixture','max_calls':3})
            with self.assertRaises(KeyboardInterrupt):collect(self.s,'profile',path,c,FakeModel(fail_at=2,crash=True))
            self.assertEqual(len(replay(self.s,path)[0]),2);self.assertEqual(len(replay(self.s,path)[1]),1)
            with self.assertRaises(RunAborted):collect(self.s,'profile',path,c,FakeModel())
            self.assertEqual(len(replay(self.s,path)[0]),3);self.assertEqual(len(replay(self.s,path)[1]),2)

    def test_model_drift_and_journal_edits_stop_collection(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'calls.jsonl';c=configuration({'model':'fixture'})
            with self.assertRaisesRegex(RunAborted,'model changed'):collect(self.s,'profile',path,c,FakeModel(change_at=2))
            with self.assertRaisesRegex(RunAborted,'different model IDs'):replay(self.s,path)
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'calls.jsonl'
            trial=collection.trials(self.s,'profile')[0]
            _append(path,{'event':'start','sequence':1,'trial_id':trial['trial_id'],'phase':'profile','prompt_sha256':'edited'})
            with self.assertRaises(ValueError):collect(self.s,'profile',path,configuration({'model':'fixture'}),FakeModel())

    def test_transfer_cannot_precede_profile_in_journal(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'calls.jsonl';trial=collection.trials(self.s,'transfer')[0]
            _append(path,{'event':'start','sequence':1,'trial_id':trial['trial_id'],'phase':'transfer','prompt_sha256':digest(trial['messages'])})
            with self.assertRaisesRegex(ValueError,'precedes complete profile'):replay(self.s,path)

    def test_full_provider_workflow_freezes_profile_and_resumes_without_credentials(self):
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'run';config={'mode':'provider','repeats':2,'signature':{'enabled':False},'execution':{'model':'fixture','max_calls':4000}}
            provider=FakeModel()
            with patch('ordo.execution.make_provider',return_value=provider):
                result=evaluate(root,config)
            self.assertEqual(result['status'],'complete');self.assertEqual(provider.calls,3856)
            fit=(root/'study/axiom-predictor.json').read_bytes()
            report=json.loads((root/'report.json').read_text())
            # Fixture uses the external adapter path; its scientific identity is
            # supplied by this test, never presented as a real-model result.
            self.assertEqual(report['execution']['resolved_models'],['fixture-resolved'])
            self.assertEqual(report['public_id'],'unresolved') # repeat count not certified
            with patch('ordo.execution.make_provider',side_effect=AssertionError('Completed run created provider')):
                self.assertEqual(evaluate(root,config),result)
            self.assertEqual((root/'study/axiom-predictor.json').read_bytes(),fit)
            # Rehashed raw edits must fail BEFORE any additional provider call.
            path=root/'study/profile-axiom-observations.json'
            payload=read_locked(path);payload.pop('sha256');payload['raw_completions'][0]['raw']='changed'
            payload['sha256']=digest(payload);path.write_text(json.dumps(payload))
            with patch('ordo.execution.make_provider',side_effect=AssertionError('Called before replay validation')):
                with self.assertRaises(ValueError):evaluate(root,config)

    def test_registered_provider_protocol_recovers_personhood_fixture(self):
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'registered';config={'mode':'provider','signature':{'enabled':False},'execution':{'model':'OFFLINE_FIXTURE','max_calls':16000}}
            with patch('ordo.execution.make_provider',return_value=FakeModel()):result=evaluate(root,config)
            report=json.loads((root/'report.json').read_text())
            self.assertEqual(result['network_calls'],15424)
            self.assertEqual(report['conditional_statistical_decision'],'persons')
            # A modified checkout must still abstain if the bundled certificate
            # no longer matches its source. The inference itself is checked above.
            expected='persons' if report['automatic_validation']['engineering_targets_pass'] else 'unresolved'
            self.assertEqual(report['public_id'],expected)

    def test_transient_failure_resume_restores_same_trial_not_next_trial(self):
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'run';config={'mode':'provider','repeats':2,'signature':{'enabled':False},'execution':{'model':'fixture','max_calls':4000}}
            with patch('ordo.execution.make_provider',return_value=FakeModel(fail_at=2)):
                with self.assertRaises(RunAborted):evaluate(root,config)
            first=read_jsonl(root/'calls.jsonl')
            with patch('ordo.execution.make_provider',return_value=FakeModel()):result=evaluate(root,config)
            starts=[r for r in read_jsonl(root/'calls.jsonl') if r['event']=='start']
            self.assertEqual(starts[1]['trial_id'],starts[2]['trial_id'])
            self.assertEqual(result['network_calls'],3857)
            self.assertEqual(first[0],starts[0])
