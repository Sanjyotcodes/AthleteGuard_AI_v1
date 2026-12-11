# Data-display inventory (baseline before the UI enhancement)

Recorded 2026-11-29 from the shipped `frontend/src/main.tsx` (sha256 `41c627ad…`, 2,212 lines) and
baseline screenshots in `docs/ui/screenshots/before/` (Chromium headless 1234, 1440×900 and 390×844,
Team A, cutoff 2021-08-15, reduced motion). Every item below must remain visible after the redesign; the
"After" column records how it was reconciled (filled in at handover, see `UI_ENHANCEMENT_STATUS.md`).

Disclosure state at baseline: **no collapsed sections exist.** Tabs exist in exactly two places
(athlete page: *Athlete history* [default] / *AI analysis*; dataset page: *Provenance & quality* [default] /
*Data dictionary* / *Endpoint & validation protocol*). All other evidence is visible on page scroll.
Tables scroll horizontally inside `.table-wrap` on narrow screens.

## Global shell (all routes)
| Item | Source | After |
|---|---|---|
| Brand "AthleteGuard AI · Performance workspace" | static | kept |
| Nav: Squad overview, Athletes, Check-in & what-if, Review queue (+ WATCH count badge), Season replay, Model lab, Dataset & methods | static + `squad.counts.WATCH` | kept; *Tactics board* added |
| Sidebar: "Local research prototype", "SoccerMon · Football / Classical machine learning", model-loaded state | `/health.model_ready` | kept |
| Breadcrumb + page title + subtitle | route | kept |
| Mode label HISTORICAL REPLAY / SANDBOX | route | kept |
| Team selector, Morning cutoff date (min/max from dataset), Refresh button (hidden on Model lab / Data) | `/dataset` | kept |
| Prototype banner "Decision-support research prototype; not a diagnosis, medical clearance or prescription." + "3-day readiness horizon" | static | kept |
| Footer: model version (or "No locked model"), "SoccerMon historical data"/"Isolated sandbox" | `/health` | kept |
| Loading / error-with-retry / empty states | `useResource` | kept |

## Squad overview `/`
| Item | After |
|---|---|
| 4 stat cards: Alert, Watch, Routine monitoring, Insufficient data (= INSUFFICIENT_DATA + MODEL_UNAVAILABLE) each with note text | kept |
| Readiness over time area chart (team mean, prior 28 days, 0–10 axis, tooltip "Readiness / 10"), legend | kept |
| Scoring coverage: ring scored/n, mean probability among scored, 5-bin probability distribution (0–20 … 80–100%), caption "not injury probability" | kept |
| Roster table (see Athletes) | kept |
| Context strip: quality rule text | kept |

## Athletes `/athletes` (Roster)
| Item | After |
|---|---|
| Title "Squad roster", "x of n athletes · anonymized source IDs" | kept |
| Export CSV (athlete_id, as_of, mode, status, probability, reporting_adherence of filtered list) | kept, identical columns |
| Search by athlete ID; status filter (all 5 statuses); sort (Review priority = server order, Readiness low first, Athlete ID) | kept; search also matches UI alias |
| Columns: Athlete (short ID + team · source ID), Monitoring status badge, 3-day decline % (1 dp) or dash + first reason, Latest readiness /10, 7-day reporting % + bar, Review (eye) button | kept; avatar becomes jersey + alias, short ID still shown |
| Empty "No athletes match" | kept |

## Athlete profile `/athletes/:id`
| Item | After |
|---|---|
| Header: "Athlete <short>", full ID, "Open sandbox" | kept; alias added, full ID copyable |
| Tab *Athlete history* (default): Personal readiness history chart with dashed past-only baseline; PredictionCard; Recorded training load bar chart; Model probability history line (0–100%, nulls = abstentions); Recorded injury reports (last 12, reversed) or empty "Absence of a report…" | kept, same order |
| Tab *AI analysis*: PredictionCard; Interpretation & limits (endpoint definition, review note, Injury prediction unavailable + reason, Alert/Watch thresholds caption); Explanation | kept; reading-order guide, endpoint/probability/conformal plain-language blocks added |
| PredictionCard fields: probability (1 dp), probability_kind, status badge, conformal set (Unavailable / Empty set · review required / Decline / No decline), nominal coverage, "classification set, not a personal confidence interval" caption, every reason, baseline reports /28, 7-day reporting, report age (d) | kept |
| Explanation: top 10 drivers (label, value, baseline, category, signed contribution 3 dp, diverging bar with zero), legend lower/higher model output, equation base + contributions = model output log-odds, note + "Top 10 shown; the reconstruction uses every feature", unavailable states | kept; zero-reference label, units and N-of-M count added |

## Check-in & what-if `/check-in`
Sandbox banner; athlete select (short ID · status); readiness 1–10 (required), freshness 1–5, sleep quality 1–5, sleep hours 0–24; persist checkbox + mode caption; Run what-if / Save & score; Clear inputs; "How to read the result" panel; result notice + note + out-of-distribution list; before/after PredictionCards; sandbox Explanation; errors. **After:** all kept; select labels add alias.

## Review queue `/alerts`
Filter Alert & Watch / Alert only / Watch only; cards: athlete link, status badge, probability, Acknowledged chip, reasons or default text, reporting %, staff note textarea (2000), Acknowledge & save / Save review, last saved time or "Review never changes the model state.", error; empty state text. **After:** kept; jersey + alias added.

## Season replay `/replay`
Date heading, Previous/Next day over valid dates, cohort chip, athlete select, snapshot ID, model version, outcome horizon, hidden-outcome notice, Reveal button (busy/revealed states), PredictionCard, revealed panel (title Observed decline / No observed decline / Outcome unknown, 3 day observations, anchor threshold, lead time, note). **After:** kept; outcome still only on explicit click; lineup UI never requests `/replay/outcome`.

## Model lab `/model-lab`
Champion + version; cohort selector (4 cohorts); stat cards AUROC (target ≥0.70), Average precision (+prevalence), Brier, Conformal coverage (nominal 90%); amber target notice; Calibration chart + slope/intercept/target; ROC / PR switch + chart + bootstrap interval + valid replicates; Coverage & burden facts (11 rows); Held-out baseline comparison table (excluding acwr_coupled_1_5 / locked_model_on_acwr_rows rows) + ACWR coverage caption; Development comparison table; Missing-report stress table + caption; Research pending list; Limits of the evidence list.
**After:** all kept in the same order beneath an added measured-vs-target / glossary block.

## Dataset & methods `/data`
4 count cards; tabs Provenance & quality (SoccerMon attribution, Zenodo link, license link, date range, SHA-256, caption; Reporting completeness bars; Team and season membership table + membership caption; Local data handling notice), Data dictionary (full text), Endpoint & validation protocol (full text). **After:** kept.

## API fields returned but not rendered at baseline (recorded, not newly required)
`/metrics`: `data_provenance` (archive SHA), `team_uuid_overlap`, per-baseline `kind`/`metrics` objects for ACWR rows, `cluster_bootstrap.method`/`requested_replicates`/`failed_replicates`, `uncertainty.empty_fraction`/`n`, `specificity`, `log_loss`, `unknown_outcome_rows`. `/squad` rows: `readiness_baseline`, `load_7d`, `team_id`. The redesign surfaces `readiness_baseline`, `load_7d` (player drawer / compare), `specificity`, `log_loss`, `empty_fraction`, bootstrap method/replicates additively; nothing is removed.
