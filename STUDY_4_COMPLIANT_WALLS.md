# Study 4: compliant (elastic) walls

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · **Study 4: compliant walls**

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Opus 5.5** (Anthropic) in Claude Code, under the author's direction.

Step 6 of the project. Studies 1 to 3 used rigid walls. Real vessels widen with every
heartbeat, and a vein graft is stiffer than an artery at arterial pressure, so the
diameter step at a suture line changes during the beat. This study asks whether that
wall motion, and the stiffness (compliance) mismatch between artery and vein, changes
the disturbed flow and the conclusions of Studies 1 to 3.
Model, metrics and references are described in the [README](README.md#model).

## Contents

- [Setup](#setup)
- [Where the wall values come from](#where-the-wall-values-come-from)
- [How much does the wall move?](#how-much-does-the-wall-move)
- [Compliant vs rigid walls](#compliant-vs-rigid-walls)
- [Compliance mismatch on its own](#compliance-mismatch-on-its-own)
- [Earlier, larger compliance values](#earlier-larger-compliance-values)
- [Videos](#videos)
- [Answers](#answers)
- [Clinical meaning](#clinical-meaning)
- [Numerical notes](#numerical-notes)

---

## Setup

**Wall model: prescribed motion, not full fluid-structure interaction.** The wall
radius follows the pulse pressure:

R(x, t) = R0(x) · (1 + Cd(x) · Δp(t))

with R0 the radius at diastole, Cd the diametral compliance (relative diameter change
per mmHg, half the area compliance C) and Δp(t) the pulse pressure above diastole.

| Wall | Diametral compliance Cd [%/100 mmHg] | Diameter change per beat (40 mmHg) | Main source |
|---|---|---|---|
| Native artery (donor, recipient) | 3.0 | 1.2 % | human artery at mean 90 to 100 mmHg [[14]](README.md#ref-14); in vivo radial artery [[15]](README.md#ref-15), [[16]](README.md#ref-16) |
| Saphenous vein graft | 1.5 | 0.6 % | human saphenous vein at mean 100 mmHg [[14]](README.md#ref-14); in vivo vein grafts [[25]](README.md#ref-25) |
| ePTFE prosthesis ("stiff graft") | 0.9 | 0.36 % | ePTFE at mean 100 mmHg [[14]](README.md#ref-14) |
| "Over-compliant" graft | 6.0 (2 × artery) | 2.4 % | hypothetical (a vein is this soft only at venous pressure [[14]](README.md#ref-14), [[27]](README.md#ref-27), [[28]](README.md#ref-28)) |
| Upper bound (sensitivity case) | 15 | 6 % | 0.7 mm digital artery, one conference abstract with high measurement uncertainty [[17]](README.md#ref-17) |

Where every value comes from, and why the first version of this study used larger
ones: [Where the wall values come from](#where-the-wall-values-come-from).

- **Pulse pressure:** 40 mmHg (systolic minus diastolic), the same at every position.
  At 1 mm the pulse is not damped yet (see the sources below). Its upstroke starts together with the flow upstroke of the inlet heartbeat, it peaks
  35 ms after peak flow, has a dicrotic notch at the flow minimum (valve closure) and
  decays through diastole (red curve in the videos). No phase lag along the vessel is
  needed: a pulse wave at 5 to 10 m/s crosses the 30 mm model in 3 to 6 ms.
- **Suture lines:** Cd changes smoothly (cosine blend) over 1 mm centred on a sudden
  step, or over the length of a taper, so the wall does not tear.
- **Elastic region:** donor, graft and the first 7 mm of the recipient; then the wall
  turns rigid over 2 mm. The rest of the recipient is only an outlet extension. If all of
  it is elastic it stores more blood in systole than the 1 mm donor delivers, and flow
  is sucked back in through the outlet (seen in a first run with the larger compliance
  values: up to −0.19 mL/s for 1 → 3 mm).
- **Solver:** `pimpleFoam` on a moving mesh (`dynamicMotionSolverFvMesh`,
  `displacementLaplacian`), still a 2D axisymmetric 5° wedge. The wall points get the
  displacement above, the inside of the mesh follows a Laplace equation, the wall
  velocity boundary condition is `movingWallVelocity`. Inflow, blood and mesh are the
  same as in Studies 1 to 3.

| Case group | Cases | Rigid twin |
|---|---|---|
| Moving-mesh check, C = 0 | direct 1 → 2 mm, sudden | Study 1 |
| Direct, artery / artery | 1 → 2 mm sudden and 7° taper; 1 → 3 mm sudden | Studies 1 and 2 |
| Upper bound, 6 % per beat | direct 1 → 2 mm, sudden | Study 1 |
| Graft √(D1·D2), artery / vein / artery | 1 → 1.41 → 2 mm, L = 5 mm, sudden and 7° tapers | Studies 1 and 2 |
| Graft compliance sweep, sudden | graft as stiff as ePTFE, as the vein, as the artery, 2 × the artery | Study 1 |
| Compliance mismatch only | straight 1 mm vessel with a rigid 5 mm segment | Study 1 (1 → 1 mm) |
| Sutured geometry, artery / artery and artery / vein / artery | direct 1 → 2 mm and graft 1 → 1.41 → 2 mm, L = 5 mm, with dilation, waist and gathered end | Study 3 |

13 cases (`experiments/step6_*`). All metrics are evaluated on the moving wall, over
heartbeats 2 and 3 as before. Two new measures: the **wall distension** of each section
and the **dynamic step**, the radius ratio across a suture line during the heartbeat.

## Where the wall values come from

**How much does a 1 mm artery widen per heartbeat?** ΔD/D = Cd · Δp =
3.0 %/100 mmHg × 40 mmHg = **1.2 %** of the diameter, about 6 µm in radius. The measured
range for small muscular arteries is about 1.5 to 6 % per beat; the model uses the lower,
better documented part (radial artery data) and tests 6 % as an upper bound.

**Definitions.** Diametral compliance Cd = (D_sys − D_dia) / D_dia / (p_sys − p_dia), in
%/100 mmHg; area distensibility ≈ 2 · Cd for small strains; Peterson's elastic modulus
Ep = Δp · D / ΔD [[32]](README.md#ref-32), [[33]](README.md#ref-33), [[30]](README.md#ref-30). Values below are converted to Cd.

**Compliance depends strongly on pressure.** Arteries and veins are soft at low pressure
and stiffen as collagen fibres take up the load. Veins are very compliant up to about
35 to 50 mmHg and nearly inextensible above it [[27]](README.md#ref-27), [[28]](README.md#ref-28). The value that matters is the
one at the operating pressure (mean about 90 to 100 mmHg in a free flap artery).

| Value | Number | Source | Species, vessel | Method |
|---|---|---|---|---|
| Artery Cd, averaged over mean 30 to 100 mmHg | 8.0 ± 5.9 %/100 mmHg | Tai et al. 2000 [[6]](README.md#ref-6); thesis [[14]](README.md#ref-14) | human external iliac artery (about 7 mm), ex vivo | pulsatile flow phantom, Millar catheter, ultrasound wall tracking; pulse 60 mmHg |
| Artery Cd at mean 100 mmHg (90 mmHg) | **2.6 ± 0.8 (3.2 ± 0.85)** %/100 mmHg | Tai thesis, Table 3.3 [[14]](README.md#ref-14) | same | same |
| Vein Cd at mean 30 / 100 mmHg | 21 ± 11 / **1.5 ± 0.4** %/100 mmHg | Tai thesis, Table 3.3 [[14]](README.md#ref-14) | human saphenous vein, ex vivo | same |
| ePTFE Cd at mean 100 mmHg | **0.9 ± 0.1** %/100 mmHg (1.2 averaged) | Tai thesis [[14]](README.md#ref-14); [[6]](README.md#ref-6) | ePTFE graft | same |
| Radial artery Cd | about 2.8 %/100 mmHg (at 100 mmHg) | Laurent et al. 1994 [[15]](README.md#ref-15) | human radial artery, 2.5 mm, in vivo | echo tracking + finger pressure |
| Radial artery Cd | about 3.6 %/100 mmHg (carotid 14) | Bortolotto et al. 1999 [[16]](README.md#ref-16) | human radial artery, 2.5 mm, in vivo | echo tracking; muscular arteries do not stiffen with age |
| Muscular vs elastic arteries | brachial 3.8 to 6.2, carotid 13 %/100 mmHg | Shlimon et al. 2024 [[18]](README.md#ref-18) | human brachial, carotid, in vivo | ultrasound wall tracking |
| Digital artery | 6.5 to 9 % per beat (likely too high) | Bruno et al. 2018 [[17]](README.md#ref-17) | human palmar digital artery, 0.7 mm, in vivo | 70 MHz ultrasound; conference abstract, repeatability about 26 % |
| Vein graft in vivo | 1.74 ± 0.72 %/100 mmHg | Cambria et al. 1987 [[25]](README.md#ref-25) | human saphenous vein grafts, about 14 weeks after surgery | non-invasive in vivo measurement |
| Vein graft stiffening | pulse wave velocity 17.2 → 23.2 m/s in 6 months (about 40 % stiffer) | Owens et al. 2006 [[26]](README.md#ref-26) | human leg vein grafts, in vivo | ultrasound |
| Vein at arterial pressure | nearly inextensible above 35 to 50 mmHg; arterialised grafts "virtually noncompliant" | Dobrin et al. 1988 [[27]](README.md#ref-27); Wesly et al. 1975 [[28]](README.md#ref-28) | dog and human veins | static pressure-diameter, in vitro |
| Older vein value | 4.4 %/100 mmHg (artery 5.9) | Walden et al. 1980 [[29]](README.md#ref-29), as tabulated by Camasão and Mantovani 2021 [[30]](README.md#ref-30) | human femoral artery, saphenous vein | compiled |
| Pulse pressure along the tree | still pulsatile in arterioles above about 50 to 70 µm; 2 to 4 mmHg in capillaries | Zweifach 1974 [[21]](README.md#ref-21) | cat mesentery | micropipette pressure |
| Pulse pressure in small arterioles | 30 ± 3 mmHg | Baumbach et al. 1991 [[22]](README.md#ref-22) | rat pial arterioles | micropipette pressure |
| Mean pressure at a 100 µm artery | 64 % of aortic mean | Fenger-Gron et al. 1995 [[23]](README.md#ref-23) | conscious rat, mesentery | catheters |
| Pulse amplification to the arm | carotid to radial +13 to +20 % | Segers et al. 2009 [[20]](README.md#ref-20) | 1873 healthy adults | tonometry |
| Finger vs brachial pressure | finger pulse about 5 mmHg wider than brachial | Bos et al. 1996 [[19]](README.md#ref-19) | 57 elderly subjects | Finapres vs brachial catheter |
| Rat femoral artery pressure | 137 / 99 mmHg, pulse about 38 mmHg | Basu et al. 2010 [[24]](README.md#ref-24) | anaesthetised rats | femoral catheter |

**Why the first version of this study used larger values.** It took 8.0 %/100 mmHg for the
artery, Tai's average over mean pressures 30 to 100 mmHg [[6]](README.md#ref-6). That average includes
the soft low-pressure range and is about 3 times the value at arterial pressure. The
vein value 4.4 was not from Tai but from an older table [[29]](README.md#ref-29), [[30]](README.md#ref-30). Both overstated the
wall motion (3.2 % for the artery instead of 1.2 %). The conclusions did not change; see
[Earlier, larger compliance values](#earlier-larger-compliance-values).

**What is not known.** No in vivo compliance measurement of 1 mm microsurgical donor
arteries or of 1 mm vein grafts was found; the artery value comes from 2.5 to 7 mm
muscular arteries. A freshly sutured free flap artery may also differ (denervated, under
anaesthesia, after vasodilator drugs or with spasm), and vein grafts stiffen further as
they arterialise over weeks to months [[25]](README.md#ref-25), [[26]](README.md#ref-26).

## How much does the wall move?

| Case | Diameter change donor / graft / recipient | Radius ratio across the suture(s): diastole → range over the beat |
|---|---|---|
| Direct 1 → 2 mm [artery / artery] | 1.20 / 1.20 % | 2.0000 → 2.0000 to 2.0000 |
| Direct 1 → 2 mm [upper bound / upper bound] | 5.97 / 5.97 % | 2.0000 → 2.0000 to 2.0000 |
| Direct 1 → 2 mm, taper 7° [artery / artery] | 1.19 / 1.19 % | 2.0000 → 2.0000 to 2.0000 |
| Direct 1 → 3 mm [artery / artery] | 1.19 / 1.19 % | 3.0000 → 3.0000 to 3.0000 |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / vein / artery] | 1.20 / 0.60 / 1.20 % | 1.4100 → 1.4017 to 1.4100; 1.4184 → 1.4184 to 1.4269 |
| Graft 1.41 mm × 5 mm, 1 → 2 mm, taper 7° [artery / vein / artery] | 1.20 / 0.60 / 1.20 % | 1.4100 → 1.4017 to 1.4100; 1.4184 → 1.4184 to 1.4269 |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / artery / artery] | 1.19 / 1.19 / 1.19 % | 1.4100 → 1.4100 to 1.4100; 1.4184 → 1.4184 to 1.4184 |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / ePTFE / artery] | 1.19 / 0.36 / 1.19 % | 1.4100 → 1.3983 to 1.4100; 1.4184 → 1.4184 to 1.4303 |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / 2× artery / artery] | 1.19 / 2.39 / 1.19 % | 1.4100 → 1.4100 to 1.4266; 1.4184 → 1.4019 to 1.4184 |
| Direct 1 → 2 mm, sutured [artery / artery] | 1.19 / 1.19 % | 2.0000 → 2.0000 to 2.0000 |
| Graft 1.41 mm × 5 mm, 1 → 2 mm, sutured [artery / vein / artery] | 1.19 / 0.60 / 1.19 % | 1.4100 → 1.4017 to 1.4100; 1.4184 → 1.4184 to 1.4269 |
| Straight 1 mm, 5 mm segment [artery / rigid / artery] | 1.19 / 0.00 / 1.19 % | 1.0000 → 0.9882 to 1.0000; 1.0000 → 1.0000 to 1.0119 |

![Wall distension, dynamic step and flow](results/img/step6_wall_motion.png)

- With the literature values the wall moves only 0.4 to 1.2 % of its diameter (2 to
  12 µm in radius), against a geometric step of 41 to 200 % at a suture line.
- A stiff graft makes the first suture step **smaller** in systole (the artery before
  it widens more) and the second one **larger**; a soft graft does the opposite. The
  largest dynamic change, with an ePTFE-like graft, is 1.410 → 1.398 and 1.418 → 1.430:
  below 1 % of the radius.
- The elastic wall stores blood in systole and releases it in diastole. The peak
  outflow at the end of the model is 1 to 6 % lower than the peak inflow (13 % in the
  upper-bound case); the mean flow is unchanged. The volume check (stored volume vs.
  inflow minus outflow) agrees to 0.15 %.

## Compliant vs rigid walls

Values are rigid / compliant; the Images column links both cases at peak systole. Min shear ratio: lowest time-averaged wall shear divided
by the local Poiseuille value (1 = undisturbed), as in
[Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md#setup).

| Case | Recirculation at peak systole [mm] | OSI > 0.1 wall length [mm] | Max OSI | Max RRT [1/Pa] | Min shear ratio | Images |
|---|---|---|---|---|---|---|
| Moving-mesh check: direct 1 → 2 mm [rigid / rigid] | 1.64 / 1.56 | 1.20 / 1.20 | 0.472 / 0.474 | 275 / 275 | 0.03 / 0.03 | [rigid](results/img/step1_direct_D2-2.0mm.png) · [moving mesh](results/img/step6_rigid_direct_D2-2.0mm.png) |
| Direct 1 → 2 mm [artery / artery] | 1.64 / 1.88 | 1.20 / 1.20 | 0.472 / 0.468 | 275 / 277 | 0.03 / 0.03 | [rigid](results/img/step1_direct_D2-2.0mm.png) · [compliant](results/img/step6_direct_D2-2.0mm.png) |
| Direct 1 → 2 mm [upper bound / upper bound] | 1.64 / 1.48 | 1.20 / 1.20 | 0.472 / 0.482 | 275 / 473 | 0.03 / 0.02 | [rigid](results/img/step1_direct_D2-2.0mm.png) · [compliant](results/img/step6_direct_D2-2.0mm_upper.png) |
| Direct 1 → 2 mm, taper 7° [artery / artery] | 0.00 / 0.00 | 0.00 / 0.00 | 0.000 / 0.003 | 12 / 13 | 0.74 / 0.73 | [rigid](results/img/step5_direct_D2-2.0mm.png) · [compliant](results/img/step6_direct_D2-2.0mm_taper.png) |
| Direct 1 → 3 mm [artery / artery] | 2.20 / 2.04 | 3.60 / 3.76 | 0.497 / 0.494 | 4121 / 3971 | 0.01 / 0.01 | [rigid](results/img/step1_direct_D2-3.0mm.png) · [compliant](results/img/step6_direct_D2-3.0mm.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / vein / artery] | 0.88 / 0.96 | 0.40 / 0.40 | 0.380 / 0.374 | 163 / 166 | 0.05 / 0.05 | [rigid](results/img/step2_graft_D2-2.0mm_L5mm.png) · [compliant](results/img/step6_graft_D2-2.0mm_L5mm_vein.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm, taper 7° [artery / vein / artery] | 0.00 / 0.00 | 0.00 / 0.00 | 0.000 / 0.003 | 12 / 12 | 0.72 / 0.71 | [rigid](results/img/step5_graft_D2-2.0mm_L5mm.png) · [compliant](results/img/step6_graft_D2-2.0mm_L5mm_vein_taper.png) |
| Direct 1 → 2 mm, sutured [artery / artery] | 1.43 / 1.43 | 1.34 / 1.85 | 0.457 / 0.449 | 256 / 233 | 0.04 / 0.04 | [rigid](results/img/step5_real_D2-2.0mm.png) · [compliant](results/img/step6_real_direct_D2-2.0mm.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm, sutured [artery / vein / artery] | 0.49 / 0.49 | 0.44 / 0.57 | 0.442 / 0.468 | 40 / 41 | 0.10 / 0.12 | [rigid](results/img/step5_real_graft_D2-2.0mm_L5mm.png) · [compliant](results/img/step6_real_graft_D2-2.0mm_L5mm_vein.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / artery / artery] | 0.88 / 0.88 | 0.40 / 0.40 | 0.380 / 0.378 | 163 / 157 | 0.05 / 0.05 | [rigid](results/img/step2_graft_D2-2.0mm_L5mm.png) · [compliant](results/img/step6_graft_D2-2.0mm_L5mm_matched.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / ePTFE / artery] | 0.88 / 0.88 | 0.40 / 0.40 | 0.380 / 0.372 | 163 / 170 | 0.05 / 0.05 | [rigid](results/img/step2_graft_D2-2.0mm_L5mm.png) · [compliant](results/img/step6_graft_D2-2.0mm_L5mm_stiff.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm [artery / 2× artery / artery] | 0.88 / 0.88 | 0.40 / 0.40 | 0.380 / 0.386 | 163 / 144 | 0.05 / 0.05 | [rigid](results/img/step2_graft_D2-2.0mm_L5mm.png) · [compliant](results/img/step6_graft_D2-2.0mm_L5mm_compliant.png) |
| Straight 1 mm, 5 mm segment [artery / rigid / artery] | 0.00 / 0.00 | 0.00 / 0.00 | 0.000 / 0.000 | 1 / 1 | 1.00 / 0.97 | [rigid](results/img/step1_direct_D2-1.0mm.png) · [compliant](results/img/step6_straight_D2-1.0mm_rigidgraft.png) |

![Wall profiles, compliant vs rigid](results/img/step6_wall_profiles.png)

- **The moving-mesh solver reproduces the rigid results.** With C = 0 every metric
  equals Study 1 except the reattachment point, which moves by one axial cell
  (0.08 mm): recirculation 1.64 → 1.56 mm. Read differences of about ±0.1 to 0.2 mm in
  the recirculation length (a snapshot at peak systole) as mesh and phase noise.
- **Elastic walls change the disturbed flow only a little.** The wall length with
  OSI > 0.1 is the same in every idealised case (within 0.2 mm), the maximum OSI
  within 0.01.
  The backflow zone at peak systole changes by −7 to +15 %, max RRT by −12 to +4 %.
- **Upper bound (6 % per beat):** OSI > 0.1 length and max OSI are still unchanged,
  but the largest RRT, in the core of the vortex behind the step, rises from 275 to
  473 1/Pa (+72 %). Only a wall at least 5 times more elastic than the literature value
  for small arteries changes the flow noticeably, and then only inside an already
  disturbed zone.
- **Tapers stay free of disturbed flow:** with 7° tapers (direct 1 → 2 mm, and graft
  1 → 1.41 → 2 mm with a vein graft) there is still no backflow and no OSI > 0.1; the
  largest OSI is 0.003, the min shear ratio 0.71 to 0.73 (rigid 0.72 to 0.74).
- **Sutured geometry (Study 3):** the backflow is unchanged (1.43 and 0.49 mm), max
  OSI changes by at most 0.03 and max RRT by at most 9 %. The OSI > 0.1 length grows
  (direct 1.34 → 1.85 mm, graft 0.44 → 0.57 mm) without the zone moving or getting
  longer: with rigid walls the OSI dips just below 0.1 in the middle of the zone behind
  the suture, and the wall motion lifts it just above. Details:
  [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md#with-elastic-walls).
- Far downstream nothing changes: the recipient wall shear still follows
  Poiseuille's law (0.11 Pa for 2 mm).

## Compliance mismatch on its own

A straight 1 mm artery with a **rigid** 5 mm segment in the middle (the most extreme
mismatch: elastic, rigid, elastic) has no geometric step at all, so any disturbance
comes from the mismatch alone.

- The dynamic step is 1.2 % of the radius in systole (1.00 → 0.988 into the rigid
  segment, 1.00 → 1.012 out of it).
- Result: **no backflow, max OSI 0.0001**, min shear ratio 0.97. The wall shear
  dips by about 3 % where the stiff segment begins and rises again behind it
  (right column of the profile figure).

So at this flow (Re_peak = 44, Womersley 0.75 to 2.2) a compliance mismatch does not
create disturbed flow by itself. The wall motion is too small and too slow compared
with the flow for the fluid to separate from the wall. Experiments and simulations of
larger end-to-end anastomoses (rigid graft in a compliant artery) report a 15 to 23 %
lower distal mean wall shear rate from the mismatch [[34]](README.md#ref-34), [[35]](README.md#ref-35), [[36]](README.md#ref-36), with 2 to 10 % arterial
diameter change and higher Reynolds numbers; at the 1 mm scale the effect here is smaller.

## Earlier, larger compliance values

The first version of this study used artery 8.0, vein 4.4 and ePTFE 1.2 %/100 mmHg
(3.2 % diameter change for the artery, 2.7 times the literature value at arterial
pressure; see [Where the wall values come from](#where-the-wall-values-come-from)). With
those values the backflow zone changed by −11 to +10 %, max RRT by −6 to +15 %
(ePTFE graft 188, matched 154 1/Pa), and the outlet flow dipped below zero by 2 to 22 % of
the peak inflow. The conclusions were the same; with the literature values all
differences are smaller still.

## Videos

4K (3840 × 2160), 30 fps, H.264. Each video first shows the whole anastomosis during
the 3rd heartbeat (0.857 s in 5 s, slow motion), then the same heartbeat zoomed on the
upper wall at every suture line or taper.

**Read this first:** in the flow view the radial wall motion is **drawn 10 times larger
than it really is**, otherwise it could not be seen: the true change is at most 1.2 % of
the diameter (6 µm for the 1 mm artery), which is less than one pixel even in 4K. Every
frame says so in red, with the true maximum. The grey line is the wall at rest. The
true, not exaggerated wall motion is plotted below the flow view (bottom right),
together with the inlet flow, the pulse pressure and a time marker (bottom left).
Colours: velocity magnitude; white: streamlines; black: axial velocity = 0, the edge of
the backflow zone.

| Video | Shows | Length | Size |
|---|---|---|---|
| [step6_direct_D2-2.0mm.mp4](results/video/step6_direct_D2-2.0mm.mp4) | Direct 1 → 2 mm, sudden step, elastic artery on both sides: the backflow vortex behind the step grows and shrinks with the heartbeat | 10 s (overview + 1 zoom) | 17.0 MB |
| [step6_graft_D2-2.0mm_L5mm_vein.mp4](results/video/step6_graft_D2-2.0mm_L5mm_vein.mp4) | Vein graft 1 → 1.41 → 2 mm, sudden steps: two small vortices; the stiffer vein widens half as much as the arteries | 15 s (overview + 2 zooms) | 18.9 MB |
| [step6_graft_D2-2.0mm_L5mm_vein_taper.mp4](results/video/step6_graft_D2-2.0mm_L5mm_vein_taper.mp4) | Same graft with 7° tapers: the flow follows the moving wall without any backflow | 15 s (overview + 2 zooms) | 24.1 MB |

The video files are not in git (`results/video/` is ignored, 57 MB in total); they
are shared through Google Drive, and the links above work only in a local copy.
`scripts/paraview_video.py` renders them again from the simulation results.

Still frame (zoom on the first suture line of the vein graft at peak pressure):

![Video frame](results/img/step6_video_frame.png)

## Answers

**1. Does a compliance mismatch create disturbed flow on its own?** No, not at this
flow. Even a rigid segment in an elastic artery (a stronger mismatch than any real
graft) gives no backflow and a maximum OSI of 0.0001; the wall shear changes by about
3 %. The reason is the size of the effect: with literature compliance values the dynamic
step at a suture line is about 1 % of the radius, while the geometric steps that cause
backflow in Study 1 are 40 to 200 %.

**2. Does it change the conclusions of Studies 1 to 3?** No.
- **D3 = √(D1·D2)** stays the right graft diameter: the elastic graft cases have the
  same backflow (0.88 to 0.96 mm vs 1.88 mm for the direct suture) and the same
  OSI > 0.1 length (0.40 vs 1.20 mm) as with rigid walls.
- **L_min = 0.14·Re_peak·(D3 − D1)** is unchanged: the recovery behind each suture is
  set by the geometric step, and the 5 mm graft (above L_min = 2.5 mm) still separates
  the two disturbed zones completely.
- **Tapers of 14° or less** remain free of disturbed flow (7° tested with elastic walls).
- **The sutured geometry** (Study 3) keeps its backflow lengths, and the vein graft
  still cuts the backflow from 1.43 to 0.49 mm.
- This also holds for the upper bound of 6 % per beat, which only raises the residence
  time inside the vortex of an already disturbed sudden step.

**3. Is a compliant vein graft better or worse than a stiff one?** For the blood flow it
hardly matters. Across the sweep from ePTFE-stiff to twice as soft as the artery, the
backflow length and the OSI > 0.1 length do not change, max OSI changes by 0.014 and max
RRT by about 15 % (stiff graft 170, vein 166, matched 157, over-compliant 144 1/Pa).
A very stiff graft is slightly the worst. The well-known clinical benefit of compliance
matching [[7]](README.md#ref-7), [[8]](README.md#ref-8), [[29]](README.md#ref-29) therefore cannot come from the flow pattern at the suture line; it
must come from the wall mechanics (stress concentration and the hypercompliant zone at
the suture line [[8]](README.md#ref-8), [[31]](README.md#ref-31), intimal hyperplasia), which this model does not include.

## Clinical meaning

A 1 mm artery widens by only about 1 % per heartbeat, a vein graft by about half of
that. The surgical recommendations of Studies 1 to 3 therefore hold for elastic
vessels: the geometry of the transition (diameter ratio, taper angle, graft diameter and
length) controls the disturbed flow, and wall elasticity changes it by about 15 % at
most. Choosing a graft for its compliance is still sensible, but for wall-mechanical
reasons (suture line stress, intimal hyperplasia [[8]](README.md#ref-8)), not to improve the flow pattern
at the anastomosis.

All tables: [results/compliant.md](results/compliant.md).

## Numerical notes

<details>
<summary>Moving mesh, conservation checks and limits of the wall model</summary>

- The wall displacement is set point by point from the undeformed mesh
  (`constant/polyMesh/points`) in a `codedFixedValue` point boundary condition:
  d = (0, y0, z0) · Cd(x) · Δp(t), i.e. a pure radial stretch. Inlet and outlet points
  slide radially (`fixedNormalSlip`); the inlet Poiseuille profile uses the current inlet
  radius, so the prescribed inflow Q(t) is unchanged.
- Volume conservation: the time integral of (inflow − outflow) equals the change of the
  vessel volume to 0.15 % of that change in every case (C = 0: 10⁻⁹).
- Time step and solver settings are the same as in Studies 1 to 3 (ν·Δt/Δr²_min ≤ 3.5
  for the taper meshes); `correctPhi` is on, the mesh moves once per time step.
- Because both the inflow and the wall motion are prescribed, the extra volume the
  elastic region takes up during the fast pressure upstroke (about 0.1 s) is partly drawn
  back through the outlet: the outflow can become slightly negative for a moment
  (at most 0.8 % of the peak inflow with the literature values, 18 % in the 6 % upper-bound
  case). In the rigid outlet extension this gives a tiny OSI (at most 0.003 with the
  literature values), far below
  the 0.1 threshold, and it does not reach the suture lines.
  A coupled model (pressure from the flow, a Windkessel at the outlet) would avoid this.
- The pulse pressure is imposed, not computed from the flow; the wall has no inertia
  and no viscoelastic damping; the suture line itself is not modelled as a stiffer ring;
  the compliance values come from 2.5 to 7 mm arteries and saphenous vein, since no
  measurement exists for 1 mm microsurgical vessels (see
  [Where the wall values come from](#where-the-wall-values-come-from)).

</details>

---

References [6] to [8] and [14] to [36] are listed in the [README](README.md#references).

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · **Study 4: compliant walls**
