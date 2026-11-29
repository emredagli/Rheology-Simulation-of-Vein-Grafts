# Study 3: a real sutured anastomosis

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · **Study 3: sutured anastomosis** · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md)

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Opus 5.5** (Anthropic) in Claude Code, under the author's direction.

[Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md) showed that a gentle 7° taper removes
the disturbed flow completely. That taper is the wedge-excision technique, a
deliberately built gradual transition. Most anastomoses with a size mismatch are
sewn differently: the smaller end is dilated and the larger end is gathered with
unequal suture bites. This study builds that geometry from the literature and
compares it with the sudden step of [Study 1](STUDY_1_SUDDEN_STEPS.md) and the
7° taper of Study 2. Model, metrics and references are described in the
[README](README.md#model).

## Contents

- [What the literature says](#what-the-literature-says)
- [The sutured geometry model](#the-sutured-geometry-model)
- [Why the suture line looks like a pinched ring](#why-the-suture-line-looks-like-a-pinched-ring)
- [Results](#results)
- [Sensitivity](#sensitivity)
- [Graft length](#graft-length)
- [With elastic walls](#with-elastic-walls)
- [Clinical meaning](#clinical-meaning)
- [Numerical notes](#numerical-notes)

---

## What the literature says

The anastomosis literature in the project's reference folder was read with one
question in mind: what does the lumen of a hand-sewn end-to-end anastomosis with a
size mismatch look like?

| Source | What it gives for the geometry |
|---|---|
| Rickard et al. 2009 [[9]](README.md#ref-9) (CFD of 1:2 and 1:3 microarterial anastomoses) | Four mismatch techniques. The **wedge excision** of the larger vessel with a wedge length of 2 × its diameter gives a 7.1° half-angle, 1 × its diameter gives 14°. No separation at 1:2 with the long wedge. |
| Nocini et al. 2025 [[10]](README.md#ref-10) (review of 14 mismatch techniques) | For moderate mismatch the usual way is to **dilate the smaller end** mechanically and to **gather the excess circumference of the larger end with unequal suture bites**; a vein graft is placed in the same way. |
| Wain et al. 2014 [[11]](README.md#ref-11) (CFD of sutured vs coupled anastomoses) | 10-0 nylon suture 0.03 mm thick, about 10 sutures for a 1 mm artery, wall 0.1 mm; sutured anastomoses raise the shear rate locally; above about 1000 1/s platelets activate directly. |
| Al-Sukhun et al. 2007 [[12]](README.md#ref-12) (finite elements of microvascular anastomoses) | Wall thickness of a small artery is about 1/10 of the lumen, a vein about 0.05 mm. |
| Huang et al. 2014 [[13]](README.md#ref-13) (Doppler optical coherence tomography, OCT, of a sutured mouse femoral artery, about 0.5 mm) | Right after suturing with 6 to 8 interrupted 11-0 sutures, the lumen area near the suture line is **28 to 39 % smaller** than upstream, that is 15 to 22 % in diameter. One animal, so an indication rather than a statistic. |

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
  [[11]](README.md#ref-11). Each stitch pulls the wall inwards only where it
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

The 15 % waist comes from the OCT measurement [[13]](README.md#ref-13), which is a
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

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · **Study 3: sutured anastomosis** · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md)
