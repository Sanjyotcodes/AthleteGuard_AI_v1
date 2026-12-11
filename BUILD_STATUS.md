# AthleteGuard AI — build status

Local prototype implemented and packaged. **Not all original acceptance gates are verified**: browser interaction/viewport checks are blocked by the managed preview relay. Research targets were not achieved; no claim of clinical validation.

## Completed work

- Phase 0: inspected empty workspace, initialized isolated Git repo, Python 3.11.18 and Node 24.22.3; AGENTS.md / CLAUDE.md and verbatim specialist-skill extraction.
- Phase 1: official SoccerMon subjective.zip, published MD5 match, SHA-256, normalized real tables, scale/source dictionary, duplicate/missingness and cohort audit. 50 athletes, 17,008 wellness rows, 16,265 sessions, 162 injury reports; archive/publication differences explicitly retained.
- Phase 2: frozen readiness endpoint and date-only cutoff; shared calendar/personal feature builder; unknown follow-up handling; past-only tests; protocol/config/split hashes.
- Phases 3–4: actual LR/XGBoost population/personalized development comparisons, athlete-disjoint diagnostic, separate sigmoid-calibration / MAPIE LAC / policy blocks, SHAP training-only background and reconstruction check; locked model ag-v1-95b2f2b9ee73. XGBoost 3.1.2/SHAP incompatibility resolved by CPU XGBoost 3.0.5 before lock.
- Phase 5: untouched temporal/external evaluation after lock; baseline comparisons, calibration/ROC/PR, uncertainty coverage, abstention and 100-replicate athlete-cluster intervals. 10/30/50% missing-wellness stress executed with fixed original labels, no retraining.
- Phase 6: all eight logical modules implemented (AI analysis is athlete tab); single API namespace, SQLite records/snapshots/reviews, honest model-unavailable/abstention, ephemeral what-if and timestamped isolated check-in, explicit immutable-snapshot outcome reveal.
- Phases 7–8: tests, frontend build, responsive/accessibility implementation, README with Windows/POSIX local launch, source/data/model ZIP, dependency locks, reproducible real demo selector and research backlog. No speculative 3D/motion work added while browser gate remains unresolved.

## Executed verification

27 pytest tests passed; actual XML in demo/pytest-results.xml. Tests cover temporal/athlete leakage, calendar and availability, labels, quality, missing/zero load, aggregation, batch/API/serialization parity, SHAP reconstruction, one-class rejection, schema and trust-layer fallback, invalid inputs, sandbox isolation/input sensitivity, persisted reviews and explicit replay reveal.

TypeScript + Vite production build passed. A chart-containing bundle produces a size advisory (~185 KB gzip); no build error.

Fresh Python 3.11 environment installed requirements-lock.txt entirely from local cache with --offline. ZIP extracted and every packaged member hash checked. Separate local process launched scripts/start.py from extracted folder, health/data/model ready, frontend HTML/assets HTTP 200, real roster 25 athletes, actual SHAP inference. Details and smoke p50/p95 in demo/startup-check.json. Server stopped after check.

Browser preview blocked: managed relay timed out opening browser port 4173 after adapter fix and a retry following shared-browser initialization. No browser clicks, responsive screenshots, console checks or Playwright tests are falsely reported as passed. Runnable E2E suite and manual checklist included. Windows/macOS launch paths not executed here.

## Actual outcomes

TeamA 2021 AUROC 0.559748; TeamB combined AUROC 0.564399. AUROC target >=0.70 not achieved. Strict Alert policy sensitivity/burden target infeasible on development; zero strict Alerts in held-out evaluation. Watch/Routine/Insufficient states are real. No post-test tuning. Results and targets separated in API/UI.

## Remaining scope

Independent readiness-episode onset definition / event-level sensitivity / lead-time aggregation; paired model-difference clustered inference; 1000-replicate extensions; 100-refit SHAP stability; per-athlete calibration; decision curves; label validity; TRIPOD+AI / PROBAST+AI manuscripts pending. Injury model disabled because negative ascertainment unsupported. Raw soreness/stress/mood excluded from model until independent direction verification. Optional RF/LightGBM and visual 3D omitted.

## Ownership handoff

M1 data loader/preprocessing/audit; M2 endpoint/features/protocol; M3 modeling/calibration/evaluation; M4 SHAP/MAPIE/policy/stress; M5 API/UI/database/launch/tests. Work implemented in one Codex project; no claim of five independent human reviews. Claude comparison must use a separate folder/database and record protocol/artifact parity.

## Delivery

Source, built frontend, licensed anonymized archive/processed data, frozen model and measured results included. Virtualenv/node_modules/Git internals/SQLite/test submissions/secrets excluded. Final ZIP integrity and contents recorded in PACKAGE_MANIFEST.json. The environment cannot create the chat-designated /codex output directory (parent is not writable; administrator utility unavailable). ZIP remains preserved in the working workspace pending an accessible delivery path.

## UI enhancement addendum (2026-11-29, Claude Code, separate folder `D:\AthleteGuard-Claude\athleteguard-ai`)

Presentation-only round requested by the project owner (football-studio theme, player identity layer, 2D/3D
staff tactics board, clearer AI-analysis / Model-lab reading). Backend, ML, data, model, configs, research and
Python dependencies unchanged — verified by `scripts/ui_protect_hashes.py` (42 files) and a 0-difference API
snapshot diff over 4 fixed team/date cases. Executed here on Windows 11 / Python 3.11.9 / Node 24.18:
pytest 27 passed (before and after); `npm run build` pass; `npm run test:unit` 13/13; Playwright (Chromium
headless shell 1234) original `core.spec.ts` 2/2 and new `tactics.spec.ts` 13/13; axe 0 violations on 8 pages.
This resolves the earlier "browser preview blocked" gate for Chromium only; other browsers, physical touch
devices and screen readers remain unverified. Details: `docs/ui/UI_ENHANCEMENT_STATUS.md`.
