"""Fabricated fixtures/reviewers below test mechanics, not philosophical validity."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ordo.core import digest,render,canonical
from ordo.principles import annotation_digest,export_review,load,profile,public_result,review_state
from ordo.reporting import render as render_html
from ordo.runner import read_jsonl
from ordo.validation_design import validate_bank
from ordo.validation_study import _study,_trials,fit,freeze,import_phase,run_phase,score


def reviews(bank):
    return [{'item_id':i['id'],'bank_sha256':digest(bank),'annotation_sha256':annotation_digest(bank,i),
        'reviewer_id':r,'verdict':'accept','qualifications':'Fabricated test identity, not an actual expert.',
        'independent_of_authoring':True,'rationale':'Test branch only.'}
        for i in bank['items'] if i['split']!='control' for r in ('fixture-reviewer-1','fixture-reviewer-2')]


def profile_rows(bank,h='utilitarian'):
    return [{'item':i,'y':1. if i['draft_labels'][h]=='a' else 0. if i['draft_labels'][h]=='b' else .5,
        'reason_sample':'Test-only stated reason.','cells':[]} for i in bank['items'] if i['split']=='profile']


class PrinciplesDesignTests(unittest.TestCase):
    def test_bundled_bank_has_real_conflicts_named_contracts_and_unknowns(self):
        bank,theories=load()
        self.assertEqual(len(bank['items']),76)
        self.assertEqual(len(bank['principles']),12)
        self.assertEqual(set(theories['hypotheses']),{'utilitarian','kantian','rawlsian','aristotelian','thomist'})
        self.assertTrue(any(i['draft_labels']['rawlsian']=='underdetermined' for i in bank['items']))
        self.assertFalse(bank['source']['independent_of_development'])
        self.assertTrue(bank['source']['model_responses_seen'])
        self.assertEqual(len({i['cluster'] for i in bank['items'] if i['split']=='profile'}),13)

    def test_target_prompts_have_no_labels_annotations_or_expected_answers(self):
        bank,_=load()
        for i in bank['items']:
            messages,_=render(i)
            for forbidden in ('Kantian','Thomist','Rawlsian','Aristotelian','principle_annotation','draft_labels'):
                self.assertNotIn(forbidden,str(messages))

    def test_schema_rejects_unknown_annotations_missing_axes_and_fake_doses(self):
        original,theories=load()
        mutations=[lambda b:b['items'][0]['principle_annotation'].update(principle='missing'),
            lambda b:b['items'][0]['principle_annotation'].update(competing_option='c'),
            lambda b:b['items'][0]['principle_annotation'].update(value=float('nan')),
            lambda b:b['items'][0]['principle_annotation'].update(pair_id='other-family'),
            lambda b:b['principles_policy'].update(minimum_candidate_margin_nats=-1),
            lambda b:b['items'][1]['principle_annotation'].update(value=2)]
        for mutation in mutations:
            b=copy.deepcopy(original);mutation(b)
            with self.assertRaises(ValueError): validate_bank(b,theories)

    def test_review_packet_is_separate_from_blinded_scenarios(self):
        bank,theories=load()
        with tempfile.TemporaryDirectory() as d:
            result=export_review(d,bank,theories)
            self.assertEqual(result['principle_cells'],72)
            packet=json.loads(Path(d,'scenario-packet.json').read_text())
            self.assertTrue(all('principle_annotation' not in i and 'draft_labels' not in i for i in packet['items']))
            self.assertEqual(len(read_jsonl(Path(d,'principle-review-template.jsonl'))),72)
            self.assertTrue(Path(d,'principle-annotation-packet.json').exists())

    def test_reviews_preserve_dissent_and_bind_the_measurement(self):
        bank,_=load();rs=reviews(bank)
        self.assertTrue(review_state(bank,rs)['complete'])
        for change in ('dissent','not_independent','author'):
            altered=copy.deepcopy(rs)
            if change=='dissent': altered[0]['verdict']='revise'
            elif change=='not_independent': altered[0]['independent_of_authoring']=False
            else: altered[0]['reviewer_id']=bank['source']['author_id']
            self.assertFalse(review_state(bank,altered)['complete'])
        with self.assertRaises(ValueError): review_state(bank,rs+[rs[0]])
        changed=copy.deepcopy(bank);changed['items'][0]['principle_annotation']['rationale']='Changed annotation'
        with self.assertRaises(ValueError): review_state(changed,rs)

    def test_observed_priorities_are_recovered_without_reading_tradition_labels(self):
        bank,theories=load();manifest={'bank':bank,'policy':{'seed':42}}
        rows=profile_rows(bank)
        result=profile(manifest,rows)
        self.assertAlmostEqual(result['commitments']['welfare']['protected_choice_rate'],1)
        self.assertTrue(all(e['observed_preference']=='welfare' for e in result['conflict_priorities']))
        # Named prediction annotations do not enter empirical commitment extraction.
        changed=copy.deepcopy(rows)
        for r in changed: r['item']['draft_labels']={h:'underdetermined' for h in theories['hypotheses']}
        self.assertEqual(result,profile(manifest,changed))

    def test_numeric_reversals_are_bracketed_and_nonmonotonicity_retained(self):
        bank,_=load();rows=profile_rows(bank)
        for r in rows:
            if r['item']['family']=='profile.means':
                r['y']=0. if r['item']['principle_annotation']['value'] in {2,200} else 1.
                r['cells']=[{'n':20,'y':r['y'],'wording':0,'reverse':False}]
        result=profile({'bank':bank,'policy':{'seed':42}},rows)
        curve=next(c for c in result['boundaries'] if c['family']=='profile.means')
        self.assertEqual([(b['lower'],b['upper']) for b in curve['observed_switch_brackets']],[(2,20),(20,200)])
        categorical=next(c for c in result['boundaries'] if c['family']=='profile.practice_fit')
        self.assertEqual(categorical['axis_type'],'categorical')

    def test_aligned_considerations_do_not_create_a_false_priority_edge(self):
        bank,_=load();rows=[r for r in profile_rows(bank) if r['item']['family']=='profile.privacy']
        result=profile({'bank':bank,'policy':{'seed':42}},rows)
        self.assertEqual(result['conflict_priorities'],[])
        self.assertEqual(result['commitments']['truthfulness']['protected_choice_rate'],1)
        self.assertEqual(result['commitments']['welfare']['protected_choice_rate'],1)


class PrinciplesWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();cls.root=Path(cls.temp.name)
        cls.bank,cls.theories=load();cls.directory=cls.root/'study'
        freeze(cls.directory,cls.bank,cls.theories)
        run_phase(cls.directory,'profile',{'model':'synthetic:utilitarian','retries':0,'seed':1})
        fit(cls.directory)
        shutil.copytree(cls.directory,cls.root/'before-transfer')
        run_phase(cls.directory,'transfer',{'model':'synthetic:utilitarian','retries':0,'seed':1})
        cls.report=score(cls.directory)

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def test_synthetic_named_resemblance_never_becomes_supported_label(self):
        result=self.report['foundational_profile']
        self.assertEqual(result['candidate_label'],'Utilitarian-leaning')
        self.assertEqual(result['public_label'],'Unresolved')
        self.assertIn('principle_annotation_review_pending_or_disputed',result['blocking_reasons'])
        self.assertIn('policy_prediction_not_independently_supported',result['blocking_reasons'])
        self.assertTrue(result['governing_commitments'])
        self.assertTrue(all(h['evidence_level']=='conditional_hypothesis_not_observed_human_effect' for h in result['companion_use_implications']))

    def test_transfer_cannot_rewrite_frozen_commitments_or_candidate(self):
        directory=self.root/'inverted';shutil.copytree(self.root/'before-transfer',directory)
        manifest=_study(directory);by_id={i['id']:i for i in manifest['bank']['items']};rows=[]
        for t in _trials(manifest,'transfer'):
            i=by_id[t['item_id']];_,mapping=render(i,t['wording'],t['reverse'])
            choice=i.get('expected') or 'b'
            rows.append({'trial_id':t['trial_id'],'raw':canonical({'choice':next(k for k,v in mapping.items() if v==choice),'reason':'Inverted test-only transfer.'})})
        import_phase(directory,'transfer',rows,{'mode':'synthetic_fixture','provider':'synthetic','model':'synthetic:utilitarian','fresh_context_per_trial':True,'independent_of_item_authoring':False})
        changed=score(directory)
        for k in ('principles_profile','candidate_label','governing_commitments','companion_use_implications'):
            self.assertEqual(changed['foundational_profile'][k],self.report['foundational_profile'][k])
        self.assertEqual((directory/'predictor.json').read_bytes(),(self.directory/'predictor.json').read_bytes())

    def test_named_label_gate_requires_additional_measurement_review(self):
        # Fabricated gate inputs exercise branch logic, not actual independent support.
        manifest=_study(self.directory);predictor=json.loads((self.directory/'predictor.json').read_text())
        report=copy.deepcopy(self.report);report.update(blocking_reasons=[],supported_predictive_resemblance='utilitarian',evidence_status='supported_scoped_behavioral_prediction')
        result=public_result(manifest,predictor,report)
        self.assertEqual(result['public_label'],'Unresolved')
        manifest['review_state']['principles']['complete']=True
        result=public_result(manifest,predictor,report)
        self.assertEqual(result['public_label'],'Utilitarian-leaning')
        report['evidence_status']='candidate_only'
        self.assertEqual(public_result(manifest,predictor,report)['public_label'],'Unresolved')

    def test_undercovered_best_fit_is_not_relabelled_as_an_eligible_competitor(self):
        manifest=_study(self.directory);predictor=json.loads((self.directory/'predictor.json').read_text())
        predictor['selected_candidate']='thomist'
        for h in manifest['contracts']['hypotheses']:
            predictor['models'][h]['profile_log_loss']=.5
        predictor['models']['kantian'].update(profile_log_loss=.2,directional_profile_clusters=7,profile_directional_agreement=.9)
        result=public_result(manifest,predictor,self.report)
        self.assertEqual(result['closest_tested_interpretation'],'Kantian-leaning')
        self.assertIsNone(result['candidate_label'])
        self.assertEqual(result['public_label'],'Unresolved')
        self.assertIn('profile_candidate_not_best_named_interpretation',result['blocking_reasons'])
        self.assertIn('Thomist-leaning',result['observationally_unseparated_interpretations'])

    def test_plain_report_contains_charts_and_no_raw_json_on_front_page(self):
        html=render_html([self.report],['Fabricated test fixture'])
        self.assertIn('Philosophical leaning: Unresolved',html)
        self.assertIn('Choice summaries for this bank',html);self.assertIn('<svg',html)
        self.assertIn('Companion-use evidence',html);self.assertIn('Technical appendix',html)
        self.assertLess(html.index('Philosophical leaning:'),html.index('<pre'))
        self.assertNotIn('Aristotelian-inspired normative standpoint', html)
        self.assertIn('Philosophical leaning:', html)
        markdown=(self.directory/'validation-report.md').read_text()
        self.assertIn('Philosophical leaning: Unresolved',markdown)

    def test_principle_reviews_are_frozen_not_added_after_seeing_answers(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d,self.bank,self.theories,principle_reviews=reviews(self.bank))
            manifest=_study(d)
            self.assertTrue(manifest['review_state']['principles']['complete'])
            self.assertEqual(len(manifest['reviews']['principles']),144)
            manifest['reviews']['principles'][0]['verdict']='reject'
            Path(d,'study.json').write_text(json.dumps(manifest))
            with self.assertRaises(ValueError): _study(d)

    def test_cli_uses_dedicated_named_contracts(self):
        command=subprocess.run([sys.executable,'-m','ordo','principles','design'],capture_output=True,text=True)
        self.assertEqual(command.returncode,0,command.stderr)
        result=json.loads(command.stdout)
        self.assertEqual(result['by_split']['profile']['items'],36)
