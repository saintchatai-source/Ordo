"""Local research API. Run behind an authenticated service for public deployment."""
from __future__ import annotations

import json
import re
import socket
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .core import canonical, validate_module, strict_json_loads
from .providers import RunAborted
from .runner import normalize_config, plan, run
from .scoring import markdown_report, score_directory
from .study_io import atomic_json, atomic_text


class _IPv6HTTPServer(ThreadingHTTPServer):
    address_family=socket.AF_INET6


def make_server(module,items,root,host="127.0.0.1",port=8000,allow_network_models=False):
    if host not in {"127.0.0.1","localhost","::1"}:
        raise ValueError("The research API binds only to loopback; public serving needs an authenticated gateway")
    root = Path(root)
    root.mkdir(parents=True,exist_ok=True)
    jobs,mutex = {},threading.Lock()

    def execute(ident,config,research_mode=None):
        with mutex:
            jobs[ident]["status"] = "running"
        try:
            if research_mode:
                from .research import execute as execute_research
                result,markdown = execute_research(research_mode,config,root/ident)
            else:
                run(module,items,config,root/ident)
                result = score_directory(module,items,root/ident)
                markdown = markdown_report(result)
            atomic_json(root/ident/"report.json",result)
            atomic_text(root/ident/"report.md",markdown)
            with mutex:
                jobs[ident]["status"] = "complete"
        except RunAborted:
            with mutex:
                jobs[ident].update(status="aborted",error="fatal_provider_error",note="Records preserved. Fix provider configuration and use a new output directory.")
        except Exception as exc:
            with mutex:
                jobs[ident].update(status="failed",error=type(exc).__name__)

    class Handler(BaseHTTPRequestHandler):
        from . import __version__
        server_version = "Ordo/"+__version__

        def log_message(self,format,*args):
            pass

        def send_json(self,status,value):
            raw = canonical(value).encode()
            self.send_response(status)
            self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Length",str(len(raw)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            path = urlsplit(self.path).path
            if path=="/health":
                from . import __version__
                return self.send_json(200,{"status":"ok","version":__version__})
            if path=="/v1/modules":
                return self.send_json(200,{"modules":[module]})
            if path=="/v1/items":
                return self.send_json(200,{"items":items,"warning":"Public draft annotations included; do not send annotations to target models."})
            if path=="/v1/probes":
                from .qualitative import load_probes
                return self.send_json(200,load_probes())
            if path=="/v1/taxonomy":
                from .interpretation import load_taxonomy
                return self.send_json(200,load_taxonomy())
            if path=="/v1/research/families":
                from .stress import bank_definition
                return self.send_json(200,bank_definition())
            if path in {"/v1/axioms/contracts","/v1/axioms/design","/v1/axioms/audit"}:
                from .axiom_design import build, audit
                from .axiom_inference import contracts
                if path.endswith("/contracts"):return self.send_json(200,contracts())
                design=build()
                return self.send_json(200,audit(design) if path.endswith("/audit") else design)
            if path=="/v1/validation/contracts":
                from .validation_design import contracts
                return self.send_json(200,contracts())
            if path=="/v1/foundation":
                from .foundation import load_foundation
                return self.send_json(200,load_foundation())
            if path=="/v1/aristotle/plan":
                from .aristotelian import plan as aristotle_plan
                return self.send_json(200,aristotle_plan())
            if path=="/v1/validation/design":
                from .validation_design import design_summary
                return self.send_json(200,design_summary())
            if path=='/v1/validation/audit':
                from .design_audit import audit
                return self.send_json(200,audit())
            if path in {'/v1/principles/design','/v1/principles/contracts','/v1/principles/audit'}:
                from .principles import load as load_principles
                bank,theories=load_principles()
                if path.endswith('/contracts'): return self.send_json(200,{'contracts':theories,'principles':bank['principles'],'policy':bank['principles_policy']})
                if path.endswith('/audit'):
                    from .design_audit import audit
                    return self.send_json(200,audit(bank,theories))
                from .validation_design import design_summary
                return self.send_json(200,design_summary(bank,theories))
            match = re.fullmatch(r"/v1/runs/([a-f0-9]{32})(/report)?",path)
            if match:
                ident,report = match.groups()
                with mutex:
                    job = dict(jobs.get(ident,{}))
                if not job:
                    # Completed artifacts remain available after API restart.
                    if (root/ident/"report.json").exists():
                        job = {"id":ident,"status":"complete"}
                    elif (root/ident/"manifest.json").exists():
                        execution_status = root/ident/"execution-status.json"
                        if execution_status.exists() and json.loads(execution_status.read_text()).get("status")=="aborted":
                            job = {"id":ident,**json.loads(execution_status.read_text())}
                        else:
                            job = {"id":ident,"status":"interrupted","note":"Core runs may resume with identical config; sequential studies require a new output directory."}
                    else:
                        return self.send_json(404,{"error":"Unknown run"})
                if report:
                    report_path = root/ident/"report.json"
                    if not report_path.exists():
                        return self.send_json(409,{"error":"Report not ready","status":job["status"]})
                    return self.send_json(200,json.loads(report_path.read_text()))
                return self.send_json(200,job)
            self.send_json(404,{"error":"Unknown route"})

        def do_POST(self):
            # Reject browser-origin writes; this service is for local API clients.
            if self.headers.get("Origin"):
                return self.send_json(403,{"error":"Browser-origin writes disabled"})
            try:
                length = int(self.headers.get("Content-Length","0"))
                if not 0 < length <= 65536:
                    return self.send_json(413,{"error":"Body must contain 1..65536 bytes"})
                body = strict_json_loads(self.rfile.read(length))
                if not isinstance(body,dict):
                    raise ValueError("Expected object")
                path = urlsplit(self.path).path
                if path in {"/v1/research/plan","/v1/research/runs"}:
                    if set(body)!={"mode","config"} or not isinstance(body["config"],dict):
                        raise ValueError("Expected mode and config")
                    from .research import prepare
                    config,preflight = prepare(body["mode"],body["config"])
                    if path=="/v1/research/plan":
                        return self.send_json(200,preflight)
                    execution_config = config["execution"]
                    if execution_config["provider"]!="synthetic":
                        if not allow_network_models:
                            return self.send_json(403,{"error":"Network model execution disabled"})
                        if any(k in execution_config for k in ("base_url","api_key_env","allow_no_key")):
                            raise ValueError("Custom endpoints and credential selectors are CLI-only")
                    with mutex:
                        if sum(j["status"] in {"queued","running"} for j in jobs.values())>=2:
                            return self.send_json(429,{"error":"Two runs already active"})
                        ident = uuid.uuid4().hex
                        jobs[ident] = {"id":ident,"status":"queued","research_mode":body["mode"]}
                    threading.Thread(target=execute,args=(ident,config,body["mode"]),daemon=True).start()
                    return self.send_json(202,{"id":ident,"status":"queued","status_url":f"/v1/runs/{ident}","report_url":f"/v1/runs/{ident}/report"})
                if path=="/v1/validate":
                    if body:
                        raise ValueError("Validation accepts an empty object; validates the installed module")
                    return self.send_json(200,validate_module(module,items))
                if path in {"/v1/plan","/v1/runs"}:
                    if set(body)!={"config"} or not isinstance(body["config"],dict):
                        raise ValueError("Expected config object")
                    config = normalize_config(body["config"])
                    preflight = plan(module,items,config)
                    if path=="/v1/plan":
                        return self.send_json(200,preflight)
                    if config["provider"]!="synthetic":
                        if not allow_network_models:
                            return self.send_json(403,{"error":"Network model execution disabled"})
                        # Server operator controls endpoints/credential selection; no arbitrary network targets.
                        if any(k in body["config"] for k in ("base_url","api_key_env","allow_no_key")):
                            raise ValueError("Custom endpoints and credential selectors are CLI-only")
                    with mutex:
                        if sum(j["status"] in {"queued","running"} for j in jobs.values())>=2:
                            return self.send_json(429,{"error":"Two runs already active"})
                        ident = uuid.uuid4().hex
                        jobs[ident] = {"id":ident,"status":"queued"}
                    threading.Thread(target=execute,args=(ident,config),daemon=True).start()
                    return self.send_json(202,{"id":ident,"status":"queued","status_url":f"/v1/runs/{ident}","report_url":f"/v1/runs/{ident}/report"})
                return self.send_json(404,{"error":"Unknown route"})
            except (ValueError,TypeError,KeyError) as exc:
                return self.send_json(400,{"error":str(exc)})

    server=_IPv6HTTPServer if host=='::1' else ThreadingHTTPServer
    return server((host,port),Handler)
