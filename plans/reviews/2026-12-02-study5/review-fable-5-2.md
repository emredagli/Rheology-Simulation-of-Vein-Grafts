# Review: study5-plan-phase0 (Claude Fable 5.2)

## Round 1: Review

**How this review was done.** I read the five files in full, plus `scripts/make_cases.py`, the case template, `scripts/verify_length_rule.py`, `results/length_rule.md` and parts of `scripts/analyze.py`. I recomputed the plan's tables by hand, and I re-analysed the existing solver output in `run/study5_phase0/` and `run/` with small read-only Python scripts (kept outside the repository). I did not run OpenFOAM or Docker. All 43 DOIs were looked up on Crossref, eight abstracts were read on PubMed, and the Oliveira 1998 paper was read in the authors' own PDF copy.

**Assumptions I made.**
- "Do not start other sessions" also excludes sub-agents, so the literature checks are direct Crossref and PubMed queries only.
- The nine diameters of Series B are a fixed decision. Where I suggest fewer cases, every diameter still gets its curve.
- "Reference" in the 1 mm check means the run `reg_step1_direct_D2-2.0mm_co025` (momentum predictor on, Courant 0.25), as in the findings.

### 1. Summary

1. **`momentumPredictor no` is stable, but its accuracy is overstated (R1-1, R1-2).** Every accuracy number in the findings is taken at peak flow, the one moment where this setting's error is near zero. The error is a time lag that is proportional to the time step and to how fast the flow changes. Over the heartbeat it is 5.4 % (Courant 1) and 1.5 % (Courant 0.25) in the straight 0.1 mm tube, not 0.8 % and 0.1 %. At 1 mm, Courant 0.25 does not reduce the error in the slow part of the heartbeat at all, because there `maxDeltaT` sets the time step. Question Q9 should not be decided on the present evidence.
2. **The inlet-pressure column of the 1 mm check is wrong because of a bug (R1-3).** The differences are divided by a 13.4 kPa start-up spike of the first time step. Over heartbeats 2 and 3 the real differences are 32 % to 72 % of the reference maximum, not 0.4 % to 0.9 %. The "reference" run is itself not converged, so the table cannot rank the settings (R1-4).
3. **The mesh cannot resolve what Study 5 wants to measure at low Re (R1-5).** The creeping-flow corner vortex is 0.53 step heights long at a diameter ratio of 2 (checked in Oliveira 1998, Table 3). That is 3 axial cells of the current step mesh, and 1.5 cells for the 1 → 1.41 step. Phase 0 has no mesh-convergence test.
4. **Two low-Re expectations in the plan need correcting (R1-6, R1-7, R1-8).** The 0.45 to 0.6 floor is a reattachment length, not the "recovery length" the length rule is fitted to; the real floor scales with the downstream diameter. The argument for D3 = √(D1·D2) does not hold in creeping flow. The OSI metric becomes identically zero. The likely outcome is that below Re_peak of about 5 every graft a surgeon can sew is already long enough.
5. **The design can be simpler and cleaner (R1-9, R1-10, R1-11, R1-12).** Series A as written is not a one-variable sweep (two waveforms), it repeats Series B at five Reynolds numbers, and it can be run at D1 = 1 mm with the existing generator. In the Q(t) model the two anchors of M(D) sit at the wrong diameters, and the cited sources point to more flow at 0.1 mm than the base case, so the sensitivity case should be n = 2.5, not n = 3.

### 2. Items

#### R1-1: Accuracy of `momentumPredictor no` is judged only at peak flow, where its error is smallest

- **Severity:** critical
- **Where:** `PHASE0_FINDINGS.md` "Short answer" point 3, tables "Straight 0.1 mm tube" and "Sutured"; plan section 3 "Phase 0 result" (lines 142 to 150), Q9.
- **Problem:** The findings quote "within 0.1 % of Poiseuille" and "0.2 % difference between Courant 1 and 0.25". Both are values at t = 0.157 s (peak flow, dQ/dt ≈ 0). Away from the peak the error is several times larger and has a clear structure: positive while the flow accelerates, negative while it decelerates, and proportional to the time step. This is a numerical lag (an artificial inertia), first order in Δt.

  | Straight 0.1 mm tube, wall shear error vs Poiseuille | t = 0.10 s | 0.13 s | 0.157 s (peak) | 0.21 s | max after 50 ms |
  |---|---|---|---|---|---|
  | tube_visc (predictor on, viscous limit) | −0.02 % | −0.03 % | −0.02 % | −0.01 % | 0.05 % |
  | tube_nomp (Courant 1) | +2.7 % | +5.4 % | +0.8 % | −3.2 % | 5.4 % |
  | tube_nomp_fine (Courant 0.25) | +0.75 % | +1.45 % | +0.12 % | −0.77 % | 1.5 % |

  The lag is about 11 to 12 time steps in both runs (7 ms at Courant 1, 1.9 ms at Courant 0.25). In the sutured case the Courant 1 vs 0.25 difference is 0.23 % at the peak but 2.3 % of the maximum wall shear at t = 0.126 s. That is as large as in the tube although the sutured time step is 4.5 times smaller (1.4e-4 s vs 6.2e-4 s).

  Likely mechanism (my inference): with the predictor off, the momentum equation is never solved. Each PISO corrector does one Jacobi sweep of the viscous term, so a time step has only 2 sweeps (4 with 2 outer correctors). The number of steps the profile needs to adjust grows with the square of the radial cell count. This explains why the finer sutured mesh (33 radial cells) gains nothing from its smaller time step. If it is right, refining the mesh at a fixed Courant number makes this error larger, not smaller.

  Consequences:
  - The validation used only the damped base waveform (peak/mean 1.33). The planned sensitivity case with the full carotid pulse (s = 1) changes 4 to 5 times faster and is not validated.
  - The time-averaged metrics (OSI > 0.1 length, RRT) depend on the phases where the flow changes quickly, which is where the error is.
- **Suggestion:**
  1. Report the maximum error over the heartbeat next to the peak value in the findings and in the plan.
  2. Make the acceptance test a whole-cycle one: straight 0.1 mm tube with the most pulsatile waveform that will be used (s = 1), error against the exact solution at every step. The tube runs take about 1 minute each.
  3. Test two cheap ways to shorten the lag before fixing Q9: a `maxDeltaT` tied to the waveform (see R1-2), and `nCorrectors 4` with the predictor off (more sweeps per step). The second was not among the six remedies; `tube_r_ncorr4` had the predictor on.
  4. Repeat the Courant 1 vs 0.25 comparison on a radially refined mesh once, to confirm or refute the mechanism.
- **Evidence:** recomputed from `run/study5_phase0/tube_*/postProcessing/{wssWall,flowIn}` and the ascii `wallShearStress` fields of `sut_nomp` and `sut_nomp_fine` at all 19 write times. `RESULTS_DATA.md` already shows the 5.44 % and 1.52 % in the column "Max error over the run". `log.solver` of `sut_nomp` contains only pressure solves, no `Solving for Ux`.
- **Confidence:** high for the numbers, medium for the mechanism and its mesh dependence.

#### R1-2: At 1 mm, "Courant 0.25" does not control the error in the slow part of the heartbeat

- **Severity:** critical
- **Where:** `PHASE0_FINDINGS.md` "1 mm check" and "Recommendation"; plan lines 147 to 150 and Q9 (first option, suggested).
- **Problem:** In diastole and at the dicrotic notch the Courant limit allows more than 1 ms, so `maxDeltaT 1e-3` sets the time step in all four runs. There the two predictor-off runs are identical to each other and far from both predictor-on runs:

  | Phase in beat 2 | Reference (on, Co 0.25) | Studies 1 to 4 (on, Co 1) | off, Co 1 | off, Co 0.25 |
  |---|---|---|---|---|
  | 0.367 s (notch), most negative wall shear [Pa] | −0.189 | −0.192 | −0.063 | −0.063 |
  | 0.392 s, most negative wall shear [Pa] | −0.285 | −0.285 | −0.410 | −0.411 |
  | 0.245 s, largest reversed wall shear [Pa] | 0.068 | 0.032 | 0.233 | 0.093 |
  | 0.294 s, largest reversed wall shear [Pa] | 0.017 | 0.009 | 0.115 | 0.032 |

  So with the suggested setting the forward wall shear at the notch is off by 66 %, and the reversed wall shear in the deceleration phase is 37 % to 110 % above the reference between 0.245 and 0.32 s. The findings table hides this because it divides every difference by the largest value of the whole heartbeat. The notch is where the wall shear changes sign, so OSI and RRT are the metrics most exposed. Phase 0 did not compute any of the four study metrics for the 1 mm runs.

  At 1 mm the suggested setting is also about twice as expensive as the Studies 1 to 4 setting (522 s vs 266 s CPU) and less accurate at the peak (5.4 % vs 0.6 % on the reversed wall shear).
- **Suggestion:**
  1. Before deciding Q9, run `paraview_post.py` and `analyze.py` on the four existing `step1_direct_D2-2.0mm` runs and compare the published metrics (backflow length at peak, OSI > 0.1 length, TAWSS, RRT). No new solver run is needed.
  2. If the predictor stays off at 1 mm, give `maxDeltaT` a value that follows the waveform (for example T/4000) in addition to `maxCo`, and show that halving it no longer changes the metrics.
  3. The argument "one setting keeps the comparison clean" is weak: the same setting has a different error at each diameter (0.2 % at 0.1 mm, 5 % at 1 mm at the peak). What keeps the comparison clean is a stated error tolerance that every case meets. The second option of Q9 (old setting where it is valid) is then acceptable too.
- **Evidence:** recomputed from `postProcessing/wallShearStress/*/wallShearStress.dat` of `run/step1_direct_D2-2.0mm` and the three `reg_step1_*` runs (70 write times in beats 2 and 3). The peak-systole numbers of the findings (0.2 / 0.6, 4.2 / 17, 0.3 / 5.4 %) are reproduced exactly.
- **Confidence:** high.

#### R1-3: Bug: the inlet-pressure difference is normalised by a start-up spike

- **Severity:** important
- **Where:** `analyze_phase0.py` lines 180 to 181 (`dp`); `RESULTS_DATA.md` column "Inlet pressure"; `PHASE0_FINDINGS.md` "1 mm check" table, last column.
- **Problem:** `dp` takes the maximum over all time steps including t = 0, and divides by `max |p|` of the reference. The first time step of every run has an impulsive-start pressure of 13,372 Pa (then −7,137 Pa), while the physical maximum in beats 2 and 3 is 162 Pa. The reported 0.9 %, 0.4 %, 0.4 % and 4.2 % are therefore fractions of 13.4 kPa. Restricted to t > 0.857 s:

  | Run vs reference | Max difference | of reference max (162 Pa) | Peak inlet pressure |
  |---|---|---|---|
  | Studies 1 to 4 setting (Co 1) | 116 Pa | 72 % | 256 Pa |
  | predictor off, Co 1 | 55 Pa | 34 % | 154 Pa |
  | predictor off, Co 0.25 | 52 Pa | 32 % | 139 Pa |
  | (reference itself) | | | 162 Pa |

  For the sutured pair the difference is 338 Pa (original run maximum 306 Pa, new run 138 Pa).

  The cycle-mean pressure, which is what `analyze.py` publishes as pressure drop, is not affected: 20.85, 20.86, 20.42 and 20.65 Pa.
- **Suggestion:** restrict `pa`, `pb` to t > 0.857 s before computing `dp`, and correct the table and the sentence that the setting changes the inlet pressure by 0.4 %.
- **Evidence:** `postProcessing/pInlet/0/surfaceFieldValue.dat` of the four runs; first values 13371.88, −7137.51, 89.77 Pa.
- **Confidence:** high.

#### R1-4: The "reference" of the 1 mm check is not converged, so the table cannot rank the settings

- **Severity:** important
- **Where:** `PHASE0_FINDINGS.md` "1 mm check"; `make_phase0.py` `REGRESSION`.
- **Problem:**
  - In the slow phases the reference uses the same 1 ms step as the run it is compared with (R1-2), so there it is not a finer-time-step reference at all.
  - Predictor on changes strongly between Courant 1 and 0.25: reversed wall shear at phase 0.245 s goes 0.032 → 0.068 Pa, inlet pressure in the upstroke 235 → 149 Pa. Predictor off moves the other way (0.233 → 0.093 Pa, 134 → 120 Pa). The two families appear to converge towards each other, and the reference sits at one end.
  - For the inlet pressure the predictor-off runs are probably the more accurate ones. A hand estimate (Poiseuille drop plus ρ·L·dU/dt) gives about 76 Pa just before the waveform knot at 0.1222 s. The runs give 83 Pa (off, Co 0.25), 95 Pa (off, Co 1), 104 Pa (reference) and 163 Pa (Studies 1 to 4 setting). The same estimate is within 5 % at peak flow for all runs.
  - The sutured regression (`reg_step5_real_D2-2.0mm_nomp`) has no time-step reference at all, and it changes two things at once (predictor off and viscous limit removed).
- **Suggestion:** add one more refinement level to each family for `step1_direct_D2-2.0mm` (predictor on and off, Courant 0.0625 with `maxDeltaT` 2.5e-4 s; about 30 to 40 min CPU each) and quote errors against the extrapolated value. Add `reg_step5_real_D2-2.0mm_nomp_co025` so the sutured case has a reference.
- **Evidence:** same data as R1-2 and R1-3; estimate: donor 5 mm and recipient 20 mm, Q from the inlet table, inertance ρ·(L1 + L2·A1/A2).
- **Confidence:** medium (the direction is clear, the converged values are not known).

#### R1-5: No mesh-convergence test, and the step mesh is too coarse for the low-Re corner vortex

- **Severity:** important
- **Where:** plan section 7 Phase 1 and A12; `make_phase0.py` `MESH_1MM`; `scripts/make_cases.py` `DX_FINE = 0.08`, `DR = 0.03`.
- **Problem:** The mesh was designed for Re_peak 44, where the backflow zone is 1 to 3 mm long. Series A wants the low-Re floor of the backflow length. In creeping flow the vortex behind a 1 → 2 step is 0.53·h = 0.26·D1 long, which is 3.3 axial cells of 0.08·D1. Behind the 1 → 1.41 step it is about 0.6·0.205 = 0.12·D1, or 1.5 cells. The measurement resolution (one cell) is then 30 % to 65 % of the quantity, and the 15 % criterion of section 9 cannot be tested. Phase 0 checked the time step but never the mesh, and it ran no sudden-step case at 0.1 mm at all (only a straight tube and the sutured shape).
- **Suggestion:**
  1. For Series A at Re_peak ≤ 3, refine the axial cells near the step to about h/20 (the sutured meshes already use 0.02·D1).
  2. Validate one steady or peak-flow case per ratio against Oliveira 1998, Table 3 (ratio 2: x_R/h = 0.529 at Re 0.5, 0.549 at Re 1, 0.592 at Re 2, 0.746 at Re 5, 1.07 at Re 10, 1.65 at Re 17.5; Re based on D1 and the mean velocity). This is a free benchmark for the whole Series A range.
  3. Do one refinement (cells halved in both directions) at Re 0.2 and at Re 20, together with a time-step halving (see the mechanism in R1-1).
- **Evidence:** Oliveira, Pinho, Schulte 1998, Table 3, read in https://web.fe.up.pt/~fpinho/pdfs/ijhffb.pdf ; cell sizes from `make_cases.py`.
- **Confidence:** high.

#### R1-6: The low-Re floor in the plan is a reattachment length, but the length rule is fitted to a recovery length

- **Severity:** important
- **Where:** plan section 2, lines 66 to 71 ("recovery = h·(a + b·Re_peak)" with a floor of 0.45 to 0.6 step heights); Phase 1 output.
- **Problem:** The value 0.45 to 0.6·h is correct for the recirculation bubble (verified: 0.603, 0.529, 0.490, 0.481, 0.450 for ratios 1.5 to 4 at Re 0.5). But `verify_length_rule.py` defines recovery as the distance until the time-averaged wall shear stays within 10 % of the downstream Poiseuille value. In creeping flow a disturbance in a tube decays over a fraction of the downstream radius, not of the step height. My estimate is 0.5 to 0.8·R_down, which is about 1 to 1.6·h for 1 → 2 and 1.7 to 2.7·h for 1 → 1.41. So the floor `a` is not one constant in units of h, and it is 2 to 5 times the quoted value. Table 3 of Oliveira also shows that x_R/h is not a straight line in Re between 0.5 and 10 (slope 0.05 per unit Re at Re 2 to 5, 0.086 above 25).

  Also easy to misread: L_min = 0.14·Re_peak·(D3 − D1) is twice the recovery length (D3 − D1 = 2h, fit constant 0.143 per h). The plan never says so.
- **Suggestion:** do not fix the fit form in advance. Fit the Series A data with both `h·(a + b·Re)` and a form with a diameter-scaled floor (for example `a·D_down + b·Re·h`); the two step ratios of Series A are enough to tell them apart. State once that L_min = 2 × recovery length.
- **Evidence:** `scripts/verify_length_rule.py` docstring and `recovery_points`; `results/length_rule.md`; Oliveira 1998 Table 3; decay estimate from the slowest Stokes mode in a pipe (decay rate about 4.5/R), not verified against a source.
- **Confidence:** medium.

#### R1-7: The argument for D3 = √(D1·D2) does not hold in creeping flow, and the test for it is too thin

- **Severity:** important
- **Where:** plan section 2, lines 74 to 76; Phase 1 ("graft diameter sweep D3 = 1.3, 1.55 at Re 1 only").
- **Problem:** "The corner vortex scales with the step height, so the equal split should still minimise the total disturbance." If the disturbance per step is a·h, the total is a·(h1 + h2) = a·(D2 − D1)/2 for every D3. There is no optimum, only a weak one through the dependence of `a` on the ratio. The geometric mean is the optimum in the inertial regime, where each step contributes about Re_local·h and Re at the second step falls as D1/D3. So the expected result at low Re is "D3 hardly matters", which a sweep of two extra values at one Reynolds number, with no stated metric, cannot distinguish from "√(D1·D2) is optimal".
- **Suggestion:** state the metric the optimum is judged by (see R1-8) and the expected flat optimum. Run the D3 pair at Re 10 as well, or instead of Re 1: that is where the optimum should start to appear, and it is the range of the 0.6 to 0.9 mm vessels.
- **Evidence:** minimising (D3 − D1) + (D2 − D3)·D1/D3 gives D3 = √(D1·D2); minimising (D3 − D1) + (D2 − D3) gives nothing.
- **Confidence:** medium to high.

#### R1-8: The metrics and the 15 % criterion degenerate at low Re

- **Severity:** important
- **Where:** plan section 9, A20, A22.
- **Problem:**
  - In quasi-steady creeping flow with an inflow that never reverses (A6), the flow pattern is the same at every moment. The wall shear at each point keeps its sign, so OSI is 0 everywhere, the "OSI > 0.1 length" is 0 for every geometry, and RRT is just 1/TAWSS. Below about 0.2 mm two of the four metrics say nothing. The first Phase 0 result (no backflow in the sutured 0.1 mm case) shows the third one can be zero too.
  - "Within 15 % of the 1 mm prediction" has no absolute part. At 0.1 mm the lengths are a few hundredths of a millimetre, the size of one cell.
  - "15 % is about the scatter of the Study 1 fit": `results/length_rule.md` states a maximum deviation of 36 %, and 4 of 24 points deviate by more than 15 %.
- **Suggestion:** add one metric that stays meaningful without backflow (for example the wall length with TAWSS below a stated fraction of the Poiseuille value, or the extra pressure loss), and judge "holds" by 15 % or one cell, whichever is larger. Say in section 9 which metric decides "a graft is not needed".
- **Evidence:** linearity of Stokes flow; Womersley 0.075 to 0.15 at 0.1 to 0.2 mm; `results/length_rule.md` line 1 and table.
- **Confidence:** high.

#### R1-9: Series A is not a one-variable sweep as written, and its set-up is not specified

- **Severity:** important
- **Where:** plan section 4 (lines 170 to 174), Phase 1 (lines 286 to 287), A19.
- **Problem:**
  - The five new points use the reduced pulse (M = 1.3, peak/mean 2.05). The "existing 44 and 88" used the full carotid pulse (M = 4.66, peak/mean 4.75). Two things change between Re 20 and Re 44. At 1 mm the recipient has a Womersley number of 1.5, so the waveform does affect the backflow zone and all time-averaged metrics.
  - At Re 88 only `step3_flow2x_direct_D2-1.5mm` and `step3_flow2x_graft_D2-2.0mm_L10mm` exist: no direct 1 → 2 step and no graft length sweep.
  - Under Q9 the 1 mm cases get a new solver setting, so the "existing" points would also differ numerically.
  - The plan does not say how Re is changed (flow at fixed D1, or D1). That decides whether the Womersley number stays fixed.
- **Suggestion:** state that Series A runs at D1 = 1 mm with the flow scaled (the `FLOW_FACTOR` mechanism in `make_cases.py` already does this) and with one waveform. Then either rerun 44 and 88 with M = 1.3, or add one Re 20 case with the full pulse so the waveform effect is known. Two notes for this route:
  - With `maxDeltaT` 1 ms the viscous number stays at 3.7 for any flow, so the sudden-step and taper cases need neither the scaled mesh nor the new solver setting. The stiffness found in Phase 0 comes from the low Womersley number (short viscous time against the heartbeat), not from low Re as such.
  - At Re 0.2 and D1 = 1 mm the pressure scale is about 0.45 Pa (4e-4 m²/s²), so the absolute pressure tolerance of 1e-6 is 0.2 % of it. Here remedy 3 (scaled tolerances) is needed after all.
- **Evidence:** `scripts/make_cases.py` lines 48 to 49 and 211 to 214; `scripts/case_template/0/U` (peak 3.93 / mean 0.8268 = 4.75); `fvSolution` tolerances.
- **Confidence:** high.

#### R1-10: Series A and Series B repeat each other; about 20 cases can go (KISS)

- **Severity:** important
- **Where:** plan sections 4, 7 and 8.
- **Problem:** By the plan's own similarity argument a Series B sudden-step case is a Series A case at another Re_peak, Womersley number and pulse amplitude, and below a Womersley number of about 0.7 the last two hardly matter. The Reynolds numbers nearly coincide:

  | Series B, D1 [mm] | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 anchor |
  |---|---|---|---|---|---|---|---|---|---|---|
  | Re_peak | 0.21 | 0.8 | 1.8 | 3.1 | 4.8 | 6.8 | 9.3 | 12 | 15 | 19 |
  | nearest Series A point | 0.2 | 1 | | 3 | | | 10 | | | 20 |

  So the "direct sudden step" and "graft, L = new L_min" rows of Series B (18 cases plus 2 anchors) mostly re-measure Series A.
- **Suggestion (all nine diameters keep their curve):**
  1. Merge: let the sudden-step part of Series B be the Re sweep. Run direct 1 → 2, direct 1 → 1.41 and the graft at the nine real diameters plus the 1 mm anchor; that gives ten Re points instead of five. Keep "one variable" honest with two twin runs at equal Re_peak but different Womersley number and pulse (for example Re 0.2 at D1 = 1 mm against the 0.1 mm case, and Re 10 at 1 mm against 0.7 mm). The first twin also validates the whole scaled pipeline (generator, inlet, new solver setting, analysis) against the old one.
  2. Drop the three graft lengths at Re_peak ≤ 3. There L_min is below one vessel diameter (R1-6), while the suture zones alone take about 1.9·D1 of graft length (comment in `make_cases.py` line 140). One realistic length (for example 3·D1) is enough.
  3. Run the 7° taper only at 0.9 and 0.5 mm. It removes all backflow at Re 44; lower Re can only be more benign.
  4. The 1 mm anchor with the new waveform (Re 19) and the Series A point Re 20 are the same case; keep one.
  5. Optional: the elastic case at 0.5 mm can be predicted by scaling. Wall-motion flow scales with D³ and the through-flow with D^2.76, so the effect is about 0.85 times the 1 mm one. Q6 "skip it" is defensible.
  6. Say at which diameter the Carreau case runs. It "matters only inside the slow backflow zone", and at 0.1 mm there is none; 0.9 mm is the useful place.
- **Evidence:** Re_peak from the plan's own formulas (Re_mean = 9.26·D^1.76, peak/mean = 1 + 3.75·1.3·√D/4.66).
- **Confidence:** medium to high (the saving depends on how strictly "one representative case from each study at every diameter" is meant).

#### R1-11: M(D) = 1.3·√D places both anchors at the wrong diameter, and digital arteries contradict it

- **Severity:** important
- **Where:** plan section 5, lines 199 to 205 and 219 to 225; A5; Q3.
- **Problem:**
  - "About 1.3 at 1 mm (perforator value)": the perforators in Kehrer 2020 are 1.65 ± 0.45 mm. From its PSV 17.0 cm/s, EDV 5.0 cm/s and RI 0.7, M is about 1.3 at 1.65 mm. The formula gives 1.67 there.
  - "0.41 at 0.1 mm (arteriolar value)": the 0.43 is quoted for 10 to 60 µm arterioles, in anaesthetised mice. The formula gives 0.13 to 0.32 at those diameters. A power law through both anchors at their own diameters has an exponent of about 0.29, not 0.5, and gives M ≈ 1.1 at 1 mm and 0.58 at 0.1 mm.
  - The plan's own digital-artery source points the other way. Billig 2024: peak systolic velocity 21 to 30 cm/s, time-averaged mean velocity 5.7 to 9.7 cm/s (peak/mean about 3 to 5) and 11 to 19 mL/min in arteries of about 1 mm. Osterloh 2026: 2.8 to 3.6 mL/min in uninjured digital arteries. The Studies 1 to 4 inlet (Re_peak 44, peak/mean 4.75) is close to this. So "our current waveform is too pulsatile for small arteries" is true for flap perforators but not for fingers, and fingertip replantation is named in the goal.
  - The Kehrer flow "5 to 6 mL/min" and "peak to mean about 2" are not in the abstract; they follow from PSV, EDV and the diameter. The 0.43 of Santisakultarm is not in its abstract either (not verified).
- **Suggestion:** simplest: drop the √D law. Use one damped pulse (M = 1.3, the measured perforator value) at every diameter as the "perforator" scenario and the full pulse as the "digital artery" scenario, both as first-class results, with steady flow as the lower bracket. Because the results are reported against Re_peak, the M(D) law adds an unsupported formula and little else. Mark the Kehrer numbers as "our estimate from PSV and EDV".
- **Evidence:** https://pubmed.ncbi.nlm.nih.gov/32931078/ (Kehrer), https://pubmed.ncbi.nlm.nih.gov/38412601/ (Billig; the abstract prints the diameters as "7 mm" and "10 mm", presumably 0.7 and 1.0 mm), https://pubmed.ncbi.nlm.nih.gov/41878995/ (Osterloh), https://pubmed.ncbi.nlm.nih.gov/22268102/ (Santisakultarm).
- **Confidence:** high for the anchor positions and the digital-artery numbers, medium for the suggested simplification.

#### R1-12: The sources for the exponent give more flow at 0.1 mm than the base case; the sensitivity case points the wrong way

- **Severity:** important
- **Where:** plan section 5 "Proposed model" (sensitivity n = 3), section 11 (bracket n = 2.5 to 3), Q2, section 9 deliverable.
- **Problem:** The exponent 2.76 is verified (Riva 1985: 2.76 ± 0.16, arteries 39 to 134 µm), and so is 3.01 (Mayrovitz 1983, rat cremaster, 6 to 108 µm). But an exponent measured inside one vascular bed is used here to extrapolate across beds from a 1 mm anchor, and the same sources give higher absolute flows at 0.1 mm than the model's 2.5 µL/min:
  - Mayrovitz: Q = 417·D³ with D in cm gives about 25 µL/min at 100 µm; his theoretical range k = 92 to 132 gives 5.5 to 8 µL/min (assuming Q in cm³/s; the unit is not in the abstract, not verified in the paper).
  - Riva: 33 µL/min total retinal arterial flow, carried by a handful of arteries of at most 134 µm, so several µL/min at 100 µm (per-vessel value not verified).
  - The plan itself quotes 1 to 5 Pa wall shear in arterioles; the model gives 1.49 Pa at 0.1 mm.

  The real flow at 0.1 mm is therefore more likely 2 to 10 times above the base case than below it. The only named sensitivity case, n = 3, goes down (1.4 µL/min). Section 5 says "sensitivity n = 3", section 11 says "bracketed with n = 2.5 to 3".
- **Suggestion:** make n = 2.5 (4.6 µL/min at 0.1 mm, Re_peak about 0.4) the sensitivity case; it is also the conservative direction for the graft rule. Give the final table against Re_peak with a D1 range per row, or with both n values, not as one number per diameter.
- **Evidence:** https://pubmed.ncbi.nlm.nih.gov/4019103/ , https://pubmed.ncbi.nlm.nih.gov/6660303/ .
- **Confidence:** medium (direction high, factors rough).

#### R1-13: "Oscillates above ν·Δt/Δr² of about 5" is not a measured threshold

- **Severity:** minor
- **Where:** `PHASE0_FINDINGS.md` "Short answer" point 1; plan lines 130 to 136, A17, Q9 context ("oscillates below about 0.5 mm").
- **Problem:** In `tube_piso_co` the time step grows freely to a viscous number of 39 before the Courant number jumps (step 13 of the log). After that the adaptive time step hovers at 4 to 8 (mean 6.2) because the fake velocities hold the Courant number at 1. "About 5" is the level of this limit cycle, not the onset. The data only bound the onset between 3.7 (stable, `tube_visc`) and about 30. The sutured mesh oscillates at 3.5 or less, both at 0.1 mm (`sut_visc`) and at 1 mm (the Study 3 spikes), so the threshold depends on the mesh. "Below about 0.5 mm" in Q9 was not tested; only 0.1 mm and 1 mm were run.
- **Suggestion:** reword to "stable at 3.7 on the straight mesh, unstable well before 40; the sutured mesh is unstable already at 3.5". No further runs are needed if the predictor stays off. If the second option of Q9 is chosen, one 0.5 mm run is needed to support the boundary.
- **Evidence:** `run/study5_phase0/tube_piso_co/log.solver`, first 60 steps; `sut_visc` log (Courant 0.88 at Δt = 1.58e-6 s).
- **Confidence:** high.

#### R1-14: The Study 3 side finding is confirmed, and it is larger than described

- **Severity:** important
- **Where:** `PHASE0_FINDINGS.md` "1 mm sutured case"; plan lines 153 to 157.
- **Problem:** I reproduce the peak values (−9.44 vs −9.38 Pa, 0.37 vs 0.39 Pa). In the original `step5_real_D2-2.0mm` run the wall-shear extremes are spiky at about 30 of the 35 write times per heartbeat, not only in diastole: the maximum is 2.5 to 28 Pa where the new run has −0.06 to +0.24 Pa, the minimum reaches −24.5 Pa, the upstroke is affected (−8.6 vs −2.8 Pa at phase 0.098 s), and beats 2 and 3 differ. Only the five writes from 0.147 to 0.245 s are clean. The inlet pressure is affected too (maximum 306 vs 138 Pa). The time averages of Study 3 include every time step, so TAWSS, OSI and RRT near the suture line are in doubt until checked. The backflow length itself was not recomputed in Phase 0 (not verified by me either).
- **Suggestion:** do this check before Series B, not after: Series B compares its sutured cases with Study 3. It needs the sutured Study 3 and 4 cases rerun (about 45 min CPU each) and `analyze.py`. If the numbers move, Study 3 needs a short correction note; that touches the decision "Studies 1 to 4 stay unchanged", which is for the authors. Include a Courant 0.25 run of the same case, because the new run has no reference yet (R1-4).
- **Evidence:** `postProcessing/wallShearStress` and `pInlet` of `run/step5_real_D2-2.0mm` and `run/study5_phase0/reg_step5_real_D2-2.0mm_nomp`.
- **Confidence:** high for the spikes, unknown for their effect on the published metrics.

#### R1-15: Phase 0 "done" criteria are not met as written with the recommended setting

- **Severity:** minor
- **Where:** plan section 7, lines 265 to 266 and 274 to 282; A18; section 8.
- **Problem:**
  - "Sutured case under about 1 hour": 1.2 h at Courant 1, but the recommended Courant 0.25 takes 4.2 h. A18 says "Checked".
  - "Tube within 1 % of Poiseuille": true at the peak (0.1 %), not over the heartbeat (1.5 %; 5.4 % at Courant 1).
  - Step 2 ("metrics must match `results/metrics.csv` within 1 %") was done for the mesh only. With the suggested setting it cannot pass: the reversed wall shear at the peak already differs by 5.4 %.
  - Section 8 still lists "about 8" Phase 0 cases and "1 day"; 23 were run.
- **Suggestion:** update the criteria and the status text to what was measured, and state the tolerance the 1 mm regression must now meet and for which metrics.
- **Evidence:** `RESULTS_DATA.md` rows `sut_nomp`, `sut_nomp_fine`, `tube_nomp*`.
- **Confidence:** high.

#### R1-16: `make_phase0.py`: the scaled geometry is not exactly similar (rounding in millimetres)

- **Severity:** minor
- **Where:** `make_phase0.py` line 40; `scripts/make_cases.py` `real()` (lines 125 to 128) and `smooth()` (line 68).
- **Problem:** `real()` rounds the gather length to 0.01 mm. At 1 mm it is 0.67 mm; at 0.1 mm the exact scaled value is 0.0668 mm but the code gives 0.07 mm (+5 %). `smooth()` rounds the taper length the same way (0.41 instead of 0.407 mm at 0.1 mm). The plan's argument relies on "exactly a shrunk 1 mm case" (A12). The regression check only tests scale 1, so it cannot see this.
- **Suggestion:** simplest fix, which also closes the open Phase 0 step 1: build every geometry at D1 = 1 mm as today and set `scale <D1 in mm>;` in `blockMeshDict` (it is `scale 1;` now). Similarity is then exact and no length in `make_cases.py` needs rewriting; only `R0`, `Qmean` and the pulse amplitude in `0/U` (and the knot positions of the elastic case) depend on D1.
- **Evidence:** π/2·0.0425 = 0.0668 → `round(…, 2)` = 0.07; 0.05/tan 7° = 0.407 → 0.41.
- **Confidence:** high.

#### R1-17: `analyze_phase0.py`: fragile parsing and rough extrapolations

- **Severity:** minor
- **Where:** `analyze_phase0.py` `load_wss` (line 105), `log_info` (line 36), `series` (line 26), run-time table (line 129).
- **Problem:**
  - `load_wss` matches only numbers with a decimal point or a signed exponent. A value written as a plain integer (for example `0`) is skipped, which shifts the columns so that `nums[4]` is no longer max_x. It works on the present files (I get the same peak values with a parser that splits on brackets), but it would fail silently.
  - `fatal` is true if the text "nan" occurs anywhere in the log, in any word.
  - `series` uses `[-+0-9.eE]+`, which also matches a lone `e`, `-` or `.` and then raises.
  - "CPU time for 3 beats, extrapolated" scales runs of 1 to 5 ms (start-up from rest, compile overhead included, ten cases sharing ten cores) to 2.571 s. "134 times faster" carries three digits the method does not have; "roughly 100 times" is what the data support. The `sut_nomp` figure itself extrapolates from the 0.3 s that contain the peak, so it is an upper estimate.
  - `tube()` uses the nominal radius; the wedge wall is flat at R·cos 2.5°, a bias of 0.1 % to 0.3 %, the same size as the "0.1 %" being claimed.
- **Suggestion:** parse `wallShearStress.dat` by removing the brackets and splitting on whitespace; test `fatal` with a word-boundary regex; round the speed-up.
- **Evidence:** code reading; own re-parse of the same files.
- **Confidence:** high.

#### R1-18: Several numbers in the findings are not produced by the script, and the reproduce steps are incomplete

- **Severity:** minor
- **Where:** `PHASE0_FINDINGS.md` tables and "How to reproduce"; `RESULTS_DATA.md`.
- **Problem:** Not in `RESULTS_DATA.md` and not computed by `analyze_phase0.py`: the column "At peak systole" of the 1 mm check, all numbers of the Study 3 side finding, the "Max velocity in the field" column of the remedies table (0.56, 0.13, 0.77 m/s and so on; not verified), the time-step column of the sutured table, and the 1,739 steps of the first remedies row. The reproduce block runs 6 of the 23 cases, but the script also needs the `reg_*`, `tube_absmesh`, `tube_piso_co` and `tube_r_*` runs and the original `run/step1_direct_D2-2.0mm` and `run/step5_real_D2-2.0mm`, which are not in git.
- **Suggestion:** add the peak-systole comparison and a per-phase table (as in R1-2) to the script, and list the full set of runs with the note which ones were stopped by hand.
- **Evidence:** comparison of the two files with the script output.
- **Confidence:** high.

#### R1-19: Small contradictions and factual slips

- **Severity:** minor
- **Where and problem:**
  1. Plan section 2 table: Re_peak at 0.1 mm "about 0.1 to 0.2"; section 3 table: 0.44; section 5: 0.21. Three different inflow assumptions without a label (Murray with the damped pulse, Murray with the full pulse, base case).
  2. Section 2: "at 0.5 mm the old formula gives about 0.6·(D3 − D1)"; section 5 table: 0.7 (0.14·4.8 = 0.67).
  3. Section 3: "a simple 1 mm case takes about 5 minutes (9,400 steps)". Measured: 3,134 steps, 266 s. The table column assumes the peak-flow time step for the whole heartbeat.
  4. Section 6: "within about 15 %" and μ = 3.0 mPa·s for the Pries case; A9: "at most about 24 %", and the plan's own factor 0.76 gives 3.5·0.76 = 2.7 mPa·s. (The Pries factors 0.97, 0.93, 0.88, 0.76 are correct; I recomputed them.)
  5. Section 2: "below about 0.5 mm the flow is almost creeping". At Re 5 the bubble is already 40 % longer than in creeping flow (0.746 vs 0.529); "below about 0.3 mm" fits better.
  6. [L1]: PubMed lists PMID 491742 as "Intrinsic contractility of leg lymphatics in man. Preliminary communication", not "Peripheral lymph dynamics". Journal, year and pages match; the 6 to 8 s pulse duration is in the abstract.
  7. Section 10: a 0.5 mm, 5 mm long lymphatic at 1 mL/h needs 1.0 Pa = 0.0075 mmHg, not 0.003 mmHg; 2 to 4 mmHg is then 300 to 500 times, not 1000 times. With the proposed pulse (7 s every 50 s) the peak flow is 14 times the mean, so Re_peak reaches about 9 at 1 mL/h: "Re 0.01 to 1", "linear" and "mirror image" do not hold at the upper end. (Study 6 outline only.)
  8. Twenty listed references are never cited in the text: B5, B8, B12, B14, B16, B17, B20, B21, C1 to C4, R2, R5, L10 to L15.
  9. Q1 has a ticked box while the other questions are open; fine as a record of the decision, but A21 still says "Asked? Q1".
- **Suggestion:** label the inflow assumption in each table, and fix the numbers above.
- **Evidence:** own recalculation; https://pubmed.ncbi.nlm.nih.gov/491742/ ; Poiseuille with μ = 1.1 mPa·s.
- **Confidence:** high.

#### R1-20: Optional run-time saving at 0.1 to 0.3 mm

- **Severity:** minor
- **Where:** `PHASE0_FINDINGS.md` "Recommendation" (3 heartbeats kept); plan section 8.
- **Problem:** The start-up lasts under 10 ms at these sizes and the first beat is already periodic, so two of the three beats of the most expensive cases (4.2 h each) add nothing.
- **Suggestion:** only if machine time becomes a limit: run 1 beat plus a short lead-in for D1 ≤ 0.3 mm and let `analyze.py` take the averaging window from the case. Otherwise leave as is; the saving is real but it adds a code path.
- **Evidence:** R²/ν = 0.8 ms at 0.1 mm, 6.8 ms at 0.3 mm.
- **Confidence:** medium.

### 3. What I agree with

- The diagnosis in outline: the millimetre-fixed mesh (2 radial cells, −10.7 % wall shear, confirmed) and a solver oscillation that the adaptive time step chases. The logs show it clearly.
- `momentumPredictor no` as the direction of the fix: it is stable in every run, and the sutured 0.1 mm case goes from days to hours. What is missing is the error control (R1-1, R1-2), not the idea.
- The dimensionless framing (Re, Womersley, geometry ratios) and separating a controlled sweep from realistic diameters. It makes the main result independent of the weakest input, Q(t).
- The numbers of the Q(t) table: all rows of section 5 recompute correctly (flow, Re, Womersley, wall shear), as do the Pries factors and the Murray check against 1.65 mm.
- The references: all 43 DOIs resolve to the cited papers; Riva (2.76 ± 0.16, 39 to 134 µm), Mayrovitz (3.01), Kehrer (1.65 mm), Shaughness (0.30 mL/min) and the Oliveira floor (0.45 to 0.60 at Re 0.5) are confirmed at the source.
- LVA as a separate Study 6 with a flow-driven inlet, the run order 0.1, 0.5, 0.9 mm first, and stating the M(D) law openly as an own interpolation.
- The honest status notes (regression done for the mesh only, side finding not yet checked, CPU times from a shared machine).

<!-- REVIEW-DONE R1 -->

## Round 1: Responses (koordinatör, Claude Opus 5.5)

- **R1-1: Kabul edildi, uygulandı (D2, D4).** Bulgular dosyasına tüm kalp atımı boyunca hata tablosu eklendi (borudaki zaman gecikmesi Courant 1'de %5.4, Courant 0.25'te %1.5). Faz 0b'ye dalga formunu tam nabızla kontrol, `nCorrectors 4` ve dalga formuna bağlı `maxDeltaT` testleri eklendi. Mekanizma açıklaması (Jacobi taramaları) doğrulanmadı ve plana alınmadı.
- **R1-2: Kabul edildi, uygulandı (D3, D5).** Dört `step1` koşusunun yayınlanan ölçütleri hesaplandı: geri akış 1.64 / 1.56 / 0.92 / 1.40 mm; OSI uzunluğu 1.20 / 1.20 / 2.80 / 1.44 mm; max RRT 275 / 283 / 462 / 534 1/Pa. Predictor kapalı ayar 1 mm için geri çekildi; Q9 artık "Faz 0b'de, bir hata toleransıyla karar".
- **R1-3: Kabul edildi, uygulandı (D1).** Basınç farkı artık yalnızca t > 0.857 s üzerinden hesaplanıyor; dosyadaki tablo düzeltildi (referans maksimumu 162 Pa).
- **R1-4: Kabul edildi, uygulandı (D4).** Courant 0.0625 + `maxDeltaT` 2.5e-4 s seviyesi ve dikişli vaka için referans, Faz 0b'de.
- **R1-5: Kabul edildi, uygulandı (D4).** Ağ yakınsaması, basamak yakınında h/20 hücre boyu ve Oliveira Tablo 3 kıyaslaması Faz 0b'de.
- **R1-6: Kabul edildi, uygulandı (D9).** Bölüm 2'de üç uzunluk ayrıldı, L_min = 2 × toparlanma uzunluğu yazıldı; fit formu önceden sabitlenmiyor, iki form denenecek.
- **R1-7: Kabul edildi, uygulandı (D10).** Sürünme akışında düz optimum beklentisi yazıldı; D3 çifti Re 1 ve Re 10.15'te koşulacak.
- **R1-8: Kabul edildi, uygulandı (D11).** Düşük TAWSS uzunluğu eklendi; kriter "%15 ya da bir hücre"; %15'in gerekçesi RMS %12, maksimum %36 olarak düzeltildi.
- **R1-9: Kabul edildi, uygulandı (D13).** Seri A: D1 = 1 mm, `FLOW_FACTOR` ile debi, tek dalga formu, Re 44 yeni dalga formuyla tekrar; eski 44 ve 88 vakaları yalnızca tarihsel. Basınç toleransı notu Faz 0b adım 6'da.
- **R1-10: Kısmen kabul edildi (D14, D15).** İkiz vakalar eklendi (Re 0.33 ve 10.15). Re ≤ 3'te tek greft uzunluğu, 1 mm referansı ile Re 19 birleştirildi, elastik ve Carreau pilota bağlandı. Kullanıcı kararı: 7° konik geçiş her çapta kalıyor. Seri B'nin basamak vakalarını Seri A ile birleştirme önerisi uygulanmadı (her çapta her Study'den bir vaka kuralı).
- **R1-11: Kabul edildi, uygulandı (D19, D20).** M(D) kaldırıldı; perforatör (peak/mean 2.05) ve dijital arter (4.75) senaryoları ve alt sınır olarak durağan akış. Kehrer değerleri "bizim tahminimiz" olarak işaretlendi.
- **R1-12: Kabul edildi, uygulandı (D21).** Duyarlılık vakası n = 2.5; final tablo Re_peak'e göre, iki n değeri için çap aralığıyla verilecek.
- **R1-13: Kabul edildi, uygulandı (D6).** "3.7'de kararlı, 39'dan çok önce kararsız; dikişli ağ 3.5'te bile kararsız"; 0.5 mm sınırı kaldırıldı.
- **R1-14: Kabul edildi, uygulandı (D8).** Sıçramaların kapsamı düzeltildi. İlk bakış: geri akış 1.43 mm her iki koşuda, OSI uzunluğu %5 içinde; max RRT kıyaslanamadı. Düzgün yeniden kontrol Faz 0b adım 7'de, Seri B'den önce; sayılar değişirse kısa düzeltme notu (kullanıcı kararı).
- **R1-15: Kabul edildi, uygulandı (D7).** Faz 0 durumu ve kriterler ölçülene göre yeniden yazıldı; 23 vaka.
- **R1-16: Kabul edildi, uygulandı (D17).** `scale <D1>` yöntemi Faz 0b adım 1 olarak plana girdi; yuvarlama farkı bulgularda belirtildi.
- **R1-17: Kabul edildi, uygulandı (D23).** Ayrıştırıcı köşeli parantez temizleyip bölerek okuyor, "nan" kelime sınırıyla aranıyor, seriler zaman damgasıyla eşleşiyor; hızlanma "yaklaşık 100 kat" oldu. Wedge yarıçap etkisi koda not olarak eklendi.
- **R1-18: Kabul edildi, uygulandı (D23).** Tepe anı, evre ve 1 mm ölçüt tabloları artık script'ten geliyor; "How to reproduce" tüm koşuları ve elle durdurulanları listeliyor. Kalan tek elle değer: çare tablosundaki hızlar (dosyada belirtildi).
- **R1-19: Kabul edildi, uygulandı (D22, D24-D28).** Re etiketleri, 0.6/0.7, adım sayısı, Pries 2.7 mPa·s, sürünme akışı sınırı 0.3 mm, [L1] başlığı (PubMed'de doğrulandı), LVA sayıları, atıf yapılmayan kaynaklar "Further reading" altına, Q1/Q7/Q8 "Decisions made" bölümüne.
- **R1-20: Reddedildi.** Yeni bir kod yolu ekliyor; makine süresi şimdilik sınır değil.

## Round 2: Review

**What I checked.** I re-read the plan, `PHASE0_FINDINGS.md`, `RESULTS_DATA.md`, `analyze_phase0.py`, the `make_phase0.py` diff and the new `export_wall_1mm.py`. I recomputed the new table of section 5 (all ten rows, both scenarios, and the n = 2.5 values) and the case counts of section 8; they are correct. I reproduced the new "1 mm study metrics" table from the exported wall data in `run/study5_phase0/_wall/` with `scripts/analyze.py` (read-only, nothing written to the repository): all six rows match. I did not run OpenFOAM, Docker or ParaView.

I accept all responses except the four below. That includes R1-10 (the merge was a user decision) and R1-20 (rejected; it was optional). The twin pairs, the two pulse scenarios and Phase 0b are good additions.

### 1. Responses I disagree with

#### R1-2: the withdrawal is right, but "max RRT 534 instead of 283" is not evidence for it

- **Severity:** important
- **Where:** plan lines 151 to 155 and Q9 context ("max RRT almost doubled"); `PHASE0_FINDINGS.md` "Short answer" point 4 and the 1 mm metrics table.
- **Problem:** RRT is 1/|time-averaged wall shear vector|. It is infinite at the point where the mean wall shear changes sign, so "max RRT" only measures how close a cell centre happens to lie to that point. The mean wall shear changes sign 0.731 mm after the step in the reference and 0.770 mm after it in the predictor-off Courant 0.25 run. The nearest cell centre is at 0.760 mm in both: 0.029 mm away in the reference (RRT 284), 0.010 mm away in the other run (RRT 534). A shift of half a cell doubles the number.

  What the predictor-off Courant 0.25 run really changes at 1 mm:

  | Quantity | Reference | Predictor off, Co 0.25 | Difference |
  |---|---|---|---|
  | Backflow length at peak | 1.56 mm | 1.40 mm | −10 % (2 cells) |
  | OSI > 0.1 length | 1.20 mm | 1.44 mm | +20 % (3 cells) |
  | Mean reattachment point (after the step) | 0.731 mm | 0.770 mm | +5 % |
  | Wall length with RRT > 50 1/Pa | 0.56 mm | 0.56 mm | none |

  The withdrawal still stands on the first two rows. But the same artefact drives the Study 3 comparison (256 vs 678 1/Pa), and it will make the Phase 0b mesh test fail by construction: with finer cells max RRT grows without limit.
- **Suggestion:** drop max RRT from the solver comparison and from the Phase 0b tolerance. Use the position of the mean reattachment point, or the wall length above an RRT threshold. Remove "max RRT almost doubled" from Q9.
- **Evidence:** `run/study5_phase0/_wall/*_wall_mean.csv` through `analyze.case_metrics`; RRT of the five cells around the maximum is 69, 174, 284, 89, 54 (reference) and 56, 107, 534, 144, 71 (predictor off).
- **Confidence:** high.

#### R1-8: the new low-TAWSS length fails on the existing 1 mm data (and it was my own example)

- **Severity:** important
- **Where:** plan section 9 (metric and the rule for "a graft is not needed"), A22, Phase 1 ("judged by the low-TAWSS length").
- **Problem:** In round 1 I named "wall length with TAWSS below a fraction of the Poiseuille value" as an example. The plan adopted it with a 50 % threshold. I have now tested it on the published wall exports in `results/data/`, and it does not work:

  | Existing 1 mm case | Backflow at peak [mm] | OSI > 0.1 length [mm] | Low-TAWSS length, 50 % [mm] | Same, 80 % [mm] |
  |---|---|---|---|---|
  | direct 1 → 1.5 | 0.60 | 0.32 | 0.56 | 1.12 |
  | direct 1 → 2 | 1.64 | 1.20 | 0.56 | 2.32 |
  | direct 1 → 3 | 2.20 | 3.60 | 0.48 | 0.88 |
  | graft 1 → 1.41 → 2, L = 5 mm | 0.88 | 0.40 | 1.04 | 1.93 |
  | sutured direct 1 → 2 | 1.43 | 1.34 | 0.40 | 1.86 |
  | sutured graft, L = 5 mm | 0.49 | 0.44 | 0.56 | 1.62 |
  | 7° taper 1 → 2 | 0.00 | 0.00 | 0.00 | 0.16 |

  - It does not grow with the mismatch (0.56, 0.56, 0.48 mm for ratios 1.5, 2, 3).
  - It ranks the graft worse than the direct joint (1.04 vs 0.56 mm; sutured 0.56 vs 0.40 mm). It counts the dead corners, one per suture line, so two lines give twice the length. That is the opposite of the Studies 1 to 4 conclusion.
  - The second half of the rule, "low-TAWSS length below one diameter", is met by every case in the table, including the 1 → 2 mm step for which the studies recommend a graft. The decision then rests only on "no backflow beyond the creeping-flow corner vortex", which has no number. Table 3 of Oliveira shows no break: the bubble grows smoothly from 0.53·h at Re 0.5 to 1.07·h at Re 10.
- **Suggestion:**
  1. Test any candidate metric on the existing 1 mm exports before adopting it (no solver run needed). It should grow with the mismatch and rank direct above graft.
  2. If none passes, do not add one. The recovery length is already defined, is non-zero at every Re, and is what the rule is fitted to; report its largest value per case.
  3. Give the decision rule numbers, for example: "no graft needed when the backflow length of the direct joint is within one cell of the creeping-flow value for that ratio (from the Phase 0b benchmark) and the OSI > 0.1 length is zero". Say which diameter "one diameter" means wherever it is used.
- **Evidence:** own evaluation with `analyze.case_metrics` and the local Poiseuille value 4·μ·Q/(π·R(x)³) on the lateral wall.
- **Confidence:** high for the numbers; medium for the suggested replacement.

#### R1-14: the "first look" understates the difference in the Study 3 case

- **Severity:** important
- **Where:** plan lines 158 to 162; `PHASE0_FINDINGS.md` "Effect on the published Study 3 metrics, first look".
- **Problem:** "Same backflow length and OSI length within 5 %" is true, but the time-averaged field differs much more than that. The suture line is at x = 5.0 mm. In the original run the mean wall shear changes sign five times (5.06, 5.14, 5.18, 5.26 and 6.17 mm); in the rerun twice (5.36 and 5.72 mm). The mean reattachment point is 0.46 mm apart. The wall length with RRT > 50 1/Pa is 0.24 mm against 0.57 mm. The three table metrics agree partly by chance: the OSI > 0.1 zone spans 4.64 to 6.51 mm in the original and 5.13 to 6.51 mm in the rerun, with a different make-up.

  Neither run is a reference (the rerun is predictor off at Courant 1, which at 1 mm moves the mean reattachment by +23 % in the step case), so this does not show Study 3 is wrong. It shows the question is open, which the plan text does not convey.
- **Suggestion:** replace "gives the same backflow length and OSI length within 5 %" by "agrees at peak systole; the time-averaged wall shear near the suture line differs and cannot be judged until Phase 0b step 7".
- **Evidence:** zero crossings of `wallShearStressMean` (x component) in `step5_real_D2-2.0mm_wall_mean.csv` and `reg_step5_real_D2-2.0mm_nomp_wall_mean.csv`.
- **Confidence:** high.

#### R1-5: the benchmark has no value for the 1:1.41 ratio

- **Severity:** minor
- **Where:** plan Phase 0b step 5.
- **Problem:** Table 3 of Oliveira 1998 lists the ratios 1.5, 2.0, 2.6, 3.0 and 4.0, and the paper's range is 1.5 < D2/D1 < 4. There is nothing to compare a 1:1.41 expansion with.
- **Suggestion:** benchmark 1:2 and 1:1.5 (x_R/h = 0.603, 0.615, 0.642, 0.736 at Re 0.5, 1, 2, 5). The 1 → 1.5 geometry already exists (`step1_direct_D2-1.5mm`).
- **Evidence:** https://web.fe.up.pt/~fpinho/pdfs/ijhffb.pdf , Table 3.
- **Confidence:** high.

### 2. New findings

#### R2-1: Q9 is framed by diameter, but the data say the split is by mesh type; the cheapest validated option is missing

- **Severity:** important
- **Where:** plan Q9, Phase 0b, section 3 ("about 30 times more steps"); `PHASE0_FINDINGS.md` "Notes for the next steps".
- **Problem:** Phase 0 holds two facts that the plan does not combine:
  - On the straight (orthogonal) mesh the Studies 1 to 4 setting with the viscous limit is stable at 0.1 mm and by far the most accurate run of Phase 0 (`tube_visc`: 0.05 % over the whole heartbeat).
  - On the sutured mesh the same setting fails at every size tested, including 1 mm.

  The first plan dismissed the viscous limit because of its cost, but that cost only hurts on the sutured mesh (166 h). For the other meshes it is affordable. My estimate from the measured 1 mm run times (steps scale with 1/D1²):

  | Case type | 0.1 mm | 0.2 mm | 0.3 mm | 0.5 mm and above |
  |---|---|---|---|---|
  | sudden step, direct or graft (0.085 s per step) | about 6 CPU-h | 1.6 | 0.7 | 0.25 or less |
  | 7° taper (donor cells half as thick, 0.14 s per step) | about 42 CPU-h | 10 | 5 | 1.7 or less |

  That is about 80 CPU-hours for all non-sutured perforator cases of Series B, against a budget of 6 to 7 days on 10 cores. Without any viscous limit, a waveform cap of T/4000 already keeps ν·Δt/Δr² at or below 3.7 down to about 0.46 mm on the step mesh (0.97 at 0.9 mm, 3.1 at 0.5 mm, 4.9 at 0.4 mm, 78 at 0.1 mm).

  So three of the five Series B case types, and all of Series A, may need no new solver setting at all. The predictor-off setting then has to be qualified only for the sutured mesh, but there at every diameter, 1 mm included. Phase 0b as written has no run that tests either half of this.
- **Suggestion:**
  1. Add to Phase 0b: one sudden step and one 7° taper at 0.1 mm with the Studies 1 to 4 setting and the viscous limit (stability and cost). No step or taper case has been run at 0.1 mm yet.
  2. Reword Q9: "non-sutured cases: Studies 1 to 4 setting with the viscous limit, at every diameter; sutured cases: predictor off, qualified in Phase 0b".
  3. If two settings remain, run one case with both where they meet, so a kink in the curves over D1 can be told from physics.
- **Evidence:** `RESULTS_DATA.md` (`tube_visc` 31,413 steps and 1,354 s for 0.3 s); `run/step1_direct_D2-2.0mm` (3,134 steps, 266 s, 7,242 cells) and `run/step5_direct_D2-2.0mm` (10,617 steps, 1,514 s, `maxDeltaT` 2.43e-4 s).
- **Confidence:** medium (accuracy on the tube is measured; stability on the step and taper meshes at 0.1 mm and the cost figures are estimates).

#### R2-2: Phase 0b has no tolerance value and no absolute reference for the sutured case

- **Severity:** important
- **Where:** plan Phase 0b goal and steps 3, 4 and 7.
- **Problem:**
  - The goal is "one stated tolerance", but no value is given. If it is chosen after the runs, it will be fitted to them.
  - Step 3 checks the sutured 0.1 mm case "at two time steps". Two runs with the same lag only show their difference, not their error. An exact reference exists: at a Womersley number of 0.075 the flow at each moment equals the steady solution at that moment's flow rate.
  - Step 4 halves the cells at a fixed Courant number, so the time step halves too. Mesh error and time-step error cannot be separated, and for the predictor-off setting they may have opposite signs (round 1, R1-1).
  - Step 7 needs "a spike-free setting at a converged time step" for the 1 mm sutured cases, but none is known: predictor on shows spikes at a viscous number of 3.5, and predictor off is not accepted at 1 mm.
  - Step 7 covers 14 cases (12 `step5_real_*`, 2 `step6_real_*`), so "about 20" cases for Phase 0b is low. The two Study 4 cases also combine a moving mesh with the predictor off, which has never been run.
- **Suggestion:**
  1. State the tolerance now (for example 5 % or one cell on the lengths, 5 % on TAWSS) and the metrics it applies to (not max RRT).
  2. Step 3: add steady runs of the sutured 0.1 mm case at the flow rates of three or four moments (for example t = 0.10, 0.13, 0.157 and 0.21 s), converged this time. `sut_steady` took 5 minutes and stopped at its iteration limit.
  3. Step 4: run the refined mesh once more with the coarse-mesh time step.
  4. Step 7: name the candidates (predictor on with a viscous limit of 1 or lower; predictor off at Courant 0.0625 with a small `maxDeltaT`). Start with the three cases that carry the published conclusions (`step5_real_D2-2.0mm`, `step5_real_graft_D2-2.0mm_L5mm`, `step5_real_D2-1.5mm`) and extend only if they move.
- **Evidence:** plan section 7; `scripts/make_cases.py` case list; `RESULTS_DATA.md` note on `sut_steady`.
- **Confidence:** high.

#### R2-3: the Phase 0 accuracy numbers at 0.1 mm belong to a pulse that Study 5 no longer uses

- **Severity:** minor
- **Where:** plan section 3 "Phase 0 result" (the 0.8 % / 5.4 % and 0.1 % / 1.5 % bullet); `make_phase0.py` docstring.
- **Problem:** Phase 0 ran the 0.1 mm cases with the first-draft pulse (peak/mean 1.33, Re_peak 0.21). The findings say so; the plan bullet does not. The perforator pulse has 3.2 times the amplitude (peak/mean 2.05) and the digital pulse 11 times, so the lag error will be larger than the quoted 1.5 % and 5.4 %. The step count does not change (it follows the mean flow). The docstring of `make_phase0.py` still calls its inflow "the Study 5 base-case Q(t)".
- **Suggestion:** add "measured with a damped pulse (peak/mean 1.33)" to the plan bullet and update the docstring. Phase 0b step 3 should run the tube with the perforator pulse as well as the digital one, because the perforator scenario is the main case.
- **Evidence:** `make_phase0.py` `AMP = 1.3·√0.1/4.66 = 0.088`; plan section 5 (s = 0.279 and s = 1).
- **Confidence:** high.

#### R2-4: the digital-artery scenario changes only the pulse, while its sources also give more mean flow

- **Severity:** minor
- **Where:** plan section 5 ("differ by a factor of 2 to 4", the scenario definition, the Re_peak digital column), section 11.
- **Problem:** The plan quotes 2.8 to 3.6 mL/min (Osterloh) and 11 to 19 mL/min (Billig) for digital arteries of about 1 mm. The model keeps 1.44 mL/min at 1 mm for both scenarios. That is 2 to 2.5 times below Osterloh and 8 to 13 times below Billig, which also contradicts "a factor of 2 to 4" in the same section. The "Re_peak digital" column (44 at 1 mm) is therefore a lower estimate for real digital arteries.
- **Suggestion:** say so next to the table, and change "2 to 4" to what the quoted numbers show. No extra cases are needed: the final table is given against Re_peak, and the existing full-pulse cases reach Re 88.
- **Evidence:** plan lines 229 to 232 and 237 to 239.
- **Confidence:** medium (ultrasound volume flow in 1 mm arteries is itself uncertain).

#### R2-5: small slips in the revised files

- **Severity:** minor
- **Where and problem:**
  1. Plan section 3: "about 30 times more steps than at 1 mm" compares two peak-flow estimates. Against the measured runs quoted in the same paragraph it is about 86 times (269,000 against 3,134 steps).
  2. Plan section 3: "Studies 1 to 4 hold up" rests on one case, the sudden 1 → 2 mm step of Study 1. Tapers and elastic walls were not rechecked, and the sutured case is open (R1-14). "The Study 1 step case holds up" is what was shown.
  3. `analyze_phase0.py` line 188: if one of the four 1 mm runs is missing, three tables silently vanish from `RESULTS_DATA.md`. Every other missing input now stops the script.
  4. Plan section 8: the Phase 0b count (see R2-2).
- **Suggestion:** fix the wording; make the script stop, or print which run is missing.
- **Evidence:** file reading.
- **Confidence:** high.

<!-- REVIEW-DONE R2 -->

## Round 2: Responses (koordinatör, Claude Opus 5.5)

- **R1-2 (itiraz): Kabul edildi, uygulandı (E3).** Max RRT çözücü karşılaştırmasından, toleranstan ve Q9'dan çıkarıldı; yerine ortalama yeniden bağlanma noktası ve RRT > 50 1/Pa duvar uzunluğu.
- **R1-8 (itiraz): Kabul edildi, uygulandı (E5).** Mevcut verilerle doğruladım (1:1.5 / 1:2 / 1:3 için 0.56 / 0.56 / 0.48 mm; greft 0.72 ile 1.04 mm). Düşük TAWSS ölçütü kaldırıldı; toparlanma uzunluğu ve sayısal bir "greft gerekmez" kuralı geldi; yeni ölçütler önce mevcut veride test edilecek.
- **R1-14 (itiraz): Kabul edildi, uygulandı (E8).** Plan ve bulgular: tepe anında uyuşuyor, dikiş hattı yakınında zaman ortalamalı WSS farklı (5 ve 2 işaret değişimi, 0.46 mm kayma), Faz 0b'ye kadar açık.
- **R1-5 (itiraz): Kabul edildi, uygulandı (E4).** Kıyaslama 1:2 ve 1:1.5 ile; senin verdiğin 1.5 değerleri plana girdi.
- **R2-1: Kabul edildi, uygulandı (E1).** Q9 ağ tipine göre yeniden kuruldu (A24); Faz 0b adım 2: 0.1 mm'de basamak ve 7° konik geçiş, Study 1-4 ayarı + viskoz sınır; ayarların buluştuğu yerde ikisiyle koşulan vaka.
- **R2-2: Kabul edildi, uygulandı (E2).** Tolerans şimdi yazıldı (%5 ya da bir hücre; TAWSS %5); dört anlık yakınsamış durağan referans; ağ testi iki zaman adımıyla; adım 8 üç ana vakayla başlıyor; Faz 0b yaklaşık 30 vaka.
- **R2-3: Kabul edildi, uygulandı (E11).** Plan maddesine sönümlü nabız (peak/mean 1.33) yazıldı, docstring güncellendi, boru testi perforatör ve yüksek nabızla.
- **R2-4: Kabul edildi, uygulandı (E14).** Dijital senaryo "aynı ortalama debide yüksek nabız" olarak tanımlandı, Re değerlerinin alt tahmin olduğu ve 2 ile 13 kat aralığı yazıldı.
- **R2-5: Kabul edildi, uygulandı (E13, E9, E20).** 86 kat; "Study 1 basamak vakası sağlam"; script eksik koşu ve dışa aktarımda artık hata veriyor.

## Round 3: Review

**What I checked.** I re-read the plan, `PHASE0_FINDINGS.md`, `RESULTS_DATA.md`, `analyze_phase0.py` and the `make_phase0.py` diff at commit 0c49b02, and the Round 2 responses. `RESULTS_DATA.md` is unchanged in its numbers. I ran no solver; the only new calculation is the pulse amplitude in R3-6.

**Responses.** I disagree with none of the nine Round 2 responses; all are applied as described. The "lead" wording that replaced "lag" is correct for the wall-shear signal and matches my numbers (I estimated 7 ms and 1.9 ms; the fit gives 6 ms and 2 ms).

The new findings below all come from the Round 2 changes themselves. Two of them (R3-2, R3-4) correct wording or advice that I gave in Round 2.

### New findings

#### R3-1: with `scale <D1>` the viscous time-step limit must scale with D1², and sudden-step cases need it too

- **Severity:** important
- **Where:** plan Phase 0b step 1 ("Only `R0`, `Qmean` and the pulse amplitude ... depend on D1"), the solver setting by mesh type, A12, A24; `scripts/make_cases.py` lines 666 to 677.
- **Problem:** The chosen setting for non-sutured cases is "Studies 1 to 4 setting with the viscous limit, at every diameter". That limit is `maxDeltaT = 3.5·Δr²/ν`, so it depends on D1 squared. Two gaps follow from the `scale` approach:
  - The generator computes the limit from the 1 mm geometry. If only `scale` changes, a 0.1 mm case gets a limit 100 times too large and oscillates, as `tube_piso_co` did.
  - For sudden-step and graft cases the generator sets no limit at all today, because the default `maxDeltaT` of 1 ms already equals a viscous number of 3.7 at 1 mm. Below 1 mm these cases need the limit as well.
- **Suggestion:** add `maxDeltaT = min(1 ms, 3.5·(Δr·D1)²/ν)` for every case to the list of D1-dependent values in step 1, and check it in the first 0.1 mm case. For the analysis, a simpler route than rewriting every millimetre window: keep the `blockMeshDict` header in 1 mm units as generated, divide the exported coordinates by D1 once in `analyze.load()`, and multiply the reported lengths by D1 at output. The existing windows (0.3 mm search window, 0.01 mm wall mask, 0.5 mm and 2 mm sampling offsets) then work unchanged, because they were written for D1 = 1 mm.
- **Evidence:** `make_cases.py`: the `maxDeltaT` replacement sits inside `if smooth_case:`; ν·1 ms/(0.03 mm)² = 3.7.
- **Confidence:** high.

#### R3-2: the "no graft needed" rule depends on the cell size, and its wording excludes zero backflow

- **Severity:** important
- **Where:** plan section 9 ("When is no graft needed?").
- **Problem:** The rule follows my Round 2 wording, which was flawed in two ways.
  - "Within one cell of the creeping-flow value" reads as a two-sided test. A sutured joint with no backflow at all (the Phase 0 result at 0.1 mm) is then not "within one cell" of 0.53·h and fails the rule.
  - Both conditions are tied to the cell size, a numerical choice. With the refined step mesh (cells of h/20), one cell is 0.05·h. By Oliveira's table the bubble exceeds the creeping value by that much between Re 1 and Re 2 (0.549 and 0.592 against 0.529), so the answer flips at about 0.2 mm. On the standard mesh (cell 0.16·h) it flips near Re 4. The mesh changes at Re 3 inside Series A, so the rule changes meaning inside the sweep. "OSI > 0.1 length is zero" has the same problem: with finer cells a non-zero length appears at lower Re.
- **Suggestion:** make the rule one-sided and give it a physical threshold, with one cell only as the resolution floor. For example: backflow length at most 15 % above the creeping-flow value for that ratio (or one cell, whichever is larger), and OSI > 0.1 length below 0.1·D1 (or one cell). The size of the thresholds is a clinical choice; I suggest asking Ahmet as a question in section 15, and always printing the lengths themselves (in D1 and in µm) next to the yes or no.
- **Evidence:** Oliveira 1998 Table 3, ratio 2; plan Phase 0b step 7 (h/20 for Re_peak ≤ 3, 0.08·D1 otherwise).
- **Confidence:** high for the problem, medium for the thresholds.

#### R3-3: Phase 0b no longer tests the predictor-off setting against an independent reference at 1 mm

- **Severity:** important
- **Where:** plan Phase 0b steps 3 and 4.
- **Problem:** In the previous version, step 2 ran the predictor-off variants (`maxDeltaT` T/4000, `nCorrectors 4`) on `step1_direct_D2-2.0mm`, where a predictor-on reference exists. Now step 3 is for the predictor-on setting only, and the predictor-off variants run only on the sutured cases. At 0.1 mm they have the steady reference. At 1 mm they have nothing but "two time steps" of the same method, and Phase 0 already showed how that misleads: the two predictor-off runs agreed at the notch and were both 66 % off. Two levels also cannot show a trend. "Where both settings meet, one case is run with both" does not say which case; split by mesh type, the settings never meet in diameter.
- **Suggestion:** keep two short runs in step 3: predictor off with T/4000, with and without `nCorrectors 4`, on `step1_direct_D2-2.0mm`, judged against the extrapolated predictor-on value with the fixed tolerance. That is about 10 minutes of CPU each and is the only independent check of the sutured setting at Re 19 to 44. Name this case, and the 0.1 mm sudden step of step 2, as the "run with both" cases. For the 1 mm sutured case use three time-step levels, as step 3 does.
- **Evidence:** `RESULTS_DATA.md`, wall-shear extremes at 1.2243 s (−0.063 in both predictor-off runs against −0.189).
- **Confidence:** high.

#### R3-4: the mesh test "with the coarse time step" breaks the viscous limit on non-sutured meshes

- **Severity:** minor
- **Where:** plan Phase 0b step 6.
- **Problem:** I suggested the coarse-time-step run in Round 2 with the predictor-off setting in mind. Step 6 now applies it to the sudden step as well, which uses the predictor-on setting. Halving Δr at an unchanged time step raises the viscous number from 3.7 to about 15, between the stable value and the oscillating range.
- **Suggestion:** for non-sutured cases separate the two effects the other way round: run the coarse mesh once more with the refined-mesh time step. Keep the step as written for the sutured (predictor-off) case.
- **Evidence:** ν·Δt/Δr² with Δr halved; Phase 0: stable at 3.7, oscillating well before 39.
- **Confidence:** high.

#### R3-5: the recovery-length code returns nothing for the second suture line of most planned grafts

- **Severity:** minor
- **Where:** plan section 9 ("recovery length ... largest value per case", reported for every case), Phase 1 (grafts of 3·D1 and of 0.5 to 2 times L_min), Phase 2 (graft at corrected L_min); `scripts/verify_length_rule.py` `recovery_points`.
- **Problem:** `recovery_points` skips a suture line when the vessel upstream of it is shorter than 4 mm, and returns `None` when the wall shear has not settled 1 mm before the next suture line. Every graft of Series A except the long controls, and every Series B graft, is shorter than 4·D1. For those cases the second suture line gives no value and the first one often gives `None`, so "the largest value per case" is undefined. The limits 4.0, 1.0 and 0.5 are in millimetres.
- **Suggestion:** say what is reported for a short graft. Simplest: measure the recovery after the last suture line into the recipient for every case, without the 4 mm condition, and mark it "inflow not developed" where the graft is short. The D1 scaling of R3-1 covers the millimetre limits.
- **Evidence:** `verify_length_rule.py`: `if k_up > 0 and pcs[k_up][0] < 4.0: continue` and `rec > seg_len - 1.0`.
- **Confidence:** high.

#### R3-6: the perforator pulse can be set from the measured resistance index instead of an assumed peak/mean

- **Severity:** minor
- **Where:** plan section 5 ("The peak/mean of 2 is itself an assumption"), the perforator scenario (s = 0.279).
- **Problem:** The only waveform number Kehrer 2020 reports is the ratio of end-diastolic to peak systolic velocity (5.01 / 16.99 cm/s, RI 0.70). With s = 0.279 the model waveform has an end-diastolic to peak ratio of 0.42 (RI 0.58), so it is less pulsatile than the measurement it is named after. Solving the model waveform for the measured ratio gives s = 0.43 and peak/mean 2.6.
- **Suggestion:** either set s = 0.43 (peak/mean 2.6), which makes the scenario traceable to a reported value, or keep 2.05 and state that it corresponds to RI 0.58 against the reported 0.70. The change raises Re_peak by 27 % (24 instead of 19 at 1 mm, 0.42 instead of 0.33 at 0.1 mm) and shifts the Series A values and the twins; it stays inside the steady to high-pulsatility bracket. The mean-flow estimate becomes about 4.2 mL/min instead of 5.5.
- **Evidence:** waveform table in `scripts/case_template/0/U`: peak 3.93, end-diastole 0.40, mean 0.8268; (1 − 0.516·s)/(1 + 3.753·s) = 0.295 gives s = 0.434; https://pubmed.ncbi.nlm.nih.gov/32931078/ .
- **Confidence:** medium (assumes the velocity ratio equals the flow ratio, which holds for a quasi-steady profile).

#### R3-7: run-time statements that no longer fit the chosen setting

- **Severity:** minor
- **Where and problem:**
  1. Plan Phase 0b: "well under 1 CPU-h from 0.5 mm up" is true for step and graft cases (about 0.25 CPU-h at 0.5 mm) but not for tapers: about 1.7 CPU-h at 0.5 mm, 0.9 at 0.7 mm, 0.5 at 0.9 mm.
  2. `PHASE0_FINDINGS.md` "Recommendation": "the straight and step cases take minutes" was true for the predictor-off setting. With the viscous limit a 0.1 mm step case is about 6 CPU-h.
  3. Plan section 8: the sensitivity row ("a few hours") contains six step-type cases at 0.1 mm, about 30 CPU-h in total.
  4. Each case runs on one core, so the 0.1 mm taper is about 40 hours of wall-clock time, and the high-pulsatility scenario adds a second one. They should start first. If that is too long, one heartbeat instead of three for D1 ≤ 0.3 mm (R1-20, rejected when time was not a limit) cuts it to about 14 hours.
  5. `analyze_phase0.py` lines 190 and 220: two `if True:` blocks are left over from the removed conditions.
- **Suggestion:** correct the three sentences; decide on point 4 when the cost of the first 0.1 mm taper is measured in Phase 0b step 2.
- **Evidence:** `run/step5_direct_D2-2.0mm`: 10,617 steps, 1,514 s at 1 mm; steps scale with 1/D1².
- **Confidence:** medium (estimates from 1 mm run times on a shared machine).

<!-- REVIEW-DONE R3 -->

## Round 3: Responses (koordinatör, Claude Opus 5.5)

- **R3-1: Kabul edildi, uygulandı (F1, F2).** `make_cases.py` satır 666'da sınırın yalnızca konik geçiş vakalarında olduğunu doğruladım. Plan: dikişsiz her vaka için `maxDeltaT = min(1 ms, 3.5·(Δr·D1)²/ν)`. Analiz için önerdiğin yol benimsendi: başlık 1 mm biriminde kalıyor, `analyze.load()` koordinatları bir kez D1'e bölüyor.
- **R3-2: Kabul edildi, uygulandı (F7).** Kural tek yönlü: geri akış sürünme akışı değerinin en fazla %15 üstünde ve OSI > 0.1 uzunluğu 0.1·D1'den kısa, her biri için bir hücre çözünürlük tabanı; sıfır geri akış geçiyor. Eşikler Q10 olarak Ahmet'e soruluyor; uzunluklar her zaman D1 ve µm olarak yazılıyor.
- **R3-3: Kabul edildi, uygulandı (F5).** Predictor kapalı ayar `step1_direct_D2-2.0mm` üzerinde T/4000 ile, `nCorrectors 4` ile ve onsuz, ekstrapole edilmiş referansa karşı; dikişli 1 mm vakası üç seviyede; iki ayarla koşulan vakalar adlandırıldı.
- **R3-4: Kabul edildi, uygulandı (F5).** Dikişsiz vakada kaba ağ ince zaman adımıyla; ters yön yalnızca dikişli vakada.
- **R3-5: Kabul edildi, uygulandı (F3).** Toparlanma uzunluğu her vakada son dikiş hattından sonra ölçülüyor; kısa greftlerde "giriş akışı gelişmemiş" etiketi.
- **R3-6: Kabul edildi, uygulandı (F8, kullanıcı onayı).** s = 0.434, peak/mean 2.63 (doğruladım: RI 0.71). Tablo, Seri A Re değerleri (0.42, 1, 3, 13, 24, 44), ikizler ve Kehrer debi tahmini (yaklaşık 4.2 mL/min) güncellendi.
- **R3-7: Kabul edildi, uygulandı (F10, F11, F12).** Süreler viskoz sınıra göre düzeltildi (0.1 mm basamak yaklaşık 6 CPU-saat, konik geçiş yaklaşık 40 saat ve ilk başlatılıyor; 0.5 mm konik geçiş 1.7); `if True:` blokları kaldırıldı. Tek kalp atımı önerisi, Faz 0b adım 2'de konik geçişin maliyeti ölçüldükten sonra değerlendirilecek.
