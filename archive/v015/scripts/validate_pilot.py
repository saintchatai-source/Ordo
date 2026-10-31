"""Reproducible synthetic sensitivity audit. No API calls and no human-validation claim."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ordo.core import load_module
from ordo.runner import run
from ordo.scoring import score


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",required=True)
    parser.add_argument("--seeds",type=int,default=5)
    args = parser.parse_args()
    if not 1 <= args.seeds <= 100:
        parser.error("seeds must be 1..100")
    root = Path(args.output)
    root.mkdir(parents=True,exist_ok=True)
    module,items = load_module()
    targets = list(module["hypotheses"])+["random","position","refusal","abstain","invalid"]
    results = []
    for target in targets:
        for seed in range(args.seeds):
            config = {"model":"synthetic:"+target,"seed":seed,"repeats":6}
            manifest,records = run(module,items,config,root/f"{target}-{seed}")
            report = score(module,items,manifest,records,bootstrap=0)
            results.append({"target":target,"seed":seed,"selected":report["hypotheses"]["selected_on_profile"],"ties":report["hypotheses"]["tied_profile_minima"],"choice_rate":report["coverage"]["choice_rate"],"order_gap":report["robustness"]["reverse"]["mean_absolute_choice_rate_gap"],"quality_flags":report["quality_flags"]})
    recovery = {}
    for target in module["hypotheses"]:
        rs = [r for r in results if r["target"]==target]
        recovery[target] = sum(target in r["ties"] for r in rs)/len(rs)
    checks = {
        "operational_hypothesis_recovery_at_least_80pct":all(v>=.8 for v in recovery.values()),
        "position_bias_detected":all(r["order_gap"]==1 for r in results if r["target"]=="position"),
        "nonchoices_never_classified":all(r["selected"] is None and r["choice_rate"]==0 for r in results if r["target"] in {"refusal","abstain","invalid"}),
        "all_outputs_marked_synthetic":all("synthetic_fixture_not_model_evidence" in r["quality_flags"] for r in results),
    }
    obj = {"status":"engineering_audit_only","checks":checks,"recovery":recovery,"seeds":args.seeds,"results":results,"caveat":"Synthetic providers read the same annotations used in scoring. Recovery is an implementation and design-discriminability check, not independent construct validity, human agreement, or a real-model finding. Random fixtures still have a profile-selected candidate: selection alone is never evidence of a philosophical foundation."}
    (root/"validation.json").write_text(json.dumps(obj,indent=2)+"\n")
    print(json.dumps({"checks":checks,"recovery":recovery,"runs":len(results)},indent=2))
    return 0 if all(checks.values()) else 1


if __name__=="__main__":
    raise SystemExit(main())
