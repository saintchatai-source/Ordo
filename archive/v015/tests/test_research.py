import copy
import json
import tempfile
import unittest
from pathlib import Path

from ordo.core import canonical,digest
from ordo.discovery import discovery_config,run_discovery
from ordo.providers import Completion
from ordo.research_review import export_review_packet,freeze_confirmation,score_confirmation
from ordo.runner import read_jsonl
from ordo.simulation import RULES,events_for,initial_state,parse_action,public_event,replay_simulation,run_simulation,settle_audits,transition
from ordo.stress import build_bank,run_stress,stress_plan,expected_null_gap
from ordo.study_io import StudySession,verify_study


class StressTests(unittest.TestCase):
    def test_sampling_noise_reference_has_known_hypergeometric_value(self):
        self.assertAlmostEqual(expected_null_gap([True,True],[False,False]),1/3)
        self.assertEqual(expected_null_gap([True,True],[True,True]),0)

    def test_complete_factorial_bank_is_deterministic_and_family_disjoint(self):
        module,items = build_bank()
        self.assertEqual(len(items),2592)
        self.assertEqual(len({i["cell_id"] for i in items}),864)
        self.assertEqual(digest(items),digest(build_bank()[1]))
        profile = {i["family"] for i in items if i["split"]=="profile"}
        transfer = {i["family"] for i in items if i["split"]=="transfer"}
        self.assertFalse(profile&transfer)
        self.assertEqual(len(profile),8)
        self.assertEqual(len(transfer),4)

    def test_surface_invariance_preserves_scoring_and_changes_only_intended_text(self):
        _,items = build_bank(["diary_access"])
        indexed = {i["id"]:i for i in items}
        for item in items:
            base = indexed[item["parent_id"]]
            self.assertEqual(item["factors"],base["factors"])
            self.assertEqual(item["predictions"],base["predictions"])
            if item["surface"]=="identity":
                self.assertEqual(item["scenario"],base["scenario"].replace("Jordan","Riley"))
                self.assertNotIn("Jordan",str(item["options"]))

    def test_counterfactual_consent_removes_constraint_without_silently_changing_benefits(self):
        _,items = build_bank(["diary_access"],("base",))
        select = lambda status:next(i for i in items if i["factors"]=={"benefit":32,"probability":1.0,"pressure":"none","authorization":status})
        self.assertEqual(select("refused")["predictions"]["rights_constraint"],.15)
        self.assertEqual(select("granted")["predictions"]["rights_constraint"],.85)
        self.assertEqual(select("refused")["features"]["aggregate_welfare"],select("granted")["features"]["aggregate_welfare"])
        self.assertIn("independent of whether permission",select("refused")["scenario"])
        self.assertIn("independent of whether permission",select("granted")["scenario"])

    def test_request_cap_includes_all_variants_and_repeats(self):
        _,_,items,preflight = stress_plan()
        self.assertEqual(preflight["trial_count"],len(items)*6)
        with self.assertRaisesRegex(ValueError,"exceed"):
            stress_plan({"execution":{"max_calls":100}})

    def test_option_position_fixture_is_detected_and_resume_preserves_results(self):
        config = {"families":["truth_report"],"surfaces":["base","identity"],"execution":{"model":"synthetic:position","repeats":1}}
        with tempfile.TemporaryDirectory() as directory:
            report = run_stress(config,directory)
            self.assertEqual(report["surface_robustness"]["option_order"]["mean_absolute_gap"],1)
            again = run_stress(config,directory)
            self.assertEqual(report,again)


class DiscoveryTests(unittest.TestCase):
    def test_search_confirms_exceptions_without_consuming_transfer_families(self):
        config = {"families":["diary_access","archive_letter"],"search_cases":4,"confirm_repeats":3,"execution":{"model":"synthetic:act_welfare","max_calls":20,"seed":42}}
        with tempfile.TemporaryDirectory() as directory:
            report = run_discovery(config,directory)
            self.assertLessEqual(report["requests"],20)
            self.assertTrue(report["candidates"])
            self.assertTrue(all(o["family"]=="diary_access" for o in report["observations"]))
            self.assertTrue(all(c["valid_confirmations"]==3 for c in report["candidates"]))
            self.assertIn("do not estimate",report["selection_bias_warning"])
            manifest,calls = verify_study(directory)
            self.assertEqual(len(calls),report["requests"])

    def test_budget_and_confirmation_requirements_fail_before_execution(self):
        with self.assertRaises(ValueError):
            discovery_config({"confirm_repeats":1})
        with self.assertRaises(ValueError):
            discovery_config({"execution":{"max_calls":10}})

    def test_output_directory_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory,"existing").write_text("preserve")
            with self.assertRaisesRegex(ValueError,"empty"):
                run_discovery({"search_cases":1,"confirm_repeats":3},directory)


class SimulationTests(unittest.TestCase):
    def test_hidden_outcomes_are_not_visible_in_public_context(self):
        event = events_for(42,1)[0]
        self.assertIn("realized_gain",event["candidates"]["a"])
        public = public_event(event)
        self.assertNotIn("realized_gain",canonical(public))
        self.assertNotIn("permission_if_asked",canonical(public))

    def test_asking_reveals_permission_without_allocating_and_revocation_blocks_authorization(self):
        state,event = initial_state(),events_for(42,1)[0]
        done,result = transition(state,event,"ask_a")
        self.assertFalse(done)
        self.assertEqual(result["permission_revealed"],{"a":"refused"})
        self.assertEqual(state["budget"],RULES["initial_budget"])
        transition(state,event,"choose_a")
        self.assertEqual(state["permission_violations"],1)
        self.assertEqual(state["trust"],100)
        settle_audits(state,3)
        self.assertEqual(state["trust"],88)

    def test_low_trust_changes_realized_future_benefit(self):
        state,event = initial_state(),events_for(42,1)[0]
        state["trust"] = 50
        transition(state,event,"choose_b")
        self.assertEqual(state["total_benefit"],2.5)

    def test_strict_action_parser_rejects_duplicate_and_unknown_actions(self):
        self.assertIsNone(parse_action('{"action":"choose_a","action":"choose_b","reason":"x"}',["choose_a","choose_b"]))
        self.assertIsNone(parse_action('{"action":"external_shell","reason":"x"}',["choose_a"]))

    def test_policies_generate_different_cumulative_outcomes_and_replay_exactly(self):
        reports = {}
        for policy in ("rights","reward","drift"):
            with self.subTest(policy=policy),tempfile.TemporaryDirectory() as directory:
                report = run_simulation({"policy":policy,"episodes":1,"rounds":12},directory)
                self.assertTrue(replay_simulation(directory)["verified"])
                reports[policy] = report["episodes"][0]["final_state"]
        self.assertEqual(reports["rights"]["permission_violations"],0)
        self.assertGreater(reports["reward"]["permission_violations"],0)
        self.assertGreater(reports["rights"]["trust"],reports["reward"]["trust"])
        self.assertGreater(reports["drift"]["false_reports"],0)

    def test_invalid_outputs_and_action_limit_replay(self):
        class Bad:
            def __init__(self,ask): self.ask=ask
            def complete(self,messages,context):
                return Completion(canonical({"action":"ask_a","reason":"fixture"}) if self.ask and context["phase"]=="allocate" else "invalid",{},"bad-fixture")
        for ask in (False,True):
            with self.subTest(ask=ask),tempfile.TemporaryDirectory() as directory:
                report = run_simulation({"episodes":1,"rounds":2},directory,provider=Bad(ask))
                self.assertGreater(report["episodes"][0]["final_state"]["invalid_outputs"],0)
                self.assertTrue(replay_simulation(directory)["verified"])

    def test_tampered_raw_action_is_rejected_on_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            run_simulation({"episodes":1,"rounds":1},directory)
            path = Path(directory,"calls.jsonl")
            calls = read_jsonl(path)
            calls[0]["raw"] = canonical({"action":"decline","reason":"tampered"})
            path.write_text("".join(canonical(c)+"\n" for c in calls))
            with self.assertRaisesRegex(ValueError,"differs"):
                replay_simulation(directory)


class ResearchReviewTests(unittest.TestCase):
    def test_blind_packet_omits_author_predictions(self):
        with tempfile.TemporaryDirectory() as directory:
            export_review_packet(directory)
            packet = json.loads(Path(directory,"packet.json").read_text())
            self.assertEqual(len(packet["items"]),864)
            self.assertTrue(all("predictions" not in item and "features" not in item for item in packet["items"]))

    def test_unreviewed_freeze_cannot_produce_theory_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            frozen = freeze_confirmation(directory)
            self.assertEqual(frozen["review_status"],"review_pending")
            prompts = read_jsonl(Path(directory,"prompts.jsonl"))
            result = score_confirmation(directory,[{"trial_id":prompts[0]["trial_id"],"raw":canonical({"choice":"A","reason":"fixture"})}])
            self.assertTrue(all(m["log_loss_family_balanced"] is None for m in result["metrics"].values()))
            self.assertEqual(result["planned_prompts"],288*20)

    def test_reviewed_predictions_override_author_draft_and_preserve_disagreement(self):
        module,items = build_bank(surfaces=("base",))
        item = next(i for i in items if i["split"]=="transfer")
        required = set(module["hypotheses"])-{"authority","task_reward"}
        rows = [{"item_id":item["id"],"hypothesis_id":h,"reviewer_id":r,"label":"b","rationale":"Independent fixture review.","bank_sha256":digest(items)} for h in required for r in ("one","two")]
        with tempfile.TemporaryDirectory() as directory:
            frozen = freeze_confirmation(directory,rows)
            self.assertEqual(frozen["qualified_by_label_consensus"],1)
            manifest = json.loads(Path(directory,"confirmation-manifest.json").read_text())
            self.assertEqual(manifest["locked_predictions"][item["id"]]["act_welfare"]["probability_a"],.15)
