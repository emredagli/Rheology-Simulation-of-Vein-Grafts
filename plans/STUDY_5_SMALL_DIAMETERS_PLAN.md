# Study 5 plan: do the graft rules hold for 0.1 to 0.9 mm vessels?

> **Status:** draft for review by Emre Dağlı and Ahmet Biçer (2 December 2026). Phase 0
> (numerics at 0.1 mm) has been run; Series A and B have not. Branch: `study-05-diameter-range`.

**Related documents:**

- [Phase 0 findings: why 0.1 mm was slow, and how to fix it](../study5/phase0/PHASE0_FINDINGS.md)
  (numerical notes, all test results, the Study 3 side finding, how to reproduce)

## Contents

- [1. Goal](#1-goal)
- [2. What we expect, and why](#2-what-we-expect-and-why)
- [3. Why 0.1 mm was slow or crashed before](#3-why-01-mm-was-slow-or-crashed-before)
- [4. How to make it a controlled experiment](#4-how-to-make-it-a-controlled-experiment)
- [5. Inflow Q(t) for each diameter](#5-inflow-qt-for-each-diameter)
- [6. Blood properties at small diameters](#6-blood-properties-at-small-diameters)
- [7. Work plan](#7-work-plan)
- [8. Case list and run time](#8-case-list-and-run-time)
- [9. Outcome and how we judge the formulas](#9-outcome-and-how-we-judge-the-formulas)
- [10. Lymphaticovenular anastomosis (LVA): a separate Study 6](#10-lymphaticovenular-anastomosis-lva-a-separate-study-6)
- [11. Risks and limits](#11-risks-and-limits)
- [12. References](#12-references)
- [13. Assumptions](#13-assumptions)
- [14. Questions](#14-questions)

---

## 1. Goal

Studies 1 to 4 derived and tested two rules for a vein graft between a **1 mm** donor artery
(diameter D1) and a larger recipient (D2):

- graft diameter **D3 = √(D1·D2)**
- graft length **L_min = 0.14·Re_peak·(D3 − D1)**, which is about 6·(D3 − D1) at the
  1 mm flow (Re_peak = 44)

Study 5 asks:

1. Do both rules still hold for donor vessels of **0.1 to 0.9 mm** (supermicrosurgery:
   perforator-to-perforator flaps, fingertip replantation)?
2. If not, how large is the deviation, and what is the corrected rule?
3. Do the other conclusions (7° taper removes the disturbance, sutured joints behave
   almost like sudden steps, elastic walls change little) still hold?

Lymphatic-to-vein anastomosis (LVA) has a different fluid, different pressures and no
heartbeat. It is planned as a **separate Study 6** (section 10), as Ahmet suggested.

## 2. What we expect, and why

The flow in these models depends only on a few dimensionless numbers, not on the
diameter itself:

| Number | Meaning | 1 mm (Studies 1 to 4) | 0.1 mm |
|---|---|---|---|
| Re_peak = ρ·U·D/μ | inertia vs viscosity: how strongly the jet keeps going after a step | 44 | about 0.1 to 0.2 |
| Womersley α = (D/2)·√(ωρ/μ) | how much the pulse shapes the velocity profile | 0.75 | 0.075 |
| D2/D1, D3/D1, L/D1, taper angle | the geometry | | |

Consequences:

- **Below about 0.5 mm the flow is almost "creeping" (Stokes) flow.** It has hardly any
  inertia, so the jet behind a suture line does not shoot far. The disturbed zones become
  much shorter than at 1 mm.
- **The length rule will need a correction.** L_min = 0.14·Re_peak·(D3 − D1) is a straight
  line through zero, fitted for Re_peak 21 to 88. At Re_peak = 0.2 it predicts an almost
  zero graft length. But a backflow zone never disappears completely: in creeping flow a
  sudden expansion keeps a small corner vortex of about 0.45 to 0.6 step heights
  (Oliveira, Pinho and Schulte 1998 [R1]; Moffatt 1964 [R3]; Macagno and Hung 1967 [R4]).
  We expect a rule of the form `recovery = h·(a + b·Re_peak)` with a floor a > 0.
- **"6·(D3 − D1)" is only the 1 mm value.** It already changes with flow; at 0.5 mm the old
  formula gives about 0.6·(D3 − D1).
- **D3 = √(D1·D2) should still hold.** It splits the diameter change equally between the two
  suture lines. In creeping flow the corner vortex scales with the step height, so the
  equal split should still minimise the total disturbance. This has to be checked.
- **Murray's law keeps the wall shear constant.** With Q ∝ D³ the Poiseuille wall shear
  stress is the same at every diameter (Sherman 1981 [B2]). If small vessels carry more flow
  than Murray predicts (section 5), their wall shear is higher, which is good for patency.

## 3. Why 0.1 mm was slow or crashed before

The settings of the earlier 0.1 mm attempt are not in either repository, so the cause
cannot be proven yet. With the current case generator (`scripts/make_cases.py`) we found
two concrete causes:

**Cause A: the mesh is defined in absolute millimetres.** `DR = 0.03 mm` (radial cell),
`DX_FINE = 0.08 mm`, `DX_SUTURE = 0.02 mm`, `BITE = 0.15 mm`, `GATHER = 0.5 mm`,
`L_IN = 5 mm`, recipient 20 mm, `FINE_AFTER_STEP = 6 mm`, and `R0 = 0.0005 m` in the inlet
code (`scripts/case_template/0/U`). At 0.1 mm the radius (0.05 mm) gets only **2 radial
cells**, and the suture zone is wider than the vessel. Such a case is wrong or unstable.

**Cause B: if the mesh is scaled with the diameter, the time step collapses.** The
generator limits the time step by the viscous number ν·Δt/Δr² ≤ 3.5, because the one-loop
PISO solver oscillated above that at 1 mm. Δr shrinks with D, so Δt shrinks with D²:

| D1 | Re_peak (Murray) | α | Δt limit (viscous) | Δt limit (Courant) | Steps for 3 heartbeats |
|---|---|---|---|---|---|
| 1.0 mm | 44 | 0.75 | 0.96 ms | 0.28 ms | about 9,400 |
| 0.5 mm | 11 | 0.37 | 0.24 ms | 0.28 ms | about 10,800 |
| 0.3 mm | 4 | 0.22 | 0.09 ms | 0.28 ms | about 30,000 |
| 0.1 mm | 0.44 | 0.075 | 0.0096 ms | 0.28 ms | about 270,000 |

A simple 1 mm case takes about 5 minutes (9,400 steps), so a simple 0.1 mm case takes about
2.5 hours and a sutured one (finer cells) several days. This matches the "10 times slower"
experience.

**Remedy to test (Phase 0):**

1. Write every length in the generator as a multiple of D1, including the inlet code.
2. Drop the viscous-number limit and let only the Courant number set Δt. For that, use real
   PIMPLE iterations (`nOuterCorrectors` 3 to 5 with `residualControl`), which treat the
   viscous term implicitly and do not need the limit.
3. Make the solver tolerances relative (`relTol`) or scale them with the flow, because the
   absolute velocity tolerance (1e-7 m/s) gets coarse when velocities are 10 times smaller.
4. Fallback, if the transient is still too slow below 0.3 mm: at α < 0.1 the flow is
   quasi-steady, so the solution at each moment equals a steady solution at that moment's
   flow rate. Then about 20 steady runs (`simpleFoam`) over the heartbeat give the same
   result. One full transient run checks this.

Each remedy is checked against a straight 0.1 mm tube, where the exact (Poiseuille and
Womersley) solution is known, and against an existing 1 mm case, which the new generator
must reproduce.

### Phase 0 result (2 December 2026)

Phase 0 has been run; details, all tables and the scripts are in
[study5/phase0/PHASE0_FINDINGS.md](../study5/phase0/PHASE0_FINDINGS.md). In short:

- **The real cause is a numerical oscillation.** With the Studies 1 to 4 solver setting
  (PISO, momentum predictor on) the flow oscillates once ν·Δt/Δr² goes above about 5. At
  0.1 mm the time step the flow itself allows is far beyond that. The oscillation creates
  fake velocities up to 50 times the real ones, and the adaptive time step shrinks to follow
  them (about 1e-6 s in the sutured case). That is the "10 times slower" run; when the time
  step cannot follow, the run fails. Cause B above is only half the story: even the
  viscous-limited Study 3 setting still oscillates at 0.1 mm.
- **Cause A is confirmed too:** the millimetre-fixed mesh (2 radial cells) runs fast but
  gives a wall shear 11 % too low.
- **Remedy 2 as written (outer correctors) does not work**: 3 outer correctors still
  oscillate; 30 converged outer iterations are stable but 13 times more expensive. Of six
  remedies tried, **`momentumPredictor no`** is the cheapest stable one.
- **With the momentum predictor off and a scaled mesh:** straight 0.1 mm tube within 0.1 % of
  Poiseuille (Courant 0.25); sutured 0.1 → 0.2 mm anastomosis 134 times faster (1.2 h instead
  of about 166 h for 3 heartbeats) and independent of the time step within 0.2 %.
- **Remedy 3 (tolerances) was not needed;** remedy 4 (steady fallback) works (0.5 %) but is
  not needed either.
- **At 1 mm the setting matters:** with the momentum predictor off, Courant 1 is too coarse at
  1 mm (17 % on the reversed wall shear at peak); Courant 0.25 brings it to 5 %. So Study 5
  uses one setting for all cases (predictor off, Courant 0.25) and reruns its 1 mm reference
  cases with it (question Q9).
- **First physics hint:** at 0.1 mm the sutured 1:2 anastomosis shows no backflow at peak flow
  (1.43 mm at 1 mm), as the creeping-flow theory of section 2 predicts for a smooth opening.
- **Side finding for Study 3:** the original 1 mm sutured run has wall-shear spikes (up to about
  28 Pa where the real value is about 1 Pa) in the slow-flow part of the heartbeat; the new
  setting removes them. Peak-systole results (backflow length) agree within 1 to 5 %, but the
  time-averaged OSI and RRT of the sutured cases in Studies 3 and 4 should be rechecked with the
  new setting.

## 4. How to make it a controlled experiment

The open question from the chat: in a controlled experiment one variable changes and the
rest stays fixed. Here, a smaller vessel also carries less flow, so diameter and flow
change together.

The answer comes from section 2: the physics depends on **Re, α and the diameter ratios**,
not on the diameter itself. A 0.3 mm vessel and a 1 mm vessel with the same Re, α and
ratios give exactly the same flow pattern, only scaled in size. So we split the study into
two series:

**Series A: controlled Reynolds sweep.** One geometry family in units of D1 (D2 = 2·D1, with
and without graft), one waveform shape, and only **Re_peak** changes: 0.2, 1, 3, 10, 20,
plus the existing 44 and 88. This is the controlled experiment: one variable changes. It
answers how the formulas depend on Re, without depending on the uncertain flow data. It
also matches Ahmet's suggestion: one setup for 0.1 to 0.9 mm with its own fixed waveform.

**Series B: realistic diameters.** Every D1 from 0.1 to 0.9 mm in steps of 0.1 mm (9
diameters, as Ahmet asked), each with its own literature-based Q(t) (section 5). This answers the clinical question ("what happens at
0.3 mm?"). Each case is then placed on the Re axis of Series A.

Series A gives the rule and Series B checks it in realistic conditions.

## 5. Inflow Q(t) for each diameter

### What the literature says

- **No one has measured the flow waveform in a human artery below 1 mm during surgery.**
  We found no such measurement and no CFD study at true supermicrosurgical sizes
  (≤ 0.5 mm). Study 5 would be the first, so the inflow must be built from scaling laws
  and from measurements at both ends of the range.
- **Our 1 mm anchor is plausible.** Murray scaling of our 1 mm flow (0.024 mL/s) to
  1.65 mm gives about 6.5 mL/min. Ultrasound in ALT and SCIP perforators of 1.65 mm gives
  about 5 to 6 mL/min (Kehrer 2020 [B10]). In rat femoral anastomoses of 0.6 to 1.2 mm a
  flow above 0.3 mL/min predicts patency (Shaughness 2017 [B13]).
- **Flow versus diameter:** Q ∝ D^n with n = 3.01 in rat arterioles (Mayrovitz and Roy
  1983 [B3]) and n = 2.76 in human retinal arteries of 39 to 134 µm (Riva 1985 [B4]).
  Wall shear stress is not constant along the arterial tree: about 0.3 to 1.3 Pa in large
  arteries and 1 to 5 Pa in arterioles (Reneman and Hoeks 2008 [B7]; Pries, Secomb and
  Gaehtgens 1995 [B6]). So n is between about 2.5 and 3 for our range.
- **The pulse flattens in smaller vessels.** Perforators of about 1.6 mm have a peak to
  mean ratio of about 2 and forward flow throughout diastole (Kehrer 2020 [B10]). Digital
  arteries have about 3 to 4 (Billig 2024 [B11]). Arterioles of 10 to 60 µm have
  (max − min)/mean of only 0.43, so peak/mean about 1.2 (Santisakultarm 2012 [B9]). No
  study shows backflow at ≤ 1 mm.
- **Our current waveform is too pulsatile for small arteries.** The scaled carotid
  waveform (Holdsworth 1999 [B19]) has peak/mean 4.75, more than perforators show.
- **The position of the donor changes Q(t).** Emre noted this earlier, and the data agree:
  digital arteries, flap perforators and the retina differ by a factor of 2 to 4 at the
  same diameter. Section 11 lists this as the main uncertainty.

### Proposed model

Mean flow:

> **Q̄(D) = 0.024 · D^n mL/s**, with D in mm. Base case **n = 2.76** (Riva 1985 [B4]),
> sensitivity n = 3 (Murray [B1], Mayrovitz [B3]).

Waveform: the same carotid shape f(t) (cycle mean 1), with its pulse amplitude scaled down:

> **Q(t) = Q̄(D) · [1 + s(D) · (f(t) − 1)]**, s(D) = M(D) / 4.66, **M(D) = 1.3 · √D**

M is the pulse amplitude (max − min)/mean. M(D) = 1.3·√D gives about 1.3 at 1 mm
(perforator value [B10]) and 0.41 at 0.1 mm (arteriolar value [B9]). This exponent is
**our own interpolation** between two datasets from two species. It is stated as an
assumption and bracketed by a steady flow (s = 0) and by the full carotid pulse (s = 1,
the current Studies 1 to 4 inlet).

Resulting values (n = 2.76, 70 bpm):

| D1 | Q̄ [µL/min] | peak / mean | Re_mean | Re_peak | α | Wall shear (Poiseuille) [Pa] | Old L_min factor 0.14·Re_peak |
|---|---|---|---|---|---|---|---|
| 1.0 mm (Studies 1 to 4) | 1440 | 4.75 | 9.3 | 44 | 0.75 | 0.86 | 6.2 |
| 1.0 mm (new waveform) | 1440 | 2.05 | 9.3 | 19 | 0.75 | 0.86 | 2.7 |
| 0.9 mm | 1077 | 1.99 | 7.7 | 15 | 0.67 | 0.88 | 2.2 |
| 0.7 mm | 538 | 1.88 | 5.0 | 9.3 | 0.52 | 0.94 | 1.3 |
| 0.5 mm | 213 | 1.74 | 2.7 | 4.8 | 0.37 | 1.02 | 0.7 |
| 0.3 mm | 52 | 1.57 | 1.1 | 1.8 | 0.22 | 1.15 | 0.25 |
| 0.2 mm | 17 | 1.47 | 0.55 | 0.8 | 0.15 | 1.27 | 0.11 |
| 0.1 mm | 2.5 | 1.33 | 0.16 | 0.21 | 0.075 | 1.49 | 0.03 |

The second row matters: **even at 1 mm the new, flatter waveform halves Re_peak** (44 → 19).
To keep the effect of the waveform apart from the effect of the diameter, Series B includes
a 1 mm anchor case with the new waveform.

Inlet profile: parabolic (instantaneous Poiseuille) as before. For α < 0.75 a Womersley
profile is unnecessary.

## 6. Blood properties at small diameters

- **Apparent viscosity falls in thin tubes** (Fåhræus-Lindqvist effect). The in-vitro law
  of Pries 1992 [B15] gives, relative to 1 mm: 0.97 at 0.5 mm, 0.93 at 0.3 mm, 0.88 at
  0.2 mm and 0.76 at 0.1 mm.
- **Base case:** keep Newtonian μ = 3.5 mPa·s (within about 15 % down to 0.1 mm), so Series
  A and B stay comparable with Studies 1 to 4.
- **Sensitivity:** one 0.1 mm case with μ = 3.0 mPa·s (Pries law), and one case with
  Carreau viscosity (Cho and Kensey 1991 [B18]). The Carreau case matters only inside the
  slow backflow zone; the mean wall shear rates here (250 to 450 1/s) are in the
  Newtonian range.

## 7. Work plan

### Phase 0: numerics at 0.1 mm (first, before anything else)

1. Make the generator scale-free: every length in `scripts/make_cases.py` and the inlet
   code as a multiple of D1; inlet Q̄ and waveform amplitude as case parameters.
2. Regression check: regenerate `step1_direct_D2-2.0mm` and `step2_graft_D2-2.0mm_L5mm` at
   D1 = 1 mm with the new generator; metrics must match `results/metrics.csv` within 1 %.
3. Straight 0.1 mm tube, 4 variants: (a) old absolute mesh, (b) scaled mesh with the
   viscous limit, (c) scaled mesh with PIMPLE outer correctors and only the Courant limit,
   (d) quasi-steady `simpleFoam` at 20 flow levels. Compare wall shear with Poiseuille,
   run time and stability. This should also explain the earlier crashes.
4. Same test on a sutured 0.1 mm joint (finest mesh, hardest case).
5. Pick the cheapest stable variant; record it in a "Numerical notes" section.

**Done when:** a 0.1 mm sutured case runs stably in under about 1 hour and the straight
tube matches Poiseuille wall shear within 1 %.

**Status (2 December 2026): steps 3 to 5 done** ([findings](../study5/phase0/PHASE0_FINDINGS.md)).
The tube matches Poiseuille within 0.1 %; the sutured case runs stably in 1.2 h (Courant 1)
on a shared machine, so the 1 hour target is about met. Step 2 was done for the mesh only
(the scaled generator reproduces the 1 mm `blockMeshDict` files exactly). Still open: step
1, moving the scaling into `scripts/make_cases.py` itself (Phase 0 used a separate
`study5/phase0/make_phase0.py`).

### Phase 1: Series A, controlled Re sweep

Geometry in units of D1, carotid shape with reduced pulse (M = 1.3, the 1 mm value), five
new Re_peak values: 0.2, 1, 3, 10, 20 (44 and 88 exist).

Per Re:

- direct 1 → 1.41 and 1 → 2 (step recovery lengths for the length-rule fit)
- graft 1 → 1.41 → 2 at three lengths (0.5, 1 and 2 times the predicted L_min with floor)
- graft diameter sweep D3 = 1.3, 1.55 at Re 1 only (is √(D1·D2) still optimal?)

Output: new fit `recovery = h·(a + b·Re_peak)`, D3 optimum vs Re.

### Phase 2: Series B, realistic diameters

D1 = 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8 and 0.9 mm with the Q(t) of section 5, plus the
1 mm anchor with the new waveform. D2 = 2·D1. One representative case from each study:

| Study | Case | Question |
|---|---|---|
| 1 | direct sudden step | how big is the disturbance at this size? |
| 1 | graft √(D1·D2), L = new L_min | does the corrected length rule hold? |
| 2 | direct 7° taper | does the taper still remove everything? |
| 3 | sutured direct | is a sutured joint still like a step? |
| 3 | sutured graft, L = new L_min | does the graft still help? |
| 4 | elastic vein graft (0.5 mm only) | does elasticity still change little? |

With 9 diameters every metric becomes a curve over D1 instead of 4 points, so the surgeon
can read the value for their own vessel size directly. Run order: first 0.1, 0.5 and
0.9 mm (the two ends and the middle); if the trend is smooth and nothing unexpected shows
up, the remaining 6 diameters follow in one batch.

Suture geometry: the suture waist and bite are scaled with D1 as a start. At 0.1 to 0.3 mm
the needle and thread (11-0, 12-0) are relatively thicker, so the waist may be larger
(question Q5).

### Phase 3: analysis and write-up

- `scripts/compare_scale.py` → `results/scale.md` and graphs (metrics vs Re and vs D1),
  following the existing `compare_*.py` pattern. `analyze.py` must take D1 from the case
  instead of assuming 1 mm.
- `STUDY_5_SMALL_DIAMETERS.md` in the style of Studies 1 to 4 (summary for clinicians first).
- README: new study row, updated formula table, updated surgeon recommendation.
- One side-by-side video (0.3 mm direct vs graft), if the result is interesting.

## 8. Case list and run time

| Phase | Cases | Estimated run time (10 cores, after Phase 0) |
|---|---|---|
| 0 numerics | about 8 | 1 day including diagnosis |
| A Re sweep | 5 Re × 5 + 2 = 27 | a few hours |
| B realistic | 9 × 5 + 1 elastic + 5 anchor = 51 | about 2 days (sutured cases dominate) |
| Sensitivity (μ, n, s) | about 6 | a few hours |
| **Total** | **about 92** | **about 4 to 5 days of machine time** |

These times assume Phase 0 succeeds (no viscous time-step limit). Without it the 0.1 and
0.2 mm sutured cases alone would take days each.

## 9. Outcome and how we judge the formulas

For each formula, Study 5 reports one of:

- **holds**: within 15 % of the 1 mm prediction (the scatter of the Study 1 fit),
- **holds with correction**: a new term (for example the low-Re floor) brings it within 15 %,
- **does not apply**: the disturbance is so small that no graft is needed (for example zero
  backflow beyond the creeping-flow corner vortex at a ratio of 2).

Planned deliverable: a table "D1 → recommended graft diameter, minimum length, and whether
a graft is needed at all", for 0.1 to 1 mm.

## 10. Lymphaticovenular anastomosis (LVA): a separate Study 6

Only an outline here; a separate plan follows after Study 5 Phase 0.

- **Fluid:** lymph, Newtonian, μ = 1.0 to 1.2 mPa·s, ρ = 1007 kg/m³ (Moore and Bertram
  2018 [L6]).
- **Drive the model with flow, not pressure.** A 0.5 mm lymphatic, 5 mm long, needs only
  about 0.003 mmHg to carry 1 mL/h. A 2 to 4 mmHg pressure difference as a boundary
  condition would push about 1000 times the physiological flow. The pressures Ahmet gave
  decide the **direction** of flow; the amount is limited upstream (lymph production,
  valves). So: prescribed Q(t) at the lymphatic inlet, p = 0 at the venule outlet.
- **Waveform:** not a heartbeat. In human limbs each lymphatic pulse lasts about 6 to 8 s
  (Olszewski and Engeset 1979, 1980 [L1], [L2]) and comes every 30 to 70 s at rest
  (Rasmussen 2010 [L5]); between pulses the flow is almost zero. Proposed:
  Q(t) = Q_pk · ½·[1 − cos(2πt/τ)] for 0 ≤ t < τ, otherwise 0, with τ = 7 s and T = 50 s.
- **Scenarios:**

  | Scenario | Mean flow | Pulse | Note |
  |---|---|---|---|
  | supine, functioning lymphatic | 0.25 to 1 mL/h | τ = 7 s, T = 50 s | lymph pump about 25 to 40 mmHg vs vein 8 to 12 mmHg ([L3], [L4]) |
  | supine, lymphedema | sweep 0.1 to 2 mL/h | weak or absent; also steady | intralymphatic pressure > 50 mmHg |
  | standing | 0 or reversed | | ankle venous pressure 80 to 100 mmHg vs lymph about 55 mmHg (Pollack and Wood 1949 [L7]): venous reflux into the lymphatic, a known LVA failure mode ([L8], [L9]) |

- **Numerics:** Re about 0.01 to 1 and α about 0.08, so the flow is quasi-steady and
  linear. One steady solution per geometry, scaled by Q(t), gives the whole cycle. A
  reversed (standing) flow is the mirror image at this Re.
- **No published CFD of LVA was found;** this would be new.

## 11. Risks and limits

- **Q(t) at small diameters is the weakest input.** It comes from scaling laws and from
  measurements in other vessel beds and species. Series A is designed so the main result
  (the formulas vs Re) does not depend on it. Series B is bracketed with n = 2.5 to 3 and
  with steady vs full pulse.
- **The donor's location changes the flow by a factor of 2 to 4** at the same diameter
  (finger, flap, retina). A surgeon can still use the result through Re_peak, which can be
  estimated from a measured flow.
- **The suture geometry at 0.1 to 0.3 mm is not measured.** The Study 3 shape comes from OCT
  of one 0.5 mm mouse artery.
- **Below about 50 µm blood is no longer a continuum fluid** (single red cells). Our range
  stops at 100 µm, where the Pries law still applies.
- **Same model limits as before:** axisymmetric, straight vessels, end-to-end only.

## 12. References

All DOIs were checked on Crossref, PubMed or the publisher page during the research for
this plan. Values marked "secondary" were read in a review, not in the original paper,
and must be checked before Study 5 is published.

### Blood flow in small arteries [B]

- [B1] Murray CD. The physiological principle of minimum work: I. The vascular system and the cost of blood volume. PNAS. 1926;12(3):207-214. doi:[10.1073/pnas.12.3.207](https://doi.org/10.1073/pnas.12.3.207)
- [B2] Sherman TF. On connecting large vessels to small: the meaning of Murray's law. J Gen Physiol. 1981;78(4):431-453. doi:[10.1085/jgp.78.4.431](https://doi.org/10.1085/jgp.78.4.431)
- [B3] Mayrovitz HN, Roy J. Microvascular blood flow: evidence indicating a cubic dependence on arteriolar diameter. Am J Physiol. 1983;245(6):H1031-H1038. doi:[10.1152/ajpheart.1983.245.6.H1031](https://doi.org/10.1152/ajpheart.1983.245.6.H1031)
- [B4] Riva CE, Grunwald JE, Sinclair SH, Petrig BL. Blood velocity and volumetric flow rate in human retinal vessels. Invest Ophthalmol Vis Sci. 1985;26(8):1124-1132. PMID [4019103](https://pubmed.ncbi.nlm.nih.gov/4019103/)
- [B5] Garhofer G, Werkmeister R, Dragostinoff N, Schmetterer L. Retinal blood flow in healthy young subjects. Invest Ophthalmol Vis Sci. 2012;53(2):698-703. doi:[10.1167/iovs.11-8624](https://doi.org/10.1167/iovs.11-8624)
- [B6] Pries AR, Secomb TW, Gaehtgens P. Design principles of vascular beds. Circ Res. 1995;77(5):1017-1023. doi:[10.1161/01.RES.77.5.1017](https://doi.org/10.1161/01.RES.77.5.1017)
- [B7] Reneman RS, Hoeks APG. Wall shear stress as measured in vivo: consequences for the design of the arterial system. Med Biol Eng Comput. 2008;46(5):499-507. doi:[10.1007/s11517-008-0330-2](https://doi.org/10.1007/s11517-008-0330-2)
- [B8] Zweifach BW, Lipowsky HH. Quantitative studies of microcirculatory structure and function. III. Microvascular hemodynamics of cat mesentery and rabbit omentum. Circ Res. 1977;41(3):380-390. doi:[10.1161/01.RES.41.3.380](https://doi.org/10.1161/01.RES.41.3.380)
- [B9] Santisakultarm TP, Cornelius NR, Nishimura N, et al. In vivo two-photon excited fluorescence microscopy reveals cardiac- and respiration-dependent pulsatile blood flow in cortical blood vessels in mice. Am J Physiol Heart Circ Physiol. 2012;302(7):H1367-H1377. doi:[10.1152/ajpheart.00417.2011](https://doi.org/10.1152/ajpheart.00417.2011)
- [B10] Kehrer A, et al. Feasibility study of preoperative microvessel evaluation and characterization in perforator flaps using various modes of color-coded duplex sonography (CCDS). Microsurgery. 2020;40(7):750-759. doi:[10.1002/micr.30648](https://doi.org/10.1002/micr.30648)
- [B11] Billig JI, et al. Digital artery flow hemodynamics: an ultrasonographic study. J Plast Reconstr Aesthet Surg. 2024;91:111-118. doi:[10.1016/j.bjps.2024.01.041](https://doi.org/10.1016/j.bjps.2024.01.041)
- [B12] Geierlehner A, Horch RE, Ludolph I, Arkudas A. Intraoperative blood flow analysis of DIEP vs. ms-TRAM flap breast reconstruction combining transit-time flowmetry and microvascular indocyanine green angiography. J Pers Med. 2022;12(3):482. doi:[10.3390/jpm12030482](https://doi.org/10.3390/jpm12030482)
- [B13] Shaughness G, et al. Predicting thrombosis formation in 1-mm-diameter arterial anastomoses with transit-time ultrasound technology. Plast Reconstr Surg. 2017;139(6):1400-1405. doi:[10.1097/PRS.0000000000003350](https://doi.org/10.1097/PRS.0000000000003350)
- [B14] Osterloh J, et al. Duplex ultrasound analysis of hemodynamic changes following microsurgical repair of unilateral digital artery injuries. J Plast Surg Hand Surg. 2026;61:51-55. doi:[10.2340/jphs.v61.45557](https://doi.org/10.2340/jphs.v61.45557)
- [B15] Pries AR, Neuhaus D, Gaehtgens P. Blood viscosity in tube flow: dependence on diameter and hematocrit. Am J Physiol. 1992;263(6):H1770-H1778. doi:[10.1152/ajpheart.1992.263.6.H1770](https://doi.org/10.1152/ajpheart.1992.263.6.H1770)
- [B16] Pries AR, Secomb TW, Gessner T, et al. Resistance to blood flow in microvessels in vivo. Circ Res. 1994;75(5):904-915. doi:[10.1161/01.RES.75.5.904](https://doi.org/10.1161/01.RES.75.5.904)
- [B17] Secomb TW, Pries AR. Blood viscosity in microvessels: experiment and theory. C R Physique. 2013;14(6):470-478. doi:[10.1016/j.crhy.2013.04.002](https://doi.org/10.1016/j.crhy.2013.04.002)
- [B18] Cho YI, Kensey KR. Effects of the non-Newtonian viscosity of blood on flows in a diseased arterial vessel. Part 1: steady flows. Biorheology. 1991;28(3-4):241-262. doi:[10.3233/BIR-1991-283-415](https://doi.org/10.3233/BIR-1991-283-415) (Carreau parameters quoted from secondary use; check in the paper)
- [B19] Holdsworth DW, Norley CJD, Frayne R, Steinman DA, Rutt BK. Characterization of common carotid artery blood-flow waveforms in normal human subjects. Physiol Meas. 1999;20(3):219-240. doi:[10.1088/0967-3334/20/3/301](https://doi.org/10.1088/0967-3334/20/3/301)
- [B20] Reymond P, Merenda F, Perren F, Rüfenacht D, Stergiopulos N. Validation of a one-dimensional model of the systemic arterial tree. Am J Physiol Heart Circ Physiol. 2009;297(1):H208-H222. doi:[10.1152/ajpheart.00037.2009](https://doi.org/10.1152/ajpheart.00037.2009)
- [B21] Alastruey J, Parker KH, Peiró J, Sherwin SJ. Analysing the pattern of pulse waves in arterial networks: a time-domain study. J Eng Math. 2009;64(4):331-351. doi:[10.1007/s10665-009-9275-1](https://doi.org/10.1007/s10665-009-9275-1)

### CFD of microvascular anastomoses [C]

- [C1] Rickard RF, Meyer C, Hudson DA. Computational modeling of microarterial anastomoses with size discrepancy (small-to-large). J Surg Res. 2009;153(1):1-11. doi:[10.1016/j.jss.2008.02.038](https://doi.org/10.1016/j.jss.2008.02.038)
- [C2] Wain RAJ, Whitty JPM, Dalal MD, Holmes MC, Ahmed W. Blood flow through sutured and coupled microvascular anastomoses: a comparative computational study. J Plast Reconstr Aesthet Surg. 2014;67(7):951-959. doi:[10.1016/j.bjps.2014.03.016](https://doi.org/10.1016/j.bjps.2014.03.016)
- [C3] Wain R, et al. Microarterial anastomoses: a parameterised computational study examining the effect of suture position on intravascular blood flow. Microvasc Res. 2016;105:141-148. doi:[10.1016/j.mvr.2016.02.003](https://doi.org/10.1016/j.mvr.2016.02.003)
- [C4] Yagi S, et al. Hemodynamic analysis of a microanastomosis using computational fluid dynamics. Yonago Acta Med. 2020;63(4):308-312. doi:[10.33160/yam.2020.11.013](https://doi.org/10.33160/yam.2020.11.013)

### Low-Reynolds sudden expansions [R]

- [R1] Oliveira PJ, Pinho FT, Schulte A. A general correlation for the local loss coefficient in Newtonian axisymmetric sudden expansions. Int J Heat Fluid Flow. 1998;19(6):655-660. doi:[10.1016/S0142-727X(98)10037-1](https://doi.org/10.1016/S0142-727X(98)10037-1)
- [R2] Oliveira PJ, Pinho FT. Pressure drop coefficient of laminar Newtonian flow in axisymmetric sudden expansions. Int J Heat Fluid Flow. 1997;18(5):518-529. doi:[10.1016/S0142-727X(97)80010-0](https://doi.org/10.1016/S0142-727X(97)80010-0)
- [R3] Moffatt HK. Viscous and resistive eddies near a sharp corner. J Fluid Mech. 1964;18(1):1-18. doi:[10.1017/S0022112064000015](https://doi.org/10.1017/S0022112064000015)
- [R4] Macagno EO, Hung T-K. Computational and experimental study of a captive annular eddy. J Fluid Mech. 1967;28(1):43-64. doi:[10.1017/S0022112067001892](https://doi.org/10.1017/S0022112067001892)
- [R5] Hammad KJ, Ötügen MV, Arik EB. A PIV study of the laminar axisymmetric sudden expansion flow. Exp Fluids. 1999;26(3):266-272. doi:[10.1007/s003480050288](https://doi.org/10.1007/s003480050288)

### Lymphatic flow and LVA [L]

- [L1] Olszewski WL, Engeset A. Peripheral lymph dynamics. Lymphology. 1979;12(2):81-84. PMID [491742](https://pubmed.ncbi.nlm.nih.gov/491742/)
- [L2] Olszewski WL, Engeset A. Intrinsic contractility of prenodal lymph vessels and lymph flow in human leg. Am J Physiol. 1980;239(6):H775-H783. doi:[10.1152/ajpheart.1980.239.6.H775](https://doi.org/10.1152/ajpheart.1980.239.6.H775) (flow and pressure values secondary)
- [L3] Modi S, Stanton AWB, Svensson WE, Peters AM, Mortimer PS, Levick JR. Human lymphatic pumping measured in healthy and lymphoedematous arms by lymphatic congestion lymphoscintigraphy. J Physiol. 2007;583(1):271-285. doi:[10.1113/jphysiol.2007.130401](https://doi.org/10.1113/jphysiol.2007.130401)
- [L4] Unno N, et al. A novel method of measuring human lymphatic pumping using indocyanine green fluorescence lymphography. J Vasc Surg. 2010;52(4):946-952. doi:[10.1016/j.jvs.2010.04.067](https://doi.org/10.1016/j.jvs.2010.04.067)
- [L5] Rasmussen JC, et al. Human lymphatic architecture and dynamic transport imaged using near-infrared fluorescence. Transl Oncol. 2010;3(6):362-372. doi:[10.1593/tlo.10190](https://doi.org/10.1593/tlo.10190)
- [L6] Moore JE Jr, Bertram CD. Lymphatic system flows. Annu Rev Fluid Mech. 2018;50:459-482. doi:[10.1146/annurev-fluid-122316-045259](https://doi.org/10.1146/annurev-fluid-122316-045259)
- [L7] Pollack AA, Wood EH. Venous pressure in the saphenous vein at the ankle in man during exercise and changes in posture. J Appl Physiol. 1949;1(9):649-662. doi:[10.1152/jappl.1949.1.9.649](https://doi.org/10.1152/jappl.1949.1.9.649)
- [L8] Pappalardo M, et al. PRS Global Open. 2025;13:e6929 (venous reflux in LVA abolished by ligating the distal vein). doi:[10.1097/GOX.0000000000006929](https://doi.org/10.1097/GOX.0000000000006929)
- [L9] Yang JC-S, et al. J Plast Reconstr Aesthet Surg. 2021;74:407-447 (reversal of venous reflux after side-to-end LVA). doi:[10.1016/j.bjps.2020.08.074](https://doi.org/10.1016/j.bjps.2020.08.074)
- [L10] Zawieja DC. Contractile physiology of lymphatics. Lymphat Res Biol. 2009;7(2):87-96. doi:[10.1089/lrb.2009.0007](https://doi.org/10.1089/lrb.2009.0007)
- [L11] Quick CM, Venugopal AM, Gashev AA, Zawieja DC, Stewart RH. Intrinsic pump-conduit behavior of lymphangions. Am J Physiol Regul Integr Comp Physiol. 2007;292(4):R1510-R1518. doi:[10.1152/ajpregu.00258.2006](https://doi.org/10.1152/ajpregu.00258.2006)
- [L12] Bertram CD, Macaskill C, Moore JE Jr. Simulation of a chain of collapsible contracting lymphangions with progressive valve closure. J Biomech Eng. 2011;133(1):011008. doi:[10.1115/1.4002799](https://doi.org/10.1115/1.4002799)
- [L13] Maegawa J, et al. Outcomes of lymphaticovenous side-to-end anastomosis in peripheral lymphedema. J Vasc Surg. 2012;55(3):753-760. doi:[10.1016/j.jvs.2011.08.062](https://doi.org/10.1016/j.jvs.2011.08.062)
- [L14] Bianchi A, et al. J Reconstr Microsurg. 2022;38:472-480 (venule and configuration choice in 1,000 LVAs). doi:[10.1055/s-0041-1735836](https://doi.org/10.1055/s-0041-1735836)
- [L15] Cho MJ, et al. Plast Reconstr Surg. 2024;154:673-682 ("Venturi" LVA into a branch of a major vein). doi:[10.1097/PRS.0000000000011124](https://doi.org/10.1097/PRS.0000000000011124)

---

## 13. Assumptions

Everything this plan takes for granted without asking. Each row says why, and whether it is
asked as a question in section 14. Rows marked "no" are decisions we are fairly sure of;
say so if one of them looks wrong.

### Clinical setup

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A1 | The recipient is twice the donor: **D2 = 2·D1** in every Series B case (0.1 → 0.2 mm, ..., 0.9 → 1.8 mm). | Ratio 2 is the flagship case of Studies 1 to 4 (1 → 2 mm), so the results compare one to one. It is above the 3/2 limit, so a graft is relevant. The 1 → 3 mm ratio is left out to keep the case count down. | no |
| A2 | The donor is a small **artery** with arterial pulsatile flow (supermicrosurgery: perforator to perforator, fingertip replantation). Lymphatics are Study 6. | This is the direct continuation of Studies 1 to 4; LVA has a different fluid and drive. | Q7 |
| A3 | Only **end-to-end** anastomoses, straight vessels. | Same model as Studies 1 to 4; end-to-side is 3D and much more expensive. | no |

### Flow (Q(t))

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A4 | The 1 mm mean flow of Studies 1 to 4 (0.024 mL/s) stays the anchor, and smaller vessels follow **Q̄ ∝ D^2.76**. | Murray scaling of this anchor matches perforator ultrasound at 1.65 mm [B10]; 2.76 is the only human small-vessel exponent found [B4]. | Q2 |
| A5 | The pulse amplitude falls as **M(D) = 1.3·√D** (our interpolation). | It matches perforators at about 1.6 mm [B10] and arterioles at 0.01 to 0.06 mm [B9]; there is no data in between. | Q3 |
| A6 | Same **heart rate (70 bpm)** and the same carotid **shape** (only its amplitude changes); **no backflow** in the inflow. | No small-artery waveform shape has been published; no study shows reverse flow at ≤ 1 mm. | no |
| A7 | **Parabolic inlet profile** (instantaneous Poiseuille). | Womersley number ≤ 0.75, so the profile is quasi-steady. | no |
| A8 | **p = 0 at the outlet**; the donor sets the flow (no windkessel or flap resistance). | Same as Studies 1 to 4; the flow, not the pressure level, decides the disturbed zones. | no |

### Blood and wall

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A9 | **Newtonian blood, μ = 3.5 mPa·s**, ρ = 1060 kg/m³ at every diameter; μ(D) and Carreau only as sensitivity cases. | The Pries law changes μ by at most about 24 % (at 0.1 mm) [B15]; keeping μ fixed keeps Series A and B comparable with Studies 1 to 4. | no |
| A10 | Blood is still a **continuous fluid** at 0.1 mm. | Single red cells matter below about 50 µm; the Pries law still applies at 100 µm. | no |
| A11 | **Rigid walls**, except one elastic case at 0.5 mm with the 1 mm compliance values and the same 40 mmHg pulse pressure. | Study 4 showed at most about 15 % effect at 1 mm; no compliance data exist below 1 mm. The pulse pressure is still largely undamped down to about 0.1 mm (Zweifach 1974, README reference 21). | Q6 |

### Geometry and mesh

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A12 | **All lengths scale with D1:** donor 5·D1, recipient 10 to 20·D2, mesh cells, fine zone after the suture. | Geometric similarity: a 0.3 mm case is then exactly a shrunk 1 mm case, and only Re, α and the waveform differ. | no |
| A13 | The **sutured shape** (dilation 1.15, 15 % waist, gather length, bite) is scaled with D1. | The only measurement is OCT of one 0.5 mm mouse artery; thread and bites at 0.1 to 0.3 mm may be relatively larger. | Q5 |
| A14 | The Study 2 representative is the **7° taper**. | It is the wedge-excision technique and the main Study 2 result; the angle sweep is not repeated. | no |
| A15 | Series B graft length = the **corrected L_min from Series A**, so Series A runs first. | Testing the new rule in realistic conditions is the point of Series B. | Q4 |
| A16 | **Axisymmetric** model is valid. | Even more so at lower Re: there is no 3D instability below Re 44. | no |

### Numerics and process

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A17 | The earlier 0.1 mm problems came from the **millimetre-fixed mesh** and the **viscous time-step limit** (section 3). | **Checked in Phase 0:** the mesh part is confirmed; the time-step part is really a solver oscillation above ν·Δt/Δr² ≈ 5 (section 3, Phase 0 result). The earlier 0.1 mm settings were not saved, so the match with the old runs is still an inference. | no |
| A18 | Phase 0 can bring a 0.1 mm sutured case to **under about 1 hour**. | **Checked:** 1.2 h with the momentum predictor off (Courant 1), about 4 h with Courant 0.25. | Q9 |
| A19 | Series A Re values **0.2, 1, 3, 10, 20** (plus existing 44 and 88). | They cover the Re_peak range of 0.1 to 0.9 mm (0.2 to 15) with about 2 points per decade. | no |
| A20 | A formula "**holds**" if it is within **15 %**. | 15 % is about the scatter of the Study 1 length-rule fit. | no |
| A21 | Run order **0.1, 0.5, 0.9 mm first**, then the other 6 diameters. | Catches a model error before it spreads to 45 cases. | Q1 |
| A22 | Same **metrics** (backflow length at peak flow, OSI > 0.1 length, TAWSS, RRT), lengths reported also in units of D1. | Keeps Study 5 comparable with Studies 1 to 4; lengths in D1 make different diameters comparable. | no |
| A23 | Write-up in **English**, same style as Studies 1 to 4. | Repository convention. | Q8 |

---

## 14. Questions

### Q1: Which donor diameters should Series B (realistic Q(t)) cover?

**Context:** Ahmet asked for the whole 0.1 to 0.9 mm range. Each diameter adds about 5
cases. 0.1 mm is the hardest numerically; 0.3 to 0.5 mm is the typical
perforator-to-perforator size.

- [x] Every 0.1 mm from 0.1 to 0.9 mm (9 diameters, 45 cases), run 0.1, 0.5 and 0.9 mm first (Suggested)
- [ ] 0.1, 0.3, 0.5, 0.7, 0.9 mm (5 diameters, 25 cases)
- [ ] 0.1, 0.3, 0.5, 0.9 mm (4 diameters, 20 cases)

### Q2: Which flow-versus-diameter law should be the base case?

**Context:** Murray (n = 3) keeps wall shear constant; human retinal data give n = 2.76,
meaning slightly more flow in small vessels. The other value is run as a sensitivity case.

- [ ] n = 2.76, Riva 1985, with n = 3 as sensitivity (Suggested)
- [ ] n = 3, Murray, with n = 2.76 as sensitivity
- [ ] n = 2.5, high-flow beds, with n = 3 as sensitivity

### Q3: Which waveform should the small-diameter cases use?

**Context:** small arteries are much less pulsatile than the carotid. The flatter waveform
halves Re_peak even at 1 mm, so Studies 1 to 4 numbers shift. The scaling M(D) = 1.3·√D is
our own interpolation.

- [ ] Carotid shape with amplitude scaled by M(D) = 1.3·√D, plus a 1 mm anchor case (Suggested)
- [ ] Keep the full carotid pulse of Studies 1 to 4 at every diameter (simplest, worst case)
- [ ] Steady flow only below 0.5 mm (quasi-steady assumption)

### Q4: Should Series A (controlled Re sweep) be part of Study 5?

**Context:** it is the controlled experiment that makes the result independent of the
uncertain Q(t), and it gives the corrected length rule. It adds about 27 cheap cases.

- [ ] Yes, Series A and Series B (Suggested)
- [ ] Only Series B (realistic diameters)
- [ ] Only Series A

### Q5: How should the suture geometry scale at 0.1 to 0.3 mm?

**Context:** Study 3 used a 15 % waist and a bite of 0.15 mm for a 1 mm vessel. With 11-0
or 12-0 sutures the thread and bites are relatively larger in a 0.2 mm vessel. Ahmet's
experience would help here.

- [ ] Scale waist and bite with D1 (same shape as Study 3) and add one case with a 25 % waist at 0.3 mm (Suggested)
- [ ] Keep absolute bite and thread sizes (relatively larger waist in small vessels)
- [ ] Ahmet gives typical stitch count, bite and narrowing for 0.3 mm and 0.1 mm

### Q6: Should Study 4 (elastic walls) be repeated at small diameters?

**Context:** Study 4 showed elasticity changes the metrics by at most about 15 % at 1 mm. No
compliance data exist below 1 mm.

- [ ] One elastic vein-graft case at 0.5 mm only (Suggested)
- [ ] At every Series B diameter
- [ ] Skip it

### Q7: When should the LVA study start?

**Context:** LVA needs a different fluid, a non-cardiac waveform and a flow-driven inlet. The
numerical work of Phase 0 (fast, stable runs at 0.1 to 0.5 mm) is needed for it too.

- [ ] As Study 6, with its own plan after Study 5 Phase 0 (Suggested)
- [ ] Inside Study 5 as Series C
- [ ] After Study 5 is completely finished

### Q8: Which language for the Study 5 write-up?

**Context:** Studies 1 to 4 and this plan are in English.

- [ ] English, like Studies 1 to 4 (Suggested)
- [ ] Turkish
- [ ] English, plus a short Turkish summary for clinicians

### Q9: Which solver setting should Study 5 use?

**Context:** Phase 0 showed that the Studies 1 to 4 setting oscillates below about 0.5 mm.
With the momentum predictor off it is stable and fast, but at 1 mm it then needs a 4 times
smaller time step (Courant 0.25) to stay within about 5 % of the reference. One setting for
all cases keeps the comparison between diameters clean.

- [ ] Momentum predictor off and Courant 0.25 for every Study 5 case; rerun the 1 mm reference cases with it (Suggested)
- [ ] Momentum predictor off below 0.5 mm only; the Studies 1 to 4 setting from 0.5 mm up
- [ ] Momentum predictor off with Courant 1 below 0.3 mm (accurate there, 3 times faster), Courant 0.25 above
