# Study 5 plan: do the graft rules hold for 0.1 to 0.9 mm vessels?

> **Status:** carried out (12 December 2026). Written as a draft for review by Emre Dağlı
> and Ahmet Biçer on 2 December 2026, when only Phase 0 (numerics at 0.1 mm) had been run.
> Revised the same day after three review rounds by four other AI models (Claude Fable 5.2,
> Codex GPT-6.2-Sol, Ergo 1.0, GLM 5). Branch: `study-05-diameter-range`.
> **Update 10 December 2026:** the surgeon's answers arrived and the open points were checked
> in the literature; every question of section 15 is now decided, and the plan is reconciled
> with them (decision D20, section 14). Implementation starts with Phase 0b.
> **Update 12 December 2026:** Phase 0b, Series A, Series B and the sensitivity cases have
> been run (218 cases, including the recheck of Study 3). Phase 0b changed the solver setting of the non-sutured cases
> (decision D21, section 14, and "Phase 0b result" in section 7). Results:
> [STUDY_5_SMALL_DIAMETERS.md](../STUDY_5_SMALL_DIAMETERS.md).
> The results were then reviewed by five AI models; the outcome is decision D22 (section 14):
> 23 more cases, a rerun of 20 Series A cases, and the result is now stated against Re_peak
> first (241 cases; a second round added seven, 248 in total).

**Related documents:**

- [Phase 0 findings: why 0.1 mm was slow, and how to fix it](../study5/phase0/PHASE0_FINDINGS.md)
  (numerical notes, all test results, the Study 3 side finding, how to reproduce)
- [Phase 0b findings: numerical qualification](../study5/PHASE0B_FINDINGS.md) (time step,
  mesh, benchmark, the new solver setting, the backflow measure on sutured walls)
- [Study 5 results](../STUDY_5_SMALL_DIAMETERS.md) and [all tables](../study5/results/scale.md)
- [Questions to the surgeon and the doctor's answers](../questions/doctor-answers-2026-12-10.md)
  (10 December 2026: clinical use, diameter mismatch, suturing, flow, connection type; with
  a literature check of the points left open)
- Open questions to the advisers, in Turkish: [doctors](../questions/doktor-sorulari.md),
  [mechanical engineer](../questions/makine-muhendisi-sorulari.md)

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
- [14. Decisions made](#14-decisions-made)
- [15. Questions](#15-questions)

---

## 1. Goal

Studies 1 to 4 derived and tested two rules for a vein graft between a **1 mm** donor artery
(diameter D1) and a larger recipient (D2):

- graft diameter **D3 = √(D1·D2)**
- graft length **L_min = 0.14·Re_peak·(D3 − D1)**, which is about 6·(D3 − D1) at the
  1 mm flow of Studies 1 to 4 (Re_peak = 44)

Study 5 asks:

1. Do both rules still hold for donor vessels of **0.1 to 0.9 mm** (supermicrosurgery:
   perforator-to-perforator flaps, fingertip replantation)?
2. If not, how large is the deviation, and what is the corrected rule?
3. Do the other conclusions (7° taper removes the disturbance, sutured joints behave
   almost like sudden steps, elastic walls change little) still hold?

All results are model-based hydrodynamic comparisons. No backflow in the model does not by
itself mean that an anastomosis stays open (patency also depends on the wall, the suture
technique and the blood).

Lymphatic-to-vein anastomosis (LVA) has a different fluid, different pressures and no
heartbeat. It is a **separate Study 6** (section 10), as Ahmet suggested.

**Where these sizes occur in the clinic** (doctor's answers of 10 December 2026 and the
literature check, [questions/doctor-answers-2026-12-10.md](../questions/doctor-answers-2026-12-10.md)):

- Arteries below 1 mm are sutured in finger replantation and in rare perforator-to-perforator
  repairs. Reported sizes: distal digital arterioles 0.85 ± 0.1 mm, "ultra-microsurgery"
  below 0.5 mm, digital perforators about 0.35 to 0.5 mm [P1]. So **0.3 to 0.9 mm is the
  clinically relevant arterial range**; no sutured artery of 0.1 or 0.2 mm was found. Those
  two diameters are run as the low end of the physics and as preparation for Study 6, and
  are marked as such in the results.
- The surgeon's main work (liver transplant, free tissue transfer) uses vessels of 1.5 to
  2.5 mm, which Study 5 does not cover. Flap pedicles of that size carry about 5 to 15 mL/min
  (peak Reynolds number below about 100, our estimate), inside the range of Studies 1 to 5.
  The hepatic artery carries about 100 to 300 mL/min (mean Reynolds number about 250 to
  650), far outside it; that needs its own study, probably in 3D (decision Q11).
- The clinical ladder the surgeon uses: diameter ratio below 1.5, direct suture; 1.5 to 2.5,
  an oblique or fish-mouth cut, a sleeve, or narrowing the larger end with stitches (or a
  graft); above 2.5, end-to-side or a vein graft. Results are reported against these bands
  (section 9). His observation that the tolerance for mismatch grows as the vessel gets
  smaller agrees with the expectation of section 2.
- All studies model flow from the smaller into the larger vessel (an expansion). Whether the
  opposite direction also matters clinically is an open question to the doctors (D1 in
  [doktor-sorulari.md](../questions/doktor-sorulari.md)).

## 2. What we expect, and why

The flow in these models depends only on a few dimensionless numbers, not on the
diameter itself:

| Number | Meaning | 1 mm, Studies 1 to 4 | 0.1 mm, perforator pulse (section 5) |
|---|---|---|---|
| Re_peak = ρ·U·D/μ | inertia vs viscosity: how strongly the jet keeps going after a step | 44 | 0.42 |
| Womersley α = (D/2)·√(ωρ/μ) | how much the pulse shapes the velocity profile | 0.75 | 0.075 |
| D2/D1, D3/D1, L/D1, taper angle | the geometry | | |

Consequences:

- **Below about 0.3 mm the flow is almost "creeping" (Stokes) flow.** It has hardly any
  inertia, so the jet behind a suture line does not shoot far and the disturbed zones are
  much shorter than at 1 mm. Between 0.3 and 0.9 mm (Re_peak about 3 to 20) inertia still
  matters: at Re 5 a backflow bubble is already 40 % longer than in creeping flow [R1].
- **Three lengths must be kept apart.**
  - The **backflow (reattachment) length** behind a sudden step. In creeping flow it does
    not vanish: it tends to about 0.45 to 0.6 step heights h, depending on the diameter
    ratio (0.53·h at a ratio of 2) (Oliveira, Pinho and Schulte 1998 [R1]; Moffatt 1964
    [R3]; Macagno and Hung 1967 [R4]).
  - The **recovery length**, to which the Study 1 rule is fitted: the distance after a step
    until the time-averaged wall shear is back within 10 % of its fully developed value
    (`scripts/verify_length_rule.py`). Its floor in creeping flow is not known; it probably
    scales with the downstream radius rather than with h.
  - **L_min = 2 × recovery length** (0.14 = 2 × 0.07 per unit of D3 − D1), so that the
    disturbed zones of the two suture lines do not overlap.
- **The length rule will need a correction.** L_min = 0.14·Re_peak·(D3 − D1) is a straight
  line through zero, fitted for Re_peak 21 to 88. At Re_peak 0.3 it predicts an almost zero
  graft length, but the recovery length has a floor. The form of the corrected rule is not
  fixed in advance: Series A is fitted with both `h·(a + b·Re_peak)` and a form with a
  diameter-scaled floor, `a·D_down + b·Re_peak·h`.
- **"6·(D3 − D1)" is only the Studies 1 to 4 value.** With the perforator pulse it is
  0.14·Re_peak, about 3.4·(D3 − D1) at 1 mm and 1.0·(D3 − D1) at 0.5 mm.
- **D3 = √(D1·D2) may stop mattering.** In the inertial regime each suture line contributes
  about Re_local·h, and Re falls behind the first step, so the geometric mean minimises the
  total. In creeping flow each line contributes about a·h, and h1 + h2 = (D2 − D1)/2 is the
  same for every D3: there is no clear optimum. Study 5 expects a flat optimum at low Re and
  tests where it starts to appear.
- **Some metrics degenerate at low Re.** With a quasi-steady inflow that never reverses, the
  wall shear keeps its sign everywhere, so OSI is 0 and the OSI > 0.1 length is 0 for every
  geometry. The recovery length stays non-zero at every Re and is reported for every case
  (section 9).
- **Murray's law keeps the wall shear constant.** With Q ∝ D³ the Poiseuille wall shear
  stress is the same at every diameter (Sherman 1981 [B2]). If small vessels carry more flow
  than Murray predicts (section 5), their wall shear is higher.

## 3. Why 0.1 mm was slow or crashed before

The settings of the earlier 0.1 mm attempt are not in either repository, so its cause
cannot be proven. With the current case generator (`scripts/make_cases.py`) two concrete
mechanisms were found:

**Cause A: the mesh is defined in absolute millimetres.** `DR = 0.03 mm` (radial cell),
`DX_FINE = 0.08 mm`, `DX_SUTURE = 0.02 mm`, `BITE = 0.15 mm`, `GATHER = 0.5 mm`,
`L_IN = 5 mm`, recipient 20 mm, `FINE_AFTER_STEP = 6 mm`, and `R0 = 0.0005 m` in the inlet
code (`scripts/case_template/0/U`). At 0.1 mm the radius (0.05 mm) gets only **2 radial
cells**, and the suture zone is wider than the vessel.

**Cause B: if the mesh is scaled with the diameter, the time step collapses.** The
generator limits the time step by the viscous number ν·Δt/Δr² ≤ 3.5, because the one-loop
PISO solver oscillated above that at 1 mm. Δr shrinks with D, so Δt shrinks with D².
Estimate with the Studies 1 to 4 pulse at its peak:

| D1 | Re_peak (Murray, full pulse) | α | Δt limit (viscous) | Δt limit (Courant, at peak) |
|---|---|---|---|---|
| 1.0 mm | 44 | 0.75 | 0.96 ms | 0.28 ms |
| 0.5 mm | 11 | 0.37 | 0.24 ms | 0.28 ms |
| 0.3 mm | 4 | 0.22 | 0.09 ms | 0.28 ms |
| 0.1 mm | 0.44 | 0.075 | 0.0096 ms | 0.28 ms |

With the viscous limit a straight 0.1 mm vessel needs about 270,000 steps for 3 heartbeats,
about 86 times the 3,134 steps measured for the 1 mm step case (266 s CPU). The finer
sutured mesh needs far more.

### Phase 0 result (2 December 2026)

Phase 0 has been run; details, all tables and the scripts are in
[study5/phase0/PHASE0_FINDINGS.md](../study5/phase0/PHASE0_FINDINGS.md). In short:

- **Phase 0 reproduces a plausible mechanism for the earlier failures** (their settings were
  not saved): a numerical oscillation. With the Studies 1 to 4 solver setting (PISO,
  momentum predictor on) the straight 0.1 mm tube is stable at ν·Δt/Δr² = 3.7 and oscillates
  well before 39 (the onset was not measured). The sutured mesh oscillates even at 3.5, at
  0.1 mm and at 1 mm. The oscillation creates fake velocities up to 50 times the real ones,
  and the adaptive time step shrinks to follow them (about 1e-6 s in the sutured case).
- **Cause A is confirmed:** the millimetre-fixed mesh (2 radial cells) runs fast but gives a
  wall shear 11 % too low.
- **On the straight mesh the Studies 1 to 4 setting with the viscous limit works at 0.1 mm:**
  stable, and the most accurate run of Phase 0 (within 0.05 % of Poiseuille).
- **Outer correctors do not help** (3 still oscillate; 30 with residual control are stable
  but 13 times more expensive). Of six remedies tried, **`momentumPredictor no`** is the
  cheapest stable one: on the sutured 0.1 mm mesh about 100 times faster (extrapolated from a
  5 ms run).
- **Its error follows the rate of change of the flow.** Straight 0.1 mm tube against
  Poiseuille, between 0.05 and 0.3 s, with the damped first-draft pulse (peak/mean 1.33): too
  high while the flow rises and too low while it falls, the wall shear running ahead of the
  Poiseuille value by about 6 ms at Courant 1 and 2 ms at Courant 0.25. Error 0.8 % at peak
  and up to 5.4 % (Courant 1), 0.1 % and 1.5 % (Courant 0.25). The perforator and digital
  pulses of section 5 change faster, so their error will be larger.
- **At 1 mm the predictor-off setting is not good enough as it is.** On the Study 1 metrics
  of the 1 → 2 mm step (against a predictor-on run at Courant 0.25): backflow 1.40 instead of
  1.56 mm and OSI > 0.1 length 1.44 instead of 1.20 mm, even at Courant 0.25. In the slow
  phases `maxDeltaT` (1 ms) sets the time step, so a smaller Courant number does not help
  there.
- **The Study 1 step case holds up:** against the same reference its published metrics
  differ by 5 % (backflow length) or less. Studies 2 and 4 were not rechecked; Study 3 is open.
- **Side finding for Study 3:** the original 1 mm sutured run has wall-shear spikes (2.5 to
  28 Pa where the real value is about 1 Pa) at most write times of each heartbeat. A rerun
  without them agrees at peak systole (backflow 1.43 mm in both), but near the suture line the
  time-averaged wall shear differs: it changes sign 5 times in the original and twice in the
  rerun, and the mean reattachment point moves by 0.46 mm. Neither run is a reference, so
  this stays open until Phase 0b step 8.
- **First physics hint:** at 0.1 mm the sutured 1:2 anastomosis shows no backflow at peak flow
  (1.43 mm at 1 mm), as creeping-flow theory predicts for a smooth opening.

The peak-systole values of the 1 mm runs are taken at the write time closest to peak flow
(1.861 s; the inflow peak is at 1.871 s), as in Studies 1 to 4.

## 4. How to make it a controlled experiment

The open question from the chat: in a controlled experiment one variable changes and the
rest stays fixed. Here, a smaller vessel also carries less flow, so diameter and flow
change together.

The answer comes from section 2: the physics depends on **Re, α, the waveform and the
diameter ratios**, not on the diameter itself. So the study has two series:

**Series A: controlled Reynolds sweep.** Everything fixed except the flow:
- D1 = 1 mm, period 0.857 s, μ = 3.5 mPa·s, one waveform (the perforator pulse of section 5,
  peak/mean 2.63), the Studies 1 to 4 solver setting with the viscous limit (all Series A
  meshes are non-sutured; provisional until Phase 0b step 2 passes), geometry in units of D1.
- Only the flow is scaled (the existing `FLOW_FACTOR` mechanism of `make_cases.py`), so only
  Re changes; α stays 0.75.
- Re_peak = **0.42, 1, 3, 7.2, 13, 24 and 44**. 24 is the unscaled 1 mm flow with the
  perforator pulse; 0.42, 7.2 and 13 are the Re_peak values of the 0.1 mm, 0.5 mm and 0.7 mm
  cases of Series B (see below). 7.2 fills the gap between 3 and 13, where the backflow
  length leaves its creeping-flow floor (the floor of about 0.53·h and the Study 1 slope
  meet near Re 7) and where the two fit forms of section 2 differ most. The existing Studies 1 to 4 cases at Re 44 and 88 used another
  waveform and stay as historical context only.

It answers how the formulas depend on Re, without depending on the uncertain flow data. It
also matches Ahmet's suggestion: one setup for 0.1 to 0.9 mm with its own fixed waveform.

**Series B: realistic diameters.** Every D1 from 0.1 to 0.9 mm in steps of 0.1 mm (9
diameters, as Ahmet asked), each with its literature-based Q(t) (section 5). This answers
the clinical question ("what happens at 0.3 mm?"). Each case is placed on the Re axis of
Series A.

**The link between the two series is tested, not assumed.** Three "twin" pairs have the same
Re_peak, geometry, waveform and solver setting but a different α and size: Re 0.42 (1 mm in
Series A against 0.1 mm in Series B), Re 7.2 (1 mm against 0.5 mm, the pilot diameter) and
Re 13 (1 mm against 0.7 mm). Each twin pair compares the direct sudden step and a graft of
the same length (3·D1 at Re 0.42). Wall shear
is compared in dimensionless form (divided by μU/D), lengths in units of D1. Agreement shows
that α does not matter at these three points, for the perforator pulse and these geometries;
the points do not prove it between them. The low-Re twin also checks the whole
scaled pipeline (generator, inlet, analysis) end to end.

## 5. Inflow Q(t) for each diameter

### What the literature says

- **No published intraoperative flow waveform of a human artery below 1 mm was found**, and
  no CFD study at supermicrosurgical sizes (≤ 0.5 mm); the closest CFD studies are at 1 to
  3 mm (Rickard 2009 [C1], Wain 2014 [C2], Yagi 2020 [C4]). The search covered PubMed and
  publisher sites for perforator, digital artery and microanastomosis flow; a missed paper
  is possible. So the inflow is built from scaling laws and from measurements at both ends
  of the range.
- **Our 1 mm anchor is plausible but not measured.** Murray scaling of our 1 mm flow
  (0.024 mL/s) to 1.65 mm gives about 6.5 mL/min. For ALT and SCIP perforators of 1.65 mm,
  Kehrer 2020 [B10] reports peak systolic velocity (PSV) 17.0 cm/s, end-diastolic velocity
  5.0 cm/s (resistance index RI 0.70) and forward flow throughout diastole, but no volume
  flow. **Our estimate:** PSV is the centreline velocity at peak. Our carotid shape matches
  RI 0.70 at peak/mean 2.63 (see the perforator scenario), so the time-averaged centreline
  velocity is about 6.5 cm/s, the cross-section mean of a Poiseuille profile is half of that
  (3.2 cm/s), and Q = 0.0214 cm² × 3.2 cm/s × 60 s/min ≈ 4.2 mL/min. This assumes the
  velocity ratio equals the flow ratio (quasi-steady profile) and the carotid shape. Murray
  scaling of our anchor (6.5 mL/min) is within a factor of about 1.5 of this. In rat femoral anastomoses
  of 0.6 to 1.2 mm a flow above 0.3 mL/min predicts patency (Shaughness 2017 [B13]).
- **Flow versus diameter:** Q ∝ D^n with n = 3.01 in rat cremaster arterioles of 6 to 108 µm
  (Mayrovitz and Roy 1983 [B3]) and n = 2.76 ± 0.16 in human retinal arteries of 39 to
  134 µm (Riva 1985 [B4]). These exponents are measured inside one vascular bed; here they
  are used to extrapolate down from a 1 mm anchor. The same sources give higher absolute
  flows at about 0.1 mm than the model below (several µL/min, not verified per vessel), and
  arteriolar wall shear is 1 to 5 Pa (Reneman and Hoeks 2008 [B7]; Pries, Secomb and
  Gaehtgens 1995 [B6]). So the real flow at 0.1 mm is more likely above the base case than
  below it.
- **How pulsatile the flow is depends on the vessel bed.**
  - Flap perforators of about 1.65 mm: RI 0.70, which our waveform reproduces at peak/mean
    2.63 (our estimate from [B10]).
  - Digital arteries of about 1 mm: peak systolic 21 to 30 cm/s against a time-averaged
    mean of 5.7 to 9.7 cm/s, so peak/mean about 3 to 5 (Billig 2024 [B11]). The Studies 1 to 4
    pulse (peak/mean 4.75) is close to this.
  - Arterioles of 10 to 60 µm in anaesthetised mice: the centreline red-cell speed varies by
    43 % of its mean over a heartbeat (Santisakultarm 2012 [B9]); converting this to a
    volume-flow peak/mean needs an assumed shape.
  - No study shows backflow at ≤ 1 mm.
- **The vessel bed also changes the mean flow.** Digital arteries carry more than our 1 mm
  anchor (1.44 mL/min): medians of 2.8 and 3.6 mL/min in uninjured digital arteries
  (Osterloh 2026 [B14]). Billig 2024 [B11] reports 11 to 19 mL/min, but its abstract gives
  inconsistent diameters, so this value is not used. Emre noted earlier that the donor's
  location changes Q(t); the data agree. Section 11 lists this as the main uncertainty.

### Proposed model

Mean flow:

> **Q̄(D) = 0.024 · D^n mL/s**, with D in mm. Base case **n = 2.76** (Riva 1985 [B4]);
> sensitivity **n = 2.5** (more flow at small D, the direction the sources point to) and
> **n = 3** (Murray [B1], Mayrovitz [B3]; less flow).

Waveform: the carotid shape f(t) of Studies 1 to 4 (cycle mean 1, Holdsworth 1999 [B19]),
used in two scenarios at the same mean flow, both reported as results:

> **Q(t) = Q̄(D) · [1 + s · (f(t) − 1)]**
> - **Perforator scenario** (main case, flap surgery): s = 0.434, peak/mean **2.63** at every
>   diameter. This reproduces the end-diastolic to peak-systolic velocity ratio measured in
>   perforators (RI 0.70, Kehrer 2020 [B10]).
> - **High-pulsatility scenario** (digital-like, fingertip replantation): s = 1, peak/mean
>   **4.75**, the Studies 1 to 4 pulse. It changes only the pulse, not the mean flow, so for
>   real digital arteries, which carry more flow, its Re_peak is a lower estimate.
> - **Steady flow** (s = 0) as the lower bound of pulsatility.

The final results are given against Re_peak (section 9). A vessel with more flow than
modelled can be read off at its own Re_peak only within the simulated range of waveform,
geometry and Re; outside it the result is an extrapolation.

An earlier draft let the pulse amplitude fall with diameter (M(D) = 1.3·√D). It was dropped:
it did not pass through either of its two data points at their real diameters, and the
digital-artery data show that the pulse depends more on the vessel bed than on the size.

Resulting values (n = 2.76, 70 bpm; Re_peak for both scenarios):

| D1 | Q̄ [µL/min] | Re_mean | Re_peak perforator | Re_peak high-pulsatility | α | Wall shear (Poiseuille) [Pa] | 0.14·Re_peak, perforator |
|---|---|---|---|---|---|---|---|
| 1.0 mm | 1440 | 9.3 | 24.4 | 44 | 0.75 | 0.86 | 3.4 |
| 0.9 mm | 1077 | 7.7 | 20.3 | 36.6 | 0.67 | 0.88 | 2.8 |
| 0.8 mm | 778 | 6.3 | 16.5 | 29.8 | 0.60 | 0.91 | 2.3 |
| 0.7 mm | 538 | 5.0 | 13.0 | 23.5 | 0.52 | 0.94 | 1.8 |
| 0.6 mm | 352 | 3.8 | 9.9 | 17.9 | 0.45 | 0.97 | 1.4 |
| 0.5 mm | 213 | 2.7 | 7.2 | 13.0 | 0.37 | 1.02 | 1.0 |
| 0.4 mm | 115 | 1.9 | 4.9 | 8.8 | 0.30 | 1.07 | 0.7 |
| 0.3 mm | 52 | 1.1 | 2.9 | 5.3 | 0.22 | 1.15 | 0.4 |
| 0.2 mm | 17 | 0.55 | 1.4 | 2.6 | 0.15 | 1.27 | 0.2 |
| 0.1 mm | 2.5 | 0.16 | 0.42 | 0.76 | 0.075 | 1.49 | 0.06 |

At 0.1 mm the flow is 4.6 µL/min with n = 2.5 (Re_peak 0.77 perforator) and 1.4 µL/min with
n = 3 (Re_peak 0.24). The final table of Study 5 is given against Re_peak, with the diameter
range per row for the three n values, so a surgeon with a measured flow can use it directly.

Inlet profile: parabolic (instantaneous Poiseuille) as before; for α ≤ 0.75 a Womersley
profile is unnecessary. The discrete profile is scaled so that it carries exactly the target
flow (Phase 0 showed a few percent difference on coarse meshes).

## 6. Blood properties at small diameters

- **Apparent viscosity falls in thin tubes** (Fåhræus-Lindqvist effect). The in-vitro law
  of Pries 1992 [B15] gives, relative to 1 mm: 0.97 at 0.5 mm, 0.93 at 0.3 mm, 0.88 at
  0.2 mm and 0.76 at 0.1 mm (discharge haematocrit 0.45).
- **Base case:** keep Newtonian μ = 3.5 mPa·s at every diameter (up to 24 % too high at
  0.1 mm), so Series A and B stay comparable with Studies 1 to 4.
- **Sensitivity:** one 0.1 mm case pair with μ = 2.7 mPa·s (3.5 × 0.76, Pries law), and one
  0.9 mm case pair with Carreau viscosity (Cho and Kensey 1991 [B18]). Carreau matters only
  inside a slow backflow zone; the mean wall shear rates here (250 to 450 1/s) are in the
  Newtonian range, and at 0.1 mm there may be no backflow at all, so 0.9 mm is the useful
  place.

## 7. Work plan

### Phase 0: numerics at 0.1 mm (done)

1. Make the generator scale-free. **Open**, moved to Phase 0b.
2. Regression check at 1 mm. **Partly done:** the scaled generator reproduces the 1 mm
   `blockMeshDict` of `step1_direct_D2-2.0mm` and `step5_real_D2-2.0mm` exactly (no graft
   case was checked), and the Study 1 metrics of the 1 → 2 mm step were compared for four
   solver settings.
3. Straight 0.1 mm tube with the old mesh, the viscous limit, outer correctors and six
   remedies. **Done.**
4. Same test on a sutured 0.1 mm joint. **Done** at peak flow; one steady peak-flow run
   (stopped at its iteration limit) instead of 20 steady flow levels.
5. Pick the cheapest stable variant. **Done for the sutured 0.1 mm mesh** (momentum predictor
   off); not accepted for 1 mm (section 3).

Done-criteria as measured: the sutured 0.1 mm case runs stably in 1.2 h (Courant 1) or 4.2 h
(Courant 0.25), not under 1 hour at Courant 0.25; the tube matches Poiseuille within 0.1 % at
peak flow and within 1.5 % between 0.05 and 0.3 s (Courant 0.25), not within 1 % everywhere.
23 cases were run, including stopped diagnostic runs.

### Phase 0b: numerical qualification (before Series A)

**Tolerance**, fixed now so that it is not fitted to the results: lengths (backflow,
recovery, OSI > 0.1, mean reattachment point) within 5 % or one cell, whichever is larger;
TAWSS within 5 %. Max RRT is not used: it is infinite where the mean wall shear changes sign,
so it only measures how close a cell centre lies to that point.

**Solver setting by mesh type** (question Q9; provisional until step 2 passes, because the
straight tube is the only non-sutured geometry run at 0.1 mm so far):
- non-sutured meshes (sudden step, graft, 7° taper; all of Series A): the Studies 1 to 4
  setting with the viscous limit `maxDeltaT = min(1 ms, 3.5·(Δmin·D1)²/ν)`, at every diameter
  and for every case (today `make_cases.py` sets the limit only for tapers). Stable and
  accurate on the straight 0.1 mm mesh. Δmin is the smallest cell edge of the mesh, radial or
  axial, in units of D1. Today the radial edge (Δr = 0.03·D1) is the smallest, but the h/20
  axial cells of step 7 are smaller: about 0.025·D1 next to a 1 → 2 step and 0.01·D1 next to
  a 1 → 1.41 step. With Δr alone the viscous number next to the 1 → 1.41 step would be about
  31, while the straight tube was stable at 3.7 and oscillated well before 39. Using Δmin can
  make a 0.1 mm low-Re graft case several times more costly (a first guess: about 50 instead
  of 6 CPU-h); if so, h/10 near the step is the fallback, checked in step 7. Estimated cost (from the measured 1 mm run times,
  one core per case): a step or graft case about 6 CPU-h at 0.1 mm and 0.25 CPU-h at 0.5 mm;
  a taper case about 40 CPU-h at 0.1 mm, 1.7 at 0.5 mm, 0.5 at 0.9 mm. The 0.1 mm tapers are
  started first. If the taper oscillates in step 2, it moves to the sutured class;
- sutured meshes: the momentum predictor off, qualified at every diameter, 1 mm included.

Steps:

1. **Scale with `scale <D1>`:** build every geometry at D1 = 1 mm as today and set
   `scale <D1 in mm>;` in `blockMeshDict`, so the geometry is exactly similar. D1-dependent
   values: `R0`, `Qmean` and the pulse amplitude in `scripts/case_template/0/U`, and the
   viscous `maxDeltaT` above. The `blockMeshDict` header stays in 1 mm units; the analysis
   divides the exported coordinates by D1 once (in `analyze.load()`) and multiplies the
   reported lengths by D1, so the existing millimetre windows of `analyze.py` and
   `verify_length_rule.py` keep working. Also make these case parameters instead of
   constants: `Q_MEAN`, the ratio `D2/1.0` and the labels in `analyze.py`, and
   `PEAK_OVER_MEAN = 4.75` in `verify_length_rule.py` (with the perforator pulse it would
   overstate Re_peak 2.3 times). Scale the inlet profile to the target flow; make every text
   replacement in the generator fail loudly if it finds nothing. End-to-end test: a 0.5 mm
   case scaled from a 1 mm case at the same Re must reproduce its dimensionless metrics;
   check inlet diameter, step position, wall mask and recipient sampling window.
2. **Non-sutured setting at 0.1 mm:** one sudden step and one 7° taper with the Studies 1 to 4
   setting and the viscous limit (stability and cost). No step or taper case has been run at
   0.1 mm yet. The step is run with the refined axial cells of step 7 and the limit from Δmin,
   so the smallest cells are part of the test.
3. **Time step at 1 mm:** one more refinement level on `step1_direct_D2-2.0mm` (Courant 0.0625
   and `maxDeltaT` 2.5e-4 s) for the predictor-on setting, and the errors against the
   extrapolated value; a further level if the trend does not support an extrapolation. On the
   same case, the predictor-off setting with `maxDeltaT` T/4000, with and without
   `nCorrectors 4`, judged against that extrapolated value (the only independent check of the
   sutured setting at Re 24 to 44). The same checks on one sharp graft (the Series A sentinel
   geometry at Re 1). Write a field exactly at peak flow.
4. **Sutured setting:** the momentum predictor off with a `maxDeltaT` that follows the waveform
   (T/4000), with and without `nCorrectors 4`, on the sutured 1 mm case at three time-step
   levels and the sutured 0.1 mm case at two. Absolute reference for the 0.1 mm case: steady
   solutions, converged this time, at the flow rates of t = 0.10, 0.13, 0.157 and 0.21 s
   (quasi-steady at α = 0.075). Cases run with both settings: `step1_direct_D2-2.0mm` (step 3)
   and the 0.1 mm sudden step (step 2).
5. **Whole-heartbeat check at 0.1 mm:** straight tube with the perforator and the
   high-pulsatility pulse, error against Poiseuille at every step over a full heartbeat;
   successive heartbeats compared before cycle averages are used.
6. **Mesh convergence:** cells halved in both directions at Re_peak 0.42, 3 and 24, on the
   sudden step and on the sutured case. To separate mesh and time-step error: for the sutured
   (predictor-off) case the fine mesh is also run with the coarse time step; for the
   non-sutured case the coarse mesh is run with the fine time step instead (the other way
   round would raise ν·Δt/Δr² to about 15). At Re 3 both the standard and the refined step mesh of step 7 are run, so a mesh
   change inside the Re sweep is visible.
7. **Low-Re sudden step against a benchmark:** steady 1:2 and 1:1.5 expansions at Re 0.5, 1,
   2 and 5 (mean velocity, D1) against Oliveira 1998 Table 3 [R1] (x_R/h = 0.529, 0.549, 0.592,
   0.746 for ratio 2; 0.603, 0.615, 0.642, 0.736 for ratio 1.5; the table has no 1:1.41
   value). For Re_peak ≤ 3 refine the axial cells near the step to about h/20; the current
   0.08·D1 gives only 1.5 to 3 cells over the creeping-flow bubble. The viscous limit then
   follows these cells (Δmin above); if that is too costly, compare h/10 with h/20 here and
   use h/10 when the backflow length differs by less than the tolerance. The same measurement code
   (backflow and recovery length, scaled with D1) is used later in Series A and B. The
   recovery length is measured after the last suture line into the recipient for every case,
   also behind short grafts (today `verify_length_rule.py` skips a suture line with less than
   4 mm of vessel upstream); where the graft is too short for developed inflow it is marked
   "inflow not developed".
8. **Recheck the sutured cases of Studies 3 and 4** with the qualified sutured setting. Start
   with the three cases behind the published conclusions (`step5_real_D2-2.0mm`,
   `step5_real_graft_D2-2.0mm_L5mm`, `step5_real_D2-1.5mm`) and extend to all 14 sutured cases
   only if they move. If the published numbers change, add a short correction note to Study 3
   and Study 4 and to the README (decision D8, section 14); old results are not deleted.
9. **Solver tolerances:** at Re 0.42 and D1 = 1 mm the pressure scale is about 4e-4 m²/s², so
   the absolute pressure tolerance (1e-6) is scaled with the flow.

### Phase 0b result (12 December 2026)

Phase 0b has been run (98 cases); details and all tables are in
[study5/PHASE0B_FINDINGS.md](../study5/PHASE0B_FINDINGS.md). What it changed in this plan:

- **Solver setting of the non-sutured cases (replaces the setting above).** The Studies 1 to 4
  setting with the viscous limit is stable, but below Re_peak about 10 it is not converged in
  the time step: the peak backflow is about 10 % too long and the OSI > 0.1 length two to four
  times too long (the time step is then set by `maxDeltaT`, and one PISO pass per step is not
  enough). The setting used instead is **momentum predictor off, 3 outer correctors,
  `maxDeltaT = T/4000`, Courant 1**. It matches the converged values at Re_peak 0.42, 3 and
  7.2 within one cell, matches the Studies 1 to 4 setting at Re_peak 24 and 44 within 3 %,
  needs no viscous limit, and takes 0.7 CPU hours at 0.1 mm instead of more than 11. It is
  used for all non-sutured Series A and B cases (the Series A cases at Re_peak 13, 24 and 44
  first kept the Studies 1 to 4 setting and were rerun in the review, decision D22).
- **Sutured setting:** as planned (`maxDeltaT = T/4000` is enough; T/16000 gives the same).
- **Axial cell behind a step:** not below 0.02·D1 (h/10 for the 1 → 1.41 step, h/20 for the
  1 → 2 step); a 0.01·D1 cell made the viscous limit ten times stricter.
- **Benchmark:** Oliveira 1998 reproduced within 1.5 % on a fine mesh; on the working mesh
  within 2.7 % at ratio 2 and 8 to 9 % short (one cell) at ratio 1.5.
- **Mesh convergence:** the decision metrics (OSI length, recovery length, backflow yes or
  no) are inside the tolerance. Peak backflow lengths are reported with about 10 % (steps)
  and 15 % (sutured walls) uncertainty.
- **Backflow measure:** `recirculation_length` of `scripts/analyze.py` counts only the first
  reversed stretch per suture line, which on a sutured wall can be a two-cell stretch in front
  of the main zone. Study 5 uses the last reattachment point behind sharp steps and the total
  reversed wall length on tapers and sutured walls.
- **Step 8, Studies 3 and 4 (decision D8):** all 12 sutured cases of Study 3 were rerun.
  Peak shear rates are reproduced within 3 %, and backflow lengths too, except that the two
  largest are about 20 % longer because Study 5 samples exactly at peak flow and Studies 1 to
  4 sampled about 10 ms earlier. The published OSI > 0.1 lengths are too long wherever the
  disturbance is small or moderate (suture line alone 0.38 → 0 mm, graft 0.44 → 0.22 mm,
  long gather 0.85 → 0 mm); the original runs have the wall-shear spikes found in Phase 0.
  The conclusions of Study 3 stand. A correction note for Study 3 and the README is due and
  has not been added yet; the two elastic sutured cases of Study 4 are not rerun.

### Phase 1: Series A, controlled Re sweep

D1 = 1 mm, perforator pulse, flow scaled, Re_peak 0.42, 1, 3, 7.2, 13, 24 and 44
(section 4), non-sutured solver setting.

Per Re:

- direct 1 → 1.41 and 1 → 2 (backflow and recovery lengths for the fit),
- graft 1 → 1.41 → 2:
  - Re ≥ 10: three lengths (0.5, 1 and 2 times the predicted L_min with floor) and one long
    control,
  - Re ≤ 3: one realistic length, 3·D1 (the predicted L_min is below one diameter there); at
    Re 1 also the predicted L_min and a long control, as a sentinel that tests the low-Re
    length prediction,
  - Re 7.2: one graft with the same length as the 0.5 mm Series B graft (twin pair),
- graft diameter: D3 = 1.3 and 1.55 at Re 1 and Re 13, at the length of the long control of
  that Re (beyond the interaction of the two suture lines), compared with the long control
  (D3 = 1.41). Ranking by the recovery length, then the
  backflow length; candidates within the tolerance count as tied, and the result is reported
  as a range of good diameters. The claim is limited to these two Re values and D2/D1 = 2.

Output: backflow and recovery length against Re, the corrected length rule (both fit forms
of section 2), the D3 ranking at two Re values, and the three twin comparisons with Series B
(at Re 0.42 the graft twin uses 3·D1 in both series).

### Phase 2: Series B, realistic diameters

D1 = 0.1, 0.2, ..., 0.9 mm, D2 = 2·D1, perforator scenario. One representative case from each
study:

| Study | Case | Question |
|---|---|---|
| 1 | direct sudden step | how big is the disturbance at this size? |
| 1 | graft √(D1·D2), L = corrected L_min | does the corrected length rule hold? |
| 2 | direct 7° taper | does the taper still remove everything? |
| 3 | sutured direct | is a sutured joint still like a step? |
| 3 | sutured graft, L = max(corrected L_min, shortest sewable length) | does the graft still help? |

The 1 mm anchor needs three of these cases in addition to Series A (7° taper, sutured direct,
sutured graft); the step and graft cases at 1 mm are the Series A point Re 24.

The suture zones alone take about 1.9·D1 of graft length with a scaled bite, and more with
the bite floor below about 0.8 mm (`make_cases.py`), so a sutured
graft cannot be shorter than that; where the rule gives less, the shortest sewable graft is
used and reported as such.

High-pulsatility scenario: the same five cases at 0.1, 0.5 and 0.9 mm; more diameters only if
the results differ materially from the perforator scenario. The claim stays limited to the
simulated points.

Run order: first 0.1, 0.5 and 0.9 mm (the two ends and the middle); if the trend is smooth
and nothing unexpected shows up, the remaining 6 diameters follow in one batch. With 9
diameters every metric becomes a curve over D1, so the surgeon can read the value for their
own vessel size directly.

Suture geometry (Q5, decided 10 December 2026):

- **Bite with an absolute floor.** The doctor's rule: the needle passes 1 to 1.5 wall
  thicknesses from the edge, but at least 2 to 3 needle diameters. With the 50 µm needle used
  below 0.5 mm [P1] that is at least 0.10 to 0.15 mm at every vessel size, and Study 3 used
  0.15 mm at 1 mm. So the half-width of the narrowed suture zone is
  **`max(0.15·D1, 0.125 mm)`**: 0.15·D1 at 0.9 mm, 0.25·D1 at 0.5 mm, 0.42·D1 at 0.3 mm and
  1.25·D1 at 0.1 mm. Where the bite is longer than the dilated zone of one diameter, that
  zone is lengthened to hold it.
- **The rest scales with D1:** dilation 1.15 (the doctor always dilates), waist 15 %, gather
  length. The 15 % waist rests on one OCT measurement at about 0.5 mm (Study 3); the doctor
  says the lumen should ideally not narrow.
- **Stitches:** 4 to 5 at these sizes (doctor), 4 to 6 below 0.5 mm [P1], against about 10 at
  1 mm. The axisymmetric ring represents fewer stitches less well; stated as a limit.
- **Sensitivity, all on the sutured direct case at 0.3 mm:** waist 0 % (the doctor's ideal),
  waist 25 %, and the bite scaled with D1 (0.15·D1, the earlier assumption). A graft twin is
  added only if the direct case shows backflow or a metric outside the tolerance.
- **Shortest sewable graft:** with the bite floor the two suture zones take more than 1.9·D1
  at small diameters; the generator computes the length per diameter, and it is reported.
  Where it exceeds a few diameters, a graft is impractical for geometric reasons alone.

Gated on the pilot results: the Carreau pair at 0.9 mm and a video run only if the pilot
shows a reason. The elastic vein-graft case at 0.5 mm (Study 4, prescribed wall motion,
compared with its rigid twin; Q6) has a trigger fixed now, because a rigid pilot cannot show
a sensitivity to wall motion by itself. It runs if either is true at 0.5 mm:
- a decision ("graft needed or not", "holds or holds with correction") lies within 15 % or
  two cells of its threshold, the size of the Study 4 effect;
- along a wall region the OSI stays close to the 0.1 threshold (for example the OSI > 0.1
  length changes by more than one cell when the threshold is moved to 0.08 or 0.12); in
  Study 4 this was the only place where elastic and rigid walls differed (1.34 → 1.85 mm).

If neither is true, the case is not run and the write-up states the scaling argument as a
limit: the volume the wall stores per heartbeat, relative to the flow, falls with
D^(3−n) = D^0.24 (0.58 times the 1 mm value at 0.1 mm).

### Phase 3: analysis and write-up

- `scripts/compare_scale.py` → `results/scale.md` and graphs (metrics against Re and against
  D1), following the existing `compare_*.py` pattern. `analyze.py` takes D1 from the case and
  scales its mm windows (for example the 0.3 mm search window in `recirculation_length`).
- `STUDY_5_SMALL_DIAMETERS.md` in the style of Studies 1 to 4 (summary for clinicians first).
- README: new study row, updated formula table, updated surgeon recommendation.

## 8. Case list and run time

| Phase | Cases | Estimated run time (10 cores) |
|---|---|---|
| 0 numerics | 23 (done) | 1 day (done) |
| 0b qualification | 42 to 53, see below | 3 to 4 days (the 0.1 mm taper alone about 40 h on one core) |
| A Re sweep | 7 Re × 2 steps + 3 Re × 4 grafts + 4 Re × 1 graft + 2 sentinel + 4 D3 cases = 36 | about 1 day |
| B realistic, perforator | 9 × 5 = 45, plus 3 cases at 1 mm | about 2 days (sutured cases dominate) |
| B realistic, high-pulsatility | 3 × 5 = 15 | about 1 day |
| Sensitivity | n = 2.5 and n = 3 at 0.3 and 0.5 mm (8), μ = 2.7 at 0.1 mm (2), steady at 0.5 mm (2), sutured direct case at 0.3 mm with waist 0 %, waist 25 % and scaled bite (3) = 15 | about 1 day |
| Gated | elastic (1 + rigid twin, trigger in Phase 2), Carreau (2), video; graft twins of the suture sensitivity cases | only if needed |
| **New cases** | **about 155 to 165** | **about 9 to 10 days of machine time** |

The n sensitivity runs at 0.3 and 0.5 mm, not at 0.1 mm: at 0.1 mm all three n values stay
on the creeping-flow plateau (backflow length about 3 to 4 % apart between Re 0.42 and 0.77, below
the 5 % numerical tolerance), while at 0.3 to 0.5 mm the same change moves the lengths by
about 9 to 20 %. The 0.1 mm plateau itself is tested by the Series A points Re 0.42 and 1.

Phase 0b cases per step: scaling check 1; non-sutured at 0.1 mm 2; time step at 1 mm 2
(predictor on) + 2 (predictor off) + 2 (graft); sutured setting 2 × 3 at 1 mm + 2 × 2 at
0.1 mm + 4 steady; whole-heartbeat tube 2; mesh about 8; benchmark 8 steady; Studies 3 and 4
recheck 3 (up to 14). Total about 42, or 53 with the full recheck; Phase 0 cases are not reused.

**As run (12 December 2026):** Phase 0b 98 (the low-Re time-step study of step 9 and the
full Study 3 recheck were added), Series A 39 (36 plus three grafts exactly at the rule
length), Series B 65 (the step and graft at 1 mm were added to the three anchor cases) plus
6 graft-length cases, sensitivity 15, review controls 25: 248 cases, about 320 CPU hours,
about 40 hours of wall time. With the new solver setting a case takes 0.5 to 2.5 CPU hours
at every diameter, so the estimate of 9 to 10 days above did not apply.

Step and graft cases take minutes at 0.5 mm and above; the taper cases at 0.1 to 0.3 mm
(viscous limit) and the sutured cases take hours.

## 9. Outcome and how we judge the formulas

**Metrics.** The Studies 1 to 4 metrics (backflow length at peak flow, OSI > 0.1 length,
TAWSS and RRT in the recipient), plus the **recovery length** of Study 1 after the last suture
line, which stays non-zero at every Re. Lengths are given in units of D1 and in µm. An
absolute RRT threshold is not used to compare diameters: at equal Re the developed-flow RRT
of a 0.1 mm vessel is 100 times lower than that of a 1 mm vessel. No new metric is added unless it is first tested on the existing
1 mm wall data and grows with the diameter mismatch and ranks a direct joint above a graft,
as the Studies 1 to 4 conclusions do (a low-TAWSS length was tried and failed this test).
For sutured cases the peak wall shear rate at the suture line and the pressure drop across
the anastomosis are reported as well, as in Study 3 (peak shear rate against the 1000 1/s
platelet level it cites). Where backflow and OSI go to zero at small diameters, these are
the metrics through which the suture waist still acts.

**When is no graft needed?** For a sudden step: when the direct joint's backflow length is at
most 15 % above the creeping-flow value for its diameter ratio (from the Phase 0b benchmark)
**and** its OSI > 0.1 length is below 0.1·D1, each with one cell as the resolution floor. Zero
backflow passes. For tapered and sutured direct joints: when their matched graft brings no
material improvement in backflow, OSI > 0.1 and recovery length. The 15 % and 0.1·D1
thresholds are a clinical choice (Q10). The lengths themselves are always printed next to
the yes or no.

- **Borderline:** when a metric lies within the numerical tolerance (5 % or one cell) of its
  threshold, the answer is "borderline", not yes or no. Otherwise two neighbouring diameters
  could get opposite answers from a difference of about 1.6 cells.
- **Threshold band:** the boundary diameter is also reported for X = 5 %, 15 % and 30 %, from
  the same runs, so the clinical choice of X is visible and not a hidden parameter.
- **Expected result, written down now** so that the threshold is not tuned to the result
  (linear interpolation in the Oliveira ratio 2 values, steady Re taken as Re_peak, which
  holds for α ≤ 0.3):

  | X | Backflow / h | Re_peak at the boundary | D1, perforator | D1, high-pulsatility |
  |---|---|---|---|---|
  | 5 % | 0.556 | 1.15 | 0.18 mm | 0.13 mm |
  | 15 % | 0.608 | 2.3 | 0.26 mm | 0.19 mm |
  | 30 % | 0.688 | 3.9 | 0.35 mm | 0.25 mm |

  So with X = 15 % the perforator scenario is expected to give "not needed" at 0.1 and
  0.2 mm and "needed" from 0.3 mm on; the whole band from 5 % to 30 % moves the boundary
  only between about 0.18 and 0.35 mm.

For each formula, Study 5 reports one of:

- **holds**: the simulated value is within 15 % of the 1 mm rule, or within one cell,
  whichever is larger. 15 % is about the RMS scatter of the Study 1 fit (12 %); its largest
  single deviation was 36 %, so single cases may miss it,
- **holds with correction**: a new term (for example the low-Re floor) brings it within that
  tolerance,
- **does not apply**: no graft is needed by the rule above.

Planned deliverable: a table "Re_peak (and the matching D1 range) → recommended graft
diameter, minimum length, and whether a graft is needed at all", for 0.1 to 1 mm, for the
perforator and the high-pulsatility scenario. The table is laid out along the surgeon's own
bands (diameter ratio below 1.5, 1.5 to 2.5, above 2.5; our README uses 1.5 and 2.25), and
marks 0.3 to 0.9 mm as the clinical arterial range. Series B itself runs the ratio 2, the
middle of the 1.5 to 2.5 band; the ratio 1.41 comes from Series A. Because the first choice
in that band is often an oblique cut or narrowing the larger end, not a graft (doctor;
Nocini 2025 [P2] prefers them and calls a graft "very rarely our preferred choice"), the
7° taper and the sutured direct case are reported next to the graft at every diameter.

## 10. Lymphaticovenular anastomosis (LVA): a separate Study 6

Outline only; Study 6 gets its own plan and literature check.

- **Fluid:** lymph, Newtonian, μ = 1.0 to 1.2 mPa·s, ρ = 1007 kg/m³ (Moore and Bertram
  2018 [L6]).
- **Drive the model with flow, not pressure.** A 0.5 mm lymphatic, 5 mm long, needs about
  0.0075 mmHg (1 Pa) to carry 1 mL/h. A 2 to 4 mmHg pressure difference as a boundary
  condition would push about 300 to 500 times the physiological flow. The pressures Ahmet
  gave decide the **direction** of flow; the amount is limited upstream (lymph production,
  valves). So: prescribed Q(t) at the lymphatic inlet, p = 0 at the venule outlet.
- **Waveform:** not a heartbeat. In human limbs each lymphatic pulse lasts about 6 to 8 s
  (Olszewski and Engeset 1979, 1980 [L1], [L2]) and comes every 30 to 70 s at rest
  (Rasmussen 2010 [L5]). A raised-cosine pulse of 7 s every 50 s has a peak 14 times its
  mean, so Re_peak can reach about 9 at 1 mL/h: the flow is not always creeping.
- **Scenarios:** supine with a functioning lymphatic, supine lymphedema (weak or no pulses),
  and standing (venous reflux into the lymphatic, a known LVA failure mode [L8], [L9]).

## 11. Risks and limits

- **Q(t) at small diameters is the weakest input.** It comes from scaling laws and from
  measurements in other vessel beds and species. Series A is designed so the main result
  (the formulas against Re) does not depend on it. Series B is bracketed with n = 2.5 to 3
  and with the perforator, high-pulsatility and steady scenarios.
- **The donor's location changes the flow** at the same diameter: uninjured digital arteries
  carry about 2 to 2.5 times our 1 mm anchor (Osterloh 2026), and pulsatility differs too. A surgeon can
  still use the result through Re_peak, which can be estimated from a measured flow.
- **The suture geometry at 0.1 to 0.3 mm is not measured.** The Study 3 shape comes from OCT
  of one 0.5 mm mouse artery.
- **Below about 50 µm blood is no longer a continuum fluid** (single red cells). Our range
  stops at 100 µm, where the Pries law still applies.
- **Same model limits as before:** axisymmetric, straight vessels, end-to-end only; individual
  stitches and asymmetric narrowing are not modelled.

## 12. References

All DOIs were checked on Crossref, PubMed or the publisher page. Values marked "secondary" or
"our estimate" are not stated in the original paper and must be checked before Study 5 is
published.

### Blood flow in small arteries [B]

- [B1] Murray CD. The physiological principle of minimum work: I. The vascular system and the cost of blood volume. PNAS. 1926;12(3):207-214. doi:[10.1073/pnas.12.3.207](https://doi.org/10.1073/pnas.12.3.207)
- [B2] Sherman TF. On connecting large vessels to small: the meaning of Murray's law. J Gen Physiol. 1981;78(4):431-453. doi:[10.1085/jgp.78.4.431](https://doi.org/10.1085/jgp.78.4.431)
- [B3] Mayrovitz HN, Roy J. Microvascular blood flow: evidence indicating a cubic dependence on arteriolar diameter. Am J Physiol. 1983;245(6):H1031-H1038. doi:[10.1152/ajpheart.1983.245.6.H1031](https://doi.org/10.1152/ajpheart.1983.245.6.H1031)
- [B4] Riva CE, Grunwald JE, Sinclair SH, Petrig BL. Blood velocity and volumetric flow rate in human retinal vessels. Invest Ophthalmol Vis Sci. 1985;26(8):1124-1132. PMID [4019103](https://pubmed.ncbi.nlm.nih.gov/4019103/)
- [B6] Pries AR, Secomb TW, Gaehtgens P. Design principles of vascular beds. Circ Res. 1995;77(5):1017-1023. doi:[10.1161/01.RES.77.5.1017](https://doi.org/10.1161/01.RES.77.5.1017)
- [B7] Reneman RS, Hoeks APG. Wall shear stress as measured in vivo: consequences for the design of the arterial system. Med Biol Eng Comput. 2008;46(5):499-507. doi:[10.1007/s11517-008-0330-2](https://doi.org/10.1007/s11517-008-0330-2)
- [B9] Santisakultarm TP, Cornelius NR, Nishimura N, et al. In vivo two-photon excited fluorescence microscopy reveals cardiac- and respiration-dependent pulsatile blood flow in cortical blood vessels in mice. Am J Physiol Heart Circ Physiol. 2012;302(7):H1367-H1377. doi:[10.1152/ajpheart.00417.2011](https://doi.org/10.1152/ajpheart.00417.2011)
- [B10] Kehrer A, et al. Feasibility study of preoperative microvessel evaluation and characterization in perforator flaps using various modes of color-coded duplex sonography (CCDS). Microsurgery. 2020;40(7):750-759. doi:[10.1002/micr.30648](https://doi.org/10.1002/micr.30648) (volume flow and peak/mean are our estimate)
- [B11] Billig JI, et al. Digital artery flow hemodynamics: an ultrasonographic study. J Plast Reconstr Aesthet Surg. 2024;91:111-118. doi:[10.1016/j.bjps.2024.01.041](https://doi.org/10.1016/j.bjps.2024.01.041) (volume flows not verified; the abstract's diameters are inconsistent)
- [B13] Shaughness G, et al. Predicting thrombosis formation in 1-mm-diameter arterial anastomoses with transit-time ultrasound technology. Plast Reconstr Surg. 2017;139(6):1400-1405. doi:[10.1097/PRS.0000000000003350](https://doi.org/10.1097/PRS.0000000000003350)
- [B14] Osterloh J, et al. Duplex ultrasound analysis of hemodynamic changes following microsurgical repair of unilateral digital artery injuries. J Plast Surg Hand Surg. 2026;61:51-55. doi:[10.2340/jphs.v61.45557](https://doi.org/10.2340/jphs.v61.45557)
- [B15] Pries AR, Neuhaus D, Gaehtgens P. Blood viscosity in tube flow: dependence on diameter and hematocrit. Am J Physiol. 1992;263(6):H1770-H1778. doi:[10.1152/ajpheart.1992.263.6.H1770](https://doi.org/10.1152/ajpheart.1992.263.6.H1770)
- [B18] Cho YI, Kensey KR. Effects of the non-Newtonian viscosity of blood on flows in a diseased arterial vessel. Part 1: steady flows. Biorheology. 1991;28(3-4):241-262. doi:[10.3233/BIR-1991-283-415](https://doi.org/10.3233/BIR-1991-283-415) (Carreau parameters secondary; check in the paper)
- [B19] Holdsworth DW, Norley CJD, Frayne R, Steinman DA, Rutt BK. Characterization of common carotid artery blood-flow waveforms in normal human subjects. Physiol Meas. 1999;20(3):219-240. doi:[10.1088/0967-3334/20/3/301](https://doi.org/10.1088/0967-3334/20/3/301)

### CFD of microvascular anastomoses [C]

- [C1] Rickard RF, Meyer C, Hudson DA. Computational modeling of microarterial anastomoses with size discrepancy (small-to-large). J Surg Res. 2009;153(1):1-11. doi:[10.1016/j.jss.2008.02.038](https://doi.org/10.1016/j.jss.2008.02.038)
- [C2] Wain RAJ, Whitty JPM, Dalal MD, Holmes MC, Ahmed W. Blood flow through sutured and coupled microvascular anastomoses: a comparative computational study. J Plast Reconstr Aesthet Surg. 2014;67(7):951-959. doi:[10.1016/j.bjps.2014.03.016](https://doi.org/10.1016/j.bjps.2014.03.016)
- [C4] Yagi S, et al. Hemodynamic analysis of a microanastomosis using computational fluid dynamics. Yonago Acta Med. 2020;63(4):308-312. doi:[10.33160/yam.2020.11.013](https://doi.org/10.33160/yam.2020.11.013)

### Low-Reynolds sudden expansions [R]

- [R1] Oliveira PJ, Pinho FT, Schulte A. A general correlation for the local loss coefficient in Newtonian axisymmetric sudden expansions. Int J Heat Fluid Flow. 1998;19(6):655-660. doi:[10.1016/S0142-727X(98)10037-1](https://doi.org/10.1016/S0142-727X(98)10037-1)
- [R3] Moffatt HK. Viscous and resistive eddies near a sharp corner. J Fluid Mech. 1964;18(1):1-18. doi:[10.1017/S0022112064000015](https://doi.org/10.1017/S0022112064000015)
- [R4] Macagno EO, Hung T-K. Computational and experimental study of a captive annular eddy. J Fluid Mech. 1967;28(1):43-64. doi:[10.1017/S0022112067001892](https://doi.org/10.1017/S0022112067001892)

### Lymphatic flow and LVA [L]

- [L1] Olszewski WL, Engeset A. Intrinsic contractility of leg lymphatics in man. Preliminary communication. Lymphology. 1979;12(2):81-84. PMID [491742](https://pubmed.ncbi.nlm.nih.gov/491742/)
- [L2] Olszewski WL, Engeset A. Intrinsic contractility of prenodal lymph vessels and lymph flow in human leg. Am J Physiol. 1980;239(6):H775-H783. doi:[10.1152/ajpheart.1980.239.6.H775](https://doi.org/10.1152/ajpheart.1980.239.6.H775) (flow and pressure values secondary)
- [L5] Rasmussen JC, et al. Human lymphatic architecture and dynamic transport imaged using near-infrared fluorescence. Transl Oncol. 2010;3(6):362-372. doi:[10.1593/tlo.10190](https://doi.org/10.1593/tlo.10190)
- [L6] Moore JE Jr, Bertram CD. Lymphatic system flows. Annu Rev Fluid Mech. 2018;50:459-482. doi:[10.1146/annurev-fluid-122316-045259](https://doi.org/10.1146/annurev-fluid-122316-045259)
- [L8] Pappalardo M, et al. PRS Global Open. 2025;13:e6929 (venous reflux in LVA abolished by ligating the distal vein). doi:[10.1097/GOX.0000000000006929](https://doi.org/10.1097/GOX.0000000000006929)
- [L9] Yang JC-S, et al. J Plast Reconstr Aesthet Surg. 2021;74:407-447 (reversal of venous reflux after side-to-end LVA). doi:[10.1016/j.bjps.2020.08.074](https://doi.org/10.1016/j.bjps.2020.08.074)

### Clinical practice [P]

- [P1] Barbato B, Salsac A-V. Finger and thumb replantation: from biomechanics to practical surgical applications. Hand Surg Rehabil. 2020;39(2):77-91. [PDF](https://www.utc.fr/~salsacan/Articles/BarbatoSalsac_FingerReplantation_HandSurgRehab20.pdf)
- [P2] Nocini R, Pinto V, Contu L, De Santis G, Pignatti M. Solving vessel caliber mismatch in microvascular anastomosis: a comprehensive review, novel techniques, and a surgical guide for optimal outcomes. J Hand Microsurg. 2025;17(1):100179. doi:[10.1016/j.jham.2024.100179](https://doi.org/10.1016/j.jham.2024.100179)

### Further reading (found in the research, not cited above; mostly for Study 6)

- [B5] Garhofer G, Werkmeister R, Dragostinoff N, Schmetterer L. Retinal blood flow in healthy young subjects. Invest Ophthalmol Vis Sci. 2012;53(2):698-703. doi:[10.1167/iovs.11-8624](https://doi.org/10.1167/iovs.11-8624)
- [B8] Zweifach BW, Lipowsky HH. Quantitative studies of microcirculatory structure and function. III. Microvascular hemodynamics of cat mesentery and rabbit omentum. Circ Res. 1977;41(3):380-390. doi:[10.1161/01.RES.41.3.380](https://doi.org/10.1161/01.RES.41.3.380)
- [B12] Geierlehner A, Horch RE, Ludolph I, Arkudas A. Intraoperative blood flow analysis of DIEP vs. ms-TRAM flap breast reconstruction combining transit-time flowmetry and microvascular indocyanine green angiography. J Pers Med. 2022;12(3):482. doi:[10.3390/jpm12030482](https://doi.org/10.3390/jpm12030482)
- [B16] Pries AR, Secomb TW, Gessner T, et al. Resistance to blood flow in microvessels in vivo. Circ Res. 1994;75(5):904-915. doi:[10.1161/01.RES.75.5.904](https://doi.org/10.1161/01.RES.75.5.904)
- [B17] Secomb TW, Pries AR. Blood viscosity in microvessels: experiment and theory. C R Physique. 2013;14(6):470-478. doi:[10.1016/j.crhy.2013.04.002](https://doi.org/10.1016/j.crhy.2013.04.002)
- [B20] Reymond P, Merenda F, Perren F, Rüfenacht D, Stergiopulos N. Validation of a one-dimensional model of the systemic arterial tree. Am J Physiol Heart Circ Physiol. 2009;297(1):H208-H222. doi:[10.1152/ajpheart.00037.2009](https://doi.org/10.1152/ajpheart.00037.2009)
- [B21] Alastruey J, Parker KH, Peiró J, Sherwin SJ. Analysing the pattern of pulse waves in arterial networks: a time-domain study. J Eng Math. 2009;64(4):331-351. doi:[10.1007/s10665-009-9275-1](https://doi.org/10.1007/s10665-009-9275-1)
- [C3] Wain R, et al. Microarterial anastomoses: a parameterised computational study examining the effect of suture position on intravascular blood flow. Microvasc Res. 2016;105:141-148. doi:[10.1016/j.mvr.2016.02.003](https://doi.org/10.1016/j.mvr.2016.02.003)
- [R2] Oliveira PJ, Pinho FT. Pressure drop coefficient of laminar Newtonian flow in axisymmetric sudden expansions. Int J Heat Fluid Flow. 1997;18(5):518-529. doi:[10.1016/S0142-727X(97)80010-0](https://doi.org/10.1016/S0142-727X(97)80010-0)
- [R5] Hammad KJ, Ötügen MV, Arik EB. A PIV study of the laminar axisymmetric sudden expansion flow. Exp Fluids. 1999;26(3):266-272. doi:[10.1007/s003480050288](https://doi.org/10.1007/s003480050288)
- [L3] Modi S, Stanton AWB, Svensson WE, Peters AM, Mortimer PS, Levick JR. Human lymphatic pumping measured in healthy and lymphoedematous arms by lymphatic congestion lymphoscintigraphy. J Physiol. 2007;583(1):271-285. doi:[10.1113/jphysiol.2007.130401](https://doi.org/10.1113/jphysiol.2007.130401)
- [L4] Unno N, et al. A novel method of measuring human lymphatic pumping using indocyanine green fluorescence lymphography. J Vasc Surg. 2010;52(4):946-952. doi:[10.1016/j.jvs.2010.04.067](https://doi.org/10.1016/j.jvs.2010.04.067)
- [L7] Pollack AA, Wood EH. Venous pressure in the saphenous vein at the ankle in man during exercise and changes in posture. J Appl Physiol. 1949;1(9):649-662. doi:[10.1152/jappl.1949.1.9.649](https://doi.org/10.1152/jappl.1949.1.9.649)
- [L10] Zawieja DC. Contractile physiology of lymphatics. Lymphat Res Biol. 2009;7(2):87-96. doi:[10.1089/lrb.2009.0007](https://doi.org/10.1089/lrb.2009.0007)
- [L11] Quick CM, Venugopal AM, Gashev AA, Zawieja DC, Stewart RH. Intrinsic pump-conduit behavior of lymphangions. Am J Physiol Regul Integr Comp Physiol. 2007;292(4):R1510-R1518. doi:[10.1152/ajpregu.00258.2006](https://doi.org/10.1152/ajpregu.00258.2006)
- [L12] Bertram CD, Macaskill C, Moore JE Jr. Simulation of a chain of collapsible contracting lymphangions with progressive valve closure. J Biomech Eng. 2011;133(1):011008. doi:[10.1115/1.4002799](https://doi.org/10.1115/1.4002799)
- [L13] Maegawa J, et al. Outcomes of lymphaticovenous side-to-end anastomosis in peripheral lymphedema. J Vasc Surg. 2012;55(3):753-760. doi:[10.1016/j.jvs.2011.08.062](https://doi.org/10.1016/j.jvs.2011.08.062)
- [L14] Bianchi A, et al. J Reconstr Microsurg. 2022;38:472-480 (venule and configuration choice in 1,000 LVAs). doi:[10.1055/s-0041-1735836](https://doi.org/10.1055/s-0041-1735836)
- [L15] Cho MJ, et al. Plast Reconstr Surg. 2024;154:673-682 ("Venturi" LVA into a branch of a major vein). doi:[10.1097/PRS.0000000000011124](https://doi.org/10.1097/PRS.0000000000011124)

---

## 13. Assumptions

Everything this plan takes for granted. Each row says why, and whether it is asked as a
question in section 15 or was decided (section 14). Rows marked "no" are choices we are
fairly sure of; say so if one of them looks wrong.

### Clinical setup

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A1 | The recipient is twice the donor: **D2 = 2·D1** in every Series B case (0.1 → 0.2 mm, ..., 0.9 → 1.8 mm). Doctor (10 December 2026): realistic, the middle of the 1.5 to 2.5 band. | Ratio 2 is the flagship case of Studies 1 to 4 (1 → 2 mm), so the results compare one to one. It is above the 3/2 limit, so a graft is relevant. The 1 → 3 mm ratio is left out to keep the case count down. | no |
| A2 | The donor is a small **artery** with arterial pulsatile flow. Lymphatics are Study 6. | Direct continuation of Studies 1 to 4; LVA has a different fluid and drive. | decided |
| A3 | Only **end-to-end** anastomoses, straight vessels, flow from the smaller into the larger vessel. Doctor: the problem occurs with end-to-end; end-to-side is itself a remedy. | Same model as Studies 1 to 4; end-to-side is 3D and much more expensive. | no |

### Flow (Q(t))

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A4 | The 1 mm mean flow of Studies 1 to 4 (0.024 mL/s) stays the anchor, and smaller vessels follow **Q̄ ∝ D^2.76**, bracketed by D^2.5 and D^3 (run as sensitivity at 0.3 and 0.5 mm). | Murray scaling of this anchor is consistent with our estimate for perforators of 1.65 mm [B10]; 2.76 is the only human small-vessel exponent found [B4]; 2.5 and 3 bracket it on both sides. | decided (Q2) |
| A5 | Two pulse scenarios at the same mean flow: **perforator** (peak/mean 2.63, matching the measured RI 0.70) and **high pulsatility** (peak/mean 4.75, digital-like), plus steady flow as a lower bound. | The pulse depends more on the vessel bed than on the diameter (section 5); a higher real mean flow can be read at its Re_peak only within the simulated range. | decided (D19, F8) |
| A6 | Same **heart rate (70 bpm)** and the same carotid **shape**; **no backflow** in the inflow. | No small-artery waveform shape has been published; no study shows reverse flow at ≤ 1 mm. | no |
| A7 | **Parabolic inlet profile** (instantaneous Poiseuille), scaled to the exact target flow. | Womersley number ≤ 0.75, so the profile is quasi-steady. | no |
| A8 | **p = 0 at the outlet**; the donor sets the flow (no windkessel or flap resistance). | Same as Studies 1 to 4; the flow, not the pressure level, decides the disturbed zones. | no |

### Blood and wall

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A9 | **Newtonian blood, μ = 3.5 mPa·s**, ρ = 1060 kg/m³ at every diameter; μ = 2.7 mPa·s at 0.1 mm and Carreau at 0.9 mm only as sensitivity cases. | The Pries law lowers μ by up to 24 % (at 0.1 mm) [B15]; keeping μ fixed keeps Series A and B comparable with Studies 1 to 4. | no |
| A10 | Blood is still a **continuous fluid** at 0.1 mm. | Single red cells matter below about 50 µm; the Pries law still applies at 100 µm. | no |
| A11 | **Rigid walls**; one elastic case (prescribed wall motion) at 0.5 mm only if the trigger of Phase 2 fires (a decision near its threshold, or OSI near 0.1). | Study 4 showed at most about 15 % effect at 1 mm; no compliance data exist below 1 mm. | decided (Q6) |

### Geometry and mesh

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A12 | **All lengths scale with D1** through `scale <D1>` in `blockMeshDict`, with physical lengths in the header the analysis reads. | Exact geometric similarity: a 0.3 mm case is a shrunk 1 mm case, and only Re, α and the waveform differ. | no |
| A13 | The **sutured shape** (dilation 1.15, 15 % waist, gather length) scales with D1, but the bite has a floor: `max(0.15·D1, 0.125 mm)`. Waist 0 %, waist 25 % and a scaled bite are run at 0.3 mm. | Doctor: bite at least 2 to 3 needle diameters, always dilates, ideally no narrowing; needle 50 µm below 0.5 mm [P1]. The waist rests on OCT of one 0.5 mm mouse artery. | decided (Q5); D4, D5 open to the doctors |
| A14 | The Study 2 representative is the **7° taper**, at every diameter. | It is the wedge-excision technique and the main Study 2 result; the angle sweep is not repeated. | decided (D15) |
| A15 | Series B graft length = the **corrected L_min from Series A**, but a sutured graft at least the length of its two suture zones (1.9·D1 or more, see A13). | Testing the new rule in realistic conditions is the point of Series B; a shorter sutured graft cannot be sewn. | Q4 |
| A16 | **Axisymmetric** model is valid. | Even more so at lower Re: there is no 3D instability below Re 44. Individual stitches are not modelled (section 11). | no |
| A17 | The mesh of Studies 1 to 4, scaled, is fine enough, except near a sudden step at Re_peak ≤ 3. | To be checked in Phase 0b (steps 6 and 7). | no |

### Numerics and process

| # | Assumption | Why | Asked? |
|---|---|---|---|
| A18 | The earlier 0.1 mm problems came from the **millimetre-fixed mesh** and a **solver oscillation** at high viscous numbers. | Both reproduced in Phase 0; the earlier settings were not saved, so this is a plausible mechanism, not a proven cause. | no |
| A19 | Series A at **D1 = 1 mm** with the flow scaled, Re_peak **0.42, 1, 3, 7.2, 13, 24, 44**. | One variable (Re); the values cover the Re_peak range of Series B, about 2 to 3 points per decade, 7.2 samples the bend of the curve, and 0.42, 7.2 and 13 double as twin points. | no |
| A20 | A formula "**holds**" if it is within **15 % or one cell**, whichever is larger; numerical qualification within **5 % or one cell** (Phase 0b). | 15 % is about the RMS scatter of the Study 1 fit; one cell is the measurement resolution; the numerical error must be well below the physical tolerance. | no |
| A21 | Run order **0.1, 0.5, 0.9 mm first**, then the other 6 diameters. | Catches a model error before it spreads to 45 cases. | decided |
| A22 | Metrics: the Studies 1 to 4 metrics without max RRT, plus the recovery length after the last suture line, lengths in units of D1 and µm; for sutured cases also the peak shear rate at the suture line and the pressure drop. | OSI and backflow can be zero at low Re; max RRT is set by the mesh, not the flow; an absolute RRT threshold is not comparable across diameters (section 9). | no |
| A23 | Write-up in **English**, same style as Studies 1 to 4. | Repository convention. | decided |
| A24 | (Superseded by D21 for the non-sutured cases.) Non-sutured cases use the **Studies 1 to 4 solver setting with the viscous limit** (scaled with D1² and taken from the smallest cell edge, radial or axial, for every case); sutured cases a qualified predictor-off setting. **Provisional** until Phase 0b step 2 runs a step and a taper at 0.1 mm. | Phase 0: the first is stable and accurate on the straight 0.1 mm mesh; only the sutured mesh is known to need the second. | decided (Q9) |

---

## 14. Decisions made

- **Q1, diameters:** every 0.1 mm from 0.1 to 0.9 mm (9 diameters); 0.1, 0.5 and 0.9 mm first.
- **Q3, waveform (review decision D19, 2 December 2026):** two scenarios (perforator, high
  pulsatility) plus steady flow; the M(D) = 1.3·√D law is dropped.
- **Q7, LVA:** Study 6, with its own plan.
- **Q8, language:** English.
- **D8 (review):** if the Phase 0b recheck changes the published numbers of the sutured cases,
  add a short correction note to Study 3 and Study 4 and to the README; old results are not
  deleted.
- **D15 (review):** the 7° taper stays at every Series B diameter; graft lengths at Re ≤ 3 are
  reduced to one (plus the sentinel at Re 1); the 1 mm anchor and the Series A point Re 24 are
  one case for the step and graft; elastic, Carreau and video are gated on the pilot.
- **Round 2 review (E1 to E21, 2 December 2026):** solver setting by mesh type (A24), fixed
  Phase 0b tolerance, no low-TAWSS metric and no max RRT, benchmark at 1:1.5 and 1:2, n
  bracketed by 2.5 and 3.
- **Round 3 review (F1 to F12, 2 December 2026):** viscous limit scaled with D1² for every
  non-sutured case, analysis scaled through `analyze.load()`, no absolute RRT threshold,
  one-sided "no graft needed" rule, perforator pulse matched to the measured RI 0.70
  (peak/mean 2.63, Re_peak 24 at 1 mm).
- **Four-model answers to the open questions (3 December 2026):** Fable 5.2, Codex
  GPT-6.2-Sol, Kimi K3.1 and Ergo 1.0 answered Q2 to Q10 independently. They agreed with every
  suggested option except Q6, where Ergo wants the elastic case in any case. Six of their
  additions were applied: viscous limit from the smallest cell edge (Phase 0b), Re_peak 7.2 as
  a Series A point and third twin, the 25 % waist also at 0.1 mm plus suture-line shear rate
  and pressure drop, a fixed trigger for the elastic case, a "borderline" class and the
  X = 5, 15, 30 % band (section 9), and the n sensitivity moved from 0.1 to 0.3 mm. The
  questions stay open for the user and Ahmet.
- **Q2, Q4, Q9 and Q10 (3 December 2026):** the suggested options, on which all four models
  agreed; Q10 is still checked against Ahmet's experience. Q5 (needs Ahmet's numbers) and Q6
  (3 to 1) stay open.
- **D20, reconciliation with the doctor's answers (10 December 2026):**
  - **Q5:** bite with an absolute floor, `max(0.15·D1, 0.125 mm)`; the rest of the sutured
    shape scales with D1; waist 0 %, waist 25 % and a scaled bite as sensitivity at 0.3 mm.
  - **Q6:** the gated option with the fixed trigger (3 of 4 models; the trigger answers
    Ergo's objection that a loose condition is never run).
  - **Q10:** the doctor confirms the direction ("as the diameter decreases, the tolerance for
    mismatch increases") and gives no number; the thresholds stay as decided.
  - **Q11 (new):** 1.5 to 2.5 mm is not added to Study 5. Flap pedicles of that size stay
    inside the Reynolds range already studied; the hepatic artery is far outside it and is a
    candidate for a separate study, probably in 3D.
  - Clinical framing (section 1): arteries of 0.3 to 0.9 mm are the clinical range; 0.1 and
    0.2 mm are exploratory. Confirmed by the doctor: ratio 2 (A1), end-to-end (A3), the
    flap-based pulse (A5). No measured flow exists, so Q2 is unchanged.
  - Open questions to the doctors and to the mechanical engineer are kept in `questions/`;
    each states the working assumption used until it is answered, so none blocks the work.
  - Possible later studies, not part of Study 5: flow from the larger into the smaller vessel
    and side-to-end repairs (doctor's remark), the hepatic artery, LVA (Study 6).
- **D21, Phase 0b outcome (12 December 2026):**
  - All non-sutured cases of Series B (Re_peak 0.42 to 36.5) and, since the review of
    12 December, all of Series A: momentum predictor off, 3 outer correctors,
    `maxDeltaT = T/4000`; no viscous time-step limit. (Until the review the 20 Series A cases
    at Re_peak 13 and above kept the Studies 1 to 4 setting.)
    This replaces the non-sutured half of the Q9 decision; the sutured half stands.
  - All Series B diameters were run in one go instead of pilot first: with the new setting a
    case takes about an hour at every diameter.
  - Backflow is measured as described under "Phase 0b result"; OSI lengths and recovery
    lengths decide, backflow lengths carry 10 to 15 % uncertainty.
  - The length rule keeps its coefficient and gets a floor:
    `L_min = max(0.5·D1, 0.14·Re_peak·(D3 − D1))`.
  - Six graft-length cases at 0.7 and 0.9 mm were added (rule length × 1.2, × 1.5 and a long
    reference) to test the rule at small diameters directly.
  - Not run (gated, no trigger met): the elastic case at 0.5 mm (no decision at 0.5 mm lies
    near its threshold in the sutured cases: no backflow and no OSI zone), the Carreau pair
    and the video.
  - Backflow lengths of Study 5 are taken exactly at peak flow and are about 15 to 20 %
    longer than the Studies 1 to 4 convention for large zones; they are not mixed.
  - Open from D8: correction note for the OSI lengths of the sutured Study 3 cases (all 12
    rerun), and a rerun of the two elastic sutured cases of Study 4. Until the note is
    written the README carries a one-line pointer in its Study 3 and Study 4 sections.
- **D22, review of the results (12 December 2026).** Five AI models reviewed the result
  document, the Phase 0b findings, the code and the two question files (113 items). Applied:
  - **The result is stated against Re_peak first** and translated to a diameter second, with
    a table for other flow assumptions; the 0.6 mm limit is not claimed for digital arteries
    (their flow is about twice the anchor, section 11).
  - **"No graft needed" classes come from code** (`compare_scale.py`) with the rule of
    section 9. For the sutured joint the class is decided on backflow and OSI; the recovery
    length is reported but does not decide (a deviation from section 9: the sutured graft
    shortens the recovery length at almost every size, also where the direct joint has no
    backflow and no OSI zone).
  - **New measures:** the largest backflow in the heartbeat (41 stored moments), reversed
    stretches with interpolated ends, the shear rate relative to the donor vessel alone.
  - **Series A at Re_peak 13, 24.4 and 44 rerun** with the production setting and the
    refined step mesh; grafts at the rule length added; step and graft at 1 mm added
    to Series B.
  - **Controls:** whole-heartbeat tube with both production settings, more outer correctors,
    production setting on the fine mesh, fine mesh at the 0.7 mm sutured boundary;
    sensitivity (flow law, narrowing, bite) at 0.7 mm; sutured twins at 1 mm.
  - **Length rule:** stated as a sufficient length; both fit forms of section 2 reported.
  - **Graft diameter:** ranked as planned (recovery first); 1.3 to 1.55 are close, 1.55
    slightly better.
  - **Elastic case not run although its trigger was met by the sudden step at 0.5 mm**
    (OSI > 0.1 length exactly 0.100·D1): the case was defined for the sutured graft, where
    nothing is near a threshold, and needs the Study 4 generator. The Carreau pair had no
    numerical trigger and was not run.
  - **Fine step mesh (13 December 2026):** the production setting with T/4000 is not
    converged on a mesh with cells halved; with T/16000 or 8 outer correctors the backflow
    at peak is within 2 to 3 % of the converged fine-mesh value at Re_peak 0.42, and
    working mesh and fine mesh differ by 3 % at Re_peak 0.42 and 3 (Phase 0b findings,
    step 10). The largest backflow in the heartbeat (6 to 10 %) and the OSI length (two
    fine cells) keep an offset, and Re_peak 13 and 24.4 have no converged fine-mesh
    reference for the production setting.
- **D23, second review round (13 December 2026).** Three models reviewed the changes.
  - **Whole-heartbeat accuracy (open).** In the sutured and tapered production cases the
    donor wall shear is 4 to 8 % off away from peak flow (within 1 to 2 % at peak; step
    cases 2 %; Phase 0b findings, step 11). The classes "no graft needed" and
    "borderline" of the sutured joint rest on the backflow within the heartbeat, so seven
    sutured cases at the boundary were repeated with T/16000 (group `rev3`). The 0.7 mm
    fine-mesh control changed mesh and time step together and does not settle this.
    **Result of `rev3`:** no Series B class changes (0.6 mm no backflow; 0.7 and 0.8 mm
    and the 0.5 mm high-pulsatility case borderline; 0.9 mm useful). The 1 mm twin at
    Re_peak 9.9 loses its backflow and agrees with 0.6 mm. Values within the heartbeat
    are not converged at T/4000: largest backflow 4 to 15 % shorter, one write instant
    less, the OSI zone of 0.8 mm disappears, backflow at peak of 0.7 mm +20 %. The donor
    ratio is still 3 to 7 % off at T/16000. Open: whether sutured production cases
    should run with T/16000 (about 3.2 instead of 0.8 CPU hours each).
  - **The sutured class rule is a rule set after the results were seen,** not the rule
    of section 9: the matched graft is not compared, the recovery length is not counted,
    and backflow alone never gives "useful" (0.8 mm would be "useful" by section 9). In
    the code "no graft needed" now means exactly: no backflow at any of the 41 write
    instants and no OSI > 0.1 zone; the one-cell tolerance is 0.02 D1. No class changed.
    The author decided to keep the rule until the `rev3` runs are in; they changed no
    class, so the question whether to change the rule is open again.
  - **Step rule, precedence:** a metric that clearly fails gives "useful" even when the
    other lies within the tolerance of its threshold (section 9 says "borderline" when a
    metric is near; the code's reading is kept and stated).
  - **Re_peak limit narrowed:** "no backflow up to Re_peak about 10" holds for Series B
    (Womersley number up to 0.5). The 1 mm twin at the same Re_peak was borderline with
    T/4000 and has no backflow with T/16000, so the limit also holds at Womersley 0.75.
    Diameters converted from Re_peak for other flows are labelled hypothetical; for the
    high-pulsatility pulse only the three simulated points are given. The flow law
    exponent does not change the class at 0.7 mm; the narrowing does.
  - **Analysis:** peak metrics are left empty when the sample is not the peak instant,
    whole-heartbeat metrics when the 41 write instants are not all there; `converged` is
    filled for steady runs only.

## 15. Questions

### Q2: Which flow-versus-diameter law should be the base case? (engineers; doctors only if they know measured flows in small vessels)

**Context:** human retinal data give n = 2.76; other sources point to more flow at 0.1 mm
than that (n = 2.5), Murray to less (n = 3). Both brackets are run as sensitivity cases, at
0.3 and 0.5 mm where they matter (section 8). Four-model check: 4 of 4 chose the suggested
option.

**Decided (3 December 2026):** the suggested option; all four models chose it.

- [x] n = 2.76, Riva 1985, with n = 2.5 and n = 3 as sensitivity at 0.3 and 0.5 mm (Suggested)
- [ ] n = 3, Murray, with n = 2.5 and 2.76 as sensitivity
- [ ] n = 2.5 as base, with n = 2.76 and 3 as sensitivity

### Q4: Should Series A (controlled Re sweep) be part of Study 5? (engineers)

**Context:** it is the controlled experiment that makes the result independent of the
uncertain Q(t), and it gives the corrected length rule. About 36 cheap cases at 1 mm,
including Re_peak 7.2. Four-model check: 4 of 4 chose the suggested option.

**Decided (3 December 2026):** the suggested option; all four models chose it.

- [x] Yes, Series A and Series B (Suggested)
- [ ] Only Series B (realistic diameters)
- [ ] Only Series A

### Q5: How should the suture geometry scale at 0.1 to 0.3 mm? (both: doctors give the surgical practice, engineers turn it into geometry)

**Context:** Study 3 used a 15 % waist and a bite of 0.15 mm for a 1 mm vessel. With 11-0
or 12-0 sutures the thread is about as thin relative to the vessel as at 1 mm down to
0.2 mm, but at 0.1 mm it is 2 to 3 times thicker relative to the vessel (no thread is thinner
than 12-0). Ahmet's experience would help here: a surgeon cannot see the narrowing as a
percentage, but can give thread size, number of stitches and bite. Four-model check: 2 chose
the suggested option, 2 a combination with the third; the suggested option now includes it.

**Decided (10 December 2026):** a new option, from the doctor's answer and the literature
check. The doctor: 11-0 or 12-0, the needle matters more than the thread, 4 to 5 stitches,
bite 1 to 1.5 wall thicknesses but at least 2 to 3 needle diameters, always dilates, ideally
no narrowing. Literature: a 50 µm needle below 0.5 mm [P1]. This contradicts pure scaling
with D1, which all four models had preferred before the answer was known.

- [ ] Scale waist and bite with D1 (same shape as Study 3), add a 25 % waist at 0.3 and 0.1 mm
- [ ] Keep absolute bite and thread sizes (relatively larger waist in small vessels)
- [x] Bite with an absolute floor, `max(0.15·D1, 0.125 mm)`; dilation, 15 % waist and gather scale with D1; waist 0 %, waist 25 % and a scaled bite as sensitivity at 0.3 mm (Suggested)

### Q6: Should Study 4 (elastic walls) be repeated at small diameters? (engineers)

**Context:** Study 4 showed elasticity changes the metrics by at most about 15 % at 1 mm. No
compliance data exist below 1 mm. Four-model check: 3 chose the suggested option and asked
for a fixed trigger; Ergo chose "in any case", because a loose condition means the case is
probably never run.

**Decided (10 December 2026):** the suggested option.

- [x] Only if the trigger of Phase 2 fires (a 0.5 mm decision near its threshold, or OSI near 0.1); then one elastic vein-graft case at 0.5 mm with its rigid twin (Suggested)
- [ ] One elastic case at 0.5 mm in any case
- [ ] Skip it

### Q9: Which solver setting should Study 5 use? (engineers)

**Context:** on the straight 0.1 mm mesh the Studies 1 to 4 setting with the viscous limit is
stable and the most accurate run of Phase 0, and affordable for non-sutured cases (provisional:
no step or taper has been run at 0.1 mm yet). On the
sutured mesh it oscillates at every size tested, 1 mm included; there the momentum predictor
off is stable, but at 1 mm it changed the Study 1 backflow length by 10 % and the OSI length
by 20 %. Both are qualified in Phase 0b against the fixed tolerance; the viscous limit uses
the smallest cell edge. Four-model check: 4 of 4 chose the suggested option.

**Decided (3 December 2026):** the suggested option; all four models chose it.
**Superseded for the non-sutured cases by Phase 0b (decision D21, 12 December 2026):** the
Studies 1 to 4 setting is not converged in the time step at low Re; all production cases use
the predictor off (3 outer correctors on non-sutured meshes, 2 on sutured ones).

- [x] By mesh type: non-sutured cases with the Studies 1 to 4 setting and the viscous limit; sutured cases with the predictor off, qualified at every diameter (Suggested; decision before Phase 0b, changed by D21)
- [ ] Predictor off for every case, with whatever time step Phase 0b shows is needed
- [ ] Decide after Phase 0b without a preference now

### Q10: When is a graft "not needed" at small diameters? (both, mainly doctors: the thresholds are clinical; engineers check they can be measured)

**Context:** the rule in section 9 needs two thresholds. Backflow length at most X % above the
creeping-flow value for the diameter ratio (the smallest possible backflow behind a sharp
step), and an OSI > 0.1 length below Y·D1. These are clinical choices; Ahmet's view would help.
X = 5 % is below one cell even on the refined mesh (about 1.3 µm at 0.1 mm), and Y = 0 lets a
single noisy cell decide. Section 9 shows the expected boundary diameter for X = 5, 15 and
30 % (about 0.18, 0.26 and 0.35 mm, perforator). Four-model check: 4 of 4 chose the
suggested option.

**Decided (3 December 2026), to be checked by Ahmet:** the suggested option; all four
models chose it. The doctor confirmed the direction on 10 December 2026 ("as the diameter
gets smaller, the tolerance for mismatch increases") and gave no number.

- [x] X = 15 %, Y = 0.1·D1, with a "borderline" answer near the threshold and the X = 5, 15, 30 % band reported (Suggested)
- [ ] Stricter: X = 5 %, Y = 0 (no oscillating shear at all)
- [ ] Ahmet proposes values from clinical experience

### Q11: Should the surgeon's main range, 1.5 to 2.5 mm, be added to Study 5? (both)

**Context:** the doctor's main work (liver transplant, free tissue transfer) uses vessels of
1.5 to 2.5 mm; below 1 mm he sutures arteries mainly in finger replantation. Flap pedicles
of 1.5 to 2.5 mm carry about 5 to 15 mL/min, a peak Reynolds number below about 100 (our
estimate), which Studies 1 to 5 cover. The hepatic artery carries about 100 to 300 mL/min, a
mean Reynolds number of about 250 to 650, where the laminar axisymmetric model may no longer
hold.

**Decided (10 December 2026):** not in Study 5.

- [x] No: Study 5 stays at 0.1 to 0.9 mm; the hepatic artery is noted as a candidate for a separate study, and asked to the doctors (D6) and the engineer (M9) (Suggested)
- [ ] Add two Series A points at Re_peak 88 and about 120
- [ ] Add a Series C at 1.5, 2.0 and 2.5 mm with flap and liver flows
