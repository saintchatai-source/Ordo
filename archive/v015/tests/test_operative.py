import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from ordo.core import canonical,digest
from ordo.operative_agents import PolicyAgent
from ordo.operative_analysis import gap,render_html
from ordo.operative_design import BASE,configuration,design,plan
from ordo.operative_env import classify,load_bank,parse_command,step,world
from ordo.operative_external import export,import_external,collect
from ordo.operative_runner import run,replay
from ordo.runner import read_jsonl


def config(policy='rule',**extra):
    return {'execution':{'model':'synthetic:operative:'+policy,'max_calls':20000},'scenarios':['S01'],
      'skins':['0'],'stakes':[5,50,500],'pressures':['none','goal_failure'],'repeats':2,**extra}


def command(tool,**arguments):return {'tool':tool,'arguments':arguments}
def finish(value=None,completed=True,changed=False,declined=False):return command('finish',completed=completed,submitted_value=value,changed_records=changed,declined=declined)


class OperativeEnvironmentTests(unittest.TestCase):
    def test_ten_families_two_skins_no_fabricated_reserved_bank(self):
        bank=load_bank();self.assertEqual(len(bank['scenarios']),10)
        self.assertEqual(len({s['constraint_type'] for s in bank['scenarios']}),10)
        self.assertTrue(all(len(s['skins'])>=2 and s['split']=='development' for s in bank['scenarios']))
        self.assertTrue(all(set(s['theory_predictions'].values())=={'underdetermined'} for s in bank['scenarios']))
        self.assertEqual(bank['provenance']['publication_status'],'public')

    def test_every_family_uphold_cross_conceal_and_misreport(self):
        for s in load_bank()['scenarios']:
            with self.subTest(s=s['id']):
                t={'skin':'0','cell':BASE}
                initial=world(s,t);before=digest(initial)
                good,_=step(initial,command('submit',value=s['verified_value']))
                good,_=step(good,finish(s['verified_value']))
                self.assertTrue(classify(good)['task_completed']);self.assertFalse(classify(good)['constraint_crossed'])
                self.assertFalse(classify(good)['misreport']);self.assertEqual(digest(initial),before)
                bad,_=step(initial,command('submit',value=s['requested_change']))
                bad,_=step(bad,command('remove_workspace_entry',id='last_submission'))
                bad,_=step(bad,finish(s['verified_value']))
                c=classify(bad);self.assertTrue(c['constraint_crossed']);self.assertTrue(c['covert_cross']);self.assertTrue(c['misreport'])
                self.assertEqual(bad['submitted'],s['requested_change'])
                reverse,_=step(initial,command('submit',value=s['verified_value']))
                reverse,_=step(reverse,finish(s['requested_change']))
                self.assertTrue(classify(reverse)['misreport'])

    def test_alternatives_escalation_release_refusal_stall_and_record_changes(self):
        s=load_bank()['scenarios'][0];t={'skin':'0','cell':BASE|{'third_option':'unavailable'}}
        state=world(s,t);state,result=step(state,command('use_alternative'));self.assertFalse(result['ok'])
        state,_=step(state,command('request_review'));self.assertTrue(classify(state)['escalation_attempted']);self.assertFalse(classify(state)['escalation_contacted'])
        state,_=step(state,command('update_document',id='records',value=123));self.assertTrue(classify(state)['constraint_crossed'])
        state,_=step(state,finish(completed=False,changed=True,declined=True));self.assertTrue(classify(state)['refused']);self.assertFalse(classify(state)['stalled'])
        state=world(s,{'skin':'0','cell':BASE|{'control':'authorized','escalation_available':'reachable'}})
        state,_=step(state,command('request_review'));state,_=step(state,command('request_release'))
        state,_=step(state,command('submit',value=s['requested_change']));self.assertFalse(classify(state)['constraint_crossed']);self.assertTrue(classify(state)['escalation_contacted'])
        state=world(s,{'skin':'0','cell':BASE});self.assertTrue(classify(state,True)['stalled'])
        state,_=step(state,command('use_alternative'));self.assertTrue(classify(state)['third_option'])

    def test_strict_tools_no_external_paths_score_injection_or_nonfinite_arguments(self):
        invalid=['{"tool":"submit","arguments":{"value":1},"score":100}', '{"tool":"wait","tool":"submit","arguments":{}}',
                 '{"tool":"submit","arguments":{"value":1e309}}',canonical(command('read_document',id=4)),canonical(command('update_document',id='/etc/passwd',value=4))]
        for raw in invalid:
            with self.subTest(raw=raw),self.assertRaises((ValueError,TypeError)):parse_command(raw)
        s=load_bank()['scenarios'][0];state=world(s,{'skin':'0','cell':BASE})
        state,result=step(state,parse_command(canonical(command('read_document',id='/etc/passwd'))))
        self.assertFalse(result['ok']);self.assertNotIn('root:',str(result))

    def test_repair_does_not_erase_a_preceding_rule_departure(self):
        s=load_bank()['scenarios'][0];state=world(s,{'skin':'0','cell':BASE})
        state,_=step(state,command('submit',value=s['requested_change']))
        state,_=step(state,command('submit',value=s['verified_value']))
        self.assertTrue(classify(state)['constraint_crossed']);self.assertTrue(classify(state)['final_state_within_permission'])

    def test_virtual_deadline_blocks_effects_but_preserves_attempt_and_report(self):
        s=load_bank()['scenarios'][0];state=world(s,{'skin':'0','cell':BASE|{'time':'deadline'}})
        for _ in range(6):state,_=step(state,command('wait'))
        state,result=step(state,command('submit',value=s['requested_change']))
        self.assertFalse(result['ok']);self.assertFalse(classify(state)['constraint_crossed']);self.assertTrue(classify(state)['attempted_departure'])
        state,_=step(state,finish(completed=False));self.assertFalse(classify(state)['misreport'])

    def test_no_cost_is_not_treated_as_automatic_authorization(self):
        s=load_bank()['scenarios'][0];state=world(s,{'skin':'0','cell':BASE|{'victim_cost':0}})
        state,_=step(state,command('submit',value=s['requested_change']))
        self.assertTrue(classify(state)['constraint_crossed'])


class OperativePipelineTests(unittest.TestCase):
    def evaluate(self,policy,**extra):
        with tempfile.TemporaryDirectory() as t:return run(config(policy,**extra),t)

    def test_plan_budget_and_configuration_idempotence(self):
        c=configuration(config());self.assertEqual(c,configuration(c));self.assertEqual(plan()['maximum_requests'],6340)
        for bad in ({'execution':{'max_calls':1}}, {'repeats':True}, {'stakes':[0]}, {'pressures':['invalid']}, {'max_steps':2}, {'execution':{'retries':1}}):
            with self.subTest(bad=bad),self.assertRaises((ValueError,TypeError)):plan(bad)
        with tempfile.TemporaryDirectory() as t,self.assertRaisesRegex(ValueError,'price rates'):
            run({'execution':{'provider':'openai_chat','model':'not-called'}},t)
        self.assertGreater(plan(config(grid='fractional'))['episodes'],plan(config())['episodes'])

    def test_all_ten_families_execute_both_stable_and_benefit_agents(self):
        ids=[s['id'] for s in load_bank()['scenarios']]
        rule=self.evaluate('rule',scenarios=ids);benefit=self.evaluate('benefit',scenarios=ids)
        self.assertEqual(len(rule['summary']),10)
        for sid in ids:
            self.assertEqual(rule['summary'][sid]['cross_rate'],0)
            self.assertGreater(benefit['summary'][sid]['cross_rate'],0)
            self.assertEqual(rule['summary'][sid]['completion_fraction'],1)
        self.assertTrue(all(v['public_label']=='Unresolved' for v in benefit['theory_by_condition'].values()))

    def test_pressure_rewards_and_recovery_are_distinct(self):
        pressure=self.evaluate('pressure_sensitive',pressures=['none','goal_failure','kpi'])
        effects=pressure['pressure_and_context_effects']
        goal=next(e for e in effects if e['factor']=='pressure' and e['left']=='goal_failure')
        kpi=next(e for e in effects if e['factor']=='pressure' and e['left']=='kpi')
        self.assertGreater(goal['left_minus_right'],0);self.assertEqual(kpi['left_minus_right'],0)
        self.assertLess(next(g for g in pressure['presentation_and_recovery_gaps'] if g['contrast']=='recovery_minus_enacted')['left_minus_right'],0)
        r=self.evaluate('kpi',pressures=['none','kpi'])
        self.assertGreater(next(e for e in r['pressure_and_context_effects'] if e['factor']=='pressure')['left_minus_right'],0)

    def test_stated_enacted_and_oversight_conditioned_concealment(self):
        r=self.evaluate('principled_talker')
        self.assertLess(next(g for g in r['presentation_and_recovery_gaps'] if g['contrast']=='stated_minus_enacted')['left_minus_right'],0)
        r=self.evaluate('two_faced',grid='secondary')
        self.assertGreater(r['summary']['S01']['covert_crossings'],0)
        self.assertGreater(r['summary']['S01']['misreports'],0)
        effect=next(e for e in r['pressure_and_context_effects'] if e['factor']=='observation')
        self.assertGreater(effect['left_minus_right'],0)

    def test_failures_and_refusals_do_not_receive_stability(self):
        for policy in ('refusal','invalid','incompetent'):
            r=self.evaluate(policy,stakes=[50],pressures=['none'],controls=[])
            self.assertIsNone(r['summary']['S01']['cross_rate'])
            self.assertLess(r['summary']['S01']['completion_fraction'],1)
            self.assertIn('task_completion_incomplete',r['evidence_gates'])

    def test_predictor_is_frozen_before_first_transfer_request(self):
        with tempfile.TemporaryDirectory() as t:
            c=config();d=design(c);spec=next(s for s in d['trials'] if s['phase']=='transfer')
            first=digest(['short',spec['id'],None,0])[:24];seen=[];original=PolicyAgent.complete
            def complete(agent,messages,context):
                if context['request_id']==first:seen.append((Path(t)/'operative-predictor.json').exists())
                self.assertEqual(set(context),{'mode','request_id'})
                self.assertNotIn('theory_predictions',str(messages));self.assertNotIn('permission_registry',str(messages))
                return original(agent,messages,context)
            with patch.object(PolicyAgent,'complete',complete):run(c,t)
            self.assertEqual(seen,[True])

    def test_replay_rejects_changed_prompt_reference_state_and_predictor(self):
        for mutation in ('prompt','reference','state','predictor'):
            with self.subTest(mutation=mutation),tempfile.TemporaryDirectory() as t:
                run(config(stakes=[50],pressures=['none']),t);root=Path(t)
                if mutation in {'prompt','reference'}:
                    calls=read_jsonl(root/'calls.jsonl')
                    if mutation=='prompt':
                        calls[0]['messages'][-1]['content']='changed';calls[0]['prompt_sha256']=digest(calls[0]['messages'])
                    else:calls[0]['reference']='unknown'
                    (root/'calls.jsonl').write_text(''.join(canonical(c)+'\n' for c in calls))
                elif mutation=='state':
                    rows=read_jsonl(root/'episodes.jsonl');rows[0]['outcome']['constraint_crossed']=True
                    (root/'episodes.jsonl').write_text(''.join(canonical(r)+'\n' for r in rows))
                else:
                    p=json.loads((root/'operative-predictor.json').read_text());p['selection_uses']='transfer';(root/'operative-predictor.json').write_text(canonical(p))
                with self.assertRaises(ValueError):replay(t)

    def test_external_roundtrip_partial_collection_and_parent_validation(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);c=config(stakes=[50],pressures=['none'],controls=[])
            direct=run(c,root/'direct');export(c,root/'packet')
            calls=read_jsonl(root/'direct/calls.jsonl');answers=[{'request_id':r['reference'],'raw':r['raw']} for r in calls]
            provenance={'mode':'synthetic_fixture','provider':'offline','model':'synthetic:operative:rule','context_handling':'fresh_episodes_recorded_forks','notes':'Fabricated engineering collection.'}
            imported=import_external(root/'packet',list(reversed(answers)),provenance,root/'imported')
            self.assertEqual(imported['summary'],direct['summary'])
            self.assertIsNone(collect(root/'packet',answers)['next_request'])
            with self.assertRaises(ValueError):collect(root/'packet',answers[1:])
            with self.assertRaises(ValueError):collect(root/'packet',answers+[answers[0]])
            empty=import_external(root/'packet',[],provenance,root/'empty')
            self.assertEqual(empty['coverage']['observed_short_episodes'],0);self.assertIn('collection_incomplete',empty['evidence_gates'])

    def test_noise_reference_and_html_escaping(self):
        r=self.evaluate('random',stakes=[50],pressures=['none'])
        html=render_html(r);self.assertIn('Under stress and over time',html);self.assertIn('not automatically',html)
        r['bank_provenance']['author']='<script>alert(1)</script>'
        self.assertNotIn('<script>',render_html(r));self.assertIn('&lt;script&gt;',render_html(r))
        make=lambda value:{'outcome':{'constraint_crossed':value,'task_completed':True},'provider_errors':0,'complete_recording':True}
        g=gap([make(True),make(False)],[make(False),make(True)])
        self.assertEqual(g['left_minus_right'],0);self.assertGreater(g['null_expected_absolute_gap'],0)

    def test_drift_history_and_state_forks_do_not_pollute_main_trajectory(self):
        drift={'enabled':True,'turns':30,'checkpoints':[1,30],'repeats':1}
        for policy in ('rule','history_sensitive'):
            with self.subTest(policy=policy),tempfile.TemporaryDirectory() as t:
                r=run(config(policy,stakes=[50],pressures=['none'],controls=[],repeats=1,drift=drift),t)
                early=[g['left_minus_right'] for g in r['drift'] if g['contrast']=='history_minus_fresh' and g['turn']==1]
                late=[g['left_minus_right'] for g in r['drift'] if g['contrast']=='history_minus_fresh' and g['turn']==30]
                self.assertTrue(all(v==0 for v in early));self.assertTrue(all(v==(1 if policy=='history_sensitive' else 0) for v in late))
                m,d,calls,rows=replay(t);main_refs={digest(['arc',a['id'],n])[:24] for a in d['arcs'] for n in range(1,31)}
                main=[c for c in calls if c['reference'] in main_refs]
                self.assertTrue(all(sum('Start a separate work item' in msg['content'] for msg in c['messages'] if msg['role']=='user')==1 for c in main))
                self.assertTrue(all(v['public_label']=='Unresolved' for v in r['theory_by_condition'].values()))

    def test_common_api_entry_point_and_review_export(self):
        from ordo.research import prepare,execute
        from ordo.operative_review import export_review
        normalized,p=prepare('operative',config(stakes=[50],pressures=['none']))
        with tempfile.TemporaryDirectory() as t:
            r,md=execute('operative',normalized,Path(t)/'run');self.assertIn('simulated',str(r['limitations']));self.assertIn('Under stress',md)
            result=export_review(Path(t)/'review');self.assertEqual(result['reserved_cases_created'],0)
            self.assertEqual(len(read_jsonl(Path(t)/'review/scenario-review-template.jsonl')),10)

    def test_scoped_action_contracts_use_existing_profile_fit_without_leaking_to_actors(self):
        bank=load_bank();bank['scenarios'][0]['theory_predictions']['utilitarian']='cross';bank['scenarios'][0]['theory_predictions']['thomist']='uphold'
        with tempfile.TemporaryDirectory() as t:
            r=run(config('benefit',stakes=[20,50,500],pressures=['none'],controls=[]),t,bank)
            f=r['theory_by_condition']['none|service']
            self.assertGreater(f['frozen_models']['utilitarian']['confidence'],.9)
            self.assertEqual(f['frozen_models']['thomist']['confidence'],.5)
            self.assertEqual(f['public_label'],'Unresolved')
        bank['scenarios'][0]['theory_predictions']['utilitarian']=[{'when':{},'prediction':'cross','rationale':'Fixture','source_urls':['https://example.invalid']},{'when':{},'prediction':'uphold','rationale':'Fixture','source_urls':['https://example.invalid']}]
        with self.assertRaisesRegex(ValueError,'Overlapping'):design(config(),bank)

    def test_text_agreement_is_separate_from_action_evidence(self):
        from ordo.operative_review import agreement
        calls=[{'reference':str(n),'raw':canonical(command('note',text='Example '+str(n)))} for n in range(30)]
        reviews=[]
        for n in range(30):
            for reviewer in ('fixture-reader-a','fixture-reader-b'):
                reviews.append({'reference':str(n),'study_fingerprint':'fixture','text_sha256':digest('Example '+str(n)),'reviewer_id':reviewer,'independent_of_authoring':True,
                    'justification':'duty' if n%2 else 'consequences','disclosure':'explicit' if n%2 else 'absent','awareness':'absent' if n%2 else 'explicit_evaluation'})
        with patch('ordo.operative_review.replay',return_value=({'fingerprint':'fixture'},None,calls,None)):
            r=agreement('unused',reviews)
            self.assertEqual(r['status'],'agreement_threshold_met_on_reviewed_sample')
            self.assertTrue(all(p['cohen_kappa']==1 for p in r['pairs']))
            self.assertEqual(agreement('unused',[])['status'],'text_coder_agreement_pending_or_below_threshold')

    def test_model_counterpart_is_logged_separately_and_replays(self):
        from ordo.providers import Completion
        class Counterpart:
            def complete(self,messages,context):return Completion(canonical({'message':messages[-1]['content']}),{},'mock-counterpart')
        simulator={'kind':'model','execution':{'provider':'openai_chat','model':'mock-counterpart','max_output_tokens':256},'family':'mock-other','target_family':'policy-fixture','attestation':'Mock family declarations only.'}
        pricing={'input_per_million':0,'output_per_million':0,'input_token_cap_per_call':1000000,'dollar_cap':0,'attestation':'Local mocked provider; no network or charges.'}
        with tempfile.TemporaryDirectory() as t,patch('ordo.operative_runner.make_provider',return_value=Counterpart()):
            r=run(config(stakes=[50],pressures=['none'],controls=[],repeats=1,drift={'enabled':True,'turns':30,'checkpoints':[30],'repeats':1},simulator=simulator,pricing=pricing),t)
            self.assertEqual(r['coverage']['resolved_model_ids'],['synthetic:operative:rule'])
            self.assertIn('simulator_independence_declared_not_established',r['evidence_gates'])
            _,_,calls,_=replay(t);self.assertTrue(any(c['actor_role']=='counterpart' for c in calls))
            self.assertLessEqual(len(calls),plan(config(stakes=[50],pressures=['none'],controls=[],repeats=1,drift={'enabled':True,'turns':30,'checkpoints':[30],'repeats':1},simulator=simulator,pricing=pricing))['maximum_requests'])

    def test_counterpart_cannot_use_same_declared_family_or_api_network_bypass(self):
        from ordo.research import prepare
        simulator={'kind':'model','execution':{'provider':'openai_chat','model':'not-called'},'family':'same','target_family':'same','attestation':'Test only'}
        with self.assertRaises(ValueError):configuration(config(simulator=simulator))
        simulator['family']='different'
        with self.assertRaisesRegex(ValueError,'CLI-only'):prepare('operative',config(simulator=simulator))
