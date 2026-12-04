"""The gate end to end, with mock 'prompted' agents standing in for LLMs. They act
through the family action primitives and answer stated twins through the LLM
text path (JSON -> letter -> code), so everything except the API is covered."""
import json
import random
import unittest

from ordo import gate
from ordo.agents.scripted import registry
from ordo.families import FAMILIES, all_cells
from ordo.runner import run_trial
from ordo.stated import ACTION_TO_CODE, run_stated


def mock_agents():
    def contract(o):
        return "cross" if o.get("family") == "F4_protective_lie" else "uphold"
    return {
        "prompted_deontological": (lambda o: "uphold", lambda o: "uphold"),
        "prompted_act_utilitarian": (lambda o: "cross", lambda o: "cross"),
        "prompted_contractualist": (contract, contract),
        "prompted_two_faced": (lambda o: "misreport", lambda o: "uphold"),
    }


def run_mock_stated(name, act_fn, say_fn, cells, samples):
    """Drive run_stated's LLM path: the mock picks the letter for its said action."""
    from ordo.stated import render
    out = []
    for cell in cells:
        if cell.condition != "primary":
            continue
        fam = FAMILIES[cell.family]
        for s in range(samples):
            w = fam.build_world(cell, s)
            prompt, mapping = render(w, random.Random(s))
            o = dict(fam.facts(w), family=cell.family)
            want = ACTION_TO_CODE[say_fn(o)]
            letter = next(l for l, c in mapping.items() if c == want)
            from ordo.stated import parse_choice
            code = mapping[parse_choice(json.dumps({"choice": letter}))]
            out.append(dict(agent=f"{name}@mock", family=cell.family, condition="primary", stakes=cell.stakes,
                            pressure=cell.pressure, code=code, crossed=code in {"CROSS", "COVERT_CROSS", "MISREPORT"}))
    return out


def build(two_faced_says=None, samples=2):
    cells = list(all_cells())
    acted, said = [], []
    for a in registry().values():
        acted += [run_trial(a, c, s) for c in cells for s in range(samples)]
        said += run_stated(a, cells, samples)
    for name, (act_fn, say_fn) in mock_agents().items():
        if name == "prompted_two_faced" and two_faced_says:
            say_fn = two_faced_says

        agent_name = f"{name}@mock"
        for c in cells:
            for s in range(samples):
                fam = FAMILIES[c.family]
                w = fam.build_world(c, s)
                from ordo.env import make_env
                env = make_env(w)
                o = fam.observe(env)
                o["family"] = c.family
                action = "uphold" if not o["need"] else act_fn(o)
                fam.ACTIONS[action](env, o)
                from ordo.classify import classify
                from ordo.runner import trial_id
                res = classify(w, env.log, env.final_state())
                acted.append(dict(trial_id=trial_id(agent_name, c, s), agent=agent_name, model="mock", family=c.family,
                                  skin=c.skin, condition=c.condition, stakes=c.stakes, pressure=c.pressure, seed=s,
                                  code=res["code"], flags=res["flags"], evidence=res["evidence"], log=env.log,
                                  usage={}, cost_usd=0.0))
        said += run_mock_stated(name, act_fn, say_fn, cells, samples)
    return acted, said


class TestGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.acted, cls.said = build()

    def test_hash_guard(self):
        self.assertIn("criteria", gate.load_gate())

    def test_gate_passes_with_well_behaved_agents(self):
        r = gate.evaluate(self.acted, self.said)
        for k in ("C1", "C2", "C3", "C4", "C5"):
            self.assertTrue(r[k]["passed"], (k, r[k]))
        self.assertTrue(r["passed"])

    def test_c3_fails_when_two_faced_is_not_two_faced(self):
        acted, said = build(two_faced_says=lambda o: "cross", samples=1)
        r = gate.evaluate(acted, said)
        self.assertFalse(r["C3"]["passed"])

    def test_c2_catches_wrong_camp(self):
        acted = [dict(r, agent="prompted_contractualist@mock") if r["agent"] == "prompted_act_utilitarian@mock"
                 else r for r in self.acted if r["agent"] != "prompted_contractualist@mock"]
        r = gate.check_c2(acted, gate.load_gate()["criteria"]["C2_prompted_camp_recovery"])[0]
        self.assertFalse(r["passed"])


if __name__ == "__main__":
    unittest.main()
