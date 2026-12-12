# Study 3: a real sutured anastomosis

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · **Study 3: sutured anastomosis** · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · [Study 5: small diameters](STUDY_5_SMALL_DIAMETERS.md)

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Opus 5.5** (Anthropic) in Claude Code, under the author's direction.

## Summary for clinicians

- **Question:** what does a usual hand-sewn end-to-end anastomosis with a size mismatch
  (smaller end dilated, larger end gathered with unequal bites) do to the blood flow,
  compared with an abrupt step ([Study 1](STUDY_1_SUDDEN_STEPS.md)) and a gentle wedge-excision
  taper ([Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md))?
- **What was simulated:** a lumen shape built from published measurements: a dilated
  smaller end, a 15 % narrowing at the suture line, and a short, steep gathered larger
  end; 12 cases, with and without a vein graft, plus variations of the uncertain parts.
- **Sutured direct 1:2 anastomosis:** behaves almost like an abrupt step (backflow zone
  1.43 mm vs 1.64 mm); a gentle taper has none.
- **Vein graft of √(D1·D2):** cuts the backflow zone by about two thirds (to 0.49 mm).
  For 1:3, one sutured graft is not enough.
- **The narrowing at the suture line matters most.** Without it the graft case had no
  backflow; with 25 % narrowing it was worse than an abrupt step. The suture line alone
  tripled the peak shear rate, well above the level at which platelets are activated.
- **Practical take-away:** dilate the smaller end and avoid bites and knots that pull
  the wall into the lumen; with dilation and unequal bites, a vein graft of √(D1·D2) is worth it.

[Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md) showed that a gentle 7° taper removes
the disturbed flow completely. That taper is the wedge-excision technique, a
deliberately built gradual transition. Most anastomoses with a size mismatch are
sewn differently: the smaller end is dilated and the larger end is gathered with
unequal suture bites. This study builds that geometry from the literature and
compares it with the sudden step of [Study 1](STUDY_1_SUDDEN_STEPS.md) and the
7° taper of Study 2. Model and metrics are described in the
[README](README.md#model).

## Contents

- [Summary for clinicians](#summary-for-clinicians)
- [Terms](#terms)
- [What the literature says](#what-the-literature-says)
- [The sutured geometry model](#the-sutured-geometry-model)
- [Why the suture line looks like a pinched ring](#why-the-suture-line-looks-like-a-pinched-ring)
- [Results](#results)
- [Sensitivity](#sensitivity)
- [Graft length](#graft-length)
- [With elastic walls](#with-elastic-walls)
- [Clinical meaning](#clinical-meaning)
- [Video](#video)
- [Limitations](#limitations)
- [Numerical notes](#numerical-notes)
- [References](#references)

---

## Terms

- **D1, D2, D3, L:** donor diameter (1 mm), recipient diameter, vein graft diameter, graft length.
- **Dilation, waist, gather:** the three parts of the modelled suture line: the
  mechanically dilated end of the smaller vessel, the narrowing ("waist") of the lumen
  right at the suture line where each stitch draws in the wall, and the larger vessel's
  end gathered by unequal bites into a short, steep funnel.
- **Axisymmetric model:** the vessel is treated as perfectly round, so every feature runs
  all the way round the circumference. Individual stitches cannot be represented (see
  [below](#why-the-suture-line-looks-like-a-pinched-ring)).
- **Recirculation (backflow) zone:** a slow eddy just past a widening where blood near the
  wall flows backwards; trapped blood (stasis) favours thrombosis (Virchow's triad).
- **Wall shear stress (WSS):** the frictional drag of the flowing blood on the
  endothelium, in Pa. Below about 0.4 Pa it is associated with atherosclerosis [[1]](#ref-1).
- **Shear rate:** how fast the blood velocity changes from the wall inwards, in 1/s
  (WSS = blood viscosity × shear rate). Very high shear rates, as at a narrowing, can
  activate platelets directly [[2]](#ref-2).
- **Oscillatory shear index (OSI):** how much the wall shear reverses direction during the
  heartbeat, from 0 to 0.5 [[3]](#ref-3). Low and oscillating WSS is linked to intimal
  thickening [[4]](#ref-4) and to intimal hyperplasia at graft anastomoses [[5]](#ref-5).
- **Relative residence time (RRT):** how long blood stays near the wall, from TAWSS and OSI [[6]](#ref-6).
- **Min shear ratio:** the lowest time-averaged WSS divided by the value for undisturbed
  (Poiseuille) flow of the same size: 1 means undisturbed, near 0 means the flow detaches.
- **Re_peak, L_min:** the peak-systole Reynolds number (44 here, smooth laminar flow) and the
  minimum graft length rule from [Study 1](STUDY_1_SUDDEN_STEPS.md#graft-sizing-rule).

## What the literature says

The anastomosis literature in the project's reference folder was read with one
question in mind: what does the lumen of a hand-sewn end-to-end anastomosis with a
size mismatch look like?

| Source | What it gives for the geometry |
|---|---|
| Rickard et al. 2009 [[7]](#ref-7) (CFD of 1:2 and 1:3 microarterial anastomoses) | Four mismatch techniques. For 1:2, the **wedge excision** of the larger vessel works best with a wedge length of 2 × its diameter (least flow separation); a shorter wedge or a 1:3 mismatch separates more. By our geometric conversion the long wedge is a 7.1° half-angle, a wedge of 1 × the diameter about 14°. |
| Nocini et al. 2025 [[8]](#ref-8) (review of 14 mismatch techniques) | For moderate mismatch the usual way is to **dilate the smaller end** mechanically and to **gather the excess circumference of the larger end with unequal suture bites**; a vein graft is placed in the same way. (The authors' own preference is dilation plus an oblique cut of the smaller end for a mismatch below about one third, and end-to-side above it.) |
| Wain et al. 2014 [[2]](#ref-2) (CFD of sutured vs coupled anastomoses) | 10-0 nylon suture 0.03 mm thick, about 10 sutures for a 1 mm artery, wall 0.1 mm; sutured anastomoses raise the shear rate locally; above about 1000 1/s platelets activate directly. |
| Al-Sukhun et al. 2007 [[9]](#ref-9) (finite elements of microvascular anastomoses) | Wall thickness of a small artery is about 1/10 of the lumen, a vein about 0.05 mm. |
| Huang et al. 2014 [[10]](#ref-10) (Doppler optical coherence tomography, OCT, of a sutured mouse femoral artery, about 0.5 mm) | Right after suturing with 6 to 8 interrupted 11-0 sutures, the lumen area near the suture line is **28 to 39 % smaller** than in an unoperated reference segment, that is 15 to 22 % in diameter. One animal, so an indication rather than a statistic. |

The other papers in the folder (blood flow rate measurements, a Windkessel model
of the aorta, McDonald's *Blood Flow in Arteries*) have no data on the sutured
lumen. No source gives a measured 3D lumen of a sutured mismatch anastomosis,
so the geometry below is built from the facts above and its uncertain parts are
varied.

**Key point:** the 7° taper of [Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md) is the
wedge-excision technique, a deliberately built gradual transition. A plain sutured
anastomosis (with or without a vein graft) is short and steep instead, and it has
a narrowing at the suture line. That is the geometry of this study.

## The sutured geometry model

At every suture line D_up → D_down (with D_up < D_down):

1. **Dilated smaller end:** the last 1 × D_up of the smaller vessel is widened
   smoothly by a factor of 1.15 (mechanical dilation with a vessel dilator).
2. **Suture-line waist:** the lumen narrows by 15 % of the diameter over ±0.15 mm
   (cosine shape), the low end of the OCT range. Each suture loop gathers the
   wall around it, so the suture line is a ring of tissue that stands slightly
   into the lumen.
3. **Gathered larger end:** the larger vessel opens from the dilated diameter to
   D_down over 0.5 mm, steepened only up to a 45° wall slope (the unequal bites
   leave a short, steep cone).

![Lumen shape: sudden steps, 7° tapers and the sutured model](results/img/step5_real_geometry.png)

The dilation factor (1.15) and the gather length (0.5 mm) are estimates, so the
graft case is repeated with no waist, a 25 % waist, no dilation and a 1 mm
gather, and run with graft lengths of 2.5, 3.5, 5 and 10 mm. 12 cases
(`experiments/step5_real_*`), same flow, blood and solver as before.

## Why the suture line looks like a pinched ring

In the velocity images the lumen looks pinched at every suture line: a bulge, a
short sharp neck, then a funnel. It is most visible in the
[25 % waist variant](results/img/step5_real_graft_D2-2.0mm_L5mm_waist25.png).
This look comes from the model, and it is worth knowing why:

- **The model is axisymmetric.** Every cross-section is a circle, so whatever the
  wall does at one point it does all the way round. The suture-line waist is
  therefore a closed ring that pinches the whole circumference, like a thread
  tied around a hose.
- **A real anastomosis is closed with about 8 to 10 separate stitches**
  [[2]](#ref-2). Each stitch pulls the wall inwards only where it
  passes, and between the stitches the wall stays round or bulges slightly. The
  real narrowing is a row of local dents, not a continuous ring, and blood can
  pass between them.
- **The gathered end really forms small folds (pleats)** around the
  circumference, where the unequal bites take up the extra wall. An axisymmetric
  model can only draw them as a smooth, steep funnel.
- **The cut edges are everted soft tissue,** so the real ridge is rounded. The
  model's waist is 0.3 mm long on a 1 to 1.4 mm lumen and the images are drawn to
  true scale, so it looks like a sharp notch.
- **The bulge before each neck is the dilated smaller end** (×1.15) and the funnel
  after it is the gathered larger end, so the shape reads bulge, neck, funnel.

The 15 % waist comes from the OCT measurement [[10]](#ref-10), which is a
lumen area, that is an average around the circumference. The ring is therefore an
average equivalent of the real narrowing: it blocks the right area, but all the
way round at once. The small backflow zones right behind each suture line are
probably somewhat stronger and more regular here than behind separate stitches,
so read the sutured results as an **upper estimate of the suture-line effect**.
The 25 % variant is above the measured range (15 to 22 %) and is only a
sensitivity check, which is why it looks the most pinched. Modelling every stitch
needs a full 3D mesh, which this project does not do.

## Results

Values: sudden step / 7° taper / sutured. Peak WSS and peak shear rate are the
highest values on the wall at peak systole.

| Case | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max RRT [1/Pa] | Min shear ratio | Peak shear rate [1/s] | Images |
|---|---|---|---|---|---|---|
| 1 → 1 mm (suture line only) | 0 / - / 0 | 0 / - / 0.38 | 1 / - / 4 | 1.00 / - / 0.31 | 1160 / - / **3866** | [sudden](results/img/step1_direct_D2-1.0mm.png) · [sutured](results/img/step5_real_D2-1.0mm.png) |
| Direct 1 → 1.5 mm | 0.60 / 0 / 0.53 | 0.32 / 0 / 0.32 | 71 / 5 / 5 | 0.06 / 0.72 / 0.53 | 1263 / 1243 / 2511 | [sudden](results/img/step1_direct_D2-1.5mm.png) · [taper](results/img/step5_direct_D2-1.5mm.png) · [sutured](results/img/step5_real_D2-1.5mm.png) |
| Direct 1 → 2 mm | 1.64 / 0 / **1.43** | 1.20 / 0 / 1.34 | 275 / 12 / 256 | 0.03 / 0.74 / 0.04 | 1263 / 1249 / 2698 | [sudden](results/img/step1_direct_D2-2.0mm.png) · [taper](results/img/step5_direct_D2-2.0mm.png) · [sutured](results/img/step5_real_D2-2.0mm.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm | 0.88 / 0 / **0.49** | 0.40 / 0 / 0.44 | 163 / 12 / 40 | 0.05 / 0.72 / 0.10 | 1262 / 1247 / 2613 | [sudden](results/img/step2_graft_D2-2.0mm_L5mm.png) · [taper](results/img/step5_graft_D2-2.0mm_L5mm.png) · [sutured](results/img/step5_real_graft_D2-2.0mm_L5mm.png) |
| Graft 1.73 mm × 5 mm, 1 → 3 mm | 1.85 / 0 / **0.95** | 1.61 / 0 / **2.59** | 2076 / 41 / 832 | 0.02 / 0.72 / 0.03 | 1263 / 1269 / 2707 | [sudden](results/img/step2_graft_D2-3.0mm_L5mm.png) · [taper](results/img/step5_graft_D2-3.0mm_L5mm.png) · [sutured](results/img/step5_real_graft_D2-3.0mm_L5mm.png) |

![Wall profiles: sudden step, 7° taper and sutured](results/img/step5_real_wall_profiles.png)

1. **The suture line alone disturbs the flow.** Even between two 1 mm vessels, the
   15 % waist triples the peak shear rate (1160 → 3866 1/s, far above the 1000 1/s
   platelet threshold) and gives a 0.38 mm zone of oscillating shear just behind it.
2. **A sutured direct anastomosis is almost as bad as a sudden step.** For 1 → 2 mm
   the backflow zone is 1.43 mm (sudden step 1.64 mm, 7° taper 0). The dilation
   and the gathered end do not spread the diameter change enough to keep the flow
   attached.
3. **The vein graft still helps.** With sutures, the 1.41 mm graft cuts the backflow
   for 1 → 2 mm from 1.43 to 0.49 mm and the max RRT from 256 to 40 1/Pa. So the
   Study 1 recommendation (a graft of √(D1·D2)) holds for real sutured anastomoses,
   while it adds little to a wedge-excision taper.
4. **For 1 → 3 mm a sutured graft is not enough.** The 1.73 mm graft halves the
   backflow compared with sudden steps (1.85 → 0.95 mm) and the max RRT
   (2076 → 832 1/Pa), but the oscillating shear covers a longer wall (2.59 mm
   vs 1.61 mm), because the steep gathered end opens into a wide, slow 3 mm vessel.
   Only the 7° wedge-excision tapers keep this mismatch free of disturbed flow.

Graft 1.41 mm × 5 mm, 1 → 2 mm, sutured, at peak systole:

![Graft 1 to 2 mm, sutured](results/img/step5_real_graft_D2-2.0mm_L5mm.png)

## Sensitivity

Graft 1.41 mm × 5 mm, 1 → 2 mm, sutured:

| Variant | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max RRT [1/Pa] | Min shear ratio | Peak shear rate [1/s] |
|---|---|---|---|---|---|
| [Base: dilation 1.15, waist 15 %, gather 0.5 mm](results/img/step5_real_graft_D2-2.0mm_L5mm.png) | 0.49 | 0.44 | 40 | 0.10 | 2613 |
| [No waist (dilation and gather only)](results/img/step5_real_graft_D2-2.0mm_L5mm_nowaist.png) | **0** | **0** | 25 | 0.37 | 1168 |
| [Waist 25 %](results/img/step5_real_graft_D2-2.0mm_L5mm_waist25.png) | 1.53 | 1.57 | 172 | 0.02 | 5205 |
| [No dilation of the smaller end](results/img/step5_real_graft_D2-2.0mm_L5mm_nodil.png) | 1.48 | 1.52 | 114 | 0.08 | 4387 |
| [Gather over 1 mm instead of 0.5 mm](results/img/step5_real_graft_D2-2.0mm_L5mm_gather1.png) | 0.10 | 0.85 | 56 | 0.08 | 2599 |

- **The suture-line waist decides the outcome.** Without it the graft has no
  backflow and no oscillating shear at all; with a 25 % waist (the upper OCT value)
  the backflow is 1.53 mm, longer than with sudden steps (0.88 mm). It is also the
  variant that looks the most pinched in the images, see
  [why](#why-the-suture-line-looks-like-a-pinched-ring).
- **Dilating the smaller end matters.** Without dilation the backflow triples
  (0.49 → 1.48 mm) and the peak shear rate reaches 4387 1/s.
- **A longer gather** shortens the backflow (0.49 → 0.10 mm) but spreads the
  oscillating shear over a longer wall (0.44 → 0.85 mm).

## Graft length

Does the Study 1 rule **L_min = 0.14·Re_peak·(D3 − D1)** still hold when the
suture lines are sewn? For the 1 → 1.41 → 2 mm graft it gives 2.5 mm. The graft
length L is measured between the two suture lines. The sutured transitions take
about 1.9 mm of it (0.5 mm gather at the first suture, 1.41 mm dilated graft end
at the second), so grafts shorter than about 2 mm cannot be built in this model.
Values are sudden steps (Study 1) / sutured:

| Graft length L [mm] | L / L_min | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | Max RRT [1/Pa] | Min shear ratio | Images |
|---|---|---|---|---|---|---|---|
| 2.5 | 1.0 | 0.88 / **0.49** | 0.40 / 0.57 | 0.38 / 0.46 | 170 / 42 | 0.05 / 0.11 | [sudden](results/img/step2_graft_D2-2.0mm_L2.5mm.png) · [sutured](results/img/step5_real_graft_D2-2.0mm_L2.5mm.png) |
| 3.5 | 1.4 | - / **0.49** | - / 0.31 | - / 0.28 | - / 55 | - / 0.09 | [sutured](results/img/step5_real_graft_D2-2.0mm_L3.5mm.png) |
| 5 | 2.0 | 0.88 / **0.49** | 0.40 / 0.44 | 0.38 / 0.44 | 163 / 40 | 0.05 / 0.10 | [sudden](results/img/step2_graft_D2-2.0mm_L5mm.png) · [sutured](results/img/step5_real_graft_D2-2.0mm_L5mm.png) |
| 10 | 4.0 | 0.88 / **0.49** | 0.40 / 0.56 | 0.39 / 0.44 | 163 / 54 | 0.05 / 0.09 | [sudden](results/img/step2_graft_D2-2.0mm_L10mm.png) · [sutured](results/img/step5_real_graft_D2-2.0mm_L10mm.png) |

- **L_min is long enough with sutures too.** From 2.5 to 10 mm the backflow is
  0.49 mm in every case and the max RRT stays between 40 and 55 1/Pa. A graft
  longer than L_min brings no extra benefit, as in Study 1.
- **The OSI values do not follow the length** (OSI > 0.1 length 0.31 to 0.57 mm,
  max OSI 0.28 to 0.46, smallest at 3.5 mm). The zones are small and sit close to
  the 0.1 threshold, so small differences in the mesh near the suture line, which
  is graded to fit each graft length, move them by a few tenths of a millimetre.
  Read them as "about 0.3 to 0.6 mm" for every length.
- **Why the length matters less than with sudden steps:** with sudden steps a
  graft shorter than L_min lets the disturbed zone of the first suture reach the
  second one (Study 1: up to +76 % backflow at L = 0.6 mm). After a sutured
  transition the backflow ends 0.49 mm behind the suture line, well inside the
  shortest graft that can be sewn.
- **The wall shear in the graft recovers more slowly.** Behind the waisted first
  suture line it settles at 88 to 93 % of the Poiseuille value and stays there for
  several millimetres (without the waist it returns to 100 % within 2 mm). By the
  10 % criterion of Study 1 the recovery length is therefore about 5 mm instead of
  1.3 mm. This slow tail has no backflow and no oscillating shear, and the table
  above shows it does not make short grafts worse.

So for the usual sutured anastomosis the rule L ≥ L_min = 0.14·Re_peak·(D3 − D1)
remains a safe recommendation; in practice the shortest graft that can be sewn
already meets it here.

## With elastic walls

The two main sutured cases were run again with elastic walls (artery 3.0, vein graft
1.5 %/100 mmHg, as in [Study 4](STUDY_4_COMPLIANT_WALLS.md#setup)). Values are
rigid / elastic:

| Case | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | Max RRT [1/Pa] | Min shear ratio | Images |
|---|---|---|---|---|---|---|
| Direct 1 → 2 mm, sutured [artery / artery] | 1.43 / 1.43 | 1.34 / 1.85 | 0.457 / 0.449 | 256 / 233 | 0.04 / 0.04 | [rigid](results/img/step5_real_D2-2.0mm.png) · [elastic](results/img/step6_real_direct_D2-2.0mm.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm, sutured [artery / vein / artery] | 0.49 / 0.49 | 0.44 / 0.57 | 0.442 / 0.468 | 40 / 41 | 0.10 / 0.12 | [rigid](results/img/step5_real_graft_D2-2.0mm_L5mm.png) · [elastic](results/img/step6_real_graft_D2-2.0mm_L5mm_vein.png) |

- **The backflow does not change** (1.43 and 0.49 mm in both), and max OSI and max
  RRT change by at most 0.03 and 9 %.
- **The OSI > 0.1 length grows a little** (direct 1.34 → 1.85 mm, graft
  0.44 → 0.57 mm), but the disturbed zone does not move or get longer. With rigid
  walls the OSI in the middle of the zone behind the suture dips just below 0.1
  (direct: 5.3 to 5.9 mm from the inlet); the small wall motion lifts it just above.
  The metric counts only the wall above the threshold, so a change of a few hundredths
  in OSI shows up as half a millimetre.
- **The graft still helps by the same margin:** backflow 1.43 → 0.49 mm and max RRT
  256 → 41 1/Pa, as with rigid walls. The conclusions of this study hold with elastic
  walls.


## Clinical meaning

A real hand-sewn anastomosis is a short, steep transition: dilation plus unequal
bites do not spread the diameter change, and the suture line itself narrows the
lumen. A direct 1 → 2 mm anastomosis then behaves almost like a sudden step, and
the vein graft of √(D1·D2) cuts its backflow by about two thirds. In practice:

- With the usual dilation and unequal bites, a vein graft of √(D1·D2) is worth it.
- If the change can be spread over at least 2·(D2 − D1), for example by wedge
  excision, a graft is not needed for the flow ([Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md)).
- In both cases, the narrowing at the suture line matters most: dilate the
  smaller end, and avoid bites and knots that pull the wall into the lumen.

All tables: [results/real.md](results/real.md).

## Video

A side-by-side video compares the two cases during one heartbeat (the 3rd), in slow
motion: 0.857 s of real time is shown in 5 s, first for the whole anastomosis and then
zoomed on the upper wall at the first suture line. 4K (3840 × 2160), 30 fps, H.264.

How to read it:

- **Top (A) and middle (B):** a lengthwise cut through the vessel. Colour is the blood
  speed (dark: slow, red: fast). White arrows show the direction in which the blood moves;
  arrows pointing back (to the left) mark backflow. The **black line** is the edge of the
  **backflow zone**: between it and the wall the blood flows backwards.
- **Top right:** the time in the heartbeat and whether the heart is in systole
  (contracting) or diastole (filling).
- **Bottom left:** blood flow from the 1 mm donor artery over the heartbeat, with a marker
  at the current moment.
- **Bottom right:** wall shear stress along the upper wall of both cases at that moment.
  Below zero (red band) the blood flows backwards along the wall. The title gives the
  current length of the backflow zone of A and B.

| Video | Compares | Length | Size |
|---|---|---|---|
| [study3_sutured_direct_vs_graft.mp4](https://drive.google.com/file/d/1t-r3IeWWbPtzIya8yfLCNOrC6cayBSkV/view) | A: hand-sewn direct suture 1 → 2 mm. B: hand-sewn vein graft 1.41 mm × 5 mm in between | 10 s (overview + zoom) | 13.3 MB |

**What to look for:** in A the blood jets through the narrowed suture line and a long vortex (arrows pointing backwards) forms over the gathered wall of the larger vessel (backflow zone up to about 1.9 mm shortly after peak flow; 1.43 mm at the moment of peak flow used in the tables). In B the vortices behind both suture lines stay small (about 0.6 mm). In the wall shear stress plot the sharp spike is the narrowed suture line, where the shear is several times higher than in the vessel (it runs off the top of the scale). Here the distance is measured from the start of the suture zone; the narrowest point lies about 1 mm downstream.

The link opens the video on Google Drive (all videos: [shared folder](https://drive.google.com/drive/folders/16dngKU7HhURb8KmF1R8l4wt8pDQRjPmd)); it is not
in git (`results/video/` is ignored). To render it again, re-run the 3rd heartbeat
of both cases with `scripts/run_video_case.sh` and then run `scripts/paraview_compare_video.py`
(see the [README](README.md#how-to-reproduce)).

Still frame at peak flow (whole anastomosis):

![Video frame](results/img/study3_sutured_direct_vs_graft_frame.png)

## Limitations

- **The suture-line shape is a model, not a measurement.** No published source gives the
  measured 3D lumen of a sutured mismatch anastomosis. The narrowing comes from OCT of one
  sutured mouse artery; the dilation factor and gather length are estimates (varied above).
- **Ring instead of stitches.** The axisymmetric model draws the suture line as a closed
  ring; real interrupted stitches make separate dents. The results are an upper estimate
  of the suture-line effect. Folds (pleats) of the gathered end, everted edges and knots
  are not represented.
- **Same simplifications as Study 1:** constant blood viscosity (Newtonian), straight
  vessels, one flow (Re_peak = 44) and one carotid-like waveform; rigid walls except for
  the two elastic cases above.
- **Flow markers, not outcomes.** High shear rate, backflow and OSI are surrogate markers
  of platelet activation, thrombosis and intimal hyperplasia; the model does not simulate
  platelets, clotting or healing of the suture line.

## Numerical notes

<details>
<summary>Mesh and solver settings for the sutured geometry</summary>

- The waist and the gathered end are drawn as smooth wall curves (blockMesh
  polyLine edges with 400 points) with axial cells of 0.02 mm in the suture zone.
- The steep gathered end makes the cells strongly non-orthogonal (59 to 76°).
  The sutured cases therefore use 2 outer and 2 non-orthogonal correctors and
  the limited non-orthogonal correction (`limited corrected 0.33`) for the
  Laplacian and surface-normal gradients.
- The gather is never steeper than a 45° wall slope (gather length at least
  π/2 · Δr). A steeper first version (58°) needed time steps of 1.5e-5 s.
- Far downstream the wall shear matches Poiseuille's law (0.107 Pa for 2 mm) and
  the donor wall shear is 0.85 to 0.86 Pa in every sutured case.
- The 1.73 → 3 mm gathered end is the steepest of all. With 2 outer correctors its
  run sent spurious wall-shear spikes upstream: the shear in the straight donor
  varied along the pipe and even changed sign, which is impossible for a straight
  pipe with a fixed inflow. A restart test showed that 3 outer correctors with a
  pressure tolerance of `relTol 0.01` remove them (donor shear the same at every
  point again), while halving the Courant number does not. That case
  (`STRICT_PIMPLE` in `make_cases.py`) was rerun from t = 0.83 s, before the
  time averaging starts.

</details>

---

## References

<a id="ref-1"></a>
1. Malek AM, Alper SL, Izumo S. Hemodynamic shear stress and its role in atherosclerosis. JAMA. 1999;282(21):2035-42. doi:[10.1001/jama.282.21.2035](https://doi.org/10.1001/jama.282.21.2035)

<a id="ref-2"></a>
2. Wain RAJ, Whitty JPM, Dalal MD, Holmes MC, Ahmed W. Blood flow through sutured and coupled microvascular anastomoses: a comparative computational study. J Plast Reconstr Aesthet Surg. 2014;67(7):951-9. doi:[10.1016/j.bjps.2014.03.016](https://doi.org/10.1016/j.bjps.2014.03.016)

<a id="ref-3"></a>
3. He X, Ku DN. Pulsatile flow in the human left coronary artery bifurcation: average conditions. J Biomech Eng. 1996;118(1):74-82. doi:[10.1115/1.2795948](https://doi.org/10.1115/1.2795948)

<a id="ref-4"></a>
4. Ku DN, Giddens DP, Zarins CK, Glagov S. Pulsatile flow and atherosclerosis in the human carotid bifurcation. Positive correlation between plaque location and low oscillating shear stress. Arteriosclerosis. 1985;5(3):293-302. doi:[10.1161/01.ATV.5.3.293](https://doi.org/10.1161/01.ATV.5.3.293)

<a id="ref-5"></a>
5. Haruguchi H, Teraoka S. Intimal hyperplasia and hemodynamic factors in arterial bypass and arteriovenous grafts: a review. J Artif Organs. 2003;6(4):227-35. doi:[10.1007/s10047-003-0232-x](https://doi.org/10.1007/s10047-003-0232-x)

<a id="ref-6"></a>
6. Himburg HA, Grzybowski DM, Hazel AL, LaMack JA, Li XM, Friedman MH. Spatial comparison between wall shear stress measures and porcine arterial endothelial permeability. Am J Physiol Heart Circ Physiol. 2004;286(5):H1916-22. doi:[10.1152/ajpheart.00897.2003](https://doi.org/10.1152/ajpheart.00897.2003)

<a id="ref-7"></a>
7. Rickard RF, Meyer C, Hudson DA. Computational modeling of microarterial anastomoses with size discrepancy (small-to-large). J Surg Res. 2009;153(1):1-11. doi:[10.1016/j.jss.2008.02.038](https://doi.org/10.1016/j.jss.2008.02.038)

<a id="ref-8"></a>
8. Nocini R, Pinto V, Contu L, De Santis G, Pignatti M. Solving vessel caliber mismatch in microvascular anastomosis: a comprehensive review, novel techniques, and a surgical guide for optimal outcomes. J Hand Microsurg. 2025;17(1):100179. doi:[10.1016/j.jham.2024.100179](https://doi.org/10.1016/j.jham.2024.100179)

<a id="ref-9"></a>
9. Al-Sukhun J, Lindqvist C, Ashammakhi N, Penttilä H. Microvascular stress analysis. Part I: simulation of microvascular anastomoses using finite element analysis. Br J Oral Maxillofac Surg. 2007;45(2):130-7. doi:[10.1016/j.bjoms.2005.11.022](https://doi.org/10.1016/j.bjoms.2005.11.022)

<a id="ref-10"></a>
10. Huang Y, Furtmüller GJ, Tong D, Zhu S, Lee WPA, Brandacher G, et al. MEMS-based handheld Fourier domain Doppler optical coherence tomography for intraoperative microvascular anastomosis imaging. PLoS One. 2014;9(12):e114215. doi:[10.1371/journal.pone.0114215](https://doi.org/10.1371/journal.pone.0114215)

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · **Study 3: sutured anastomosis** · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · [Study 5: small diameters](STUDY_5_SMALL_DIAMETERS.md)
