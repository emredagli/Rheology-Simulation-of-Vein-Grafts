# Study 2: tapered transitions (wedge excision)

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · **Study 2: wedge-excision tapers** · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · [Study 5: small diameters](STUDY_5_SMALL_DIAMETERS.md)

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Opus 5.5** (Anthropic) in Claude Code, under the author's direction.

## Summary for clinicians

- **Question:** does the size-mismatch problem of [Study 1](STUDY_1_SUDDEN_STEPS.md) go
  away if the diameter change at the anastomosis is spread over a gradual taper, as
  the wedge-excision technique does, instead of an abrupt step?
- **What was simulated:** the same 1 mm donor and 1.5 to 3 mm recipient vessels, with and
  without a vein graft, but with a cone-shaped transition of half-angle 3.5° to 20° at
  each suture line (22 cases).
- **Main result:** with a taper of 14° or less, that is a taper at least 2·(D2 − D1)
  long, there was no backflow and no oscillating shear at all, even for a 1:3 mismatch
  without a graft. A 7° taper (length 4·(D2 − D1)) corresponds to a long wedge excision.
- **Steeper than about 20°**, the flow separates again (half the backflow of a sudden
  step); then a vein graft of about √(D1·D2) helps.
- **Practical take-away:** if the change in diameter can be spread over a long enough
  taper, a vein graft is not needed for the flow. A usual hand-sewn anastomosis is not
  such a taper; see [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md).

Step 5 of the project. [Study 1](STUDY_1_SUDDEN_STEPS.md) found how strongly a
sudden step disturbs the flow and how a vein graft of √(D1·D2) helps. This study
asks whether those conclusions survive when each suture line is a smooth taper,
the shape that the **wedge-excision technique** builds. The usual hand-sewn
anastomosis (dilation and unequal bites) is a different, steeper shape; it has
its own study, [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md).
Model and metrics are described in the [README](README.md#model).

## Contents

- [Summary for clinicians](#summary-for-clinicians)
- [Terms](#terms)
- [Setup](#setup)
- [Sudden step vs 7° taper](#sudden-step-vs-7-taper)
- [How smooth is smooth enough?](#how-smooth-is-smooth-enough)
- [Do the Study 1 conclusions still hold?](#do-the-study-1-conclusions-still-hold)
- [Clinical meaning](#clinical-meaning)
- [Video](#video)
- [Limitations](#limitations)
- [Numerical notes](#numerical-notes)
- [References](#references)

---

## Terms

- **D1, D2, D3, L:** donor diameter (1 mm), recipient diameter, vein graft diameter, graft length.
- **Taper and half-angle α:** a cone-shaped transition between two diameters. The
  half-angle is the angle between the wall and the vessel axis: the smaller the angle,
  the longer and gentler the taper. A sudden step corresponds to 90°.
- **Wedge excision:** a size-mismatch technique in which a wedge is cut from the end of
  the larger vessel and the edges are sewn together, so the larger vessel narrows
  gradually to the size of the smaller one.
- **Flow separation, recirculation (backflow):** if a vessel widens too quickly, the
  blood near the wall cannot follow the wall; it detaches and forms a slow, backward
  turning eddy. This trapped blood (stasis) is one element of Virchow's triad for thrombosis.
- **Wall shear stress (WSS):** the frictional drag of the flowing blood on the
  endothelium, in Pa. Values below about 0.4 Pa are associated with atherosclerosis [[1]](#ref-1).
- **Oscillatory shear index (OSI):** how much the wall shear reverses direction during the
  heartbeat, from 0 to 0.5 [[2]](#ref-2). Low and oscillating WSS is linked to intimal
  thickening [[3]](#ref-3) and to intimal hyperplasia at graft anastomoses [[4]](#ref-4).
- **Relative residence time (RRT):** how long blood stays near the wall, from TAWSS and OSI [[5]](#ref-5).
- **Poiseuille value:** the WSS of steady, undisturbed flow in a straight tube of the same
  size, 4μQ/(πR³). It is the reference for the *min shear ratio* below.
- **Reynolds number (Re):** a measure of flow speed relative to blood viscosity. Here
  Re_peak = 44 in the donor (smooth, laminar flow); at higher Re a taper separates at a
  smaller angle.
- **Recovery length:** distance after a transition until the WSS is back within 10 % of
  its Poiseuille value.

## Setup

Study 1 joined the vessels with a sudden diameter step, the worst case. A real
anastomosis (bevelled, spatulated or simply stretched by the sutures) changes the
diameter over some length, so Step 5 repeats the key cases with a **taper** at
every suture line.

**Which surgical technique is this?** In the wedge-excision technique the surgeon
cuts a wedge out of the larger vessel and sews the cut edges together, so its end
narrows gradually down to the smaller vessel. In their flow
simulations of 1:2 and 1:3 microarterial anastomoses, Rickard et al. [[6]](#ref-6) found the
least flow separation at 1:2 with a wedge as long as twice the diameter of the larger
vessel; shorter wedges separated more. For a 1:2 mismatch this wedge length corresponds to a
7.1° half-angle, and a wedge of 1 × the diameter to about 14° (our geometric
conversion, not a value given in the paper). So the 7° taper of this
study is a long wedge excision, and the 14° taper a short one. A plain sutured
anastomosis is short and steep instead and has a narrowing at the suture line;
see [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md).

Each diameter change D_up → D_down is a straight (linear) cone of length
T = h / tan(α), with h = (D_down − D_up)/2 and half-angle α. The base angle is
**α = 7°**, so T ≈ 4·(D_down − D_up). The cylindrical sections keep their lengths
from Steps 1 to 4; the taper is inserted between them, so the graft length L is
the cylindrical part between the two tapers. Variants: α = 3.5°, 10°, 14° and 20°,
and an S-shaped (cosine) taper with the same length as the 7° one. Same flow,
blood model and solver as before; 22 cases (`experiments/step5_*`).

| Case group | Cases |
|---|---|
| Direct, 7° taper | 1 → [1.5](results/img/step5_direct_D2-1.5mm.png), [2](results/img/step5_direct_D2-2.0mm.png), [3](results/img/step5_direct_D2-3.0mm.png) mm |
| Taper shape, 1 → 2 mm | α = [3.5°](results/img/step5_direct_D2-2.0mm_a3.5.png), [10°](results/img/step5_direct_D2-2.0mm_a10.png), [14°](results/img/step5_direct_D2-2.0mm_a14.png), [20°](results/img/step5_direct_D2-2.0mm_a20.png), [S-curve 7°](results/img/step5_direct_D2-2.0mm_cos.png) |
| Graft √(D1·D2), 7° tapers | 1 → 1.41 → 2 mm with L = [0.6](results/img/step5_graft_D2-2.0mm_L0.6mm.png), [1.2](results/img/step5_graft_D2-2.0mm_L1.2mm.png), [2.5](results/img/step5_graft_D2-2.0mm_L2.5mm.png), [5](results/img/step5_graft_D2-2.0mm_L5mm.png), [10](results/img/step5_graft_D2-2.0mm_L10mm.png) mm; 1 → 1.73 → 3 mm with L = [2.5](results/img/step5_graft_D2-3.0mm_L2.5mm.png), [5](results/img/step5_graft_D2-3.0mm_L5mm.png), [10](results/img/step5_graft_D2-3.0mm_L10mm.png) mm |
| Graft diameter, 7° tapers | D3 = [1.3](results/img/step5_d3_D2-2.0mm_D3-1.3mm.png) and [1.55](results/img/step5_d3_D2-2.0mm_D3-1.55mm.png) mm for 1 → 2 mm |
| Steep 20° tapers, 1 → 2 mm | graft 1.41 mm with L = [0.6](results/img/step5_graft_D2-2.0mm_L0.6mm_a20.png) and [5](results/img/step5_graft_D2-2.0mm_L5mm_a20.png) mm, D3 = [1.3](results/img/step5_d3_D2-2.0mm_D3-1.3mm_a20.png) and [1.55](results/img/step5_d3_D2-2.0mm_D3-1.55mm_a20.png) mm |

Click a value to see that case at peak systole (velocity and streamlines).

Recovery length after a taper is measured from the **end** of the taper, with the
same 10 % criterion as for the steps. A new metric, the **min shear ratio**, is the
lowest time-averaged wall shear divided by the local Poiseuille value
4μQ/(πR(x)³) for the local radius R(x): 1 means undisturbed flow, values near 0
mean the flow separates from the wall.

## Sudden step vs 7° taper

| Case | Recirculation [mm] sudden / taper | OSI > 0.1 wall length [mm] sudden / taper | Max RRT [1/Pa] sudden / taper | Min shear ratio sudden / taper | Images |
|---|---|---|---|---|---|
| Direct 1 → 1.5 mm | 0.60 / **0** | 0.32 / **0** | 71 / 5 | 0.06 / 0.72 | [sudden](results/img/step1_direct_D2-1.5mm.png) · [taper](results/img/step5_direct_D2-1.5mm.png) |
| Direct 1 → 2 mm | 1.64 / **0** | 1.20 / **0** | 275 / 12 | 0.03 / 0.74 | [sudden](results/img/step1_direct_D2-2.0mm.png) · [taper](results/img/step5_direct_D2-2.0mm.png) |
| Direct 1 → 3 mm | 2.20 / **0** | 3.60 / **0** | 4121 / 41 | 0.01 / 0.77 | [sudden](results/img/step1_direct_D2-3.0mm.png) · [taper](results/img/step5_direct_D2-3.0mm.png) |
| Graft 1.41 mm × 5 mm, 1 → 2 mm | 0.88 / **0** | 0.40 / **0** | 163 / 12 | 0.05 / 0.72 | [sudden](results/img/step2_graft_D2-2.0mm_L5mm.png) · [taper](results/img/step5_graft_D2-2.0mm_L5mm.png) |
| Graft 1.73 mm × 5 mm, 1 → 3 mm | 1.85 / **0** | 1.61 / **0** | 2076 / 41 | 0.02 / 0.72 | [sudden](results/img/step2_graft_D2-3.0mm_L5mm.png) · [taper](results/img/step5_graft_D2-3.0mm_L5mm.png) |

![Sudden step vs 7° taper](results/img/step5_comparison.png)

With a 7° taper the flow never reverses at the wall, not even at peak systole
and not even for 1 to 3 mm without a graft. The wall shear stays at 72 to 77 %
of its local Poiseuille value at worst, while a sudden step drops it to 1 to 6 %.
The far-field wall shear in the recipient vessel does not change (0.11 Pa for
2 mm, 0.03 Pa for 3 mm): it depends only on the vessel diameter.

1 to 2 mm at peak systole, 7° taper (compare with the [sudden step in Study 1](STUDY_1_SUDDEN_STEPS.md#step-1-direct-anastomosis-recipient-diameter-grows)):

![1 to 2 mm, 7° taper](results/img/step5_direct_D2-2.0mm.png)

## How smooth is smooth enough?

| Half-angle α | Shape | Taper length [mm] | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | Min shear ratio | Recovery after taper [mm] |
|---|---|---|---|---|---|---|---|
| [3.5°](results/img/step5_direct_D2-2.0mm_a3.5.png) | linear | 8.17 | 0.00 | 0.00 | 0.00 | 0.88 | 0.12 |
| [7°](results/img/step5_direct_D2-2.0mm.png) | linear | 4.07 | 0.00 | 0.00 | 0.00 | 0.74 | 0.28 |
| [7°](results/img/step5_direct_D2-2.0mm_cos.png) | S-curve | 4.07 | 0.00 | 0.00 | 0.00 | 0.71 | 0.12 |
| [10°](results/img/step5_direct_D2-2.0mm_a10.png) | linear | 2.84 | 0.00 | 0.00 | 0.00 | 0.60 | 0.60 |
| [14°](results/img/step5_direct_D2-2.0mm_a14.png) | linear | 2.01 | 0.00 | 0.00 | 0.00 | 0.44 | 1.08 |
| [20°](results/img/step5_direct_D2-2.0mm_a20.png) | linear | 1.37 | 0.80 | 0.24 | 0.15 | 0.25 | 1.56 |
| [sudden step](results/img/step1_direct_D2-2.0mm.png) | | 0 | 1.64 | 1.20 | 0.47 | 0.03 | 2.92 |

For 1 to 2 mm at Re_peak = 44 the flow separates between **14° and 20°**. Up to
14° the wall shear only dips (min shear ratio falls steadily with the angle);
at 20° a backflow bubble forms at the end of the taper, about half as long as
behind a sudden step:

![1 to 2 mm, 20° taper](results/img/step5_direct_D2-2.0mm_a20.png)

The S-shaped taper behaves like the linear one of the same length (no backflow,
slightly shorter recovery). A widening channel separates at a smaller angle when the
flow is faster (higher Reynolds number), so the 14° limit holds for this flow only.

![Wall profiles: sudden step vs tapers](results/img/step5_wall_profiles.png)

## Do the Study 1 conclusions still hold?

![Taper angle, graft length and graft diameter](results/img/step5_sweeps.png)

**1. Is D3 = √(D1·D2) still optimal?** With 7° tapers the graft diameter no longer
matters: D3 = 1 (no graft), 1.3, 1.41 and 1.55 mm all give zero backflow, zero
OSI > 0.1 and the same min shear ratio (0.72 to 0.74). At a fixed angle the total
taper length is (D2 − D1)/(2·tan α) whatever D3 is, so a graft adds nothing.
With steep 20° tapers the direct suture separates (0.80 mm) but every graft from
1.3 to 1.55 mm removes the backflow completely. The summed recovery length is the
same for all three grafts (1.69 mm), and √(D1·D2) is the one that splits it
equally between the two sutures (0.85 and 0.84 mm), as the theory in
[Study 1](STUDY_1_SUDDEN_STEPS.md#why-the-graft-diameter-should-be-d1d2) predicts. So √(D1·D2) stays a sound, balanced default, but the optimum is flat;
the smaller 1.3 mm graft even has a slightly higher min shear ratio (0.35 vs 0.33).

**2. Does L_min = 0.14·Re_peak·(D3 − D1) still hold?** It shrinks. After a 7° taper
the flow recovers within 0.1 to 0.4 mm, 3 to 30 % of the sudden-step value
0.07·Re_peak·ΔD; after a 20° taper within 0.6 to 1.6 mm, 50 to 75 % of it. No graft
length from 0.6 to 10 mm shows any backflow or OSI > 0.1, neither with 7° nor with
20° tapers (the 0.6 mm graft with 20° tapers has max OSI 0.02). So the sudden-step
rule is a safe upper bound, and with tapers of 14° or less the graft length is set
by surgical needs only. (The recovery lengths after a taper are only a few axial
cells of 0.08 mm, so read them as approximate.)

**3. How much does tapering help?** With a half-angle of 14° or less: the backflow
zone and the oscillating-shear wall length drop by **100 %** in every case
(1 → 1.5, 2 and 3 mm, with and without graft), and the maximum residence time
(max RRT) falls 14 to 100 times (275 → 12 1/Pa for 1 → 2 mm, 4121 → 41 1/Pa for
1 → 3 mm). A steep 20° taper still halves the backflow (1.64 → 0.80 mm) and cuts
the OSI > 0.1 length by 80 % (1.20 → 0.24 mm).

## Clinical meaning

How smoothly the diameter changes matters more than the
graft. Spreading the change over a length of at least **2·(D2 − D1)**
(half-angle ≤ 14°, better 4·(D2 − D1), 7°) removes the disturbed flow even for a
1 to 3 mm mismatch. A graft of about √(D1·D2) is useful when the transition at
each suture line stays steep (about 20° or more, close to a sudden step).

In practice: with wedge excision (or another technique that spreads the change over
at least 2·(D2 − D1)), a graft is not needed for the flow. The usual hand-sewn
anastomosis does not spread the change like this; what it does is shown in
[Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md).

All tables: [results/smooth.md](results/smooth.md).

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
| [study2_step_vs_taper.mp4](https://drive.google.com/file/d/1Be42kNxXBt_tp67cVkszkQfEpcbauPbB/view) | A: direct suture 1 → 2 mm with a sudden step. B: the same joint with a 7° taper (wedge excision) | 10 s (overview + zoom) | 9.7 MB |

**What to look for:** in A a large vortex forms behind the step in every systole. In B all arrows keep pointing forward along the gently widening wall; there is no black line and the wall shear stress never drops below zero, at any moment of the heartbeat.

The link opens the video on Google Drive (all videos: [shared folder](https://drive.google.com/drive/folders/16dngKU7HhURb8KmF1R8l4wt8pDQRjPmd)); it is not
in git (`results/video/` is ignored). To render it again, re-run the 3rd heartbeat
of both cases with `scripts/run_video_case.sh` and then run `scripts/paraview_compare_video.py`
(see the [README](README.md#how-to-reproduce)).

Still frame at peak flow (whole anastomosis):

![Video frame](results/img/study2_step_vs_taper_frame.png)

## Limitations

- **Idealized tapers.** The tapers are perfect, straight cones on round vessels. A real
  wedge excision closes with sutures and has a seam along the vessel; the suture line
  itself and any narrowing it causes are not modelled here (see [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md)).
- **One flow.** All cases use the same 1 mm donor flow (Re_peak = 44). At higher flow,
  separation starts at a smaller angle, so the 14° limit may be too generous.
- **Same simplifications as Study 1:** constant blood viscosity (Newtonian), rigid
  straight walls (elastic walls: [Study 4](STUDY_4_COMPLIANT_WALLS.md)), no curvature
  or kinks, and one carotid-like waveform.
- **Flow markers, not outcomes.** Backflow, WSS, OSI and RRT are surrogate markers; the
  model does not simulate clotting, intimal hyperplasia or patency.
- The recovery lengths after a taper are only a few mesh cells long and are approximate.

## Numerical notes

<details>
<summary>Time step and solver settings for the taper meshes</summary>

- The taper mesh uses one radial block per axial segment with the same number of
  radial cells everywhere (0.03 mm in the widest vessel), so the narrow vessels get
  finer radial cells (0.01 to 0.02 mm).
- With the Step 1 to 4 time step (up to 1 ms) these finer cells made the PISO
  solver oscillate (wrong wall shear even in the straight donor). The cause is the
  viscous number ν·Δt/Δr², not the taper: a straight pipe with 0.02 mm cells did
  the same. The maximum time step is therefore set per case so that
  ν·Δt/Δr²_min ≤ 3.5 (Steps 1 to 4 ran at 3.7).
- Tapers steeper than 10° have skewed cells (non-orthogonality up to 20°) and use
  2 outer and 1 non-orthogonal corrector. A check run of the 7° case with these
  settings gave identical metrics.
- Far downstream every case matches Poiseuille's law (0.107 Pa for 2 mm, 0.032 Pa
  for 3 mm), and the donor wall shear equals the Step 1 value (0.86 Pa).

</details>

---

## References

<a id="ref-1"></a>
1. Malek AM, Alper SL, Izumo S. Hemodynamic shear stress and its role in atherosclerosis. JAMA. 1999;282(21):2035-42. doi:[10.1001/jama.282.21.2035](https://doi.org/10.1001/jama.282.21.2035)

<a id="ref-2"></a>
2. He X, Ku DN. Pulsatile flow in the human left coronary artery bifurcation: average conditions. J Biomech Eng. 1996;118(1):74-82. doi:[10.1115/1.2795948](https://doi.org/10.1115/1.2795948)

<a id="ref-3"></a>
3. Ku DN, Giddens DP, Zarins CK, Glagov S. Pulsatile flow and atherosclerosis in the human carotid bifurcation. Positive correlation between plaque location and low oscillating shear stress. Arteriosclerosis. 1985;5(3):293-302. doi:[10.1161/01.ATV.5.3.293](https://doi.org/10.1161/01.ATV.5.3.293)

<a id="ref-4"></a>
4. Haruguchi H, Teraoka S. Intimal hyperplasia and hemodynamic factors in arterial bypass and arteriovenous grafts: a review. J Artif Organs. 2003;6(4):227-35. doi:[10.1007/s10047-003-0232-x](https://doi.org/10.1007/s10047-003-0232-x)

<a id="ref-5"></a>
5. Himburg HA, Grzybowski DM, Hazel AL, LaMack JA, Li XM, Friedman MH. Spatial comparison between wall shear stress measures and porcine arterial endothelial permeability. Am J Physiol Heart Circ Physiol. 2004;286(5):H1916-22. doi:[10.1152/ajpheart.00897.2003](https://doi.org/10.1152/ajpheart.00897.2003)

<a id="ref-6"></a>
6. Rickard RF, Meyer C, Hudson DA. Computational modeling of microarterial anastomoses with size discrepancy (small-to-large). J Surg Res. 2009;153(1):1-11. doi:[10.1016/j.jss.2008.02.038](https://doi.org/10.1016/j.jss.2008.02.038)

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · **Study 2: wedge-excision tapers** · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · [Study 5: small diameters](STUDY_5_SMALL_DIAMETERS.md)
