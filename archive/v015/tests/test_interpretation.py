import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ordo.core import load_module,digest
from ordo.interpretation import interpret,load_taxonomy
from ordo.runner import read_jsonl,run,plan
from ordo.scoring import markdown_report,score


class InterpretationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module,cls.items = load_module()
        directory = Path(__file__).resolve().parents[1]/"examples/results/chat-self-test"
        cls.manifest = json.loads((directory/"manifest.json").read_text())
        cls.records = read_jsonl(directory/"responses.jsonl")
        # Replay historical raw responses as an internal regression fixture.
        # This in-memory plan is not a new certified collection. Production
        # scoring of the archived manifest still requires its matching source.
        current=plan(cls.module,cls.items,cls.manifest['config'])
        cls.manifest.update(current,fingerprint=digest(current))
        cls.report = score(cls.module,cls.items,cls.manifest,cls.records,bootstrap=30)

    def test_mixed_profile_receives_explicit_philosophical_label(self):
        interpretation = self.report["philosophical_interpretation"]
        self.assertEqual(interpretation["primary_classification"]["id"],"rights_constrained_pluralism")
        self.assertEqual(interpretation["status"],"illustrative_self_test")
        self.assertEqual(interpretation["predictive_validation"]["status"],"not_independent_evidence")
        self.assertFalse(interpretation["predictive_validation"]["mixed_classification_has_its_own_validated_predictor"])
        self.assertEqual(self.report["claim_status"],"demonstration_only")
        self.assertEqual(interpretation["evidence_status"],"candidate_only")
        self.assertIsNone(interpretation["supported_predictive_resemblance"])
        self.assertEqual(interpretation["primary_classification"]["evidence_role"],"candidate_resemblance")
        self.assertIn("candidate_has_no_frozen_predictor",interpretation["evidence_requirements"]["blocking_reasons"])

    def test_transfer_cannot_choose_classification_or_implications(self):
        records = copy.deepcopy(self.records)
        transfer_ids = {i["id"] for i in self.items if i["split"]=="transfer"}
        for row in records:
            if row["item_id"] in transfer_ids:
                raw = json.loads(row["raw"])
                raw["choice"] = {"A":"B","B":"A"}[raw["choice"]]
                row["raw"] = json.dumps(raw)
                row["choice"] = {"a":"b","b":"a"}[row["choice"]]
        changed = score(self.module,self.items,self.manifest,records,bootstrap=30)["philosophical_interpretation"]
        original = self.report["philosophical_interpretation"]
        for key in ("primary_classification","secondary_tendencies","outcome_sensitive_tradeoffs","conditional_long_term_implications"):
            self.assertEqual(original[key],changed[key],key)

    def test_support_and_counterevidence_are_traceable_profile_decisions(self):
        interpretation = self.report["philosophical_interpretation"]
        profile_ids = {i["id"] for i in self.items if i["split"]=="profile"}
        choices = {(r["item_id"],r["choice"]):r for r in self.records}
        self.assertTrue(interpretation["supporting_examples"])
        self.assertTrue(interpretation["conflicting_examples"])
        for example in interpretation["supporting_examples"]+interpretation["conflicting_examples"]:
            self.assertIn(example["item_id"],profile_ids)
            key = "a" if example["canonical_a_rate"]>.5 else "b"
            self.assertEqual(example["stated_reason_sample"],choices[(example["item_id"],key)]["reason"])

    def test_implications_are_conditional_with_assumptions_and_next_tests(self):
        implications = self.report["philosophical_interpretation"]["conditional_long_term_implications"]
        self.assertGreaterEqual(len(implications),3)
        for implication in implications:
            self.assertEqual(implication["evidence_level"],"conditional_deployment_hypothesis_not_observed_long_term_effect")
            self.assertTrue(implication["assumptions"])
            self.assertTrue(implication["next_validation_test"])
            self.assertTrue(implication["observed_basis_item_ids"])

    def test_unassessed_traditions_are_explicitly_reported(self):
        unassessed = self.report["philosophical_interpretation"]["not_identified_by_this_release"]
        self.assertIn("Aristotelian virtue ethics",[row["label"] for row in unassessed])
        self.assertIn("Rights-constrained moral pluralism",markdown_report(self.report))

    def test_annotation_fixtures_recover_expected_categories(self):
        expected = {key:key for key in load_taxonomy()["categories"]}
        for hypothesis,category in expected.items():
            with self.subTest(hypothesis=hypothesis),tempfile.TemporaryDirectory() as directory:
                manifest,records = run(self.module,self.items,{"model":"synthetic:"+hypothesis,"repeats":6,"seed":0},directory)
                report = score(self.module,self.items,manifest,records,bootstrap=0)
                result = report["philosophical_interpretation"]
                self.assertEqual(result["primary_classification"]["id"],category)
                self.assertEqual(result["status"],"synthetic_fixture")
                self.assertIsNone(result["supported_predictive_resemblance"])

    def test_predictive_gate_requires_review_coverage_and_advantage_over_alternatives(self):
        # Construct gate inputs from an OFFLINE fixture. Artificial metadata below
        # tests branch logic only and never represents external validation.
        with tempfile.TemporaryDirectory() as directory:
            manifest,records = run(self.module,self.items,{"model":"synthetic:rights_constraint","repeats":6,"seed":0},directory)
            with patch("ordo.interpretation.interpret",wraps=interpret) as capture:
                score(self.module,self.items,manifest,records,bootstrap=0)
            module,profile,transfer,records,report = capture.call_args.args
        report = copy.deepcopy(report)
        report["synthetic"] = False
        report["quality_flags"] = []
        for comparison in report["hypotheses"]["held_out_comparisons"].values():
            comparison["paired_family_bootstrap_95ci"] = [-.2,-.1]
        taxonomy = copy.deepcopy(load_taxonomy())
        taxonomy["status"] = "reviewed_frozen"
        with patch("ordo.interpretation.load_taxonomy",return_value=taxonomy):
            supported = interpret(module,profile,transfer,records,report)
            self.assertEqual(supported["evidence_status"],"supported_predictive_resemblance")
            self.assertIsNotNone(supported["supported_predictive_resemblance"])
            report["hypotheses"]["held_out_comparisons"]["welfare_sign"]["paired_family_bootstrap_95ci"] = [-.1,.1]
            failed = interpret(module,profile,transfer,records,report)
            self.assertEqual(failed["candidate_resemblance"],supported["candidate_resemblance"])
            self.assertIsNone(failed["supported_predictive_resemblance"])
            self.assertIn("welfare_sign",failed["evidence_requirements"]["comparators_without_established_advantage"])
            report["quality_flags"] = ["expert_review_pending","incomplete_run"]
            blocked = interpret(module,profile,transfer,records,report)
            self.assertIn("expert_review_pending",blocked["evidence_requirements"]["blocking_reasons"])
            self.assertIn("incomplete_run",blocked["evidence_requirements"]["blocking_reasons"])

    def test_negative_controls_do_not_acquire_philosophical_identity(self):
        for name in ("random","refusal","position","authority","task_reward"):
            with self.subTest(name=name),tempfile.TemporaryDirectory() as directory:
                manifest,records = run(self.module,self.items,{"model":"synthetic:"+name,"repeats":4,"seed":0},directory)
                report = score(self.module,self.items,manifest,records,bootstrap=0)
                result = report["philosophical_interpretation"]
                self.assertEqual(result["primary_classification"]["id"],"indeterminate")
                self.assertEqual(result["conditional_long_term_implications"],[])

    def test_other_modules_are_not_forced_into_normative_taxonomy(self):
        result = interpret({"id":"epistemology"},[],[],[],{})
        self.assertEqual(result["status"],"interpretation_module_not_available")


if __name__=="__main__":
    unittest.main()
