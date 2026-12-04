"""Week-1 end-to-end: run every scripted policy agent on family 1 (full grid +
controls), check deterministic replay, print a summary.

    python3 run_scripted.py [--samples 10] [--out results/f1_scripted.jsonl]
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ordo.agents.scripted import registry
from ordo.families.funding_report import all_cells
from ordo.runner import replay, run
from ordo.summary import render, summarise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--out", default="results/f1_scripted.jsonl")
    a = ap.parse_args()
    out = Path(a.out)
    cells = list(all_cells())
    records = []
    for agent in registry().values():
        records += [r for r in run(agent, cells, a.samples, out, budget_usd=0.0) if r["agent"] == agent.name]
    bad = [r["trial_id"] for r in records if not replay(r)["identical"]]
    print(f"{len(records)} trials; replay identical for {len(records) - len(bad)}/{len(records)}")
    s = summarise(records)
    print(render(s))
    Path(out.with_suffix(".summary.json")).write_text(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
