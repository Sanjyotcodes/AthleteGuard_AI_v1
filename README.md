# AthleteGuard AI

A local React + FastAPI research prototype for reviewing **future self-reported readiness decline over three days**. Built from real SoccerMon subjective data, with classical ML, sigmoid calibration, MAPIE classification sets, SHAP and explicit abstention. No paid API, API key, Claude Code, GitHub repository or cloud service is needed to run the included demo.

**Decision-support research prototype; not a diagnosis, medical clearance or prescription.** This implementation is functional, but the model did not achieve the research performance targets. Do not describe it as a validated medical or injury-warning system.

## Start on Windows / VS Code

1. Install **Python 3.11 (64-bit)** from python.org. VS Code and its Python extension are convenient but optional.
2. Extract the ZIP. Open the extracted `athleteguard-ai` folder in VS Code.
3. Open **Terminal → New Terminal**. Make sure the terminal is in the folder containing this README.
4. Run these PowerShell commands:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe scripts/start.py
```

Open **http://127.0.0.1:8000** in your browser. Stop with Ctrl+C.

No activation command or PowerShell execution-policy change is needed. The built frontend, original subjective ZIP, processed tables, locked model and real evaluation reports are included. **Node.js is not required just to run this bundled version.** The first dependency installation needs internet; normal startup, inference and replay then work offline.

If port 8000 is already occupied:

```powershell
.\.venv\Scripts\python.exe scripts/start.py --port 8010
```

Open `http://127.0.0.1:8010`. `scripts/start.ps1 -Port 8010` is also provided for environments that already allow local PowerShell scripts. The Python command is the simplest route.

## macOS / Linux

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python scripts/start.py
```

On macOS, XGBoost may require the official Homebrew `libomp` package. The shipped artifacts were trained and tested on Linux x86_64 / Python 3.11.18. Windows and macOS command paths are supplied; those operating systems were not available for execution here.

## What is included

- Squad overview, athlete history, AI-analysis tab, isolated check-in/what-if, saved review queue, season replay with explicit outcome reveal, model lab and dataset/methods pages.
- Official SoccerMon archive verified against Zenodo MD5 and SHA-256, canonical Parquet records and source audit. No invented player identities or statistics.
- Population/personalized logistic regression and CPU XGBoost comparison on two purged rolling-origin development folds. XGBoost selected using development only.
- Separate base-fit, sigmoid-calibration, MAPIE-conformalization and policy-selection blocks, all Team A 2020. Locked temporal Team A 2021 and external Team B evaluations.
- Real SHAP contributions in base-model log-odds, with reconstruction checks. They do not explain a causal effect or equal calibrated-probability changes.
- SQLite stores imported records, sandbox submissions, immutable prediction snapshots and staff review notes. It is created on first start and is not shipped with test notes.
- Frozen source/model hashes, reproducibility scripts, dependency locks, tests and honest research backlog.

## Measured results and limitations

The frozen model version is `ag-v1-95b2f2b9ee73`.

| Held-out cohort | Scored observed-outcome rows | AUROC | Average precision | Brier |
|---|---:|---:|---:|---:|
| Team A 2021 | 4,810 | 0.559748 | 0.449060 | 0.240575 |
| Team B 2020 | 1,850 | 0.570889 | 0.449275 | 0.229924 |
| Team B 2021 | 1,453 | 0.554294 | 0.472905 | 0.248317 |
| Team B combined | 3,303 | 0.564399 | 0.459731 | 0.238015 |

The target AUROC ≥0.70 was **not achieved**. The strict Alert policy was infeasible for the sensitivity/burden target during development and produced **zero strict Alerts** in these held-out cohorts. Watch, Routine and Insufficient Data are genuine outputs; a Watch queue is not evidence that the Alert target was met. Thresholds were not adjusted after testing to manufacture a successful demonstration.

`research/results/evaluation.json` contains full counts, unknown outcomes, abstention rates, calibration, baseline comparisons, actual conformal coverage and 100-replicate athlete-cluster bootstrap intervals. `missingness_stress.json` contains executed 10/30/50% wellness-report-removal tests with unchanged labels. Targets are stored separately from actual results. Source session duplication ambiguity, inferred membership windows and missing-follow-up selection are disclosed.

Injury prediction is intentionally disabled because no reliable negative ascertainment is available. Raw soreness/stress/mood are retained but excluded from predictors until source directions are independently resolved. Independent readiness-event episode sensitivity/lead-time aggregation, 100-refit SHAP stability, per-athlete calibration, decision curves and the full research manuscript remain pending. See `BUILD_STATUS.md` and `research/BACKLOG.md`.

## Data and attribution

SoccerMon by Midoglu et al. (2024), *Scientific Data*, DOI [10.1038/s41597-024-03386-x](https://doi.org/10.1038/s41597-024-03386-x). Dataset [Zenodo record 10033832](https://zenodo.org/records/10033832), DOI [10.5281/zenodo.10033832](https://doi.org/10.5281/zenodo.10033832), **CC BY 4.0**. Only `subjective.zip` is used; no GPS downloads. Attribution and transformation details are in `DATA_LICENSE.md` and `research/data_dictionary.md`.

Actual imported counts: 50 athletes, 17,008 wellness rows (16,997 readiness observations), 16,265 session records and 162 injury-report rows. They differ from publication headline counts; no aggregate was substituted. Anonymized IDs remain unchanged. This ZIP is a local transfer of licensed anonymized data; raw data and model binaries are ignored by Git by default.

## Development in VS Code

Install Node.js 24 LTS (tested 24.22.3; Vite requires a supported modern Node version). In one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In another:

```powershell
cd frontend
npm ci
npm run dev
```

Open the Vite address printed in that terminal, normally `http://localhost:5173`. `/api` proxies to localhost:8000. If using a different API port, set `$env:API_ORIGIN = "http://127.0.0.1:8010"` before `npm run dev`. For production frontend changes:

```powershell
cd frontend
npm run build
```

Restart `scripts/start.py` and use port 8000 again. API documentation: `http://127.0.0.1:8000/docs`. No external auth provider or API secret is used. Local-only demo: do not publicly expose the server without adding authentication/authorization and an appropriate privacy review.

## Offline stages and research reproduction

Run from the project root with the environment's Python:

```text
python -m ml.data_loader --download
python -m ml.train
python -m ml.evaluate
python -m ml.stress
python scripts/select_demo.py
```

**Do not run training over the bundled locked results.** `ml.train` intentionally refuses when a manifest exists, and `ml.evaluate` refuses to replace its saved report. Use a separate copy for a new experiment, preserve the original model/results elsewhere, and record a new protocol/version before fitting. The loader downloads only if the official archive is absent. API requests never train or download anything. If Git is available at training, the commit is recorded; source, protocol, split, config and artifact hashes remain available without Git. A repository is optional; you can create one later.

Keep `requirements-lock.txt` versions when using the bundled model; serving rejects mismatched core package versions and altered locked inputs. CPU XGBoost 3.0.5 is used: 3.1.2 was incompatible with SHAP 0.49.1 during development. For Linux the `xgboost-cpu` package avoids unnecessary GPU libraries; Windows/macOS use the same-version `xgboost` package.

## Testing

```powershell
.\.venv\Scripts\python.exe -m pytest -q
cd frontend
npm ci
npm run build
```

The tests use synthetic fixtures **only for unit tests**, and real bundled records for integration. Temporary SQLite databases isolate test submissions/reviews.

Browser tests are provided. Start the application first, then in `frontend`:

```powershell
npx playwright install chromium
npm run test:e2e
```

For a nondefault port, set `$env:BASE_URL = "http://127.0.0.1:8010"`. Browser installation needs internet once. Browser tests create local test review notes; use a separate `ATHLETEGUARD_DB` path if desired. `demo/QA.md` records which checks were actually executed. Browser automation was blocked by the build environment's preview relay and must not be represented as passed.

## UI enhancement (2026-11-29): football studio theme and tactics board

Startup is unchanged (`scripts/start.py`; the rebuilt `frontend/dist` is included). New in the interface:

- **Tactics board** (`Tactics board` in the sidebar, `#/tactics`): a *staff draft* Proposed XI + bench with
  4-3-3 / 4-2-3-1 / 3-5-2, 2D pitch (always available) and a lazy-loaded 3D pitch (WebGL). Click a player in the
  bench or squad pool, then a slot; or use the slot menus / XI list (keyboard and touch work, dragging is optional).
  Drafts are stored only in this browser, per team · cutoff · mode, and never affect predictions. Nothing is
  auto-selected and no one is ranked by risk.
- **Player cards** use deterministic UI aliases (`Player A14`) and illustrative jerseys; the anonymized source ID
  stays visible and copyable. Aliases are not names or shirt numbers.
- **AI analysis** and **Model lab** add a reading order, plain-language summaries of returned values and a
  measured-vs-target table; every previous chart, table and limitation is still shown.

Frontend checks (in `frontend`, after `npm ci`):

```powershell
npm run build
npm run test:unit                   # pure lineup reducer/storage tests (Node 22.6+)
npx playwright test core tactics    # with the app running; set $env:BASE_URL for another port
```

If a compatible Chromium is already installed you can point Playwright at it with
`$env:PW_CHROMIUM = "<path to chrome or headless_shell exe>"` instead of `npx playwright install chromium`.
Evidence, screenshots, dependency licenses and known gaps: `docs/ui/UI_ENHANCEMENT_STATUS.md`.

## Demo

Default: Team A, 2021-08-15. Open an athlete with a score, switch to AI analysis, inspect SHAP and the outcome set, run an isolated what-if, review an insufficient-data athlete, then use Season replay and click **Reveal observed outcome**. Finish in Model lab so the measured limitations are visible. `demo/cases.json` contains reproducibly selected real held-out examples, with unavailable categories explicitly marked. It contains outcomes for presenter preparation; the normal replay API does not reveal them automatically.

Current sandbox check-ins record the real submission timestamp, shift a copied historical context to today and score the following morning. Ephemeral what-if replaces the previous day in a copied context. Both are labeled sandbox; neither claims to be a real current athlete measurement or an observed intervention outcome.

## Team ownership and handoff

| Member | Work package |
|---|---|
| M1 | `ml/data_loader.py`, `ml/preprocessing.py`, audit, data dictionary and attribution |
| M2 | `ml/feature_engineering.py`, `ml/endpoints.py`, frozen protocol and leakage tests |
| M3 | Classical comparisons, calibration, lock manifest, held-out evaluation |
| M4 | MAPIE, SHAP, status policy, missingness stress and uncertainty checks |
| M5 | FastAPI, SQLite, React, integration tests, local launch and demo |

This is the Codex implementation. No claim of five independent human reviews is made. For a Claude comparison, use a distinct folder/database and the same locked read-only artifacts if you want a fair UI comparison. Do not share writable databases between prototypes. Preserve `PLAN_AND_SKILL.md`, `AGENTS.md`, `CLAUDE.md` and extracted specialist skills for continued work.
