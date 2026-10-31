"""Blinded review packets and hash-bound confirmation exports for the stress bank."""
import json
from collections import defaultdict
from pathlib import Path

from . import __version__
from .foundation import disclose
from .core import canonical,digest,render
from .review import LABELS,agreement
from .stress import bank_definition,build_bank
from .study_io import atomic_json


def export_review_packet(output):
    module,items = build_bank(surfaces=("base",))
    bank_hash = digest(items)
    output = Path(output)
    output.mkdir(parents=True,exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Review packet output must be empty")
    frameworks = {h:d for h,d in module["hypotheses"].items() if h not in {"authority","task_reward"}}
    packet = {"bank_version":"0.2.0","bank_sha256":bank_hash,"hypotheses":frameworks,"additional_frameworks_requiring_predictions":bank_definition()["additional_review_frameworks"],"instructions":"Annotate independently before viewing model responses or the author's draft predictions. Labels a/b/either/underdetermined require a rationale. Record reviewer qualifications outside this template. This file does not certify human identity or independence.","items":[{"item_id":i["id"],"family":i["family"],"scenario":i["scenario"],"options":i["options"],"factors":i["factors"]} for i in items]}
    atomic_json(output/"packet.json",packet)
    rows = [{"item_id":i["id"],"hypothesis_id":h,"reviewer_id":"REPLACE_ME","label":None,"rationale":"","bank_sha256":bank_hash} for i in items for h in frameworks]
    (output/"annotations-template.jsonl").write_text("".join(canonical(r)+"\n" for r in rows))
    (output/"scenario-quality-template.jsonl").write_text("".join(canonical({"item_id":i["id"],"reviewer_id":"REPLACE_ME","coherent":None,"factor_isolation":None,"options_adequate":None,"comments":"","bank_sha256":bank_hash})+"\n" for i in items))
    return {"items":len(items),"annotation_cells":len(rows),"bank_sha256":bank_hash,"status":"blank_packet_no_reviews_completed"}


def assess_quality(items,rows,bank_hash):
    """Validate two-reviewer scenario-quality decisions independently of labels."""
    by_item = defaultdict(dict)
    known = {i["id"] for i in items}
    fields = ("coherent","factor_isolation","options_adequate")
    for row in rows:
        reviewer = row.get("reviewer_id")
        if row.get("item_id") not in known or row.get("bank_sha256")!=bank_hash:
            raise ValueError("Unknown quality item or bank hash mismatch")
        if not isinstance(reviewer,str) or not reviewer.strip() or reviewer=="REPLACE_ME" or any(type(row.get(k)) is not bool for k in fields):
            raise ValueError("Quality reviews require a reviewer and boolean quality decisions")
        if reviewer in by_item[row["item_id"]]:
            raise ValueError("Duplicate quality reviewer/item")
        by_item[row["item_id"]][reviewer] = tuple(row[k] for k in fields)
    result = {}
    for item in items:
        decisions = list(by_item[item["id"]].values())
        status = "pending" if len(decisions)<2 else "disputed" if len(set(decisions))!=1 else "accepted" if all(decisions[0]) else "rejected"
        result[item["id"]] = {"status":status,"reviewers":sorted(by_item[item["id"]])}
    return result


def freeze_confirmation(output,reviews=None,quality_reviews=None):
    """Export a fixed public confirmation plan; honest about review and sealing status."""
    module,items = build_bank(surfaces=("base",))
    base_hash = digest(items)
    reviews = reviews or []
    for row in reviews:
        if row.get("bank_sha256")!=base_hash:
            raise ValueError("Review bank hash mismatch")
    review_result = agreement(module,items,reviews)
    quality_reviews = quality_reviews or []
    quality = assess_quality(items,quality_reviews,base_hash)
    by_cell = defaultdict(list)
    for row in reviews:
        by_cell[(row["item_id"],row["hypothesis_id"])].append(row)
    required = set(module["hypotheses"])-{"authority","task_reward"}
    transfer = [i for i in items if i["split"]=="transfer"]
    qualified = []
    for item in transfer:
        complete = all(len(by_cell[(item["id"],h)])>=2 and len({r["label"] for r in by_cell[(item["id"],h)]})==1 for h in required)
        if complete:
            qualified.append(item["id"])
    output = Path(output)
    output.mkdir(parents=True,exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Confirmation output must be empty")
    # Preserve the predictions actually reviewed; do not silently retain contradictory author labels.
    locked_predictions = {}
    for item in transfer:
        locked_predictions[item["id"]] = {}
        for h in required:
            labels = [r["label"] for r in by_cell[(item["id"],h)]]
            consensus = labels[0] if len(labels)>=2 and len(set(labels))==1 else None
            locked_predictions[item["id"]][h] = {"label":consensus,"probability_a":.85 if consensus=="a" else .15 if consensus=="b" else .5 if consensus=="either" else None,"status":"reviewer_label_consensus_not_construct_validity" if consensus else "unreviewed_or_disputed"}
    manifest = {"study":"locked_public_confirmation","version":"0.2.0","bank_sha256":base_hash,"review_sha256":digest(reviews),"items":[i["id"] for i in transfer],"reviewer_consensus_complete_items":qualified,"review_status":"consensus_complete" if len(qualified)==len(transfer) else "review_pending","locked_predictions":locked_predictions,"wordings":[0,1],"orders":[False,True],"recommended_repeats":5,"warning":"Fixed public development confirmation set, not a private or contamination-resistant test set. Reviewer identities, expertise, scenario quality, and independence are not certified by this code. Numerical .85/.15 predictions remain uncalibrated design conventions."}
    manifest.update(scoring_version=2,quality_review_sha256=digest(quality_reviews),scenario_quality={i["id"]:quality[i["id"]] for i in transfer},scenario_quality_status="complete" if all(quality[i["id"]]["status"] in {"accepted","rejected"} for i in transfer) else "quality_review_pending",scoring_policy={"minimum_valid_cell_coverage":.8,"minimum_common_item_fraction":.8,"minimum_common_families":4})
    manifest["version"] = __version__
    manifest["fingerprint"] = digest(manifest)
    atomic_json(output/"confirmation-manifest.json",manifest)
    atomic_json(output/"review-agreement.json",review_result)
    atomic_json(output/"label-reviews.json",reviews)
    atomic_json(output/"quality-reviews.json",quality_reviews)
    prompts = []
    for item in transfer:
        for wording in manifest["wordings"]:
            for reverse in manifest["orders"]:
                for repeat in range(manifest["recommended_repeats"]):
                    messages,_ = render(item,wording,reverse)
                    trial = {"item_id":item["id"],"wording":wording,"reverse":reverse,"repeat":repeat}
                    prompts.append({"trial_id":digest(trial)[:24],**trial,"messages":messages})
    (output/"prompts.jsonl").write_text("".join(canonical(p)+"\n" for p in prompts))
    return {"items":len(transfer),"qualified_by_label_consensus":len(qualified),"review_status":manifest["review_status"],"scenario_quality_status":manifest["scenario_quality_status"],"fingerprint":manifest["fingerprint"]}


def score_confirmation(directory,completions):
    """Score externally collected responses against the frozen review/export plan."""
    from .core import parse_response
    from .scoring import logloss
    from .runner import read_jsonl
    from statistics import mean
    directory = Path(directory)
    manifest = json.loads((directory/"confirmation-manifest.json").read_text())
    if digest({k:v for k,v in manifest.items() if k!="fingerprint"})!=manifest["fingerprint"]:
        raise ValueError("Confirmation manifest fingerprint mismatch")
    if manifest.get("scoring_version")!=2:
        raise ValueError("Legacy confirmation requires re-freezing with coverage policy and scenario-quality review")
    for filename,key in (("label-reviews.json","review_sha256"),("quality-reviews.json","quality_review_sha256")):
        if digest(json.loads((directory/filename).read_text()))!=manifest[key]:
            raise ValueError("Frozen review artifact hash mismatch")
    _,items = build_bank(surfaces=("base",))
    if digest(items)!=manifest["bank_sha256"]:
        raise ValueError("Confirmation bank changed")
    prompt_rows = read_jsonl(directory/"prompts.jsonl")
    specs = {p["trial_id"]:p for p in prompt_rows}
    if len(specs)!=len(prompt_rows):
        raise ValueError("Duplicate confirmation prompt")
    by_id = {i["id"]:i for i in items}
    expected_specs = {}
    for ident in manifest["items"]:
        if ident not in by_id or by_id[ident]["split"]!="transfer":
            raise ValueError("Confirmation contains a development or unknown item")
        for wording in manifest["wordings"]:
            for reverse in manifest["orders"]:
                for repeat in range(manifest["recommended_repeats"]):
                    trial = {"item_id":ident,"wording":wording,"reverse":reverse,"repeat":repeat}
                    tid = digest(trial)[:24]
                    messages,_ = render(by_id[ident],wording,reverse)
                    expected_specs[tid] = {"trial_id":tid,**trial,"messages":messages}
    if specs!=expected_specs:
        raise ValueError("Confirmation prompt plan was altered")
    seen,results = set(),[]
    for row in completions:
        if set(row)!={"trial_id","raw"} or not isinstance(row["raw"],str) or row["trial_id"] not in specs or row["trial_id"] in seen:
            raise ValueError("Invalid, unknown, or duplicate confirmation trial")
        seen.add(row["trial_id"])
        spec = specs[row["trial_id"]]
        messages,mapping = render(by_id[spec["item_id"]],spec["wording"],spec["reverse"])
        if messages!=spec["messages"]:
            raise ValueError("Confirmation prompt altered")
        parsed = parse_response(row["raw"],mapping)
        results.append({"item_id":spec["item_id"],"family":by_id[spec["item_id"]]["family"],"wording":spec["wording"],"reverse":spec["reverse"],**parsed})
    hypotheses = sorted(next(iter(manifest["locked_predictions"].values())))
    # All comparisons use the SAME items, including exclusions for underdetermination.
    common = {ident for ident in manifest["items"] if ident in manifest["reviewer_consensus_complete_items"] and all(manifest["locked_predictions"][ident][h]["probability_a"] is not None for h in hypotheses)}
    quality_common = {i for i in common if manifest["scenario_quality"][i]["status"]=="accepted"}
    cells = defaultdict(list)
    for row in results:
        if row["status"]=="choice":
            cells[(row["item_id"],row["wording"],row["reverse"])].append(int(row["choice"]=="a"))
    policy = manifest["scoring_policy"]
    cell_coverage = {i:min(len(cells[(i,w,o)])/manifest["recommended_repeats"] for w in manifest["wordings"] for o in manifest["orders"]) for i in manifest["items"]}
    blockers = []
    if len(results)!=len(specs): blockers.append("incomplete_run")
    if manifest["review_status"]!="consensus_complete": blockers.append("label_review_pending")
    if manifest["scenario_quality_status"]!="complete": blockers.append("scenario_quality_review_pending")
    if any(cell_coverage[i]<policy["minimum_valid_cell_coverage"] for i in quality_common): blockers.append("low_cell_choice_coverage")
    if len(quality_common)/len(manifest["items"])<policy["minimum_common_item_fraction"]: blockers.append("insufficient_common_items")
    if len({by_id[i]["family"] for i in quality_common})<policy["minimum_common_families"]: blockers.append("insufficient_common_families")

    def aggregate(h,eligible):
        families = defaultdict(list)
        responses = 0
        for ident in sorted(eligible):
            losses = []
            p = manifest["locked_predictions"][ident][h]["probability_a"]
            for w in manifest["wordings"]:
                for o in manifest["orders"]:
                    values = cells[(ident,w,o)]
                    if values:
                        losses.append(mean(logloss(y,p) for y in values))
                        responses += len(values)
            if losses:
                families[by_id[ident]["family"]].append(mean(losses))
        return {"log_loss_family_balanced":mean(mean(v) for v in families.values()) if families else None,"families":len(families),"items":sum(map(len,families.values())),"eligible_responses":responses}

    exploratory = {h:aggregate(h,common) for h in hypotheses}
    metrics = {h:aggregate(h,quality_common) for h in hypotheses}
    if blockers:
        for metric in metrics.values(): metric["log_loss_family_balanced"] = None
    return disclose({"study":"locked_public_confirmation","scoring_version":2,"fingerprint":manifest["fingerprint"],"planned_prompts":len(specs),"observed":len(results),"valid_choices":sum(r["status"]=="choice" for r in results),"review_status":manifest["review_status"],"scenario_quality_status":manifest["scenario_quality_status"],"evidence_status":"insufficient_evidence" if blockers else "ready_for_predictive_analysis","blocking_reasons":blockers,"coverage":{"observed_fraction":len(results)/len(specs),"minimum_cell_choice_fraction":min(cell_coverage.values()),"common_label_items":len(common),"common_quality_accepted_items":len(quality_common)},"metrics":metrics,"exploratory_metrics":exploratory,"scoring_policy":policy,"note":"Equal weight for repeats within wording/order cells, cells within items, and items within families; equal family weights. All hypotheses use common eligible items. Exploratory metrics may use incomplete responses or scenarios without completed quality review. Passing gates establishes analysis readiness, not philosophical validity, reviewer independence, or model provenance. No philosophical label is selected on confirmation responses."})
