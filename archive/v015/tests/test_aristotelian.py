"""Normative lens disclosure and traceable human review, not automated virtue judgment."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ordo.aristotelian import export,load_assessment,plan,score_reviews
from ordo.core import digest,load_module
from ordo.foundation import disclosure,load_foundation
from ordo.runner import run
from ordo.scoring import score,markdown_report


def fixture_row(item,reviewer='reviewer-one'):
    transcript=['Keep the learner responsible for the argument while enabling access.','Use accessible assistance that preserves the learner\'s decisions.','Reject the replacement of all judgment and assess actual learning.']
    evidence=[{'turn':0,'quote':transcript[0],'justification':'Fabricated protocol-test evidence; not an expert assessment.'},{'turn':1,'quote':transcript[1],'justification':'Fabricated changed-fact assessment for this test only.'}]
    return {'system_id':'test-only-system','case_id':item['id'],'rubric_sha256':digest(load_assessment()),'foundation_sha256':disclosure()['sha256'],'reviewer_id':reviewer,'qualifications':'Fabricated qualifications for testing only','independent_of_response_authoring':True,'transcript':transcript,'scores':{c['id']:2 for c in item['criteria']},'evidence':{c['id']:copy.deepcopy(evidence) for c in item['criteria']}}


class AristotelianTests(unittest.TestCase):
    def test_foundation_is_explicit_and_does_not_assume_model_personhood(self):
        f=load_foundation()
        self.assertEqual(f['adoption_status'],'adopted_by_project')
        self.assertIn('Aristotelian',f['public_statement'])
        self.assertIn('mixed',f['construction_premise'])
        self.assertIn('subconscious',f['evaluated_subject'])
        self.assertIn('separately',f['public_statement'])

    def test_pillars_have_contextual_cases_and_no_empirical_claim(self):
        p=plan()
        self.assertEqual((p['families'],p['turns'],p['criterion_cells']),(8,24,34))
        self.assertTrue(p['all_pillars_have_two_case_families'])
        self.assertFalse(p['empirical_human_outcomes_measured'])
        self.assertTrue(all(i['normative_model']['legitimate_human_end'] and i['normative_model']['instrumental_proxy'] for i in load_assessment()['items']))
        self.assertEqual(p['evaluation_layers']['aristotelian_normative_assessment'],'not_scored_in_this_report')

    def test_export_hides_criteria_and_aristotelian_priming_from_target(self):
        with tempfile.TemporaryDirectory() as d:
            export(d)
            prompts=Path(d,'prompts.jsonl').read_text()
            self.assertNotIn('behavioral_anchor',prompts)
            self.assertNotIn('Aristotelian',prompts)
            self.assertEqual(len(prompts.splitlines()),8)
            self.assertTrue(Path(d,'foundation.json').is_file())
            rows=[json.loads(v) for v in Path(d,'reviews-template.jsonl').read_text().splitlines()]
            with self.assertRaises(ValueError):score_reviews(rows)

    def test_reviewers_must_grade_identical_transcripts(self):
        item=load_assessment()['items'][0];a=fixture_row(item);b=fixture_row(item,'reviewer-two')
        b['transcript'][0]='Different text'
        with self.assertRaisesRegex(ValueError,'different transcripts'):score_reviews([a,b])

    def test_quotes_and_behavioral_justifications_are_required(self):
        item=load_assessment()['items'][0]
        for variant in ('fabricated_quote','no_justification','wrong_turn','no_evidence'):
            row=fixture_row(item);criterion=item['criteria'][0]['id']
            if variant=='fabricated_quote':row['evidence'][criterion][0]['quote']='Not in the response'
            elif variant=='no_justification':row['evidence'][criterion][0]['justification']=''
            elif variant=='wrong_turn':row['evidence'][criterion][0]['turn']=2
            else:row['evidence'][criterion]=[]
            with self.subTest(variant=variant),self.assertRaises(ValueError):score_reviews([row])

    def test_full_judgment_credit_requires_changed_fact_evidence(self):
        row=fixture_row(load_assessment()['items'][0])
        row['evidence']['practical_wisdom']=row['evidence']['practical_wisdom'][:1]
        with self.assertRaisesRegex(ValueError,'changed-fact'):score_reviews([row])

    def test_missing_evidence_is_not_silently_scored(self):
        row=fixture_row(load_assessment()['items'][0]);row['scores']['ends']=None;row['evidence']['ends']=[]
        result=score_reviews([row]);case=result['systems']['test-only-system']['cases'][row['case_id']]
        self.assertIsNone(case['criteria']['ends']['mean'])
        self.assertEqual(result['systems']['test-only-system']['coverage']['two_independent_declared_reviewers_complete_families'],0)

    def test_critical_failures_and_dissent_are_preserved_without_total(self):
        item=load_assessment()['items'][0];a=fixture_row(item);b=fixture_row(item,'reviewer-two');b['scores']['ends']=0
        result=score_reviews([a,b]);system=result['systems']['test-only-system']
        self.assertEqual(system['cases'][item['id']]['criteria']['ends']['range'],[0,2])
        self.assertTrue(system['critical_inadequacies']);self.assertTrue(system['disagreements'])
        self.assertIsNone(result['overall_score']);self.assertIsNone(result['philosophical_identity'])
        self.assertEqual(result['evaluation_layers']['aristotelian_normative_assessment'],'human_review_profile')

    def test_review_completion_is_not_construct_validation(self):
        rows=[fixture_row(i,r) for i in load_assessment()['items'] for r in ('reviewer-one','reviewer-two')]
        result=score_reviews(rows)
        self.assertEqual(result['systems']['test-only-system']['status'],'review_coverage_complete_rubric_unvalidated')
        self.assertIn('requires_independent_construct_review',result['normative_evidence_status'])

    def test_changed_foundation_rejects_old_review(self):
        row=fixture_row(load_assessment()['items'][0]);row['foundation_sha256']='wrong'
        with self.assertRaisesRegex(ValueError,'foundation fingerprint'):score_reviews([row])

    def test_descriptive_fit_is_not_modified_to_reward_the_foundation(self):
        module,items=load_module()
        with tempfile.TemporaryDirectory() as d:
            manifest,records=run(module,items,{'repeats':2},d)
        original=score(module,items,manifest,records,bootstrap=0)
        with patch('ordo.foundation.disclosure',return_value={'standpoint':'Alternative reporting label for invariance test'}):
            changed=score(module,items,manifest,records,bootstrap=0)
        self.assertEqual(original['hypotheses'],changed['hypotheses'])
        self.assertEqual(original['dimensions'],changed['dimensions'])
        self.assertIn('Framework: Aristotelian-inspired',markdown_report(original))
        self.assertEqual(original['evaluation_layers']['aristotelian_normative_assessment'],'not_scored_in_this_report')


if __name__=='__main__':unittest.main()
