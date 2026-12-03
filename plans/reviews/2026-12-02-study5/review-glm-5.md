# Review: study5-plan-phase0

**Reviewer:** GLM 5 (Z.ai, Bedrock, EU, ~5.4)
**Date:** 2026-12-02

---

## Round 1: Review

### Summary

1. The Phase 0 investigation is thorough and well-documented. The conclusion that `momentumPredictor no` resolves the 0.1 mm numerical instability is solidly supported by empirical data showing a 134x speedup and sub-0.2% accuracy in the sutured case.

2. The Q(t) model (Q ~ D^2.76, M(D) = 1.3*sqrt(D)) is a reasonable interpolation between available human and animal data, but the claim that Riva 1985 found n = 2.76 for human retinal arteries needs verification. The paper title suggests volumetric flow rate measurements, and the exponent should be checked against the original publication.

3. The controlled-experiment design (Series A Re sweep, Series B realistic diameters) is scientifically sound and follows KISS/YAGNI principles well. Separating the two series isolates the physics (Re dependence) from the uncertain Q(t) model.

4. A mesh independence study is notably absent from Phase 0. The plan should explicitly include one before Series A and B are run, particularly for the 0.1 mm cases where radial cell count is critical.

5. The scripts are well-structured and the raw data in RESULTS_DATA.md matches the summary in PHASE0_FINDINGS.md. No contradictions found between the files.

---

### Items

**R1-1. Important — Mesh independence not checked**
- **Where:** PHASE0_FINDINGS.md (Recommendation section), STUDY_5_SMALL_DIAMETERS_PLAN.md (Phase 1 and Phase 2 sections)
- **Problem:** Phase 0 verified that the scaled mesh with 17 radial cells at 0.1 mm gives 0.1% accuracy against Poiseuille for a straight tube, but there is no mesh sensitivity analysis. The sutured case was not checked against a refined mesh.
- **Suggestion:** Add a mesh sensitivity study to Phase 1 (or earlier): run tube_nomp with 2x radial refinement (DR scaled by 0.5) and compare wall shear. For the sutured case at 0.1 mm, at minimum check one refined case. Document the grid independence before Series A and B.
- **Evidence:** Standard CFD practice; the plan itself mentions 2 radial cells giving 11% error, suggesting mesh size matters.
- **Confidence:** High

**R1-2. Important — Riva 1985 exponent n = 2.76 needs verification**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, lines 194-195, table at line 227-238, assumption A4 (line 480)
- **Problem:** The plan states that Riva 1985 [B4] found Q ~ D^2.76 in human retinal arteries of 39-134 um. The PubMed link (4019103) is correct for this paper, but the exponent should be verified from the original publication. This is the only human small-vessel exponent used, so it is critical for the Q(t) model.
- **Suggestion:** Mark this as "secondary" in the references (as done for B18) until verified. The plan already does this for some values; Riva 1985 should be treated similarly given its importance.
- **Evidence:** The reference list says values marked "secondary" were read in a review, not the original paper. Riva 1985 is not marked but the exponent 2.76 is presented as a key value that should be checked before publication.
- **Confidence:** Medium

**R1-3. Important — 1 mm reference case rerun decision**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, Q9 (lines 594-603), PHASE0_FINDINGS.md lines 146-148
- **Problem:** Phase 0 found that the new setting (momentumPredictor off, Courant 0.25) changes 1 mm results by up to 5.4% in reversed shear at peak systole (line 111 in PHASE0_FINDINGS.md). The plan correctly suggests rerunning the 1 mm reference cases, but Q9 presents this as optional.
- **Suggestion:** Make the 1 mm rerun mandatory, not suggested. Without consistent solver settings, comparing 0.1 mm to 1 mm results mixes numerical differences with physics. The "within 15%" criterion (A20) is meaningless if part of that 15% comes from solver changes.
- **Evidence:** RESULTS_DATA.md line 64 shows 15.9% difference in reversed WSS with the new setting at Courant 0.25. Studies 1-4 used momentumPredictor on.
- **Confidence:** High

**R1-4. Minor — Study 3 OSI/RRT recheck not in work plan**
- **Where:** PHASE0_FINDINGS.md lines 130-138, plan section 7 (Work plan)
- **Problem:** The Phase 0 findings identify wall-shear spikes (up to 28 Pa where the real value is about 1 Pa) in the original Study 3 sutured run during slow-flow. The finding suggests TAWSS, OSI and RRT may contain numerical noise. This is documented but not included in the Phase 3 work plan.
- **Suggestion:** Add a specific step to Phase 3: "Recheck sutured cases from Studies 3 and 4 with new solver setting; compare OSI and RRT with published values."
- **Evidence:** PHASE0_FINDINGS.md explicitly states this has not been checked yet (line 138-139).
- **Confidence:** High

**R1-5. Minor — Womersley calculation in table**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, table at lines 227-238
- **Problem:** The Womersley number alpha = (D/2)*sqrt(omega*rho/mu). For 1 mm, D/2 = 0.5 mm = 0.0005 m. With omega = 2*pi*70/60 = 7.33 rad/s, rho = 1060 kg/m3, mu = 0.0035 Pa*s, alpha = 0.0005 * sqrt(7.33 * 1060 / 0.0035) = 0.0005 * sqrt(2.22e6) = 0.0005 * 1490 = 0.745. The table shows 0.75, which is correct. For 0.1 mm, alpha should be 0.075, which matches. However, the Womersley formula in the plan (line 58) uses alpha = (D/2)*sqrt(omega*rho/mu) without showing the calculation.
- **Suggestion:** This is not an error, just a minor note. The values appear correct when recalculated.
- **Evidence:** Direct calculation.
- **Confidence:** High

**R1-6. Minor — Pulse amplitude M(D) formula lacks source**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, line 219-225, assumption A5 (line 481)
- **Problem:** The formula M(D) = 1.3*sqrt(D) is described as "our own interpolation" between perforator data at ~1.6 mm (M~1.3 from [B10]) and arteriolar data at 10-60 um (M~0.43, max/min ratio 1.2 from [B9]). While this is clearly stated as an assumption, the interpolation method (square root) is not justified physically or mathematically.
- **Suggestion:** This is appropriately flagged as an assumption and sensitivity cases are planned. Consider adding a brief physical rationale for the sqrt dependence (e.g., pulse dampening scales with sqrt of transit time through vessel tree matches sqrt(D) if velocity ~ 1/sqrt(D) from Murray).
- **Evidence:** The plan explicitly says it is "our own interpolation" and brackets it with steady flow and full carotid pulse.
- **Confidence:** Medium

**R1-7. Minor — Case count in Phase 1 description**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, section 7 (Phase 1), line 289-295
- **Problem:** Phase 1 description lists "graft diameter sweep D3 = 1.3, 1.55 at Re 1 only" but the case count table (line 331-337) shows 27 cases for Series A. The exact breakdown is not clear from the text.
- **Suggestion:** Add a brief breakdown: "5 Re values x 4 step/graft cases + 2 diameter sweep = 22" or whatever the intended count is. This would help verify the 27-case total.
- **Evidence:** Line 334 says "5 Re x 5 + 2 = 27" but the "5" in "5 Re x 5" is not clearly defined.
- **Confidence:** Medium

**R1-8. Minor — Python script potential bug in reversed-flow detection**
- **Where:** analyze_phase0.py, lines 84-85
- **Problem:** The reversed-flow detection uses `rev = wx > 0` where `wx` is the x-component of wall shear. The comment says "OpenFOAM: forward flow gives wss_x < 0". This is correct for the inlet direction (+x), but if the wall coordinate system is different, this could be wrong. The analysis appears consistent, but the assumption should be verified.
- **Suggestion:** Add a verification step: for a straight tube with parabolic flow, check that the wall shear has consistent sign. This is implicit in the Poiseuille comparison, but a quick assertion would help.
- **Evidence:** The results show 0.0000 mm reversed-flow length for 0.1 mm sutured cases (RESULTS_DATA.md line 44-47), which matches the physics (creeping flow, no separation). This suggests the detection is working correctly.
- **Confidence:** Low (likely not a bug, but worth noting)

---

### What I agree with

1. The Phase 0 diagnosis of the numerical oscillation and the `momentumPredictor no` solution is well-supported by systematic testing of six remedies.

2. The separation into Series A (controlled Re sweep) and Series B (realistic diameters) is the right experimental design for isolating physics from uncertain clinical inputs.

3. The treatment of LVA as a separate Study 6 is appropriate given the different fluid properties, drive mechanism, and waveform.

4. The assumption that Q(t) is the largest uncertainty and should be bracketed by sensitivity cases (n = 2.5 to 3, steady vs full pulse) is prudent.

5. The plan to run 0.1, 0.5, and 0.9 mm first before the remaining diameters is a sensible safety check to catch unexpected physics early.

6. The documentation style is clear and consistent across all files read.

<!-- REVIEW-DONE R1 -->
## Round 1: Responses (koordinatör, Claude Opus 5.5)

- **R1-1: Kabul edildi, uygulandı (D4).** Ağ yakınsaması Faz 0b'de (boru, basamak ve dikişli vaka).
- **R1-2: Reddedildi.** Riva 1985'in 2.76 ± 0.16 üssü PubMed özetinde doğrulandı (diğer iki gözden geçiren de doğruladı).
- **R1-3: Kısmen kabul edildi (D5).** 1 mm referans vakaları zaten yeniden koşulacak; ama yeni veriler "tek ayar her yerde" önerisini zayıflattı, Q9 Faz 0b'den sonra bir hata toleransıyla karar verilecek.
- **R1-4: Kabul edildi, uygulandı (D8).** Study 3 ve 4 dikişli vakaların yeniden kontrolü Faz 0b adım 7'de, Seri B'den önce.
- **R1-5: İşlem yok.** Değerler doğru, madde de bunu söylüyor.
- **R1-6: Gereksiz oldu (D19).** M(D) formülü kaldırıldı.
- **R1-7: Kabul edildi, uygulandı (D13).** Seri A vaka dökümü açıkça yazıldı (31 vaka).
- **R1-8: İşlem yok.** İşaret, düz borudaki Poiseuille karşılaştırmasıyla doğrulandı.

---

## Round 2: Review

### Response disagreements

**R1-2: Accepted rejection.** The updated plan now shows the exponent with uncertainty (n = 2.76 ± 0.16), which addresses my concern about checking the original source. The PubMed abstract verification by multiple reviewers is sufficient.

**R1-3: Partial acceptance appropriate.** The updated plan and Phase 0 findings correctly acknowledge that the predictor-off setting at 1 mm changes key metrics (OSI length +20%, max RRT nearly doubled), and Q9 is now an open question to be decided by Phase 0b with a stated error tolerance. This is a sound approach. I had suggested making the rerun "mandatory" as a simple solution, but the updated approach of qualifying different settings per diameter range is more nuanced and defensible.

### New findings

**R2-1. Important — Accuracy claim corrected but speedup claim needs adjustment**
- **Where:** PHASE0_FINDINGS.md, lines 23-24, 100, 257-258
- **Problem:** The document now correctly states "about 100 times faster" instead of "134 times faster" in the recommendation section (line 257-258), and clarifies that this is an extrapolation from a 5 ms run. However, the short answer still says the sutured case runs in 1.2 h with Courant 1, while the results table (line 109) shows 1.2 h and 4.2 h for Courant 1 and 0.25 respectively. The "100 times" is comparing 1.2 h against 166 h (the extrapolated viscous-limited run), but the viscous-limited run is itself stopped early because it oscillates. The comparison is therefore extrapolation against extrapolation.
- **Suggestion:** This is acceptable given the document now clearly labels the speedup as an extrapolation. No change needed, but readers should be aware that the 100x figure is not a direct measurement.
- **Evidence:** Lines 107-109 in PHASE0_FINDINGS.md show the 166 h figure is "from 5 ms" and the 1.2 h is "from 0.3 s". The revised document is appropriately conservative.
- **Confidence:** High

**R2-2. Minor — New `export_wall_1mm.py` script is consistent**
- **Where:** study5/phase0/export_wall_1mm.py
- **Problem:** Not a problem. The new script correctly exports wall data for the 1 mm regression cases, matching the ParaView pipeline in `scripts/paraview_post.py`. It uses the correct peak time formula (T_PEAK = 2 * 0.857 + 0.157) for the 3rd heartbeat.
- **Suggestion:** The script is well-structured and consistent with the existing workflow.
- **Evidence:** Code review shows the script correctly handles both original runs in `run/` and Phase 0 reruns in `run/study5_phase0/`.
- **Confidence:** High

**R2-3. Minor — M(D) formula removal improves the plan**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, section 5
- **Problem:** Not a problem. The decision to drop M(D) = 1.3*sqrt(D) and replace it with two scenarios (perforator peak/mean 2.05, digital artery peak/mean 4.75) is better than the original interpolation. The original formula did not pass through either of its data points at their real diameters, as the plan now notes (line 258-260).
- **Suggestion:** The new approach of reporting both scenarios as results, rather than interpolating, is more transparent and clinician-friendly.
- **Evidence:** The plan now shows both scenarios in the table (line 264-275), and notes that digital-artery data show the pulse depends more on vessel bed than size.
- **Confidence:** High

**R2-4. Minor — Phase 0b added with mesh convergence and benchmark**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, section 7 (Phase 0b), lines 320-350
- **Problem:** Not a problem. The new Phase 0b addresses my R1-1 concern about mesh independence. It includes mesh convergence (step 4), low-Re sudden step benchmark against Oliveira 1998 (step 5), and time step refinement study at 1 mm (step 2).
- **Suggestion:** The Phase 0b plan is comprehensive and appropriately focused on qualification before the main runs.
- **Evidence:** Lines 337-342 explicitly mention axial cell refinement near the step for Re_peak <= 3, addressing the observation that 0.08*D1 gives only 1.5-3 cells over the creeping-flow bubble.
- **Confidence:** High

**R2-5. Minor — Study 3 sutured recheck added to Phase 0b**
- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, lines 345-348
- **Problem:** Not a problem. My R1-4 concern about Study 3 OSI/RRT recheck is now addressed. Phase 0b step 7 explicitly mentions rechecking the sutured cases of Studies 3 and 4 with a spike-free setting.
- **Suggestion:** The decision D8 also notes that if metrics change, a short correction note will be added to Studies 3 and 4 without deleting old results. This is appropriate.
- **Evidence:** D8 in section 14 (line 611-613) explicitly documents this decision.
- **Confidence:** High

---

### Summary

The revised plan and Phase 0 findings have been substantially improved based on the Round 1 reviews. My key concerns have been addressed:

1. Mesh independence is now in Phase 0b (R1-1).
2. The Riva 1985 exponent has been verified by multiple reviewers (R1-2).
3. The solver setting question is now decided by Phase 0b with stated tolerances, not prematurely fixed (R1-3).
4. Study 3/4 sutured recheck is in Phase 0b (R1-4).
5. The M(D) formula was dropped and replaced with two scenarios (R1-6).

The Phase 0 investigation is now better documented with whole-heartbeat errors, not just peak-flow numbers. The distinction between the oscillation onset (not precisely measured) and the viscous number where the time step settled (about 5) is clearer. The 1 mm regression comparison now uses the standard study metrics, showing that the predictor-off setting changes OSI and RRT at 1 mm even with Courant 0.25.

The new structure of the plan, with explicit decisions (D4, D5, D8, D13, D15, D19) and a Phase 0b qualification stage, is well organized and addresses the main uncertainties before the expensive Series A and B runs.

<!-- REVIEW-DONE R2 -->

## Round 2: Responses (koordinatör, Claude Opus 5.5)

- **R2-1 ile R2-5: Not alındı.** İşlem gerektirmeyen onaylar; R2-1'deki ekstrapolasyon notu bulgularda zaten belirtiliyor.

---

## Round 3: Review

### Response disagreements

None. The Round 2 responses were notes without action items, which is appropriate for the nature of those findings (confirmations and clarifications).

### New findings

**R3-1. Minor — Causal wording appropriately softened in Phase 0 findings**

- **Where:** PHASE0_FINDINGS.md, line 10-12, line 654
- **Problem:** Not a problem. The updated text now correctly states "Phase 0 reproduces a plausible mechanism" rather than claiming proven causation. Line 654 clarifies: "the earlier settings were not saved, so this is a plausible mechanism, not a proven cause." This addresses a concern from the review notes.
- **Suggestion:** No change needed. The document now accurately distinguishes between what was reproduced vs. what was inferred.
- **Evidence:** Line 10 says "The settings of the earlier 0.1 mm attempt were not saved, so this is not a proven cause." Contrast with Round 1 text which said "The cause is a numerical oscillation, not the physics."
- **Confidence:** High

**R3-2. Minor — Study 3 recheck first-look results correctly qualified**

- **Where:** PHASE0_FINDINGS.md, lines 180-193
- **Problem:** Not a problem. The document now correctly notes that the Study 3 comparison is "too optimistic" and that "Neither run is a reference." Line 192 explicitly defers to Phase 0b for the final answer.
- **Suggestion:** No change needed. The document appropriately identifies that the rerun used predictor-off at Courant 1, which itself shifts results at 1 mm, so the comparison cannot establish ground truth. The question stays open until Phase 0b step 8.
- **Evidence:** Lines 190-193 state the limitation clearly: "Neither run is a reference ... so the effect on Study 3 stays open until plan Phase 0b step 8."
- **Confidence:** High

**R3-3. Minor — Review notes section added and well-organized**

- **Where:** PHASE0_FINDINGS.md, lines 261-278
- **Problem:** Not a problem. A "Review notes" section now documents all corrections made after Round 1 and Round 2 reviews. This is good practice for reproducibility.
- **Suggestion:** The documentation trail is clear and helpful for understanding the evolution of the analysis.
- **Evidence:** The section lists specific changes: whole-heartbeat errors added, 1 mm inlet-pressure comparison fixed, withdrawal of the "predictor off everywhere" recommendation, clarification about time error (lead, not lag), removal of max RRT, narrowing of conclusions, and the correction of "134 times faster" to "about 100 times."
- **Confidence:** High

**R3-4. Minor — Q9 now clearly presents mesh-type-specific solver setting as suggested**

- **Where:** STUDY_5_SMALL_DIAMETERS_PLAN.md, lines 346-352, 720-729
- **Problem:** Not a problem. The plan now clearly distinguishes solver settings by mesh type: the Studies 1 to 4 setting with viscous limit for non-sutured meshes, and a qualified predictor-off setting for sutured meshes. This is the nuanced approach I suggested accepting in Round 2.
- **Suggestion:** The plan is now internally consistent between section 7 (Phase 0b), assumption A24, and question Q9.
- **Evidence:** Lines 346-352 specify the two settings by mesh type. Q9 (lines 720-729) presents this as the suggested option with clear rationale.
- **Confidence:** High

---

### Summary

The Round 3 changes are largely clarifications and corrections following the two earlier review rounds. The key improvements are:

1. Causal language is now appropriately qualified ("plausible mechanism, not a proven cause").
2. The Study 3 comparison is correctly labeled as inconclusive pending Phase 0b.
3. A review notes section documents the evolution of the findings.
4. The Q9 solver setting question now clearly presents the mesh-type-specific approach.

No new concerns arise from this revision. The plan and findings are now well-structured for the Phase 0b qualification runs. The explicit decision trail (D4, D5, D8, D13, D15, D19, and the Round 2 decisions E1-E21 mentioned in line 677-679) provides a clear record of what was decided and why.

<!-- REVIEW-DONE R3 -->

## Round 3: Responses (koordinatör, Claude Opus 5.5)

- **R3-1 ile R3-4: Not alındı.** Onaylar, işlem yok.
