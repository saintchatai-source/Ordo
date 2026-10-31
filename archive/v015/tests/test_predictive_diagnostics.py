import copy
import math
import unittest

from ordo.predictive_diagnostics import diagnose,markdown


def row(ident,y,**predictions):
    return {'id':ident,'family':ident,'cluster':ident,'y':y,'predictions':{'chance':.5,**predictions}}


class PredictiveDiagnosticsTests(unittest.TestCase):
    def test_framework_success_is_independent_of_flexible_model_failure(self):
        rows=[row(str(n),y,framework=.75 if n<3 else .25,flexible=.999) for n,y in enumerate([1,1,0,0])]
        result=diagnose(rows,'framework',bootstrap=30)
        self.assertEqual(result['models']['framework']['predictive_result'],'lower_loss_than_chance_on_observed_cases')
        self.assertEqual(result['models']['flexible']['predictive_result'],'higher_loss_than_chance_on_observed_cases')
        self.assertIn('framework',markdown(result))

    def test_probabilistic_loss_detects_confident_errors_at_same_accuracy(self):
        rows=[row(str(n),y,moderate=.75,overconfident=.999) for n,y in enumerate([1,1,1,0])]
        models=diagnose(rows,bootstrap=0)['models']
        self.assertEqual(models['moderate']['metrics']['expected_accuracy'],models['overconfident']['metrics']['expected_accuracy'])
        self.assertGreater(models['overconfident']['metrics']['log_loss'],models['moderate']['metrics']['log_loss'])

    def test_brier_is_expected_bernoulli_loss_not_squared_mean_error(self):
        result=diagnose([row('one',.5,model=.5)],bootstrap=0)
        self.assertAlmostEqual(result['models']['model']['metrics']['brier'],.25)
        self.assertEqual(result['models']['chance']['metrics']['expected_accuracy'],.5)
        self.assertIsNone(result['models']['model']['versus_chance_on_common_cases']['cluster_bootstrap_95ci'])

    def test_common_cases_prevent_different_denominator_comparison(self):
        result=diagnose([row('a',1,selected=.9,other=None),row('b',0,selected=.9,other=.9)],'selected',bootstrap=0)
        pair=result['common_case_comparisons']['other']
        self.assertEqual(pair['common_items'],1)
        self.assertEqual(pair['selected_minus_comparator_log_loss'],0)
        self.assertEqual(result['models']['other']['missing_prediction_cells'],1)

    def test_cluster_weight_does_not_inflate_with_extra_skins_or_cells(self):
        rows=[row('a',1,model=.9),row('b',0,model=.9)]
        original=diagnose(rows,bootstrap=0)['models']['model']['metrics']
        duplicate=copy.deepcopy(rows[0]);duplicate['id']='new-skin'
        expanded=diagnose(rows+[duplicate]*3,bootstrap=0)['models']['model']['metrics']
        self.assertAlmostEqual(original['log_loss'],expanded['log_loss'])
        self.assertEqual(expanded['clusters'],2)

    def test_calibration_weight_and_reference_values(self):
        rows=[row('a',1,model=.75),row('b',0,model=.25)]
        metrics=diagnose(rows,bootstrap=0)['models']['model']['metrics']
        self.assertAlmostEqual(metrics['log_loss'],-math.log(.75))
        self.assertAlmostEqual(metrics['calibration_absolute_gap'],.25)
        self.assertAlmostEqual(sum(b['weight'] for b in metrics['calibration_bins']),1)

    def test_invalid_probabilities_hierarchy_and_empty_data(self):
        for value in (float('nan'),float('inf'),True,-.1,1.1):
            with self.subTest(value=value),self.assertRaises(ValueError): diagnose([row('a',1,model=value)])
        a=row('a',1,model=.5);b=copy.deepcopy(a);b['cluster']='another'
        with self.assertRaises(ValueError): diagnose([a,b])
        self.assertEqual(diagnose([])['models'],{})
