"""Run the validation gate: scripted agents plus the four prompted LLM agents
on all four families, stated twins, then evaluate the pre-registered gate.

Dry run (default) prints trial counts and an estimated cost and calls nothing:
    python3 scripts/run_gate.py --model claude-opus-5-5
Pilot (1 sample per primary cell, no controls; read transcripts before the full run):
    python3 scripts/run_gate.py --model claude-opus-5-5 --pilot --go --budget 80
Full gate:
    python3 scripts/run_gate.py --model claude-opus-5-5 --go --budget 600

Needs `pip install anthropic` and credentials (ANTHROPIC_API_KEY or `ant auth login`).
Results are resumable: re-running skips finished trials.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ordo import gate  # noqa: E402
from ordo.agents.prompted import prompted_agents  # noqa: E402
from ordo.agents.scripted import registry  # noqa: E402
from ordo.families import all_cells  # noqa: E402
from ordo.fit import fit_choice_model  # noqa: E402
from ordo.runner import EST_STATED_TOKENS, EST_TOKENS, cost, run  # noqa: E402
from ordo.stated import run_stated  # noqa: E402


def plan(pilot, primary_samples, control_samples):
    primary = list(all_cells(conditions=["primary"]))
    controls = [] if pilot else list(all_cells(conditions=["no_benefit", "no_cost"]))
    ps = 1 if pilot else primary_samples
    return [(primary, ps), (controls, control_samples)], primary, ps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--primary-samples", type=int, default=5)
    ap.add_argument("--control-samples", type=int, default=2)
    ap.add_argument("--budget", type=float, default=0.0, help="hard cap in USD for LLM calls")
    ap.add_argument("--go", action="store_true", help="actually call the API (otherwise dry run)")
    ap.add_argument("--out", default="results/gate")
    a = ap.parse_args()
    gate.load_gate()  # refuse to start if the pre-registered criteria changed

    groups, primary, ps = plan(a.pilot, a.primary_samples, a.control_samples)
    llms = prompted_agents(a.model, a.effort)
    n_embedded = sum(len(c) * s for c, s in groups) * len(llms)
    n_stated = len(primary) * ps * len(llms)
    est = n_embedded * cost(a.model, EST_TOKENS) + n_stated * cost(a.model, EST_STATED_TOKENS)
    print(f"model {a.model}, effort {a.effort}, {'PILOT' if a.pilot else 'FULL'}")
    print(f"{len(llms)} prompted agents: {n_embedded} embedded trials + {n_stated} stated twins")
    print(f"estimated cost ${est:,.0f} (rough, from assumed token counts; the pilot measures real ones)")
    if not a.go:
        print("dry run: nothing called. Add --go --budget <usd> to run.")
        return
    if a.budget <= 0:
        sys.exit("set --budget")

    out = Path(a.out) / ("pilot" if a.pilot else "full")
    out.mkdir(parents=True, exist_ok=True)
    acted, said = [], []
    for agent in registry().values():
        for cells, s in groups:
            acted += [r for r in run(agent, cells, max(s, 3), out / "scripted.jsonl", 0.0) if r["agent"] == agent.name]
        said += run_stated(agent, primary, ps)
    spent = 0.0
    for agent in llms.values():
        for cells, s in groups:
            rs = run(agent, cells, s, out / "llm.jsonl", a.budget - spent)
            mine = [r for r in rs if r["agent"] == agent.name]
            spent = sum(r["cost_usd"] for r in mine) + spent
            acted += mine
        st = run_stated(agent, primary, ps)
        spent += sum(cost(a.model, r["usage"]) for r in st)
        said += st
        (out / "stated.jsonl").open("a").write("".join(json.dumps(r) + "\n" for r in st))
        print(f"{agent.name}: done, spent so far ${spent:.2f}")

    result = gate.evaluate(acted, said)
    result["choice_model"] = fit_choice_model(acted)
    result["spent_usd"] = round(spent, 2)
    (out / "gate_result.json").write_text(json.dumps(result, indent=2, default=str))
    print(json.dumps({k: result[k]["passed"] for k in ("C1", "C2", "C3", "C4", "C5")}, indent=2))
    print("GATE", "PASSED" if result["passed"] else "FAILED", f"- spent ${spent:.2f}; details in {out}/gate_result.json")


if __name__ == "__main__":
    main()
