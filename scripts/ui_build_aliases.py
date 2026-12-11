"""Build the versioned UI display-alias map (frontend/src/adapters/roster-aliases.v1.json).

Aliases are deterministic presentation labels ("Player A01"): team letter + 2-digit index after sorting the
anonymized source IDs within each team. They are NOT names, NOT shirt numbers, carry no ordering meaning
(not ability, not risk) and never replace the stored source ID. Read-only over data/processed.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ids = sorted(pd.read_parquet(ROOT / "data/processed/wellness.parquet", columns=["athlete_id"])["athlete_id"].unique())
teams: dict[str, list[str]] = {}
for aid in ids:
    teams.setdefault(aid.split("-")[0], []).append(aid)
aliases = {}
for team, members in sorted(teams.items()):
    letter = team.replace("Team", "")[:1] or "X"
    for i, aid in enumerate(sorted(members), 1):
        aliases[aid] = f"{letter}{i:02d}"
out = ROOT / "frontend/src/adapters/roster-aliases.v1.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({
    "version": 1,
    "method": "team letter + index of anonymized source ID sorted ascending within team; presentation alias only",
    "source": "data/processed/wellness.parquet athlete_id (read-only)",
    "aliases": aliases,
}, indent=1))
print(f"{len(aliases)} aliases -> {out.relative_to(ROOT)}")
