# AthleteGuard AI — Project Summary

*Compiled 2026-12-01 from the files in this folder (README, BUILD_STATUS, PLAN_AND_SKILL, docs/ui/*, demo/*, research/*, code and the SQLite file). Nothing here was re-run for this summary; test results are the ones recorded in those files.*

## 1. What the project does

AthleteGuard AI is a **local research prototype** (Srujana AI 2026, DESPU, ECE AI & ML team) for sports-medicine staff. Each morning it uses only data known at a date cutoff to estimate the chance that an athlete's **self-reported readiness will decline over the next 3 days**, relative to that athlete's own baseline.

For each athlete it returns:

- a calibrated probability (when supported),
- a status: **Alert / Watch / Routine / Insufficient Data**,
- a conformal prediction set (MAPIE) for uncertainty,
- SHAP feature contributions (in log-odds),
- explicit **abstention** when data is too thin.

It is built on real **SoccerMon** subjective data (Midoglu et al. 2024, Zenodo 10033832, CC BY 4.0): 50 athletes, 17,008 wellness rows, 16,265 session records, 162 injury-report rows. Only `subjective.zip` is used.

**It is not** a diagnosis, medical clearance or validated injury-warning system. Readiness is a self-reported proxy, and the model **missed its research targets** (see §6).

The UI has these pages: Squad overview, Athlete view (history + AI analysis tab), Check-in / what-if sandbox, Alerts and saved review notes, Season replay (outcomes hidden until explicitly revealed), Model lab, Dataset/methods, and a **Tactics board** (staff draft XI).

## 2. Tech stack

| Layer | Choice |
|---|---|
| ML | pandas 2.3.3, NumPy 2.2.6, scikit-learn 1.7.2 (logistic regression, sigmoid calibration), XGBoost **3.0.5** (CPU), MAPIE 1.2.0, SHAP 0.49.1, joblib, PyArrow/Parquet. **Classical ML only.** |
| Backend | Python 3.11, FastAPI 0.121.3, Pydantic 2.12.4, Uvicorn 0.38.0, SQLite (stdlib) |
| Frontend | React 19.2, TypeScript 5.9, Vite 7.2, Tailwind 4.1, Recharts 3.4, Lucide icons, three 0.187 + @react-three/fiber 9.8 (lazy 3D pitch), Barlow Condensed + Inter fonts (bundled locally) |
| Tests | pytest (backend), `node --test` (lineup logic), Playwright + axe-core (browser/a11y) |

No paid API, API key, cloud service or auth provider is used. The server binds to loopback only.

## 3. Folder structure

The project root is `D:\AthleteGuard-Claude\athleteguard-ai`.

```
D:\AthleteGuard-Claude\
├─ athleteguard-ai\            ← working copy (this project)
├─ PLAN_AND_SKILL.md           ← original build contract (copy also inside project)
├─ SrujanaAI Proposal.docx, SrujanaAI_Technical_Review_Final.pptx
└─ athleteguard-ai.zip, athleteguard-ai-ui-enhancement.zip   ← packaged copies

athleteguard-ai\
├─ backend\        FastAPI app: main.py (routes + static serving), schemas.py, database.py, services\state.py
├─ ml\             data_loader, preprocessing, feature_engineering, endpoints, baselines, train, calibrate,
│                  uncertainty (MAPIE), explain (SHAP), evaluate, evaluation_metrics, stress, predict, common
├─ frontend\       src\{pages, components, features\lineup, adapters, services\api.ts, design, lib}, e2e\, tests\, dist\ (built)
├─ configs\        football.yaml (frozen config)
├─ data\           raw\subjective.zip, processed\*.parquet, athleteguard.sqlite (runtime DB)
├─ models\trained\ bundle.joblib + model_manifest.json (locked model ag-v1-95b2f2b9ee73)
├─ research\       protocol, split manifest, leakage audit, data dictionary, results\*.json, BACKLOG.md
├─ scripts\        start.py / start.ps1 / start.sh, preview.py, select_demo.py, package.py, ui_*.py (read-only guards)
├─ tests\          test_core.py (27 tests)
├─ demo\           QA.md, cases.json, pytest results, startup-check.json, screenshots
├─ docs\           skills\ (pandas, scikit-learn, tactical-ui), ui\ (decisions, status, screenshots, baseline hashes)
└─ README.md, BUILD_STATUS.md, AGENTS.md, CLAUDE.md, DATA_LICENSE.md, requirements*.txt, PACKAGE_MANIFEST.json
```

## 4. How to run it

**Run the bundled app** (Windows PowerShell, from the project root; Node is not needed):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe scripts/start.py            # add --port 8010 if 8000 is busy
```

Open http://127.0.0.1:8000. API docs are at `/docs`. Defaults to Team A, 2021-08-15. A `.venv` already exists in this folder.

**Frontend development** (Node 24 LTS):

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000   # terminal 1
cd frontend; npm ci; npm run dev                                                      # terminal 2 → http://localhost:5173
npm run build        # rebuild frontend\dist, then restart scripts/start.py
```

**Tests:**

```powershell
.\.venv\Scripts\python.exe -m pytest -q
cd frontend; npm run test:unit
npx playwright test core tactics         # app must be running; BASE_URL / PW_CHROMIUM env vars optional
```

**Do not run `python -m ml.train` or `ml.evaluate` over this folder.** They refuse to overwrite locked results. Use a separate copy for a new experiment.

Optional environment variables: `ATHLETEGUARD_DB` (separate SQLite path) and `API_ORIGIN` (Vite proxy target).

API surface (`/api/v1`): `health`, `dataset`, `squad`, `athletes/{id}`, `athletes/{id}/prediction`, `simulate`, `check-ins`, `alerts`, `replay`, `replay/outcome`, `metrics`.

## 5. What's finished

**Core system (built earlier by Codex; the Claude copy was verified, not rebuilt):**

- Real data ingestion with MD5/SHA-256 verification against Zenodo, plus an audit and data dictionary.
- Frozen endpoint `readiness_decline_3d`, past-only features and separate future labels.
- Frozen temporal and team splits, leakage audit and hashed protocol.
- Logistic regression vs XGBoost comparison. XGBoost was chosen on development data only.
- Separate sigmoid-calibration, MAPIE and policy blocks, all trained on Team A 2020.
- SHAP with reconstruction checks, and a locked model: `ag-v1-95b2f2b9ee73`.
- Locked held-out evaluation on Team A 2021 and Team B. It includes baselines, calibration, abstention and a 100-replicate athlete-cluster bootstrap.
- 10/30/50% wellness-report-removal stress test with labels fixed.
- Full FastAPI + SQLite + React app: immutable prediction snapshots, saved review notes, and isolated sandbox check-ins and what-ifs.
- Replay with explicit outcome reveal.

**UI enhancement round (2026-11-29, this Claude Code workspace, presentation-only):**

- Football-studio theme.
- Player identity layer: deterministic aliases such as `Player A14`, with the source ID still shown.
- Tactics board with 4-3-3 / 4-2-3-1 / 3-5-2, a 2D SVG pitch and a lazy 3D pitch.
  - It is a staff draft only, stored in browser `localStorage`.
  - It works by click, keyboard and touch.
  - Nothing is auto-selected and no one is ranked by risk.
- Reading guides and plain-language summaries added to AI analysis and Model lab; every original panel kept.

**Verification recorded (see `BUILD_STATUS.md`, `docs/ui/UI_ENHANCEMENT_STATUS.md`):**

| Check | Result |
|---|---|
| pytest | 27 passed, before and after the UI work |
| `npm run build` | pass (chunk-size advisory only) |
| lineup unit tests | 13/13 |
| Playwright `core` | 2/2 |
| Playwright `tactics` | 13/13 |
| axe accessibility, 8 pages | 0 violations |
| Protected-file hashes (42 files) | unchanged |
| API snapshot diff, 4 team/date cases | 0 differences |

The hash and API checks confirm the backend, ML, data, model and research files were not modified.

## 6. What's pending

**Model performance (the main open issue).** The targets were **not achieved** and were not relaxed after testing.

| Held-out cohort | AUROC |
|---|---:|
| Team A 2021 | 0.560 |
| Team B combined | 0.564 |

The target was AUROC ≥ 0.70. The strict **Alert** policy was infeasible on development data, so there are **zero Alerts** in held-out cohorts. Watch, Routine and Insufficient Data are real outputs. A Watch queue is not evidence the Alert target was met.

**Research backlog** (`research/BACKLOG.md`):

- Validated readiness episode-onset definition, with event-level sensitivity and lead time.
- Paired clustered model-difference inference, and a 1000-replicate bootstrap.
- 100-refit SHAP top-5 stability.
- Per-athlete / cold-start calibration, and decision-curve analysis.
- Label-validity and label-leakage-inflation studies.
- TRIPOD+AI manuscript and PROBAST+AI assessment.

**Intentionally unavailable:**

- Injury classifier: no reliable negative ascertainment.
- Raw soreness, stress and mood are history-only until scale directions are independently verified.
- Random Forest / LightGBM, deep learning, wearables, multi-sport and paid AI APIs.

**Not yet implemented in the UI:**

- Best-XI / substitute recommendation (a pending note is shown, with no fake AI button).
- Real names, photos and shirt numbers. This needs consented entries in `frontend/src/adapters/identity-overrides.ts`, which is empty.

**Not tested:**

- Firefox, Safari/macOS, physical touch devices and real screen readers.
- Fullscreen / CSS-expanded board, HTML drag-and-drop and mouse-orbit gestures. They are implemented but have no automated test.
- The Windows full startup path from a fresh extract. Playwright and the app were run on Windows here, but the bundled `startup-check.json` was a Linux run.

## 7. Known bugs and issues

No bug tracker exists. These are limitations the docs record, plus things I found while compiling this summary.

1. **Leftover test data in the runtime DB.** `data/athleteguard.sqlite` (11 MB, last modified Nov 30) holds 2 sandbox check-ins, 6 alert reviews, 275 prediction snapshots and 48 alerts. The Playwright runs wrote them. The README says the DB is "not shipped with test notes", so delete it, or set `ATHLETEGUARD_DB`, before packaging or demoing. It is recreated on first start.
2. **Root `package.json` dev script is POSIX-only.** It runs `.venv/bin/python scripts/preview.py`, but on Windows the interpreter is `.venv\Scripts\python.exe`. `npm run dev` from the project root will fail. `scripts/preview.py` is only a managed-preview adapter, so use `scripts/start.py` instead.
3. **Playwright version mismatch.** Playwright 1.56.1 expects Chromium build 1194, but tests ran against a cached build 1234 via `PW_CHROMIUM`. `npx playwright install chromium` gives the matching build.
4. **Large JS bundle.** The main chunk is about 206 KB gzip, which gives a Vite size advisory. No route-level code splitting was attempted. The 3D chunk is lazy (255 KB gzip).
5. **Performance numbers are limited.** They were measured only on an i5-8265U with Intel UHD 620. No FPS, Lighthouse or low-end-device figures exist.
6. **Documentation drift.** The README (bundled Codex copy) says the browser gate was blocked and describes the Codex implementation. The Claude UI round later ran Chromium successfully; this is noted only in the UI addendum and `BUILD_STATUS.md`. `demo/QA.md` and `research/BACKLOG.md` still say browser checks were blocked.
7. **Data caveats** (disclosed in the app):
   - Source session duplication is ambiguous.
   - Team membership windows are inferred.
   - Missing follow-up creates selection effects.
   - Imported counts differ from the publication headline counts.
8. **Drafts are per browser.** Tactics drafts live in `localStorage` only. They are not synced between staff, not backed up, and lost if site data is cleared.
9. **Not hardened for exposure.** There is no authentication. Do not expose the server beyond localhost without adding auth and a privacy review.

## 8. Key decisions

1. **Honesty over results.**
   - Real data only; no invented predictions, metrics or player attributes.
   - Targets are stored separately from measured results and were never retro-tuned.
   - Synthetic rows are used for unit tests only.
2. **Leakage control.**
   - Features are past-only, and future labels are kept separate.
   - Splits are frozen: temporal (Team A 2020 develop / 2021 test) plus an external Team B cohort.
   - Protocol, config and split hashes are recorded.
3. **Endpoint.**
   - Primary: 3-day readiness decline relative to the athlete's own baseline.
   - Injury prediction is disabled because the negative labels are unreliable.
   - Unknown outcomes stay unknown, never forced to negative.
4. **Classical ML only.** Logistic regression and XGBoost; no deep learning and no paid APIs. XGBoost was pinned to **3.0.5** because 3.1.2 is incompatible with SHAP 0.49.1.
5. **Trust layer.**
   - Separate blocks for base fit, sigmoid calibration, MAPIE conformalization and policy selection.
   - A fourth status, "Routine", means no elevated warning, not "safe".
   - SHAP is shown in raw log-odds and explicitly not as a causal or probability-change explanation.
   - The model refuses to serve if the locked inputs or core package versions have changed.
6. **Sandbox isolation.** What-if and check-ins never alter history. They are labelled sandbox and scored for the following morning.
7. **Local-first deployment.** One process serves the built frontend and the API. There is no runtime training or download. `ml.train` and `ml.evaluate` refuse to overwrite locked artifacts.
8. **UI round scope (presentation only).**
   - The owner explicitly relaxed three presentation rules from the plan: the dark-blue palette, avoiding WebGL, and a decorative-only pitch.
   - Everything scientific stayed frozen, enforced by `scripts/ui_protect_hashes.py` and `scripts/ui_api_snapshot.py`.
9. **Tactics board principles.**
   - It is a staff draft, never auto-filled, and never ranked by risk.
   - One reducer feeds the 2D pitch, 3D pitch, XI list and bench.
   - 2D is always available; 3D is lazy, demand-rendered and falls back on WebGL loss.
   - Click/keyboard is the primary path and drag-and-drop is optional.
   - Drafts hold ID references only, with no health values.
10. **Player identity.** Deterministic aliases (`Player A14`) and illustrative jerseys, with no faces. Source IDs stay visible and copyable. Names or photos need explicit consented overrides.
11. **Dependency discipline.** Exact pins and no `--force`. Drei, Motion, dnd-kit, shadcn, DiceBear and GSAP were deliberately not added (native `<dialog>`, CSS transitions and local SVG instead).
12. **Process.**
    - The original folder was left untouched as the baseline; all UI work happened in a separate copy.
    - No claim of five independent human reviewers; ownership M1–M5 is a work-package map only.

## 9. Suggested next steps

1. Delete `data/athleteguard.sqlite` (or point `ATHLETEGUARD_DB` elsewhere) before the next demo or package.
2. Reconcile the stale "browser blocked" statements in `demo/QA.md`, `research/BACKLOG.md` and the README.
3. Decide whether to start a **separate** v2 experiment (new folder, new protocol version) aimed at the unmet AUROC target. Do not retune on the current held-out sets.
4. Pick the next feature: Best-XI recommendation (needs a defensible method), real identity data, or the research backlog items.
