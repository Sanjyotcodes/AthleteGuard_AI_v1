 # UI enhancement status — sporty UI + interactive tactics board

**Date:** 2026-11-29 · **Workspace:** `D:\AthleteGuard-Claude\athleteguard-ai` (a copy of the shipped
`athleteguard-ai` bundle; the original folder was left untouched and used as the pristine baseline) ·
**Model:** `ag-v1-95b2f2b9ee73` (unchanged) · **Fixed cutoff used for evidence:** Team A, 2021-08-15.

This round is presentation only. No retraining, recalibration, threshold, endpoint, record, protocol or Python
dependency change. Scope note and design decisions: `docs/ui/UI_DECISIONS.md`.

## 1. What was delivered
- **New visual system** (all routes): light canvas, graphite-green navigation, turf/lime accents, measured status
  pairs (label + shape + colour), Barlow Condensed headings + Inter body (both bundled locally, OFL-1.1), tabular
  numerals, 8px spacing, pitch-line motifs. Dark-blue theme retired.
- **Player identity layer** (`src/adapters/players.ts`): stable `athleteId` key; versioned UI alias
  (`Player A14`, from `roster-aliases.v1.json`), deterministic illustrative jersey (no faces, no traits), short +
  copyable full source ID. Optional owner overrides in `src/adapters/identity-overrides.ts` (empty).
- **Tactics board** (`#/tactics`, new nav item): Proposed XI · Staff draft with 4-3-3 / 4-2-3-1 / 3-5-2, 11 empty
  slots by default, 2D SVG pitch + lazy 3D pitch sharing one reducer, synchronized XI table, ordered bench,
  squad pool, side drawer (alias, source ID, planning role, status, calibrated probability or reason, readiness,
  baseline, adherence, report age, cutoff, mode, profile link), staff role entry, bench alternatives with explicit
  role filter, side-by-side compare, assign / swap / bench / return-to-pool / undo / reset (in-app `<dialog>`),
  explicit formation reconciliation, expand (Fullscreen API → CSS fallback), 3D camera buttons (zoom, rotate,
  tilt, focus, reset, gesture lock), click + keyboard + touch + optional HTML drag-and-drop. Pending note for
  Best-XI / substitute recommendation (no fake AI button).
- **Overview**: read-only tactics preview card added; every original panel kept.
- **AI analysis tab**: 5-step reading order (anchors only), endpoint timeline card, deterministic plain-language
  probability / status / conformal / SHAP summaries, ✓/✕ conformal set display, "0 = no contribution" reference,
  log-odds units, opt-in "Show all 61 contributions", reliability panel; all original panels kept.
- **Model lab**: reading order, denominators strip, measured-vs-target table (direct comparison of returned
  values to returned targets; zero-Alert burden flagged as context, SHAP stability pending), glossary, chart axis
  labels, PR prevalence reference, full curve-point table, extra already-returned fields (empty sets,
  specificity, log loss, unknown-outcome days, bootstrap method/replicates). Original order and content kept.

## 2. Changed / added files
Frontend (`frontend/`): `package.json`, `package-lock.json`, `tsconfig.json` (+`resolveJsonModule`),
`index.html` (theme colour), `playwright.config.ts` (+optional `PW_CHROMIUM`), `src/main.tsx` (now bootstrap),
`src/App.tsx`, `src/style.css` (rewritten), `src/services/api.ts` (moved from `src/api.ts`, unchanged),
`src/lib/format.ts`, `src/design/tokens.ts`, `src/components/{ui,charts}.tsx`,
`src/components/analysis/{Analysis.tsx,interpret.ts}`, `src/components/player/PlayerAvatar.tsx`,
`src/components/pitch/{Pitch2D.tsx,Pitch3D.tsx,capability.ts}`,
`src/pages/{SquadOverview,AthleteView,CheckinView,AlertsView,ReplayView,ModelLab,DatasetView,TacticsWorkspace}.tsx`,
`src/features/lineup/{types,formations,reducer,storage,useLineup}.ts`,
`src/adapters/{players.ts,identity-overrides.ts,roster-aliases.v1.json}`, `tests/lineup.test.ts`,
`e2e/{tactics,screens,perf}.spec.ts` (`e2e/core.spec.ts` unchanged), `dist/` (rebuilt).
Scripts: `scripts/ui_protect_hashes.py`, `scripts/ui_api_snapshot.py`, `scripts/ui_build_aliases.py` (all read-only).
Docs: `docs/ui/*`, `docs/skills/tactical-ui.md`, README (UI section), BUILD_STATUS (addendum).
`demo/dashboard.png`, `demo/mobile.png` were overwritten by actually running the original `core.spec.ts`.
**Not changed:** `backend/`, `ml/`, `configs/`, `research/`, `data/`, `models/`, `requirements*.txt`, `PLAN_AND_SKILL.md`.

## 3. Dependencies (exact pins, checked 2026-11-29)
| Package | Version | License | Kind | Notes |
|---|---|---|---|---|
| three | 0.187.0 | MIT | runtime | published 2026-10-30; no install scripts |
| @react-three/fiber | 9.8.2 | MIT | runtime | stable v9; peer `react >=19 <19.4` satisfied by 19.2.0 |
| @fontsource/barlow-condensed | 5.3.0 | MIT pkg / OFL-1.1 font | runtime asset | latin 600/700 only |
| @fontsource-variable/inter | 5.3.0 | MIT pkg / OFL-1.1 font | runtime asset | unicode-range subsets; browser loads latin only |
| @types/three | 0.187.0 | MIT | dev | |
| @axe-core/playwright | 4.11.3 | MPL-2.0 | dev | accessibility scan in e2e |
No `--force` / `--legacy-peer-deps`; `npm ls` clean. Drei, Motion, dnd-kit, shadcn, DiceBear, GSAP not installed.

## 4. Tool setup actually performed
- Playwright test runner (already a dev dependency) with the **already-installed** Chromium headless shell build
  1234 via `PW_CHROMIUM` (the lockfile's 1.56.1 expects build 1194; no browser was downloaded).
- Claude Code's bundled `dataviz` skill: chart colours validated with its palette script (SHAP pair and series
  colours pass lightness, chroma, CVD, normal-vision and 3:1 contrast checks on white).
- **Not set up:** Playwright MCP, Context7, shadcn MCP, Chrome DevTools MCP, Figma MCP (none needed; no MCP or
  editor config written). `anthropics/skills` frontend-design was not fetched or reviewed.

## 5. Test results (all executed 2026-11-29 on this machine)
| Check | Result |
|---|---|
| Backend `pytest -q` (original suite, original `.venv` interpreter, Python 3.11.9) | **27 passed** before and after |
| `npm run build` (tsc + vite) | **pass** (chunk-size advisory only) |
| `npm run test:unit` (pure lineup reducer/storage, Node 24.18 `node --test`) | **13/13 pass** |
| `e2e/core.spec.ts` (original, unmodified) | **2/2 pass** on baseline and after |
| `e2e/tactics.spec.ts` (new) | **13/13 pass** |
| Protected-file hashes (42 files: data/raw, data/processed, models/trained, configs, research incl. results & protocol, ml, backend, requirements-lock; SQLite excluded) | **unchanged** |
| API parity, 4 fixed team/date cases (80 squad rows, 16 profiles, alerts, metrics, dataset) | **0 differences** |
| axe (wcag2a/aa, 21a/aa, 22aa) on overview, tactics, athlete AI analysis, model lab, data, alerts, check-in, replay | **0 violations of any impact** |

The new e2e suite covers: overview → athlete → profile → AI explanation → tactics → click-to-place → slot menu
assignment → bench → staff role → bench→slot substitution → undo → bench alternatives with role filter → compare
→ swap in → undo → formation change + explicit reconcile → team/date switch (clean drafts) → return to saved
scoped draft → storage contains references only → reset with confirmation (cancel + confirm) → undo → profile
link; **no `/replay/outcome` request from any tactics flow**; keyboard-only assign/swap/undo; touch-only on a
390×844 touch context (tokens ≥44px); 3D lazy load, label click selection, camera buttons, formation reflow, real
`WEBGL_lose_context` loss → 2D with draft intact; WebGL disabled → 2D + disabled 3D + charts still render;
`localStorage` throwing → board works with "Unsaved" label; corrupt saved draft → recovered notice; CSV export
header/rows, search (alias), status filter, sort, all 4 cohorts, ROC/PR switch, dataset tabs; no page-level
horizontal overflow on 9 routes at 1440×900, 1024×768, 768×1024, 390×844; no console errors or page errors.
The existing sandbox what-if, review save and explicit replay reveal are exercised by the unmodified core spec.

## 6. Screenshots
`docs/ui/screenshots/before/` (shipped build; 1440×900, 390×844) and `docs/ui/screenshots/after/` (all four
viewports, every route + tactics 2D, populated draft, 3D, touch). Browser: Chromium headless shell 1234,
reduced motion on unless stated, Team A 2021-08-15, build `index-DWxKGF4G.js`.

## 7. Performance evidence (measured, `PERF=1 npx playwright test perf`)
Hardware: Intel Core i5-8265U, Intel UHD Graphics 620, 8 GB RAM, Windows 11; Chromium headless shell 1234.
- Navigation to visible 3D labels: **1.29 s** (includes lazy 3D chunk from local server).
- requestAnimationFrame callbacks during 3 s idle on the 3D board: **0** (before and after interaction) —
  on-demand rendering does no idle work.
- Click → selected state on 3D labels: **120–240 ms** including Playwright assertion polling.
- JS heap after interaction: **14 MB**.
Bundle (gzip -9): main JS 183.9 → **206.4 KB**; CSS 7.9 → **11.3 KB**; lazy 3D chunk **255.2 KB** (loaded only
when 3D is shown); local WOFF2 fonts 272 KB total on disk (browser fetches the latin subsets only).
No FPS, Lighthouse or low-end-device figures are claimed.

## 8. Scientific / data-display parity
`docs/ui/DATA_DISPLAY_INVENTORY.md` lists every baseline field, chart, table, limitation and interaction; all
are retained in the same tabs/order with no new collapsed containers around existing evidence. Numerical
parity is proven by the API snapshot diff (not screenshots). The frontend computes no status, threshold or
metric; the "Met / Not met" verdicts only compare returned values to returned targets. Null stays "—".
Probabilities are labelled readiness decline, never injury; SHAP stays in raw log-odds.

## 9. Asset / provenance manifest
| Asset | Origin | License |
|---|---|---|
| Jersey avatars, brand mark, pitch markings (SVG), 3D pitch texture & pawns | procedural, authored in this repo | project |
| `roster-aliases.v1.json` | generated by `scripts/ui_build_aliases.py` from anonymized IDs | project; aliases are presentation only |
| Barlow Condensed | The Barlow Project Authors via Fontsource | OFL-1.1 |
| Inter | The Inter Project Authors via Fontsource | OFL-1.1 |
| Icons | lucide-react (existing) | ISC |
No remote avatar, texture, HDRI, font or model requests; no photos; no real-player likenesses.

## 10. Future name / photo / role integration
Add consented entries to `src/adapters/identity-overrides.ts` (preferredName/displayName, local `photoAsset`
under `frontend/public`, shirtNumber, trusted `positions`, required `provenance`), then rebuild. Stored IDs,
predictions and features are unaffected; broken photos fall back to the jersey. Supplied positions are shown in
the role editor; staff roles remain separate.

## 11. Tactical-draft storage limitations
Browser `localStorage` only, key `athleteguard.lineup.v1|team|cutoff|mode`; per browser/profile, not
synchronised between staff, not backed up, lost if site data is cleared; never sent to the API or research
artifacts. Stores slot/bench/unplaced references and staff roles only — no health values or outcomes. IDs are
re-validated against the scoped roster on every load.

## 12. Unresolved gaps / not verified
- Only Chromium (headless shell 1234, likely software GL) was exercised; Firefox, Safari/macOS, a physical touch
  device and a real screen reader were **not** tested. Automated axe results do not prove full accessibility.
- Fullscreen / CSS-expanded board, HTML drag-and-drop and mouse-orbit gestures were implemented but have no
  automated test. The camera *buttons* are tested.
- Playwright 1.56.1 ran against a newer cached Chromium build via `executablePath`; `npx playwright install
  chromium` gives the matching build if preferred.
- Large-chunk advisory remains (main 206 KB gzip). Route-level code splitting was not attempted.
- No staff-reviewed lineup, medical optimisation, model-accuracy change or mentor feedback is claimed.
