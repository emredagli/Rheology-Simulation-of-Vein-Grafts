# Study 2: tapered transitions (wedge excision)

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · **Study 2: wedge-excision tapers** · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md)

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Opus 5.5** (Anthropic) in Claude Code, under the author's direction.

Step 5 of the project. [Study 1](STUDY_1_SUDDEN_STEPS.md) found how strongly a
sudden step disturbs the flow and how a vein graft of √(D1·D2) helps. This study
asks whether those conclusions survive when each suture line is a smooth taper,
the shape that the **wedge-excision technique** builds. The usual hand-sewn
anastomosis (dilation and unequal bites) is a different, steeper shape; it has
its own study, [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md).
Model, metrics and references are described in the [README](README.md#model).

## Contents

- [Setup](#setup)
- [Sudden step vs 7° taper](#sudden-step-vs-7-taper)
- [How smooth is smooth enough?](#how-smooth-is-smooth-enough)
- [Do the Study 1 conclusions still hold?](#do-the-study-1-conclusions-still-hold)
- [Clinical meaning](#clinical-meaning)
- [Numerical notes](#numerical-notes)

---

## Setup

Study 1 joined the vessels with a sudden diameter step, the worst case. A real
anastomosis (bevelled, spatulated or simply stretched by the sutures) changes the
diameter over some length, so Step 5 repeats the key cases with a **taper** at
every suture line.

**Which surgical technique is this?** In the wedge-excision technique the surgeon
cuts a wedge out of the larger vessel and sews the cut edges together, so its end
narrows gradually down to the smaller vessel. Rickard et al. 2009
[[9]](README.md#ref-9) give the angle: a wedge of 2 × the larger diameter makes a
7.1° half-angle, a wedge of 1 × the diameter about 14°. So the 7° taper of this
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
slightly shorter recovery). A diffuser separates earlier at higher Reynolds
numbers, so the 14° limit holds for this flow only.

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

[Overview (README)](README.md) · [Study 1: sudden steps](STUDY_1_SUDDEN_STEPS.md) · **Study 2: wedge-excision tapers** · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md)
