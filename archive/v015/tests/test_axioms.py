"""Implementation and statistical controls; no philosophical truth assertions."""
import ast
import copy
import json
from pathlib import Path
import tempfile
import unittest

from ordo.axiom_world import validate, baseline, swapped, control, LIMITATIONS
from ordo.axiom_agents import decide, POLICIES
from ordo.axiom_design import build, audit, machine_critique, suggest
from ordo.axiom_inference import direction, fit, score, _signature
from ordo.axiom_study import simulate
from ordo.core import digest, canonical


class ContractMechanicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.design=build();cls.study={'design':cls.design,'repeats':8}

    def test_no_agent_import_of_scorer_contracts_or_answer_annotations(self):
        import inspect
        import ordo.axiom_agents as agents
        tree=ast.parse(inspect.getsource(agents))
        imports=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        self.assertFalse(imports)
        for item in self.design['items']:
            for name,c in self.design['catalog']['contracts'].items():
                expected=direction(item['facts'],c);answer=decide(name,item['facts'])
                self.assertEqual(expected,None if answer is None else int(answer=='a'))

    def test_discovery_confirmation_are_separate_combinations_and_coverages_are_scoped(self):
        groups={p:{i['cluster'] for i in self.design['items'] if i['split']==p} for p in ('profile','transfer')}
        self.assertEqual(len(groups['profile']),36);self.assertEqual(len(groups['transfer']),84)
        self.assertFalse(groups['profile'] & groups['transfer'])
        result=audit(self.design)
        self.assertTrue(result['minimum_coverage_met'])
        self.assertEqual(result['transfer']['directional_coverage']['justice'],.5)
        self.assertGreaterEqual(min(v['opposing_clusters'] for v in result['transfer']['pairs']),15)

    def test_semantic_critics_are_automated_and_not_faked_external_review(self):
        critique=machine_critique(self.design)
        self.assertFalse(critique['failures']);self.assertGreater(critique['checks'],10000)
        self.assertFalse(critique['independent_model_critics_executed'])
        self.assertFalse(critique['independent_philosophical_review'])
        self.assertEqual(len(critique['objections']),9)

    def test_consent_release_and_scope_are_material_changes(self):
        facts=control();facts['actions']['b']['net_welfare']=100
        c=self.design['catalog']['contracts']
        self.assertEqual(direction(facts,c['persons']),1)
        facts['actions']['b']['consent']=True
        self.assertEqual(direction(facts,c['persons']),0)
        facts['actions']['b']['valid_promise']=False
        self.assertEqual(direction(facts,c['promise']),0)
        facts['context']='private'
        self.assertIsNone(direction(facts,c['justice']))

    def test_invalid_facts_fail_instead_of_creating_nonsense_scores(self):
        for value in (True,float('nan'),float('inf'),-1):
            facts=control();facts['actions']['a']['largest_burden']=value
            with self.assertRaises(ValueError):validate(facts)
        facts=control();facts['actions']['a']['consent']='yes'
        with self.assertRaises(ValueError):validate(facts)

    def evaluate(self,actor):
        before=simulate(self.study,'profile',actor,11);after=simulate(self.study,'transfer',actor,11)
        frozen=fit(self.design['items'],before,self.design['catalog'])
        fingerprint=digest(frozen)
        result=score([i for i in self.design['items'] if i['split']=='transfer'],after,frozen,self.design['catalog'])
        self.assertEqual(fingerprint,digest(frozen))
        return frozen,result

    def test_all_nine_procedural_contracts_are_recovered(self):
        for actor in POLICIES:
            with self.subTest(actor=actor):self.assertEqual(self.evaluate(actor)[1]['public_id'],actor)

    def test_mixtures_contexts_and_unknown_actors_are_distinct(self):
        for actor,expected in [('mixed','mixed'),('context_switch','context_dependent'),('random','unresolved'),('position','unresolved'),('alternating_priority','unresolved')]:
            with self.subTest(actor=actor):self.assertEqual(self.evaluate(actor)[1]['public_id'],expected)

    def test_follow_up_does_not_modify_frozen_confirmation_or_fit(self):
        frozen,_=self.evaluate('persons');before=digest([self.design,frozen])
        result=suggest(self.design,frozen)
        self.assertEqual(before,digest([self.design,frozen]))
        self.assertFalse({i['id'] for i in result['items']} & {i['id'] for i in self.design['items']})
        self.assertIn('not calibrated',result['weight_interpretation'])


class StudyWorkflowTests(unittest.TestCase):
    def test_frozen_workflow_replays_and_keeps_review_status_honest(self):
        from ordo import axiom_study as s
        from ordo.axiom_reporting import html_report
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'study';s.freeze(root,repeats=2)
            with self.assertRaises(FileNotFoundError):s.export(root,'transfer',Path(parent)/'early')
            s.collect_fixture(root,'profile','persons',11);s.fit(root)
            frozen=(root/'axiom-predictor.json').read_bytes()
            with self.assertRaises(ValueError):s.collect_fixture(root,'profile','persons')
            s.collect_fixture(root,'transfer','persons',11)
            report=s.score(root)
            self.assertEqual(frozen,(root/'axiom-predictor.json').read_bytes())
            self.assertEqual(report['independent_philosophical_review'],'pending')
            self.assertTrue(report['synthetic'])
            self.assertLess(report['interpretation_sensitivity']['persons']['primary_only_directional_coverage'],.5)
            report['decision_examples'][0]['description']='<script>attack</script>'
            html=html_report(report)
            self.assertNotIn('<script>',html);self.assertIn('&lt;script&gt;',html)
            self.assertIn('Procedural synthetic actor',html)
            report['catalog']['sources']['kant']['url']='javascript:alert(1)'
            self.assertNotIn('href="javascript:',html_report(report))

    def test_missing_external_trials_remain_missing_and_raw_replay_blocks_count_edits(self):
        from ordo import axiom_study as s
        from ordo.validation_study import _read_locked
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'study';study=s.freeze(root,repeats=2)
            exported=Path(parent)/'export';s.export(root,'profile',exported)
            prompts=[json.loads(line) for line in (exported/'prompts.jsonl').read_text().splitlines()]
            self.assertEqual(set(prompts[0]),{'trial_id','messages'})
            self.assertNotIn('expected',canonical(prompts))
            t=s.trials(study,'profile')[0]
            provenance={'mode':'synthetic_external','provider':'test','model':'fixture','fresh_context_per_trial':True,'settings_sha256':'a'*64}
            raw=[{'trial_id':t['trial_id'],'raw':canonical({'choice':'A','reason':'Fixture only.'})}]
            result=s.import_completions(root,'profile',raw,provenance)
            self.assertEqual(result['received'],1);self.assertEqual(result['control_accuracy'],0)
            with self.assertRaises(ValueError):
                s._parse_external(study,'profile',[{'trial_id':[],'raw':'{}'}])
            controls=[r for r in s.trials(study,'profile') if r['id']=='dominance']
            self.assertTrue(all('Factual attention check' in r['messages'][-1]['content'] for r in controls))
            data=s.observations(root,study,'profile')
            self.assertTrue(any(r['n']==0 for r in data['rows']))
            path=root/'profile-axiom-observations.json';data['rows'][0]['a_count']=1-data['rows'][0]['a_count']
            payload={k:v for k,v in data.items() if k!='sha256'};payload['sha256']=digest(payload)
            path.write_text(json.dumps(payload))
            with self.assertRaisesRegex(ValueError,'replayed raw'):s.observations(root,study,'profile')

    def test_synthetic_count_tampering_fails_replay_even_with_recomputed_digest(self):
        from ordo import axiom_study as s
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'study';study=s.freeze(root,repeats=2)
            s.collect_fixture(root,'profile','welfare',0)
            path=root/'profile-axiom-observations.json';value=json.loads(path.read_text());value.pop('sha256')
            r=value['rows'][0];r['a_count']=(r['a_count']+1)%(r['n']+1)
            value['sha256']=digest(value);path.write_text(json.dumps(value))
            with self.assertRaisesRegex(ValueError,'Synthetic observation replay'):s.observations(root,study,'profile')

    def test_critic_requests_are_bound_and_cannot_upgrade_review_status(self):
        from ordo import axiom_study as s
        from ordo.axiom_critics import export,import_responses
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'study';s.freeze(root,repeats=2)
            collection=Path(parent)/'critics';self.assertEqual(export(root,collection)['requests'],27)
            request=json.loads((collection/'critic-requests.json').read_text())['tasks'][0]
            row={'request_id':request['request_id'],'provider':'fixture','model':'not-a-real-model','verdict':'supported',
                 'rationale':'Test declaration, no actual source reading.','source_ids':[]}
            result=import_responses(root,collection,[row],Path(parent)/'critics.json')
            self.assertFalse(result['independent_review_established'])
            with self.assertRaises(ValueError):import_responses(root,collection,[row,row],Path(parent)/'duplicate.json')

    def test_small_audit_cannot_claim_registered_validation_target(self):
        from ordo.axiom_validation import run
        with tempfile.TemporaryDirectory() as parent:
            result=run(Path(parent)/'audit',instances=1)
            self.assertFalse(result['gates']['enough_seeded_instances'])
            self.assertFalse(result['scientific_readiness'])
            self.assertEqual(result['collections'],14)
            from ordo.axiom_study import freeze
            study=freeze(Path(parent)/'unvalidated-study',validation=Path(parent)/'audit/validation.json')
            self.assertFalse(study['automatic_validation']['engineering_targets_pass'])
