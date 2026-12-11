# Leakage audit

- Endpoint labels are implemented in ml/endpoints.py, separate from features and Predictor. Serving does not load label files or held-out predictions. Only the explicit reveal route imports the offline label function.
- Feature calendar is daily, shifted one day, grouped by athlete and year. Baseline t-28..t-1; follow-up t+1..t+3. No backfill, interpolation, centered rolling, full-season normalization or fitted held-out preprocessing.
- Data source is date-only. Canonical availability is next midnight; online features additionally enforce availability timestamp. Unit tests mutate current/future and another athlete and verify identical earlier features.
- Imputation, missingness indicators, scaling and estimators fit only within development training folds/base-fit block. Calibration, conformalization and threshold-policy blocks disjoint with 7-day purges.
- TeamA 2021 and TeamB outcomes not used for choice. All labels were initially mechanically generated during schema development, but no held-out outcome values or statistics were inspected for tuning. The train command independently constructs labels only from TeamA 2020; final evaluation runs after artifact lock.
- Underlying source UUID overlap between TeamA/TeamB checked; zero overlaps found. Team, ID, date and season are metadata only, absent from feature schema.
- Exact source-session occurrences retained because no unique event identifiers exist; ambiguous equal sessions may distort load. Precomputed source ACWR/daily totals are unused; absent sessions remain null, not rest.
- Sandbox inputs use copied context only; persistent submissions timestamped now, never silently backdated into immutable source tables. Tests compare source file hash and profile before/after.
- Prediction snapshots are content-addressed by mode, athlete, cutoff, model and features. Outcome reveal validates the matching historical snapshot. Alert reviews do not mutate model state or outcomes.
- Source/model/config/protocol/split hashes checked at startup; package versions and feature/class order verified. Public API cannot upload executable artifacts or provide paths.
- Episode-based outcome sensitivity/lead time remains pending; only row sensitivity and transition-based strict alert episodes are measured. No implication of independent daily samples or clinical validity.
