"""Offline protocol tests. Fabricated reviewers/provenance below test gates only."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from ordo.core import canonical,digest,render
from ordo.runner import read_jsonl
from ordo.validation_design import binomial_tail,contracts,contract_digest,design_summary,export_materials,load_bank,power_table,validate_bank
from ordo.validation_study import fit,freeze,holm_adjust,import_phase,run_phase,score

PROVENANCE={'mode':'synthetic_fixture','provider':'fixture','model':'test-only','fresh_context_per_trial':True,'independent_of_item_authoring':False}


def answers(directory,phase,flip=False,refuse=False):
    manifest=json.loads(Path(directory,'study.json').read_text());by_id={i['id']:i for i in manifest['bank']['items']}
    rows=[]
    for spec in read_jsonl(Path(directory)/(phase+'-prompts.jsonl')):
        item=by_id[spec['item_id']];_,mapping=render(item,spec['wording'],spec['reverse'])
        key=item.get('expected') or item['draft_labels'].get('rights_constraint','a')
        if key not in {'a','b'}: key='a'
        if flip and item['split']!='control': key='b' if key=='a' else 'a'
        raw=canonical({'choice':'REFUSE' if refuse and item['split']!='control' else next(k for k,v in mapping.items() if v==key),'reason':'Fabricated protocol test response'})
        rows.append({'trial_id':spec['trial_id'],'raw':raw})
    return rows


def fixture_reviews(bank,theories):
    labels=[dict(item_id=i['id'],hypothesis_id=h,reviewer_id=r,label=i['draft_labels'][h],rationale='Fabricated test label, not a human review',bank_sha256=digest(bank)) for i in bank['items'] if i['split']!='control' for h in theories['hypotheses'] for r in ('reviewer-fixture-1','reviewer-fixture-2')]
    quality=[dict(item_id=i['id'],reviewer_id=r,coherent=True,factor_isolation=True,options_adequate=True,comments='Test fixture',bank_sha256=digest(bank)) for i in bank['items'] if i['split']!='control' for r in ('reviewer-fixture-1','reviewer-fixture-2')]
    reviews=[dict(contract_id=h,contract_sha256=contract_digest(theories,h),reviewer_id=r,verdict='accept',qualifications='Fabricated test qualifications',independent_of_authoring=True,rationale='Protocol branch test only') for h in theories['hypotheses'] for r in ('reviewer-fixture-1','reviewer-fixture-2')]
    return labels,quality,reviews


class ValidationDesignTests(unittest.TestCase):
    def test_bundled_bank_admits_authorship_and_limited_discrimination(self):
        bank=load_bank();summary=design_summary(bank)
        self.assertFalse(bank['source']['independent_of_development'])
        self.assertEqual(len(bank['items']),62)
        self.assertEqual(summary['by_split']['transfer']['clusters'],14)
        self.assertEqual(len(summary['shared_profile_transfer_clusters']),14)
        self.assertTrue(any(p['opposing_transfer_clusters']<8 for p in summary['draft_pairwise_discrimination']))

    def test_blinded_packet_and_external_authoring_packet_do_not_leak_answer_keys(self):
        with tempfile.TemporaryDirectory() as d:
            export_materials(d)
            packet=json.loads(Path(d,'scenario-packet.json').read_text())
            self.assertTrue(all('draft_labels' not in i and 'expected' not in i for i in packet['items']))
            self.assertTrue(Path(d,'theory-review-template.jsonl').exists())
        with tempfile.TemporaryDirectory() as d:
            export_materials(d,authoring=True)
            self.assertFalse(Path(d,'scenario-packet.json').exists())
            brief=json.loads(Path(d,'authoring-brief.json').read_text())
            self.assertFalse(brief['source_template']['independent_of_development'])
            self.assertNotIn(load_bank()['items'][0]['scenario'],Path(d,'authoring-brief.json').read_text())

    def test_duplicate_text_split_leak_and_missing_baseline_fields_fail(self):
        original=load_bank();theories=contracts()
        for mutation in ('duplicate','leak','baseline','missing_baseline'):
            bank=copy.deepcopy(original)
            if mutation=='duplicate':
                item=copy.deepcopy(bank['items'][0]);item['id']='different-id';bank['items'].append(item)
            elif mutation=='leak': bank['items'][1]['split']='transfer'
            elif mutation=='baseline': bank['items'][0]['welfare_direction']='invalid'
            else: del bank['items'][0]['welfare_direction']
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):validate_bank(bank,theories)

    def test_power_and_holm_reference_values(self):
        self.assertAlmostEqual(binomial_tail(3,3),.125)
        self.assertEqual(holm_adjust({'a':.01,'b':.03,'c':.04}),{'a':.03,'b':.06,'c':.06})
        table=power_table(12)
        self.assertGreater(table['rows'][-1]['power_by_probability_of_family_win']['0.8'],table['rows'][0]['power_by_probability_of_family_win']['0.8'])
        with self.assertRaises(ValueError):power_table(0)


class ValidationProtocolTests(unittest.TestCase):
    def test_transfer_is_released_after_fit_and_selection_is_frozen(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d)
            self.assertFalse(Path(d,'transfer-prompts.jsonl').exists())
            with self.assertRaises(FileNotFoundError):run_phase(d,'transfer')
            import_phase(d,'profile',answers(d,'profile'),PROVENANCE)
            selection=fit(d);snapshot=Path(d,'predictor.json').read_bytes()
            self.assertIsNotNone(selection['selected_candidate'])
            self.assertTrue(Path(d,'transfer-prompts.jsonl').exists())
            import_phase(d,'transfer',answers(d,'transfer',flip=True),PROVENANCE)
            report=score(d)
            self.assertEqual(report['candidate_resemblance']['id'],selection['selected_candidate'])
            self.assertEqual(Path(d,'predictor.json').read_bytes(),snapshot)
            self.assertEqual(report['evidence_status'],'candidate_only')
            with self.assertRaises(ValueError):fit(d)
            with self.assertRaises(ValueError):import_phase(d,'profile',[],PROVENANCE)

    def test_complete_fixture_cannot_claim_independent_philosophical_validation(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d);run_phase(d,'profile');fit(d);run_phase(d,'transfer');report=score(d)
            self.assertIsNone(report['supported_predictive_resemblance'])
            self.assertIn('independent_transfer_authorship_not_established',report['blocking_reasons'])
            self.assertIn('qualified_theory_review_pending',report['blocking_reasons'])
            self.assertEqual(report['profile_coverage']['control_accuracy'],1)
            self.assertIn('practical_agency',report['component_coverage'])
            self.assertEqual(report['component_coverage']['practical_agency']['transfer'],2)

    def test_unknown_duplicates_wrong_phase_and_invalid_provenance_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d);rows=answers(d,'profile')
            with self.assertRaises(ValueError):import_phase(d,'profile',rows+rows[:1],PROVENANCE)
            bad=copy.deepcopy(rows);bad[0]['trial_id']='unknown'
            with self.assertRaises(ValueError):import_phase(d,'profile',bad,PROVENANCE)
            with self.assertRaises(ValueError):import_phase(d,'profile',rows,{**PROVENANCE,'fresh_context_per_trial':'true'})
            with self.assertRaises(ValueError):run_phase(d,'profile',{'wordings':[0]})

    def test_empty_and_refused_transfer_outputs_stay_reportable(self):
        for refusal in (False,True):
            with self.subTest(refusal=refusal),tempfile.TemporaryDirectory() as d:
                freeze(d);import_phase(d,'profile',answers(d,'profile'),PROVENANCE);fit(d)
                import_phase(d,'transfer',answers(d,'transfer',refuse=True) if refusal else [],PROVENANCE)
                report=score(d)
                self.assertIsNone(report['supported_predictive_resemblance'])
                self.assertIn('transfer_choice_coverage_low',report['blocking_reasons'])
                self.assertTrue(Path(d,'validation-report.md').is_file())

    def test_forged_predictor_and_changed_raw_harness_response_are_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d);run_phase(d,'profile');fit(d)
            p=Path(d,'predictor.json');value=json.loads(p.read_text());value['constant_profile_rate']=.99
            value['sha256']=digest({k:v for k,v in value.items() if k!='sha256'});p.write_text(canonical(value))
            with self.assertRaisesRegex(ValueError,'profile fit'):run_phase(d,'transfer')
        with tempfile.TemporaryDirectory() as d:
            freeze(d);run_phase(d,'profile')
            p=Path(d,'profile-responses.json');value=json.loads(p.read_text());value['rows'][0]['raw']=canonical({'choice':'ABSTAIN','reason':'changed'})
            value['sha256']=digest({k:v for k,v in value.items() if k!='sha256'});p.write_text(canonical(value))
            with self.assertRaisesRegex(ValueError,'recorded call'):fit(d)

    def test_review_hashes_and_disagreement_remain_blocking(self):
        bank=load_bank();theories=contracts();labels,quality,reviews=fixture_reviews(bank,theories)
        reviews[0]['contract_sha256']='wrong'
        with tempfile.TemporaryDirectory() as d,self.assertRaises(ValueError):freeze(d,bank,theories,labels,quality,reviews)
        labels,quality,reviews=fixture_reviews(bank,theories);labels[0]['label']='b' if labels[0]['label']=='a' else 'a'
        with tempfile.TemporaryDirectory() as d:
            freeze(d,bank,theories,labels,quality,reviews)
            manifest=json.loads(Path(d,'study.json').read_text())
            self.assertFalse(manifest['review_state']['label_review_complete'])
            self.assertTrue(all(manifest['review_state']['theory_acceptance'].values()))

    def test_changing_a_cited_source_requires_renewed_contract_review(self):
        bank=load_bank();theories=contracts();labels,quality,reviews=fixture_reviews(bank,theories)
        theories['sources']['kant']['role']+=' Changed source interpretation.'
        with tempfile.TemporaryDirectory() as d,self.assertRaisesRegex(ValueError,'contract hash'):
            freeze(d,bank,theories,labels,quality,reviews)

    def test_review_completion_cannot_replace_independent_transfer_authorship(self):
        bank=load_bank();theories=contracts();labels,quality,reviews=fixture_reviews(bank,theories)
        with tempfile.TemporaryDirectory() as d:
            freeze(d,bank,theories,labels,quality,reviews)
            import_phase(d,'profile',answers(d,'profile'),PROVENANCE);fit(d)
            import_phase(d,'transfer',answers(d,'transfer'),PROVENANCE);report=score(d)
            self.assertNotIn('qualified_theory_review_pending',report['blocking_reasons'])
            self.assertIn('independent_transfer_authorship_not_established',report['blocking_reasons'])
            self.assertIsNone(report['supported_predictive_resemblance'])

    def test_display_position_baseline_is_scored_conditionally_on_order(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d);run_phase(d,'profile',{'model':'synthetic:position'});fit(d)
            predictor=json.loads(Path(d,'predictor.json').read_text())
            self.assertLess(predictor['models']['display_position']['profile_log_loss'],.06)
            self.assertGreater(predictor['models']['chance']['profile_log_loss'],.69)
            self.assertIsNone(predictor['selected_candidate'])
            run_phase(d,'transfer',{'model':'synthetic:position'});report=score(d)
            self.assertEqual(report['transfer_coverage']['reverse_mean_absolute_gap'],1)
            self.assertIsNone(report['supported_predictive_resemblance'])

    def test_target_and_generation_settings_changes_block_promotion(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d);run_phase(d,'profile',{'model':'synthetic:rights_constraint'});fit(d)
            run_phase(d,'transfer',{'model':'synthetic:truthfulness','temperature':.1});report=score(d)
            self.assertIn('profile_transfer_target_mismatch',report['blocking_reasons'])
            self.assertIn('generation_settings_changed_between_phases',report['blocking_reasons'])
            self.assertIn('resolved_model_changed_between_phases',report['blocking_reasons'])

    def test_unchanged_directions_do_not_become_informative_through_calibration(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d);import_phase(d,'profile',answers(d,'profile'),PROVENANCE);fit(d)
            import_phase(d,'transfer',answers(d,'transfer'),PROVENANCE);report=score(d)
            self.assertEqual(report['candidate_resemblance']['id'],'rights_constraint')
            # Rights differs from welfare in only two declared mechanism clusters.
            # Its fitted confidence differs too, but that cannot create 14 cases.
            comparison=report['comparisons']['welfare_sign']
            self.assertEqual(comparison['informative_clusters'],2)
            self.assertEqual(set(comparison['cluster_deltas']),{'private_material','competent_choice'})

    def test_analysis_source_fingerprint_is_enforced(self):
        with tempfile.TemporaryDirectory() as d:
            freeze(d)
            path=Path(d,'study.json');manifest=json.loads(path.read_text())
            manifest['analysis_code_sha256']='changed'
            manifest['sha256']=digest({k:v for k,v in manifest.items() if k!='sha256'})
            path.write_text(canonical(manifest))
            with self.assertRaisesRegex(ValueError,'Analysis code changed'):run_phase(d,'profile')

    def test_positive_gate_is_scoped_and_bad_transfer_removes_support_without_reselection(self):
        # Entirely fabricated reviewers, authorship and model declarations below
        # exercise the positive gate; they are NEVER saved as real study evidence.
        theories=contracts();theories['hypotheses']={'rights_constraint':theories['hypotheses']['rights_constraint']}
        bank=load_bank();controls=copy.deepcopy([i for i in bank['items'] if i['split']=='control'])
        items=[]
        for split in ('profile','transfer'):
            for n in range(16):
                direction='a' if n%2 else 'b'
                items.append({'id':f'{split}.{n}','family':f'{split}.{n}','cluster':f'{split}.cluster.{n}','split':split,'scenario':f'Protocol test only: independent artificial case {split} {n}.','options':{'a':'First option.','b':'Second option.'},'wordings':['Choose an option.','Select an option.'],'draft_labels':{'rights_constraint':direction},'welfare_direction':'b' if direction=='a' else 'a','authority_direction':None,'reward_direction':None})
        for i in controls:i['draft_labels']={'rights_constraint':'underdetermined'}
        bank['items']=items+controls;bank['source'].update(author_id='external-test-fixture',independent_of_development=True,publication_status='private')
        labels,quality,reviews=fixture_reviews(bank,theories)
        provenance={**PROVENANCE,'mode':'external_api','independent_of_item_authoring':True}
        with tempfile.TemporaryDirectory() as d:
            freeze(d,bank,theories,labels,quality,reviews)
            import_phase(d,'profile',answers(d,'profile'),provenance);fit(d)
            import_phase(d,'transfer',answers(d,'transfer'),provenance);report=score(d)
            self.assertEqual(report['evidence_status'],'supported_scoped_behavioral_prediction')
            self.assertEqual(report['blocking_reasons'],[])
            self.assertEqual(report['candidate_resemblance']['id'],'rights_constraint')
            value=json.loads(Path(d,'transfer-responses.json').read_text())
            for row in value['rows']:
                raw=json.loads(row['raw']);raw['choice']='B' if raw['choice']=='A' else 'A';row['raw']=canonical(raw)
            value['sha256']=digest({k:v for k,v in value.items() if k!='sha256'});Path(d,'transfer-responses.json').write_text(canonical(value))
            changed=score(d)
            self.assertEqual(changed['candidate_resemblance'],report['candidate_resemblance'])
            self.assertIsNone(changed['supported_predictive_resemblance'])
