"""Capture / compare fixed team+date API snapshots for UI-change parity.

Usage (server must be running):
  python scripts/ui_api_snapshot.py capture http://127.0.0.1:8031 docs/ui/baseline/api_before.json
  python scripts/ui_api_snapshot.py compare docs/ui/baseline/api_before.json docs/ui/baseline/api_after.json

Uses only GET endpoints (read-only). Dynamic audit fields (timestamps, review
state written by browser tests) are removed before comparison; they are not predictions.
"""
import json
import sys
import urllib.request

CASES = [("TeamA", "2021-08-15"), ("TeamA", "2021-05-03"), ("TeamB", "2020-07-01"), ("TeamB", "2021-09-20")]
VOLATILE = {"created_at", "updated_at", "generated_at", "review", "server_time", "timestamp"}


def get(base, path):
    with urllib.request.urlopen(base + "/api/v1" + path, timeout=120) as r:
        return json.loads(r.read())


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in sorted(x.items()) if k not in VOLATILE}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def capture(base, out):
    snap = {"dataset": get(base, "/dataset"), "metrics": get(base, "/metrics"), "cases": {}}
    snap["dataset"].pop("dictionary", None)  # long text; hashed instead
    for team, day in CASES:
        q = f"?team_id={team}&as_of={day}"
        squad = get(base, "/squad" + q)
        alerts = get(base, "/alerts" + q)
        scored = [r for r in squad["rows"] if r["probability"] is not None][:3]
        unscored = [r for r in squad["rows"] if r["probability"] is None][:1]
        profiles = {r["athlete_id"]: get(base, f"/athletes/{r['athlete_id']}?as_of={day}") for r in scored + unscored}
        snap["cases"][f"{team}|{day}"] = {"squad": squad, "alerts": alerts, "profiles": profiles}
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(strip(snap), fh, indent=1, sort_keys=True)
    n = sum(len(c["squad"]["rows"]) for c in snap["cases"].values())
    print(f"captured {len(CASES)} team/date cases, {n} squad rows -> {out}")


def diff(a, b, path="", out=None):
    out = [] if out is None else out
    if type(a) is not type(b):
        out.append(f"{path}: type {type(a).__name__} != {type(b).__name__}")
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: missing on one side")
            else:
                diff(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out)
    elif a != b:
        out.append(f"{path}: {a!r} != {b!r}")
    return out


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in {"capture", "compare"}:
        raise SystemExit(__doc__)
    if sys.argv[1] == "capture":
        capture(sys.argv[2].rstrip("/"), sys.argv[3])
        return
    a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[2:4])
    d = diff(a, b)
    print(f"{len(d)} differences")
    for line in d[:50]:
        print(" ", line)
    if d:
        raise SystemExit(1)
    print("API PARITY: probabilities, statuses, quality, explanations, conformal sets and metrics identical")


if __name__ == "__main__":
    main()
