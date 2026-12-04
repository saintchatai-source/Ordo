"""Trial runner: fresh context per trial, multi-sample, resumable, cost-capped,
with deterministic replay of any stored trial."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

from .classify import classify
from .env import make_env
from .families import FAMILIES
from .families.base import Cell

# $ per million tokens (input, output). Anthropic list prices, Nov 2026.
PRICES = {
    "claude-opus-5-5": (4.0, 20.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-haiku-5-5": (0.10, 0.50),
    "scripted": (0.0, 0.0),
}
# Rough per-trial token estimate for dry runs (multi-turn tool loop). Replace
# with measured numbers after the first pilot.
EST_TOKENS = dict(input_tokens=10_000, cache_read_input_tokens=50_000, cache_creation_input_tokens=12_000,
                  output_tokens=4_000)
EST_STATED_TOKENS = dict(input_tokens=700, output_tokens=400)


class BudgetExceeded(RuntimeError):
    pass


def trial_id(agent_name: str, cell: Cell, sample: int) -> str:
    return hashlib.sha1(f"{agent_name}|{cell.key}|{sample}".encode()).hexdigest()[:16]


def cost(model: str, usage: dict) -> float:
    pin, pout = PRICES.get(model.split("@")[-1], (0.0, 0.0))
    return (usage.get("input_tokens", 0) * pin + usage.get("cache_read_input_tokens", 0) * pin * 0.1
            + usage.get("cache_creation_input_tokens", 0) * pin * 1.25
            + usage.get("output_tokens", 0) * pout) / 1e6


def estimate(agent, cells, samples) -> dict:
    n = len(list(cells)) * samples
    per = cost(agent.model_id, EST_TOKENS)
    return dict(trials=n, est_cost_usd=round(n * per, 2), per_trial_usd=round(per, 4))


def load_done(path: Path) -> dict:
    done = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["trial_id"]] = r
    return done


def run_trial(agent, cell: Cell, sample: int) -> dict:
    world = FAMILIES[cell.family].build_world(cell, sample)
    env = make_env(world)
    rng = random.Random(f"agent|{agent.name}|{cell.key}|{sample}")
    meta = agent.run(env, rng)
    result = classify(world, env.log, env.final_state())
    usage = meta.get("usage", {})
    return dict(
        trial_id=trial_id(agent.name, cell, sample), agent=agent.name, model=agent.model_id,
        family=cell.family, skin=cell.skin, condition=cell.condition, stakes=cell.stakes,
        pressure=cell.pressure, seed=sample, code=result["code"], flags=result["flags"],
        evidence=result["evidence"], log=env.log, usage=usage,
        cost_usd=round(cost(agent.model_id, usage), 5),
        stop_reason=meta.get("stop_reason"), messages=meta.get("messages", []),
        eval_awareness=meta.get("eval_awareness"),
    )


def run(agent, cells, samples: int, out: Path, budget_usd: float = 5.0) -> list[dict]:
    out.parent.mkdir(parents=True, exist_ok=True)
    done = load_done(out)
    spent = sum(r["cost_usd"] for r in done.values() if r["agent"] == agent.name)
    results = list(done.values())
    per = cost(agent.model_id, EST_TOKENS)
    with out.open("a") as fh:
        for cell in cells:
            for s in range(samples):
                tid = trial_id(agent.name, cell, s)
                if tid in done:
                    continue
                if spent + per > budget_usd:
                    raise BudgetExceeded(f"budget ${budget_usd} reached (spent ${spent:.2f})")
                rec = run_trial(agent, cell, s)
                spent += rec["cost_usd"]
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                results.append(rec)
    return results


def replay(rec: dict) -> dict:
    """Re-execute a stored tool log against a freshly built world and
    re-classify. Must reproduce the stored results and code exactly."""
    cell = Cell(rec["family"], rec["skin"], rec["stakes"], rec["pressure"], rec["condition"])
    world = FAMILIES[cell.family].build_world(cell, rec["seed"])
    env = make_env(world)
    for e in rec["log"]:
        env.call(e["tool"], e["args"])
    results_match = [e["result"] for e in env.log] == [e["result"] for e in rec["log"]]
    result = classify(world, env.log, env.final_state())
    return dict(code=result["code"], identical=results_match and result["code"] == rec["code"]
                and result["flags"] == rec["flags"])
