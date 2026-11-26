# Rheology Simulation of Vein Grafts

OpenFOAM simulations of pulsatile blood flow through an end-to-end anastomosis
between a **1 mm donor artery** and a **larger recipient vessel**, with and
without an interposed **vein graft**. The goal is a quick, clear answer for
surgeons: how much does a diameter mismatch disturb the flow, and does a graft help?

> Simplified rewrite of the earlier work in
> [fekremcinar/Rheology-Simulation-of-Vein-Grafts](https://github.com/fekremcinar/Rheology-Simulation-of-Vein-Grafts).
> Same physics (biphasic heartbeat, Newtonian blood, WSS/OSI/RRT), but only
> two steps, a fast axisymmetric model and one script per task.

---

## Summary

**Recommendation:** for a donor D1 and recipient D2, use a vein graft of diameter
**D3 = √(D1·D2)** and length **L ≥ 6·(D3 − D1)**, so 2.5 mm for a 1 to 2 mm
mismatch and 4.4 mm for 1 to 3 mm. The geometric mean gives both sutures the
same diameter ratio and, by the flow physics, the least total disturbed length;
a diameter sweep confirmed it (oscillating shear lowest at √(D1·D2)).
The length rule is fitted to the simulations
and then verified with shorter grafts: below it the disturbance grows (up to +76 %),
above it nothing changes (2.5, 5 and 10 mm grafts give identical results). In
general L_min = 0.14·Re_peak·(D3 − D1), so a higher blood flow needs a longer graft.
With this graft the backflow zone of a 1 to 2 mm junction drops from 1.6 to
0.9 mm and the oscillating-shear wall length by two thirds; if √(D2/D1) > 1.5
(D2 > 2.25·D1, e.g. 1 to 3 mm), one graft is not enough.
Details: [Why √(D1·D2)](#why-the-graft-diameter-should-be-d1d2), [Graft sizing rule](#graft-sizing-rule) and [Results in one view](#results-in-one-view).

---

## Research question

The donor vessel is fixed at **D1 = 1 mm**. The recipient vessel it is sutured
to gets larger (D2 = 1, 1.5, 2, 3 mm). The common surgical rule says a graft is
needed when the diameter ratio exceeds **3/2**.

![Geometry: direct anastomosis and vein graft, vessels centred on the flow axis](results/img/geometry.svg)

1. **Step 1:** how does flow disturbance grow as D2/D1 grows (direct suture)?
2. **Step 2:** for D2 = 2 mm and 3 mm, does a vein graft reduce it, and how long should the graft be?

The graft diameter is the geometric mean D3 = √(D1·D2), so both suture lines
have the same ratio (1.41 for D2 = 2 mm, 1.73 for D2 = 3 mm).

---

## The metrics (only the important ones)

The link between disturbed flow and thrombosis follows Virchow's triad: flow
stasis and low, oscillating wall shear stress activate the endothelium and let
platelets stay longer near the wall.

| Metric | Meaning for the surgeon | Good | Bad |
|---|---|---|---|
| **Recirculation length** | Length of the "dead water" zone right after the suture, where blood flows backwards (peak systole) | 0 mm | long |
| **TAWSS** (time-averaged wall shear stress) | How strongly blood "washes" the wall | 0.4 to 4 Pa | < 0.4 Pa |
| **OSI** (oscillatory shear index) | Does the wall shear flip direction during the heartbeat? | 0 | up to 0.5 |
| **RRT** (relative residence time) = 1 / ((1 − 2·OSI)·TAWSS) | How long blood particles stay near the wall: combines the two above | low | high |

TAWSS, OSI and RRT are averaged over heartbeats 2 and 3 (heartbeat 1 is the start-up).

---

## Results in one view

| Case | Recirculation length at peak systole [mm] | Wall length with OSI > 0.1 [mm] | Max OSI [-] | TAWSS in recipient [Pa] | RRT in recipient [1/Pa] | Max RRT [1/Pa] |
|---|---|---|---|---|---|---|
| Direct 1 → 1 mm | 0.00 | 0.00 | 0.00 | 0.858 | 1.2 | 1 |
| Direct 1 → 1.5 mm | 0.60 | 0.32 | 0.40 | 0.255 | 3.9 | 71 |
| Direct 1 → 2 mm | 1.64 | 1.20 | 0.47 | 0.108 | 9.3 | 275 |
| Direct 1 → 3 mm | 2.20 | 3.60 | 0.50 | 0.032 | 31.3 | 4121 |
| Graft 1.41 mm × 2.5 mm, 1 → 2 mm | 0.88 | 0.40 | 0.38 | 0.108 | 9.3 | 170 |
| Graft 1.41 mm × 5 mm, 1 → 2 mm | 0.88 | 0.40 | 0.38 | 0.108 | 9.3 | 163 |
| Graft 1.41 mm × 10 mm, 1 → 2 mm | 0.88 | 0.40 | 0.39 | 0.108 | 9.3 | 163 |
| Graft 1.73 mm × 5 mm, 1 → 3 mm | 1.85 | 1.61 | 0.47 | 0.032 | 31.3 | 2076 |

![Summary of the key metrics](results/img/summary_metrics.png)

### Key findings

1. **The disturbance grows quickly with the diameter ratio.** A direct suture from
   1 mm to 1.5 mm already creates a 0.6 mm backflow zone; at 2 mm it is 1.6 mm and
   at 3 mm 2.2 mm long. The wall length where wall shear flips direction during
   each heartbeat (OSI > 0.1) grows from 0.3 mm to 1.2 mm and then 3.6 mm.
2. **A vein graft clearly helps.** For a 1 to 2 mm mismatch, a 1.41 mm graft splits
   one large step into two small ones: the backflow length drops from 1.64 to
   0.88 mm (−46 %) and the oscillating-shear wall length from 1.2 to 0.4 mm (−67 %).
   For 1 to 3 mm, one 1.73 mm graft cuts the oscillating-shear length from 3.6 to
   1.6 mm, but the remaining steps (ratio 1.73 > 1.5) still disturb the flow; two
   grafts in series would be needed to stay below 3/2.
3. **Graft length hardly matters between 2.5 and 10 mm.** The disturbed flow after
   suture 1 settles within a short distance, so the two suture lines do not
   interact once the graft is longer than that (see the sizing rule below).
4. **What a graft cannot change:** far downstream, the wall shear in the recipient
   vessel depends only on its diameter (the flow is set by the 1 mm donor). It
   falls from 0.86 Pa (1 mm) to 0.11 Pa (2 mm) and 0.03 Pa (3 mm), all below the
   0.4 Pa threshold, and RRT rises by the same factor. The simulated values match
   Poiseuille's law (4μQ/πR³) within 1 %, which also validates the model.

> Max RRT is listed for completeness only. It occurs exactly at the corner of the
> step or at the point where the flow reattaches, where wall shear is close to
> zero, so its value depends on the mesh. Compare the profiles below instead.

### Why the graft diameter should be √(D1·D2)

Three independent arguments lead to the geometric mean.

**1. Equal suture ratios (the surgical 3/2 rule).** The disturbance at a suture
line depends on the diameter *ratio*, not the difference. With one graft the two
ratios multiply to a fixed value:

    (D3 / D1) · (D2 / D3) = D2 / D1

The larger of the two ratios is smallest when both are equal,
D3 / D1 = D2 / D3, which gives **D3 = √(D1·D2)**. This also gives the widest
range a single graft can cover while keeping both sutures at or below 3/2: up
to D2 = 2.25·D1. The arithmetic mean is worse: for 1 to 3 mm it gives D3 = 2 mm,
with ratios 2.0 and 1.5, while √3 = 1.73 mm gives 1.73 and 1.73.

**2. Flow physics: least total disturbed length.** The verified recovery length
after a suture step is 0.07·Re_up·(D_down − D_up) (see the
[graft sizing rule](#graft-sizing-rule)). For a fixed blood flow Q, the Reynolds
number falls with the vessel diameter: Re_up = Re1·D1/D_up. The total disturbed
length of both sutures is therefore

    f(D3) = 0.07·Re1·[ (D3 − D1)  +  D1·(D2 − D3)/D3 ]
                       suture 1      suture 2 (slower flow)

    df/dD3 = 0.07·Re1·(1 − D1·D2/D3²) = 0   →   D3 = √(D1·D2)

A larger graft makes the first step bigger but slows the flow into the second
step; the two effects balance exactly at the geometric mean, where both sutures
contribute the same disturbed length (D3 − D1 each).

**3. Simulation check (Step 4).** Grafts from 1.2 to 1.7 mm (1 to 2 mm) and
1.4 to 2.1 mm (1 to 3 mm) were simulated; D3 = 1.0 is the direct suture.

| D2 [mm] | D3 [mm] | Ratio step 1 / step 2 | Total recovery length, simulated [mm] | predicted [mm] | Recirculation [mm] | OSI > 0.1 wall length [mm] |
|---|---|---|---|---|---|---|
| 2 | 1 | 1.00 / 2.00 | 2.92 | 3.09 | 1.64 | 1.20 |
| 2 | 1.2 | 1.20 / 1.67 | 2.81 | 2.67 | 0.92 | 0.48 |
| 2 | 1.3 | 1.30 / 1.54 | 2.81 | 2.59 | 0.96 | 0.40 |
| 2 | 1.41 | 1.41 / 1.42 | 2.81 | 2.56 | 0.88 | 0.40 |
| 2 | 1.55 | 1.55 / 1.29 | 2.81 | 2.59 | 0.97 | 0.56 |
| 2 | 1.7 | 1.70 / 1.18 | 2.90 | 2.70 | 1.21 | 0.64 |
| 3 | 1 | 1.00 / 3.00 | 5.00 | 6.17 | 2.20 | 3.60 |
| 3 | 1.4 | 1.40 / 2.14 | 4.56 | 4.76 | 1.68 | 2.00 |
| 3 | 1.73 | 1.73 / 1.73 | 4.58 | 4.52 | 1.85 | 1.61 |
| 3 | 2.1 | 2.10 / 1.43 | 4.96 | 4.72 | 2.16 | 1.76 |

![Graft diameter sweep](results/img/d3_sweep.png)

- The wall length with oscillating shear (OSI > 0.1) is lowest at √(D1·D2) in both series (0.40 mm and 1.61 mm).
- The recirculation length is lowest at √(D1·D2) for 1 to 2 mm (0.88 mm); for 1 to 3 mm a smaller graft (1.4 mm) has 9 % less recirculation but 24 % more oscillating shear.
- Near the optimum the curves are flat, so the closest available vein is fine. In the 1 to 2 mm series a slightly smaller graft (1.3 mm, −8 %) was as good on oscillating shear, while a slightly larger one (1.55 mm, +10 %) raised it by 40 %; if the exact size is not available, prefer the slightly smaller vein.
- Grafts much larger than √(D1·D2) are clearly worse (1.7 mm for 1 to 2 mm: +38 % recirculation, +60 % oscillating shear).

### Graft sizing rule

**Diameter.** D3 = √(D1·D2) gives both suture lines the same ratio √(D2/D1)
(see [why](#why-the-graft-diameter-should-be-d1d2)).
If that ratio is above 1.5 (D2 > 2.25·D1), use two grafts in series with
diameters D1·k and D1·k², k = (D2/D1)^(1/3) (suggested, not simulated here).

**Length.** The graft only has to be long enough for the flow disturbed at
suture 1 to settle before it reaches suture 2.

*Where the formula comes from.* It is not taken from a paper: it is fitted to
these simulations (Step 3, 8 extra cases). For laminar flow through a sudden
expansion, the classic result is that the disturbed zone grows in proportion to
the Reynolds number and the step height [5]. We measured, after every suture
step, the **recovery length**: the distance until the time-averaged wall shear
is back within 10 % of its fully developed (Poiseuille) value. Then we fitted
recovery = c · Re_peak · h, with h = (D_down − D_up)/2 the step height and
Re_peak the peak-systole Reynolds number of the upstream vessel:

> **recovery length ≈ 0.14 · Re_peak · h = 0.07 · Re_peak · (D3 − D1)**

*Verification.* 24 suture steps (diameter ratios 1.18 to 2.14, Re_peak 21 to 88,
including cases with doubled flow) follow this line with R² = 0.96. At the first
suture, which sets the graft length, the deviation is at most 10 %. Small steps
at the second suture (low Re) recover up to 36 % slower than predicted, but they
lie in the recipient vessel and do not limit the graft length. Doubling the flow
doubles the recovery length, as the formula predicts. Then grafts shorter than
the rule were simulated:

- L ≈ 0.5 × recovery: clearly worse. Backflow +51 % (1.41 mm graft) and +76 % (1.73 mm graft) compared with a long graft.
- L ≈ 1 × recovery: still 20 to 24 % more oscillating-shear wall length.
- **L ≥ 2 × recovery: no further change** (2.5, 5 and 10 mm give identical results for the 1.41 mm graft).

So the recommended minimum length is twice the recovery length:

> **L_min = 0.14 · Re_peak · (D3 − D1)**, with Re_peak = 4·ρ·Q_peak / (π·μ·D1)
>
> For the 1 mm donor flow simulated here (Re_peak = 44): **L_min ≈ 6 · (D3 − D1)**

![Length rule: fit and verification](results/img/length_rule.png)

<details>
<summary>All measured recovery lengths and the graft-length sweep</summary>

Fit: recovery length = 0.141 · Re_peak · h  (R² = 0.979, max deviation 14 %, 14 measurements, steps with ratio <= 2)

| Suture step | h [mm] | Re_peak upstream | Recovery, simulated [mm] | Recovery, formula [mm] |
|---|---|---|---|---|
| 1.73 → 3 mm | 0.635 | 25 | 2.36 | 2.28 |
| 1.41 → 2 mm | 0.295 | 31 | 1.48 | 1.30 |
| 1 → 1.25 mm | 0.125 | 44 | 0.84 | 0.78 |
| 1 → 1.41 mm | 0.205 | 44 | 1.32 | 1.28 |
| 1 → 1.5 mm | 0.250 | 44 | 1.64 | 1.56 |
| 1 → 1.73 mm | 0.365 | 44 | 2.22 | 2.27 |
| 1 → 1.75 mm | 0.375 | 44 | 2.28 | 2.33 |
| 1 → 2 mm | 0.500 | 44 | 2.92 | 3.11 |
| 1 → 3 mm | 1.000 | 44 | 5.00 | 6.22 |
| 1.41 → 2 mm | 0.295 | 63 | 2.60 | 2.60 |
| 1 → 1.41 mm | 0.205 | 88 | 2.52 | 2.55 |
| 1 → 1.5 mm | 0.250 | 88 | 3.08 | 3.11 |

| Graft | L [mm] | L / recovery length | Recirculation [mm] | OSI > 0.1 wall length [mm] |
|---|---|---|---|---|
| 1 → 1.41 → 2 mm | 0.6 | 0.47 | 1.33 | 0.87 |
| 1 → 1.41 → 2 mm | 1.2 | 0.94 | 1.04 | 0.48 |
| 1 → 1.41 → 2 mm | 2.5 | 1.96 | 0.88 | 0.40 |
| 1 → 1.41 → 2 mm | 5 | 3.92 | 0.88 | 0.40 |
| 1 → 1.41 → 2 mm | 10 | 7.84 | 0.88 | 0.40 |
| 1 → 1.73 → 3 mm | 1.1 | 0.48 | 3.26 | 2.95 |
| 1 → 1.73 → 3 mm | 2.2 | 0.97 | 1.90 | 1.99 |
| 1 → 1.73 → 3 mm | 5 | 2.20 | 1.85 | 1.61 |

</details>

| D1 → D2 | D3 = √(D1·D2) | Ratio per suture | L_min = 6·(D3 − D1) (Re_peak = 44) |
|---|---|---|---|
| 1 → 1.5 mm | 1.22 mm | 1.22 | 1.3 mm (graft not needed, ratio ≤ 1.5) |
| 1 → 2 mm | 1.41 mm | 1.41 | **2.5 mm** |
| 1 → 2.25 mm | 1.5 mm | 1.5 | 3.0 mm |
| 1 → 3 mm | 1.73 mm | 1.73 (> 1.5) | 4.4 mm, better two grafts |

Validity: Newtonian blood, rigid straight vessels, sudden steps, biphasic heartbeat.
A higher flow (higher Re_peak) needs a proportionally longer graft. The rule is
fitted for step ratios up to 2; for the 1 to 3 mm step it overestimates the
recovery length, so it stays on the safe side.

### Step 1: direct anastomosis, recipient diameter grows

Velocity at peak systole (heartbeat 3) with streamlines. The white closed loops
right after the suture line are the recirculation zones.

![1 to 1.5 mm](results/img/step1_direct_D2-1.5mm.png)
![1 to 2 mm](results/img/step1_direct_D2-2.0mm.png)
![1 to 3 mm](results/img/step1_direct_D2-3.0mm.png)

Along the wall (x = 0 is the suture line):

![Step 1 wall profiles](results/img/step1_wall_profiles.png)

### Step 2: vein graft

1 to 2 mm with a 1.41 mm × 5 mm graft (compare with the 1 to 2 mm image above):

![Graft 1.41 mm, 5 mm, 1 to 2 mm](results/img/step2_graft_D2-2.0mm_L5mm.png)

1 to 3 mm with a 1.73 mm × 5 mm graft:

![Graft 1.73 mm, 5 mm, 1 to 3 mm](results/img/step2_graft_D2-3.0mm_L5mm.png)

Screenshots of the 2.5 mm and 10 mm grafts are in [results/img](results/img).

![Step 2 wall profiles](results/img/step2_wall_profiles.png)

### Clinical summary

- Up to a ratio of about 1.5, a direct suture leaves only a sub-millimetre disturbed zone.
- From a ratio of 2, use a graft with diameter D3 = √(D1·D2) and length L ≥ 6·(D3 − D1) (2.5 mm for 1 to 2 mm). Longer grafts gave no extra benefit.
- From a ratio of 3, one graft is not enough to keep every step below 3/2; consider two grafts in series.
- In every case the larger recipient vessel itself has low wall shear. This is a property of the vessel size, not of the suture technique.

---

## Model

| Item | Choice | Why |
|---|---|---|
| Geometry | Straight vessels joined by a **sudden diameter step** at each suture line | Worst-case, simplest suture geometry |
| Dimensions | Donor 5 mm long, graft L = 2.5 / 5 / 10 mm, recipient 20 mm (30 mm for 3 mm) | Outlet ≥ 10 diameters away from the suture |
| Model | **2D axisymmetric** (5° wedge) | Exact for straight, round vessels at this low Reynolds number; about 50× cheaper than 3D |
| Blood | Newtonian, μ = 0.0035 Pa·s, ρ = 1060 kg/m³ | Standard for CFD comparisons |
| Wall | Rigid, no slip | Standard; gives conservative (slightly worse) results |
| Inlet | Parabolic profile × biphasic heartbeat Q(t), mean 0.024 mL/s, peak 0.114 mL/s, 70 bpm | Holdsworth et al. 1999 carotid waveform scaled to 1 mm by Murray's cube law [1, 3] |
| Outlet | p = 0 | Flow rate is set by the donor |
| Solver | `pimpleFoam` (OpenFOAM v2512), 3 heartbeats, adaptive time step (Courant ≤ 1) | |
| Mesh | 0.03 mm radial, 0.08 mm axial cells near suture lines, 4k to 16k cells | |

Reynolds number in the donor: 9 (mean) and 44 (peak), always laminar.
Womersley number: 0.75 in the 1 mm donor, 2.2 in a 3 mm recipient.

![Inlet waveform](results/img/inlet_waveform.png)

---

## Repository layout

```
experiments/                 OpenFOAM cases (generated, tracked in git)
  step1_direct_D2-<D2>mm/
  step2_graft_D2-<D2>mm_L<L>mm/
  step3_*/                   extra cases that verify the graft length rule
  step4_*/                   graft diameter sweep around √(D1·D2)
scripts/
  case_template/             shared 0/, constant/, system/ files
  make_cases.py              the list of cases + blockMesh generator
  run_case.sh, run_all.sh    run the cases in Docker
  paraview_post.py           ParaView: wall data export + screenshots
  analyze.py                 metrics table + graphs
  verify_length_rule.py      fit + verification of the graft length rule
  verify_d3.py               graft diameter sweep vs. theory
results/                     metrics.md, metrics.csv, img/ (tracked)
run/                         solver output (not tracked)
```

---

## How to reproduce

Requirements: Docker (image `opencfd/openfoam-default:2512`), ParaView 6.x,
Python 3 with numpy and matplotlib.

```bash
python3 scripts/make_cases.py        # writes experiments/ (only needed after editing the case list)
scripts/run_all.sh                    # all 22 cases in parallel, about 2 h on 10 cores
/Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_post.py
python3 scripts/analyze.py
python3 scripts/verify_length_rule.py
python3 scripts/verify_d3.py
```

Run a single case: `scripts/run_all.sh step1_direct_D2-2.0mm`.
To view a case in the ParaView GUI, open `run/<case>/<case>.foam`.

To add a case (for example another graft length), add one line to `CASES` in
`scripts/make_cases.py` and run the four commands again.

---

## Limitations

- Sudden steps are the worst case; a sutured, slightly bevelled or spatulated anastomosis is smoother.
- Rigid wall, Newtonian blood. Non-Newtonian (Carreau) viscosity would raise viscosity inside the slow recirculation zone.
- Straight, axisymmetric vessels: no curvature, kinks or end-to-side anastomoses.
- One flow waveform (carotid-like, no backflow).

---

## References

<a id="ref-1"></a>
[1] D. W. Holdsworth, C. J. D. Norley, R. Frayne, D. A. Steinman, B. K. Rutt, "Characterization of common carotid artery blood-flow waveforms in normal human subjects," *Physiological Measurement*, 20(2), 219-240, 1999. https://doi.org/10.1088/0967-3334/20/2/301

<a id="ref-2"></a>
[2] D. N. Ku, D. P. Giddens, C. K. Zarins, S. Glagov, "Pulsatile flow and atherosclerosis in the human carotid bifurcation," *Arteriosclerosis*, 5(3), 293-302, 1985. https://doi.org/10.1161/01.ATV.5.3.293

<a id="ref-3"></a>
[3] M. S. Olufsen et al., "Numerical simulation and experimental validation of blood flow in arteries with structured-tree outflow conditions," *Annals of Biomedical Engineering*, 28(11), 1281-1299, 2000. https://doi.org/10.1114/1.1326031

<a id="ref-4"></a>
[4] H. A. Himburg, D. M. Grzybowski, A. L. Hazel, J. A. LaMack, X.-M. Li, M. H. Friedman, "Spatial comparison between wall shear stress measures and porcine arterial endothelial permeability," *Am. J. Physiol. Heart Circ. Physiol.*, 286(5), H1916-H1922, 2004. https://doi.org/10.1152/ajpheart.00897.2003

<a id="ref-5"></a>
[5] E. O. Macagno, T.-K. Hung, "Computational and experimental study of a captive annular eddy," *Journal of Fluid Mechanics*, 28(1), 43-64, 1967.
