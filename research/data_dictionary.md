# Verified SoccerMon data dictionary

Source: https://zenodo.org/records/10033832 ; descriptor https://doi.org/10.1038/s41597-024-03386-x ; Figure 2 and Table 1 inspected. Official loader inspected at https://github.com/simula/soccermon (reference only; not copied).

Wellness CSVs are date × 50 anonymized player columns. First column is date (%d.%m.%Y); player prefix encodes team. Missing cells remain null. Observed report means at least one wellness field present. Readiness quality uses readiness observations, stated explicitly.

| Field | Unit / meaning | Treatment |
|---|---|---|
| readiness | 1–10; 1 not ready, 10 most ready | Raw predictor and endpoint |
| fatigue | 1–5; 1 very tired, 5 very fresh (Figure 2) | Retain raw; fatigue_burden = 6 - raw |
| sleep_quality | 1–5; 1 insomnia, 5 excellent sleep (Figure 2) | Higher better |
| sleep_duration | Hours; actual archive 1–12 | No conversion needed; canonical sleep_duration_hours |
| soreness, stress, mood | Raw scores; actual archive 1–5 | Preserved for history, excluded from predictors until direction labels independently verified. Table 1 says stress 1–10 while body text and archive use 1–5; no invented harmonization. |
| session rpe | Perceived exertion, source 0–10 permitted for explicit rest | Validate range |
| duration | Minutes per source loader; nonnegative | load = rpe × duration |
| srpe | Provided session load | Compare against recomputation in audit |
| injury report | JSON location:severity; date only | Report, not independent onset or diagnosis |

Only session.json feeds workload. Source daily_load/weekly_load/ACWR summaries have ambiguous zero/missing semantics and are not used. Identical session values are retained because no unique event ID/time exists; this may duplicate workload and is a limitation. Explicit zero-load sessions differ from absent days (null). Aggregation records session count and incomplete components. Source sessions and injury reports retained in processed tables for audit. No raw archive extraction. Calendar merges enforce unique keys.

Actual counts/ranges, hashes, missingness and discrepancies are generated in data_audit.json and data_manifest.json. Published aggregate counts are not substituted for imported counts. Both team prefix and anonymized UUID are retained, never used as predictors.
