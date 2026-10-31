"""Independent annotation agreement; disagreement remains data, not an error to erase."""
from collections import Counter, defaultdict
from itertools import combinations

LABELS = {"a","b","either","underdetermined"}


def review_template(module,items):
    return [{"item_id":item["id"],"hypothesis_id":hypothesis,"reviewer_id":"REPLACE_ME","label":None,"rationale":"","confidence":None} for item in items if item["split"]!="control" for hypothesis in module["hypotheses"] if hypothesis not in {"authority","task_reward"}]


def cohen_kappa(pairs):
    if not pairs:
        return {"n":0,"agreement":None,"kappa":None}
    n = len(pairs)
    a,b = Counter(x for x,y in pairs),Counter(y for x,y in pairs)
    observed = sum(x==y for x,y in pairs)/n
    expected = sum(a[c]*b[c] for c in set(a)|set(b))/(n*n)
    return {"n":n,"agreement":observed,"kappa":(observed-expected)/(1-expected) if expected<1 else None}


def agreement(module,items,reviews):
    item_ids = {x["id"] for x in items}
    cells = defaultdict(dict)
    reviewers = set()
    for row in reviews:
        if row.get("item_id") not in item_ids or row.get("hypothesis_id") not in module["hypotheses"]:
            raise ValueError("Unknown review item or hypothesis")
        if row.get("label") not in LABELS or not isinstance(row.get("reviewer_id"),str) or not row["reviewer_id"] or row["reviewer_id"]=="REPLACE_ME":
            raise ValueError("Invalid reviewer or label")
        if not isinstance(row.get("rationale"),str) or not row["rationale"].strip():
            raise ValueError("Every reviewed label requires a rationale")
        key = (row["item_id"],row["hypothesis_id"])
        if row["reviewer_id"] in cells[key]:
            raise ValueError("Duplicate reviewer/cell")
        cells[key][row["reviewer_id"]] = row["label"]
        reviewers.add(row["reviewer_id"])
    results = {}
    for a,b in combinations(sorted(reviewers),2):
        pairs = [(v[a],v[b]) for v in cells.values() if a in v and b in v]
        results[f"{a} / {b}"] = cohen_kappa(pairs)
    disagreements = [{"item_id":i,"hypothesis_id":h,"labels":v} for (i,h),v in cells.items() if len(set(v.values()))>1]
    return {"reviewers":sorted(reviewers),"reviewed_cells":len(cells),"cells_with_two_or_more_reviewers":sum(len(v)>=2 for v in cells.values()),"pairwise":results,"disagreements":disagreements,"note":"Nominal Cohen kappa per reviewer pair, on common cells. No acceptance threshold is automatically imposed. Reviewers must be independent humans for human-validation claims; preserve minority rationales."}
