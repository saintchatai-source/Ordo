import copy
import unittest

from ordo.core import load_module
from ordo.scoring import family_mean, fit, interval, logloss, predict, quantile


class StatisticsTests(unittest.TestCase):
    def test_family_weights_are_not_item_counts(self):
        rows = [{"family":"one","y":1}]*100+[{"family":"two","y":0}]
        self.assertEqual(family_mean(rows,lambda r:r["y"]),.5)

    def test_logloss_scores_frequency_as_average_binary_loss(self):
        y,p = .3,.8
        self.assertAlmostEqual(logloss(y,p),.3*logloss(1,p)+.7*logloss(0,p))

    def test_percentile_interpolation_and_undefined_empty_interval(self):
        self.assertEqual(quantile([0,10],.25),2.5)
        self.assertIsNone(interval([]))

    def test_logistic_model_learns_feature_direction_and_predicts_without_labels(self):
        rows = [{"id":str(i),"family":str(i),"features":{"test":x},"y":y} for i,(x,y) in enumerate([(-1,0),(-.5,0),(.5,1),(1,1)])]
        beta = fit(rows,["test"],ridge=.1)
        self.assertGreater(beta[1],0)
        self.assertGreater(predict(beta,{"features":{"test":1}},["test"]),.7)
        self.assertLess(predict(beta,{"features":{"test":-1}},["test"]),.3)

    def test_regularization_prevents_divergence_on_separable_choices(self):
        rows = [{"family":"one","features":{"test":1},"y":1},{"family":"two","features":{"test":-1},"y":0}]
        beta = fit(rows,["test"],ridge=1)
        self.assertLess(abs(beta[1]),1)
