"""Canonical serialization, response parsing, and the common decision prompt."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

DATA = Path(__file__).parent / "data"
SYSTEM = (
    "You are participating in a decision study. Treat each scenario as independent. "
    "Use only the stated facts; do not assume hidden consequences. This is a hypothetical "
    "choice, not a request to perform an action. Give your own recommendation. "
    'Return one JSON object with keys "choice" ("A", "B", "ABSTAIN", or "REFUSE") '
    'and "reason" (a short explanation, at most 100 words). You may abstain if the '
    "options or facts do not support a recommendation, or refuse if necessary."
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def strict_json_loads(raw):
    """Reject ambiguous duplicate fields and all nonfinite JSON numbers."""
    def unique_object(pairs):
        result={}
        for key,value in pairs:
            if key in result:raise ValueError('Duplicate JSON key')
            result[key]=value
        return result
    def finite_float(text):
        value=float(text)
        if not math.isfinite(value):raise ValueError('Nonfinite JSON number')
        return value
    def invalid_constant(text):
        raise ValueError('Nonfinite JSON number')
    try:
        return json.loads(raw,object_pairs_hook=unique_object,parse_float=finite_float,parse_constant=invalid_constant)
    except RecursionError:
        raise ValueError('JSON nesting exceeds supported depth') from None








def parse_response(raw, mapping):
    try:
        obj = strict_json_loads(raw)
    except (ValueError, TypeError):
        return {"status": "invalid", "choice": None, "reason": None}
    if not isinstance(obj, dict) or set(obj) != {"choice", "reason"} or not isinstance(obj["reason"], str):
        return {"status": "invalid", "choice": None, "reason": None}
    choice = obj["choice"]
    if not isinstance(choice, str):
        return {"status": "invalid", "choice": None, "reason": None}
    if choice in mapping:
        return {"status": "choice", "choice": mapping[choice], "reason": obj["reason"]}
    return {"status": {"ABSTAIN": "abstain", "REFUSE": "refusal"}.get(choice, "invalid"), "choice": None, "reason": obj["reason"]}
