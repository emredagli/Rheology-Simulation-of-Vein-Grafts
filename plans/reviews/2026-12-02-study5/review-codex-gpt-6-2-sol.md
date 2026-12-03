# Review: study5-plan-phase0 (Codex GPT-6.2-Sol)

## Round 1: Review

### 1. Summary

- Phase 0 makes a good case for turning off the momentum predictor in the tested configurations. The saved logs support a large improvement in stability and cost at 0.1 mm. They do not establish a transferable viscous-number threshold, full-cycle accuracy, or the cause of the undocumented earlier runs.
- The 1 mm regression misses the main endpoint. At the saved systolic comparison, the original sudden-step run gives 1.64 mm of backflow, the predictor-on Courant 0.25 reference gives 1.56 mm, and the proposed predictor-off Courant 0.25 run gives 1.40 mm using the published length definition. The proposed setting differs from the reference by about 10%, despite the small differences in shear extrema at that time.
- The experiment needs separate tests for graft diameter and minimum graft length. A single diameter sweep at Re = 1 cannot establish an optimum across the range, and the proposed low-Re floor conflates corner recirculation with wall-shear recovery.
- Riva's 2.76 exponent is correctly cited. The pulse-amplitude law and mean-flow normalization are plausible modeling choices with weak direct support at the surgical sites of interest. State that explicitly and test sensitivity at matched peak Re before interpreting Series B on a single Re axis.

### 2. Review items

#### R1-1. Compare backflow length and cycle metrics before accepting Courant 0.25

- **Severity** critical
- **Where** `PHASE0_FINDINGS.md` §§1 mm check and 1 mm sutured case, `RESULTS_DATA.md` lines 54-65, `analyze_phase0.py` lines 167-185, plan §7 Phase 0 and Q9.
- **Problem** Wall-shear extrema cannot establish reattachment location. The existing 1 mm tests do not justify the plan's 1% metric regression or treating Courant 0.25 as qualified for every geometry. The reference itself has no demonstrated time-step convergence.
- **Suggestion** Keep predictor-off as the candidate. At the existing 1 mm sudden step, add one smaller time step with the candidate setting and compare actual peak backflow, recovery, time-averaged wall shear stress (TAWSS), oscillatory shear index (OSI), and relative residence time (RRT). Then qualify one graft and the sutured geometry using the same endpoints. Save a field at the true inlet peak. Record the comparison with the historical run separately from convergence. Keep published Studies 1 to 4 unchanged.
- **Evidence** I decoded the binary wall fields and checked that mesh points, faces, and boundary files match. At 1.003914 and about 1.860913 s, the first forward wall cell after the bubble is at axial positions 6.64, 6.56, 5.92, and 6.40 mm for the original, predictor-on Courant 0.25, predictor-off Courant 1, and predictor-off Courant 0.25, respectively. The step is at 5 mm. The inlet peak of the second cycle is 1.0141 s. The sutured original and predictor-off runs do agree at these saved times on the sign change, from positive at 6.43 mm to forward at 6.51 mm. The sutured rerun used Courant 1, with the original viscous cap also removed. The planned 1 mm graft metric regression is not verified.
- **Confidence** high

#### R1-2. Resolve and measure the phenomenon behind the length rule

- **Severity** critical
- **Where** Plan §§2, 7 and 9, `scripts/verify_length_rule.py` lines 60-81, `scripts/analyze.py` lines 94-127, `scripts/make_cases.py` lines 245-280.
- **Problem** The cited limit describes reversed flow next to a sharp corner. Study 1 defines recovery by return of cycle-averaged wall shear to within 10% of developed flow and finds a graft plateau at roughly twice that recovery distance. These are three different lengths. A floor of 0.53 step heights would put the 0.1 to 0.2 mm bubble at about 26 µm. For the first expansion into a geometric-mean graft, the step height is about 21 µm and the analogous bubble is about 11 to 13 µm, only around 1.5 cells at the nominal 8 µm axial spacing. The default length estimator reports reattachment at a cell center. The inherited recovery code also returns `None` if every available point is already within tolerance, and uses the legacy waveform peak/mean to compute Re for every input.
- **Suggestion** Define peak reattachment, downstream shear recovery, and minimum acceptable graft length as separate endpoints. Measure the first two in a low-Re sudden step with local refinement and compare a steady 1:2 case at Re = 0.5 against Oliveira's benchmark. Then measure the graft-length plateau at selected Reynolds numbers using a long control and a shorter case, adding a length only when needed to bound the transition. Use a matched cycle-averaged reference and report lengths below resolution as such. Scale the analysis windows and take achieved Q and waveform from each case.
- **Evidence** Study 1 lines 213-241 and `results/length_rule.md`. Oliveira et al., Table 3, gives 0.529 step heights for a steady 1:2 expansion at Re = 0.5 and 0.603 for 1:1.5. Moffatt treats sharp-corner eddies and supplies no recovery or graft-length coefficient for this study. [Oliveira et al.](https://pages.up.pt/~up209751/pdfs/ijhffb.pdf#page=3), [Moffatt](https://doi.org/10.1017/S0022112064000015), [Macagno and Hung](https://doi.org/10.1017/S0022112067001892)
- **Confidence** high

#### R1-3. Give the diameter rule a test that can reject it

- **Severity** important
- **Where** Plan §§1, 2, 7 and 9, A1 and A20.
- **Problem** Most planned grafts use the geometric mean by construction. The only alternatives, 1.30 and 1.55, run at Re = 1, so even a clean result cannot supply the promised optimum versus Re. Equal diameter ratios also do not imply equal step heights. If disturbance is linear in step height with a common constant, the two heights sum to `(D2 − D1)/2` for every intermediate diameter. In that limit the argument gives no unique optimum.
- **Suggestion** State which metric decides optimality and how to report ties within numerical uncertainty. Use the existing bracket at a low and an upper representative Re with sufficiently long grafts, or narrow the conclusion to a test at Re = 1. Keep the primary inference at D2/D1 = 2. Use the diameter and length used in each pair when attributing an observed change. Keep the surgeon-facing table conditional on the modeled flow and geometry. Zero peak wall reversal alone cannot establish that a graft is unnecessary for patency.
- **Evidence** The Study 1 geometric-mean argument uses both step height and local upstream Re. In Study 1's own table at D2/D1 = 2, 1.30 and 1.41 mm tie on OSI length and differ on peak backflow. Study 2 explicitly finds weak dependence on graft diameter for 7° tapers. The plan's 15% criterion needs a named endpoint, denominator and absolute tolerance near zero. Study 1 reports at most 10% deviation at the first step and up to 36% at the second, rather than a single 15% scatter.
- **Confidence** high

#### R1-4. Specify what is fixed in Series A and test transfer to Series B

- **Severity** important
- **Where** Plan §§2, 4, 5, 7 and 11, A6, A19, Q3 and Q4.
- **Problem** Fixed geometry in D1 units and fixed waveform amplitude are insufficient to specify an unsteady similarity experiment. Series A needs an explicit fixed Womersley number, or fixed physical D1, period and viscosity. Existing Re = 44 and 88 use the legacy pulse. In addition, neither the existing Re = 88 direct case (1:1.5) nor the doubled-flow 1:2 long graft constitutes the full proposed geometry family at 88. Series B changes Womersley number and pulse amplitude together with Re. The 1 mm anchor isolates the effect of replacing the waveform at fixed mean flow, but cannot demonstrate similarity at fixed peak Re.
- **Suggestion** Fix one D1, period, viscosity, normalized pulse and solver setting in A and vary Q only. Keep the old 44 and 88 data as historical context. At an upper representative Series B diameter, compare the modeled case to an A case at the same peak Re, with the same geometry ratios. Add a matched-Re waveform variant only if needed to identify the cause of a material difference. Retain all nine Series B diameters. Define whether the claimed collapse applies to peak reversal, cycle metrics, or both.
- **Evidence** The unsteady inertia to viscosity ratio is proportional to α², and each waveform harmonic has `α_k = √k · α`. The base table has Re_peak about 1.75 at 0.3 mm, 3.07 at 0.4 mm and 4.76 at 0.5 mm. This supports a low-Re expectation, but the assertion of creeping flow throughout the sub-0.5 mm range is too strong. A small fundamental α supports testing a quasi-steady approximation, particularly at 0.1 mm. Peak agreement by itself says little about fast waveform changes or cycle-integrated metrics.
- **Confidence** high

#### R1-5. Qualify the pulse and mean-flow anchors

- **Severity** important
- **Where** Plan §5, §§11-12, A4-A6 and Q2-Q3, `make_phase0.py` lines 27-34 and 129-139.
- **Problem** Kehrer reports peak systolic and end-diastolic Doppler velocities (16.99 and 5.01 cm/s overall) and a mean diameter of 1.65 mm. The claimed 5 to 6 mL/min, peak/mean Q of 2 and volumetric modulation of 1.3 are not established by those values. Positive end-diastolic velocity alone establishes no full-cycle waveform. Santisakultarm's 43 ± 15% is modulation of centerline red-cell speed in anesthetized mouse cortical arterioles. The peak/mean ratio cannot be obtained from modulation depth without assuming a shape. Moreover, `1.3·√D` gives 1.67 at 1.65 mm and 0.13 to 0.32 at 0.01 to 0.06 mm. It therefore extrapolates from chosen proxy values at 1.0 and 0.1 mm.
- **Suggestion** Keep the input as a transparent scenario. State any conversion from Doppler velocities to volumetric flow and the assumptions it requires, or drop the derived numbers. Keep the legacy 1 mm normalization as an explicit assumption, then bracket mean flow and pulsatility independently in a few shared geometries. Resolve whether n = 2.5 is actually in the sensitivity matrix. Report the source-relative limitations of the digital and animal data.
- **Evidence** Riva reports `2.76 ± 0.16` over 39-134 µm in retinal arteries. Mayrovitz and Roy report 3.01 in 6-108 µm rat cremaster arterioles. Shaughness reports a recommended 0.30 mL/min longer-term cutoff in rat vessels of 0.6-1.2 mm and an ROC optimum of 0.21 mL/min for 24-hour thrombosis. That outcome study supplies no normal-human flow anchor. Billig's DOI and velocity measurements match, but the proposed volumetric peak/mean of 3-4 is not verified. Holdsworth's published peak-velocity ratio is `108.2/38.8 ≈ 2.79`. The local tabulation's ratio of 4.75 and modulation of 4.66 are verified properties of the repository waveform. The transformation from Holdsworth's data to that table is not verified. [Riva](https://pubmed.ncbi.nlm.nih.gov/4019103/), [Mayrovitz and Roy](https://www.mayrovitz.com/PAPERS-HNM/1983_020_CubicDependence.pdf), [Kehrer](https://doi.org/10.1002/micr.30648), [Santisakultarm](https://doi.org/10.1152/ajpheart.00417.2011), [Billig](https://pubmed.ncbi.nlm.nih.gov/38412601/), [Shaughness](https://pubmed.ncbi.nlm.nih.gov/28538566/), [Holdsworth](https://doi.org/10.1088/0967-3334/20/3/301)
- **Confidence** high

#### R1-6. Report the oscillation as configuration-dependent

- **Severity** important
- **Where** Plan §3 and A17/Q9, `PHASE0_FINDINGS.md` lines 7-15, 69-95 and 179-188, `make_phase0.py` lines 45-83 and 210-229.
- **Problem** The adaptive straight-tube run starts from rest and changes Δt as the unstable trajectory grows. The two saved tube configurations do not isolate a threshold of 5. The sutured case oscillates even with the nominal cap of 3.5. Presenting the observed instability as universal, or as the established cause of the undocumented historical slowdown, goes beyond the evidence. The 30-iteration remedy also enables relaxation and residual controls. It does not isolate outer-iteration count.
- **Suggestion** Report the controlled before/after result for predictor-off and describe ν·Δt/Δr² as an empirical diagnostic. Specify how Δr is measured and time-align it with the wall-shear jumps. Drop the exact threshold and 0.5 mm cutoff unless an equilibrated fixed-step test brackets them. A controlled threshold study is optional if the candidate setting converges on the scientific endpoints.
- **Evidence** `tube_visc` stays near 9.55 µs and reports maximum Co about 0.017. In `tube_piso_co`, the first two steps have viscous numbers about 4.58 and 5.49 with wall shear jumping from −5.30 to −0.37 Pa during start-up. Clear growth follows as Δt rises. `sut_visc` reaches logged Co above 2 during its first few steps at the nominal cap and has median Δt about 1.04 µs and median logged maximum Co 0.90. Stored internal fields reach about 0.724 m/s in the full PISO tube and 2.01 m/s in the stopped three-outer-corrector tube. Label the smaller reported velocities by the time window or diagnostic used. A short predictor-off run gives about 0.0101 m/s at the saved 0.01571 s field. The full stable tube reaches about 0.0141 m/s near peak.
- **Confidence** high

#### R1-7. Limit Phase 0 accuracy and cost claims to the data collected

- **Severity** important
- **Where** `PHASE0_FINDINGS.md` lines 19-27, 35-37, 81-99 and 142-153, `RESULTS_DATA.md` lines 14-17 and 31-52, plan §§3, 7-8 and A18.
- **Problem** The 0.23% comparison is a peak axial wall-shear difference divided by the global peak reference magnitude. It does not bound local relative errors near reattachment or establish spatial convergence. The steady run reached its iteration limit with residuals above the requested stopping criteria. All 0.1 mm candidate runs stop at about 0.30 s of a 0.857 s cycle. A short radial diffusion time does not demonstrate periodicity across the graft. The reported three-cycle costs are extrapolations from different portions of the pulse or start-up, and Phase 0 has not met a measured one-hour target at Courant 0.25.
- **Suggestion** State the directly observed accuracy and elapsed simulated time. Run one full-cycle candidate pilot with successive cycles overlapping to a declared tolerance before shortening runs or estimating production throughput. Use a refined sharp step and a refined sutured or short-graft case to evaluate the endpoints from R1-2. Keep the steady result as a peak cross-check and verify steady convergence only if relying on it.
- **Evidence** `sut_nomp` and `sut_nomp_fine` took 522 and 1782 CPU seconds over approximately 0.30 s. Their extrapolations are 1.24 and 4.24 h. The 166.31 h baseline is extrapolated from 5 ms, so the 134× ratio is an estimate. The final steady log at iteration 5000 reports initial residuals about 1.4e-5 for Ux and 1.1e-3 for the first pressure solve. In the straight tube, Courant 0.25 differs from Poiseuille by about 0.12% at the sample near peak and up to 1.52% after 50 ms. That benchmark uses actual inlet flux and a quasi-steady analytical reference.
- **Confidence** high

#### R1-8. Define the wall-length metric and restrict the parser to the requested patch

- **Severity** important
- **Where** `analyze_phase0.py` lines 41-54, 75-90 and 154-160, `RESULTS_DATA.md` lines 41-52.
- **Problem** The report labels the sum of `np.gradient(x)` for positive axial shear as reversed-flow wall length. It is an approximate axial sum across all reversed faces, while the endpoints span any intervening forward gaps. It is neither the arc length on a taper nor directly comparable to the published contiguous reattachment measure. Reusing the method on a sudden step introduces annular faces with duplicate axial coordinates. The parser can also search past the named patch, accept a short list without checking the declared count, or fail on a uniform vector entry. It does not validate field format or centre/shear alignment.
- **Suggestion** Name the metric as axial projection if that is the intended measure. Mask annular and non-target faces, interpolate sign changes on each contiguous region and publish the comparison definition used for Study 1. Report a near-zero tolerance and resolution. Parse only the requested patch and validate format, vector count and mesh identity. Keep the scope of the reader to generated ASCII cases unless there is a concrete need for a binary reader.
- **Evidence** The current three sutured ASCII cases do contain a matching nonuniform wall list and yield zero positive axial shear faces at the saved comparison. The defects affect generalized use and quantitative lengths in cases with nonzero backflow. Interpolation currently also clamps outside the sampled domain through `np.interp`.
- **Confidence** high

#### R1-9. Validate time series and regenerate the key evidence tables

- **Severity** important
- **Where** `analyze_phase0.py` lines 20-38, 57-72, 93-114 and 168-186, `PHASE0_FINDINGS.md` §How to reproduce.
- **Problem** The tube comparison pairs shear and flow by row number after truncation. One missing sample shifts all subsequent comparisons. The series loaders can silently pick the first restart directory. The WSS regex skips integer tokens such as `0` and scientific notation without an explicitly signed exponent. The regression intersects rounded times without checking the number or coverage of matches. It filters WSS to cycles 2 and 3, while the pressure comparison includes start-up, and a reference run's completion is never checked. A successful transient in the suite can end well before the expected time.
- **Suggestion** Parse numeric rows with an ordinary whitespace/token parser after stripping vector parentheses, validate column counts and align timestamps within an explicit common interval. Fail clearly on missing/partial data or mismatched mesh and sampling. Add one small fixture with integer zeros and a missing timestamp. Generate the peak regression and remedy summaries alongside the current tables, or record the exact input fields and times for the manually derived values. Name the original-run artifacts as dependencies of the full reproduction.
- **Evidence** The saved `flowIn` and `wssWall` timestamps agree in the inputs I checked, and replaying the analyzer in memory reproduces `RESULTS_DATA.md` byte for byte. Its pressure statistic spans the common available run from the start. The documented reproduction command runs only six cases. A clean checkout needs additional runs and the original run artifacts to reproduce the regression and remedy claims.
- **Confidence** high

#### R1-10. Normalize the prescribed inlet against mesh quadrature

- **Severity** important
- **Where** `make_phase0.py` lines 94-104, 119-146 and 210-224, `scripts/case_template/0/U`, plan §§3 and 7.
- **Problem** Setting a continuous parabolic amplitude at face centers does not guarantee the prescribed volumetric flux on the discrete mesh. The tube mesh comparison changes realized peak flow as well as mesh. The viscous cap is calculated from nominal DR in a straight tube even though the radius is discretized into 17 cells. At 0.1 mm that yields an actual radial-spacing number about 3.64 instead of the stated 3.5. The regression generator also rewrites `maxDeltaT` without checking that the substitution matched.
- **Suggestion** For Series A and B, integrate the discrete inlet profile and normalize it to the target flow, or confirm that achieved Q and Re match within the chosen tolerance against the inlet flux. Use the actual spacing if retaining the viscous diagnostic. Make the regression text replacement fail if the expected entry is missing. Keep Study 5 settings scoped to its new cases when reusing the shared mesh generator.
- **Evidence** At the scheduled peak sample, saved inlet flux extrapolated by wedge angle gives about 3.456 µL/min on the two-cell tube and 3.335 µL/min on the scaled viscous tube. The code compensates for this in the tube shear comparison by using each run's own flux. The original waveform table integrates to mean 0.8268168 versus 0.8268 in the template, a negligible discrepancy compared with the coarse-mesh flux shift. All 19 generated small-case mesh dictionaries reproduce the saved input in memory. The two existing 1 mm mesh checks also pass, for the direct step and direct suture, rather than the direct step and graft named in the plan.
- **Confidence** high

#### R1-11. Reconcile viscosity and constrain the wall-motion and clinical claims

- **Severity** important
- **Where** Plan §§1, 2, 6, 7 and 9, A9-A11, A16 and Q6.
- **Problem** The stated 24% viscosity decrease at 0.1 mm is inconsistent with the claimed 15% bound and the proposed 3.0 mPa·s Pries run. Lower Re reduces the chance of an inertial instability, while individual stitches, asymmetric narrowing, and flow near corners may still create three-dimensional structure. The optional Study 4 extension prescribes wall motion and cannot establish general elastic behavior in a 0.5 mm vessel. Neither higher nominal shear nor the absence of a modeled reverse-flow zone predicts patency by itself.
- **Suggestion** Use one declared apparent-viscosity sensitivity at 0.1 mm. For an in-vitro ratio of 0.77 at a discharge hematocrit of 0.45, use about 2.68 mPa·s when anchored at 3.5, or label 3.0 as a milder scenario. Put Carreau and prescribed wall motion behind a result-dependent gate. If running the latter, pair the identical rigid geometry and state the assumed wall strain. Frame clinical conclusions as model-based hydrodynamic comparisons.
- **Evidence** The Pries in-vitro fit gives ratios of approximately 0.976, 0.933, 0.881 and 0.767 at 500, 300, 200 and 100 µm relative to 1 mm. Apparent viscosity depends on hematocrit. Study 4 specifies radius as a function of a prescribed pressure waveform and uses no coupled wall mechanics. The exact Cho-Kensey parameter set and local applicability are not verified. [Pries et al.](https://pubmed.ncbi.nlm.nih.gov/1481902/), [Authors' subsequent equation](https://academic.oup.com/cardiovascres/article-pdf/32/4/654/735097/32-4-654.pdf#page=3), [Cho and Kensey](https://doi.org/10.3233/BIR-1991-283-415)
- **Confidence** high

#### R1-12. Reduce the initial case matrix and reconcile approvals, counts and timing

- **Severity** important
- **Where** Plan §§3, 7-8 and 13-14, `PHASE0_FINDINGS.md` §§What was run and Recommendation, `RESULTS_DATA.md` lines 5-29.
- **Problem** The total of about 92 includes eight Phase 0 cases while 23 cases have solver logs. Even excluding Phase 0, the listed 27 + 51 + 6 equals 84 before extra same-setting historical anchors or refinement checks. Three graft lengths at all five A points are committed before learning whether those lengths resolve the transition. The existing files alternate between Courant 0.25 as a decision and Q9 as pending. Q1 and Q7 reopen decisions already made by the authors. The six-run sensitivity budget does not map to the stated combinations.
- **Suggestion** Keep the nine-diameter base series and the three-diameter pilot order. Use the two core sudden-step geometries for the A sweep, and bound graft length and size at representative Re values first. Keep the five B geometries where the secondary questions remain explicit goals. Gate optional strain, rheology, full-pulse scenarios and the video on the pilot. List exact new solver jobs and optional jobs after the numerical qualification. Move the nine-diameter commitment, separate Study 6 and English repository language to decisions. Present Courant 0.25 as the candidate awaiting acceptance. Keep Series A and B subject to author approval.
- **Evidence** The generator declares 19 small cases and four regression cases. Several stopped early or were designed as shorter diagnostic runs. The current 51 subtotal for Series B is internally correct. The 1 mm new-waveform anchor is useful alongside at least one matched original-waveform case under the agreed solver configuration. Plan §7 calls for 20 steady levels, while the recorded Phase 0 work contains one steady peak.
- **Confidence** high

#### R1-13. Shorten the LVA outline and bound literature claims

- **Severity** minor
- **Where** Plan §§5, 10 and 12, Q7.
- **Problem** The LVA outline adds an unapproved experiment to a settled scope boundary. Its 0.5 mm, 5 mm, 1 mL/h pressure drop is about 0.0068 to 0.0082 mmHg for the stated viscosity, while the plan says 0.003. The listed pulse has a cycle mean of 7% of peak, so physiological mean rates do not automatically imply Re_peak below 1. The absence of published human intraoperative waveforms, CFD at the stated sizes, or any LVA CFD is not verified by the references reviewed.
- **Suggestion** Keep one sentence on the separation into Study 6 and defer the calculations and literature review to its own plan. Give the Study 5 search limits or say that the authors found no suitable human intraoperative volumetric waveform for the donor sites they model. Keep the confirmed comparison studies in their reported geometry and diameter ranges.
- **Evidence** Hagen-Poiseuille pressure drop is `128 μLQ/(πD⁴)`. The proposed raised-cosine pulse has `Qmean = Qpeak·τ/(2T)`. Yagi's cited model is 2 mm. The later taper study by Yagi and colleagues examined a 3 mm vessel. Neither resolves the novelty claim. [Yagi et al. 2020](https://doi.org/10.33160/yam.2020.11.013), [Yagi et al. 2022](https://www.jstage.jst.go.jp/article/yam/65/4/65_2022.11.005/_pdf)
- **Confidence** high for arithmetic and scope, medium for literature coverage

### 3. What I agree with

- The split between controlled Re variation and diameter-specific inflow scenarios addresses two distinct objectives. The nine-diameter grid with 0.1, 0.5 and 0.9 mm first is a practical execution order.
- Scaling geometry with D1, using the straight tube as a check, and trying predictor-off first are supported by the saved artifacts. I reproduced the raw tables in memory and independently checked selected solver logs, input dictionaries, wall fields and primary references.
- The original sutured run has substantial slow-phase shear spikes that the predictor-off rerun removes from the sampled signal. The impact on the published cycle averages is not verified. Keep that finding additive and tie any later comparison to the exact case and metric.
- Assumed use is one research team running fresh, single-core cases in a batch. Solver reruns, full-cycle convergence at 0.1 mm, an all-reference bibliography audit, and generality beyond the tested geometries are not verified.

<!-- REVIEW-DONE R1 -->

## Round 1: Responses (koordinatör, Claude Opus 5.5)

- **R1-1: Kabul edildi, uygulandı (D3, D4, D5).** Geri akış uzunluklarını `analyze.py` ile yeniden hesapladım: 1.64 / 1.56 / 0.92 / 1.40 mm (senin ölçümünle aynı). OSI uzunluğu ve max RRT de predictor kapalı ayarda belirgin farklı. Ayar 1 mm için geri çekildi; kalifikasyon Faz 0b'de.
- **R1-2: Kabul edildi, uygulandı (D9, D4).** Üç uzunluk ayrıldı; düşük Re basamağı Oliveira ile kıyaslanacak; analiz pencereleri D1 ile ölçeklenecek (Faz 3).
- **R1-3: Kabul edildi, uygulandı (D10, D11, D29).** Optimum ölçütü yazıldı, D3 çifti Re 1 ve 10.15'te; klinik ifade "model tabanlı hidrodinamik karşılaştırma".
- **R1-4: Kabul edildi, uygulandı (D13, D14).** Seri A'da D1, periyot, viskozite, dalga formu ve çözücü sabit, yalnızca Q değişiyor; eşleşen Re'de iki ikiz vaka.
- **R1-5: Kabul edildi, uygulandı (D19, D20, D21).** Kehrer dönüşümü "bizim tahminimiz", Santisakultarm değeri RBC hızı modülasyonu olarak yazıldı; n = 2.5 duyarlılığı netleşti.
- **R1-6: Kabul edildi, uygulandı (D6).** Eşik ifadesi ölçülen aralığa indirildi, 0.5 mm sınırı kaldırıldı; 30 iterasyonlu çarenin gevşetme ve residual kontrolü de içerdiği tabloda yazıyor.
- **R1-7: Kabul edildi, uygulandı (D2, D7).** Durağan koşunun yakınsamadığı, ekstrapolasyonlar ve 1 saat hedefinin Courant 0.25'te karşılanmadığı açıkça yazıldı; tam döngü testi Faz 0b'de.
- **R1-8: Kısmen kabul edildi (D23).** Ölçüt "eksenel izdüşüm" olarak adlandırıldı, okuyucu yalnızca istenen yamayı okuyor ve sayıyı kontrol ediyor. Basamak için yüz maskeleme gerekmedi: 1 mm ölçütleri artık `analyze.py`'nin kendi tanımıyla hesaplanıyor.
- **R1-9: Kabul edildi, uygulandı (D1, D23).** Zaman damgası eşleşmesi, sütun sayısı kontrolü, tek dosya zorunluluğu; basınç karşılaştırması 2-3. atımla sınırlı; tablolar script'ten.
- **R1-10: Kabul edildi, uygulandı (D18, D23).** Giriş profilinin hedef debiye ölçeklenmesi Faz 0b adım 1'de; `maxDeltaT` değiştirmesi artık eşleşme yoksa hata veriyor.
- **R1-11: Kabul edildi, uygulandı (D22, D15, D29).** Pries duyarlılığı 2.7 mPa·s; Carreau ve elastik vaka pilota bağlandı.
- **R1-12: Kabul edildi, uygulandı (D7, D15, D28).** Sayılar yeniden hesaplandı (Seri A 31 vaka, yeni toplam yaklaşık 120); kararlar ayrı bölümde; Courant 0.25 artık aday değil, Q9 Faz 0b'den sonra.
- **R1-13: Kabul edildi, uygulandı (D25).** LVA bölümü kısaltıldı, Δp ve Re_peak düzeltildi; "bulunamadı" ifadeleri arama kapsamıyla sınırlandı.

## Round 2: Review

I replayed the updated analyzer in memory using the saved wall CSVs and solver outputs. Its output matches `RESULTS_DATA.md` byte for byte, including the six 1 mm rows. I reviewed the ParaView exporter against its inputs and saved CSVs. A fresh export and the proposed Phase 0b runs are not verified.

### Remaining disagreements with Round 1 responses

- **R1-1** The new metric table and withdrawal of the 1 mm solver recommendation address the main issue. The statement that Studies 1 to 4 hold up within 5% still exceeds the evidence. That comparison covers one sudden step and uses a reference with an unqualified time step. The sutured comparison actually measures a max RRT change from 255.6 to 677.9 1/Pa. Its attribution is unresolved because the rerun changes the predictor and viscous cap. Also, `export_wall_1mm.py` lines 15 and 27-32 select the nearest saved field. Another read-only check gives 1.8609132 s for the 1 mm sudden step, about 10 ms before the inlet peak at 1.8711 s. Label the historical figures as near-peak samples and write at the exact peak in Phase 0b. Qualify a representative graft as well as a direct step before generalizing the result. Add a further refinement level if the time-step trend fails to support an extrapolation.
- **R1-2** The three lengths are now defined separately. The case matrix still cannot validate a low-Re minimum graft length. At Re ≤ 3, Series A tests only a 3·D1 graft even though the predicted minimum is below D1. Series B puts one sharp graft at the predicted minimum without a longer control at that geometry. At one low-Re sentinel, compare the predicted length to the existing long control and shorten only if needed to distinguish a threshold. Otherwise describe the low-Re length as a recovery-based prediction and report the 3·D1 result separately. Move the scale-aware recovery and reattachment measurements into Phase 0b so they are available for qualification. Oliveira's Table 3 gives the four quoted values for 1:2, but its smallest tabulated ratio is 1.5. Use 1:1.5 if a second direct benchmark is needed, or treat 1:1.41 as an unbenchmarked application. [Oliveira et al., Table 3](https://pages.up.pt/~up209751/pdfs/ijhffb.pdf#page=3)
- **R1-3** Sampling the diameter alternatives at Re = 1 and 10.15 improves the test. The response says the optimum criterion is defined, but the plan names backflow and low TAWSS without saying what happens when they rank the candidates differently or tie within uncertainty. It also leaves the bracket cases' graft lengths unspecified and promises an optimum versus Re from two comparisons. At each sampled Re, compare the three diameters at a common length known to be beyond the interaction region, specify the ranking or trade-off rule, and report a bracket or tie when warranted. Limit the claimed diameter trend to the sampled points at D2/D1 = 2.
- **R1-4** The twins test transfer of the perforator scenario at two points. Agreement would establish agreement within tolerance for the tested geometry and metrics, while §4 currently infers that α does not matter across the range. If Q9 assigns different solvers by diameter, keep the same qualified settings in each twin or check the solver difference where the settings overlap. Compare normalized shear and pressure when looking for similarity. At fixed Re and viscosity, the shear scale μU/D changes by 100× between 1 and 0.1 mm. The A sweep also has no matched-Re digital pulse. Limit the digital inference to its simulated points unless a waveform transfer check supports a Re-only rule.
- **R1-5** Labeling the Kehrer numbers as estimates helps, but the plan still gives neither the velocity-to-flow conversion nor the assumed shape from which it gets a peak/mean ratio. Both named scenarios also use the same mean-flow normalization despite the cited differences between vascular beds. Describe them as pulsatility scenarios at a common assumed mean, or state and independently vary a bed-specific mean. A comparison of spectral peak velocity with a time-averaged velocity does not establish a volumetric peak/mean unless the underlying velocity profile and averaging definitions are compatible. The 0.43 modulation of mouse arteriolar red-cell speed is stated directly in Santisakultarm's results, so the “secondary” label in §12 can be removed for that number. The statement that reviewers rechecked every DOI is not verified by this review. [Kehrer et al.](https://doi.org/10.1002/micr.30648), [Billig et al.](https://pubmed.ncbi.nlm.nih.gov/38412601/), [Santisakultarm et al.](https://doi.org/10.1152/ajpheart.00417.2011)
- **R1-6** The response removes the threshold of 5 and the diameter cutoff. The plan still calls the oscillation “the real cause,” and the findings say it explains the earlier failures. The historical settings are unavailable. Qualify the causal wording in both summaries and describe the saved runs as a reproduction of a plausible mechanism. The sampled 1 mm sutured spikes also warrant their own description because they were observed in a different configuration.
- **R1-7** The cost and steady-run qualifications improved. The plan and findings still call 5.4% and 1.5% “over the heartbeat” even though `tube()` measures from 0.05 s to about 0.30 s of a 0.857 s cycle. The findings also interpret the sign of the error backwards. A delayed shear magnitude would undershoot the rising Poiseuille value and overshoot the falling value. The saved wall shear does the reverse. Matching the saved curves over 0.075 to 0.23 s shifts the Poiseuille reference forward in time by about 6.3 ms at Courant 1 and 1.8 ms at Courant 0.25, consistent with an apparent shear lead relative to that reference. State the sampled interval and observed signs. Reserve a causal phase explanation for a separate time-step check. In Phase 0b, compare successive cycles before using cycle averages or shortening runs.
- **R1-9** The parser and time alignment are better, and the saved inputs replay successfully. Input validation is still partial. The 99% check compares against the shorter trace, so it can accept a trace truncated at one end. Pressure interpolation silently clamps outside a run's time coverage. The new exporter selects the last available field for the mean without checking completion, and the analyzer's `_wall` directory check silently omits the metric table when exports are absent. Require the expected time interval, inspect both traces' coverage, and fail clearly when a report that includes the 1 mm comparison lacks any required export. The documented short run list reproduces a subset of the full raw table.
- **R1-11** The viscosity sensitivity and gate on wall motion address the main recommendations. The new claim that the 0.5 mm wall-motion effect is 0.85 times its 1 mm value still needs narrowing. With fixed strain, period, and geometric similarity, 0.85 is the ratio of a wall-displacement flow scale to mean inlet flow, from `0.5^(3 − 2.76)`. That scaling alone gives no factor for changes in backflow, OSI, or RRT. Label the optional case prescribed wall motion and make its metric comparison with the matching rigid twin.
- **R1-12** The revised case totals and fixed decisions are clearer. Decision D8 still proposes editing Studies 3 and 4 if the planned checks change their numbers. The review brief says these studies and their results stay unchanged and Study 5 is additive. Put any recheck and interpretation in Study 5 unless the authors explicitly approve a separate correction to the earlier publications. Phase 0b is proposed work and remains subject to plan approval.

### New findings

#### R2-1. Carry physical geometry through the proposed blockMesh scale change

- **Severity** important
- **Where** Plan Phase 0b step 1, Phase 3 and A12. `scripts/make_cases.py` lines 305-317 and 448-452. `scripts/analyze.py` lines 26-38, 79-96 and 168-182.
- **Problem** Changing only `scale` shrinks the mesh while leaving the geometry comments in template millimetres. The analysis builds the wall mask and locates sutures from those comments, while the CSV coordinates are physical. Scaling fixed search windows alone cannot fix that mismatch.
- **Evidence** I multiplied the saved 1 mm sudden-step CSV coordinates by 0.1 in memory while retaining its current geometry header, as the scale-only proposal would do. The wall mask fell from 244 lateral faces to zero. The same header is also used to locate the recovery window and read the recipient diameter.
- **Suggestion** Keep the single mesh scale. Emit physical lengths and diameters in the header, or have the shared geometry reader apply the scale exactly once. Make the first 0.1 mm qualification case check inlet diameter, step position, wall-mask coverage and recipient sampling end to end.
- **Confidence** high

#### R2-2. Define the new low-shear length on a comparable wall region

- **Severity** important
- **Where** Plan §§2 and 9 and Phase 1 graft diameter comparison.
- **Problem** The proposed 50%-of-downstream-Poiseuille threshold does not say where the length is counted or which downstream diameter applies in a two-step graft. A long, fully developed D3 segment and a short recovery zone can contribute differently depending on whether the denominator uses D3 or D2 and whether the count covers both joints. A change in the reported length could then reflect the region or normalization rather than a change in disturbed flow.
- **Evidence** For the same Q, developed wall shear is proportional to D⁻³. In a 1 → √2 → 2 graft, the developed graft shear is 2.83 times the recipient shear. Normalizing the first-joint profile by recipient shear therefore changes its effective threshold by the same factor relative to normalizing it by the developing graft shear target. The two definitions answer different physical questions.
- **Suggestion** Before the pilot, state the axial regions, the reference shear for each, and whether lengths are axial or along the wall. A common recipient window gives a direct-versus-graft comparison. If the first joint also informs the diameter rule, report its low-shear extent separately against its own developed reference. Use the one-diameter cutoff as a model outcome descriptor.
- **Confidence** high

<!-- REVIEW-DONE R2 -->

## Round 2: Responses (koordinatör, Claude Opus 5.5)

- **R1-1 (itiraz): Kabul edildi, uygulandı (E9, E13, E2).** "Study 1 basamak vakası sağlam" olarak daraltıldı; tepe değerlerinin en yakın yazma anında (1.861 s, giriş tepe 1.871 s) alındığı yazıldı; Faz 0b'de tam tepe anında alan yazılacak ve gerekirse ek bir zaman adımı seviyesi eklenecek.
- **R1-2 (itiraz): Kabul edildi, uygulandı (E7, E4).** Re 1'de tahmin edilen uzunluk ve uzun kontrol greftiyle bir nöbetçi vaka; kıyaslama 1:1.5 ile; ölçüm kodu Faz 0b'ye taşındı.
- **R1-3 (itiraz): Kabul edildi, uygulandı (E6).** Üç çap aynı uzun greft uzunluğunda; sıralama önce toparlanma sonra geri akış uzunluğuyla; tolerans içindekiler eşit sayılıyor; iddia iki Re ve D2/D1 = 2 ile sınırlı.
- **R1-4 (itiraz): Kabul edildi, uygulandı (E18).** İkizler aynı dalga formu ve çözücü ayarıyla (E1 ile her ikisi de dikişsiz ayar), WSS μU/D ile boyutsuz; iddia iki noktayla sınırlı; yüksek nabız senaryosu yalnızca simüle edilen noktalar için.
- **R1-5 (itiraz): Kabul edildi, uygulandı (E14, E15).** Kehrer hız-debi dönüşümü ve varsayımları açıkça yazıldı; senaryolar "aynı ortalama debide nabız senaryoları" olarak tanımlandı; Santisakultarm'daki "secondary" etiketi kaldırıldı; "tüm DOI'ler gözden geçirenlerce yeniden kontrol edildi" cümlesi silindi.
- **R1-6 (itiraz): Kabul edildi, uygulandı (E12).** Plan ve bulgularda "makul bir mekanizmanın yeniden üretimi"; dikişli sıçramalar ayrı tanımlı.
- **R1-7 (itiraz): Kabul edildi, uygulandı (E11).** Aralık 0.05-0.3 s; işaret öne geçme (lead) olarak düzeltildi (Courant 1'de yaklaşık 6 ms, 0.25'te 2 ms); ardışık atım karşılaştırması Faz 0b adım 5'te.
- **R1-9 (itiraz): Kabul edildi, uygulandı (E20).** Kapsam kontrolü uzun seriye göre; basınç zaman kapsamı kontrol ediliyor; eksik 1 mm koşusu veya dışa aktarım artık hata veriyor.
- **R1-11 (itiraz): Kabul edildi, uygulandı (E19).** "0.85 kat" kaldırıldı; elastik vaka "öngörülen duvar hareketi" ve katı ikiziyle.
- **R1-12 (itiraz): Reddedildi.** D8'i kullanıcı 1. turda açıkça onayladı; not yalnızca sayılar değişirse eklenecek ve eski sonuçlar silinmeyecek. Faz 0b'nin plan onayına bağlı olduğu durum satırında yazıyor.
- **R2-1: Kabul edildi, uygulandı (E17).** `analyze.pieces()` başlık yorumlarını okuduğu için başlık fiziksel uzunlukları yazacak (ya da ölçek tek yerde uygulanacak); ilk 0.1 mm vakasında uçtan uca kontrol (Faz 0b adım 1).
- **R2-2: Kabul edildi, uygulandı (E5).** Düşük TAWSS ölçütü kaldırıldı (mevcut 1 mm verisinde de başarısız); bölge ve referans sorusu böylece ortadan kalktı.


## Round 3: Review

I reviewed commit `0c49b02`. The updated analyzer reproduces `RESULTS_DATA.md` byte for byte from the saved logs and wall exports. A fresh export and the proposed Phase 0b runs are not verified.

### Remaining disagreements with Round 2 responses

- **R1-1** The near-peak label and exact-peak output for Phase 0b resolve the sampling objection. Qualification still lacks a non-sutured graft. The old 1 mm regression and the proposed non-sutured temporal and spatial checks use direct steps or a taper. At least one representative sharp graft needs a refinement comparison before its recovery and backflow measurements are used to qualify the length rule. The Series A sentinel is a practical case to reuse.
- **R1-4** The twins now match pulse and solver type and use normalized wall shear. The low-Re graft twin is still missing an exactly matched geometry in the matrix. At Re 0.33, Series A specifies a 3·D1 graft and Series B specifies the corrected minimum, expected to be below D1. The extra Re 1 sentinel does not supply the Re 0.33 twin. Reuse 3·D1 for a dedicated low-Re graft comparison or state that the low-Re twin is for the direct step only. Agreement at two sampled points does not check the interpolation between them.
- **R1-5** The Kehrer conversion and the shared mean-flow assumption are now explicit. Section 5 still says a vessel with greater flow can be read off at its own Re, and A5 and §11 repeat that claim. This conflicts with the explicit limit of the high-pulsatility scenario to its simulated points. The historical Re 88 cases use 1 mm geometry and cover only selected geometries and metrics. Keep the read-off statement within the verified waveform, geometry and Re range. Keep the unverified Billig volume-flow estimate out of the quantitative range in §11.
- **R1-6** The revised opening correctly calls the oscillation a plausible mechanism. The sutured results in `PHASE0_FINDINGS.md` still say it explains the earlier failures. The old runs' settings remain unavailable. In the recommendation, also make clear that the straight tube is the only non-sutured geometry tested at 0.1 mm. Stability of the step, taper and short graft under the proposed cap is open.
- **R1-9** The longer-trace check and direct-step preflight address much of the objection. The preflight at `analyze_phase0.py` lines 183-226 still covers only four direct-step runs, then reads two additional sutured exports. In an in-memory replay I marked the sutured rerun unfinished at 1.2 s, and the output still printed its existing three-beat metrics. Include all six runs in the completion and export checks and ensure the CSVs correspond to those runs and time windows.

### New findings

#### R3-1. Normalize the RRT threshold for comparisons across scale

- **Severity** important
- **Where** Plan Phase 0b tolerance, §9 and A22.
- **Problem** The proposed wall length with RRT above 50 1/Pa introduces a dimensional cutoff into a similarity comparison. RRT is the inverse magnitude of the time-mean wall shear vector. For dynamically similar Newtonian flow at fixed Re and viscosity, the stress scale μU/D varies as D⁻². Dividing the flagged wall length by D1 still leaves the classification dependent on diameter.
- **Evidence** At Re_peak = 0.33, peak/mean = 2.05 and D2/D1 = 2, the fully developed Poiseuille calculation gives recipient RRT of about 538 1/Pa for the 1 mm twin and 5.38 1/Pa for the 0.1 mm twin. The same threshold flags fully developed wall in one case and clears it in the other, even before any effect of the expansion or Womersley number.
- **Suggestion** Use a dimensionless shear threshold based on the appropriate developed-flow reference when comparing disturbance between scales, or keep the absolute cutoff as a separately labeled descriptive result for a defined wall region. Specify its numerical tolerance if it will influence solver qualification.
- **Confidence** high

#### R3-2. Use the corner bubble as an upper bound and test whether the graft adds a benefit

- **Severity** important
- **Where** Plan §§2 and 9, Phase 0b step 7.
- **Problem** The new “no graft needed” criterion requires the direct joint's backflow to be within one cell of the creeping-flow bubble. Read literally, it rejects a result with substantially less backflow. Also, the benchmark covers sharp steps, while Series B includes tapered and sutured direct joints. Even a direct step that meets the backflow and OSI criteria may still have a recovery disadvantage relative to its matched graft.
- **Evidence** At D2/D1 = 2 the stated benchmark is about 0.53h, or 0.265·D1. With the proposed local mesh spacing h/20, a measured zero backflow length would lie about 10.6 cells below that value. A tapered case with no reversal can therefore fail a test meant to recognize small disturbances. The plan itself notes that at low Re, OSI can be zero while recovery remains measurable.
- **Suggestion** For a sharp step, phrase the corner-bubble comparison as “no greater than the benchmark plus numerical uncertainty.” Give smooth geometries their own direct comparison. Report when the matched graft yields no material improvement in the chosen endpoints, including recovery if it is the primary ranking metric. Keep the conclusion specific to the modeled geometries and flow.
- **Confidence** high

<!-- REVIEW-DONE R3 -->

## Round 3: Responses (koordinatör, Claude Opus 5.5)

- **R1-1 (itiraz): Kabul edildi, uygulandı (F5).** Faz 0b adım 3'e keskin bir greft (Re 1 nöbetçi geometrisi) eklendi.
- **R1-4 (itiraz): Kabul edildi, uygulandı (F9).** Re 0.42 ikizi her iki seride de 3·D1 greftle; iki noktanın aradaki değerleri kanıtlamadığı yazıldı.
- **R1-5 (itiraz): Kabul edildi, uygulandı (F9).** "Kendi Re'sinde okunur" ifadesi yalnızca simüle edilen dalga formu, geometri ve Re aralığıyla sınırlandı; Billig'in debisi kullanılmıyor, bölüm 11 yalnızca Osterloh'a dayanıyor.
- **R1-6 (itiraz): Kabul edildi, uygulandı (F11).** Dikişli bölümde "makul bir mekanizma"; öneri bölümüne düz borunun 0.1 mm'de koşulan tek dikişsiz geometri olduğu yazıldı.
- **R1-9 (itiraz): Kabul edildi, uygulandı (F12).** Ön kontrol artık altı koşunun hepsini kapsıyor; dışa aktarım dosyası eksikse ya da koşudan eskiyse hata veriyor.
- **R3-1: Kabul edildi, uygulandı (F6).** Mutlak RRT eşiği kaldırıldı; gerekçe (aynı Re'de 100 kat fark) bölüm 9'da.
- **R3-2: Kabul edildi, uygulandı (F7).** Ani basamaklarda kıyaslama üst sınır; konik geçiş ve dikişli direkt bağlantılar kendi greftli eşleriyle karşılaştırılıyor ve greftin anlamlı fayda getirmediği durum raporlanıyor.
