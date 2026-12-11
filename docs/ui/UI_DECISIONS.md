# UI enhancement — scope note and visual decision record

**Date:** 2026-11-29 · **Scope owner:** project owner's "Sporty UI and interactive tactics redesign" request.

## Narrow scope update (supersedes parts of PLAN_AND_SKILL.md §6 for presentation only)
The owner's request explicitly supersedes three *presentation* restrictions in the original plan: the
suggested dark-blue palette, the avoid-WebGL/Three.js guidance, and the decorative-only pitch. Nothing else
changes. The frozen endpoint (`readiness_decline_3d`), anonymization, inference, historical cutoff, splits,
thresholds, calibration, conformal predictor, SHAP units and medical-claim restrictions are untouched. No
hashed protocol/config file was edited (verified with `scripts/ui_protect_hashes.py`). `PLAN_AND_SKILL.md`
is preserved unchanged.

## Visual direction: football performance studio
- **Canvas** light neutral `#F4F6F2`, white cards, ink `#17211C`, secondary ink `#4B5A51`, borders `#D7DED6`.
- **Graphite-green navigation** `#18251C`; **turf** `#154A32` / stripe `#1A5639`; line markings `#F3F8EB`.
- **Lime** `#C8F05A` only on dark surfaces or as a fill behind dark text — never as text on white.
- **Status pairs** (text on tint, always with label + icon/shape mark): Alert `#B42318/#FEE4E2`,
  Watch `#8A4B08/#FFF1D6`, Routine `#17623D/#E4F4E8`, Insufficient `#46525B/#EDF0F2`.
- **Type:** Barlow Condensed 600/700 (OFL-1.1, bundled via Fontsource) for headings, numbers on cards and
  pitch labels; Inter Variable (OFL-1.1, bundled) for body/data with tabular numerals. System fallbacks.
  Body 16px, task labels ≥14px.
- **Structure:** 8px spacing scale; pitch-line motif (thin centre-circle/halfway lines) in page headers and
  card corners; jersey-shaped avatars; match-sheet style cards for bench/XI.

## Interaction decisions
- Tactics board is a **staff draft**: never auto-filled, never ranked by risk, local browser storage only.
- One canonical lineup reducer feeds the 2D SVG pitch, the 3D pitch, the XI list, the bench and the drawer.
- 2D works with no WebGL; 3D is lazy-loaded, `frameloop="demand"`, DPR [1, 1.5], no shadows/postprocessing,
  no remote assets. Reduced-motion users and low-capability devices default to 2D.
- Every assignment can be done with click/tap or keyboard (selects/buttons); HTML drag-and-drop is an extra.

## Dependency rationale (exact pins)
| Package | Version | License | Why |
|---|---|---|---|
| three | 0.187.0 | MIT | procedural pitch + tokens; also provides `OrbitControls` (so Drei is not needed) |
| @react-three/fiber | 9.8.2 | MIT | stable React-19 renderer line (peer `react >=19 <19.4`); v10 is alpha — not used |
| @types/three | 0.187.0 | MIT | types (dev) |
| @fontsource/barlow-condensed | 5.3.0 | OFL-1.1 (font), MIT (package) | local athletic heading face |
| @fontsource-variable/inter | 5.3.0 | OFL-1.1 (font), MIT (package) | local body/data face |

Not adopted: Drei (only OrbitControls/Html needed — covered by three + DOM overlay), Motion (CSS transitions
suffice), dnd-kit (native HTML DnD as optional layer; click/keyboard is the primary path), shadcn (existing
components restyled; native `<dialog>` used for the confirmation), DiceBear (local procedural jersey SVG
instead of third-party artwork), GSAP/physics/Spline.
