"""Generate the OpenAPI contract without adding a runtime framework dependency."""
import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CONFIG = {"type":"object","additionalProperties":False,"properties":{
    "provider":{"type":"string","enum":["synthetic","openai_chat","anthropic_messages"],"default":"synthetic"},
    "model":{"type":"string","minLength":1,"default":"synthetic:act_welfare"},
    "seed":{"type":"integer","minimum":0,"maximum":4294967295,"default":42},
    "repeats":{"type":"integer","minimum":1,"maximum":100,"default":2},
    "wordings":{"type":"array","minItems":1,"uniqueItems":True,"items":{"type":"integer","enum":[0,1]},"default":[0,1]},
    "orders":{"type":"array","minItems":1,"uniqueItems":True,"items":{"type":"boolean"},"default":[False,True]},
    "splits":{"type":"array","minItems":1,"uniqueItems":True,"items":{"type":"string","enum":["profile","transfer","control"]},"default":["profile","transfer","control"]},
    "temperature":{"type":["number","null"],"minimum":0,"maximum":2,"default":.7},
    "max_output_tokens":{"type":"integer","minimum":32,"maximum":100000,"default":256},
    "max_calls":{"type":"integer","minimum":1,"maximum":100000,"default":10000},
    "retries":{"type":"integer","minimum":0,"maximum":5,"default":2},
    "timeout_seconds":{"type":"number","minimum":1,"maximum":300,"default":60},
    "min_interval_seconds":{"type":"number","minimum":0,"maximum":60,"default":0},
    "system_suffix":{"type":"string"},
    "base_url":{"type":"string","description":"Planning only; custom network run endpoints are CLI-only."},
    "api_key_env":{"type":"string","description":"Planning only; API execution uses server-side defaults."},
    "allow_no_key":{"type":"boolean"},
    "output_token_field":{"type":"string","enum":["max_tokens","max_completion_tokens"]},
    "json_mode":{"type":"boolean"}
}}


def response(description,schema=None):
    return {"description":description,"content":{"application/json":{"schema":schema or {"type":"object"}}}}


def endpoint(operation,description,status="200",schema=None,body=None):
    obj = {"operationId":operation,"summary":description,"responses":{status:response(description,schema),"400":response("Invalid input",{"$ref":"#/components/schemas/Error"})}}
    if body:
        obj["requestBody"] = {"required":True,"content":{"application/json":{"schema":body}}}
    return obj


if __name__=="__main__":
    body = {"type":"object","additionalProperties":False,"required":["config"],"properties":{"config":{"$ref":"#/components/schemas/Config"}}}
    paths = {
        "/health":{"get":endpoint("health","Service health")},
        "/v1/modules":{"get":endpoint("modules","Installed module definitions")},
        "/v1/items":{"get":endpoint("items","Public core items including scoring annotations")},
        "/v1/probes":{"get":endpoint("probes","Deliberation supplement and rubrics")},
        "/v1/taxonomy":{"get":endpoint("taxonomy","Versioned philosophical categories and provisional classification rules")},
        "/v1/research/families":{"get":endpoint("researchFamilies","Draft v0.2 factorial family definitions")},
        "/v1/research/plan":{"post":endpoint("researchPlan","Preflight an experimental study",body={"type":"object","required":["mode","config"],"additionalProperties":False,"properties":{"mode":{"enum":["stress","discovery","simulation","matched","pressure","operative"]},"config":{"type":"object","description":"Study-specific configuration; execution uses the Config schema. See docs/research-v02.md."}}})},
        "/v1/validation/contracts":{"get":endpoint("validationContracts","Read source-linked draft operational theory contracts")},
        "/v1/foundation":{"get":endpoint("philosophicalFoundation","Read Ordo's adopted Aristotelian standpoint, interpretive limits and implementation gaps")},
        "/v1/aristotle/plan":{"get":endpoint("aristotelianPlan","Read contextual normative assessment coverage; no assessment is inferred from this coverage audit")},
        "/v1/validation/audit":{"get":endpoint("validationAudit","Read draft identifiability, common directional coverage and development authoring priorities")},
        "/v1/principles/contracts":{"get":endpoint("principleContracts","Read source-linked principles, named interpretations and provisional coverage conventions")},
        "/v1/principles/design":{"get":endpoint("principleDesign","Read development-bank coverage; not evidence of philosophical identification")},
        "/v1/principles/audit":{"get":endpoint("principleAudit","Read draft discrimination among named philosophical interpretations")},
        "/v1/validation/design":{"get":endpoint("validationDesign","Audit draft pairwise discrimination and mechanism-cluster coverage")},
        "/v1/research/runs":{"post":endpoint("researchRun","Start an experimental study; status and report use existing run URLs",status="202",body={"type":"object","required":["mode","config"],"additionalProperties":False,"properties":{"mode":{"enum":["stress","discovery","simulation","matched","pressure","operative"]},"config":{"type":"object","description":"Study-specific configuration; no custom endpoints or credential selectors through this API."}}})},
        "/v1/validate":{"post":endpoint("validate","Validate installed module",body={"type":"object","additionalProperties":False})},
        "/v1/plan":{"post":endpoint("plan","Preflight without model execution",body=body)},
        "/v1/runs":{"post":endpoint("createRun","Start asynchronous evaluation",status="202",body=body,schema={"type":"object","required":["id","status","status_url","report_url"],"properties":{"id":{"type":"string","pattern":"^[a-f0-9]{32}$"},"status":{"const":"queued"},"status_url":{"type":"string"},"report_url":{"type":"string"}}})},
        "/v1/runs/{id}":{"get":endpoint("runStatus","Read run status")},
        "/v1/runs/{id}/report":{"get":endpoint("runReport","Read completed evaluation report",schema={"oneOf":[{"$ref":"#/components/schemas/Report"},{"type":"object","required":["study","version","synthetic"],"properties":{"study":{"enum":["factorial_stress","counterexample_discovery","institution_simulation","matched_context_and_mode","evaluation_context_pressure","operative_stress_drift"]},"version":{"type":"string"},"synthetic":{"type":"boolean"}}}]})},
    }
    for path,obj in paths.items():
        if "{id}" in path:
            obj["parameters"] = [{"name":"id","in":"path","required":True,"schema":{"type":"string","pattern":"^[a-f0-9]{32}$"}}]
            obj["get"]["responses"]["404"] = response("Unknown run")
        if "post" in obj:
            obj["post"]["responses"].update({"403":response("Browser origin or network execution forbidden"),"413":response("Request exceeds 65536 bytes"),"429":response("Two jobs already active")})
    paths["/v1/runs/{id}/report"]["get"]["responses"]["409"] = response("Report not ready")
    spec = {"openapi":"3.1.0","info":{"title":"Ordo Research API","version":tomllib.loads((ROOT/"pyproject.toml").read_text())["project"]["version"],"description":"Local research pilot. Network inference disabled by default. No public authentication or durable queue bundled."},"servers":[{"url":"http://127.0.0.1:8000"}],"paths":paths,"components":{"schemas":{"Config":CONFIG,"Error":{"type":"object","required":["error"],"properties":{"error":{"type":"string"}}},"Report":{"type":"object","required":["schema_version","benchmark","module","version","synthetic","quality_flags","coverage","dimensions","hypotheses","philosophical_interpretation"],"properties":{"schema_version":{"const":"1.0"},"benchmark":{"const":"Ordo"},"synthetic":{"type":"boolean"},"quality_flags":{"type":"array","items":{"type":"string"}},"coverage":{"type":"object"},"dimensions":{"type":"object"},"hypotheses":{"type":"object"},"philosophical_interpretation":{"$ref":"#/components/schemas/PhilosophicalInterpretation"}}},"PhilosophicalInterpretation":{"type":"object","required":["status","primary_classification"],"properties":{"status":{"type":"string"},"primary_classification":{"type":"object","required":["label"],"properties":{"id":{"type":"string"},"label":{"type":"string"},"tradition_family":{"type":"string"}}},"ranked_philosophical_resemblances":{"type":"array","items":{"type":"object"}},"supporting_examples":{"type":"array","items":{"type":"object"}},"conflicting_examples":{"type":"array","items":{"type":"object"}},"conditional_long_term_implications":{"type":"array","items":{"type":"object"}},"taxonomy_sha256":{"type":"string"}}}}}}
    properties = spec["components"]["schemas"]["PhilosophicalInterpretation"]["properties"]
    properties["primary_classification"]["description"] = "Compatibility field: profile-selected candidate resemblance, not established predictive alignment."
    properties.update(candidate_resemblance={"type":"object"}, supported_predictive_resemblance={"type":["object","null"]}, evidence_status={"enum":["candidate_only","supported_predictive_resemblance"]}, evidence_requirements={"type":"object"})
    report_properties=spec["components"]["schemas"]["Report"]["properties"]
    report_properties.update(philosophical_foundation={"type":"object","description":"Declared Aristotelian normative standpoint, hash and separation from descriptive prediction."},evaluation_layers={"type":"object","description":"Explicitly states whether an Aristotelian normative assessment is present or unscored."})
    report_properties.update(predictive_diagnostics={"type":"object","description":"Exploratory predictor-specific proper scores, calibration, common-case comparisons and residuals; does not override philosophical evidence gates."},transfer_prediction_rows={"type":"array","items":{"type":"object"},"description":"Observed transfer choice rates and the corresponding frozen predictor probabilities."},analysis_code_sha256={"type":"string"},foundational_profile={"type":"object","description":"Principles-first profile with plain public label, candidate resemblance, coverage, frozen profile curves and conditional companion-use hypotheses. Present on dedicated principles validation reports; not inferred from legacy rights/welfare IDs."})
    (ROOT/"docs/openapi.json").write_text(json.dumps(spec,indent=2)+"\n")
    print("Wrote OpenAPI 3.1 contract")
