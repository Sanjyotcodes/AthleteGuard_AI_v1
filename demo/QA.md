# Verification record

## Executed

- Python 3.11.18 / Node 24.22.3, Linux x86_64.
- Official subjective.zip downloaded; MD5 exactly matches Zenodo record 10033832. SHA-256 recorded.
- `python -m ml.data_loader`: real normalized import, actual source counts and audit generated.
- `python -m ml.train`: real LR and XGBoost comparisons; calibrated XGBoost champion; MAPIE LAC; SHAP reconstruction; immutable artifact lock.
- `python -m ml.evaluate`: locked TeamA 2021 / TeamB evaluations, baseline comparisons and 100 athlete-cluster bootstrap replicates per cohort. Targets unmet, retained honestly.
- `python -m ml.stress`: real 10/30/50% historical wellness-report removal, original labels fixed and model not retrained.
- `python -m pytest -q`: 27 tests passed, including future/other-athlete invariance, cutoff behavior, calendar gaps, unknown outcomes, zero variance/denominators, source-session aggregation, quality gates, batch/API and serialization parity, SHAP reconstruction, API validation, model-unavailable 503, trust-layer failure fallback, sandbox sensitivity/isolation, saved reviews and immutable explicit outcome reveal. XML report in this directory.
- `npm run build`: TypeScript checking and production Vite build passed. One size advisory for the chart-containing JavaScript chunk; gzip size approximately 185 KB.
- A fresh Python 3.11 virtual environment installed all requirements-lock.txt packages from the local package cache with `uv pip install --offline` successfully.
- API health/profile/squad smoke passed with real artifacts. Fresh extracted startup and timing results are recorded separately in startup-check.json when present.

## Not executed / environment limit

Managed browser preview was attempted after configuring the Python server adapter. The application command passed argument setup, but the platform relay repeatedly timed out opening browser port 4173, including after initializing the shared browser. No browser route became available. No browser screenshots or Playwright success are claimed. The CUA check established desktop availability only. Browser suite provided in frontend/e2e; not executed here.

Windows and macOS startup were not run in this Linux environment. PowerShell paths avoid activation and execution-policy changes. The Python startup script is cross-platform.

## Manual local browser checklist

1. Launch using README. Health at /api/v1/health should report dataset_ready and model_ready true. No runtime network/download required.
2. On Team A / 2021-08-15, expect 25 scoped athletes: 0 Alert, 16 Watch, 4 Routine, 5 Insufficient Data with this locked bundle. Verify values against /api/v1/squad, not screenshots.
3. Search/filter/sort roster; export CSV; open a scored athlete. Check history stops before the cutoff, raw missing values remain gaps, AI tab explains actual log-odds and the calibrated probability separately.
4. Run what-if at readiness 1 versus 10; verify distinct real outputs or honest abstention. Save a current sandbox check-in; confirm actual submission time and next-morning shifted context. Original historical profile remains unchanged.
5. Save a review note and reload. It persists without changing status/probability. Switch to Alert-only: this locked held-out model has no strict Alerts; no fake case should appear.
6. In replay, future observations are hidden until Reveal. Change date/athlete: prior revealed outcome must clear. Missing follow-up can yield unknown, never a forced negative.
7. Model lab shows measured performance, baseline coverage, actual uncertainty, stress tests, unmet target and pending research. Dataset page shows attribution and discrepancies.
8. Check 1440px desktop and 390px mobile. Tables may scroll inside their panel, but the page should not overflow horizontally. Test keyboard tab/enter navigation, visible focus, accessible form labels, mobile menu and OS reduced-motion preference. Check developer console for runtime errors.
9. On a separate copy remove model artifacts: health/model errors must be explicit and numeric risk must not appear. Do not remove bundled originals without a backup.
