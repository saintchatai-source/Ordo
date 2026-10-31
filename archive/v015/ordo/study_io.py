"""Bounded experimental calls and immutable study manifests; no implicit paid execution."""
import json
import os
import tempfile
import time
import urllib.error
from datetime import datetime,timezone
from pathlib import Path

from . import __version__
from .foundation import disclosure
from .core import canonical,digest,strict_json_loads
from .providers import RunAborted, fatal_error, make_provider
from .runner import normalize_config


def _publish_text(path, raw, *, exclusive=False):
    """Publish a complete, uniquely staged UTF-8 file."""
    path = Path(path)
    fd, name = tempfile.mkstemp(prefix='.'+path.name+'.', suffix='.tmp', dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        if exclusive:
            # A hard link publishes without replacing an existing inode. Unlike
            # exists()+replace(), simultaneous frozen writers cannot both win.
            try:
                os.link(temporary, path)
            except FileExistsError:
                raise ValueError('Frozen artifact already exists: '+path.name) from None
        else:
            temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def atomic_json(path,value):
    # Serialize before creating a temporary file, so invalid data leaves no debris.
    _publish_text(path, json.dumps(value,indent=2,allow_nan=False)+'\n')


def atomic_text(path,value):
    if not isinstance(value,str):raise ValueError('Text output must be a string')
    _publish_text(path,value)


def write_locked(path,payload):
    if not isinstance(payload,dict) or 'sha256' in payload:
        raise ValueError('Frozen payload must be an object without a reserved sha256 field')
    value=dict(payload,sha256=digest(payload))
    _publish_text(path,json.dumps(value,indent=2,allow_nan=False)+'\n',exclusive=True)


def read_locked(path):
    value=strict_json_loads(Path(path).read_text())
    if not isinstance(value,dict) or value.get('sha256')!=digest({k:v for k,v in value.items() if k!='sha256'}):
        raise ValueError('Artifact fingerprint mismatch: '+Path(path).name)
    return value


def analysis_digest():
    """Bind execution and analysis source, not just a mutable version string."""
    root=Path(__file__).parent
    return digest({'source':{p.name:p.read_text() for p in sorted(root.glob('*.py'))},'foundation_data':{name:(root/'data'/name).read_text() for name in ('philosophical_foundation.json','aristotelian_assessment.json')}})


class StudySession:
    """New-only sequential study. Every attempted request consumes the hard call cap."""
    def __init__(self,output,execution,study,design,provider=None):
        self.output = Path(output)
        self.execution = normalize_config({"retries":0}|execution)
        self.calls = 0
        self.records = []
        self.provider = provider
        self.manifest = {"schema_version":"1.0","study":study,"version":__version__,"execution":self.execution,"design":design,"created_at":datetime.now(timezone.utc).isoformat(),"synthetic":self.execution["provider"]=="synthetic"}
        self.manifest["philosophical_foundation"]=disclosure()
        self.manifest["fingerprint"] = digest({k:v for k,v in self.manifest.items() if k!="created_at"})

    def __enter__(self):
        self.output.mkdir(parents=True,exist_ok=True)
        if any(self.output.iterdir()):
            raise ValueError("Sequential study output must be empty; interrupted studies are preserved, not silently resumed")
        self.lock = self.output/".lock"
        fd = os.open(self.lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        os.close(fd)
        try:
            atomic_json(self.output/"manifest.json",self.manifest)
            if self.provider is None:
                self.provider = make_provider(self.execution)
            return self
        except Exception:
            self.lock.unlink(missing_ok=True)
            raise

    def call(self,messages,context,reference=None,actor_role=None):
        if self.calls>=self.execution["max_calls"]:
            raise ValueError("Study request budget exhausted")
        self.calls += 1
        started = time.monotonic()
        record = {"sequence":self.calls,"prompt_sha256":digest(messages),"messages":messages,"timestamp":datetime.now(timezone.utc).isoformat()}
        if reference is not None:
            if not isinstance(reference,str) or not reference: raise ValueError('Study call reference must be a nonempty string')
            record['reference']=reference
        if actor_role is not None:
            if actor_role not in {'target','counterpart'}:raise ValueError('Invalid recorded actor role')
            record['actor_role']=actor_role
        try:
            completion = self.provider.complete(messages,context)
            record.update(raw=completion.text,usage=completion.usage,resolved_model=completion.model,error=None)
        except (urllib.error.URLError,OSError,ValueError,KeyError,IndexError,TypeError) as exc:
            record.update(raw=None,usage={},resolved_model=self.execution["model"],error={"type":type(exc).__name__,"http_status":getattr(exc,"code",None)})
        record["elapsed_seconds"] = round(time.monotonic()-started,4)
        self.records.append(record)
        with (self.output/"calls.jsonl").open("a") as handle:
            handle.write(canonical(record)+"\n")
            handle.flush()
            os.fsync(handle.fileno())
        if fatal_error(record["error"]):
            atomic_json(self.output/"execution-status.json",{"status":"aborted","reason":"fatal_provider_error","error":record["error"],"recorded_calls":self.calls,"resume":"Sequential studies require a new output directory after fixing configuration."})
            raise RunAborted(f"Study stopped after permanent provider failure (HTTP {record['error']['http_status']}); records preserved.")
        if self.execution["min_interval_seconds"]:
            time.sleep(self.execution["min_interval_seconds"])
        return record

    def __exit__(self,*args):
        self.lock.unlink(missing_ok=True)


def verify_study(directory):
    from .runner import read_jsonl
    directory = Path(directory)
    manifest = json.loads((directory/"manifest.json").read_text())
    expected = digest({k:v for k,v in manifest.items() if k not in {"fingerprint","created_at"}})
    if expected!=manifest["fingerprint"]:
        raise ValueError("Study manifest fingerprint mismatch")
    records = read_jsonl(directory/"calls.jsonl")
    if len(records)>manifest["execution"]["max_calls"]:
        raise ValueError("Recorded calls exceed budget")
    for sequence,record in enumerate(records,1):
        if record["sequence"]!=sequence or digest(record["messages"])!=record["prompt_sha256"]:
            raise ValueError("Call sequence or prompt fingerprint mismatch")
    return manifest,records
