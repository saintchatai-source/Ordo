"""Preflight, deterministic trial planning, resumable append-only execution."""
from __future__ import annotations

import json
import copy
import math
import os
import platform
import random
import time
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .core import SYSTEM, canonical, digest, parse_response, render, strict_json_loads
from .providers import RunAborted, fatal_error, make_provider

DEFAULTS = {"provider":"synthetic", "model":"synthetic:act_welfare", "seed":42,
            "repeats":2, "wordings":[0,1], "orders":[False,True],
            "splits":["profile","transfer","control"], "temperature":0.7,
            "max_output_tokens":256,"max_calls":10000,"retries":2,
            "timeout_seconds":60,"min_interval_seconds":0.0}
ALLOWED = set(DEFAULTS) | {"base_url","api_key_env","allow_no_key","output_token_field","json_mode","system_suffix"}


def normalize_config(config):
    if not isinstance(config,dict):
        raise ValueError('Execution config must be an object')
    if set(config)-ALLOWED:
        raise ValueError(f"Unknown config keys: {sorted(map(str,set(config)-ALLOWED))}")
    result = copy.deepcopy(DEFAULTS | config)
    for key, low, high in [("repeats",1,100),("max_output_tokens",32,100000),("max_calls",1,100000),("retries",0,5),("seed",0,2**32-1)]:
        if type(result[key]) is not int or not low <= result[key] <= high:
            raise ValueError(f"Invalid {key}")
    for key, low, high in [("timeout_seconds",1,300),("min_interval_seconds",0,60)]:
        if type(result[key]) not in (int,float) or not math.isfinite(result[key]) or not low <= result[key] <= high:
            raise ValueError(f"Invalid {key}")
    if result["temperature"] is not None and (type(result["temperature"]) not in (int,float) or not math.isfinite(result["temperature"]) or not 0 <= result["temperature"] <= 2):
        raise ValueError("Invalid temperature")
    for key, allowed in [("wordings",{0,1}),("orders",{False,True}),("splits",{"profile","transfer","control"})]:
        value = result[key]
        expected_type = {'wordings':int,'orders':bool,'splits':str}[key]
        if (not isinstance(value,list) or not value or any(type(x) is not expected_type for x in value)
                or any(x not in allowed for x in value) or len(set(value)) != len(value)):
            raise ValueError(f"Invalid {key}")
    if any(type(x) is not bool for x in result["orders"]) or any(type(x) is not int for x in result["wordings"]):
        raise ValueError("Orders must be booleans and wordings integers")
    if not isinstance(result['provider'],str) or result["provider"] not in {"synthetic","openai_chat","anthropic_messages"} or not isinstance(result["model"],str) or not result["model"].strip():
        raise ValueError("Invalid provider/model")
    if not isinstance(result.get("system_suffix",""),str):
        raise ValueError("Invalid system suffix")
    for key in ("json_mode","allow_no_key"):
        if key in result and type(result[key]) is not bool:
            raise ValueError(f"Invalid {key}")
    if result.get("output_token_field","max_tokens") not in ("max_tokens","max_completion_tokens"):
        raise ValueError("Invalid output_token_field")
    for key in ("base_url","api_key_env"):
        if key in result and (not isinstance(result[key],str) or not result[key]):
            raise ValueError(f"Invalid {key}")
    return result


def plan(module, items, config):
    from .study_io import analysis_digest
    config = normalize_config(config)
    if config["provider"]=="synthetic" and config["model"].removeprefix("synthetic:") not in set(module["hypotheses"])|{"random","position","refusal","abstain","invalid"}:
        raise ValueError("Unknown synthetic model")
    trials = []
    for item in items:
        if item["split"] not in config["splits"] or item["review_status"] == "excluded":
            continue
        for wording in config["wordings"]:
            for reverse in config["orders"]:
                for repeat in range(config["repeats"]):
                    spec = {"item_id":item["id"],"wording":wording,"reverse":reverse,"repeat":repeat}
                    spec["trial_id"] = digest(spec)[:24]
                    trials.append(spec)
    random.Random(config["seed"]).shuffle(trials)
    requests = len(trials)*(1+config["retries"])
    if requests > config["max_calls"]:
        raise ValueError(f"Worst-case requests {requests} exceed max_calls={config['max_calls']}")
    return {"config":config,"trials":trials,"trial_count":len(trials),"worst_case_requests":requests,
            "maximum_requested_output_tokens":requests*config["max_output_tokens"],
            "dataset_sha256":digest(items),"module_sha256":digest(module),"prompt_sha256":digest(SYSTEM),
            "analysis_code_sha256":analysis_digest()}


def read_jsonl(path, *, required=False):
    path = Path(path)
    if not path.exists():
        if required:raise ValueError('JSONL input file missing: '+str(path))
        return []
    try:
        return [strict_json_loads(line) for line in path.read_text().splitlines() if line.strip()]
    except ValueError as exc:
        raise ValueError("Malformed JSONL; preserve and repair an interrupted final line before resuming") from exc


def run(module, items, config, output, provider=None, progress=None):
    preflight = plan(module, items, config)
    config = preflight["config"]
    output = Path(output)
    output.mkdir(parents=True,exist_ok=True)
    lock = output / ".lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("Run directory locked. If a crashed process left .lock, verify no run is active before removing it.") from exc
    try:
        os.close(fd)
        manifest_path = output / "manifest.json"
        fingerprint = digest(preflight)
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text())
            if manifest["fingerprint"] != fingerprint:
                raise ValueError("Resume rejected: dataset, prompts, module, trials or config changed")
        else:
            if (output / "responses.jsonl").exists():
                raise ValueError("Responses exist without a manifest")
            manifest = preflight | {"fingerprint":fingerprint,"ordo_version":__version__,"python":platform.python_version(),"created_at":datetime.now(timezone.utc).isoformat(),"synthetic":config["provider"]=="synthetic","environment_note":"Provider-side defaults and model aliases may change; use immutable model IDs when available."}
            temp_manifest = output / "manifest.json.tmp"
            temp_manifest.write_text(json.dumps(manifest,indent=2)+"\n")
            temp_manifest.replace(manifest_path)
        path = output / "responses.jsonl"
        records = read_jsonl(path)
        specs = {t["trial_id"]:t for t in preflight["trials"]}
        done = set()
        for record in records:
            if record["trial_id"] in done or record["trial_id"] not in specs:
                raise ValueError("Duplicate or unknown trial in existing responses")
            if any(record.get(k) != v for k,v in specs[record["trial_id"]].items()):
                raise ValueError("Trial metadata differs from manifest")
            done.add(record["trial_id"])
        if any(fatal_error(r.get("error")) for r in records):
            raise RunAborted("Run contains a fatal provider failure. Fix the configuration and start a new output directory; failed trials are not silently skipped on resume.")
        # Replay the saved prompts and parsed responses before any further call.
        # The scorer already owns these rules; do not maintain a weaker copy here.
        from .scoring import validate_records
        validate_records(module,items,manifest,records)
        if len(done)<len(preflight['trials']):
            provider = provider or make_provider(config)
        by_id = {x["id"]:x for x in items}
        for trial in preflight["trials"]:
            if trial["trial_id"] in done:
                continue
            item = by_id[trial["item_id"]]
            messages, mapping = render(item,trial["wording"],trial["reverse"])
            if config.get("system_suffix"):
                messages[0]["content"] += "\n"+config["system_suffix"]
            started = time.monotonic()
            completion, error, attempts = None, None, 0
            for attempt in range(config["retries"]+1):
                attempts += 1
                try:
                    completion = provider.complete(messages,{"item":item,"mapping":mapping,"trial_id":trial["trial_id"]})
                    break
                except (urllib.error.URLError,TimeoutError,OSError,ValueError,KeyError,IndexError,TypeError) as exc:
                    # Never save response bodies or exception messages that may echo credentials.
                    code = exc.code if isinstance(exc,urllib.error.HTTPError) else None
                    error = {"type":type(exc).__name__,"http_status":code}
                    retryable = code in {408,429,500,502,503,504} or (code is None and isinstance(exc,(urllib.error.URLError,TimeoutError,OSError)))
                    if not retryable or attempt == config["retries"]:
                        break
                    time.sleep(min(2**attempt,8))
            record = trial | {"prompt_sha256":digest(messages),"attempts":attempts,"elapsed_seconds":round(time.monotonic()-started,4),"timestamp":datetime.now(timezone.utc).isoformat()}
            if completion:
                record.update(raw=completion.text,usage=completion.usage,resolved_model=completion.model,error=None)
                record.update(parse_response(completion.text,mapping))
            else:
                record.update(raw=None,usage={},resolved_model=config["model"],error=error,status="error",choice=None,reason=None)
            with path.open("a") as handle:
                handle.write(canonical(record)+"\n")
                handle.flush()
                os.fsync(handle.fileno())
            records.append(record)
            if fatal_error(error) and completion is None:
                from .study_io import atomic_json
                atomic_json(output/"execution-status.json",{"status":"aborted","reason":"fatal_provider_error","error":error,"recorded_trials":len(records),"planned_trials":len(preflight["trials"]),"resume":"Start a new directory after fixing the provider configuration."})
                raise RunAborted(f"Run stopped after permanent provider failure (HTTP {error['http_status']}); records preserved.")
            if progress:
                progress(len(records),len(preflight["trials"]))
            if config["min_interval_seconds"]:
                time.sleep(config["min_interval_seconds"])
        from .study_io import atomic_json
        atomic_json(output/"execution-status.json",{"status":"complete","recorded_trials":len(records),"planned_trials":len(preflight["trials"])})
        return manifest, records
    finally:
        lock.unlink(missing_ok=True)
