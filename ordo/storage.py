"""Atomic artifacts, append-only records and source fingerprints."""
import json
import os
import tempfile
from pathlib import Path
from .core import digest, strict_json_loads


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
    return digest({'source':{p.name:p.read_text() for p in sorted(root.glob('*.py'))},
                   'data':{p.name:p.read_text() for p in sorted((root/'data').glob('*.json'))}})


def read_jsonl(path, *, required=False):
    return list(iter_jsonl(path, required=required))


def iter_jsonl(path, *, required=False):
    """Stream potentially large activation journals without retaining all tensors."""
    path = Path(path)
    if not path.exists():
        if required:raise ValueError('JSONL input file missing: '+str(path))
        return
    try:
        with path.open(encoding='utf-8') as handle:
            for line in handle:
                if line.strip():
                    yield strict_json_loads(line)
    except ValueError as exc:
        raise ValueError("Malformed JSONL; preserve and repair an interrupted final line before resuming") from exc

