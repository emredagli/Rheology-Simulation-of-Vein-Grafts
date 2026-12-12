# Study 5, Phase 0b: numerical qualification (10 to 12 December 2026)

[Plan](../plans/STUDY_5_SMALL_DIAMETERS_PLAN.md) · [Phase 0 findings](phase0/PHASE0_FINDINGS.md) · [Results](results/scale.md)

> **AI model:** the cases, scripts, analysis and this write-up were produced with
> **Claude Fable 5.2** (Anthropic) in Claude Code, under the author's direction.

Phase 0b had to show, before any result of Study 5 is used, that the numbers do not depend on
the time step, the mesh or the solver setting, and that the method reproduces a published
benchmark. 98 cases were run (`q2` to `q9` in [make_study5.py](make_study5.py)); all finished
without a solver failure. Lengths are in units of the donor diameter D1.

## Summary

| Step | Question | Result |
|---|---|---|
| 2 | Is the non-sutured setting stable at 0.1 mm? | Yes with the viscous time-step limit taken from the **smallest** cell edge; unstable when only the radial edge is used |
| 3 | Time step at 1 mm, Re_peak 44 | Studies 1 to 4 setting is independent of the time step (Courant 1, 0.25, 0.0625 identical) |
| 4 | Sutured setting, 1 mm and 0.1 mm | `maxDeltaT = T/4000` is enough (T/8000 and T/16000 give the same) |
| 5 | Straight 0.1 mm tube, whole heartbeats | Wall shear 0.9986 of Poiseuille, no fake backflow, both pulses |
| 6 | Mesh convergence | Decision metrics within 5 % or one cell; two lengths outside (below) |
| 7 | Benchmark, Oliveira 1998 | Within 1.5 % on the fine mesh, within 2.7 % (ratio 2) on the working mesh |
| 8 | Study 3 recheck (12 cases) | Shear rates and backflow reproduced; published OSI lengths of sutured cases too long where the disturbance is small |
| 9 (new) | Time step at low Re | **The Studies 1 to 4 setting is not converged below Re_peak about 10.** A new setting fixes it and removes the viscous time-step limit |

Two things changed the plan:

1. **New solver setting for all non-sutured cases of Series B and for Series A below
   Re_peak 10:** momentum predictor off, 3 outer correctors, `maxDeltaT = T/4000`, Courant 1.
   It is converged in the time step, agrees with the Studies 1 to 4 setting where that one is
   valid (Re_peak 24 and 44), and makes a 0.1 mm case take 0.7 CPU hours instead of more than 11.
2. **A measuring error in the backflow length of sutured walls** was found and fixed in the
   Study 5 analysis (below, "Backflow on sutured walls").

## Step 2: non-sutured setting at 0.1 mm (short runs, 30 ms)

| Case | Viscous limit from | ν·Δt/Δ² | Result |
|---|---|---|---|
| `q2_step01_ref_dmin` | smallest edge | 3.5 | stable |
| `q2_step01_ref_dr` | radial edge, axial cell 0.025·D1 | 4.8 on the axial cell | stable |
| `q2_step01_std` | radial edge, unrefined axial cells | 3.5 | stable |
| `q2_step141_ref_dr` | radial edge, axial cell 0.01·D1 | 30 on the axial cell | unstable: Δt collapsed to 2.4e-6 s |
| `q2_taper01` | smallest edge | 3.5 | stable for 12.9 ms, then cut off by a container stop; not a finished test |

So the limit must follow the smallest cell edge. Because a 0.01·D1 axial cell would cost ten
times more steps, the axial cell behind a step is not made smaller than 0.02·D1
(`DX_STEP_MIN`); that is h/10 for the 1 → 1.41 step and h/20 for the 1 → 2 step.

## Step 3: time step at 1 mm

Study 1 step (1 → 2), carotid pulse, Re_peak 44:

| Case | Setting | Backflow | OSI > 0.1 length |
|---|---|---|---|
| `q3_step_on_co1` | Studies 1 to 4, Courant 1 | 1.854 | 1.20 |
| `q3_step_on_co025` | Courant 0.25 | 1.839 | 1.20 |
| `q3_step_on_co00625` | Courant 0.0625 | 1.840 | 1.20 |
| `q3_step_nomp` | predictor off, 1 outer corrector | 1.457 | 1.52 |
| `q3_step_nomp_nc4` | predictor off, 4 pressure correctors | 1.774 | 1.28 |

The Studies 1 to 4 setting is time-step independent here. The predictor-off setting with one
outer corrector is not accurate (Phase 0 found the same); it needs outer correctors (step 9).

## Step 4: sutured setting

Sutured 1 → 2 at 1 mm, carotid pulse (three heartbeats), and at 0.1 mm, perforator pulse:

| Case | `maxDeltaT` | Backflow (total) | OSI > 0.1 length | Peak shear rate [1/s] |
|---|---|---|---|---|
| `q4_sut1_t4000` | T/4000 | 1.75 | 1.35 | 2754 |
| `q4_sut1_t8000` | T/8000 | 1.75 | 1.35 | 2754 |
| `q4_sut1_t16000` | T/16000 | 1.75 | 1.33 | 2754 |
| `q4_sut01_t4000` | T/4000 | 0 | 0 | 1323 |
| `q4_sut01_t16000` | T/16000 | 0 | 0 | 1321 |
| `q4_sut01_steady_w7` | steady, peak flow | 0 | n/a | 1318 |

Four pressure correctors change nothing (1.33 to 1.35). The 0.1 mm pulsatile run agrees with
the steady run at peak flow within 0.4 %: at this size the flow is quasi-steady.

## Step 5: straight 0.1 mm tube over whole heartbeats

| Case | Pulse | Steps | Wall shear / Poiseuille at peak | Backflow | Max OSI |
|---|---|---|---|---|---|
| `q5_tube01_perf` | perforator | 280 207 | 0.9986 | 0 | 3e-8 |
| `q5_tube01_high` | high pulsatility | 280 207 | 0.9986 | 0 | 3e-8 |

The remaining 0.14 % is the radial discretisation (17 cells), the same at every time.

## Step 6: mesh convergence (cells halved in both directions)

Sudden step 1 → 2, perforator pulse, new setting on the working mesh:

| Re_peak | Backflow, working → fine | OSI > 0.1 length | Recovery length |
|---|---|---|---|
| 0.42 | 0.243 → 0.255 (+5 %) | 0.075 → 0.056 (one cell) | 0.888 → 0.894 (+1 %) |
| 3 | 0.288 → 0.320 (+10 %) | 0.100 → 0.081 (one cell) | 0.938 → 0.931 (−1 %) |
| 24.4 | 1.04 → 1.06 (+2 %) | 0.40 → 0.38 (−5 %) | 1.64 → 1.62 (−1 %) |

Sutured direct 1 → 2 (fine mesh with T/16000):

| Re_peak | Backflow (total) | OSI > 0.1 length | Recovery length |
|---|---|---|---|
| 0.42 | 0 → 0 | 0 → 0 | 0.36 → 0.30 |
| 3 | 0 → 0 | 0 → 0 | 0.36 → 0.34 |
| 24.4 | 0.85 → 0.70 (−17 %) | 0.51 → 0.53 (+4 %) | 1.00 → 0.98 (−2 %) |

The fine sutured mesh gives the same with T/4000 and T/16000 (backflow 0.70 in both).

Against the fixed tolerance (lengths within 5 % or one cell, TAWSS within 5 %):

- **Inside:** OSI length, recovery length, time-averaged wall shear, and whether there is
  backflow at all. The decisions of Study 5 rest on these.
- **Outside:** the peak backflow length of the step at Re_peak 3 (10 %, about one working
  cell of 0.025 D1) and of the sutured wall at Re_peak 24 (17 %). Backflow lengths are
  therefore reported with an uncertainty of about 10 % (steps) and 15 % (sutured walls).

## Step 7: steady sudden expansion against Oliveira 1998 (Table 3)

Reattachment length x_R/h, deviation from the benchmark:

| Ratio | Re | Benchmark | Axial cell h/10 | h/20 (working mesh) | h/20, cells halved |
|---|---|---|---|---|---|
| 2 | 0.5 | 0.529 | −4.1 % | −1.2 % | |
| 2 | 1 | 0.549 | −4.1 % | −1.6 % | +1.3 % |
| 2 | 2 | 0.592 | −4.3 % | −1.9 % | |
| 2 | 5 | 0.746 | −4.8 % | −2.7 % | −0.3 % |
| 1.5 | 0.5 | 0.603 | −9.4 % | −7.8 % | |
| 1.5 | 1 | 0.615 | −9.2 % | −7.5 % | −1.2 % |
| 1.5 | 2 | 0.642 | −9.3 % | −7.3 % | |
| 1.5 | 5 | 0.736 | −8.5 % | −6.7 % | −1.4 % |

The method reproduces the benchmark within 1.5 % when the mesh is fine enough. On the working
mesh the ratio 1.5 step is 7 % short, which is one cell: the step is only 0.25 D1 high (8
radial cells). The 1 → 1.41 step of the graft cases is smaller still (0.205 D1), so its
backflow lengths carry the same one-cell uncertainty; comparisons between graft cases use the
same mesh and are not affected.

## Step 8: Study 3 recheck

The first two reruns moved in the OSI length, so all 12 sutured cases of Study 3 were rerun
with the sutured setting (1 mm, carotid pulse, the original meshes). Published value → rerun;
backflow measured with the Study 3 function:

| Case | Backflow at peak [mm] | OSI > 0.1 length [mm] | Max OSI | Peak shear rate [1/s] |
|---|---|---|---|---|
| 1 → 1 mm (suture line only) | 0.00 → 0.00 | 0.38 → 0.00 | 0.28 → 0.01 | 3866 → 3947 |
| Direct 1 → 1.5 mm | 0.53 → 0.53 | 0.32 → 0.18 | 0.33 → 0.15 | 2511 → 2561 |
| Direct 1 → 2 mm | 1.43 → 1.75 | 1.34 → 1.35 | 0.46 → 0.49 | 2698 → 2754 |
| Graft 1.41 × 5 mm, 1 → 2 mm | 0.49 → 0.49 | 0.44 → 0.22 | 0.44 → 0.14 | 2613 → 2684 |
| Graft 1.73 × 5 mm, 1 → 3 mm | 0.95 → 1.13 | 2.59 → 2.15 | 0.45 → 0.48 | 2707 → 2770 |
| Graft 2.5 mm long | 0.49 → 0.54 | 0.57 → 0.26 | | |
| Graft 3.5 mm long | 0.49 → 0.49 | 0.31 → 0.22 | | |
| Graft 10 mm long | 0.49 → 0.49 | 0.56 → 0.22 | | |
| Graft, no waist | 0.00 → 0.00 | 0.00 → 0.00 | 0.00 → 0.00 | 1168 → 1199 |
| Graft, waist 25 % | 1.53 → 1.61 | 1.57 → 1.21 | 0.46 → 0.47 | 5205 → 5245 |
| Graft, no dilation | 1.48 → 1.48 | 1.52 → 0.94 | 0.45 → 0.46 | 4387 → 4501 |
| Graft, gather over 1 mm | 0.10 → 0.10 | 0.85 → 0.00 | 0.44 → 0.09 | 2599 → 2669 |

- **Peak shear rates are reproduced** within 3 %.
- **Backflow lengths are reproduced** except in the two largest cases (direct 1 → 2 and the
  1 → 3 graft), which are 19 to 22 % longer. This is the sampling instant, not the solver:
  Study 5 writes exactly at peak flow, Studies 1 to 4 wrote about 10 ms before it, and a
  large backflow zone is still growing fast at that time (sudden step 1 → 2: 1.00 mm 21 ms
  before the peak, 1.88 mm at the peak, 2.12 mm 21 ms after it; Study 1 published 1.64 mm).
  Backflow lengths of Study 5 and of Studies 1 to 4 are therefore not directly comparable;
  comparisons inside each study are.
- **The published OSI lengths of the sutured cases are too long wherever the disturbance is
  small or moderate.** The clearest case is the suture line alone (1 → 1 mm): 0.38 mm
  published, none in the rerun. The original runs have the wall-shear spikes found in Phase
  0, which disturb the time averages; the reruns have none. In the strongly disturbed direct
  1 → 2 case the OSI length is unchanged (1.34 and 1.35 mm).
- **The conclusions of Study 3 stand, and some become clearer:** the graft still cuts the
  backflow (1.75 → 0.49 mm), the waist still decides the outcome (none without waist, 1.61 mm
  at 25 %), the length rule still holds (same backflow from 2.5 to 10 mm, now also the same
  OSI length of 0.22 to 0.26 mm). Two statements change: the suture line alone does not
  create oscillating shear, and a longer gather removes the OSI zone instead of doubling it.

A correction note for the OSI lengths in Study 3 and in the README is due (decision D8). The
two elastic sutured cases of Study 4 could not be rerun with the Study 5 generator and are
open; Study 4 reported that only the OSI length changed there (by 0.1 to 0.5 mm), which is
the quantity now in doubt.

## Step 9 (new): time step at low Re

Series A was first run with the Studies 1 to 4 setting and the viscous limit (ν·Δt/Δ² = 3.5).
Comparing with the fine-mesh runs showed that the OSI length was not converged at low Re. A
time-step study on the 1 → 2 step followed (1 mm, perforator pulse):

| Re_peak | Setting | Backflow at peak | OSI > 0.1 length | CPU h |
|---|---|---|---|---|
| 0.42 | Studies 1 to 4, ν·Δt/Δ² = 3.5 | 0.278 | 0.225 | 0.12 |
| 0.42 | time step ÷ 4 | 0.248 | 0.050 | 0.45 |
| 0.42 | time step ÷ 16 | 0.247 | 0.050 | 1.72 |
| 0.42 | 3 outer correctors | 0.245 | 0.075 | 0.36 |
| 0.42 | 3 outer correctors, time step ÷ 4 | 0.247 | 0.050 | 1.27 |
| 0.42 | **predictor off, 3 outer correctors, T/4000** | 0.243 | 0.075 | 0.78 |
| 0.42 | predictor off, 5 outer correctors, T/4000 | 0.246 | 0.050 | 1.16 |
| 3 | Studies 1 to 4, ν·Δt/Δ² = 3.5 | 0.329 | 0.225 | 0.11 |
| 3 | time step ÷ 4 | 0.296 | 0.075 | 0.43 |
| 3 | time step ÷ 16 | 0.295 | 0.075 | 1.63 |
| 3 | **predictor off, 3 outer correctors, T/4000** | 0.288 | 0.100 | 0.71 |
| 7.2 | Studies 1 to 4, ν·Δt/Δ² = 3.5 | 0.432 | 0.225 | 0.12 |
| 7.2 | time step ÷ 4 | 0.400 | 0.125 | 0.40 |
| 7.2 | **predictor off, 3 outer correctors, T/4000** | 0.386 | 0.125 | 0.65 |
| 24.4 | Studies 1 to 4 (Courant-limited) | 1.040 | 0.40 | 0.07 |
| 24.4 | **predictor off, 3 outer correctors, T/4000** | 1.012 | 0.40 | 0.55 |
| 44 (carotid) | Studies 1 to 4 (Courant-limited) | 1.854 | 1.20 | 0.07 |
| 44 (carotid) | **predictor off, 3 outer correctors, T/4000** | 1.829 | 1.20 | 0.53 |

What this shows:

- With the Studies 1 to 4 setting at low Re the time step is set by `maxDeltaT`, not by the
  Courant number, and one PISO pass per step is not enough: the peak backflow is about 10 %
  too long and the OSI length two to four times too long. Cycle averages (mean reattachment
  point, recovery length, pressure drop) are not affected.
- A four times smaller time step is converged (÷ 16 gives the same). Three outer correctors
  at the original time step give the same result.
- **The predictor-off setting with 3 outer correctors agrees with the converged values within
  one cell at low Re and within 3 % with the Studies 1 to 4 setting at Re_peak 24 and 44.**
  It does not need the viscous time-step limit.
- Directly at 0.1 mm (`q9_step01_nomp_out3`, ν·Δt/Δ² = 113): stable, backflow 0.257 D1
  (steady benchmark about 0.26 D1 on a fine mesh, 0.25 on this mesh), OSI length 0.025 D1,
  0.69 CPU hours. The Studies 1 to 4 setting with the viscous limit would need about
  390 000 steps (more than 11 hours) and four times that to be converged.

Consequences:

- Series B non-sutured cases (step, graft, taper) use the new setting at every diameter.
- The 16 Series A cases below Re_peak 10 were rerun with the new setting and the refined
  step mesh; the 20 cases at Re_peak 13, 24.4 and 44 keep the Studies 1 to 4 setting (there
  the Courant limit keeps the time step small, step 3).
- Studies 1 to 4 themselves ran at Re_peak 44 and above and are not affected.

## Backflow on sutured walls: a measuring error

`recirculation_length` in `scripts/analyze.py` counts, for every suture line, only the first
stretch of reversed wall shear. On a sutured wall this can be a two-cell stretch just behind
the waist, in front of the main backflow zone. Example, sutured direct 1 → 2 at Re_peak 24:
the function returns 0.05 D1 on the working mesh and 0.70 D1 on the fine mesh, while the
reversed wall is 0.85 and 0.70 D1 long.

`analyze_study5.py` therefore also reports `backflow_sum` (all reversed stretches) and
`backflow_main` (the longest one); Study 5 uses `backflow_sum` on tapers and sutured walls
and the last reattachment point (`xr_last`, interpolated) behind sharp steps. In the 12
Study 3 reruns the two measures differ in one case only (1 → 3 mm graft: 1.13 mm with the
Study 3 function, 1.93 mm in total, because it has reversed flow at both suture lines and
behind the waist). The Study 4 sutured cases have not been checked with the new measure.

## Run times

About 0.1 s per time step for 7 000 to 11 000 cells on one core. With the new setting every
transient case takes 0.5 to 2 CPU hours regardless of diameter (12 000 to 16 000 steps); the
fine sutured meshes with T/16000 took 11 to 14 hours each. All 218 Study 5 cases ran in about
31 hours of wall time on 10 cores, including a 49 minute pause when the laptop went to sleep.
