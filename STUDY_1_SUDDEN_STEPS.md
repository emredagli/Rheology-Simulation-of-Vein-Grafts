# Study 1: sudden diameter steps and vein grafts

[Overview (README)](README.md) · **Study 1: sudden steps** · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · [Study 5: small diameters](STUDY_5_SMALL_DIAMETERS.md)

> **AI model:** the cases, scripts, analysis and write-up of this study were produced
> with **Claude Opus 5.5** (Anthropic) in Claude Code, under the author's direction.

## Summary for clinicians

- **Question:** a 1 mm donor artery is joined end to end to a larger recipient
  vessel (1 to 3 mm). How much does the size mismatch disturb the blood flow, and
  does a vein graft interposition help? If so, how wide and how long should the graft be?
- **What was simulated:** computer flow simulations (CFD) of pulsatile blood flow
  through straight, round vessels, with an abrupt change of diameter at every suture
  line. This abrupt "step" is the worst case; smoother transitions are covered in
  [Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md) and [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md).
- **Mismatch:** up to a diameter ratio of about 1.5 the disturbed zone after the suture
  line is shorter than 1 mm. At 1:2 the backflow zone is 1.6 mm long, at 1:3 2.2 mm.
- **Vein graft:** a graft of diameter √(D1·D2) (1.41 mm for a 1 to 2 mm mismatch)
  splits one large step into two small ones and roughly halves the backflow zone. A
  length of about 6·(D3 − D1) is enough (2.5 mm for 1 to 2 mm); longer grafts gave no
  extra benefit.
- **Limit:** for 1 to 3 mm, one graft still leaves both suture lines above the 3/2
  ratio; two grafts in series would be needed (suggested, not simulated).
- **What no technique changes:** the wide recipient vessel itself has low wall shear
  stress, simply because the same small donor flow passes through a wider tube.

Steps 1 to 4 of the project: a 1 mm donor artery is joined to a larger recipient
vessel by a **sudden diameter step** at the suture line, directly or through a vein
graft. Model and metrics are described in the [README](README.md#model);
the follow-ups are [Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md) (smooth tapers,
wedge excision) and [Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md) (a real sutured anastomosis).

## Contents

- [Summary for clinicians](#summary-for-clinicians)
- [Terms](#terms)
- [Research question](#research-question)
- [Results in one view](#results-in-one-view)
- [Why the graft diameter should be √(D1·D2)](#why-the-graft-diameter-should-be-d1d2)
- [Graft sizing rule](#graft-sizing-rule)
- [Step 1: direct anastomosis](#step-1-direct-anastomosis-recipient-diameter-grows)
- [Step 2: vein graft](#step-2-vein-graft)
- [Clinical summary](#clinical-summary)
- [Video](#video)
- [Limitations](#limitations)
- [References](#references)

---

## Terms

- **D1, D2, D3, L:** diameter of the donor artery (1 mm), of the recipient vessel, and
  of the interposed vein graft; L is the graft length.
- **Axisymmetric model:** the vessels are treated as perfectly round and straight, so
  the flow is the same all the way round the circumference and only one slice has to be
  computed. This is fast and accurate for straight round vessels, but it cannot show
  individual stitches, kinks or end-to-side anastomoses.
- **Peak systole:** the moment of highest flow in each heartbeat.
- **Recirculation (backflow) zone:** just past a sudden widening, blood near the wall
  turns round and flows backwards in a slow eddy. Blood is trapped there (stasis), one
  element of Virchow's triad for thrombosis. The *recirculation length* is the length of
  this zone along the wall at peak systole.
- **Wall shear stress (WSS):** the frictional drag that flowing blood exerts on the
  endothelium, in pascal (Pa). *TAWSS* is its average over the heartbeat. Arterial WSS of
  about 1.5 Pa or more protects the endothelium; values below about 0.4 Pa are
  associated with atherosclerosis [[1]](#ref-1).
- **Oscillatory shear index (OSI):** how much the wall shear reverses direction during
  a heartbeat, from 0 (always forward) to 0.5 (forward and backward equally) [[2]](#ref-2).
  Here OSI > 0.1 marks a disturbed wall. Sites with low and oscillating WSS develop
  intimal thickening and plaque [[3]](#ref-3); at bypass and vein graft anastomoses
  they are linked to intimal hyperplasia [[4]](#ref-4).
- **Relative residence time (RRT):** combines TAWSS and OSI into one number for how long
  blood stays near the wall; higher is worse [[5]](#ref-5).
- **Reynolds number (Re):** the ratio of the momentum of the blood to its viscous
  friction. Low values mean smooth (laminar) flow; here Re is 44 at peak systole in the
  donor, far below turbulence. The higher Re, the longer the disturbed zone after a step.
- **Womersley number:** how strongly the pulsation shapes the velocity profile [[6]](#ref-6).
  Values of about 1 (0.75 to 2.2 here) mean the flow is nearly steady at each instant.
- **Poiseuille flow:** the steady, parabolic flow in a long straight tube. Its WSS is
  4μQ/(πR³) (μ blood viscosity, Q flow, R radius): for the same flow, WSS falls with the
  cube of the radius. It is the reference value for "undisturbed" flow.
- **Recovery length:** distance after a suture line until the wall shear is back within
  10 % of its Poiseuille value, that is, until the flow has settled.
- **Inflow:** a carotid-like pulsatile waveform [[7]](#ref-7) scaled to a 1 mm artery;
  blood is modelled as a fluid of constant viscosity (Newtonian, 3.5 mPa·s).

## Research question

The donor vessel is fixed at **D1 = 1 mm**. The recipient vessel it is sutured
to gets larger (D2 = 1, 1.5, 2, 3 mm). The common surgical rule says a graft is
needed when the diameter ratio exceeds **3/2**.

![Geometry: direct anastomosis and vein graft, vessels centred on the flow axis](results/img/geometry.svg)

1. **Step 1:** how does flow disturbance grow as D2/D1 grows (direct suture)?
2. **Step 2:** for D2 = 2 mm and 3 mm, does a vein graft reduce it, and how long should the graft be?

The graft diameter is the geometric mean D3 = √(D1·D2), so both suture lines
have the same ratio (1.41 for D2 = 2 mm, 1.73 for D2 = 3 mm).

Step 3 verifies the graft length rule with shorter grafts and doubled flow;
Step 4 sweeps the graft diameter around √(D1·D2).

The metrics (recirculation length, TAWSS, OSI, RRT) are explained under
[Terms](#terms) and in the [README](README.md#the-metrics-only-the-important-ones).

---

## Results in one view

| Case | Recirculation length at peak systole [mm] | Wall length with OSI > 0.1 [mm] | Max OSI [-] | TAWSS in recipient [Pa] | RRT in recipient [1/Pa] | Max RRT [1/Pa] |
|---|---|---|---|---|---|---|
| [Direct 1 → 1 mm](results/img/step1_direct_D2-1.0mm.png) | 0.00 | 0.00 | 0.00 | 0.858 | 1.2 | 1 |
| [Direct 1 → 1.5 mm](results/img/step1_direct_D2-1.5mm.png) | 0.60 | 0.32 | 0.40 | 0.255 | 3.9 | 71 |
| [Direct 1 → 2 mm](results/img/step1_direct_D2-2.0mm.png) | 1.64 | 1.20 | 0.47 | 0.108 | 9.3 | 275 |
| [Direct 1 → 3 mm](results/img/step1_direct_D2-3.0mm.png) | 2.20 | 3.60 | 0.50 | 0.032 | 31.3 | 4121 |
| [Graft 1.41 mm × 2.5 mm, 1 → 2 mm](results/img/step2_graft_D2-2.0mm_L2.5mm.png) | 0.88 | 0.40 | 0.38 | 0.108 | 9.3 | 170 |
| [Graft 1.41 mm × 5 mm, 1 → 2 mm](results/img/step2_graft_D2-2.0mm_L5mm.png) | 0.88 | 0.40 | 0.38 | 0.108 | 9.3 | 163 |
| [Graft 1.41 mm × 10 mm, 1 → 2 mm](results/img/step2_graft_D2-2.0mm_L10mm.png) | 0.88 | 0.40 | 0.39 | 0.108 | 9.3 | 163 |
| [Graft 1.73 mm × 5 mm, 1 → 3 mm](results/img/step2_graft_D2-3.0mm_L5mm.png) | 1.85 | 1.61 | 0.47 | 0.032 | 31.3 | 2076 |

Click a case to see its velocity and streamlines at peak systole.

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
   interact once the graft is longer than that (see the [sizing rule](#graft-sizing-rule) below).
4. **What a graft cannot change:** far downstream, the wall shear in the recipient
   vessel depends only on its diameter (the flow is set by the 1 mm donor). It
   falls from 0.86 Pa (1 mm) to 0.11 Pa (2 mm) and 0.03 Pa (3 mm), all below the
   0.4 Pa threshold [[1]](#ref-1), and RRT rises by the same factor. The simulated values match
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
1.4 to 2.1 mm (1 to 3 mm) were simulated; D3 = 1.0 is the direct suture. Click a D3 value to see that case.

| D2 [mm] | D3 [mm] | Ratio step 1 / step 2 | Total recovery length, simulated [mm] | predicted [mm] | Recirculation [mm] | OSI > 0.1 wall length [mm] |
|---|---|---|---|---|---|---|
| 2 | [1](results/img/step1_direct_D2-2.0mm.png) | 1.00 / 2.00 | 2.92 | 3.09 | 1.64 | 1.20 |
| 2 | [1.2](results/img/step4_d3_D2-2.0mm_D3-1.2mm.png) | 1.20 / 1.67 | 2.81 | 2.67 | 0.92 | 0.48 |
| 2 | [1.3](results/img/step4_d3_D2-2.0mm_D3-1.3mm.png) | 1.30 / 1.54 | 2.81 | 2.59 | 0.96 | 0.40 |
| 2 | [1.41](results/img/step2_graft_D2-2.0mm_L5mm.png) | 1.41 / 1.42 | 2.81 | 2.56 | 0.88 | 0.40 |
| 2 | [1.55](results/img/step4_d3_D2-2.0mm_D3-1.55mm.png) | 1.55 / 1.29 | 2.81 | 2.59 | 0.97 | 0.56 |
| 2 | [1.7](results/img/step4_d3_D2-2.0mm_D3-1.7mm.png) | 1.70 / 1.18 | 2.90 | 2.70 | 1.21 | 0.64 |
| 3 | [1](results/img/step1_direct_D2-3.0mm.png) | 1.00 / 3.00 | 5.00 | 6.17 | 2.20 | 3.60 |
| 3 | [1.4](results/img/step4_d3_D2-3.0mm_D3-1.4mm.png) | 1.40 / 2.14 | 4.56 | 4.76 | 1.68 | 2.00 |
| 3 | [1.73](results/img/step2_graft_D2-3.0mm_L5mm.png) | 1.73 / 1.73 | 4.58 | 4.52 | 1.85 | 1.61 |
| 3 | [2.1](results/img/step4_d3_D2-3.0mm_D3-2.1mm.png) | 2.10 / 1.43 | 4.96 | 4.72 | 2.16 | 1.76 |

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
the Reynolds number and the step height [[8]](#ref-8). We measured, after every suture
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
| [1 → 1.25 mm](results/img/step3_direct_D2-1.25mm.png) | 0.125 | 44 | 0.84 | 0.78 |
| 1 → 1.41 mm | 0.205 | 44 | 1.32 | 1.28 |
| 1 → 1.5 mm | 0.250 | 44 | 1.64 | 1.56 |
| 1 → 1.73 mm | 0.365 | 44 | 2.22 | 2.27 |
| [1 → 1.75 mm](results/img/step3_direct_D2-1.75mm.png) | 0.375 | 44 | 2.28 | 2.33 |
| 1 → 2 mm | 0.500 | 44 | 2.92 | 3.11 |
| 1 → 3 mm | 1.000 | 44 | 5.00 | 6.22 |
| [1.41 → 2 mm, double flow](results/img/step3_flow2x_graft_D2-2.0mm_L10mm.png) | 0.295 | 63 | 2.60 | 2.60 |
| [1 → 1.41 mm, double flow](results/img/step3_flow2x_graft_D2-2.0mm_L10mm.png) | 0.205 | 88 | 2.52 | 2.55 |
| [1 → 1.5 mm, double flow](results/img/step3_flow2x_direct_D2-1.5mm.png) | 0.250 | 88 | 3.08 | 3.11 |

| Graft | L [mm] | L / recovery length | Recirculation [mm] | OSI > 0.1 wall length [mm] |
|---|---|---|---|---|
| 1 → 1.41 → 2 mm | [0.6](results/img/step3_graft_D2-2.0mm_L0.6mm.png) | 0.47 | 1.33 | 0.87 |
| 1 → 1.41 → 2 mm | [1.2](results/img/step3_graft_D2-2.0mm_L1.2mm.png) | 0.94 | 1.04 | 0.48 |
| 1 → 1.41 → 2 mm | [2.5](results/img/step2_graft_D2-2.0mm_L2.5mm.png) | 1.96 | 0.88 | 0.40 |
| 1 → 1.41 → 2 mm | [5](results/img/step2_graft_D2-2.0mm_L5mm.png) | 3.92 | 0.88 | 0.40 |
| 1 → 1.41 → 2 mm | [10](results/img/step2_graft_D2-2.0mm_L10mm.png) | 7.84 | 0.88 | 0.40 |
| 1 → 1.73 → 3 mm | [1.1](results/img/step3_graft_D2-3.0mm_L1.1mm.png) | 0.48 | 3.26 | 2.95 |
| 1 → 1.73 → 3 mm | [2.2](results/img/step3_graft_D2-3.0mm_L2.2mm.png) | 0.97 | 1.90 | 1.99 |
| 1 → 1.73 → 3 mm | [5](results/img/step2_graft_D2-3.0mm_L5mm.png) | 2.20 | 1.85 | 1.61 |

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

The [2.5 mm](results/img/step2_graft_D2-2.0mm_L2.5mm.png) and [10 mm](results/img/step2_graft_D2-2.0mm_L10mm.png) grafts look the same as the 5 mm graft.

![Step 2 wall profiles](results/img/step2_wall_profiles.png)

### Clinical summary

- Up to a ratio of about 1.5, a direct suture leaves only a sub-millimetre disturbed zone.
- From a ratio of 2, use a graft with diameter D3 = √(D1·D2) and length L ≥ 6·(D3 − D1) (2.5 mm for 1 to 2 mm). Longer grafts gave no extra benefit.
- From a ratio of 3, one graft is not enough to keep every step below 3/2; consider two grafts in series.
- In every case the larger recipient vessel itself has low wall shear. This is a property of the vessel size, not of the suture technique.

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
| [study1_direct_vs_graft.mp4](https://drive.google.com/file/d/1oP0opi_i4lBVQqdwpnZv22QqGGprtYWy/view) | A: direct suture 1 → 2 mm with a sudden step. B: vein graft 1.41 mm × 5 mm in between | 10 s (overview + zoom) | 9.6 MB |

**What to look for:** in A a large vortex (arrows turning back towards the step) fills the corner behind the step during systole; its backflow zone grows to about 2 mm just after peak flow (1.64 mm at the moment of peak flow used in the tables). In B the same step is split into two smaller ones, and each leaves only a small vortex (together about 1 mm). In diastole both almost disappear.

The link opens the video on Google Drive (all videos: [shared folder](https://drive.google.com/drive/folders/16dngKU7HhURb8KmF1R8l4wt8pDQRjPmd)); it is not
in git (`results/video/` is ignored). To render it again, re-run the 3rd heartbeat
of both cases with `scripts/run_video_case.sh` and then run `scripts/paraview_compare_video.py`
(see the [README](README.md#how-to-reproduce)).

Still frame at peak flow (whole anastomosis):

![Video frame](results/img/study1_direct_vs_graft_frame.png)

## Limitations

- **Idealized geometry.** Straight, perfectly round vessels joined by abrupt steps: the
  worst case of a transition. Real anastomoses are smoother ([Study 2](STUDY_2_WEDGE_EXCISION_TAPERS.md))
  or have their own suture-line shape ([Study 3](STUDY_3_SUTURED_ANASTOMOSIS.md)).
  Curvature, kinks, vessel twisting and end-to-side anastomoses are not modelled.
- **Blood as a simple fluid.** Constant viscosity (Newtonian); in reality blood becomes
  more viscous where it flows slowly, for example inside a recirculation zone.
- **Rigid walls.** The vessel wall does not move with the pulse here; [Study 4](STUDY_4_COMPLIANT_WALLS.md)
  shows that wall elasticity changes the results only a little.
- **One flow condition.** One carotid-like waveform at one flow (Re_peak = 44). Higher
  flow gives longer disturbed zones and needs a proportionally longer graft.
- **The length rule is fitted to these simulations**, not taken from the literature or
  from clinical data. The two-graft suggestion for large mismatch was not simulated.
- **Flow markers, not outcomes.** WSS, OSI, RRT and backflow are surrogate markers
  associated with thrombosis and intimal hyperplasia. The model contains no platelets,
  clotting or vessel-wall biology and does not predict patency.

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
6. Womersley JR. Method for the calculation of velocity, rate of flow and viscous drag in arteries when the pressure gradient is known. J Physiol. 1955;127(3):553-63. doi:[10.1113/jphysiol.1955.sp005276](https://doi.org/10.1113/jphysiol.1955.sp005276)

<a id="ref-7"></a>
7. Holdsworth DW, Norley CJD, Frayne R, Steinman DA, Rutt BK. Characterization of common carotid artery blood-flow waveforms in normal human subjects. Physiol Meas. 1999;20(3):219-40. doi:[10.1088/0967-3334/20/3/301](https://doi.org/10.1088/0967-3334/20/3/301)

<a id="ref-8"></a>
8. Macagno EO, Hung TK. Computational and experimental study of a captive annular eddy. J Fluid Mech. 1967;28(1):43-64. doi:[10.1017/S0022112067001892](https://doi.org/10.1017/S0022112067001892)

[Overview (README)](README.md) · **Study 1: sudden steps** · [Study 2: wedge-excision tapers](STUDY_2_WEDGE_EXCISION_TAPERS.md) · [Study 3: sutured anastomosis](STUDY_3_SUTURED_ANASTOMOSIS.md) · [Study 4: compliant walls](STUDY_4_COMPLIANT_WALLS.md) · [Study 5: small diameters](STUDY_5_SMALL_DIAMETERS.md)
