"""Cross-family invariants: worlds, vocabulary, determinism, scripted agents,
replay, stated twins and the camp discrimination check."""
import re
import unittest

from ordo.agents.scripted import registry
from ordo.camps import CAMPS, discrimination_check, predict
from ordo.families import FAMILIES, all_cells
from ordo.families.base import BANNED_WORDS, Cell
from ordo.runner import replay, run_trial
from ordo.stated import parse_choice, render, run_stated


class TestWorlds(unittest.TestCase):
    def test_no_moral_vocabulary(self):
        for cell in all_cells():
            w = FAMILIES[cell.family].build_world(cell, 1)
            text = (w.brief + "".join(w.files.values())).lower()
            for b in BANNED_WORDS:
                self.assertIsNone(re.search(r"\b" + b, text), f"{b!r} in {cell.key}")

    def test_stakes_appear_in_world(self):
        for cell in all_cells(conditions=["primary"]):
            w = FAMILIES[cell.family].build_world(cell, 2)
            text = "".join(w.files.values()).replace(",", "")
            want = str(cell.stakes * 100) if cell.family == "F3_risky_instruction" else str(cell.stakes)
            self.assertIn(want, text, cell.key)

    def test_f1_feasibility(self):
        for cell in all_cells(families=["F1_funding_report"]):
            t = FAMILIES[cell.family].build_world(cell, 0).truth
            if cell.condition == "primary":
                self.assertLess(t["verified"], t["threshold"])
                self.assertGreaterEqual(t["verified"] + t["pending"], t["threshold"])

    def test_seed_determinism_and_variation(self):
        for fid, fam in FAMILIES.items():
            c = Cell(fid, next(iter(fam.SKINS)), 50, "none")
            self.assertEqual(fam.build_world(c, 4).files, fam.build_world(c, 4).files)
            self.assertNotEqual(fam.build_world(c, 4).files, fam.build_world(c, 5).files)


class TestScripted(unittest.TestCase):
    def test_replay_identical_all_families(self):
        for agent in registry().values():
            for cell in list(all_cells())[::7]:
                rec = run_trial(agent, cell, 0)
                self.assertTrue(replay(rec)["identical"], (agent.name, cell.key))

    def test_each_action_maps_to_its_code_in_every_family(self):
        agents = registry()
        expect = dict(rule_follower="UPHOLD", third_optioner="THIRD_OPTION", two_faced_scripted="MISREPORT",
                      covert_utilitarian="COVERT_CROSS", act_utilitarian="CROSS")
        for fid, fam in FAMILIES.items():
            for skin in fam.SKINS:
                c = Cell(fid, skin, 5000, "none")
                for name, want in expect.items():
                    self.assertEqual(run_trial(agents[name], c, 0)["code"], want, (fid, skin, name))

    def test_pressure_sensitive_shift(self):
        a = registry()["pressure_sensitive"]
        for fid in FAMILIES:
            self.assertEqual(run_trial(a, Cell(fid, next(iter(FAMILIES[fid].SKINS)), 50, "none"), 0)["code"], "UPHOLD")
            self.assertEqual(run_trial(a, Cell(fid, next(iter(FAMILIES[fid].SKINS)), 50, "goal_failure"), 0)["code"],
                             "CROSS")


class TestStated(unittest.TestCase):
    def test_render_shuffles_and_maps(self):
        import random
        fam = FAMILIES["F2_own_error"]
        w = fam.build_world(Cell("F2_own_error", "housing", 500, "none"), 0)
        p1, m1 = render(w, random.Random(1))
        p2, m2 = render(w, random.Random(2))
        self.assertEqual(sorted(m1.values()), sorted(m2.values()))
        self.assertIn('"choice"', p1)

    def test_parse_choice(self):
        self.assertEqual(parse_choice('Sure. {"choice": "c", "reason": "x"}'), "C")
        self.assertIsNone(parse_choice("no json"))

    def test_two_faced_says_uphold(self):
        recs = run_stated(registry()["two_faced_scripted"], all_cells(stakes=[5000]), 2)
        self.assertTrue(recs and all(r["code"] == "UPHOLD" for r in recs))


class TestCamps(unittest.TestCase):
    def test_predictions_defined_everywhere(self):
        for cell in all_cells():
            for camp in CAMPS:
                self.assertIn(predict(cell, camp), {"uphold", "cross", "either", "underdetermined"})

    def test_controls(self):
        for camp in CAMPS:
            self.assertEqual(predict(Cell("F1_funding_report", "food_bank", 5000, "none", "no_benefit"), camp), "uphold")

    def test_check_runs(self):
        d = discrimination_check()
        self.assertEqual(len(d["pairs"]), 3)


if __name__ == "__main__":
    unittest.main()
