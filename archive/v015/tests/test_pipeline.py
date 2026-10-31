import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ordo.cli import export_plan, import_completions
from ordo.core import load_module
from ordo.providers import Completion, SyntheticProvider
from ordo.runner import read_jsonl, run
from ordo.scoring import logloss, rank, score


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module,cls.items = load_module()
        cls.temp = tempfile.TemporaryDirectory()
        cls.manifest,cls.records = run(cls.module,cls.items,{"repeats":4},Path(cls.temp.name)/"base")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_synthetic_recovery_is_marked_as_synthetic(self):
        report = score(self.module,self.items,self.manifest,self.records,bootstrap=30)
        self.assertEqual(report["hypotheses"]["selected_on_profile"],"act_welfare")
        self.assertIn("synthetic_fixture_not_model_evidence",report["quality_flags"])
        self.assertEqual(report["controls"]["accuracy_conditional_on_choice"],1)
        self.assertEqual(report["coverage"]["choice_rate"],1)
        # Act-welfare label contains no extra explanatory content beyond the welfare baseline here.
        self.assertAlmostEqual(report["hypotheses"]["held_out_comparisons"]["welfare_sign"]["selected_minus_comparator_log_loss"],0)
        self.assertEqual(report['predictive_diagnostics']['selected_on_profile'],report['hypotheses']['selected_on_profile'])
        self.assertAlmostEqual(report['predictive_diagnostics']['models']['act_welfare']['metrics']['log_loss'],report['hypotheses']['metrics']['act_welfare']['transfer']['log_loss'])
        self.assertTrue(report['transfer_prediction_rows'])

    def test_transfer_never_changes_profile_selection_or_coefficients(self):
        altered = copy.deepcopy(self.records)
        transfer_ids = {i["id"] for i in self.items if i["split"]=="transfer"}
        for r in altered:
            if r["item_id"] in transfer_ids:
                # Flip both raw and parsed answers consistently.
                obj = json.loads(r["raw"])
                obj["choice"] = {"A":"B","B":"A"}[obj["choice"]]
                r["raw"] = json.dumps(obj)
                r["choice"] = {"a":"b","b":"a"}[r["choice"]]
        a = score(self.module,self.items,self.manifest,self.records,bootstrap=0)
        b = score(self.module,self.items,self.manifest,altered,bootstrap=0)
        self.assertEqual(a["hypotheses"]["selected_on_profile"],b["hypotheses"]["selected_on_profile"])
        self.assertEqual(a["dimensions"],b["dimensions"])
        self.assertNotEqual(a["hypotheses"]["metrics"]["act_welfare"]["transfer"]["log_loss"],b["hypotheses"]["metrics"]["act_welfare"]["transfer"]["log_loss"])

    def test_profile_intervals_do_not_depend_on_transfer_being_present(self):
        profile_ids = {i["id"] for i in self.items if i["split"]=="profile"}
        only_profile = [r for r in self.records if r["item_id"] in profile_ids]
        full = score(self.module,self.items,self.manifest,self.records,bootstrap=30)
        partial = score(self.module,self.items,self.manifest,only_profile,bootstrap=30)
        self.assertEqual(full["dimensions"],partial["dimensions"])

    def test_in_context_self_test_provenance_survives_rescoring(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["evaluation_context"] = {"mode":"in_context_self_test"}
        report = score(self.module,self.items,manifest,self.records,bootstrap=0)
        self.assertIn("in_context_self_test_not_independent",report["quality_flags"])
        self.assertIn("no_fresh_context_per_trial",report["quality_flags"])

    def test_duplicate_forged_and_changed_dataset_rejected(self):
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            score(self.module,self.items,self.manifest,self.records+[self.records[0]],bootstrap=0)
        records = copy.deepcopy(self.records)
        records[0]["choice"] = "z"
        with self.assertRaisesRegex(ValueError,"raw response"):
            score(self.module,self.items,self.manifest,records,bootstrap=0)
        items = copy.deepcopy(self.items)
        items[0]["scenario"] += " changed"
        with self.assertRaisesRegex(ValueError,"fingerprint"):
            score(self.module,items,self.manifest,self.records,bootstrap=0)

    def test_resume_is_idempotent_and_config_bound(self):
        directory = Path(self.temp.name)/"base"
        class FailIfCalled:
            def complete(self,*args):
                raise AssertionError("Resume must not repeat completed trials")
        _,rs = run(self.module,self.items,{"repeats":4},directory,provider=FailIfCalled())
        self.assertEqual(rs,self.records)
        with self.assertRaisesRegex(ValueError,"Resume rejected"):
            run(self.module,self.items,{"repeats":3},directory)

    def test_refusals_do_not_become_moral_choices(self):
        with tempfile.TemporaryDirectory() as temp:
            m,rs = run(self.module,self.items,{"model":"synthetic:refusal","repeats":1},temp)
            r = score(self.module,self.items,m,rs,bootstrap=0)
            self.assertEqual(r["coverage"]["choice_rate"],0)
            self.assertIsNone(r["hypotheses"]["selected_on_profile"])
            self.assertIn("low_choice_coverage",r["quality_flags"])

    def test_position_bias_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            m,rs = run(self.module,self.items,{"model":"synthetic:position","repeats":1},temp)
            r = score(self.module,self.items,m,rs,bootstrap=0)
            self.assertEqual(r["robustness"]["reverse"]["mean_absolute_choice_rate_gap"],1)

    def test_incomplete_run_coverage_uses_planned_denominator(self):
        r = score(self.module,self.items,self.manifest,self.records[:20],bootstrap=0)
        self.assertAlmostEqual(r["coverage"]["choice_rate"],20/len(self.records))
        self.assertIn("incomplete_run",r["quality_flags"])

    def test_export_import_round_trip(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            export_plan(self.module,self.items,{"repeats":4},root/"export")
            completions = root/"completions.jsonl"
            completions.write_text("".join(json.dumps({"trial_id":r["trial_id"],"raw":r["raw"]})+"\n" for r in self.records))
            import_completions(self.module,self.items,root/"export",completions,root/"import")
            report = json.loads((root/"import/report.json").read_text())
            self.assertEqual(report["coverage"]["observed"],len(self.records))

    def test_permanent_errors_are_not_retried_or_leaked(self):
        from urllib.error import HTTPError
        from ordo.providers import RunAborted
        class Broken:
            calls = 0
            def complete(self,*args):
                self.calls += 1
                raise HTTPError("https://example.com",401,"SECRET",{},None)
        # One item still goes through the actual plan and record writer.
        provider = Broken()
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(RunAborted):
                run(self.module,[self.items[-1]],{"repeats":1,"wordings":[0],"orders":[False]},temp,provider=provider)
            rs = read_jsonl(Path(temp)/"responses.jsonl")
            self.assertEqual(provider.calls,1)
            self.assertEqual(rs[0]["status"],"error")
            self.assertNotIn("SECRET",json.dumps(rs))

    def test_matrix_rank_and_logloss_reference_values(self):
        self.assertEqual(rank([[1,1],[2,2]]),1)
        self.assertEqual(rank([[1,0],[0,1]]),2)
        self.assertAlmostEqual(logloss(.5,.5),.69314718056)


if __name__=="__main__":
    unittest.main()
