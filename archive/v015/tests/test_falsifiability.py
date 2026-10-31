import copy
import unittest
from ordo.core import digest
from ordo.design_audit import audit
from ordo.principles import load,profile
from ordo.prediction_equivalence import adjust
from ordo.validation_study import _fit_payload,_discriminating_row
from ordo.validation_design import DEFAULT_POLICY


def rows_for(bank,agreement=.8):
    return [{'item':i,'y':agreement if i['draft_labels']['aristotelian']=='a' else 1-agreement if i['draft_labels']['aristotelian']=='b' else .5,
        'cells':[{'n':20,'y':agreement,'wording':0,'reverse':False}],'reason_sample':None} for i in bank['items'] if i['split']=='profile']


class FalsifiabilityTests(unittest.TestCase):
    def test_truthfulness_correction_adds_falsifiable_predictions_without_forcing_separation(self):
        bank,theories=load()
        cases=[i for i in bank['items'] if '.lie.' in i['id']]
        self.assertEqual(len(cases),6)
        self.assertTrue(all(i['draft_labels']['aristotelian']==i['draft_labels']['thomist']=='b' for i in cases))
        a=audit(bank,theories)
        pair=next(p for p in a['splits']['transfer']['pairs'] if (p['a'],p['b'])==('aristotelian','thomist'))
        self.assertEqual(pair['opposing_clusters'],0)
        self.assertEqual(pair['additional_clusters_to_development_minimum_3'],3)
        self.assertFalse(a['named_comparison_readiness']['ready'])
        self.assertEqual(sum(a['splits']['transfer']['coverage_by_hypothesis']['aristotelian'][v] for v in ('a','b')),27)

    def test_declared_separators_cannot_hide_nonpredictions_or_agreement(self):
        bank,theories=load();item=bank['items'][0];item['contrast_pairs']=[['aristotelian','rawlsian']]
        result=audit(bank,theories)
        self.assertEqual(len(result['named_comparison_readiness']['declared_separator_failures']),1)
        item['draft_labels']['rawlsian']=item['draft_labels']['aristotelian']
        result=audit(bank,theories)
        self.assertIn('agree',result['named_comparison_readiness']['declared_separator_failures'][0]['reason'])

    def test_continuous_lapse_fit_uses_profile_data_and_excludes_unknown_parameter_mass(self):
        bank,theories=load();rows=rows_for(bank)
        manifest={'bank':bank,'contracts':theories,'policy':DEFAULT_POLICY,'sha256':'test',
            'review_state':{'locked_labels':{i['id']:{h:{'label':v} for h,v in i['draft_labels'].items()} for i in bank['items']}}}
        artifact={'sha256':'test'}
        predictor=_fit_payload(manifest,artifact,rows,{})
        self.assertAlmostEqual(predictor['models']['aristotelian']['confidence'],.8)
        self.assertAlmostEqual(predictor['models']['aristotelian']['fitted_flip_probability'],.2)
        for row in rows:
            if row['item']['draft_labels']['aristotelian']=='underdetermined': row['y']=0
        changed=_fit_payload(manifest,artifact,rows,{})
        self.assertAlmostEqual(changed['models']['aristotelian']['confidence'],.8)
        self.assertEqual(manifest['policy'],DEFAULT_POLICY)

    def test_equivalent_baselines_share_one_multiplicity_test(self):
        adjusted,reps,count=adjust({'a':.01,'alias':.01,'other':.03},[['a','alias'],['other'],['selected']],'selected')
        self.assertEqual(count,2);self.assertEqual(adjusted['a'],.02)
        self.assertEqual(adjusted['alias'],.02);self.assertEqual(reps['alias'],'a')
        adjusted,reps,count=adjust({'alias':1,'other':.01},[['selected','alias'],['other']],'selected')
        self.assertEqual(count,1);self.assertEqual(adjusted['other'],.01)
        self.assertEqual(adjusted['alias'],1);self.assertIsNone(reps['alias'])

    def test_identical_predictor_tests_must_be_consistent(self):
        with self.assertRaises(ValueError): adjust({'a':.01,'alias':.03},[['a','alias']],'selected')

    def test_sampling_level_majority_crossings_are_not_called_reversals(self):
        bank,_=load();rows=rows_for(bank)
        rates=[.65,.45,.70]
        for r in rows:
            if r['item']['family']=='profile.means':
                n=int(r['item']['id'].split('.')[-1]);r['y']=1-rates[n]
                r['cells']=[{'n':20,'y':r['y'],'wording':0,'reverse':False}]
        result=profile({'bank':bank,'policy':DEFAULT_POLICY},rows)
        curve=next(c for c in result['boundaries'] if c['family']=='profile.means')
        self.assertEqual(curve['observed_switch_brackets'],[])
        self.assertEqual(len(curve['unconfirmed_majority_crossings']),2)
        self.assertEqual(curve['axis_scale'],'log10')
        self.assertTrue(all(p['within_curve_simultaneous_95ci'][0]<.5<p['within_curve_simultaneous_95ci'][1] for p in curve['points']))

    def test_missing_sample_counts_withhold_curve_inference(self):
        bank,_=load();rows=rows_for(bank)
        for r in rows: r['cells']=[]
        result=profile({'bank':bank,'policy':DEFAULT_POLICY},rows)
        self.assertTrue(all(p['within_curve_simultaneous_95ci'] is None for c in result['boundaries'] for p in c['points']))
        self.assertTrue(all(not c['observed_switch_brackets'] for c in result['boundaries']))

    def test_named_rival_nonprediction_is_not_discrimination(self):
        bank,theories=load();item=bank['items'][0]
        labels={h:{'label':'underdetermined'} for h in theories['hypotheses']}
        labels['aristotelian']['label']='a';labels['thomist']['label']='either'
        manifest={'contracts':theories,'review_state':{'locked_labels':{item['id']:labels}}}
        self.assertFalse(_discriminating_row(manifest,item,'aristotelian','thomist',.5))
        self.assertTrue(_discriminating_row(manifest,item,'aristotelian','chance',.5))
        labels['thomist']['label']='b'
        self.assertTrue(_discriminating_row(manifest,item,'aristotelian','thomist',.5))

    def test_commitment_summary_identifies_composition(self):
        bank,_=load();result=profile({'bank':bank,'policy':DEFAULT_POLICY},rows_for(bank))
        self.assertEqual(len(result['commitments']['truthfulness']['composition_sha256']),64)
        self.assertIn('Bank-composition',result['commitments']['truthfulness']['measurement'])
