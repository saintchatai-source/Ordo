"""Local recovery archive of source and public artifacts; never edits Git history."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

ROOT=Path(__file__).resolve().parents[1]
TOPS=('ordo','tests','scripts','docs','examples','handoff','.github','archive')
EXCLUDE={'__pycache__','.venv','.git','build','dist','.DS_Store'}


def create(output):
    output=Path(output).resolve();manifest=output.with_suffix(output.suffix+'.json')
    if output.exists() or manifest.exists():raise ValueError('Checkpoint output must be new')
    output.parent.mkdir(parents=True,exist_ok=True)
    files=[]
    for top in TOPS:
        for path in (ROOT/top).rglob('*'):
            if (not path.is_file() or path.is_symlink() or path.resolve() in {output,manifest}
                or any(part in EXCLUDE or part.startswith('.env') or part.endswith('.egg-info') for part in path.relative_to(ROOT).parts)):
                continue
            files.append(path)
    files += [ROOT/n for n in ('README.md','LICENSE','pyproject.toml','.gitignore','DECISIONS.md')]
    # Preserve matching wheels for the ignored development archives without
    # copying gigabytes of raw exploratory runs.
    files += list((ROOT/'runs').rglob('*.whl'))
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(files))}
    with tarfile.open(output,'w:gz') as archive:
        for name in hashes:archive.add(ROOT/name,arcname=name,recursive=False)
    value={'scope':'Source, docs, tests, public examples, handoff packets and matching development wheels.',
           'excluded':'Git metadata, environment files, caches, and bulk ignored exploratory run logs.',
           'archive_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'files':hashes,
           'git_commit_created':False,'off_device_backup':False}
    manifest.write_text(json.dumps(value,indent=2)+'\n')
    return verify(output)


def verify(output):
    output=Path(output);value=json.loads(output.with_suffix(output.suffix+'.json').read_text())
    if hashlib.sha256(output.read_bytes()).hexdigest()!=value['archive_sha256']:raise ValueError('Archive checksum mismatch')
    with tarfile.open(output,'r:gz') as archive:
        members=archive.getmembers()
        if {m.name for m in members}!=set(value['files']):raise ValueError('Archive contents differ from manifest')
        for member in members:
            if not member.isfile() or hashlib.sha256(archive.extractfile(member).read()).hexdigest()!=value['files'][member.name]:
                raise ValueError('Checkpoint file checksum mismatch: '+member.name)
    return {'status':'verified','archive':str(output.resolve()),'files':len(value['files']),'sha256':value['archive_sha256']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--verify',action='store_true')
    args=parser.parse_args();print(json.dumps(verify(args.output) if args.verify else create(args.output),indent=2))
