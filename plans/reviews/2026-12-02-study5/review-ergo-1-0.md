# Review: study5-plan-phase0 (Ergo 1.0)

## Round 1: Review

1. **Summary:** Phase 0 is a useful, mostly well documented numerical study, and the `momentumPredictor no` fix is supported by the runs. The main weaknesses are in the Study 5 design: Series A is not yet the one-variable Re experiment it claims to be, the Q(t) model mixes two pulse-amplitude definitions and cites a perforator paper for flow values it does not report, and the planned sutured graft lengths can be shorter than the suture zones themselves. The Phase 0 accuracy claims also lack a spatial mesh check and a regression comparison of the actual study metrics (backflow length, TAWSS, OSI, RRT). The D3 rule is only tested at one Reynolds number.

2. **Items:**

### R1-1 (important): Series A mixes two waveforms
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 4 and Phase 1 (lines 170-174, 284-295).
- **Problem:** Series A is defined as "one waveform shape" with only Re changing, but the new Re = 0.2 to 20 cases use M = 1.3 (peak/mean about 2.05), while the existing Re = 44 and 88 cases use the full carotid pulse (peak/mean 4.75). At the same Re_peak these have different Re_mean and different cycle shapes, so the length-rule fit would mix waveform effects with Re effects.
- **Suggestion:** Rerun the Re = 44 and 88 anchor cases with the M = 1.3 waveform, or keep them as a separate waveform group and do not use them in the same fit. The Q9 rerun of 1 mm references does not solve this, because it changes the solver, not the waveform.
- **Evidence:** README line 211 gives the Studies 1 to 4 waveform (peak 0.114 mL/s, mean 0.024 mL/s, peak/mean 4.75); plan section 5 gives peak/mean 2.05 for the new 1 mm waveform.
- **Confidence:** high.

### R1-2 (important): The Re axis does not by itself map Series B onto Series A
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, sections 2 and 4, Phases 1 and 2.
- **Problem:** The plan does not say how Re is varied in Series A. If D1 stays at 1 mm and Q is scaled, alpha stays 0.75, while Series B at Re_peak about 0.2 has alpha 0.075. If D1 is varied with Q(D), alpha changes together with Re, so it is not a one-variable experiment. In addition, Series A uses one waveform while Series B uses M(D), so cycle-averaged metrics (TAWSS, OSI, RRT) cannot be transferred through Re_peak alone, even if peak backflow length can.
- **Suggestion:** State D1, Qbar and alpha for every Series A case. Add one cheap matched-Re pair with alpha about 0.075 and 0.75 to show whether alpha matters at low Re; the quasi-steady argument suggests it may not, but this is currently unchecked. Limit the Series A to Series B mapping to peak-flow metrics unless waveform and alpha are also matched.
- **Evidence:** Plan section 2 correctly says the flow depends on Re, alpha and geometry ratios, and section 5 shows alpha from 0.075 to 0.67 and peak/mean from 1.33 to 1.99 across Series B.
- **Confidence:** high.

### R1-3 (important): The 1 mm flow anchor is not validated by the cited perforator paper
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 5, "Our 1 mm anchor is plausible" (lines 190-193), and A4.
- **Problem:** Kehrer 2020 does not report volumetric flow in mL/min or a peak/mean flow ratio. It reports diameter 1.65 +/- 0.45 mm, PSV 16.99 cm/s, EDV 5.01 cm/s and RI 0.70. The quoted "5 to 6 mL/min" and "peak to mean about 2" are therefore derived estimates, not measurements from that paper. The anchor check is presented as independent support when it is not.
- **Suggestion:** Mark these values as derived and show the calculation, or cite a primary source that reports flow directly. Keep Qbar(1 mm) explicitly as an assumption; the n = 2.5 to 3 sensitivity changes only the diameter exponent, not the absolute anchor, so one higher/lower anchor-flow case would be useful.
- **Evidence:** Kehrer et al., Microsurgery 2020, full text and abstract, https://doi.org/10.1002/micr.30648. The plan's 6.5 mL/min comes from its own Murray scaling, not from that article.
- **Confidence:** high.

### R1-4 (important): M(D) mixes peak/mean with (max-min)/mean and does not pass through the cited endpoints
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 5, "Proposed model" (lines 217-238).
- **Problem:** M is defined as (max-min)/mean, but the 1 mm "perforator value" is described with peak/mean about 2. With the carotid shape, fmax = 4.753 and fmax - fmin = 4.662, so Q/Qbar = 1 + s(f-1) gives peak/mean = 1 + 0.805 M. M = 1.3 gives peak/mean 2.05, which is the actual match to the perforator statement; M = 1.3 itself is not a perforator measurement. At 1.65 mm the formula gives peak/mean 2.34, not 2. At 0.1 mm it gives M = 0.411, close to the arteriolar modulation depth 0.43, but peak/mean 1.33, not the "about 1.2" stated in the text.
- **Suggestion:** Use one pulse metric consistently, convert the literature values to it, and state the actual anchor diameters (about 1.65 mm and 0.01 to 0.06 mm). Then refit M(D) and update Re_peak. If M(D) is kept as a free interpolation, say plainly that it does not reproduce both endpoint datasets.
- **Evidence:** The waveform table in `scripts/case_template/0/U` gives the fmax and fmin values; Santisakultarm 2012 defines modulation depth as (max-min)/average of centerline RBC speed, not volumetric flow, which is another reason to label the conversion as an assumption.
- **Confidence:** high.

### R1-5 (important): "Sutured graft, L = new L_min" may be geometrically impossible
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, Phase 2 table and A15; `scripts/make_cases.py`, lines 139-141.
- **Problem:** The suture zones consume about 1.91 mm of a 1 mm graft (0.5 mm at the first end and 1.414 mm at the second), so the cylindrical graft must be longer than that. At the 1 mm anchor with the new waveform, the old form gives L_min = 0.14*19*(D3-D1) about 1.1 mm, and the expected floor form gives about 1.3 mm, both below 1.91 mm. At 0.1 mm the suture zones consume about 0.191 mm, while the expected floor rule gives L_min about 0.02 mm. These cases have no cylindrical graft segment and are not the same experiment as Study 3.
- **Suggestion:** Define a constructible minimum, for example L_geom = sum of the two suture-zone lengths, and use L = max(L_rule, L_geom), or replace the small-diameter sutured graft with a sutured direct case and report that the rule length is below the surgical minimum. Update the case list and the interpretation of "graft needed".
- **Evidence:** `make_cases.py` already states that suture zones take about 1.9 mm and that L must stay above that; `real()` shows the two consumed lengths. The same geometry scales with D1 in `make_phase0.py`.
- **Confidence:** high.

### R1-6 (important): No spatial mesh-convergence check supports the accuracy claims
- **Where:** `PHASE0_FINDINGS.md`, "What was run" and "Results"; `STUDY_5_SMALL_DIAMETERS_PLAN.md`, Phase 0 done criteria.
- **Problem:** Phase 0 refines the time step and compares transient with steady flow, but never refines the mesh. The straight tube has an analytical check, which is good, but the sutured case has no independent spatial-error estimate. Series A and B will reuse this one mesh. Studies 1 to 4 also contain no mesh-independence study, so the new claims cannot lean on an earlier one.
- **Suggestion:** Add one refined-mesh run for the 0.1 mm sutured case and one for a 1 mm case, and report the change in peak WSS and backflow length. If the change is small, the current mesh can be declared adequate; if not, the production mesh must change.
- **Evidence:** All Phase 0 accuracy tables vary solver, Courant number or steady/transient formulation, not cell size. Repository searches find no mesh/grid convergence section in Studies 1 to 4.
- **Confidence:** high.

### R1-7 (important): The 1 mm regression does not measure the metrics used by Studies 1 to 4
- **Where:** `PHASE0_FINDINGS.md`, "1 mm check" and "1 mm sutured case"; `RESULTS_DATA.md`, regression table; `analyze_phase0.py`, lines 161-185.
- **Problem:** The regression compares wall-shear extremes and inlet pressure, not backflow/recirculation length, TAWSS, OSI or RRT. Thus "the backflow length of Study 3 is not affected" is not directly demonstrated. The reference (`momentumPredictor on`, Courant 0.25) is not shown to be time-converged, and the new sutured run uses Courant 1, which the direct-step test itself associates with 17% peak reversed-shear error. The `reg_step5_real...` row in RESULTS_DATA (96.2% and 100.0%) is not annotated and appears to contradict the 0.7%/4.6% peak agreement in the findings.
- **Suggestion:** Export wall profiles for the regression cases and run the existing `recirculation_length` and `case_metrics` on them. Add one Courant 0.125 reference at 1 mm, and rerun the sutured side-finding case at Courant 0.25. In RESULTS_DATA, note that the large step5 percentages are whole-cycle extremes dominated by the spikes discussed in the findings.
- **Evidence:** `analyze_phase0.py` only computes min/max WSS and pressure for the 1 mm cases. The peak values quoted in the findings are reproducible from `wallShearStress.dat`, but the backflow length is not computed anywhere for the new runs.
- **Confidence:** high.

### R1-8 (important): The D3 rule is only tested at one Reynolds number, and the creeping-flow argument is not decisive
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 2 (lines 74-76) and Phase 1 (line 293).
- **Problem:** The D3 sweep is only at Re = 1, yet Series B applies D3 = sqrt(D1*D2) from Re about 0.2 to 15. If the optimum depends on Re, this design will not find it. Also, at very low Re the recirculation length per step is approximately proportional to step height, and h1 + h2 = (D2-D1)/2 is independent of D3. A flat D3 response would mean the rule is indeterminate in creeping flow, not that the geometric mean is uniquely optimal.
- **Suggestion:** Add D3 = 1.3 and 1.55 at one low Re (0.2) and one high Re (20), or state explicitly that the D3 conclusion is limited to Re about 1. Interpret a flat response as "no preferred split" rather than confirmation.
- **Evidence:** Oliveira, Pinho and Schulte 1998, Table 3, show xR/h approaching a low-Re constant; the plan itself adopts this floor.
- **Confidence:** medium-high.

### R1-9 (minor): Rounding in `real()` breaks exact geometric similarity at 0.1 mm
- **Where:** `make_phase0.py`, lines 40-41; `scripts/make_cases.py`, `real()`, lines 125-128.
- **Problem:** `real()` rounds gather length to 0.01 mm and section lengths to 0.001 mm. At 1 mm this is harmless, but at 0.1 mm the generated sutured geometry is not an exact scaled copy. The exact scaled direct 0.1 to 0.2 mm geometry would have taper length 0.167 mm with lg = 0.067 mm; the script generates 0.17 mm with lg = 0.07 mm, a 4.5% difference in lg.
- **Suggestion:** Remove the absolute rounding or scale the rounding precision with S, regenerate the Phase 0 sutured case, and add a check that the 0.1 mm sutured sections equal the 1 mm sections multiplied by S within a tight tolerance.
- **Evidence:** Running the two `real()` calls gives `(0.4, 0.1), ('taper', 0.17, 'suture:1.15:0.15:0.1:0.07:0.015'), (1.93, 0.2)` versus the exact scaled 1 mm values 0.167 and 0.067.
- **Confidence:** high.

### R1-10 (minor): The viscosity sensitivity is inconsistent with the quoted Pries law
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 6 (lines 249-255) and A9.
- **Problem:** Section 6 says mu = 3.5 mPa s is "within about 15%" down to 0.1 mm, but its own Pries values give 0.76 at 0.1 mm, a 24% reduction; A9 correctly says 24%. The proposed sensitivity mu = 3.0 mPa s is only a 14% reduction and is not the Pries value at 0.1 mm, which is about 2.65 to 2.7 mPa s.
- **Suggestion:** Change "15%" to "24%" and use mu about 2.7 mPa s for the 0.1 mm Pries sensitivity, or state that 3.0 is a deliberately milder rounded case.
- **Evidence:** Pries, Neuhaus and Gaehtgens 1992 equation as reproduced in Secomb and Pries 2013, https://pmc.ncbi.nlm.nih.gov/articles/PMC4117233/; the plan's own relative values 0.97, 0.93, 0.88 and 0.76 are consistent with that equation.
- **Confidence:** high.

### R1-11 (minor): Phase 0 completion is overstated, and the regression case differs from the plan
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, Phase 0 step 2 and status (lines 265-282); `make_phase0.py`, `regression_check()`, lines 233-244; `PHASE0_FINDINGS.md`, lines 53-54.
- **Problem:** The plan specifies mesh and metric regression for `step1_direct_D2-2.0mm` and `step2_graft_D2-2.0mm_L5mm`. The script checks only `blockMeshDict` for `step1_direct_D2-2.0mm` and `step5_real_D2-2.0mm`; there is no `step2_graft` check and no metrics comparison. Also step 3(d) asked for about 20 steady flow levels, while only one steady peak-flow run was made. "Steps 3 to 5 done" therefore overstates the position.
- **Suggestion:** Make the status list exactly what was checked, add the `step2_graft` mesh comparison, and either run the metric regression or list it as open. The single steady peak run is probably enough given the transient checks, so the 20-level sweep can be dropped explicitly rather than left ambiguous.
- **Evidence:** The case names in `regression_check()` and the findings differ from the plan; `sut_steady` is one steady run at peak, not 20.
- **Confidence:** high.

### R1-12 (minor): The LVA pressure-drop example is numerically off
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 10 (lines 360-364).
- **Problem:** For Q = 1 mL/h, D = 0.5 mm, L = 5 mm and lymph mu = 1.0 to 1.2 mPa s, Poiseuille gives delta p = 0.0068 to 0.0081 mmHg, not about 0.003 mmHg. A 2 to 4 mmHg difference would then drive roughly 250 to 590 times the physiological flow, not about 1000 times. The flow-driven recommendation is still correct.
- **Suggestion:** Correct the two numbers, or state the different diameter/length/flow assumptions behind 0.003 mmHg.
- **Evidence:** delta p = 8 mu L Q/(pi R^4), with Q = 2.78e-10 m3/s and R = 2.5e-4 m; 1 Pa = 0.00750 mmHg.
- **Confidence:** high.

### R1-13 (minor): The 15% "holds" criterion does not match the quoted Study 1 scatter
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 9 and A20; `results/length_rule.md`.
- **Problem:** The plan calls 15% "about the scatter" of the Study 1 fit. The fit reports a maximum deviation of 36%; the 24 values give about 12% RMS deviation, and 4 of 24 points deviate by more than 15%. A strict per-case 15% criterion would reject several of the calibration cases themselves.
- **Suggestion:** State whether the criterion is RMS, mean, or maximum, and choose it from the actual fit statistics, for example RMS within 15% and no case beyond the Study 1 maximum.
- **Evidence:** Direct calculation from the 24 simulated/formula pairs in `results/length_rule.md` gives RMS 11.9%, maximum 35.7%, with 4 points beyond 15%.
- **Confidence:** high.

### R1-14 (minor): The viscous-number threshold is not a complete explanation for the 1 mm sutured spikes
- **Where:** `PHASE0_FINDINGS.md`, "Short answer" item 1 and "1 mm sutured case".
- **Problem:** The findings say that at 1 mm the oscillation never happens, but the original 1 mm sutured run has large wall-shear spikes. Its generated `maxDeltaT` is 0.000233 s, which corresponds to the intended viscous number limit of 3.5, below the stated threshold of about 5. The side finding is valuable, but its mechanism is not the same demonstrated straight-tube mechanism.
- **Suggestion:** Soften "at 1 mm that never happens" to refer to the straight/direct cases tested, and describe the sutured spikes as a separate non-orthogonal/suture-mesh problem unless a viscous-number calculation with local wall-normal cell size shows otherwise.
- **Evidence:** `experiments/step5_real_D2-2.0mm/system/controlDict` has `maxDeltaT 0.000233`; the generator computes this from nu*dt/dr_min^2 = 3.5. The spikes are visible in the original `wallShearStress.dat` and are absent in the new run.
- **Confidence:** medium.

3. **What I agree with, briefly:**
   - The Phase 0 remedy is well supported: the straight-tube Poiseuille check, the 134-fold sutured speedup, the Courant checks and the steady/transient agreement are all consistent between the findings and RESULTS_DATA.
   - The low-Re recirculation floor of about 0.45 to 0.6 step heights is correctly sourced; Oliveira, Pinho and Schulte 1998 Table 3 gives 0.529 at Re = 0.5 for expansion ratio 2, with 0.45 to 0.60 across the other ratios.
   - The Riva exponent 2.76, Mayrovitz exponent 3.01, Pries relative-viscosity values and Reneman/Hoeks shear ranges are quoted correctly. The plan is also commendably explicit that M(D) is its own interpolation and that Q(t) is the main uncertainty.
   - The two-series idea is the right controlled-experiment structure once the waveform and alpha issues are fixed, and keeping LVA as a flow-driven Study 6 is sensible.

<!-- REVIEW-DONE R1 -->
## Round 1: Responses (koordinatör, Claude Opus 5.5)

- **R1-1: Kabul edildi, uygulandı (D13).** Seri A tek dalga formuyla; Re 44 yeni dalga formuyla tekrar koşulacak, eski vakalar yalnızca tarihsel.
- **R1-2: Kabul edildi, uygulandı (D13, D14).** Seri A'da D1, Q̄ ve α açıkça yazıldı; α etkisi için iki ikiz vaka.
- **R1-3: Kabul edildi, uygulandı (D20).** Kehrer değerleri "PSV ve EDV'den bizim tahminimiz" olarak işaretlendi.
- **R1-4: Kabul edildi, uygulandı (D19).** M(D) kaldırıldı; tek nabız ölçüsü (peak/mean) ve iki senaryo.
- **R1-5: Kabul edildi, uygulandı (D16).** Dikişli greft uzunluğu = max(kural, yaklaşık 1.9·D1).
- **R1-6: Kabul edildi, uygulandı (D4).** Ağ yakınsaması Faz 0b adım 4'te.
- **R1-7: Kabul edildi, uygulandı (D3, D1).** Yayınlanan ölçütler hesaplandı (geri akış, OSI, TAWSS, RRT); step5 satırındaki %96/%100 tablosu kaldırıldı ve yerine ölçüt tablosu geldi; Courant 0.125 benzeri bir referans Faz 0b'de.
- **R1-8: Kabul edildi, uygulandı (D10).** D3 çifti Re 1 ve 10.15'te; düz sonuç "tercih edilen bölünme yok" olarak yorumlanacak.
- **R1-9: Kabul edildi, uygulandı (D17).** `scale <D1>` yöntemi yuvarlamayı tamamen ortadan kaldırıyor.
- **R1-10: Kabul edildi, uygulandı (D22).** %24 ve 2.7 mPa·s.
- **R1-11: Kabul edildi, uygulandı (D7).** Faz 0 durumu adım adım ölçülene göre yazıldı; graft kontrolü yapılmadığı ve 20 seviyeli tarama yerine tek durağan koşu olduğu belirtildi.
- **R1-12: Kabul edildi, uygulandı (D25).** 0.0075 mmHg, 300-500 kat.
- **R1-13: Kabul edildi, uygulandı (D11).** Kriter RMS'e dayandırıldı; tek tek vakalarda %36'ya kadar sapma olabileceği yazıldı.
- **R1-14: Kabul edildi, uygulandı (D6, D8).** "1 mm'de hiç olmaz" ifadesi kaldırıldı; dikişli sıçramalar ayrı bir ağ sorunu olarak tanımlandı.

## Round 2: Review

### Responses I disagree with

- **R1-3 (partly).** Marking the Kehrer values as our estimate is necessary, but the two estimates are not consistent with each other. Using the mean diameter 1.65 mm gives an area of 0.02138 cm2. PSV 17.0 cm/s and peak/mean 2 imply a mean velocity of 8.5 cm/s and Q = 0.02138*8.5*60 = 10.9 mL/min, not 5 to 6 mL/min. Conversely, 5 to 6 mL/min implies a mean velocity of 3.9 to 4.7 cm/s and peak/mean about 3.6 to 4.4. The plan should show one consistent calculation, or drop the numerical anchor check; the label "our estimate" alone does not fix it.
- **R1-2 (partly).** The twin pairs are a good addition, but as written they do not isolate alpha. Series A uses one solver setting, while Q9 allows a different setting per diameter range. At the Re 0.33 twin, the 1 mm and 0.1 mm cases can therefore differ in alpha, size and solver setting. If they agree, that validates the combined mapping, not alpha independence. Run each twin pair with the same qualified solver setting and time-step rule, or soften the conclusion accordingly.
- **R1-7 (process part).** Computing the published metrics and removing the misleading step5 row is correct. However, D8 now allows correction notes to be added to Study 3, Study 4 and the README, while the user's stated decision is that Studies 1 to 4 and their results stay unchanged and Study 5 is additive. Keep any correction in the Study 5 documents unless the user explicitly approves an erratum in the older documents.

### New findings

#### R2-1 (important): The digital-artery scenario changes the pulse but not the mean flow that defines Re
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 5 "Proposed model", section 11 first two bullets, Phase 2 digital scenario.
- **Problem:** Both scenarios use the same Qbar(D), so the "digital-artery scenario" only changes peak/mean from 2.05 to 4.75. It does not represent the digital-artery mean flows cited in the same section: 1.44 mL/min at 1 mm in the model, against medians of 2.8 and 3.6 mL/min in Osterloh 2026 and 11 to 19 mL/min in Billig 2024. The cited digital flows would raise Re_peak at 1 mm from 44 to roughly 85 to 110 (Osterloh) or much higher (Billig), above the Series A range. The risk statement that vessel beds differ by a factor of 2 to 4 also does not match 11 to 19 against 1.44. Billig needs special caution: its abstract prints digital-artery diameters of 7 mm and 10 mm and flow values that do not follow from its own velocities, so those absolute flows are not verified here. Osterloh's 2.8 and 3.6 are medians of two control vessels with wide IQRs, not a range.
- **Suggestion:** Either rename this the "high-pulsatility scenario" and add a separate mean-flow sensitivity (for example Qbar multipliers of 2 and 8 at 0.1, 0.5 and 0.9 mm), or give the digital scenario its own sourced Qbar and extend the Series A Re range to cover it. Reconcile the factor 2 to 4 risk statement with the cited values.
- **Evidence:** Osterloh 2026 abstract, https://pubmed.ncbi.nlm.nih.gov/41878995/; Billig 2024 abstract, https://pubmed.ncbi.nlm.nih.gov/38412601/; plan table "Re_peak digital" and section 11.
- **Confidence:** high on the internal inconsistency, medium on the true digital-artery flow.

#### R2-2 (minor): "The Studies 1 to 4 results hold up" is broader than the evidence
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 3, Phase 0 result; `PHASE0_FINDINGS.md`, "Short answer" item 5.
- **Problem:** The new regression covers the Study 1 direct 1 to 2 mm step and selected metrics of the Study 3 sutured case. It does not test the Study 2 taper or any Study 4 elastic case, and Study 3 max RRT remains unresolved because the rerun used the predictor-off setting. The blanket statement can be read as clearing all four studies.
- **Suggestion:** Restrict the sentence to the tested case and metrics, for example: "The Study 1 direct-step metrics and the Study 3 backflow, OSI-length and TAWSS values agree within 5% against the current reference; Study 2, Study 4 and Study 3 max RRT remain to be checked."
- **Evidence:** `RESULTS_DATA.md`, "1 mm study metrics"; `PHASE0_FINDINGS.md`, "1 mm sutured case".
- **Confidence:** high.

#### R2-3 (minor): The 1:1.41 low-Re benchmark is not in Oliveira 1998 Table 3
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, Phase 0b step 5.
- **Problem:** The step promises steady 1:2 and 1:1.41 expansions against Oliveira 1998 Table 3. That table gives expansion ratios 1.5, 2, 2.6, 3 and 4, not 1.41. The values for a 1:1.41 expansion therefore cannot be read from the cited table.
- **Suggestion:** Use the 1:1.5 case for the benchmark, or state that the 1:1.41 values will be interpolated and give the interpolation method. Keep the ratio-2 values (0.529, 0.549, 0.592, 0.746), which are correct.
- **Evidence:** Oliveira, Pinho and Schulte 1998, Table 3, https://pjpo.ubi.pt/ri8.pdf.
- **Confidence:** high.

#### R2-4 (minor): The original Study 3 pressure peak of 306 Pa is not reproduced by the raw file
- **Where:** `PHASE0_FINDINGS.md`, "1 mm sutured case", first bullet.
- **Problem:** The text says the original inlet pressure peaks at 306 Pa. Reading `run/step5_real_D2-2.0mm/postProcessing/pInlet` with the same `series()` function and restricting to heartbeats 2 and 3 (t > 0.857 s) gives a maximum of 333.6 Pa and a minimum of -328.7 Pa. The new run gives 137.7 Pa, which matches the quoted 138 Pa.
- **Suggestion:** Check the 306 Pa value and either correct it or state the time window/extraction that gives it.
- **Evidence:** `analyze_phase0.py` `series()` on the pInlet file, values multiplied by RHO = 1060.
- **Confidence:** high.

#### R2-5 (minor): The three extra 1 mm cases are needed, not conditional
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 8, Series B perforator row.
- **Problem:** The row says "plus 3 sutured and taper cases at 1 mm, if Series A does not cover them". Series A contains only sudden steps, grafts and D3 variants; it has no 7 degree taper, sutured direct or sutured graft case. The three cases are therefore always required for the Studies 2 and 3 comparisons, and the total of about 120 depends on counting them.
- **Suggestion:** List the three cases explicitly and update the total, or explain which Series A case covers each one.
- **Evidence:** Phase 1 case list versus the Phase 2 representative-case table.
- **Confidence:** high.

#### R2-6 (minor): Mesh refinement should follow demonstrated convergence, not only a Re cutoff
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, Phase 0b steps 4 and 5, and Phase 1.
- **Problem:** Step 5 refines the axial cells near the step for Re_peak <= 3, while higher-Re cases keep the standard mesh. If the two grids give different recovery or backflow lengths, the Re fit can absorb a resolution change at the cutoff. Step 4 checks convergence only at Re_peak 0.33 and 19, not at the cutoff or at Re 1 and 3.
- **Suggestion:** Use a mesh shown to be converged at every Re, and include one overlap case at Re 3 with both grids so the effect of the refinement is explicit.
- **Evidence:** Phase 0b steps 4 and 5; the low-Re floor is a main output of the Series A fit, so a grid change there is especially important.
- **Confidence:** medium.

#### R2-7 (minor): The new flow-exponent sensitivity is one-sided and drops a cited source
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 5 "Proposed model" and Q2.
- **Problem:** The base n = 2.76 now has only n = 2.5 as sensitivity. At D < 1 mm, n = 2.5 gives more flow and n = 3 gives less, so the bracket has no lower-flow side. This also drops Mayrovitz and Roy's n = 3.01, one of the two exponent measurements on which the section relies, and Murray's n = 3, which is the theoretical reference for the 1 mm anchor. The argument from absolute flows in other vascular beds does not remove the need to bracket the exponent.
- **Suggestion:** Keep n = 3 (or 3.01) as a cheap lower-flow sensitivity alongside n = 2.5, or explain why a one-sided bracket is sufficient.
- **Evidence:** Section 5 cites Mayrovitz and Roy 1983 n = 3.01; Q2 itself notes that n = 3 gives the least flow.
- **Confidence:** high.

<!-- REVIEW-DONE R2 -->

## Round 2: Responses (koordinatör, Claude Opus 5.5)

- **R1-3 (itiraz): Kısmen kabul edildi (E15).** Tutarsızlık, PSV'nin merkez hat hızı olması ve Poiseuille profilinde kesit ortalamasının bunun yarısı olmasından geliyor: 8.5 cm/s / 2 = 4.25 cm/s, Q ≈ 5.5 mL/min. Hesap ve varsayımlar plana yazıldı.
- **R1-2 (itiraz): Kabul edildi, uygulandı (E18, E1).** İkizler aynı çözücü ayarıyla (ikisi de dikişsiz ayar); sonuç iki noktayla sınırlı.
- **R1-7 süreç kısmı (itiraz): Reddedildi.** D8 kullanıcının 1. turdaki açık kararı; yalnızca sayılar değişirse kısa not, eski sonuçlar silinmez.
- **R2-1: Kısmen kabul edildi (E14).** Senaryo "aynı ortalama debide yüksek nabız" olarak yeniden adlandırıldı, gerçek dijital debilerin daha yüksek olduğu ve Re'nin alt tahmin olduğu yazıldı, "2 ile 4 kat" düzeltildi. Ek debi çarpanı vakaları eklenmedi: sonuçlar Re_peak'e göre veriliyor ve tam nabızlı mevcut vakalar Re 88'e çıkıyor.
- **R2-2: Kabul edildi, uygulandı (E9).** "Study 1 basamak vakası sağlam; Study 2 ve 4 kontrol edilmedi; Study 3 açık".
- **R2-3: Kabul edildi, uygulandı (E4).** 1:1.5 ile kıyaslama.
- **R2-4: Kabul edildi, uygulandı (E10).** Doğruladım: 2-3. atımda −329 ile 334 Pa; düzeltildi.
- **R2-5: Kabul edildi, uygulandı (E21).** 1 mm'deki üç ek vaka (7° konik geçiş, dikişli direkt, dikişli greft) açıkça listelendi.
- **R2-6: Kabul edildi, uygulandı (E2).** Ağ testi Re 0.33, 3 ve 19'da; Re 3'te iki ağla örtüşme vakası.
- **R2-7: Kabul edildi, uygulandı (E16).** n = 3 de duyarlılık vakası; Q2 güncellendi.

## Round 3: Review

I do not disagree with the Round 2 responses. One correction to my own Round 2: the R1-3 response is right. I had omitted the factor of 2 between centreline velocity and cross-sectional mean velocity for a parabolic profile. With that factor, Q = 0.0214 cm2 x 4.25 cm/s x 60 = 5.5 mL/min, so I withdraw that objection.

### New findings

#### R3-1 (minor): The Phase 0b case count does not add up, and the total of about 140 is too low
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 8, Phase 0b row and total.
- **Problem:** The listed Phase 0b components sum to 1 + 2 + 2 + 8 + 4 + 2 + 8 + 8 + 3 = 38 cases at minimum, and to 49 if all 14 sutured cases are rechecked, not "about 30". The total row uses 30, so its about 140 new cases becomes about 148 to 159 before any reuse. There is also a possible double count in Series A: the D3 = 1.41 long-length cases at Re 1 and 10.15 look like the long controls already included in the graft and sentinel counts. If so, Series A has 33 unique cases, not 35.
- **Suggestion:** Give a per-step case table that marks reused Phase 0 cases and unique new cases, then recompute the total and the machine-time estimate.
- **Evidence:** Section 8 arithmetic; Phase 1 graft, sentinel and D3 lists.
- **Confidence:** high.

#### R3-2 (minor): The replacement RRT metric has not passed the plan's own validation gate
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, section 7 tolerance and section 9 metrics.
- **Problem:** Max RRT is dropped and replaced by "the wall length with RRT above 50 1/Pa". Section 9 says no new metric is added unless it is first tested on the existing 1 mm wall data and grows with the diameter mismatch and ranks a direct joint above a graft. No such test or values for the RRT > 50 length appear in RESULTS_DATA or the findings. The low-TAWSS length is reported as having failed this test, but the replacement is not shown to have passed it.
- **Suggestion:** Add a small table on the existing 1 mm wall data showing that the RRT > 50 length is mesh-stable and ranks the cases correctly, or remove it until that check is done.
- **Evidence:** `RESULTS_DATA.md` contains only the old metrics; section 9 states the validation rule.
- **Confidence:** high.

#### R3-3 (important): "Only the sutured mesh needs another setting" is still an assumption
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, A24, Q9 and section 3; `PHASE0_FINDINGS.md`, "Short answer" item 6; Phase 0b step 2.
- **Problem:** The non-sutured evidence at 0.1 mm is a straight tube. No sudden step or 7 degree taper has been run at 0.1 mm, as Phase 0b step 2 explicitly says. A taper has a curved wall and a different radial and axial mesh, so stability on the straight tube does not establish stability for every non-sutured case. The plan nevertheless assigns all non-sutured cases, including the Series B taper, to the Studies 1 to 4 setting at every diameter.
- **Suggestion:** Mark A24 and Q9 as provisional until Phase 0b step 2 passes. If the taper oscillates, classify it with the sutured mesh or qualify a separate setting before Series B.
- **Evidence:** Phase 0b step 2 wording; `tube_visc` is the only accurate non-sutured 0.1 mm run.
- **Confidence:** high.

#### R3-4 (important): The recovery-length code hardcodes the old waveform's peak/mean
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, Phase 0b step 7 and Phase 3; `scripts/verify_length_rule.py`, lines 25, 80 and 136.
- **Problem:** The plan says the same recovery-length measurement code will be used in Series A and B. That code sets `PEAK_OVER_MEAN = 3.93/0.8268 = 4.75` and uses it to compute Re_peak. Series A uses the perforator pulse with peak/mean 2.05. Reusing the code unchanged would overestimate Re_peak by 4.75/2.05 = 2.32 and shift the fitted length rule along the Re axis.
- **Suggestion:** Make peak/mean a case or scenario parameter in `verify_length_rule.py` (and in any derived script such as `compare_smooth.py`), and add a check that a perforator-pulse case gets the intended Re_peak before the Series A fit.
- **Evidence:** `PEAK_OVER_MEAN = 3.93 / 0.8268`; `re_pk = 4*q*PEAK_OVER_MEAN/(pi*NU*d_up*1e-3)`.
- **Confidence:** high.

#### R3-5 (important): `analyze.py` still hardcodes the 1 mm donor and the Studies 1 to 4 mean flow
- **Where:** `STUDY_5_SMALL_DIAMETERS_PLAN.md`, Phase 0b step 1 and Phase 3; `scripts/analyze.py`, lines 21, 152-153, 177 and 181.
- **Problem:** The plan mentions scaling D1 and the millimetre windows, but the analysis also has `Q_MEAN = 2.404e-8` in `tawss_poiseuille`, `ratio = D2/1.0`, and labels "Direct 1 -> ..." and "Graft ... 1 -> ...". Series A scales Qmean and Series B changes both Qmean and D1, so the Poiseuille reference, the ratio column and the labels become wrong. The recipient sampling window is also fixed at 2 mm from the outlet with a 0.5 mm half-width, although Phase 0b step 1 does acknowledge that window.
- **Suggestion:** Make Qmean, D1, D2 and the waveform scenario case parameters in `analyze.py`, and add an end-to-end regression test on one scaled case (for example 0.5 mm) that reproduces the 1 mm dimensionless metrics before Series A or B is analysed.
- **Evidence:** `tawss_poiseuille = 4*MU*Q_MEAN/(pi*(D2/2e3)**3)` uses a constant flow; `ratio` divides by 1.0 mm rather than D1.
- **Confidence:** high.

<!-- REVIEW-DONE R3 -->

## Round 3: Responses (koordinatör, Claude Opus 5.5)

- **R3-1: Kabul edildi, uygulandı (F10).** Faz 0b için adım adım döküm (yaklaşık 42, tam yeniden kontrolle 53); D3 çift sayımı düzeltildi (Seri A 33); toplam yaklaşık 150-160 vaka, 9-10 gün.
- **R3-2: Kabul edildi, uygulandı (F6).** RRT > 50 uzunluğu kaldırıldı.
- **R3-3: Kabul edildi, uygulandı (F4).** A24 ve Q9 "geçici" olarak işaretlendi; konik geçiş salınırsa dikişli sınıfa geçiyor.
- **R3-4: Kabul edildi, uygulandı (F3).** `PEAK_OVER_MEAN` Faz 0b adım 1'de vaka parametresi olarak listelendi.
- **R3-5: Kabul edildi, uygulandı (F3).** `Q_MEAN`, oran ve etiketler parametre olacak; 0.5 mm uçtan uca test Faz 0b adım 1'de.
