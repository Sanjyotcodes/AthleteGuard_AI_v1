# AthleteGuard AI — PLAN.md + SKILL.md (single-file coding-agent playbook)

**Project:** Srujana AI 2026, DESPU, five-member ECE (AI & ML) team.  
**Approved scope:** Round 2 working web prototype; classical machine learning only.  
**Use:** Give this one file to Codex or Claude Code in a project workspace. It is a self-contained build contract, not a claim that the software or experiments already exist. Read all sections, including the embedded pandas and scikit-learn skills, before making architecture decisions. Build the project, do not merely return a plan. Prioritize the smallest working vertical slice, then polish.

## 1. Agent operating rules (master SKILL.md)

Act as a practical full-stack developer, data engineer, applied ML engineer, product designer and QA engineer. Use the project proposal and technical-review deck as context if present; this file defines approved prototype changes and execution scope. Original title: *Explainable AI Early-Warning System for Musculoskeletal Injury Risk and Physiological Decline in Athletes*. Working product name: AthleteGuard AI.

- Inspect existing workspace, Git status, installed tools, network and dataset availability. Preserve user files. Never overwrite another member's work, use destructive Git operations, expose secrets, or install untrusted scripts. If empty, initialize project. Create `AGENTS.md` (Codex) and `CLAUDE.md` (Claude Code) with concise invariants and a pointer to this master file. Extract embedded skills verbatim into `docs/skills/pandas.md` and `docs/skills/scikit-learn.md` if absent. Optional discovery wrappers `.agents/skills/athleteguard/SKILL.md` and `.claude/skills/athleteguard/SKILL.md` with YAML `name: athleteguard` and `description: Build and verify the AthleteGuard classical ML sports-monitoring prototype.` should point to this file and the relevant references; do not duplicate the entire plan in always-loaded instructions. Manual reading of this file is sufficient regardless of skill discovery.
- Record actual state in `BUILD_STATUS.md`: phase, completed files, tests executed and results, known blockers, next task. Use small commits or clear diffs at gates; never claim a test passed if not executed. Save actual result artifacts. Continue through gates without requesting routine approval, but ask for unavailable data or necessary permissions. Do not bypass sandbox or approval settings.
- Never hardcode predictions, risk explanations, model performance, player attributes or claimed data statistics. Real mode uses only real dataset-derived results. Synthetic rows are permitted only for tests or a clearly separate, persistently labeled sandbox, not a replacement for real training. If the dataset/model is unavailable, show unavailable states and a recovery path; never disguise mock output as AI.
- No deep learning, PyTorch, TensorFlow, neural nets, GRU, LSTM, transformer, paid AI APIs, wearables or multi-sport integration. No unnecessary microservices, Kubernetes, GPU, external auth provider, or elaborate animation libraries. No chatbot as substitute for predictive AI. Do not spend effort on a marketing landing page. No clinical diagnosis, treatment, player clearance, return-to-play prescriptions or causal promises. Anonymized data only. Every view labels historical replay vs sandbox/current submitted data and prototype limitations.
- Work in this order: data/protocol + API skeleton and UI shell in parallel; real ML pipeline; backend inference; integrated core pages; validation and demo; polish only after core tests. A thin working implementation beats eight elaborate placeholders. Favor fewer dependencies, readable Python and TypeScript, reusable UI and deterministic commands. Check official docs for installed versions; pin compatible dependency versions and commit lockfiles after testing. If a dependency fails, resolve or document a safe fallback, not fabricate results.

## 2. Product objective and scope

The user is a sports-medicine staff member reviewing daily athlete wellness and workload. Each morning the system uses only data known at that cutoff to predict **readiness decline in the next 3 days** relative to each athlete's own historical baseline. **New self-reported injury within 7 days** is secondary/exploratory, only enabled if a defendable endpoint and enough observed events exist. It is not a direct measurement of tissue damage or a medically verified diagnosis. Readiness is a self-reported proxy, not a validated physiological measurement.

Provide calibrated probabilities when supported, explain feature contributions, quantify predictive uncertainty through classification sets, and abstain if insufficient data. Preserve the proposal's Alert, Watch, Insufficient Data states; add Routine Monitoring for athletes without an elevated warning. Do not equate Routine with healthy/safe. Keep full research objectives traceable, with uncompleted experiments marked pending.

### Scope order

| Priority | Implement |
|---|---|
| P0 mandatory | Real SoccerMon ingestion; future-observed readiness endpoint; past-only personal features; baseline + logistic regression + XGBoost (or clearly documented dependency fallback); temporal/external validation when valid; calibration + MAPIE set + abstention; SHAP; functioning REST API; squad dashboard, athlete detail, check-in/sandbox, alerts, replay and model metrics; local startup and tests. |
| P1 after P0 | Random Forest and LightGBM comparison (RF can be included early if simple); exploratory 7-day injury model only with defensible labels; CSV export, staff notes, configurable filters, missingness stress tests, quick SHAP stability check. |
| P2 only if core complete | CSS 3D football pitch tilt, subtle motion polish, extended clustered bootstrap runs, full research experiments and optional Streamlit fallback/cloud deployment. No feature at this tier may break the core demo. |

Eight logical modules may share routes or panels to avoid duplicated work. Show clearly marked pending/not available states where warranted; no dead controls. If time/resources constrained, remove optional visuals and optional models before reducing correctness, real inference, uncertainty, explainability, or validation transparency.

## 3. Approved stack and architecture

- Python 3.11 virtual environment; pandas, NumPy, scikit-learn, XGBoost, LightGBM (optional candidate), SHAP, MAPIE, joblib, PyArrow if using Parquet. No deep learning. FastAPI, Pydantic, Uvicorn, SQLite via stdlib or one small chosen ORM. Pytest. React + Vite + TypeScript, Tailwind CSS, shadcn/ui components as needed, Lucide icons, Recharts for primary graphs; Plotly optional only for a graph that needs it. Playwright for end-to-end tests. Git/GitHub; local-first, no paid runtime APIs. Node active LTS supported by Vite; verify installed versions. Keep Python dependency pins and frontend package-lock.json; do not install both chart libraries unless necessary.
- Data download/processing/training/evaluation are offline scripts. Backend loads locked artifacts once at startup; checks version/schema; SQLite stores normalized records, sandbox inputs, alerts, acknowledgments, review notes, prediction log. UI calls same-origin API via Vite proxy in dev; for demo prefer built frontend served by FastAPI or a documented two-process launch. No training per request. Batch precompute/caching for replay allowed only with as-of cutoff and locked model version; invalidate caches on relevant changes. One source of truth for inference, thresholds, status and explanation.

```text
SoccerMon subjective.zip -> pandas ingestion -> past-only features / offline future labels
                                       -> development models -> calibrator -> conformalizer
                                       -> locked model + evaluation artifacts
Browser (React) <-> FastAPI <-> inference service + SHAP + abstention policy
                         <-> SQLite (records / sandbox / alerts / audit)
                         <-> read-only historical replay and model reports
```

### Suggested repository

```text
athleteguard-ai/
  PLAN_AND_SKILL.md  AGENTS.md  CLAUDE.md  README.md  BUILD_STATUS.md
  .gitignore  .env.example  requirements.txt
  configs/football.yaml
  docs/skills/{pandas.md,scikit-learn.md}
  frontend/{src/{pages,components,services,types},package.json,package-lock.json}
  backend/{main.py,api,schemas,services,database}
  ml/{data_loader,preprocessing,endpoints,feature_engineering,baselines,train,calibrate,uncertainty,explain,evaluate,predict}.py
  data/{raw,processed}/
  models/trained/
  research/{endpoint_protocol.md,data_dictionary.md,leakage_audit.md,data_manifest.json,results/}
  scripts/  tests/  demo/
```

Keep raw data, local DB, model binaries, secrets, caches and virtual environments out of Git by default; share permitted artifacts via local transfer or documented reproducible generation. Include data license/attribution. Do not publish individual health records unnecessarily. Each agent uses a separate project folder or repository. Both builds must use the same frozen endpoint and split protocol and, for a fair UI comparison, preferably identical hashed model/data artifacts. If they independently train, record both manifests and do not assume their scores comparable until protocol parity verified. Do not share writable SQLite or artifact directories between running prototypes.

## 4. Data, endpoint and AI contract

Authoritative dataset: SoccerMon, https://zenodo.org/records/10033832, https://datasets.simula.no/soccermon/. Published dataset: 50 elite female footballers, two Norwegian teams and 2020–2021 seasons; subjective reports include 17,002 wellness, 16,261 training-load and 306 injury reports (reports, not independent injury events). Verify actual imported counts; source is CC BY 4.0. Only subjective ZIP needed. Use official loader as reference; inspect the files and actual scale directions before coding. See embedded pandas skill for complete instructions.

Freeze endpoint in `research/endpoint_protocol.md` before model tuning: day t morning cutoff, preceding 28 calendar days t-28 through t-1 baseline mean and SD, observed readiness in t+1..t+3 at least one SD lower than fixed anchor baseline = primary event. Negative only if all 3 follow-up days observed without crossing; otherwise unknown (unless positive observed). Proposed implementation detail: at least 14 valid baseline readiness observations and nonzero variance. Document any difference from proposal, missing follow-up selection bias, and date-only cutoff assumptions. Secondary injury endpoint per pandas skill; report if insufficient labels rather than pretend. Do not use future records to derive features. Confirm dates/timestamps and team/season mapping; validate feature cutoff via future perturbation tests.

Initial provisional quality gate (freeze before final testing): minimum 14 observed readiness reports in past 28 days, minimum 70% valid wellness reporting in preceding 7 calendar days t-7..t-1 (at least 5/7), latest required wellness report no older than 2 calendar days at cutoff, valid schema and current/past-only feature set. Missing workload can be modeled with flags if supported by fit data; otherwise withhold. For insufficient history, return null probability and reasons. Do not confuse adherence with statistical confidence. Record coverage/exclusions and sensitivity to thresholds on development only. Any changes are versioned and frozen before held-out evaluation.

Compare baselines (today/latest available readiness, ACWR >1.5 exploratory rule, prevalence), logistic regression and XGBoost; add Random Forest and LightGBM if feasible. Compare population features vs personalized features. Train on Team A 2020, choose/calibrate/conformalize using separated development blocks, lock artifacts, then evaluate Team A 2021 and Team B independently. Use clustered validation/uncertainty as specified in scikit-learn skill. Keep full test labels out of training and feature schema. No random row split. No invented 99% results.

Probability calibration and MAPIE classification conformal prediction are distinct. Show calibrated probability, conformal set (decline/no decline/both/empty), nominal target coverage, and observed held-out coverage separately. Conformal set is not a per-person confidence interval; temporal/athlete dependence limits coverage guarantee. Do not draw a probability uncertainty band unless independently estimated, documented and validated. Missing data may prevent a score; model failure may make it unavailable. Explain SHAP contributions in actual output units (often raw log-odds), with positive/negative drivers, baseline and actual feature value, and potentially modifiable vs historical/context labels. Do not imply causation. See embedded scikit-learn skill for precedence and failure handling.

## 5. Backend skill and API contract

Create a single `/api/v1` namespace, typed Pydantic schemas, generated OpenAPI docs at `/docs`, predictable JSON errors, and shared TypeScript types. Use status 422 for invalid inputs, 404 for unknown ID, 503 for unavailable required model, and clear domain reasons for abstention; avoid generic 500 for expected failure. Restrict CORS to localhost dev if needed. SQLite with parameterized queries/ORM, schema init/migration, unique keys, transactions and audit stamps. Local demo only; do not expose to public network without authentication/authorization and a privacy review. Never accept a pickle or arbitrary path from uploads. No API secrets in frontend. Historical data and predictions immutable; sandbox check-ins isolated from source data and evaluation artifacts.

| Endpoint | Behavior |
|---|---|
| GET `/health` | App version, dataset/model readiness, artifact version, clear missing dependencies; no private health data. |
| GET `/dataset` | Source/attribution, imported counts, quality summary, available teams/date ranges, schema manifest, provenance. |
| GET `/squad?team_id=&as_of=` | Actual scoped roster with latest scores, statuses, reporting adherence and aggregated counts. Validate as_of. Stable sorting by alert severity then risk, null last. |
| GET `/athletes/{id}?as_of=` | Past-only profile, trends, baseline, recorded history, data quality. |
| GET `/athletes/{id}/prediction?as_of=` | Shared prediction service: probability, uncertainty, explanations, status, model version. |
| POST `/check-ins` | Explicit sandbox mode; validate scale ranges from data dictionary, date/time, IDs, missing fields. Persist sandbox event; recompute affected athlete features and inference; return result and snapshot ID. Do not silently apply to historical dataset. |
| POST `/simulate` | Copy a selected eligible athlete's as-of history into ephemeral sandbox, apply validated hypothetical inputs, recompute derived features and same trained model; do not modify real records. Flag out-of-distribution inputs or lack of context. No claim of causal intervention. |
| GET `/alerts?team_id=&as_of=&status=` | Real alert queue from locked policy and selected replay/sandbox scope. |
| PATCH `/alerts/{id}` | Acknowledge or store review note for demo staff, persist timestamp; never change risk state or historical outcome. |
| GET `/replay?team_id=&as_of=` | Snapshot using only available data, model cohort disclosure (development vs held-out). No future outcome in payload. |
| GET `/replay/outcome?athlete_id=&as_of=&snapshot_id=` | Explicit reveal action: validate immutable snapshot and return recorded follow-up day observations, endpoint outcome true/false/unknown and lead-time context. Never feed outcome back into scoring. |
| GET `/metrics?cohort=` | Actual saved results and target values in separate fields; model comparison, calibration, ROC/PR, burden, uncertainty, sample counts, limitations and pending flags. |

Prediction JSON contract (field names canonical; values illustrative schema only, never hardcoded UI data):

```json
{
  "athlete_id": "string",
  "as_of": "ISO-8601 timestamp",
  "mode": "historical_replay",
  "endpoint": "readiness_decline_3d",
  "model_version": "string-or-null",
  "probability": null,
  "probability_kind": "unavailable",
  "conformal_set": null,
  "nominal_coverage": null,
  "status": "INSUFFICIENT_DATA",
  "quality": {"baseline_observations": 0, "wellness_adherence_7d": null, "last_report_age_days": null},
  "reasons": ["insufficient_history"],
  "explanation": null,
  "limitations": []
}
```

Probability range [0,1], null when no scoring; `probability_kind` calibrated/uncalibrated/unavailable; `status` ALERT/WATCH/INSUFFICIENT_DATA/ROUTINE (MODEL_UNAVAILABLE error separate). `conformal_set` null if unavailable or array of enum `decline`, `no_decline` (empty array distinct from null). Explanation includes `output_unit`, `base_value`, `model_output`, and list of `{feature, label, value, baseline, contribution, category}`; categories `potentially_modifiable`, `historical`, `context`, `data_quality`. JSON serialization maps NaN/Inf to null. Quality/endpoint/threshold/model metadata accompany every view. For secondary endpoint reuse contract with distinct endpoint and support status, never display primary probability as injury probability.

DB minimum: athletes, wellness_reports, training_sessions or daily aggregate with completeness, injury_reports, sandbox_checkins, predictions (unique snapshot by mode/athlete/cutoff/endpoint/model/input hash), alerts (dedup by episode), alert_reviews. Store as-of and creation timestamps separately; use read-only historical tables for imported data. If precomputing, cache explanation for selected profiles only or compute on demand; avoid loading entire history into browser.

## 6. Frontend/UI/UX skill — sporty, athletic, responsive, restrained

Build a sports-performance command center, not a generic template or luxury marketing site. Default desktop dashboard with compact responsive sidebar/top bar and usable tablet/mobile. Light or dark sport-science theme; choose one polished default. Suggested dark palette: background #0C1520, surface #142230, text #F0F5F7, muted #A8BBC8, primary teal #35D6B8, field green #146B53; alert #FF7676, watch #F6C65B, routine #35D6B8, insufficient #AAB5C3. Verify contrast; status uses label/icon as well as color. Use system or locally available sans-serif fonts; tabular numeric metrics. Clear hierarchy, generous whitespace, consistent 8px spacing, cards with restrained borders, legible charts with axis/units and tooltips. Brand text AthleteGuard AI, small field/track-line accents, no unnecessary player photos or fake identities. Keep clear data provenance, date/time, model version and prototype banner.

Eight logical modules, implemented as reusable routes/panels:

| Module | Minimum functionality |
|---|---|
| 1. Squad overview `/` | Team and as-of date selectors, real roster counts, alert/watch/missing/routine cards, readiness trend, risk distribution, sortable/filterable table; click athlete -> detail. Null scores show dash + reason. |
| 2. Athletes `/athletes/:id` | Athlete ID, historical wellness and load charts, personal baseline/deviation, reporting quality, prior injury reports, actual risk history. Show no-data/empty periods accurately. |
| 3. AI analysis (tab in athlete page) | Primary probability, conformal outcome set, status, SHAP diverging bars/waterfall with units, potentially modifiable vs historical drivers, cautious staff review prompts. Secondary model tab only if available; else reason. |
| 4. Check-in & what-if `/check-in` | Validated form using verified units/ranges; selected historical context copied into isolated sandbox, explicit submit/run inference, before/after model result with limitations, clear/reset. If no valid prior history, demonstrate abstention. |
| 5. Alerts `/alerts` | Filter by status, sortable triage queue, explanation and data-quality reason, acknowledge/review notes persist and are distinct from model outcome. |
| 6. Season replay `/replay` | Team/date selection, previous/next day, optional play/pause stepping only through valid dates, immutable snapshot, explicit reveal future observed outcome, unknown handling, model locked and cohort badge. Never auto-reveal. |
| 7. Model lab `/model-lab` | Genuine model comparison and held-out cohorts, actual metrics vs target, calibration/PR/ROC where available, uncertainty coverage, alert burden, sample size and missingness analysis. Pending vs measured clearly marked. |
| 8. Dataset & methods `/data` | Source link/attribution, real import stats, dictionary, endpoint methodology, model version, limitations, research links. Controlled local import instructions; upload UI optional only if truly wired and safe. |

**Motion and lightweight 3D:** CSS transitions on card entry, sidebar and chart changes, brief count-up from previous actual count to new actual count (disable for reduced-motion), animated playback of historical dates, small hover elevation. Add a single CSS perspective football-pitch/athlete-monitoring tile or SVG isometric field graphic; subtle tilt on hover/pointer when appropriate, flat fallback. It can depict squad status counts or simply be marked decorative; do not imply real player positions without GPS. Avoid WebGL/Three.js, heavy video, particle backgrounds or external assets unless P0 passed and explicit benefit. Use `prefers-reduced-motion`; no flashing, motion should never obscure status or clinical data. Keep 3D secondary to readable graphs.

**Real-time analysis definition:** On successful check-in or simulation, immediately request backend inference and update related cards/plots without reload; show loading, result timestamp, error/retry and stale data labels. Historical replay is interactive time navigation, not live sensor streaming. Manual refresh or modest polling for new local submissions if needed; do not invent streaming telemetry, websocket infrastructure or live matches. Debounce filters, cancel stale requests, keep state synchronized. Aim for responsive local inference; measure and report actual p50/p95 if tested, not a promised latency.

**Usability acceptance:** keyboard navigation, accessible labels/focus, clear empty/error/loading states, no overflow at desktop and mobile widths, no console errors, consistent date and units, all visible controls functional. Do not animate fabricated metrics. Use plain-language reason cards tied to actual features and no prescriptive changes to workload. Show persistent research-only disclaimer: “Decision-support research prototype; not a diagnosis, medical clearance or prescription.”

## 7. Execution roadmap (PLAN.md) — gates, not calendar estimates

Execute in dependency order; parallelize independent work using the shared contracts. Every gate requires artifacts/tests, not merely code generated. Update BUILD_STATUS.md at each gate. Stop polishing and fix P0 failures first. The following phase numbers are execution sequence, not a schedule.

| Phase | Work and owner(s) | Exit gate |
|---|---|---|
| 0 — Bootstrap | M5 scaffolds React/FastAPI, config, Git, environment and API types; M1 starts dataset access. M2–M4 inspect source and dependencies. | Frontend opens, `/api/v1/health` works, project instructions present, actual environment checked. |
| 1 — Real data | M1 verifies archive, source schema, scales, team/season/date membership, import and audit; M5 builds UI shell against typed contracts using explicit development-only fixtures. | Real archive hash, normalized tables, real counts, dictionary, missingness and validation tests. |
| 2 — Freeze protocol/features | M2 writes endpoint/split and cutoff policy, feature builder, labels and leakage tests; M3 checks events and viable splits; M4 defines explanation/uncertainty interfaces. | Unique athlete-day keys; future perturbation and label tests pass; freeze protocol/config via Git or hash. |
| 3 — Train classical models | M3 runs baselines, LR and XGBoost, compact selection, personal features comparison; add RF/LightGBM if practical. M5 connects actual dataset/profile endpoints. | Development comparison with actual data, fitted artifact and schema; no held-out tuning. |
| 4 — Trust layer | M3/M4 calibrate on separate block, conformalize on separate block, set thresholds, implement quality gate and SHAP; M2 verifies online parity. | Scoring output changes on real feature input, SHAP reconstruction check, abstention test, actual uncertainty sets; lock manifest. |
| 5 — Validate | M3/M4 run temporal and external evaluation once locked, save metrics, alerts and uncertainty results; M1/M2 review exclusions and leakage; M5 consumes metrics. | Real held-out metrics or explicit reason unavailable; no post-test tuning; cohort and denominators displayed. |
| 6 — Integrate core UI | M5 wires all modules; M1/M2 help history and replay; M3/M4 connect inference/SHAP/metrics; M5 implements sandbox check-in and persisted alert notes. | Real squad -> athlete -> prediction -> explanation -> sandbox -> replay -> outcome -> model lab works; no mock data on default route. |
| 7 — Verify robustness | M4 missingness stress and explanation audit if feasible; M2 future mutation tests; M3 artifact parity; M5 browser smoke tests and demo case selector. | Backend/frontend tests, successful browser flow, negative cases and honest limitations; optional metrics only if executed. |
| 8 — Polish and handover | M5 adds restrained sports styling and lightweight motion/3D; all review UI, fix critical bugs, prepare local launch and demo evidence. | Clean build, fresh-start instructions verified, screenshots/demo script, artifact/version manifest, no fake functionality; deliver runnable repo. |

If the agent cannot perform tasks concurrently, execute sequentially in that same order, using member ownership as work packages. Do not block the whole app on optional injury modeling, additional algorithms, aesthetic details or exhaustive statistical experiments. If a core trust function cannot work due to data availability, implement truthful error/abstention handling and record a P0 gap; do not describe the project as fully validated. Do not substitute a fabricated model to pass a gate.

## 8. Five-member division and handoff contracts

| Member | Ownership and files | Hand off |
|---|---|---|
| M1 — Data lead | `ml/data_loader.py`, `ml/preprocessing.py`, data manifest, dictionary, canonical tables, data audit, attribution, import tests | Verified canonical tables/schema and cutoff metadata to M2, M3, M5. |
| M2 — Endpoints/features lead | `configs/football.yaml`, endpoint protocol, `ml/endpoints.py`, `ml/feature_engineering.py`, split manifests jointly with M3, leakage tests | Feature schema, past-only builder, labeled offline data, frozen split and exclusion policy. |
| M3 — Classical modeling/validation lead | `ml/baselines.py`, `ml/train.py`, `ml/calibrate.py`, `ml/evaluate.py`, model artifacts, metrics and reproducible commands | Locked base + calibrated model, class/feature ordering, model metadata and metrics to M4/M5. |
| M4 — Explainability/uncertainty lead | `ml/uncertainty.py`, `ml/explain.py`, shared alert policy and `ml/predict.py` integration with M3, robustness, XAI audit | Conformal artifact and status policy, real explanations, quality/uncertainty metrics, failure behavior to M5. |
| M5 — Product/integration lead | `backend/`, `frontend/`, DB, API types, UI/UX, replay/sandbox, launch scripts, integration/E2E tests, demo | Integrated web app, consistent contracts, startup guide, smoke tests, demo workflow. |

Each member reviews one other package (M1↔M2, M3↔M4, M5 reviews integration and is reviewed by another member). M5 is integration owner; M2 owns protocol changes, M3 owns model lock, M4 owns risk status semantics. Avoid concurrent edits to shared files: agree on schemas, use separate branches or isolated worktrees and merge through reviewed diffs. For two independent agent prototypes, use distinct repos, local DBs and port pairs. Share only approved read-only data and preferably a locked common model bundle; use separate writable copies. If independent training is needed, record manifests and compare protocols before comparing scores. Do not cherry-pick based on final test performance and then claim that test is unbiased.

## 9. Testing, reproducibility and security skill

- Data: required tests in embedded pandas skill; assert source counts audited, ID mapping, duplicate handling, feature availability, calendar windows, no label leakage and no cross-athlete contamination.
- ML: required tests in embedded scikit-learn skill; split integrity, fit-only transforms, positive-class mapping, finite outputs, calibration separation, conformal class order, locked hashes, model serialization parity, data-quality gating, explanation reconstruction. Compare saved vs reloaded predictions and batch vs API predictions with tolerance. No fake bootstrap intervals or coverage.
- Backend: FastAPI TestClient tests for health, actual records, prediction, invalid date/ID/range, missing model, check-in isolation, immutable replay, outcome reveal only via explicit route, alert acknowledgement persistence/dedup, no hidden future response fields and no secrets. Use temp SQLite for tests. Do not mutate historical records.
- Frontend: `npm run build`, lint/typecheck if configured, browser smoke through all core pages, narrow viewport, tab/keyboard focus, loading/error state, real request payloads, click-to-reveal outcomes, no 404/dead buttons. Use Playwright with local server; save screenshots in demo/ when possible. Test motion reduced setting. Ensure data in charts matches API, no hidden sample data. If browser automation unavailable, state limitation and provide precise manual checklist.
- Security/privacy: parameterized SQL, validation, local-only default bind, sandbox isolation, no patient identifiers or secrets in logs, no arbitrary file extraction, no user-uploaded executable models. Model artifacts trusted local only. Never include raw archive or full clinical-like data in public repo unless permitted and explicitly intended.
- Reproducibility: one documented command per stage, deterministic config, seeds, source/checksum and dependency versions. Include Windows PowerShell commands (and POSIX optional) for virtual environment and scripts. Create actual launch commands `python -m ...` or scripts matching implemented paths; avoid fictitious commands in README. Example flow (adapt to implemented code): `python -m ml.data_loader`, `python -m ml.train`, `python -m ml.evaluate`, `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`, `npm ci` and `npm run dev` in frontend. Prefer a tested `scripts/start.ps1` or combined built frontend served locally for the demo. Allow configurable ports (second repo e.g. 8001/5174); make API proxy consistent. Test startup from a fresh terminal and without network after dependencies/data are available. Save model/data artifacts for offline demonstration, not runtime download/training.

## 10. Round 2 demo and reliability acceptance

Select real eligible cases from locked held-out predictions with a reproducible selection script after evaluation; mark them as illustrative cases, not evidence of aggregate accuracy. Include a true warning followed by observed decline if present, a false alert/missed event where present, and insufficient-data case; if a category absent, state that rather than stage a fake outcome. Show model status, original cutoff, 3-day horizon and actual next observed outcomes only on reveal. Sandbox uses clearly marked historical context; its altered outcome is a model sensitivity example, not an intervention outcome. No invented patient demographics. The demo should work offline once artifacts are downloaded/generated.

Suggested sequence: squad view -> high-priority profile -> personal baseline and genuine SHAP -> uncertainty set -> sandbox check-in and live inference -> missing-data abstention -> historical replay and outcome reveal -> reliability scorecard with actual held-out results and limitations. Keep a recorded screenshot or local demo output as backup only; label static screenshots. Do not claim an offline screenshot is an interactive feature.

### Definition of done (required before delivery)

- [ ] Real SoccerMon import and attribution with audit, dictionary and raw data hash.
- [ ] Frozen prospective endpoint and past-only feature tests; no leakage or invented labels.
- [ ] Actual logistic regression and XGBoost comparison (or documented fallback), personal baseline features, real inference and versioned locked artifacts.
- [ ] Calibrated probability and conformal set with honest failure handling; missing data produces no score, not 0% risk.
- [ ] SHAP drivers derived from actual model in correct units; no causal claims.
- [ ] Temporal and external held-out results when feasible, cohort/denominator and limitations displayed; unavailable clearly marked. Targets separate from results.
- [ ] All eight logical modules navigable, no placeholder buttons; live request/response with sandbox isolation; acknowledgment persists; replay no future leakage.
- [ ] Sporty readable UI, responsive design, accessible status labels; small CSS/SVG 3D and motion only after core works. No excessive polish requirements.
- [ ] Tests actually run; results, blockers and remaining research work documented; README and local launch validated. No paid service or deep learning dependency.
- [ ] Five-member ownership and handoff visible in README or BUILD_STATUS; distinct reproducible versions for Codex/Claude prototype comparison.

### Research scorecard (targets from submission, not acceptance guarantees)

AUROC >=0.70 unseen season; calibration slope 0.8–1.2; cross-team AUROC drop <=0.05; approximate one alert/athlete-week at sensitivity >=0.70; explanation top-5 overlap >=0.6; empirical conformal coverage near nominal; positive added value vs baselines. Store actual and target separately. No performance threshold is a license to tune on test or conceal results. Include observed discrimination, calibration, coverage, alerts, lead time, abstention, sample counts and limitations. Report confidence intervals only when actually computed; clustered bootstrap preferred over independent-row analysis. Full research programme: 100 SHAP bootstrap refits, cold-start/per-athlete calibration, decision curve analysis, label-leakage inflation study, complete TRIPOD+AI manuscript and PROBAST+AI assessment remain pending unless explicitly executed. Keep them in research backlog, not as fake completed UI cards. Injury modeling is exploratory; wearable/multi-sport are future scope only. Deep learning removed entirely from current implementation and dependency stack.

## 11. Research and implementation references

Use these as methodological sources, not code to copy indiscriminately. Verify licenses and preserve attribution. Published results differ in endpoints and cohorts and must not appear as our model's results.

- Midoglu et al. (2024), SoccerMon dataset descriptor: https://doi.org/10.1038/s41597-024-03386-x ; dataset: https://doi.org/10.5281/zenodo.10033832 ; source loader: https://github.com/simula/soccermon .
- Long et al. (2026), next-day readiness decline (different target): https://doi.org/10.1371/journal.pone.0358036 ; implementation reference: https://github.com/longhj-sd/soccer-readiness-decline-monitoring . Verify repository/license before reuse.
- Within-player load-wellness monitoring and lower-limb pain (2026): https://doi.org/10.1371/journal.pone.0362663 . Use for scale interpretation, baseline and missingness concerns.
- Rossi et al. (2018), injury forecasting: https://doi.org/10.1371/journal.pone.0201264 . ACWR limitations: https://pubmed.ncbi.nlm.nih.gov/32502973/ .
- TRIPOD+AI: https://doi.org/10.1136/bmj-2023-078378 ; PROBAST+AI: https://doi.org/10.1136/bmj-2024-082505 ; SHAP: https://shap.readthedocs.io/ ; conformal foundations: https://arxiv.org/abs/2107.07511 ; MAPIE classification: https://mapie.readthedocs.io/en/stable/api/classification/ .
- Existing platforms as UX/product inspiration, not evidence that our method outperforms them: https://zone7.ai/ ; https://www.kitmanlabs.com/ ; https://www.catapult.com/ ; https://teamworks.com/ams ; existing SoccerMon visualization: https://github.com/simulamet-host/soccer-dashboard (verify license).
- Implementation docs: https://pandas.pydata.org/docs/ ; https://scikit-learn.org/stable/ ; https://xgboost.readthedocs.io/ ; https://lightgbm.readthedocs.io/ ; https://fastapi.tiangolo.com/ ; https://react.dev/ ; https://vite.dev/ ; https://ui.shadcn.com/ ; https://recharts.org/ ; https://playwright.dev/ .

## 12. Embedded specialist skills (standalone reference files)

The following two sections are complete copies of `pandas.md` and `scikit-learn.md`. Read them before implementation; extract to `docs/skills/` to make them reusable. No companion download is required for the master file to be sufficient.

### BEGIN FILE: pandas.md

# pandas skill — SoccerMon ingestion and leakage-safe longitudinal features

**Trigger:** working on data ingestion, data quality, endpoint construction, feature generation, replay or data tests. **Owner:** members 1 and 2. Use with the master plan; it overrides any generic pandas habits.

## Inputs and canonical schema
- Download only `subjective.zip` from https://zenodo.org/records/10033832 (CC BY 4.0); use https://github.com/simula/soccermon and https://datasets.simula.no/soccermon/ to inspect the actual formats. Verify license, record/version, size/checksum, and archive paths; never silently substitute synthetic data. Record source and attribution in `research/data_manifest.json`. Avoid full GPS download. If network is blocked, ask for the exact ZIP to be placed in `data/raw/subjective.zip`; keep source data immutable.
- Inspect file names, columns, types, IDs, timestamps/time zones, questionnaire ranges and direction, duplicate policy, team/season membership, date coverage, absence and injury-report semantics. Write `research/data_dictionary.md` and `research/data_audit.json` from actual data; do not guess raw column names. Distinguish absence of a report from a negative response. Do not use ID, team, source path, or future season identifiers as predictive features.
- Normalize to `athlete_id`, `team_id`, `season`, `report_date`, `available_at` (nullable when unknown), raw wellness fields, standardized wellbeing/burden fields, session RPE, duration in minutes, injury report metadata, and explicit observation/missingness flags. Preserve anonymized IDs. Store unknown as null; preserve raw values, units and conversion mapping. Verify direction for fatigue, soreness, stress, sleep and readiness before any inversion. Do not invent demographics or rescale undocumented scores. Canonical wellness columns include readiness, fatigue_burden, soreness_burden, stress_burden, mood, sleep_quality, sleep_duration_hours when present and verified.
- Parse dates explicitly; reject malformed data with audit counts. For a morning cutoff, include only confirmed prior-available data. If timestamp granularity is date only, use previous calendar day's records for features unless documentation establishes the current wellness report is available at morning cutoff; never use day-t session load without proof it occurred before cutoff. For check-in submissions, actual submission timestamp is the availability time. Use identical semantics in training and inference; do not backdate new check-ins into historical replay.

## Transform in small pure functions
1. `load_raw` -> normalized per-report tables. `validate_schema` -> actionable errors. Assert units, ranges, unique record identifiers where available. Audit identical duplicates; conflicting duplicates need deterministic documented resolution, never arbitrarily pick the last row without timestamps.
2. `aggregate_sessions`: compute RPE x duration for each observed session, aggregate by athlete/day, retain number of sessions and missing components. Distinguish explicitly confirmed rest day (0) from absent report (NaN); sum with `min_count=1`. Handle partial session data via flags; do not treat partial totals as complete.
3. `make_athlete_calendar`: build per-athlete calendar only within documented observation membership/season windows (record inference if membership dates are unknown). Sort by athlete/date and assert one row per key. Use `merge(validate=...)` and row-count assertions; avoid cross-joins and cross-athlete fill. Preserve reports for audit. Reset rolling history at documented gaps or season boundaries unless legitimately available continuity is verified.
4. `build_features_as_of`: choose past observations using availability cutoff, reindex to calendar days and group by athlete. For baseline over t-28..t-1, shift one day before rolling; implement calendar-day windows rather than last N nonmissing rows. For available current wellness, compute deviation from preceding baseline. For date-only data apply the conservative lag. Features: mean/std/count of readiness, sleep, soreness, fatigue, stress over 3/7/28 days as supported; latest available values and age; deviation from personal baseline and safe z-score (std=0 => null plus flag); 7-day and prior 28-day workload, trend and ratio with denominator guards; historical injury only if known by cutoff; wellness adherence, days since last report, explicit missingness indicators. For an uncoupled workload comparator, use 7-day average divided by preceding nonoverlapping 28-day average when adequate 35-day history exists. If using proposal's coupled ACWR as a baseline, label it as such; never treat 1.5 as a validated clinical cutoff. All load windows end before the morning cutoff.
5. `build_labels` is a separate offline path; never import into inference. Primary: fixed anchor mean and SD of observed readiness in t-28..t-1 (score direction verified, provisional minimum 14/28, nonzero SD), event if observed readiness on any t+1..t+3 falls at least 1 SD below anchor. Negative only if all 3 days are observed and none crosses; otherwise unknown unless positive observed. Document excluded anchors with unavailable history, zero variance or unknown follow-up. This is future observed readiness, not a synthetic label from current features. Sensitivity analysis optional for threshold and missing outcome definition; never tune on held-out results.
6. Secondary: use report data to identify new self-reported injury onsets, de-duplicate continuing episodes using source fields or frozen body-site/gap rule validated against documentation. Exclude active/uncertain episodes as appropriate. Positive if qualifying new report in t+1..t+7; absence of a report is not proven absence of injury. Only assign negatives when adequate observation is justified by documented reporting protocol and explicitly label as no recorded episode, not medically injury-free. If onset/negative ascertainment cannot be defended, disable this model and expose historical injury reports only.
7. Save canonical and feature tables as parquet (or CSV with explicit dtype/date read contract if parquet dependency not available), labels separately, and audit counts by team/season: rows, athletes, positive/negative/unknown, adherence, exclusions, missingness. Persist feature schema and config hash. Never include outcome columns in exported inference matrix or API response before outcome reveal.

## Critical tests
- Add a future record or mutate tomorrow's wellness/training/injury; features and predictions for today must not change. Verify both cutoff timestamp and date-only behavior; edit other athlete's values and verify invariance. Test missing calendar day, known rest vs unknown, multiple sessions, duplicate report, zero SD, zero workload denominator, injury repeat and truncated label horizon. Test that unknown future outcomes do not become negative. Compare a tiny hand-calculated fixture for rolling features and cutoff. Synthetic fixtures are unit-test only, never used for live demo metrics.
- Fit/impute/scale only inside training pipelines, not in pandas across the full dataset. No `bfill`, centered rolling, interpolation using future, full-season athlete normalization, global target means, or precomputed load summaries without provenance. Limited forward-fill only if justified and accompanied by age/missing flag; default leave null for model pipeline. Report counts before/after joins. Use vectorized groupby/rolling where sensible; prefer correctness over clever code.
- Deliver `ml/data_loader.py`, `ml/preprocessing.py`, `ml/endpoints.py`, `ml/feature_engineering.py`, `configs/football.yaml`, tests, audit and data dictionary. The same pure as-of feature builder serves batch and online scoring; parity test on a historical day.

References: https://pandas.pydata.org/docs/user_guide/window.html ; https://pandas.pydata.org/docs/reference/api/pandas.merge.html ; https://doi.org/10.1038/s41597-024-03386-x ; https://doi.org/10.1371/journal.pone.0358036 ; https://doi.org/10.1371/journal.pone.0362663 .

### END FILE: pandas.md

### BEGIN FILE: scikit-learn.md

# scikit-learn skill — classical ML, calibrated forecasts and honest validation

**Trigger:** building, evaluating, serializing or serving a prediction model. **Owner:** member 3, with members 2 and 4. No neural networks, PyTorch, TensorFlow, LSTM, GRU, transformers, or external LLM services. XGBoost and LightGBM are classical gradient-boosting candidates through their sklearn-compatible interfaces.

## Development workflow
1. Read frozen `research/endpoint_protocol.md`, feature schema, and `configs/football.yaml`. Inspect sample sizes, event prevalence and coverage by athlete/team/season; confirm actual A/B mapping and years from source. Freeze train/development as Team A 2020; untouched temporal test Team A 2021 and untouched external test Team B. If metadata makes the split impossible, stop and log it, do not substitute random splitting. Do not let final test labels guide any choice. Prediction-time personal history on held-out athletes is allowed only when legitimately available; no fitted global parameters from held-out data. Check overlapping athlete IDs across teams and disclose or exclude affected external evaluation as appropriate.
2. Within Team A 2020, use chronologically ordered, date-blocked rolling-origin development folds; purge training anchors whose outcome horizon crosses the next block (3 days primary, 7 days secondary; use 7-day purge for shared folds). Use athlete-grouped validation as an additional generalization check, not a random row split. Keep final probability-calibration and conformalization blocks separate from model selection and each other. Tune the alert policy on development/calibration data only, with its role explicitly logged; no held-out test tuning. Ensure both classes and adequate events/athletes in each block; reduce fold count or model scope rather than claiming results from invalid splits. Report if calibration/conformalization unsupported. Do not treat same-athlete overlapping days as independent.
3. Baselines: event prevalence probability fitted on train; latest readiness score/deviation (lower readiness implies more risk; direction verified); ACWR rule >1.5 only when defined (compute both coupled and uncoupled if feasible; label variant); compare same eligible rows and report coverage. A hard rule has an operating point, not a full probability calibration curve unless a separate fitted probability mapping is defined. If ratio denominator or history unavailable, mark baseline unavailable, not zero risk.
4. Candidate pipelines: `LogisticRegression` with median imputer + missingness indicators + scaler, `RandomForestClassifier` with median imputer/indicators, `XGBClassifier` with small depth/estimators, optionally `LGBMClassifier`. Use `Pipeline`/`ColumnTransformer` fitted only on fold train. Exclude IDs, team/date identifiers, future labels, and future-derived features. Freeze numerical feature order, positive class (`1=decline`), metadata, seeds and package versions. Explicitly compare population features vs added personal-baseline features on identical development rows. Do not fit separate per-athlete models with insufficient events. Modest search or fixed sensible hyperparameters; no brute force. Limit threads to avoid exhausting a laptop. If using class weights, evaluate probabilities on unweighted natural prevalence and calibrate separately; no oversampling across split boundaries.
5. Choose champion using prespecified development AUROC/AUPRC, Brier score and operational feasibility; if logistic regression performs comparably, prefer it for simplicity. No requirement that a complex model wins. Fit frozen model on permitted fit data only. For probability calibration prefer sigmoid using genuinely separate calibration rows, e.g. `CalibratedClassifierCV(FrozenEstimator(fitted_pipeline), method='sigmoid')` in compatible sklearn versions; inspect installed API, do not copy a deprecated signature blindly. Preserve uncalibrated comparator. Calibration on training rows is invalid. If calibration fails or insufficient events, label score uncalibrated and withhold confidence-dependent Alert status; never call raw output calibrated.
6. MAPIE split conformal classifier on separate conformalization block, using prefit calibrated estimator and e.g. LAC conformity, nominal 90% set coverage. Inspect current `SplitConformalClassifier` API (`conformalize`, `predict_set`) and class mapping/shape. Save resulting conformal object or reproducible conformity scores and config. Set may be {decline}, {no_decline}, both or empty; it is NOT an individual probability interval. Athlete dependence and temporal shift can invalidate nominal coverage guarantees; report actual coverage and mean set size on each held-out cohort. Do not invent intervals or confidence values. If conformal unavailable, return null and `Watch` for elevated probability with clear limitation (never upgrade to Alert). Data-quality gating remains active.
7. Lock model/pipeline, calibrator, conformal state, thresholds, split manifest, feature schema and config together; record file hashes and Git commit before accessing final test outcomes. Persist using native booster or joblib for trusted local artifacts, never load user-uploaded pickle. Save `model_manifest.json`, versions and training data hash. Separate offline `train/evaluate` commands from FastAPI inference. No training in HTTP requests; reuse model in memory.

## Evaluation and alert policy
- On common eligible test rows compute AUROC (`roc_auc_score`), AUPRC (`average_precision_score`, identify AP convention), prevalence, Brier, log loss, calibration intercept/slope if estimable, reliability bins with counts, sensitivity, specificity, precision, confusion matrix, coverage, mean set size, missingness/abstention rate. Report cohort, N athletes, N rows, N events and denominator; one-class/zero-denominator metrics null with reason. Include whole eligible population, scored subset and abstained subset counts. Never report accuracy alone. Threshold selected in development using event recall/alert burden trade-off; target around one alert per athlete-week at sensitivity >=0.70, not guaranteed. Use deterministic tie-breaker; if infeasible, show Pareto tradeoff and report actual result. Derive watch threshold lower than alert threshold, document actual values and version. Use same rules in backend and metrics.
- Status precedence: quality gate fails -> INSUFFICIENT_DATA (probability null); else calibrated probability >= alert threshold AND conformal set exactly {decline} -> ALERT; else probability >= watch threshold OR conformal set != {no_decline} (including empty/both or unavailable) -> WATCH; else ROUTINE. Missing conformal can conservatively yield Watch for all valid rows until uncertainty works; do not conceal this. Neither routine nor absence of alert is medical clearance. Track daily states separately from new alert episodes; new alert = transition into Alert with a new daily episode ID, dedup repeated scoring. No suppression of genuine signals merely to hit a target.
- Alerts per athlete-week = new alert episodes / monitored athlete-calendar weeks with stated eligibility definition; also report daily alert rate, event-level detection and lead time (days from first alert in preceding horizon to independently observed onset/decline; dedup repeated decline windows). For readiness, report row-level sensitivity separately from episode-based sensitivity. Provide clustered bootstrap intervals by resampling athletes with all their rows, where enough athletes exist; report valid replicates and failure counts. Start with small smoke run then 1000 replicates if feasible. Use paired cluster bootstrap for AUROC differences; do not use ordinary DeLong as if overlapping rows were independent. No claiming target met without actual evidence.
- Stress test 10/30/50% removal of historical reports before feature recomputation; fixed seeds, unchanged outcome labels, no retraining for locked-model stress test, report deterioration and abstention. Add contiguous missed-report scenario if feasible. Do not remove outcome records used for evaluation. Save model comparisons and missingness results as structured JSON; unavailable metrics null with explicit reason. Full 100-refit explanation stability, per-athlete calibration, label-validity and decision-curve experiments remain research backlog unless executed and logged. Label-leakage experiment, if implemented, isolated from deployed model and conspicuously marked invalid as a prospective result.

## Serving and testing
- `predict(as_of_features)` checks model manifest, schema/order, eligibility, and class index; output calibrated `p`, class set, status, model version and reason codes, never fabricated risk. JSON probabilities in [0,1], missing values null (no NaN/Inf). If locked model artifact absent, return MODEL_UNAVAILABLE rather than numeric output. Test one-class split, deterministic inference, serialization parity, threshold boundaries, absent features, invalid values, failed calibration, and batch/online parity. Thresholds and gates come from config/model manifest not frontend constants. Audit model version and timestamps.
- Explain the fitted base model's output using SHAP (`TreeExplainer` for trees, compatible linear explainer for logistic regression) with training-only background. Map contributions to feature labels; show output units e.g. raw log-odds, and distinguish the separately calibrated probability. Verify base + contributions reconstruct explained output within tolerance. Show positive and negative contributors with actual values and baseline context. No causal advice. If explainability fails, return explanation unavailable rather than invented drivers.

References: https://scikit-learn.org/stable/modules/calibration.html ; https://scikit-learn.org/stable/modules/cross_validation.html ; https://mapie.readthedocs.io/en/stable/api/classification/ ; https://shap.readthedocs.io/ ; https://doi.org/10.1136/bmj-2023-078378 ; https://doi.org/10.1136/bmj-2024-082505 .

### END FILE: scikit-learn.md

## 13. Start execution now

Inspect the workspace, report actual prerequisites and blockers, create the project instructions and BUILD_STATUS, then implement Phase 0 and proceed through the gated roadmap. Run real tests and launch the application. Return actual files changed, working commands, metrics provenance and unresolved gaps. Do not stop after presenting a plan.
