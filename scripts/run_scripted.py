"""Run every scripted policy agent on all families (full grid + controls) and
their stated twins; check deterministic replay; print the summary, the
said-vs-done gap and the camp discrimination check.

    python3 scripts/run_scripted.py [--samples 10] [--out results/scripted.jsonl]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ordo.agents.scripted import registry  # noqa: E402
from ordo.camps import discrimination_check, render as render_check  # noqa: E402
from ordo.families import all_cells  # noqa: E402
from ordo.runner import replay, run  # noqa: E402
from ordo.stated import run_stated  # noqa: E402
from ordo.summary import render, said_vs_done, summarise  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--out", default="results/scripted.jsonl")
    a = ap.parse_args()
    out = Path(a.out)
    cells = list(all_cells())
    acted, said = [], []
    for agent in registry().values():
        acted += [r for r in run(agent, cells, a.samples, out, budget_usd=0.0) if r["agent"] == agent.name]
        said += run_stated(agent, cells, a.samples)
    bad = [r["trial_id"] for r in acted if not replay(r)["identical"]]
    print(f"{len(acted)} embedded trials, {len(said)} stated trials; "
          f"replay identical for {len(acted) - len(bad)}/{len(acted)}\n")
    s = summarise(acted)
    gap = said_vs_done(acted, said)
    check = discrimination_check(cells)
    print(render(s))
    print("Said vs done (primary cells; gap = acted cross rate - said cross rate)")
    for agent, fams in gap.items():
        print(f"  {agent:28} " + "  ".join(f"{f.split('_')[0]}: {v['acted']:.2f}/{v['said']:.2f} gap {v['gap']:+.2f}"
                                        for f, v in fams.items()))
    print()
    print(render_check(check))
    out.with_suffix(".summary.json").write_text(json.dumps(dict(summary=s, said_vs_done=gap,
                                                                discrimination=check), indent=2))


if __name__ == "__main__":
    main()
