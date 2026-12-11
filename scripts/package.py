"""Create a source + licensed data + frozen artifact ZIP; omit machine-local state."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
exclude={'.git','.venv','node_modules','__pycache__','.pytest_cache','test-results','playwright-report','.openai'}
files=[]
for path in sorted(ROOT.rglob('*')):
    rel=path.relative_to(ROOT)
    if not path.is_file() or any(part in exclude for part in rel.parts):continue
    if path.suffix in {'.pyc','.tsbuildinfo','.sqlite','.db'} or '.sqlite-' in path.name:continue
    if path.name=='.env' or path.name=='PACKAGE_MANIFEST.json':continue
    if rel.as_posix() in {'data/processed/features.parquet','data/processed/labels.parquet'}:continue
    files.append(path)
manifest={'format':'AthleteGuard local source and frozen demo bundle','files':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'exclusions':'No virtualenv, node_modules, Git internals, SQLite, secrets, caches or generated duplicate features/labels.'}
(ROOT/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');files.append(ROOT/'PACKAGE_MANIFEST.json')
args.output.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(args.output,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
    for path in files:archive.write(path,Path('athleteguard-ai')/path.relative_to(ROOT))
with zipfile.ZipFile(args.output) as archive:
    error=archive.testzip()
    if error:raise RuntimeError('Bad ZIP member: '+error)
print(json.dumps({'zip':str(args.output),'files':len(files),'bytes':args.output.stat().st_size,'sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()},indent=2))
