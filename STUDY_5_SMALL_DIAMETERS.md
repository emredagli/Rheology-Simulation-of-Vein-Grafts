# Study 5: do the graft rules hold for 0.1 to 0.9 mm vessels?

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · **Study 5: small diameters**

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Fable 5.2** (Anthropic) in Claude Code, under the author's direction.

## Summary for clinicians

- **Question:** Studies 1 to 4 used a 1 mm donor artery. Do their two rules for a vein
  graft, diameter D3 = √(D1·D2) and minimum length L_min, also hold for donor vessels of
  0.1 to 0.9 mm (perforators, supermicrosurgery), and is a graft needed there at all?
- **What was simulated:** 248 cases. Donor diameters from 0.1 to 1 mm in steps of 0.1 mm,
  always joined to a vessel twice as large (the mismatch the surgeon named as usual). For
  each diameter: an abrupt step, a graft, a 7° wedge-excision taper, a hand-sewn joint and
  a hand-sewn joint with a graft. The blood flow falls with the vessel size as measured in
  small human arteries, with a gentle perforator-type pulse and, at three diameters, a
  strongly pulsatile one.
- **The result belongs to the flow, not to the millimetre.** What decides is mainly the
  Reynolds number at the peak of the pulse (Re_peak). In the hand-sewn 1:2 joints of this
  study there is no backflow at any stored moment of the heartbeat and no oscillating
  shear **up to Re_peak about 10** (0.6 mm). At Re_peak 13 to 16 a short backflow appears
  around the peak, and from Re_peak about 20 the picture is that of the 1 mm studies.
  A 1 mm vessel at the same Re_peak 10 agrees (no backflow) once the time step is fine
  enough. The boundary lies between the simulated points 10 and 13, so "about 10" is not
  a sharp number.
- **In millimetres, with the flow assumed here:** no disturbed flow up to a 0.6 mm donor,
  borderline at 0.7 and 0.8 mm, a graft or taper useful from 0.9 mm. With the strong
  pulse a short backflow was already found at 0.5 mm. If a vessel carries twice the
  assumed flow, the same Re_peak is reached at about two thirds of the diameter (0.6 mm
  becomes about 0.4 mm); this is arithmetic and was not simulated, and it may apply to
  digital arteries. The flow in such vessels has not been measured in the surgical
  setting.
- **Smaller vessels tolerate a mismatch better,** which agrees with the surgeon's
  experience.
- **Where a graft is useful, both rules hold.** A sewn graft of √(D1·D2) removed the
  oscillating shear in every case and shortened the backflow at peak flow by 80 to 100 %. A short
  backflow can remain (at 0.9 mm with the strong pulse 0.27 D1 at the peak and 0.50 D1 at
  its largest). The length rule keeps its form; below about 0.6 mm it gives less than half
  a diameter, so the shortest graft that can be sewn in the model (2 to 3 diameters) is
  long enough.
- **A graft is not always better.** Up to 0.6 mm a hand-sewn direct joint has no backflow,
  while an ideal graft with sharp ends has two small backflow zones. The surgeon uses a
  graft above a ratio of 1.5 also at these sizes; the model gives no flow reason for it at
  a ratio of 2 below Re_peak 10, but it does not model thrombosis, spasm or tension.
- **A 7° taper (wedge excision) has no backflow and no oscillating shear at any size,** as
  in Study 2.
- **The suture line decides.** At the 0.7 mm boundary a joint without narrowing has no
  backflow at all, and one narrowed by 25 % has a backflow of 0.7 diameters with
  oscillating shear. The narrowing also sets the shear rate at the wall.

## Contents

- [Summary for clinicians](#summary-for-clinicians)
- [Terms](#terms)
- [Why the vessel size matters](#why-the-vessel-size-matters)
- [What was simulated](#what-was-simulated)
- [Results against diameter](#results-against-diameter)
- [When is a graft not needed?](#when-is-a-graft-not-needed)
- [Does D3 = √(D1·D2) hold?](#does-d3--d1d2-hold)
- [Does the length rule hold?](#does-the-length-rule-hold)
- [Is the Reynolds number enough?](#is-the-reynolds-number-enough)
- [Sensitivity](#sensitivity)
- [Clinical meaning](#clinical-meaning)
- [Deviations from the plan](#deviations-from-the-plan)
- [Limitations](#limitations)
- [Numerical notes](#numerical-notes)
- [How to reproduce](#how-to-reproduce)
- [References](#references)

---

## Terms

- **D1, D2, D3, L:** donor diameter, recipient diameter (here always 2·D1), vein graft
  diameter (√(D1·D2) = 1.41·D1), graft length. Lengths are axial and in units of D1 unless
  a unit is written.
- **Re_peak:** Reynolds number at the peak of the pulse, built with D1. It compares the
  inertia of the blood with its viscosity. At 1 mm with the flow of Studies 1 to 4 it is
  44; in a 0.1 mm vessel it is below 1.
- **Creeping flow:** flow at Re well below 1, where viscosity dominates. Behind a step a
  small backflow zone still exists, but its size no longer depends on the flow rate.
- **Backflow at peak:** wall length on which the blood near the wall runs backwards at the
  moment of peak flow. Behind a sharp step it is the distance to the last reattachment
  point; on tapers and sewn walls it is the total reversed length.
- **Largest backflow in the heartbeat:** the same length at the moment it is largest (41
  moments of the last heartbeat are stored). The zone keeps growing for a short time after
  the peak, so this value is larger than the one at peak.
- **OSI > 0.1 length:** wall length on which the shear direction changes during the
  heartbeat (oscillatory shear index above 0.1). This, more than a steady backflow zone, is
  linked to intimal thickening and thrombosis.
- **Recovery length:** distance behind the last widening after which the mean wall shear is
  within 10 % of its undisturbed (Poiseuille) value. It is computed from the size of the
  mean shear vector.
- **Peak shear rate:** the largest axial wall shear rate on the side wall at peak flow. In
  the sewn cases it lies at the suture line.
- **Perforator pulse / high-pulsatility pulse:** the two inflow scenarios, with a peak of
  2.63 and 4.75 times the mean flow (resistance index 0.70 as measured in flap pedicles,
  and the carotid-type pulse of Studies 1 to 4).
- **Sutured direct / sutured graft:** the hand-sewn geometry of
  [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md): smaller end dilated by 15 %, the lumen
  narrowed by 15 % at the suture line, the larger end gathered.

## Why the vessel size matters

A smaller vessel carries much less blood, and the flow in it is slower. The model takes the
mean flow as Q = 0.024·D^2.76 mL/s (D in mm), the law measured in human retinal arteries
(Riva 1985), anchored at the 1 mm flow of Studies 1 to 4. With the perforator pulse this
gives:

| D1 [mm] | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| Re_peak | 0.42 | 1.4 | 2.9 | 4.9 | 7.2 | 9.9 | 13 | 16 | 20 | 24 |

The disturbed zone behind a mismatch grows with Re_peak. So the expectation was: the
smaller the vessel, the smaller the disturbance, down to the creeping-flow limit where a
small zone of fixed size remains. The study tests this, finds where a graft stops being
useful, and checks that the two graft rules still work where it is useful. The background,
the literature and all assumptions are in the
[plan](plans/STUDY_5_SMALL_DIAMETERS_PLAN.md).

The diameters in this table are only as good as the assumed flow. The plan notes that
digital arteries carry about 2 to 2.5 times the anchor flow, so for them the Re_peak of a
given diameter is higher than in the table. The results are therefore given against
Re_peak first and translated to a diameter second.

## What was simulated

All cases use the model of Studies 1 to 4 (axisymmetric, rigid walls, Newtonian blood,
three heartbeats), built in units of D1 so that the same mesh serves every diameter.

| Series | Purpose | Cases |
|---|---|---|
| Phase 0b | Numerical qualification: time step, mesh, benchmark, recheck of Study 3 ([findings](study5/PHASE0B_FINDINGS.md)) | 98 |
| A | D1 = 1 mm, Re_peak 0.42, 1, 3, 7.2, 13, 24.4 and 44 by scaling the flow: steps 1 → 1.41 and 1 → 2, grafts of several lengths, graft diameters 1.3 and 1.55 | 39 |
| B | D1 = 0.1 to 1 mm, D2 = 2·D1, perforator pulse: step, graft, 7° taper, sutured direct, sutured graft; the same five cases with the high-pulsatility pulse at 0.1, 0.5 and 0.9 mm | 65 |
| B, graft length | Grafts of 1.2 and 1.5 times the rule length and a long reference, at 0.7 and 0.9 mm | 6 |
| Sensitivity | Flow law, viscosity, steady flow, suture shape at 0.3 and 0.5 mm | 15 |
| Review | Added after the [multi-model review](#deviations-from-the-plan): control runs of the solver setting, sensitivity at the 0.7 mm boundary, sewn twins at 1 mm, seven sewn boundary cases with a four times smaller time step | 25 |

The sutured geometry follows the surgeon's answers
([questions and answers](questions/doctor-answers-2026-12-10.md)): the smaller end is always
dilated, and the suture bite does not shrink with the vessel but keeps a minimum of 2 to 3
needle diameters (0.125 mm with a 50 µm needle). At 0.1 mm the bite is therefore 1.25
diameters long, and the shortest graft that can be sewn in the model is 3 diameters (2.3
diameters at 0.2 mm, 2.1 diameters from 0.3 mm upward).

## Results against diameter

Perforator pulse, D2 = 2·D1. Each cell: backflow at peak flow / wall length with OSI > 0.1,
both in units of D1.

| D1 [mm] | Re_peak | Sudden step | Graft √(D1·D2), rule length | 7° taper | Sutured direct | Sutured graft |
|---|---|---|---|---|---|---|
| 0.1 | 0.42 | 0.26 / 0.03 | 0.16 / 0.00 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.2 | 1.4 | 0.27 / 0.03 | 0.17 / 0.00 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.3 | 2.9 | 0.30 / 0.05 | 0.17 / 0.00 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.4 | 4.9 | 0.35 / 0.05 | 0.18 / 0.02 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.5 | 7.2 | 0.41 / 0.10 | 0.20 / 0.02 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.6 | 9.9 | 0.50 / 0.15 | 0.22 / 0.06 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.7 | 13 | 0.60 / 0.20 | 0.24 / 0.10 | 0 / 0 | 0.14 / 0 | 0 / 0 |
| 0.8 | 16 | 0.72 / 0.28 | 0.26 / 0.10 | 0 / 0 | 0.40 / 0.07 | 0.04 / 0 |
| 0.9 | 20 | 0.86 / 0.35 | 0.29 / 0.15 | 0 / 0 | 0.61 / 0.31 | 0.06 / 0 |
| 1.0 | 24 | 1.00 / 0.45 | 0.32 / 0.19 | 0 / 0 | 0.80 / 0.51 | 0.06 / 0 |

For the graft column the backflow is that behind the second suture line. All rows use the
same mesh and solver setting.

![Backflow, OSI length and peak shear rate against the donor diameter](study5/results/img/scale_diameter.png)

What the table shows:

1. **The sudden step never becomes harmless, but it becomes small.** Its backflow zone
   shrinks from 1.00 D1 at 1 mm to a fixed 0.26 D1 at 0.1 mm (26 µm), the creeping-flow
   value. The oscillating-shear zone shrinks to one mesh cell.
2. **A hand-sewn joint behaves better than a sudden step at small sizes.** The dilated end
   and the gathered larger end make the opening gradual; at low Re the flow follows it.
   Up to 0.6 mm there is no backflow at any of the 41 stored moments of the heartbeat; at
   1 mm the joint is close to the sudden step, as Study 3 found.
3. **The sewn graft removes the oscillating shear at every size and leaves a small
   backflow** of at most 0.06 D1 at peak (0.08 D1 at its largest in the heartbeat).
4. **The ideal graft with sharp ends is worse than the sewn direct joint up to 0.6 mm:** it
   has a backflow zone at each end where the sewn joint has none. At 0.1 and 0.2 mm it does
   not even reduce the total reversed length of the sudden step (0.25 against 0.24 D1 and
   0.26 against 0.26 D1); it only splits the zone in two. From 0.3 mm the total falls.
5. **The 7° taper has no backflow and no oscillating shear at any diameter.**

The sewn direct joint and its sewn graft side by side, with the largest backflow in the
heartbeat and the recovery length:

| D1 [mm] | Re_peak | Direct: backflow at peak / largest [D1] | Stored moments with backflow (of 41) | Direct: OSI length at threshold 0.08 / 0.1 / 0.12 [D1] | Direct: recovery [D1] | Graft: backflow at peak / largest [D1] | Graft: recovery [D1] |
|---|---|---|---|---|---|---|---|
| 0.1 | 0.42 | 0 / 0 | 0 | 0 / 0 / 0 | 0.12 | 0 / 0 | 0.00 |
| 0.2 | 1.4 | 0 / 0 | 0 | 0 / 0 / 0 | 0.36 | 0 / 0 | 0.28 |
| 0.3 | 2.9 | 0 / 0 | 0 | 0 / 0 / 0 | 0.36 | 0 / 0 | 0.36 |
| 0.4 | 4.9 | 0 / 0 | 0 | 0 / 0 / 0 | 0.44 | 0 / 0 | 0.36 |
| 0.5 | 7.2 | 0 / 0 | 0 | 0 / 0 / 0 | 0.44 | 0 / 0 | 0.36 |
| 0.6 | 9.9 | 0 / 0 | 0 | 0 / 0 / 0 | 0.52 | 0 / 0 | 0.36 |
| 0.7 | 13 | 0.14 / 0.27 | 3 | 0 / 0 / 0 | 0.60 | 0 / 0 | 0.44 |
| 0.8 | 16 | 0.40 / 0.49 | 4 | 0.15 / 0.07 / 0 | 0.68 | 0.04 / 0.05 | 0.44 |
| 0.9 | 20 | 0.61 / 0.75 | 5 | 0.38 / 0.31 / 0.28 | 0.84 | 0.06 / 0.07 | 0.52 |
| 1.0 | 24 | 0.80 / 1.01 | 6 | 0.51 / 0.51 / 0.41 | 1.00 | 0.06 / 0.08 | 0.60 |

The backflow of the sewn joint is short-lived: it exists at 3 to 6 of the 41 stored moments
(about 60 to 130 ms around the peak). The sewn graft has no OSI zone at any threshold.

High-pulsatility pulse (layout of the first table), run at three diameters only:

| D1 [mm] | Re_peak | Sudden step | Graft √(D1·D2), rule length | 7° taper | Sutured direct | Sutured graft |
|---|---|---|---|---|---|---|
| 0.1 | 0.76 | 0.26 / 0.05 | 0.17 / 0.02 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.5 | 13 | 0.61 / 0.28 | 0.24 / 0.10 | 0 / 0 | 0.23 / 0 | 0 / 0 |
| 0.9 | 36 | 1.54 / 0.94 | 0.41 / 0.33 | 0 / 0 | 1.39 / 0.99 | 0.27 / 0 |

The stronger pulse reaches a higher Re_peak at the same mean flow, so each diameter behaves
like a larger one with the gentle pulse: 0.5 mm like 0.7 mm, and 0.9 mm worse than 1 mm
(OSI zone three times longer than with the gentle pulse, backflow 2.3 times). At 0.9 mm
the sewn graft removes the OSI zone and cuts the backflow by 81 %, but 0.27 D1 remain at
peak and 0.50 D1 at the largest moment (13 of 41 stored moments have some backflow).
Between 0.1 and 0.5 mm the strong pulse was not run, so its boundary is not located more
closely than "between Re_peak 0.8 and 13".

In absolute numbers, and the shear rate at the suture line against the donor vessel alone:

| D1 [mm] | Sutured direct: backflow at peak [µm] | OSI > 0.1 [µm] | Peak shear rate at the suture line [1/s] | Donor vessel alone at peak flow [1/s] | Ratio | Sutured graft [1/s] | 7° taper [1/s] | Pressure drop, sutured direct / sutured graft [Pa] |
|---|---|---|---|---|---|---|---|---|
| 0.1 | 0 | 0 | 1320 | 1120 | 1.2 | 1260 | 1250 | 40 / 45 |
| 0.3 | 0 | 0 | 1280 | 860 | 1.5 | 1220 | 960 | 30 / 32 |
| 0.5 | 0 | 0 | 1300 | 760 | 1.7 | 1250 | 840 | 26 / 27 |
| 0.7 | 100 | 0 | 1390 | 700 | 2.0 | 1380 | 780 | 23 / 25 |
| 0.9 | 550 | 280 | 1470 | 660 | 2.2 | 1450 | 730 | 22 / 23 |
| 1.0 | 800 | 510 | 1460 | 640 | 2.3 | 1430 | 710 | 21 / 22 |

- The peak shear rate at the suture line lies between 1270 and 1470 1/s at every size. It
  does not fall with the vessel size, because the shear rate scales with Q/D³ and the flow
  law gives D^-0.24: the smaller vessel has a higher shear rate already without any joint.
- **What the joint adds shrinks with the size:** the suture line raises the shear rate to
  2.3 times the donor's own value at 1 mm, 1.7 times at 0.5 mm and 1.2 times at 0.1 mm. In
  a 0.1 mm vessel a 7° taper without any narrowing reaches 1250 1/s as well.
- Study 3 used about 1000 1/s as an indicative level for shear-driven platelet adhesion.
  Whether a value is above or below it depends on the assumed flow: with a flow law
  exponent of 3 the 0.3 mm sewn joint gives 960 1/s instead of 1280. The level is not a
  sharp threshold and is used here only for comparison between cases.
- The pressure drop is that over the whole modelled segment (5 D1 of donor, the joint and
  20 D1 of recipient). The graft adds 6 to 12 % (a few pascal).

## When is a graft not needed?

The plan fixed the rule before the runs (section 9):

- **Sudden step:** no graft needed where the backflow at peak is at most 15 % above its
  creeping-flow value **and** the OSI > 0.1 length stays below 0.1·D1. "Borderline" means
  that a metric lies within the numerical tolerance (5 % or one mesh cell) of its
  threshold. Otherwise a graft or taper is useful.
- **Sewn joint:** no graft needed where the matched sewn graft brings no material
  improvement. Applied here as: no backflow at any stored moment and no OSI > 0.1 zone in
  the direct joint. A graft or taper is useful where the OSI > 0.1 length is at least
  0.1·D1 by more than one cell. In between is borderline.

The classes are produced by `study5/compare_scale.py` from the metrics, not by hand.

| D1 [mm] | Re_peak | Sudden step: backflow above the creeping value | Sudden step | Sutured direct | Sutured direct, strong pulse |
|---|---|---|---|---|---|
| 0.1 | 0.42 | −3 % | no graft needed | no graft needed | no graft needed (Re_peak 0.76) |
| 0.2 | 1.4 | +4 % | no graft needed | no graft needed | |
| 0.3 | 2.9 | +15 % | borderline | no graft needed | |
| 0.4 | 4.9 | +33 % | graft or taper useful | no graft needed | |
| 0.5 | 7.2 | +57 % | graft or taper useful | no graft needed | borderline (Re_peak 13) |
| 0.6 | 9.9 | +89 % | graft or taper useful | no graft needed | |
| 0.7 | 13 | +128 % | graft or taper useful | borderline | |
| 0.8 | 16 | +173 % | graft or taper useful | borderline | |
| 0.9 | 20 | +223 % | graft or taper useful | graft or taper useful | graft or taper useful (Re_peak 36) |
| 1.0 | 24 | +276 % | graft or taper useful | graft or taper useful | |

- **Sudden step (the idealised worst case).** The creeping value is taken from the
  benchmark (0.265 D1; the 0.1 mm case itself gives 0.257 D1). The backflow passes 5 %,
  15 % and 30 % above it at about 0.2, 0.3 and 0.4 mm (the plan had predicted 0.18, 0.26
  and 0.35 mm from the Study 1 data). The OSI > 0.1 length reaches 0.1·D1 at about 0.5 mm.
  With a simulated spacing of 0.1 mm and a backflow uncertainty of about 10 %, these
  boundaries are good to about ±0.1 mm.
- **Hand-sewn joint (what is actually built).** No graft needed up to 0.6 mm (Re_peak 10),
  borderline at 0.7 and 0.8 mm (Re_peak 13 and 16), graft or taper useful from 0.9 mm
  (Re_peak 20). The rule behind these classes was set after the results were seen (see
  [Deviations from the plan](#deviations-from-the-plan)): "useful" asks for an OSI zone
  of at least 0.1 D1, so backflow alone does not give it. 0.8 mm is borderline for that
  reason only: its backflow is 0.40 D1, which the sewn graft cuts by 90 %, and its OSI
  zone is 0.07 D1 at the threshold 0.1 but 0.15 D1 at 0.08. By the plan's own wording it
  would be "useful".
- **0.7 mm is decided by the suture line** (see [Sensitivity](#sensitivity)): without
  narrowing there is no backflow at any moment, with 25 % narrowing the joint is in the
  "useful" class. The flow law exponent changes the length of the backflow there but not
  the class.
- **Numerical check of the classes "no graft needed" and "borderline".** They rest on
  the backflow within the heartbeat, and away from peak flow the sewn solver setting is
  less accurate than at the peak (see [Limitations](#limitations)). The sewn joints at
  0.6, 0.7, 0.8 and 0.9 mm and the 0.5 mm joint with the strong pulse were therefore
  repeated with a four times smaller time step: **no class changed.** 0.6 mm stays free
  of backflow at every stored moment. At 0.7 mm the backflow at peak grows from 0.14 to
  0.17 D1 and the largest in the heartbeat falls from 0.27 to 0.23 D1. At 0.8 mm the
  short OSI zone (0.07 D1) disappears while the backflow stays (0.41 D1 at peak), so it
  remains borderline. 0.9 mm keeps its OSI zone (0.31 to 0.30 D1). The boundary lies
  between the simulated Re_peak 10 and 13.

The same result as a Reynolds number, and translated to a diameter for other flow
assumptions (Q = k·0.024·D^n mL/s; k = 1, n = 2.76 is this study):

| Sewn 1:2 joint | Re_peak | Perforator pulse, k = 1: n = 2.5 / 2.76 / 3 [mm] | Perforator pulse, k = 2 [mm] | Strong pulse, k = 1: n = 2.5 / 2.76 / 3 [mm] | Strong pulse, k = 2 [mm] |
|---|---|---|---|---|---|
| No backflow, no OSI zone (highest simulated) | 10 | 0.55 / 0.60 / 0.64 | 0.41 | not simulated | not simulated |
| Borderline | 13 | 0.66 / 0.70 / 0.73 | 0.47 | 0.44 / 0.50 / 0.54 | 0.34 |
| Borderline | 16 | 0.75 / 0.79 / 0.81 | 0.53 | not simulated | not simulated |
| Graft or taper useful (lowest simulated) | 20 | 0.88 / 0.89 / 0.91 | 0.60 | not simulated | not simulated |

Only the column n = 2.76, k = 1 of the perforator pulse was simulated; the other
perforator columns convert the same Re_peak to a diameter and are hypothetical scenarios.
The conversion holds for what Re_peak carries (backflow at peak, recovery length). The
classes also use the backflow later in the heartbeat, which depends on the Womersley
number and the pulse shape as well (see
[Is the Reynolds number enough?](#is-the-reynolds-number-enough)). For the strong pulse
three points exist: no backflow at Re_peak 0.76 (0.1 mm), borderline at 13 (0.5 mm),
useful at 36.5 (0.9 mm); its limits between these points are not known.

For a smaller mismatch, Series A gives the sudden step 1 → 1.41 at 1 mm: its backflow is
0.11 D1 at creeping flow and 0.40 D1 at Re_peak 44, and its OSI > 0.1 length reaches
0.1·D1 only at Re_peak 44.

The surgeon's own ladder (direct suture below a ratio of 1.5, graft above about 2.5) is for
vessels of 1.5 to 2.5 mm, and the surgeon applies the 1.5 limit at smaller sizes too. The
model says that for a ratio of 2 the flow gives no reason for a graft below Re_peak 10. It
does not say that the surgeon's practice is wrong: thrombosis, spasm, tension and handling
are not in the model, and the flow in these vessels is assumed, not measured.

## Does D3 = √(D1·D2) hold?

Yes in the sense that it is inside a flat optimum; the data do not single it out.

- **Against the sudden step:** behind the last suture line the backflow of the √(D1·D2)
  graft is 36 % shorter at 0.1 mm and 66 % shorter at 0.9 mm, and the OSI zone is gone or
  roughly halved. The total reversed length (both ends) is not smaller at 0.1 and 0.2 mm
  and 43 % smaller at 1 mm.
- **In the sewn geometry** the graft removes the OSI zone wherever the direct joint has
  one and shortens the backflow by 90 % (0.8 to 1 mm) and 81 % (0.9 mm, strong pulse).
- **Graft diameters 1.3, 1.41 and 1.55** (Series A, long grafts, Re_peak 1 and 13). The plan
  ranks by recovery length first and by the backflow behind the second suture line second:

  | Re_peak | D3 / D1 | Recovery length [D1] | Backflow behind the second line [D1] | Reversed length, both lines [D1] | OSI > 0.1 [D1] |
  |---|---|---|---|---|---|
  | 1 | 1.3 | 0.79 | 0.19 | 0.25 | 0.06 |
  | 1 | 1.41 | 0.72 | 0.17 | 0.26 | 0.04 |
  | 1 | 1.55 | 0.63 | 0.13 | 0.25 | 0.02 |
  | 13 | 1.3 | 0.93 | 0.29 | 0.38 | 0.12 |
  | 13 | 1.41 | 0.89 | 0.23 | 0.39 | 0.10 |
  | 13 | 1.55 | 0.75 | 0.16 | 0.40 | 0.13 |

  By the plan's ranking the larger graft (1.55) is slightly better: its recovery length is
  12 to 16 % shorter than that of 1.41, at the edge of the 15 % tolerance. The total
  reversed length is the same within one cell, because a larger graft moves backflow from
  the second suture line to the first, and the OSI length gives no ranking. √(D1·D2)
  makes the two diameter ratios equal (D3/D1 = D2/D3); it does not split the disturbance
  equally. The claim is limited to these two Re values and a ratio of 2.

## Does the length rule hold?

Yes as a sufficient length, with a floor: **L_min = max(0.5·D1, 0.14·Re_peak·(D3 − D1))**.

The test differs from Study 1. Study 1 derived the rule from the recovery length behind a
step. Here the criterion is how far the reattachment point behind the graft lies from its
value behind a long graft; within 5 % counts as "long enough". The recovery length is
listed as well.

| Series | D1 [mm] | Re_peak | Rule length [D1] | Graft length / rule length | Deviation of the reattachment point from the long graft | Recovery behind the graft [D1] |
|---|---|---|---|---|---|---|
| A | 1 | 1 | 0.50 | 0.94 / 6 | −3.4 % / 0 % | 0.72 / 0.72 |
| A | 1 | 13 | 0.75 | 0.73 / 0.99 / 1.45 | +0.9 % / −0.7 % / −0.5 % | 0.89 / 0.89 / 0.89 |
| A | 1 | 24.4 | 1.41 | 0.59 / 0.99 / 1.18 | +16.1 % / +2.3 % / +0.8 % | 1.12 / 1.04 / 1.04 |
| A | 1 | 44 | 2.55 | 0.53 / 0.99 / 1.05 | +39.4 % / +4.5 % / +3.3 % | 1.61 / 1.45 / 1.45 |
| B | 0.7 | 13 | 0.75 | 1.00 / 1.20 / 1.49 | +0.7 % / 0.0 % / −0.3 % | 0.89 / 0.89 / 0.89 |
| B | 0.9 | 20 | 1.17 | 0.99 / 1.19 / 1.48 | +1.6 % / +0.8 % / +0.2 % | 0.96 / 0.96 / 0.96 |

![Deviation from the long-graft value against graft length over rule length](study5/results/img/scale_length_rule.png)

- **Grafts at the rule length (0.99 to 1.00 times it) are within 5 % at every Re_peak** (0.7 to 4.5 %),
  and grafts 5 to 20 % longer within 3.3 %. At about half the rule length the deviation is
  16 % (Re_peak 24.4) and 39 % (Re_peak 44).
- **The rule is sufficient, not minimal.** At Re_peak 13 a graft of 0.73 times the rule
  length is already within 1 %. The data do not reject the coefficient 0.14 of Study 1;
  they do not prove that it is the smallest possible one.
- **The floor.** Below Re_peak about 9 the formula gives less than 0.5·D1. A 0.47 D1 graft
  at Re_peak 1 is 3.4 % off; shorter grafts were not tested, so 0.5·D1 is kept as a floor.
  The 0.5 D1 grafts of Series B and the 3 D1 grafts of Series A at the same Re_peak agree
  within 1.5 %.
- **Study 1's recovery law does not carry to low Re.** Its form (recovery = b·Re_peak·h)
  has no floor and misses the Series A recovery lengths by up to 0.86 D1. The two forms
  named in the plan fit better: recovery = 0.370·D_down + 0.084·Re_peak·h (largest
  deviation 0.13 D1) and recovery = h·(1.68 + 0.083·Re_peak) (0.18 D1). This is why the
  rule needs a floor.
- **In practice the rule never binds at small sizes.** The shortest graft that can be sewn
  in the model is 2.1 diameters (3 diameters at 0.1 mm), while the rule asks for 0.5 to
  1.2 diameters below 1 mm. The length is a surgical choice there.

## Is the Reynolds number enough?

Series A changes Re_peak at a fixed 1 mm; Series B changes the diameter. If Re_peak alone
decided, cases with the same geometry (in units of D1) and the same Re_peak would agree.
Each cell: 1 mm case / small case.

| Geometry | Re_peak | Small case | Womersley number | Backflow at peak [D1] | Difference | Largest backflow in the heartbeat [D1] | OSI > 0.1 [D1] | Recovery [D1] |
|---|---|---|---|---|---|---|---|---|
| Step | 0.42 | 0.1 mm | 0.75 / 0.07 | 0.243 / 0.257 | +6 % | 0.34 / 0.29 | 0.075 / 0.025 | 0.89 / 0.89 |
| Step | 7.2 | 0.5 mm | 0.75 / 0.37 | 0.386 / 0.415 | +7 % | 0.50 / 0.44 | 0.125 / 0.100 | 1.01 / 1.01 |
| Step | 13 | 0.7 mm | 0.75 / 0.52 | 0.561 / 0.602 | +7 % | 0.71 / 0.66 | 0.225 / 0.200 | 1.21 / 1.21 |
| Step | 13 | 0.5 mm, strong pulse | 0.75 / 0.37 | 0.561 / 0.614 | +10 % | 0.71 / 0.62 | 0.225 / 0.275 | 1.21 / 1.21 |
| Graft | 0.42 | 0.1 mm | 0.75 / 0.07 | 0.164 / 0.165 | +1 % | 0.22 / 0.18 | 0.04 / 0.00 | 0.72 / 0.72 |
| Graft | 7.2 | 0.5 mm | 0.75 / 0.37 | 0.195 / 0.198 | +1 % | 0.25 / 0.22 | 0.06 / 0.02 | 0.77 / 0.77 |
| Graft | 13 | 0.7 mm | 0.75 / 0.52 | 0.227 / 0.238 | +5 % | 0.31 / 0.27 | 0.10 / 0.10 | 0.89 / 0.89 |
| Sutured | 9.9 | 0.6 mm | 0.75 / 0.45 | 0 / 0 | | 0.14 / 0 | 0 / 0 | 0.52 / 0.52 |
| Sutured, T/16000 | 9.9 | 0.6 mm | 0.75 / 0.45 | 0 / 0 | | 0 / 0 | 0 / 0 | 0.52 / 0.52 |
| Sutured | 13 | 0.7 mm | 0.75 / 0.52 | 0 / 0.14 | | 0.41 / 0.27 | 0 / 0 | 0.60 / 0.60 |
| Sutured, T/16000 | 13 | 0.7 mm | 0.75 / 0.52 | 0.06 / 0.17 | | 0.31 / 0.23 | 0 / 0 | 0.60 / 0.60 |

The fourth row compares different pulses (peak over mean 2.63 against 4.75) at the same
Re_peak. In the graft rows at Re_peak 0.42 and 7.2 the two grafts differ in length (3 D1
at 1 mm, 0.5 D1 in the small vessel); the other graft pairs have the same length.

![Backflow and OSI length against Re_peak, Series A and Series B](study5/results/img/scale_reynolds.png)

- **The recovery length is carried by Re_peak exactly,** and the backflow at peak within
  7 % for the same pulse (10 % across pulses), inside its numerical uncertainty.
- **The timing within the heartbeat is not carried by Re_peak alone.** In the 1 mm vessel
  (Womersley number 0.75) the flow lags the pulse: the backflow is smaller at the peak and
  larger shortly after it. In the smaller vessel the flow follows the pulse almost without
  delay (at 0.5 mm the pulsatile peak value is within 3 % of a steady run). In the sewn
  runs the production time step adds a lag of its own of similar size (see
  [Limitations](#limitations)), so the two sewn pairs were repeated with a four times
  smaller time step on both sides. At Re_peak 9.9 the short backflow after the peak in
  the 1 mm vessel (0.14 D1 at one stored moment) disappears: it was an effect of the
  time step, and both sizes are free of backflow. At Re_peak 13 the difference in timing
  remains: 0.06 D1 at peak and 0.31 D1 at most in the 1 mm vessel, 0.17 and 0.23 D1 in
  the 0.7 mm vessel; both are borderline.
- **The OSI length depends on the Womersley number and the pulse shape as well:** it is
  one to two cells longer in the 1 mm cases of the same Re_peak.
- So the rules of Studies 1 to 4 can be carried to other sizes and flows through Re_peak
  for the backflow at peak, the recovery length and the graft length. A boundary given as
  a Re_peak (such as "no backflow up to 10") was confirmed at Womersley numbers 0.45 and
  0.75; the timing of the backflow above it is exact only for the Womersley range it was
  found in.

## Sensitivity

First value: changed case; then the base case; a third value: the opposite change.

| Changed | Case | Backflow at peak [D1] | Largest in the heartbeat [D1] | OSI > 0.1 [D1] | Peak shear rate [1/s] |
|---|---|---|---|---|---|
| Flow law exponent 2.5 / base 2.76 / 3 | 0.3 mm step | 0.33 / 0.30 / 0.29 | 0.34 / 0.33 / 0.33 | 0.05 / 0.05 / 0.05 | 1630 / 1210 / 920 |
| | 0.5 mm step | 0.46 / 0.41 / 0.38 | 0.48 / 0.44 / 0.42 | 0.13 / 0.10 / 0.10 | 1210 / 1030 / 880 |
| | 0.3 mm sutured direct | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1740 / 1280 / 960 |
| | 0.5 mm sutured direct | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1560 / 1300 / 1100 |
| | **0.7 mm sutured direct** (Re_peak 14.2 / 13 / 11.9) | 0.28 / 0.14 / 0 | 0.35 / 0.27 / 0.16 | 0 / 0 / 0 | 1530 / 1390 / 1270 |
| Narrowing at the suture line 0 % / base 15 % / 25 % | 0.3 mm sutured direct | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 880 / 1280 / 1950 |
| | **0.7 mm sutured direct** | 0 / 0.14 / 0.70 | 0 / 0.27 / 0.73 | 0 / 0 / 0.22 | 720 / 1390 / 2440 |
| Bite scaled with the vessel (0.15·D1) / base (0.125 mm floor) | 0.3 mm sutured direct | 0 / 0 | 0 / 0 | 0 / 0 | 1780 / 1280 |
| | **0.7 mm sutured direct** | 0.13 / 0.14 | 0.25 / 0.27 | 0 / 0 | 1510 / 1390 |
| Viscosity 2.7 mPa·s / base 3.5 (Fåhræus-Lindqvist effect) | 0.1 mm step | 0.259 / 0.257 | 0.29 / 0.29 | 0.03 / 0.03 | 1620 / 1620 |
| | 0.1 mm sutured direct | 0 / 0 | 0 / 0 | 0 / 0 | 1320 / 1320 |
| Steady flow at the peak rate / pulsatile | 0.5 mm step | 0.427 / 0.415 | | | 1020 / 1030 |

- **The uncertain flow law** moves a backflow length of the step by about 10 % and the
  shear rate by 30 % (0.3 mm). It changes no class, also not at the 0.7 mm boundary:
  with an exponent of 3 the backflow at peak disappears but a short one remains after
  the peak (0.16 D1 at one stored moment), with 2.5 it doubles; all three are borderline.
- **The narrowing at the suture line decides at the boundary.** At 0.7 mm a joint without
  narrowing, as the surgeon aims for, has no backflow at any moment and half the shear
  rate; with 25 % narrowing the backflow is 0.70 D1 with an OSI zone of 0.22 D1, and the
  shear rate is 3.5 times the donor's own. At 0.3 mm the narrowing does not create
  backflow but sets the shear rate (880 to 1950 1/s). This repeats the main finding of
  Study 3.
- **The bite length matters little for the flow pattern** and raises the shear rate by 10
  to 40 % when it is scaled down with the vessel.
- **The lower viscosity of blood in very small vessels** has no effect at 0.1 mm: the flow
  is on the creeping plateau either way.

## Clinical meaning

- **A diameter mismatch of 1:2 matters less in smaller vessels.** For hand-sewn end-to-end
  anastomoses with Re_peak up to about 10 the model shows no backflow and no oscillating
  shear, so no flow reason for a graft. With the flow assumed here that is a donor of up
  to about 0.6 mm (perforator flaps, supermicrosurgery); with a higher flow or a stronger
  pulse, as may be the case in digital arteries, about 0.3 to 0.45 mm.
- **Between Re_peak about 13 and 20 (0.7 to 0.9 mm here) the benefit of a graft or taper
  appears,** and it appears at smaller sizes in strongly pulsatile arteries. From there on
  the recommendations of Studies 1 to 4 apply.
- **Where a graft is used, √(D1·D2) is a good choice** (a slightly larger graft is not
  worse), **and the shortest length that can be sewn is enough for the flow.**
- **A graft has a cost in very small vessels:** it adds a second suture line. Below
  Re_peak 10 the flow gives nothing in return for it.
- **The suture line is what the surgeon can influence.** A narrowed suture line raises the
  wall shear rate at every size and, near the boundary, decides whether backflow appears.
  What it adds relative to the vessel's own shear rate is largest at 1 mm and small at
  0.1 mm, where the shear rate is high already. Thrombosis risk itself is not modelled.
- **Vessels of 1.5 to 2.5 mm** (the surgeon's main range in liver and flap surgery) are not
  part of this study: with the same flow law they lie above 1 mm in Re_peak, inside or
  beyond the range of Studies 1 to 4.

## Deviations from the plan

- **Solver setting.** The plan kept the setting of Studies 1 to 4 with a viscous
  time-step limit. Phase 0b found it not converged below Re_peak about 10; all Study 5
  cases use a new setting (plan decision D21, [findings](study5/PHASE0B_FINDINGS.md)).
- **Classes of the sewn joint: a rule set after the results were seen.** The plan asks
  whether the matched graft brings a material improvement in backflow, OSI zone and
  recovery length. The rule applied here looks at the direct joint only: no backflow at
  any of the 41 stored moments and no OSI zone = no graft needed; OSI zone of at least
  0.1 D1 by more than one cell (0.02 D1) = graft or taper useful; in between =
  borderline. It differs from the plan in three ways. (1) The graft is not compared.
  (2) The recovery length is not counted: the sewn graft shortens it by one mesh cell or
  not at all at 0.2 to 0.5 mm, and by two cells at 0.1 and 0.6 mm (0.52 → 0.36 D1),
  which was not taken as a benefit on its own. (3) Backflow alone never gives "useful",
  which matters at 0.8 mm (see above). The classes are therefore markers of this model,
  not a clinical indication.
- **Sudden step: precedence.** A metric that clearly fails gives "useful" even when the
  other metric lies within the tolerance of its threshold (0.5 mm: OSI length exactly at
  0.100 D1, backflow 36 % above its threshold).
- **Length rule criterion.** Reattachment behind the graft instead of the recovery length
  of Study 1 (see above); both fit forms of the plan are reported.
- **Elastic wall case not run.** Its trigger (a decision metric near its threshold at
  0.5 mm) was met by the sudden step (OSI > 0.1 length exactly 0.100 D1). The elastic case
  was defined for the sewn graft, where no metric is near a threshold at 0.5 mm (no
  backflow, no OSI zone), and it needs the Study 4 generator. It was left out for that
  reason; the effect of elastic walls on the 0.5 mm step is not known.
- **Carreau viscosity pair and video not run.** The Carreau pair had no numerical trigger
  defined in advance; it was simply not run.
- **Steady flow** was planned as a scenario of its own (the lower bound of pulsatility). It
  was run as one sensitivity case only (0.5 mm step), because at these sizes the pulsatile
  peak values are within 3 % of a steady run.
- **High-pulsatility pulse at three diameters only** (0.1, 0.5, 0.9 mm), as planned, which
  leaves its boundary coarse.
- **Added after the review of 12 December 2026** (five AI models reviewed the results):
  the largest backflow in the heartbeat, the Re_peak table, sewn and graft twins, the
  sensitivity cases at 0.7 mm, a rerun of Series A at Re_peak 13 to 44 with the new
  setting, grafts at the rule length, and control runs of the solver setting. A second
  round (13 December) added the whole-heartbeat check of every case and seven sewn
  cases with a four times smaller time step.

## Limitations

- **The blood flow in such vessels has not been measured** in the surgical setting. The
  flow law comes from retinal arteries and is anchored at one 1 mm value (1.44 mL/min mean
  flow), which is itself an assumption; a factor of 2 in the anchor moves the 0.6 mm
  limit to about 0.4 mm. 0.1 and 0.2 mm are exploratory.
- **One mismatch (1:2), flow from the small into the large vessel, end-to-end.** The
  reverse direction, larger mismatches and side-to-end repairs, which the surgeon
  mentioned, are not covered.
- **Axisymmetric model.** The suture line is a closed ring; with the 4 to 6 stitches used
  at these sizes it represents the real lumen less well than at 1 mm.
- **The suture geometry is assumed:** 15 % narrowing, and a bite floor of 0.125 mm that
  follows from a 50 µm needle. Both were varied at 0.3 and 0.7 mm only.
- **Rigid walls, Newtonian blood, straight round vessels.** Study 4 found elastic walls
  to matter little at 1 mm. Blood as a suspension of cells (cell-free layer, plugging) is
  not modelled, and at 0.1 mm a red cell is 8 % of the diameter.
- **Wall shear is not thrombosis.** The study reports flow patterns and shear rates, not
  patency. The level of 1000 1/s is an indicative value from Study 3, not a validated
  threshold, and the OSI threshold of 0.1 is a convention (lengths at 0.08 and 0.12 are
  given).
- **Re_peak similarity was tested for the sewn joint at two points only** (Re_peak 9.9 and
  13), and it is not exact for the timing of the backflow.
- **Numerical uncertainty at peak flow:** backflow lengths about 10 % (steps) and 15 %
  (sewn walls); OSI lengths one mesh cell (0.02 to 0.04 D1), and with the production
  setting possibly one cell too long (five outer correctors give one cell less).
- **Numerical uncertainty within the heartbeat.** Away from peak flow the production
  setting is less accurate. The check is the wall shear in the donor vessel against the
  exact value for the flow at the same moment: at peak flow it is within 1 to 2 % in
  every case; over the whole heartbeat it is within 2 % behind steps, but 4 to 8 % off
  in the sewn and tapered cases at 0.1 mm, where the exact value is 1 (table in
  [scale.md](study5/results/scale.md)). A four times smaller time step brings this to
  3 %. Quantities at peak flow and the OSI zones of strongly disturbed cases are not
  affected. For the sewn joints at the boundary (0.6 to 0.9 mm, the strong pulse at
  0.5 mm and the two 1 mm twins) the smaller time step was run: the ratio improves from
  5 to 10 % off (14 % in the 1 mm twins, 24 % with the strong pulse) to 3 to 7 % off, no Series B class changes, the largest backflow in the
  heartbeat falls by 4 to 15 % (25 % in the 1 mm twin at Re_peak 13), the number of
  stored moments with backflow by one, and a short OSI zone at its threshold (0.8 mm,
  0.07 D1) disappears. The backflow at peak of the 0.7 mm joint grows by 20 % (0.03 D1),
  more than the 15 % stated above for sewn walls. So the sewn values within the
  heartbeat carry about 15 % and one stored moment of uncertainty, and the production
  values are not yet converged in the time step.
- **The crossing detection** behind sharp steps takes the last zero of the wall shear as
  the reattachment point without checking the direction of the crossing.

## Numerical notes

Details and all tables: [study5/PHASE0B_FINDINGS.md](study5/PHASE0B_FINDINGS.md).

- **Solver setting.** Below Re_peak about 10 the setting of Studies 1 to 4 is not converged
  in the time step (OSI lengths two to four times too long). Study 5 uses momentum predictor
  off, a time step of at most T/4000 and Courant 1 for every transient case: 3 outer
  correctors on meshes without a suture line, 2 outer and 2 non-orthogonal correctors on
  sewn meshes. For the backflow at peak it agrees with the old setting at Re_peak 24 and
  44 within 3 % (OSI lengths at Re_peak 44 differ by 15 to 23 %, on a changed mesh). Studies 1
  to 4 ran at Re_peak 44 and above and are not affected by this time-step problem.
- **Fine-mesh control of the step.** On a mesh with cells halved, the production setting
  with its time step unchanged (T/4000) is not converged: the backflow at peak is too
  short and the OSI zone too long (Re_peak 0.42: 0.214 against 0.255 D1 and 0.17 against
  0.06 D1). With a four times smaller time step, or with 8 outer correctors, the backflow
  at peak agrees with the converged value within 2 to 3 % (0.250 and 0.247 D1); the
  largest backflow in the heartbeat stays 6 to 10 % above it and the OSI zone two fine
  cells longer. Compared like with like, the working mesh and the fine mesh differ by
  3 % in the backflow at peak at Re_peak 0.42 and 3. At Re_peak 3 the fine-mesh run with
  the older setting gives 7 % more (0.320 against 0.297 D1), and at Re_peak 13 and 24.4
  there is no converged fine-mesh reference for the production setting. When a mesh has
  more cells per diameter, it needs more time steps per heartbeat or more outer
  correctors.
- **0.7 mm sewn joint on the fine mesh.** One control with cells halved and a four times
  smaller time step, so the two effects are not separated. The class stays borderline:
  no OSI zone, backflow at 3 of 41 stored moments in both runs. The lengths change: the
  backflow at peak 0.14 → 0 D1, the largest in the heartbeat 0.27 → 0.32 D1 (+21 %), the
  recovery length 0.60 → 0.54 D1. Neither run is fully converged within the heartbeat.
- **Benchmark.** Steady sudden expansions reproduce Oliveira 1998 within 1.5 % on a fine
  mesh (2.7 % on the working mesh at ratio 2).
- **Backflow measure.** Behind sharp steps the interpolated last reattachment point; on
  tapers and sewn walls the total reversed length, with both ends interpolated. The
  function used in Studies 1 to 4 counts only the first reversed stretch per suture line,
  which can miss the main zone on a sewn wall.
- **Backflow is taken exactly at peak flow.** Studies 1 to 4 sampled about 10 ms before the
  peak, when a large backflow zone is still growing. For the same case Study 5 therefore
  gives a longer zone (sudden step 1 → 2 at Re_peak 44: 1.85 mm against the published
  1.64 mm). Backflow lengths of Study 5 should not be mixed with those of Studies 1 to 4.
- **Steady sewn runs are not converged** (pressure residual 1e-4 to 1e-3 after the fixed
  number of iterations; the step runs reach 1e-11). They are used only as a rough check of
  the pulsatile peak values.
- **Study 3 recheck.** All 12 sewn 1 mm cases of Study 3 were rerun. Peak shear rates and
  backflow lengths are reproduced (apart from the sampling instant above). The published
  OSI > 0.1 lengths are too long where the disturbance is small or moderate (for example
  0.44 → 0.22 mm for the sewn graft, 0.38 → 0 mm for the suture line alone): the original
  runs contain wall-shear spikes. The conclusions of Study 3 stand; a correction note for
  its OSI lengths is pending.
- **Cost.** 0.5 to 2.5 CPU hours per production case at every diameter; 248 cases, about
  320 CPU hours on 10 cores.

## How to reproduce

```bash
python3 study5/make_study5.py a b_pilot b_rest b_len sens rev rev2 rev3   # write the cases to study5/cases/
JOBS=9 NAME=s5 study5/run.sh $(ls study5/cases | grep -E "^(a_|b_|s_|r_)")   # run in Docker (OpenFOAM v2512)
study5/status.sh                                                # progress
python3 study5/analyze_study5.py                                # study5/results/metrics.csv
python3 study5/compare_scale.py                                 # study5/results/scale.md and graphs
```

`make_study5.py --list` shows all case groups; the Phase 0b groups are `q2` to `q9`
(`python3 study5/make_study5.py q2 q3 q4 q5 q6 q7 q8 q9`, run with the pattern `^q`).
All tables of this page are in [study5/results/scale.md](study5/results/scale.md); the
values before the review are kept in `study5/results/metrics_before_review.csv`.

## References

Full list with links in the [plan, section 12](plans/STUDY_5_SMALL_DIAMETERS_PLAN.md#12-references).
Used directly on this page:

- Riva CE, Grunwald JE, Sinclair SH, Petrig BL. Blood velocity and volumetric flow rate in
  human retinal vessels. Invest Ophthalmol Vis Sci. 1985;26(8):1124-1132. (Flow law.)
- Oliveira PJ, Pinho FT, Schulte A. A general correlation for the local loss coefficient in
  Newtonian axisymmetric sudden expansions. Int J Heat Fluid Flow. 1998;19(6):655-660.
  (Benchmark.)
- Barbato B, Salsac A-V. Finger and thumb replantation: from biomechanics to practical
  surgical applications. Hand Surg Rehabil. 2020;39(2):77-91. (Needle sizes and stitch
  counts in small vessels.)
- Nocini R, Pinto V, Contu L, De Santis G, Pignatti M. Solving vessel caliber mismatch in
  microvascular anastomosis: a comprehensive review, novel techniques, and a surgical guide
  for optimal outcomes. J Hand Microsurg. 2025;17(1):100179.
- The surgeon's answers of 10 December 2026:
  [questions/doctor-answers-2026-12-10.md](questions/doctor-answers-2026-12-10.md).

---

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · **Study 5: small diameters**
