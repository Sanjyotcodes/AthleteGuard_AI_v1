"""Hash the protected scientific inputs/artifacts so UI work can prove it did not touch them.

Usage:
  python scripts/ui_protect_hashes.py write  docs/ui/baseline/protected_hashes.json
  python scripts/ui_protect_hashes.py verify docs/ui/baseline/protected_hashes.json

Covers data/raw, data/processed, models/trained, configs/football.yaml,
research/endpoint_protocol.md and locked evaluation artifacts in research/ (incl. results/).
Explicitly EXCLUDES the writable SQLite database(s) and any *-journal / *-wal files,
because sandbox check-ins and staff reviews legitimately write to them.
Read-only: this script never modifies the files it hashes.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTECTED = [
    "data/raw",
    "data/processed",
    "models/trained",
    "configs/football.yaml",
    "research",
    "ml",
    "backend",
    "requirements-lock.txt",
]
EXCLUDE_SUFFIXES = (".sqlite", ".sqlite3", ".sqlite-journal", ".sqlite-wal", ".sqlite-shm", ".pyc")
EXCLUDE_DIRS = {"__pycache__"}


def files():
    for entry in PROTECTED:
        p = ROOT / entry
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not f.name.endswith(EXCLUDE_SUFFIXES) and not (set(f.parts) & EXCLUDE_DIRS):
                    yield f


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot():
    return {f.relative_to(ROOT).as_posix(): digest(f) for f in files()}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in {"write", "verify"}:
        raise SystemExit(__doc__)
    target = Path(sys.argv[2])
    current = snapshot()
    if sys.argv[1] == "write":
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"excluded": list(EXCLUDE_SUFFIXES), "files": current}, indent=1))
        print(f"wrote {len(current)} hashes to {target}")
        return
    saved = json.loads(target.read_text())["files"]
    changed = sorted(k for k in saved if current.get(k) != saved[k])
    added = sorted(set(current) - set(saved))
    removed = sorted(set(saved) - set(current))
    print(json.dumps({"checked": len(saved), "changed": changed, "added": added, "removed": removed}, indent=1))
    if changed or removed or added:
        raise SystemExit(1)
    print("PROTECTED FILES UNCHANGED")


if __name__ == "__main__":
    main()
