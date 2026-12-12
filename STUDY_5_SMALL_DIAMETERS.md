# Study 5: do the graft rules hold for 0.1 to 0.9 mm vessels?

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · **Study 5: small diameters**

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Fable 5.2** (Anthropic) in Claude Code, under the author's direction.

## Summary for clinicians

- **Question:** Studies 1 to 4 used a 1 mm donor artery. Do their two rules for a vein
  graft, diameter D3 = √(D1·D2) and minimum length L_min, also hold for donor vessels of
  0.1 to 0.9 mm (perforators, digital arteries, supermicrosurgery), and is a graft needed
  there at all?
- **What was simulated:** 218 cases. Donor diameters from 0.1 to 0.9 mm in steps of
  0.1 mm, always joined to a vessel twice as large (the mismatch the surgeon named as
  usual). For each diameter: an abrupt step, a graft, a 7° wedge-excision taper, a
  hand-sewn joint and a hand-sewn joint with a graft. The blood flow falls with the
  vessel size as measured in small human arteries, with a gentle perforator-type pulse
  and, as a check, a strongly pulsatile one.
- **Smaller vessels tolerate a mismatch better.** In a hand-sewn 1:2 joint there is no
  backflow and no oscillating shear at all **up to 0.6 mm**. At 0.7 mm a short backflow
  appears at the peak of the pulse, 0.8 mm is borderline, and from 0.9 mm on the picture
  is that of the 1 mm studies. This agrees with the surgeon's experience that the
  tolerance for mismatch grows as the diameter falls.
- **Where a graft is needed, both rules hold.** A sewn graft of √(D1·D2) removed the
  disturbed flow at every diameter and with both pulses. The length rule keeps its form;
  below about 0.5 mm it gives less than half a diameter, so the shortest graft that can be
  sewn (2 to 3 diameters) is always long enough.
- **A strong pulse lowers the limit.** With a strongly pulsatile flow the short backflow
  already appears at 0.5 mm, and at 0.9 mm the disturbed zone is three times longer than
  with the gentle pulse. A sewn graft removes it in both cases.
- **A 7° taper (wedge excision) removes the disturbed flow at every size,** as in Study 2.
- **Practical take-away for a 1:2 mismatch:** below about 0.7 mm a direct hand-sewn
  anastomosis is fine for the flow; from about 0.8 mm, or with a strongly pulsatile
  artery from about 0.5 mm, a vein graft of √(D1·D2) or a wedge-excision taper is worth
  it. The limit depends on the assumed blood flow, which has not been measured in such
  vessels.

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
- [Limitations](#limitations)
- [Numerical notes](#numerical-notes)
- [How to reproduce](#how-to-reproduce)
- [References](#references)

---

## Terms

- **D1, D2, D3, L:** donor diameter, recipient diameter (here always 2·D1), vein graft
  diameter (√(D1·D2) = 1.41·D1), graft length. Lengths are given in units of D1 unless a
  unit is written.
- **Re_peak:** Reynolds number at the peak of the pulse, built with D1. It compares the
  inertia of the blood with its viscosity. At 1 mm with the flow of Studies 1 to 4 it is
  44; in a 0.1 mm vessel it is below 1.
- **Creeping flow:** flow at Re well below 1, where viscosity dominates. Behind a step a
  small backflow zone still exists, but its size no longer depends on the flow rate.
- **Backflow:** wall length on which the blood near the wall runs backwards at the peak of
  the pulse.
- **OSI > 0.1 length:** wall length on which the shear direction changes during the
  heartbeat (oscillatory shear index above 0.1). This, more than a steady backflow zone, is
  linked to intimal thickening and thrombosis.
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

## What was simulated

All cases use the model of Studies 1 to 4 (axisymmetric, rigid walls, Newtonian blood,
three heartbeats), built in units of D1 so that the same mesh serves every diameter.

| Series | Purpose | Cases |
|---|---|---|
| Phase 0b | Numerical qualification: time step, mesh, benchmark, recheck of Study 3 ([findings](study5/PHASE0B_FINDINGS.md)) | 98 |
| A | D1 = 1 mm, Re_peak 0.42, 1, 3, 7.2, 13, 24.4 and 44 by scaling the flow: steps 1 → 1.41 and 1 → 2, grafts of several lengths, graft diameters 1.3 and 1.55 | 36 |
| B | D1 = 0.1 to 0.9 mm, D2 = 2·D1, perforator pulse: step, graft, 7° taper, sutured direct, sutured graft; the same five cases with the high-pulsatility pulse at 0.1, 0.5 and 0.9 mm; three anchor cases at 1 mm | 63 |
| B, graft length | Grafts of 1.2 and 1.5 times the rule length and a long reference, at 0.7 and 0.9 mm | 6 |
| Sensitivity | Flow law, viscosity, steady flow, suture shape | 15 |

The sutured geometry follows the surgeon's answers
([questions and answers](questions/doctor-answers-2026-12-10.md)): the smaller end is always
dilated, and the suture bite does not shrink with the vessel but keeps a minimum of 2 to 3
needle diameters (0.125 mm with a 50 µm needle). At 0.1 mm the bite is therefore 1.25
diameters long, and the shortest graft that can be sewn is 3 diameters (2.1 diameters from
0.3 mm upward).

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
| 0.7 | 13 | 0.60 / 0.20 | 0.24 / 0.10 | 0 / 0 | 0.15 / 0 | 0 / 0 |
| 0.8 | 16 | 0.72 / 0.28 | 0.26 / 0.10 | 0 / 0 | 0.48 / 0.07 | 0.05 / 0 |
| 0.9 | 20 | 0.86 / 0.35 | 0.29 / 0.15 | 0 / 0 | 0.64 / 0.31 | 0.05 / 0 |
| 1.0 | 24 | 1.04 / 0.40 | 0.30 / 0.08 | 0 / 0 | 0.85 / 0.51 | 0.07 / 0 |

For the graft column the backflow is that behind the second suture line. At 1 mm the step
and graft are Series A cases on a coarser axial mesh (cells of 0.04 D1), which explains the
lower OSI length of the 1 mm graft.

![Backflow, OSI length and peak shear rate against the donor diameter](study5/results/img/scale_diameter.png)

What the table shows:

1. **The sudden step never becomes harmless, but it becomes small.** Its backflow zone
   shrinks from 1.04 D1 at 1 mm to a fixed 0.26 D1 at 0.1 mm (26 µm), the creeping-flow
   value. The oscillating-shear zone shrinks to one mesh cell.
2. **A hand-sewn joint behaves better than a sudden step at small sizes.** The dilated end
   and the gathered larger end make the opening gradual; at low Re the flow follows it.
   No backflow up to 0.6 mm; at 1 mm it is close to the sudden step, as Study 3 found.
3. **The sewn graft leaves nothing to improve at any size.** Its largest residue is a
   backflow of 0.07 D1 at 1 mm with no oscillating shear.
4. **The 7° taper has no backflow and no oscillating shear at any diameter.**

High-pulsatility pulse (same layout):

| D1 [mm] | Re_peak | Sudden step | Graft √(D1·D2), rule length | 7° taper | Sutured direct | Sutured graft |
|---|---|---|---|---|---|---|
| 0.1 | 0.76 | 0.26 / 0.05 | 0.17 / 0.02 | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.5 | 13 | 0.61 / 0.28 | 0.24 / 0.10 | 0 / 0 | 0.24 / 0 | 0 / 0 |
| 0.9 | 36 | 1.54 / 0.94 | 0.41 / 0.33 | 0 / 0 | 1.43 / 0.99 | 0.29 / 0 |

The stronger pulse reaches a higher Re_peak at the same mean flow, so each diameter behaves
like a larger one with the gentle pulse: 0.5 mm like 0.7 mm, and 0.9 mm worse than 1 mm.

In absolute numbers and with the shear rate at the suture line:

| D1 [mm] | Sutured direct: backflow [µm] | OSI > 0.1 [µm] | Peak shear rate at the suture line [1/s] | Pressure drop, sutured direct / sutured graft [Pa] |
|---|---|---|---|---|
| 0.1 | 0 | 0 | 1320 | 40 / 45 |
| 0.3 | 0 | 0 | 1280 | 30 / 32 |
| 0.5 | 0 | 0 | 1300 | 26 / 27 |
| 0.7 | 105 | 0 | 1390 | 23 / 25 |
| 0.9 | 570 | 280 | 1470 | 22 / 23 |
| 1.0 | 850 | 510 | 1460 | 21 / 22 |

The peak shear rate at the suture line stays between 1300 and 1500 1/s at every size, above
the level of about 1000 1/s at which platelets are activated directly. It does not fall with
the vessel size, because the shear rate scales with Q/D³ and the flow law gives D^-0.24. The
graft adds 5 to 12 % to the pressure drop over the modelled segment (a few pascal).

## When is a graft not needed?

The plan fixed the rule before the runs: no graft is needed where the backflow is at most
15 % above its creeping-flow value **and** the OSI > 0.1 length stays below 0.1·D1; cases
that meet only one condition are "borderline". The boundaries, perforator pulse, 1:2:

| Criterion | Sudden step | Sutured direct |
|---|---|---|
| Backflow more than 5 % / 15 % / 30 % above the creeping value | from 0.17 / 0.27 / 0.36 mm | not applicable: no backflow at all up to 0.6 mm |
| OSI > 0.1 length reaches 0.1·D1 | from 0.50 mm | from 0.81 mm |
| First backflow at peak flow | at every diameter | at 0.7 mm |

- **Sudden step (the idealised worst case):** the backflow criterion gives 0.27 mm, close
  to the 0.26 mm predicted in the plan from the Study 1 data (0.18 and 0.35 mm were
  predicted for 5 and 30 %; found 0.17 and 0.36 mm). Between 0.27 and 0.5 mm the step is
  borderline: the backflow zone is larger than the creeping one but does not oscillate.
- **Hand-sewn joint (what is actually built):** no graft needed up to 0.6 mm, borderline
  at 0.7 and 0.8 mm, graft useful from about 0.8 mm.

| D1 | Sudden step | Sutured direct | Sutured direct, strong pulse |
|---|---|---|---|
| 0.1 to 0.2 mm | no graft needed | no graft needed | no graft needed (0.1 mm) |
| 0.3 to 0.4 mm | borderline | no graft needed | |
| 0.5 to 0.6 mm | graft or taper useful | no graft needed | borderline (0.5 mm) |
| 0.7 to 0.8 mm | graft or taper useful | borderline | |
| 0.9 mm and above | graft or taper useful | graft or taper useful | graft or taper useful (0.9 mm) |

The surgeon's own ladder (direct suture below a ratio of 1.5, graft above about 2.5) is for
vessels of 1.5 to 2.5 mm. This table says that for a ratio of 2 the direct suture can be
extended to smaller donors, as the surgeon reported from experience.

## Does D3 = √(D1·D2) hold?

Yes, in the sense of Study 1: it is in the middle of a flat optimum.

- **At every diameter the √(D1·D2) graft beats the sudden step:** the backflow behind the
  last suture line is 35 % shorter at 0.1 mm and 66 % shorter at 0.9 mm, and the OSI zone is
  gone or more than halved. In the sewn geometry the graft removes the disturbance wherever
  the direct joint has one (0.7 to 1 mm, and 0.5 and 0.9 mm with the strong pulse).
- **Graft diameters 1.3, 1.41 and 1.55 are tied** (Series A, long grafts, Re_peak 1 and 13):

  | Re_peak | D3 / D1 | Reversed wall, both suture lines [D1] | Backflow behind the second line [D1] | Recovery length [D1] |
  |---|---|---|---|---|
  | 1 | 1.3 | 0.23 | 0.19 | 0.79 |
  | 1 | 1.41 | 0.25 | 0.17 | 0.72 |
  | 1 | 1.55 | 0.23 | 0.13 | 0.63 |
  | 13 | 1.3 | 0.40 | 0.30 | 0.92 |
  | 13 | 1.41 | 0.40 | 0.22 | 0.84 |
  | 13 | 1.55 | 0.40 | 0.15 | 0.76 |

  A larger graft moves disturbance from the second suture line to the first; the total
  reversed wall length is the same within one cell. √(D1·D2) splits it equally, which is
  the reason for the rule. The claim is limited to these two Re values and a ratio of 2.

## Does the length rule hold?

Yes, with a floor: **L_min = max(0.5·D1, 0.14·Re_peak·(D3 − D1))**.

The test is how far the reattachment point behind the graft lies from its value behind a
long graft; within 5 % counts as "long enough".

| Series | D1 [mm] | Re_peak | Rule length [D1] | Graft length [D1] | Deviation from the long graft |
|---|---|---|---|---|---|
| A | 1 | 1 | 0.50 | 0.47 | −3.4 % |
| A | 1 | 13 | 0.75 | 0.55 / 1.09 | +5.3 % / +0.1 % |
| A | 1 | 24.4 | 1.40 | 0.83 / 1.67 | +21.5 % / +1.3 % |
| A | 1 | 44 | 2.53 | 1.34 / 2.68 | +41.2 % / +3.7 % |
| B | 0.7 | 13 | 0.75 | 0.75 / 0.89 / 1.12 | +0.7 % / 0.0 % / −0.3 % |
| B | 0.9 | 20 | 1.16 | 1.16 / 1.39 / 1.74 | +1.6 % / +0.8 % / +0.2 % |

![Deviation from the long-graft value against graft length over rule length](study5/results/img/scale_length_rule.png)

- Grafts at the rule length are within 4 %; grafts at about half the rule length are 5 to
  41 % off. The coefficient 0.14 of Study 1 needs no change between Re_peak 13 and 44.
- Below Re_peak about 9 the rule gives less than 0.5·D1. A 0.47 D1 graft at Re_peak 1 is
  3.4 % off, so 0.5·D1 is kept as a floor.
- **In practice the rule never binds at small sizes.** The shortest graft that can be sewn
  is 2.1 diameters (3 diameters at 0.1 mm), while the rule asks for 0.5 to 1.2 diameters
  below 1 mm. Any graft the surgeon can sew is long enough for the flow; the length is a
  surgical choice.

## Is the Reynolds number enough?

Series A changes Re_peak at a fixed 1 mm; Series B changes the diameter. If Re_peak alone
decided, cases with the same Re_peak would agree.

| Re_peak | 1 mm case (Series A) | Small-diameter case (Series B) | Womersley number, 1 mm / small | Backflow [D1], 1 mm / small | Difference |
|---|---|---|---|---|---|
| 0.42 | step 1 → 2 | 0.1 mm step | 0.75 / 0.07 | 0.243 / 0.257 | +6 % |
| 7.2 | step 1 → 2 | 0.5 mm step | 0.75 / 0.37 | 0.386 / 0.415 | +7 % |
| 13 | step 1 → 2 | 0.7 mm step | 0.75 / 0.52 | 0.607 / 0.602 | −1 % |
| 13 | step 1 → 2 | 0.5 mm step, strong pulse | 0.75 / 0.37 | 0.607 / 0.614 | +1 % |

![Backflow and OSI length against Re_peak, Series A and Series B](study5/results/img/scale_reynolds.png)

The pairs agree within 7 %, which is inside the numerical uncertainty of a backflow length
(about 10 %). So Re_peak predicts the result, and the rules of Studies 1 to 4 can be carried
to other sizes and flows through Re_peak. The remaining difference comes from the Womersley
number: in the smaller vessel the flow follows the pulse without delay (at 0.5 mm the
pulsatile peak value is within 3 % of a steady run).

## Sensitivity

| Changed | Case | Result |
|---|---|---|
| Flow law exponent n = 2.5 and 3 (base 2.76) | 0.3 mm step | backflow 0.33 and 0.29 D1 (base 0.30); OSI length unchanged (0.05 D1) |
| | 0.5 mm step | backflow 0.46 and 0.38 D1 (base 0.41); OSI length 0.13 and 0.10 D1 (base 0.10) |
| | 0.3 and 0.5 mm sutured direct | no backflow and no OSI zone in any of them |
| Viscosity 2.7 mPa·s (base 3.5; Fåhræus-Lindqvist effect) | 0.1 mm step and sutured direct | unchanged (0.259 against 0.257 D1; none) |
| Steady flow at the peak rate | 0.5 mm step | 0.427 D1 (pulsatile 0.415 D1) |
| Waist at the suture line 0 % and 25 % (base 15 %) | 0.3 mm sutured direct | no backflow and no OSI zone; peak shear rate 880 and 1950 1/s (base 1280) |
| Bite scaled with the vessel (0.15·D1) instead of the 0.125 mm floor | 0.3 mm sutured direct | no backflow and no OSI zone; peak shear rate 1780 1/s |

- The uncertain flow law moves a backflow length by about 10 % and does not change a
  decision in the tested cases.
- The lower viscosity of blood in very small vessels has no effect at 0.1 mm: the flow is on
  the creeping plateau either way.
- **The suture shape does not decide the flow pattern at 0.3 mm, but it decides the shear
  rate.** With no narrowing, as the surgeon aims for, the peak shear rate stays below the
  platelet level (880 1/s); with 25 % narrowing it doubles. This repeats the main finding
  of Study 3 at a small size.

The gated cases of the plan were not run, because their triggers were not met: the elastic
wall case at 0.5 mm (the sewn cases there have no backflow and no OSI zone, so no decision
lies near a threshold), the Carreau viscosity pair and a video.

## Clinical meaning

- **A diameter mismatch of 1:2 matters less in smaller vessels.** For hand-sewn end-to-end
  anastomoses of donors up to about 0.6 mm (perforator flaps, digital arteries,
  supermicrosurgery) the model shows no flow reason for a graft.
- **Between about 0.7 and 0.9 mm the benefit of a graft appears,** and it appears earlier
  in strongly pulsatile arteries. From there on the recommendations of Studies 1 to 4 apply.
- **Where a graft is used, √(D1·D2) and any sewable length are right.**
- **The suture line stays the weak point at every size.** The shear rate there is above
  the platelet activation level in all sewn cases with a narrowed lumen, and it does not
  fall in smaller vessels. Avoiding a narrowed suture line is as important at 0.3 mm as at
  1 mm, and in very small vessels, where the flow pattern is benign, it is the main thing
  the surgeon can influence. Thrombosis risk itself is not modelled.
- **Vessels of 1.5 to 2.5 mm** (the surgeon's main range in liver and flap surgery) are not
  part of this study: with the same flow law they lie above 1 mm in Re_peak, inside or
  beyond the range of Studies 1 to 4.

## Limitations

- **The blood flow in such vessels has not been measured** in the surgical setting. The
  flow law comes from retinal arteries and is anchored at one 1 mm value; the limits
  quoted above move with it (a different exponent moved backflow lengths by about 10 %).
  0.1 and 0.2 mm are exploratory.
- **One mismatch (1:2), flow from the small into the large vessel, end-to-end.** The
  reverse direction and side-to-end repairs, which the surgeon mentioned, are not covered.
- **Axisymmetric model.** The suture line is a closed ring; with the 4 to 6 stitches used
  at these sizes it represents the real lumen less well than at 1 mm.
- **Rigid walls, Newtonian blood, straight round vessels.** Study 4 found elastic walls
  to matter little at 1 mm; the stored volume relative to the flow is smaller still in
  smaller vessels. Blood as a suspension of cells (cell-free layer, plugging) is not
  modelled, and at 0.1 mm a red cell is 8 % of the diameter.
- **Wall shear is not thrombosis.** The study reports flow patterns and shear rates, not
  patency.
- **Numerical uncertainty:** backflow lengths about 10 % (steps) and 15 % (sewn walls);
  OSI lengths one mesh cell (0.02 to 0.04 D1). Decisions were taken on quantities that
  passed the convergence tests.

## Numerical notes

Details and all tables: [study5/PHASE0B_FINDINGS.md](study5/PHASE0B_FINDINGS.md).

- **Solver setting.** Below Re_peak about 10 the setting of Studies 1 to 4 is not converged
  in the time step (OSI lengths two to four times too long). Study 5 uses momentum predictor
  off with 3 outer correctors and a time step of at most T/4000 for all non-sutured Series B
  cases and Series A below Re_peak 10; it agrees with the old setting at Re_peak 24 and 44
  within 3 %. Studies 1 to 4 ran at Re_peak 44 and above and are not affected.
- **Benchmark.** Steady sudden expansions reproduce Oliveira 1998 within 1.5 % on a fine
  mesh (2.7 % on the working mesh at ratio 2).
- **Backflow measure.** Behind sharp steps the interpolated last reattachment point; on
  tapers and sewn walls the total reversed wall length. The function used in Studies 1 to 4
  counts only the first reversed stretch per suture line, which can miss the main zone on a
  sewn wall.
- **Backflow is taken exactly at peak flow.** Studies 1 to 4 sampled about 10 ms before the
  peak, when a large backflow zone is still growing. For the same case Study 5 therefore
  gives a longer zone (sudden step 1 → 2 at Re_peak 44: 1.88 mm against the published
  1.64 mm). Backflow lengths of Study 5 should not be mixed with those of Studies 1 to 4.
- **Study 3 recheck.** All 12 sewn 1 mm cases of Study 3 were rerun. Peak shear rates and
  backflow lengths are reproduced (apart from the sampling instant above). The published
  OSI > 0.1 lengths are too long where the disturbance is small or moderate (for example
  0.44 → 0.22 mm for the sewn graft, 0.38 → 0 mm for the suture line alone): the original
  runs contain wall-shear spikes. The conclusions of Study 3 stand; a correction note for
  its OSI lengths is pending.
- **Cost.** About 0.5 to 2 CPU hours per case at every diameter; 218 cases in 31 hours on
  10 cores.

## How to reproduce

```bash
python3 study5/make_study5.py a b_pilot b_rest b_len sens    # write the cases to study5/cases/
JOBS=9 NAME=s5 study5/run.sh $(ls study5/cases | grep -E "^(a_|b_|s_)")   # run in Docker (OpenFOAM v2512)
study5/status.sh                                             # progress
python3 study5/analyze_study5.py                             # study5/results/metrics.csv
python3 study5/compare_scale.py                              # study5/results/scale.md and graphs
```

`make_study5.py --list` shows all case groups, including the Phase 0b groups `q2` to `q9`.
All tables of this page are in [study5/results/scale.md](study5/results/scale.md).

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
