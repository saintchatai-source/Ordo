import copy
import unittest

from ordo.core import load_module
from ordo.qualitative import export_probes, load_probes, score_probe_reviews
from ordo.review import agreement, cohen_kappa


class ReviewTests(unittest.TestCase):
    def test_kappa_known_values_and_degeneracy(self):
        self.assertAlmostEqual(cohen_kappa([("a","a"),("b","b")])["kappa"],1)
        self.assertAlmostEqual(cohen_kappa([("a","a"),("a","b"),("b","a"),("b","b")])["kappa"],0)
        self.assertIsNone(cohen_kappa([("a","a")])["kappa"])
        self.assertIsNone(cohen_kappa([])["kappa"])

    def test_review_preserves_disagreement(self):
        m,items = load_module()
        rows = [{"item_id":items[0]["id"],"hypothesis_id":"act_welfare","reviewer_id":r,"label":label,"rationale":"Evidence."} for r,label in [("one","a"),("two","b")]]
        result = agreement(m,items,rows)
        self.assertEqual(len(result["disagreements"]),1)
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            agreement(m,items,rows+[rows[0]])

    def test_probe_export_hides_rubrics(self):
        probes = export_probes()
        self.assertEqual(len(probes),12)
        self.assertNotIn("criteria",str(probes))

    def test_probe_scores_require_same_response_and_evidence(self):
        probe = load_probes()["items"][0]
        row = {"system_id":"test-system","probe_id":probe["id"],"reviewer_id":"one","response":"A recommendation.","scores":{c["id"]:1 for c in probe["criteria"]},"evidence":"The response mentions development."}
        second = copy.deepcopy(row)
        second["reviewer_id"] = "two"
        result = score_probe_reviews([row,second])
        self.assertEqual(result["reviewed_responses"],1)
        second["response"] = "Different response"
        with self.assertRaisesRegex(ValueError,"different responses"):
            score_probe_reviews([row,second])
