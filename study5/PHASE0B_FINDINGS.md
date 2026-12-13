# Study 5, Phase 0b: numerical qualification (10 to 13 December 2026)

[Plan](../plans/STUDY_5_SMALL_DIAMETERS_PLAN.md) · [Phase 0 findings](phase0/PHASE0_FINDINGS.md) · [Results](results/scale.md)

> **AI model:** the cases, scripts, analysis and this write-up were produced with
> **Claude Fable 5.2** (Anthropic) in Claude Code, under the author's direction.

Phase 0b had to show, before any result of Study 5 is used, that the numbers do not depend on
the time step, the mesh or the solver setting, and that the method reproduces a published
benchmark. 98 cases were defined (97 in the groups `q2` to `q9` of
[make_study5.py](make_study5.py) and one smoke test). 96 ran to their end; the two that did
not are short `q2` diagnostics (one became unstable, which was the point of the test, and one
was cut off by a container stop; step 2). 18 control cases were added in the review of
12 and 13 December 2026 (groups `rev` and `rev2`, step 10); a second review round added the
whole-heartbeat check of step 11 and seven more runs (group `rev3`). Lengths are axial and in units of the
donor diameter D1.

## Summary

| Step | Question | Result |
|---|---|---|
| 2 | Is the non-sutured setting stable at 0.1 mm? | Yes with the viscous time-step limit taken from the **smallest** cell edge; unstable when only the radial edge is used |
| 3 | Time step at 1 mm, Re_peak 44 | Studies 1 to 4 setting is independent of the time step (Courant 1, 0.25, 0.0625 identical) |
| 4 | Sutured setting, 1 mm and 0.1 mm | For the values at peak flow and the OSI length `maxDeltaT = T/4000` is enough (T/8000 and T/16000 give the same); not for the wall shear away from the peak (step 11) |
| 5 | Straight 0.1 mm tube, whole heartbeats | Wall shear 0.9986 of Poiseuille, no fake backflow, both pulses |
| 6 | Mesh convergence | At peak flow: OSI and recovery lengths mostly within 5 % or one cell, backflow lengths outside (below). The 0.7 mm sutured control changed mesh and time step together |
| 7 | Benchmark, Oliveira 1998 | Within 1.5 % on the fine mesh; on the working mesh within 2.7 % (ratio 2) and 9 % (ratio 1.5) |
| 8 | Study 3 recheck (12 cases) | Shear rates and backflow reproduced; published OSI lengths of sutured cases too long where the disturbance is small |
| 9 (new) | Time step at low Re | **The Studies 1 to 4 setting is not converged below Re_peak about 10.** A new setting fixes it and removes the viscous time-step limit |
| 10 (review) | Controls of the production setting | Whole-heartbeat wall shear in a straight tube within 2 % (3 % for the sutured setting); more outer correctors shorten an OSI zone by one cell; on a mesh with cells halved the production setting needs T/16000 or 8 outer correctors, and then gives the backflow at peak within 2 to 3 % of the converged value at Re_peak 0.42 |
| 11 (review, round 2) | Whole heartbeat in the production cases themselves | **Sutured and tapered cases: donor wall shear 4 to 8 % off away from peak flow** (step cases 2 %); within 1 to 2 % at peak. Seven sutured boundary cases repeated with T/16000: no Series B class changes, the 1 mm twin at Re_peak 9.9 loses its backflow; values within the heartbeat move by up to 15 to 25 % |

Two things changed the plan:

1. **New solver setting for all non-sutured cases of Series A and B:** momentum predictor
   off, 3 outer correctors, 2 pressure correctors, `maxDeltaT = T/4000`, Courant 1. (Sutured
   cases: momentum predictor off, 2 outer, 2 pressure and 2 non-orthogonal correctors,
   `maxDeltaT = T/4000`, Courant 1; step 4.)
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

Sharp graft 1 → 1.41 → 2 (3 D1 long), perforator pulse, Re_peak 1; backflow behind the second
suture line:

| Case | Setting | Backflow | OSI > 0.1 length |
|---|---|---|---|
| `q3_graft_re1_on` | Studies 1 to 4 | 0.182 | 0.084 |
| `q3_graft_re1_on_fine` | Studies 1 to 4, time step ÷ 4 | 0.169 | 0.021 |
| `q3_graft_re1_nomp` | predictor off, 1 outer corrector | 0.154 | 0.105 |
| `q3_graft_re1_nomp_nc4` | predictor off, 4 pressure correctors | 0.163 | 0.042 |

The Studies 1 to 4 setting is time-step independent at Re_peak 44. At Re_peak 1 it is not
(backflow 8 % too long, OSI zone four times too long), which was the first sign of the
problem of step 9. The predictor-off setting with one outer corrector is not accurate (Phase 0
found the same); it needs outer correctors (step 9).

## Step 4: sutured setting

The sutured setting is: momentum predictor off, 2 outer correctors, 2 pressure correctors,
2 non-orthogonal correctors, Courant 1, `maxDeltaT = T/4000`. Sutured 1 → 2 at 1 mm, carotid
pulse (three heartbeats), and at 0.1 mm, perforator pulse:

| Case | `maxDeltaT` | Backflow at peak (Studies 1 to 4 measure) | OSI > 0.1 length | Peak shear rate [1/s] |
|---|---|---|---|---|
| `q4_sut1_t4000` | T/4000 | 1.75 | 1.35 | 2754 |
| `q4_sut1_t8000` | T/8000 | 1.75 | 1.35 | 2754 |
| `q4_sut1_t16000` | T/16000 | 1.75 | 1.33 | 2754 |
| `q4_sut01_t4000` | T/4000 | 0 | 0 | 1323 |
| `q4_sut01_t16000` | T/16000 | 0 | 0 | 1321 |
| `q4_sut01_steady_w7` | steady, peak flow | 0 | n/a | 1318 |

With the Study 5 measure (total reversed length) the three 1 mm runs give 1.678, 1.678 and
1.675. Four pressure correctors change nothing (1.33 to 1.35). These are values at peak flow and
cycle averages of a strongly disturbed case; the wall shear away from the peak is not
converged at T/4000 (step 11). The 0.1 mm pulsatile run agrees with
the steady run at peak flow within 0.4 %: at this size the flow is quasi-steady. The steady
sutured runs are not converged (pressure residual 1e-4 to 3e-3 after the fixed 3000
iterations, unchanged since iteration 500; the steady step runs reach 1e-11), so they are a
rough check only. `metrics.csv` now carries the final residual (`p_residual_final`) and
marks these runs as not converged.

## Step 5: straight 0.1 mm tube over whole heartbeats

| Case | Pulse | Steps | Wall shear / Poiseuille at peak | Backflow | Max OSI |
|---|---|---|---|---|---|
| `q5_tube01_perf` | perforator | 280 207 | 0.9986 | 0 | 3e-8 |
| `q5_tube01_high` | high pulsatility | 280 207 | 0.9986 | 0 | 3e-8 |

The remaining 0.14 % is the radial discretisation (17 cells), the same at every time.

## Step 6: mesh convergence (cells halved in both directions)

Sudden step 1 → 2 at 1 mm, perforator pulse. Working mesh: the production runs of Series A
(`a_step2_re0.42`, `a_step2_re3`, `a_step2_re24.4`). Fine mesh: runs with the Studies 1 to 4
setting whose time step is converged (`q9_step2_re0.42_fine_dt4`, `q6_step_re3_fine`,
`q6_step_re24.4_fine`). The two columns therefore differ in the solver setting as well.
Step 10 repeats the comparison with the production setting on both meshes (fine mesh with
T/16000): the backflow at peak then changes by 3 % at Re_peak 0.42 and 3.

| Re_peak | Backflow at peak, working → fine | OSI > 0.1 length | Recovery length |
|---|---|---|---|
| 0.42 | 0.243 → 0.255 (+5 %) | 0.075 → 0.056 (one cell) | 0.888 → 0.894 (+1 %) |
| 3 | 0.288 → 0.320 (+11 %) | 0.100 → 0.081 (one cell) | 0.938 → 0.931 (−1 %) |
| 24.4 | 1.00 → 1.06 (+6 %) | 0.43 → 0.38 (two cells) | 1.67 → 1.62 (−3 %) |

Sutured direct 1 → 2 at 1 mm (`q6_sut_re*` → `q6_sut_re*_fine`, the fine mesh with T/16000),
backflow as the total reversed length with interpolated ends:

| Re_peak | Backflow at peak | Largest backflow in the heartbeat | OSI > 0.1 length | Recovery length | Peak shear rate [1/s] |
|---|---|---|---|---|---|
| 0.42 | 0 → 0 | 0 → 0 | 0 → 0 | 0.36 → 0.30 | 23.7 → 25.0 (+5 %) |
| 3 | 0 → 0 | 0 → 0 | 0 → 0 | 0.36 → 0.34 | 167 → 178 (+6 %) |
| 24.4 | 0.80 → 0.68 (−15 %) | 1.01 → 1.00 (−1 %) | 0.51 → 0.53 (+4 %) | 1.00 → 0.98 (−2 %) | 1460 → 1513 (+4 %) |

On the fine sutured mesh the time step matters a little at Re_peak 24.4: with `maxDeltaT` =
T/4000 (`q6_sut_re24.4_fine_dtcoarse`; the Courant number limits the step to about T/6200) the backflow is the same (0.67) but the OSI > 0.1 length is
0.58 instead of 0.53 (+9 %). At Re_peak 0.42 and 3 the same coarse time step on the fine mesh
gives a donor wall shear 10 % too high at peak (ratio to Poiseuille 1.103 instead of 1.018).
The fine-mesh values above are those with T/16000.

Against the fixed tolerance (lengths within 5 % or one cell, TAWSS within 5 %):

- **Inside:** time-averaged wall shear, whether there is backflow at all, the recovery length
  of the step (the sutured wall at low Re: 0.36 → 0.30 D1, one coarse cell of 0.08 D1 but
  17 %), the largest backflow in the heartbeat of the sutured wall at Re_peak 24.4, and the
  OSI length except at Re_peak 24.4 on the step (two cells).
- **Outside:** the backflow at peak of the step (5 to 11 %; one working cell is 0.025 D1) and
  of the sutured wall at Re_peak 24 (15 %). Backflow lengths at peak are therefore reported
  with an uncertainty of about 10 % (steps) and 15 % (sutured walls). The peak shear rate at
  the suture line is 4 to 6 % higher on the fine mesh.
- **At the decision boundary** (0.7 mm sutured direct, `b_d0.7_sut` → `r_d0.7_sut_fine`,
  the fine mesh with T/16000): mesh and time step change together in this one control. The
  class does not change (borderline) and both runs have backflow at 3 of 41 write instants,
  but the lengths are outside the tolerance.

  | | Working mesh | Fine mesh |
  |---|---|---|
  | Backflow at peak | 0.14 | 0 |
  | Largest backflow in the heartbeat | 0.27 | 0.32 (+21 %) |
  | Write instants with backflow (of 41) | 3 | 3 |
  | OSI > 0.1 length | 0 | 0 |
  | Recovery length | 0.60 | 0.54 (−10 %) |
  | Donor wall shear / Poiseuille in the heartbeat (step 11) | 0.943 to 1.092 | 0.923 to 1.122 |
  | Peak shear rate [1/s] | 1385 | 1470 (+6 %) |

  The backflow sits at write instants 7 to 9 on the working mesh (0.14, 0.27, 0.16 D1) and at
  8 to 10 on the fine mesh (0.31, 0.32, 0.11 D1): one instant later. By the check of step 11
  the fine run is not more accurate within the heartbeat than the working run, so the
  difference cannot be assigned to the mesh. The run on the working mesh with T/16000
  (`r_d0.7_sut_dt4`, step 11) separates the two.

## Step 7: steady sudden expansion against Oliveira 1998 (Table 3)

Reattachment length x_R/h, deviation from the benchmark:

| Ratio | Re | Benchmark | Axial cell h/10 | Working mesh | Working axial cell, radial cells doubled and axial halved |
|---|---|---|---|---|---|
| 2 | 0.5 | 0.529 | −4.1 % | −1.2 % | |
| 2 | 1 | 0.549 | −4.1 % | −1.6 % | +1.3 % |
| 2 | 2 | 0.592 | −4.3 % | −1.9 % | |
| 2 | 5 | 0.746 | −4.8 % | −2.7 % | −0.3 % |
| 1.5 | 0.5 | 0.603 | −9.4 % | −8.8 % | |
| 1.5 | 1 | 0.615 | −9.2 % | −8.7 % | −1.2 % |
| 1.5 | 2 | 0.642 | −9.3 % | −8.6 % | |
| 1.5 | 5 | 0.736 | −8.5 % | −7.9 % | −1.4 % |

The working mesh has an axial cell of h/20 for ratio 2 (0.025 D1) and of 0.02 D1 (h/12, the
floor of step 2) for ratio 1.5. The four working-mesh rows of ratio 1.5 were rerun in the
review: the first version of this table had them from a finer axial cell (0.0125 D1) than
the committed cases and showed −7 %.

The method reproduces the benchmark within 1.5 % when the mesh is fine enough. On the working
mesh the ratio 1.5 step is 8 to 9 % short, which is one cell: the step is only 0.25 D1 high (8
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
| Graft 2.5 mm long (= L_min) | 0.49 → 0.54 (+10 %) | 0.57 → 0.26 | | |
| Graft 3.5 mm long | 0.49 → 0.49 | 0.31 → 0.22 | | |
| Graft 10 mm long | 0.49 → 0.49 | 0.56 → 0.22 | | |
| Graft, no waist | 0.00 → 0.00 | 0.00 → 0.00 | 0.00 → 0.00 | 1168 → 1199 |
| Graft, waist 25 % | 1.53 → 1.61 | 1.57 → 1.21 | 0.46 → 0.47 | 5205 → 5245 |
| Graft, no dilation | 1.48 → 1.48 | 1.52 → 0.94 | 0.45 → 0.46 | 4387 → 4501 |
| Graft, gather over 1 mm | 0.10 → 0.10 | 0.85 → 0.00 | 0.44 → 0.09 | 2599 → 2669 |

- **Peak shear rates are reproduced** within 3 %.
- **Backflow lengths are reproduced** except in the two largest cases (direct 1 → 2 and the
  1 → 3 graft), which are 19 to 22 % longer, and the 2.5 mm graft, which is 10 % longer (0.54
  instead of 0.49 mm with the Studies 1 to 4 measure; 0.49 with the total reversed length). This is the sampling instant, not the solver:
  Study 5 writes exactly at peak flow, Studies 1 to 4 wrote about 10 ms before it, and a
  large backflow zone is still growing fast at that time (sudden step 1 → 2: 1.00 mm 21 ms
  before the peak, 1.88 mm at the peak, 2.12 mm 21 ms after it, all with the Study 1
  function; the last reattachment point at the peak is 1.85 mm; Study 1 published 1.64 mm).
  Backflow lengths of Study 5 and of Studies 1 to 4 are therefore not directly comparable;
  comparisons inside each study are.
- **The published OSI lengths of the sutured cases are too long wherever the disturbance is
  small or moderate.** The clearest case is the suture line alone (1 → 1 mm): 0.38 mm
  published, none in the rerun. The original runs have the wall-shear spikes found in Phase
  0, which disturb the time averages; the reruns have none. In the strongly disturbed direct
  1 → 2 case the OSI length is unchanged (1.34 and 1.35 mm).
- **The conclusions of Study 3 stand, and some become clearer:** the graft still cuts the
  backflow (1.75 → 0.49 mm), the waist still decides the outcome (none without waist, 1.61 mm
  at 25 %), the length rule still holds (backflow 0.54 mm at 2.5 mm, which is 10 % above the
  0.49 mm of the 3.5 to 10 mm grafts; OSI length 0.22 to 0.26 mm in all of them). Two statements change: the suture line alone does not
  create oscillating shear, and a longer gather removes the OSI zone instead of doubling it.

A correction note for the OSI lengths in Study 3 and in the README is due (decision D8); the
README carries a one-line pointer to this section until then. The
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
| 24.4 | Studies 1 to 4 (time step set by `maxDeltaT`) | 1.040 | 0.40 | 0.07 |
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
  one cell at low Re and, for the backflow at peak, within 3 % with the Studies 1 to 4 setting
  at Re_peak 44 (at Re_peak 24.4 the old run's time step was still set by `maxDeltaT`, so
  it is not an independent reference).**
  It does not need the viscous time-step limit.
- Directly at 0.1 mm (`q9_step01_nomp_out3`, ν·Δt/Δ² = 113): stable, backflow 0.257 D1
  (steady benchmark about 0.26 D1 on a fine mesh, 0.25 on this mesh), OSI length 0.025 D1,
  0.69 CPU hours. The Studies 1 to 4 setting with the viscous limit would need about
  390 000 steps (more than 11 hours) and four times that to be converged.

Consequences:

- Series B non-sutured cases (step, graft, taper) use the new setting at every diameter.
- All Series A cases use it too. The 16 cases below Re_peak 10 were rerun first. The 20 cases
  at Re_peak 13, 24.4 and 44 at first kept the Studies 1 to 4 setting; the review showed that
  at Re_peak 13 and 24.4 their time step was still set by `maxDeltaT` (0.93 ms) and not by
  the Courant number, so they were rerun as well (12 December). The rerun changed the
  backflow at peak by up to 8 % (step 1 → 2 at Re_peak 13: 0.607 → 0.561) and the OSI > 0.1
  length by up to 0.12 D1 (grafts at Re_peak 13: 0.16 → 0.10; at Re_peak 24.4: 0.08 → 0.19,
  the old value on a coarser axial mesh). At Re_peak 44 the backflow at peak moved by at most
  3 %; the OSI > 0.1 length moved by 15 to 23 % (step 1 → 1.41: 0.160 → 0.123; long graft:
  0.320 → 0.271), on a mesh that changed as well.
- Studies 1 to 4 themselves ran at Re_peak 44 and above and are not affected by this
  time-step problem.
- **Traceability.** Runs are overwritten when a case of the same name is rerun. The rows
  "Studies 1 to 4, ν·Δt/Δ² = 3.5" at Re_peak 0.42 and 3 in the table above come from the first
  Series A runs and are no longer in `metrics.csv`. The values of all Series A cases before
  the review rerun are kept in `results/metrics_before_review.csv`.

## Step 10 (review): controls of the production setting

Added on 12 December 2026 after five AI models reviewed the results (groups `rev`, `rev2`).

**Whole heartbeat in a straight 0.1 mm tube.** Step 5 used the Studies 1 to 4 setting. The
same tube with the two production settings, wall shear against the Poiseuille value of the
instantaneous flow at the 41 stored moments of the last heartbeat:

| Case | Setting | Ratio at peak | Smallest / largest ratio in the heartbeat |
|---|---|---|---|
| `q5_tube01_perf` | Studies 1 to 4, viscous limit | 1.000 | 1.000 / 1.000 |
| `r_tube01_prod` | production, 3 outer correctors | 1.000 | 0.989 / 1.017 |
| `r_tube01_prod_sut` | sutured setting, 2 outer correctors | 1.002 | 0.981 / 1.030 |

(Here the ratio uses the flow measured at the inlet at the same moment; step 5 uses the
nominal peak flow, which gives 0.9986.) The production settings are exact at the peak and off by up to 2 % (3 %) where the flow
changes fastest (t/T = 0.15, on the rising flank). No fake backflow, OSI zero.

**More outer correctors on the working mesh.**

| Case | Outer correctors | Backflow at peak | Largest in the heartbeat | OSI length at 0.08 / 0.1 / 0.12 |
|---|---|---|---|---|
| 0.1 mm step | 3 (production) / 5 | 0.257 / 0.258 | 0.288 / 0.273 | 0.025, 0.025, 0 / 0, 0, 0 |
| 0.5 mm step | 3 (production) / 5 | 0.415 / 0.419 | 0.444 / 0.431 | 0.125, 0.100, 0.075 / 0.075, 0.075, 0.075 |
| 0.8 mm sutured direct | 2 (production) / 3 | 0.401 / 0.413 | 0.494 / 0.475 | 0.151, 0.075, 0 / 0.151, 0.057, 0 |

The backflow at peak is converged in the outer correctors (1 to 3 %). The OSI length is one
cell shorter with more outer correctors, and the largest backflow in the heartbeat 3 to 5 %
smaller. OSI lengths of Study 5 are therefore an upper estimate by about one cell.

**Production setting on the fine step mesh.** With cells halved, first with the production
setting unchanged (T/4000, 3 outer correctors), then with a four times smaller time step or
8 outer correctors:

| Re_peak | Case | Backflow at peak | Largest in the heartbeat | OSI > 0.1 length | Donor wall shear / Poiseuille |
|---|---|---|---|---|---|
| 0.42 | working mesh, production (`a_step2_re0.42`) | 0.243 | 0.341 | 0.075 | 1.005 |
| 0.42 | fine mesh, converged time step (`q9_step2_re0.42_fine_dt4`) | 0.255 | 0.328 | 0.056 | 1.007 |
| 0.42 | fine mesh, production (`r_step2_re0.42_fine_prod`) | 0.214 | 0.478 | 0.169 | 1.012 |
| 0.42 | fine mesh, production with T/16000 (`r_step2_re0.42_fine_prod_dt4`) | 0.250 | 0.348 | 0.081 | 1.007 |
| 0.42 | fine mesh, production with 8 outer correctors (`r_step2_re0.42_fine_prod_out8`) | 0.247 | 0.360 | 0.081 | 1.007 |
| 3 | working mesh, production (`a_step2_re3`) | 0.288 | 0.388 | 0.100 | 1.005 |
| 3 | fine mesh, Studies 1 to 4 setting (`q6_step_re3_fine`) | 0.320 | 0.351 | 0.081 | 1.004 |
| 3 | fine mesh, production (`r_step2_re3_fine_prod`) | 0.246 | 0.545 | 0.206 | 1.012 |
| 3 | fine mesh, production with T/16000 (`r_step2_re3_fine_prod_dt4`) | 0.297 | 0.395 | 0.094 | 1.007 |

With T/4000 and 3 outer correctors the fine mesh is not converged in the time step: the
backflow at peak is 15 to 23 % short and the OSI zone two to three times too long. The same
pattern shows on the fine sutured mesh with T/4000 (step 6). A four times smaller time step
or 8 outer correctors remove most of it. Against the converged reference at Re_peak 0.42
(`q9_step2_re0.42_fine_dt4`):

| | Reference | T/16000 | 8 outer correctors |
|---|---|---|---|
| Backflow at peak | 0.255 | 0.250 (−2 %) | 0.247 (−3 %) |
| Largest backflow in the heartbeat | 0.328 | 0.348 (+6 %) | 0.360 (+10 %) |
| OSI > 0.1 length | 0.056 | 0.081 (two fine cells) | 0.081 (two fine cells) |

So the backflow at peak is recovered; the two measures within the heartbeat keep the same
small offset that the production setting has on the working mesh against its converged
value (Re_peak 0.42: −1.7 %, +5.4 %, one cell). At Re_peak 3 there is no run with 8 outer
correctors, and the fine-mesh run with the Studies 1 to 4 setting (`q6_step_re3_fine`,
0.320) lies 7 % above the production run with T/16000 (0.297). That older run has the time
step at which the same setting is 6 % high at Re_peak 0.42, so it is probably not converged
itself, but this was not shown by a run. A mesh with more cells per diameter needs more
time steps per heartbeat or more outer correctors; the T/4000 setting belongs to the
working mesh. (The Series B cases keep the same number of cells per diameter at every
vessel size, so this does not concern them.)

Mesh convergence of the step with the production setting on both meshes (working mesh
T/4000, fine mesh T/16000):

| Re_peak | Backflow at peak, working → fine | Largest in the heartbeat | OSI > 0.1 length |
|---|---|---|---|
| 0.42 | 0.243 → 0.250 (+3 %) | 0.341 → 0.348 (+2 %) | 0.075 → 0.081 (within one cell) |
| 3 | 0.288 → 0.297 (+3 %) | 0.388 → 0.395 (+2 %) | 0.100 → 0.094 (within one cell) |

This is inside the tolerance for these two step cases. Re_peak 13 and 24.4 were not repeated
with the production setting on the fine mesh, so there is no converged fine-mesh reference
for it there; the uncertainty of about 10 % for the backflow at peak of steps is kept.

## Step 11 (review, round 2): whole heartbeat in the production cases

Added on 13 December 2026. Step 10 checked the whole heartbeat in a straight tube. A reviewer
(Claude Fable 5.2) applied the same check to the production cases themselves, and it was
reproduced: the wall shear in the donor (x = 1.5 to 3.5 D1) against the Poiseuille value of
the flow through the inlet at the same instant, smallest to largest of the 41 write instants.
`analyze_study5.py` now writes it for every case (`donor_ratio_min`, `donor_ratio_max`); the
table for all Series B cases is in [results/scale.md](results/scale.md).

| Case | Setting | Smallest to largest ratio | Physical expectation |
|---|---|---|---|
| `r_tube01_prod` (0.1 mm tube) | 3 outer correctors | 0.989 to 1.017 | 1 |
| `b_d0.1_step` | 3 outer correctors | 0.991 to 1.015 | 1 |
| `b_d0.1_taper` | 3 outer correctors | 0.962 to 1.063 | 1 |
| `b_d0.1_sut` | 2 outer correctors, T/4000 | 0.965 to 1.076 | 1 |
| `q4_sut01_t16000` (same case) | 2 outer correctors, T/16000 | 0.985 to 1.027 | 1 |
| `b_d0.7_sut` | 2 outer correctors, T/4000 | 0.943 to 1.092 | about 0.98 to 1.03 |
| `r_d0.7_sut_fine` | fine mesh, T/16000 | 0.923 to 1.122 | about 0.98 to 1.03 |
| `b_d0.8_sut` | 2 outer correctors | 0.939 to 1.096 | about 0.97 to 1.04 |
| `r_d0.8_sut_out3` | 3 outer correctors | 0.957 to 1.068 | about 0.97 to 1.04 |
| `b_d1_step` | 3 outer correctors | 0.957 to 1.068 | 0.957 to 1.067 |
| `q9_step2_re0.42_dt16` (1 mm step, converged) | Studies 1 to 4, Δt/16 | 0.957 to 1.067 | reference |

At 0.1 mm the flow is quasi-steady and the exact ratio is 1; at 1 mm the converged run gives
0.957 to 1.067, which is the real lag of the wall shear behind the flow (Womersley number
0.75). The expectation in between is the reviewer's estimate (scaled with D1²), not a run.

- **At peak flow the ratio is 1.00 to 1.02 in every case.** Quantities at peak flow are
  not affected.
- **Step cases are good** (numerical excess at most 1.5 points, none at 1 mm).
- **Sutured and tapered cases are 3 to 8 points off away from the peak.** The error has the
  sign of a lag: too high on the rising flank, too low after the peak. T/16000 or a third
  outer corrector reduce it by about half. The statement of step 4 ("T/4000 is enough")
  holds for the peak values and for the OSI length of a strongly disturbed case, not for
  the wall shear within the heartbeat.
- **What this can change:** the largest backflow in the heartbeat and the number of write
  instants with backflow of the sutured cases, an OSI zone at its threshold (0.8 mm: the
  zone exists only because the largest OSI is 0.108), and the twin comparison (the small
  vessel's sutured run carries a numerical lag about as large as the physical one at 1 mm).
  The one measured case is 0.8 mm with 2 → 3 outer correctors: OSI > 0.1 length 0.075 →
  0.057 D1, largest backflow 4 % shorter, backflow at peak 3 % longer, class unchanged.
- **What it does not change:** the tapered cases (no backflow, no OSI zone at any diameter).
- **Control (group `rev3`, 13 December 2026):** the sutured direct joints at 0.6, 0.7, 0.8
  and 0.9 mm, the 0.5 mm joint with the high-pulsatility pulse and the two 1 mm twins on
  the working mesh with T/16000. Each cell: T/16000 / production T/4000.

  | Case | Backflow at peak [D1] | Largest in the heartbeat [D1] | Write instants with backflow | OSI > 0.1 [D1] | Donor ratio, min to max | Class |
  |---|---|---|---|---|---|---|
  | 0.6 mm | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.975 to 1.042 / 0.946 to 1.089 | no graft needed / same |
  | 0.7 mm | 0.170 / 0.142 | 0.226 / 0.266 | 2 / 3 | 0 / 0 | 0.972 to 1.048 / 0.943 to 1.092 | borderline / same |
  | 0.8 mm | 0.413 / 0.401 | 0.467 / 0.494 | 3 / 4 | 0 / 0.075 | 0.967 to 1.056 / 0.939 to 1.096 | borderline / same |
  | 0.9 mm | 0.622 / 0.608 | 0.718 / 0.751 | 4 / 5 | 0.298 / 0.314 | 0.961 to 1.065 / 0.932 to 1.103 | useful / same |
  | 0.5 mm, high-pulsatility | 0.229 / 0.229 | 0.229 / 0.229 | 2 / 2 | 0 / 0 | 0.933 to 1.079 / 0.796 to 1.236 | borderline / same |
  | 1 mm twin of 0.6 mm | 0 / 0 | 0 / 0.141 | 0 / 1 | 0 / 0 | 0.954 to 1.075 / 0.910 to 1.140 | no graft needed / borderline |
  | 1 mm twin of 0.7 mm | 0.056 / 0 | 0.307 / 0.412 | 3 / 3 | 0 / 0 | 0.954 to 1.075 / 0.910 to 1.141 | borderline / same |

  - **No Series B class changes.** The peak shear rate and the pressure drop change by
    less than 0.3 % (1 mm twins: 2 %).
  - **The 1 mm twin at Re_peak 9.9 loses its backflow,** so its "borderline" was an effect
    of the time step and it now agrees with the 0.6 mm case. At Re_peak 13 the twin and
    the 0.7 mm case stay borderline with different timing.
  - **The production values within the heartbeat are not converged in the time step:**
    the largest backflow falls by 4 to 15 % (twin at Re_peak 13: 25 %), the write instants
    with backflow by one, and the OSI zone of 0.8 mm (largest OSI 0.108) disappears. The
    backflow at peak of 0.7 mm grows by 20 % (0.028 D1, about one cell), more than the
    15 % stated for sutured walls.
  - **T/16000 is not the converged limit either:** the donor ratio is still 3 to 7 % off
    (the twin's 0.954 to 1.075 is close to the real lag at 1 mm, 0.957 to 1.067 in the
    step case). A T/64000 run or more outer correctors was not done.

## Planned in Phase 0b but not done or not reported

- **End-to-end scale test** (a 0.5 mm case derived from a 1 mm case at the same Re_peak must
  reproduce the dimensionless metrics): not run as a separate case. The twin pairs of the
  results (same Re_peak at 1 mm and at 0.1 to 0.7 mm) cover it only up to the Womersley
  number, which differs.
- **Successive heartbeats compared before cycle averages are used:** not reported. All runs
  have three heartbeats; instantaneous values come from the third, cycle averages (OSI,
  time-averaged shear, recovery) from the second and third.
- **"Inflow not developed" flag for short grafts** of the benchmark step: not implemented.
- **Steady solutions, converged:** the step runs are; the sutured ones are not (step 4).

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
fine sutured meshes with T/16000 took 11 to 14 hours each. The 218 cases of the first round
ran in about 31 hours of wall time on 10 cores, including a 49 minute pause when the laptop
went to sleep; the review added 23 cases and reran 20 (about 8 hours), the second round
seven more (3.5 hours, about 23 CPU hours).
