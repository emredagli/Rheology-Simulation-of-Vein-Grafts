# Rheology Simulation of Vein Grafts

OpenFOAM simulations of pulsatile blood flow through an end-to-end anastomosis
between a **1 mm donor artery** and a **larger recipient vessel**, with and
without an interposed **vein graft**. The goal is a quick, clear answer for
surgeons: how much does a diameter mismatch disturb the flow, and does a graft help?

> **New here?** [TECHNICAL_SETUP.md](TECHNICAL_SETUP.md) explains how to install Docker,
> OpenFOAM and ParaView on macOS or Windows, run a case and open the results in ParaView.

> Simplified rewrite of the earlier work in
> [fekremcinar/Rheology-Simulation-of-Vein-Grafts](https://github.com/fekremcinar/Rheology-Simulation-of-Vein-Grafts).
> Same physics (biphasic heartbeat, Newtonian blood, WSS/OSI/RRT), but a fast
> axisymmetric model and one script per task.

> **AI model:** the cases, scripts, analysis and write-up were produced with **Claude Opus 5.5**
> (Studies 1 to 4) and **Claude Fable 5.2** (Study 5), both Anthropic, in Claude Code, under
> the author's direction.

---

## Studies

| Study | Question | Cases | Details |
|---|---|---|---|
| **1. Sudden steps** (Steps 1 to 4) | How much does a diameter mismatch disturb the flow, and how large and how long should a vein graft be? | 22 | [STUDY_1_SUDDEN_STEPS.md](STUDY_1_SUDDEN_STEPS.md) |
| **2. Wedge-excision tapers** (Step 5) | Do the conclusions still hold when each suture line is a smooth taper (the wedge-excision technique) instead of a step? | 22 | [STUDY_2_WEDGE_EXCISION_TAPERS.md](STUDY_2_WEDGE_EXCISION_TAPERS.md) |
| **3. Sutured anastomosis** (Step 5 "real") | What does a usual hand-sewn anastomosis (dilated smaller end, gathered larger end, narrowed suture line) do to the flow? | 12 | [STUDY_3_SUTURED_ANASTOMOSIS.md](STUDY_3_SUTURED_ANASTOMOSIS.md) |
| **4. Compliant walls** (Step 6) | Does wall elasticity, and a stiffness mismatch between artery and vein graft, change the flow and the conclusions? | 13 | [STUDY_4_COMPLIANT_WALLS.md](STUDY_4_COMPLIANT_WALLS.md) |
| **5. Small diameters** | Do the graft rules hold for donor vessels of 0.1 to 0.9 mm, and is a graft needed there at all? | 248 | [STUDY_5_SMALL_DIAMETERS.md](STUDY_5_SMALL_DIAMETERS.md) |

![Geometry: direct anastomosis and vein graft, vessels centred on the flow axis](results/img/geometry.svg)

---

## Videos

Slow-motion 4K videos of one heartbeat (0.857 s shown in 5 s), with plain-language labels.
Studies 1 to 3 compare two cases side by side; Study 4 shows the moving vessel wall. The
files are not in git; the links below open them on Google Drive, and all of them are in this
[shared folder](https://drive.google.com/drive/folders/16dngKU7HhURb8KmF1R8l4wt8pDQRjPmd). How to read them is explained in each study's "Video" section.

| Study | Video | Compares | Size |
|---|---|---|---|
| 1 | [study1_direct_vs_graft.mp4](https://drive.google.com/file/d/1oP0opi_i4lBVQqdwpnZv22QqGGprtYWy/view) | Direct suture 1 → 2 mm vs vein graft 1.41 mm × 5 mm ([how to read](STUDY_1_SUDDEN_STEPS.md#video)) | 9.6 MB |
| 2 | [study2_step_vs_taper.mp4](https://drive.google.com/file/d/1Be42kNxXBt_tp67cVkszkQfEpcbauPbB/view) | Sudden step vs 7° taper (wedge excision), 1 → 2 mm ([how to read](STUDY_2_WEDGE_EXCISION_TAPERS.md#video)) | 9.7 MB |
| 3 | [study3_sutured_direct_vs_graft.mp4](https://drive.google.com/file/d/1t-r3IeWWbPtzIya8yfLCNOrC6cayBSkV/view) | Hand-sewn direct suture vs hand-sewn vein graft, 1 → 2 mm ([how to read](STUDY_3_SUTURED_ANASTOMOSIS.md#video)) | 13.3 MB |
| 4 | [step6_direct_D2-2.0mm.mp4](https://drive.google.com/file/d/1JK9pH2RM7NYPAJVuCbhjrx-opwrftdpV/view), [step6_graft_D2-2.0mm_L5mm_vein.mp4](https://drive.google.com/file/d/19xG4v2HRE9QyuEEiVdfPx3El8sqHZJFy/view), [step6_graft_D2-2.0mm_L5mm_vein_taper.mp4](https://drive.google.com/file/d/11aV1_coRSyzgxdFASkzkFrtEbmp75D_9/view) | Elastic walls: direct suture, vein graft, vein graft with 7° tapers ([how to read](STUDY_4_COMPLIANT_WALLS.md#videos)) | 60.1 MB |

---

## Key findings

### Study 1: sudden steps

1. **The disturbance grows quickly with the diameter ratio.** A direct suture from
   1 mm to 1.5, 2 and 3 mm creates a backflow zone of 0.6, 1.6 and 2.2 mm, and
   the wall length with oscillating shear (OSI > 0.1) grows from 0.3 to 1.2 and 3.6 mm.
2. **Use a vein graft of diameter D3 = √(D1·D2).** It gives both sutures the same
   diameter ratio and, by the flow physics, the least total disturbed length; a
   diameter sweep confirmed it. For 1 to 2 mm the backflow drops from 1.64 to
   0.88 mm (−46 %) and the oscillating-shear length by two thirds.
3. **Minimum graft length L_min = 0.14·Re_peak·(D3 − D1)**, about 6·(D3 − D1) at
   the simulated flow: 2.5 mm for 1 to 2 mm, 4.4 mm for 1 to 3 mm. Shorter grafts
   are worse (up to +76 % backflow), longer ones give no extra benefit.
4. **One graft has a limit.** If √(D2/D1) > 1.5 (D2 > 2.25·D1, e.g. 1 to 3 mm),
   both sutures stay above the surgical 3/2 ratio; two grafts in series are needed.
5. **The recipient vessel itself has low wall shear** (0.11 Pa at 2 mm, 0.03 Pa at
   3 mm, Poiseuille's law within 1 %). This depends on the vessel size, not on the
   suture technique.

Details: [Results](STUDY_1_SUDDEN_STEPS.md#results-in-one-view),
[Why √(D1·D2)](STUDY_1_SUDDEN_STEPS.md#why-the-graft-diameter-should-be-d1d2),
[Graft sizing rule](STUDY_1_SUDDEN_STEPS.md#graft-sizing-rule).

### Study 2: wedge-excision tapers

1. **A taper of 14° half-angle or less removes the disturbed flow completely.**
   With a taper length of at least 2·(D2 − D1) there is no backflow and no
   OSI > 0.1, even for 1 to 3 mm without a graft. The maximum residence time
   (max RRT) falls 14 to 100 times.
2. **The flow separates between 14° and 20°** (1 to 2 mm, Re_peak = 44). A steep
   20° taper still halves the backflow of a sudden step (1.64 → 0.80 mm).
3. **With gentle tapers the graft rules no longer matter.** Any graft diameter from
   1 to 1.55 mm and any graft length from 0.6 to 10 mm gives zero backflow at 7°.
4. **With steep 20° tapers a graft of about √(D1·D2) helps again:** every graft from
   1.3 to 1.55 mm removes the backflow, already at L = 0.6 mm. The Study 1 length
   rule stays a safe upper bound.
5. **The 7° taper is the wedge-excision technique** (a wedge of 2 × the larger
   diameter, Rickard 2009 [[9]](#ref-9)), not a plain suture.

Details: [Sudden step vs taper](STUDY_2_WEDGE_EXCISION_TAPERS.md#sudden-step-vs-7-taper),
[Taper angle](STUDY_2_WEDGE_EXCISION_TAPERS.md#how-smooth-is-smooth-enough),
[Study 1 conclusions revisited](STUDY_2_WEDGE_EXCISION_TAPERS.md#do-the-study-1-conclusions-still-hold).

### Study 3: sutured anastomosis

1. **A usual hand-sewn anastomosis behaves almost like a sudden step.** With the
   smaller end dilated, the larger end gathered by unequal bites and the suture line
   narrowing the lumen by 15 %, a direct 1 to 2 mm suture has 1.43 mm backflow
   (sudden step 1.64 mm, 7° taper 0).
2. **Here the vein graft of √(D1·D2) helps.** It cuts the backflow for 1 to 2 mm to
   0.49 mm. For 1 to 3 mm the sutured graft still leaves 0.95 mm backflow and 2.59 mm
   of oscillating shear; only wedge-excision tapers remove it.
3. **The narrowing at the suture line decides the outcome.** Without it the sutured
   graft has no backflow at all; at 25 % it is worse than sudden steps. The suture
   line alone triples the peak shear rate (above 3800 1/s, platelet activation
   starts at about 1000 1/s).
4. **The axisymmetric model draws the suture line as a closed ring,** so the lumen
   looks pinched in the images; real interrupted stitches make separate dents. The
   results are an upper estimate of the suture-line effect.
5. **The graft length rule L_min still holds.** Sutured grafts of 2.5 (= L_min), 3.5,
   5 and 10 mm all have the same 0.49 mm backflow; a longer graft brings nothing. (In the
   Study 5 recheck the 2.5 mm graft gave 0.54 mm, 10 % more, still inside the 15 % tolerance.)

> The OSI > 0.1 lengths of the sutured cases are being re-evaluated: see
> [Study 5, Phase 0b, step 8](study5/PHASE0B_FINDINGS.md#step-8-study-3-recheck).

Details: [Literature](STUDY_3_SUTURED_ANASTOMOSIS.md#what-the-literature-says),
[Geometry model](STUDY_3_SUTURED_ANASTOMOSIS.md#the-sutured-geometry-model),
[Why it looks pinched](STUDY_3_SUTURED_ANASTOMOSIS.md#why-the-suture-line-looks-like-a-pinched-ring),
[Graft length](STUDY_3_SUTURED_ANASTOMOSIS.md#graft-length),
[Results](STUDY_3_SUTURED_ANASTOMOSIS.md#results).

### Study 4: compliant walls

1. **A 1 mm artery widens only about 1.2 % per heartbeat.** Literature compliance at
   arterial pressure: artery 3.0, vein graft 1.5, ePTFE 0.9 %/100 mmHg, with a 40 mmHg
   pulse that is still undamped at 1 mm [[14]](#ref-14), [[15]](#ref-15), [[16]](#ref-16), [[19]](#ref-19), [[21]](#ref-21), [[25]](#ref-25).
2. **Elastic walls change the disturbed flow only a little.** The OSI > 0.1 wall length
   stays the same in every idealised case, the backflow zone changes by −7 to +15 %, max RRT by
   −12 to +4 %. Even an upper bound of 6 % per beat leaves the OSI unchanged.
3. **A compliance mismatch does not create disturbed flow on its own.** Even a rigid
   segment in an elastic 1 mm artery gives no backflow and max OSI 0.0001: the dynamic
   step at a suture line is about 1 % of the radius.
4. **The conclusions of Studies 1 to 3 hold:** √(D1·D2), L_min, tapers of 14° or less
   (7° tested) and the sutured geometry give the same results with elastic walls. In the sutured cases the backflow is
   unchanged and the graft still cuts it from 1.43 to 0.49 mm; only the OSI > 0.1
   length grows by 0.1 to 0.5 mm, because the OSI there sits close to the threshold
   (these OSI lengths are being re-evaluated: see
   [Study 5, Phase 0b, step 8](study5/PHASE0B_FINDINGS.md#step-8-study-3-recheck)).
5. **Compliant or stiff graft: almost no difference for the flow.** From ePTFE-stiff to
   twice as soft as the artery, backflow and OSI do not change, max RRT varies by about
   15 %. The clinical value of compliance matching lies in the wall mechanics at the
   suture line, which this flow model does not cover.

Details: [Wall values and sources](STUDY_4_COMPLIANT_WALLS.md#where-the-wall-values-come-from),
[Wall motion](STUDY_4_COMPLIANT_WALLS.md#how-much-does-the-wall-move),
[Compliant vs rigid](STUDY_4_COMPLIANT_WALLS.md#compliant-vs-rigid-walls),
[Videos](STUDY_4_COMPLIANT_WALLS.md#videos).

### Study 5: small diameters

1. **Smaller vessels tolerate a 1:2 mismatch better, and the limit belongs to the flow.**
   In the simulated small vessels a hand-sewn 1:2 anastomosis has no backflow at any
   stored moment of the heartbeat and no oscillating shear up to Re_peak about 10; Re_peak
   13 to 16 is borderline; from about 20 on it behaves as at 1 mm. With the flow assumed
   here (falling as D^2.76) that is up to 0.6 mm, 0.7 to 0.8 mm and from 0.9 mm. The limit
   is not a sharp number: the boundary lies between the simulated Re_peak 10 and 13 (a
   1 mm vessel at Re_peak 10 agrees), and with a strong pulse a short backflow was found
   at 0.5 mm.
   With twice the assumed flow the same Re_peak is reached at about 0.4 mm (arithmetic,
   not simulated).
2. **A sudden step keeps a small, fixed backflow zone** of 0.26·D1 down to 0.1 mm (the
   creeping-flow value); it exceeds that by 15 % from about 0.3 mm on.
3. **Both graft rules hold where a graft is useful.** A sewn √(D1·D2) graft removes the
   oscillating shear in every case and shortens the backflow at peak flow by 80 to 100 %; graft
   diameters of 1.3 to 1.55·D1 are close (tested at Re_peak 1 and 13, ratio 2; 1.55 is
   slightly better). The length rule gets a floor,
   L_min = max(0.5·D1, 0.14·Re_peak·(D3 − D1)); grafts at the rule length are within 5 %
   of a long graft at 0.7, 0.9 and 1 mm. Up to 0.6 mm an ideal graft with sharp ends is
   worse than the hand-sewn direct joint.
4. **Re_peak carries the rules across sizes** for the backflow at peak (within 7 % for the same pulse shape) and
   the recovery length; the timing of the backflow within the heartbeat and the OSI length
   also depend on the Womersley number.
5. **The suture line decides at the limit.** At 0.7 mm a joint without narrowing has no
   backflow, one narrowed by 25 % has 0.7·D1 of it. The shear rate at a 15 % narrowed
   suture line is 1270 to 1470 1/s at every size, which is 2.3 times the donor's own value
   at 1 mm but only 1.2 times at 0.1 mm.
6. **Numerical check of the boundary.** Away from peak flow the sewn solver setting is
   4 to 8 % off in the donor wall shear. The sewn joints at 0.6 to 0.9 mm were repeated
   with a four times smaller time step: no class changed, but the backflow lengths within
   the heartbeat moved by up to 15 to 20 % and a short OSI zone at 0.8 mm disappeared
   (Phase 0b, step 11).
7. **Method:** below Re_peak 10 the solver setting of Studies 1 to 4 is not converged in
   the time step; Study 5 uses a qualified setting and a benchmark (Oliveira 1998, within
   1.5 %). Studies 1 to 4 (Re_peak 44 and above) are not affected by this time-step
   problem. A recheck of the Study 3 cases found their published OSI lengths too long
   (next note).

Details: [Results against diameter](STUDY_5_SMALL_DIAMETERS.md#results-against-diameter),
[When is a graft not needed?](STUDY_5_SMALL_DIAMETERS.md#when-is-a-graft-not-needed),
[Length rule](STUDY_5_SMALL_DIAMETERS.md#does-the-length-rule-hold),
[Numerical qualification](study5/PHASE0B_FINDINGS.md).

### Do the two graft formulas hold in all five studies?

Study 1 derived two rules for a vein graft between a donor artery of diameter D1 and a
recipient vessel of diameter D2. Studies 2 to 5 tested them with smooth, hand-sewn and
elastic geometries and with smaller vessels. Short answer: **both rules hold wherever a graft is needed**; with
gentle tapers (wedge excision) a graft is simply no longer necessary.

| Study (geometry) | Graft diameter **D3 = √(D1·D2)** | Graft length **L_min = 0.14·Re_peak·(D3 − D1)** |
|---|---|---|
| **1. Sudden steps** | ✅ **Derived and confirmed.** A diameter sweep (1.2 to 1.7 mm for 1 → 2 mm) gives the shortest backflow at √(D1·D2) = 1.41 mm (1.64 → 0.88 mm); the optimum is flat between 1.2 and 1.55 mm. | ✅ **Derived and confirmed.** 2.5 mm for 1 → 2 mm, 4.4 mm for 1 → 3 mm. Shorter grafts: up to +76 % backflow; longer ones: no extra benefit. |
| **2. Wedge-excision tapers** | ✅ **Holds, but matters less.** With 7° tapers every graft (and no graft) has zero backflow. With steep 20° tapers every graft from 1.3 to 1.55 mm removes the backflow, and √(D1·D2) splits the disturbance equally between the two sutures. | ✅ **Safe upper bound.** After a taper the flow recovers within 3 to 75 % of the sudden-step length; no graft from 0.6 to 10 mm shows backflow. With tapers of 14° or less the length is a surgical choice. |
| **3. Sutured anastomosis** | ✅ **Holds and is needed.** The √(D1·D2) graft cuts the backflow of a sutured 1 → 2 mm joint from 1.43 to 0.49 mm. For 1 → 3 mm one graft still leaves 0.95 mm (two grafts or tapers needed). | ✅ **Sufficient.** Grafts of 2.5 (= L_min), 3.5, 5 and 10 mm all give the same 0.49 mm backflow. Wall shear recovers more slowly behind the narrowed suture line, but without backflow, so short grafts are not worse. |
| **4. Compliant (elastic) walls** | ✅ **Unchanged.** Elastic artery / vein / artery grafts keep the rigid-wall backflow (0.88 to 0.96 mm vs 1.88 mm for the direct suture) and OSI length; the sutured graft still cuts 1.43 → 0.49 mm. | ✅ **Unchanged.** The wall moves only about 1 % of the radius per beat, far less than the 40 to 200 % geometric step that sets the recovery length. Tested with a 5 mm graft (2 × L_min). |
| **5. Small diameters (0.1 to 0.9 mm)** | ✅ **Holds where a graft is useful.** The sewn √(D1·D2) graft removes the oscillating shear in every case and shortens the backflow at peak flow by 80 to 100 %; 1.3 to 1.55·D1 are close (Re_peak 1 and 13, ratio 2). Up to Re_peak about 10 (0.6 mm with the assumed flow, 1:2, gentle pulse) a hand-sewn joint has no disturbed flow and needs no graft. | ✅ **Holds as a sufficient length, with a floor:** max(0.5·D1, 0.14·Re_peak·(D3 − D1)). Grafts at the rule length are within 5 % of a long graft. Below 1 mm the shortest graft that can be sewn in the model (2 to 3 diameters) is long enough. |

What the rules mean in practice (1 mm donor, Re_peak = 44):

- **D3 = √(D1·D2)** is the geometric mean: both suture lines get the same size ratio
  (1 → 1.41 → 2 mm: 1.41× each). Each stays below the 3/2 ratio accepted for a direct
  suture as long as D2 ≤ 2.25·D1.
- **L_min ≈ 6·(D3 − D1)** keeps the disturbed zones of the two suture lines apart:
  2.5 mm for 1 → 2 mm, 4.4 mm for 1 → 3 mm. In a sutured anastomosis the shortest graft
  that can be sewn already meets it.
- **Limits:** one flow rate (Re_peak = 44), Newtonian blood, straight round vessels.
  At higher flow L_min grows in proportion to Re_peak.

### Recommendation for the surgeon

| Situation | Recommendation |
|---|---|
| Diameter change can be spread over a taper (e.g. wedge excision) | Taper length ≥ 2·(D2 − D1), better 4·(D2 − D1) (half-angle 7°). No graft needed at this flow. |
| Usual sutured anastomosis (dilation, unequal bites) | Treat it as a steep transition (rows below). Dilate the smaller end and keep the suture line from narrowing the lumen. |
| Steep or sudden transition, D2/D1 ≤ 1.5 | Direct suture; the disturbed zone stays below 1 mm. |
| Steep or sudden transition, 1.5 < D2/D1 ≤ 2.25 | Vein graft D3 = √(D1·D2), length L ≥ 6·(D3 − D1). |
| Steep or sudden transition, D2/D1 > 2.25 | One graft is not enough; consider two grafts in series. |
| Donor smaller than 1 mm, D2/D1 = 2, hand-sewn (Study 5) | Up to Re_peak about 10 (about 0.6 mm with the assumed flow; about 0.4 mm with twice the flow, by arithmetic; with a strong pulse a short backflow was found at 0.5 mm: direct suture, no flow reason for a graft. Re_peak 13 to 16 (0.7 to 0.8 mm): borderline. From Re_peak about 20 (0.9 mm): vein graft √(D1·D2) of the shortest length that can be sewn, or a wedge-excision taper. Keep the suture line from narrowing the lumen at every size. The flow in these vessels is assumed, not measured. |

Studies 1 to 4 hold for Newtonian blood, straight vessels and one flow (Re_peak = 44); Study 4 shows they also hold with elastic walls. Study 5 extends them to Re_peak 0.4 to 44 and donors of 0.1 to 0.9 mm, with an assumed (not measured) blood flow. See [Limitations](#limitations).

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

---

## Model

| Item | Choice | Why |
|---|---|---|
| Geometry | Straight vessels joined by a **sudden diameter step** at each suture line (Study 2: a conical or S-shaped taper; Study 3: a sutured shape with dilation, waist and gathered end) | Worst-case, simplest suture geometry |
| Dimensions | Donor 5 mm long, graft L = 2.5 / 5 / 10 mm, recipient 20 mm (30 mm for 3 mm) | Outlet ≥ 10 diameters away from the suture |
| Model | **2D axisymmetric** (5° wedge) | Exact for straight, round vessels at this low Reynolds number; about 50× cheaper than 3D |
| Blood | Newtonian, μ = 0.0035 Pa·s, ρ = 1060 kg/m³ | Standard for CFD comparisons |
| Wall | Rigid, no slip (Study 4: elastic, prescribed radial motion, 1.2 % diameter change per beat for the artery) | Standard; Study 4 shows elasticity changes the metrics by at most about 15 % |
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
  step5_*/                   Study 2: the key cases again with smooth tapers instead of steps
  step5_real_*/              Study 3: a realistic sutured geometry (dilation, waist, gathered end)
  step6_*/                   Study 4: compliant (elastic) walls with prescribed wall motion
scripts/
  case_template/             shared 0/, constant/, system/ files
  make_cases.py              the list of cases + blockMesh generator
  run_case.sh, run_all.sh    run the cases in Docker
  paraview_post.py           ParaView: wall data export + screenshots
  analyze.py                 metrics table + graphs
  verify_length_rule.py      fit + verification of the graft length rule
  verify_d3.py               graft diameter sweep vs. theory
  compare_smooth.py          Study 2: tapers vs. sudden steps (results/smooth.md)
  compare_real.py            Study 3: sutured geometry vs. step and taper (results/real.md)
  compare_compliant.py       Study 4: compliant vs. rigid walls (results/compliant.md)
  paraview_video.py          Study 4: 4K MP4 videos of the 3rd heartbeat (results/video/)
  run_video_case.sh          Studies 1 to 3: re-run the 3rd heartbeat with 150 writes for a video (run_video/)
  paraview_compare_video.py  Studies 1 to 3: side-by-side 4K MP4 videos (results/video/)
study5/                      Study 5: small diameters
  make_study5.py             case generator (geometry in units of D1, all case groups)
  run.sh, status.sh          run the cases in Docker, show progress
  analyze_study5.py          metrics table (study5/results/metrics.csv)
  compare_scale.py           tables and graphs against diameter and Re (study5/results/scale.md)
  cases/                     OpenFOAM cases (generated, tracked in git)
  phase0/, PHASE0B_FINDINGS.md   numerical qualification
plans/                       Study 5 plan and its review archive
questions/                   questions to the advisers and the surgeon's answers
results/                     metrics.md, metrics.csv, smooth.md, real.md, compliant.md, img/, data/
  video/                     videos of all four studies (not tracked; shared through Google Drive)
docs/img/                    images for TECHNICAL_SETUP.md
README.md                    overview and key findings
TECHNICAL_SETUP.md           installation (macOS, Windows), running cases, ParaView basics
STUDY_1_SUDDEN_STEPS.md      Study 1 in detail (Steps 1 to 4)
STUDY_2_WEDGE_EXCISION_TAPERS.md  Study 2 in detail (Step 5, tapers)
STUDY_3_SUTURED_ANASTOMOSIS.md    Study 3 in detail (Step 5 "real", sutured geometry)
STUDY_4_COMPLIANT_WALLS.md        Study 4 in detail (Step 6)
STUDY_5_SMALL_DIAMETERS.md        Study 5 in detail (donor vessels of 0.1 to 0.9 mm)
run/                         solver output (not tracked)
run_video/                   3rd heartbeat re-run for the Study 1 to 3 videos (not tracked)
```

---

## How to reproduce

Requirements: Docker (image `opencfd/openfoam-default:2512`), ParaView 6.x,
Python 3 with numpy and matplotlib, ffmpeg (for the videos). Step-by-step
installation: [TECHNICAL_SETUP.md](TECHNICAL_SETUP.md).

```bash
python3 scripts/make_cases.py        # writes experiments/ (only needed after editing the case list)
scripts/run_all.sh                    # all 69 cases in parallel (or pass case names), several hours on 10 cores
/Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_post.py
python3 scripts/analyze.py
python3 scripts/verify_length_rule.py
python3 scripts/verify_d3.py
python3 scripts/compare_smooth.py
python3 scripts/compare_real.py
python3 scripts/compare_compliant.py
/Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_video.py   # Study 4 videos
# Study 1 to 3 videos: re-run the 3rd heartbeat of the compared cases with 150 writes, then render
docker run --rm -u "$(id -u)":"$(id -g)" -v "$PWD":/work --entrypoint /bin/bash opencfd/openfoam-default:2512 -c \
  'for c in step1_direct_D2-2.0mm step2_graft_D2-2.0mm_L5mm step5_direct_D2-2.0mm step5_real_D2-2.0mm step5_real_graft_D2-2.0mm_L5mm; do bash /work/scripts/run_video_case.sh $c & done; wait'
/Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_compare_video.py
```

Run a single case: `scripts/run_all.sh step1_direct_D2-2.0mm`.
To view a case in the ParaView GUI, open `run/<case>/<case>.foam`.

To add a case (for example another graft length), add one line to `CASES` in
`scripts/make_cases.py` and run the four commands again.

---

## Limitations

- Study 1 uses sudden steps, the worst case; Study 2 covers smooth tapers, but only at one flow (Re_peak = 44). At higher flow a taper separates at a smaller angle.
- Newtonian blood. Non-Newtonian (Carreau) viscosity would raise viscosity inside the slow recirculation zone.
- Studies 1 to 3 use rigid walls. Study 4 adds elastic walls, but as a prescribed motion driven by a fixed pulse pressure (no two-way fluid-structure interaction), only in the anastomosis region, with literature compliance values measured on 2.5 to 7 mm arteries and saphenous vein (no data exist for 1 mm vessels); the suture line itself is not modelled as a stiff ring.
- Straight, axisymmetric vessels: no curvature, kinks or end-to-side anastomoses. The sutured geometry (Study 3) is axisymmetric too: the waist is a closed ring, not individual stitches, so the lumen looks pinched in the images and the suture-line effect is an upper estimate; its size is taken from OCT images of one sutured mouse artery (about 0.5 mm); the dilation factor and gather length are estimates (varied in a sensitivity study).
- One flow waveform (carotid-like, no backflow).

---

## References

<a id="ref-1"></a>
[1] D. W. Holdsworth, C. J. D. Norley, R. Frayne, D. A. Steinman, B. K. Rutt, "Characterization of common carotid artery blood-flow waveforms in normal human subjects," *Physiological Measurement*, 20(3), 219-240, 1999. https://doi.org/10.1088/0967-3334/20/3/301

<a id="ref-2"></a>
[2] D. N. Ku, D. P. Giddens, C. K. Zarins, S. Glagov, "Pulsatile flow and atherosclerosis in the human carotid bifurcation," *Arteriosclerosis*, 5(3), 293-302, 1985. https://doi.org/10.1161/01.ATV.5.3.293

<a id="ref-3"></a>
[3] C. D. Murray, "The physiological principle of minimum work: I. The vascular system and the cost of blood volume," *Proceedings of the National Academy of Sciences of the USA*, 12(3), 207-214, 1926. https://doi.org/10.1073/pnas.12.3.207

<a id="ref-4"></a>
[4] H. A. Himburg, D. M. Grzybowski, A. L. Hazel, J. A. LaMack, X.-M. Li, M. H. Friedman, "Spatial comparison between wall shear stress measures and porcine arterial endothelial permeability," *Am. J. Physiol. Heart Circ. Physiol.*, 286(5), H1916-H1922, 2004. https://doi.org/10.1152/ajpheart.00897.2003

<a id="ref-5"></a>
[5] E. O. Macagno, T.-K. Hung, "Computational and experimental study of a captive annular eddy," *Journal of Fluid Mechanics*, 28(1), 43-64, 1967. https://doi.org/10.1017/S0022112067001892

<a id="ref-6"></a>
[6] N. R. Tai, H. J. Salacinski, A. Edwards, G. Hamilton, A. M. Seifalian, "Compliance properties of conduits used in vascular reconstruction," *British Journal of Surgery*, 87(11), 1516-1524, 2000. https://doi.org/10.1046/j.1365-2168.2000.01566.x

<a id="ref-7"></a>
[7] W. M. Abbott, J. Megerman, J. E. Hasson, G. L'Italien, D. F. Warnock, "Effect of compliance mismatch on vascular graft patency," *Journal of Vascular Surgery*, 5(2), 376-382, 1987. https://doi.org/10.1016/0741-5214(87)90148-0

<a id="ref-8"></a>
[8] P. D. Ballyk, C. Walsh, J. Butany, M. Ojha, "Compliance mismatch may promote graft-artery intimal hyperplasia by altering suture-line stresses," *Journal of Biomechanics*, 31(3), 229-237, 1998. https://doi.org/10.1016/s0197-3975(97)00111-5

<a id="ref-9"></a>
[9] R. F. Rickard, C. Meyer, D. A. Hudson, "Computational modeling of microarterial anastomoses with size discrepancy (small-to-large)," *Journal of Surgical Research*, 153(1), 1-11, 2009. https://doi.org/10.1016/j.jss.2008.02.038

<a id="ref-10"></a>
[10] R. Nocini, V. Pinto, L. Contu, G. De Santis, M. Pignatti, "Solving vessel caliber mismatch in microvascular anastomosis: a comprehensive review, novel techniques, and a surgical guide for optimal outcomes," *Journal of Hand and Microsurgery*, 17(1), 100179, 2025. https://doi.org/10.1016/j.jham.2024.100179

<a id="ref-11"></a>
[11] R. A. J. Wain, J. P. M. Whitty, M. D. Dalal, M. C. Holmes, W. Ahmed, "Blood flow through sutured and coupled microvascular anastomoses: a comparative computational study," *Journal of Plastic, Reconstructive & Aesthetic Surgery*, 67(7), 951-959, 2014. https://doi.org/10.1016/j.bjps.2014.03.016

<a id="ref-12"></a>
[12] J. Al-Sukhun, C. Lindqvist, N. Ashammakhi, H. Penttilä, "Microvascular stress analysis. Part I: simulation of microvascular anastomoses using finite element analysis," *British Journal of Oral and Maxillofacial Surgery*, 45(2), 130-137, 2007. https://doi.org/10.1016/j.bjoms.2005.11.022

<a id="ref-13"></a>
[13] Y. Huang, G. J. Furtmüller, D. Tong, S. Zhu, W. P. A. Lee, G. Brandacher et al., "MEMS-based handheld Fourier domain Doppler optical coherence tomography for intraoperative microvascular anastomosis imaging," *PLoS ONE*, 9(12), e114215, 2014. https://doi.org/10.1371/journal.pone.0114215

<a id="ref-14"></a>
[14] N. R. Tai, *Development and Evaluation of a Compliant Polyurethane, Endothelial Cell Seeded Vascular Graft for use in Infrainguinal Arterial Bypass*, Master of Surgery thesis, University of London (Royal Free Hospital and Medical School, University College London), ProQuest 10014901 (published 2016). Table 3.3: compliance of human external iliac artery, saphenous vein, Dacron and ePTFE at mean pressures 30 to 100 mmHg (pulse pressure 60 mmHg); the data behind [6].

<a id="ref-15"></a>
[15] S. Laurent, X. Girerd, J.-J. Mourad, P. Lacolley, L. Beck, P. Boutouyrie, J.-P. Mignot, M. Safar, "Elastic modulus of the radial artery wall material is not increased in patients with essential hypertension," *Arteriosclerosis and Thrombosis*, 14(7), 1223-1231, 1994. https://doi.org/10.1161/01.atv.14.7.1223

<a id="ref-16"></a>
[16] L. A. Bortolotto, O. Hanon, G. Franconi, P. Boutouyrie, S. Legrain, X. Girerd, "The aging process modifies the distensibility of elastic but not muscular arteries," *Hypertension*, 34(4 Pt 2), 889-892, 1999. https://doi.org/10.1161/01.hyp.34.4.889

<a id="ref-17"></a>
[17] R. M. Bruno, N. Di Lascio, S. Vitali, P. Rossi, R. Gherardini, S. Taddei, F. Faita, D. Caramella, L. Ghiadoni, "P41 Increased stiffness in the digital arteries of essential hypertensive women: the FUCHSIA study," *Artery Research*, 24, 90, 2018 (conference abstract). https://doi.org/10.1016/j.artres.2018.10.094

<a id="ref-18"></a>
[18] K. Shlimon, M. Lindenberger, R. De Basso, M. Cinthio, N. Bjarnegård, "Increased diameter and stiffness of elastic but not muscular arteries in men with abdominal aortic aneurysm," *Journal of Applied Physiology*, 136(6), 1410-1417, 2024. https://doi.org/10.1152/japplphysiol.00875.2023

<a id="ref-19"></a>
[19] W. J. Bos, J. van Goudoever, G. A. van Montfrans, A. H. van den Meiracker, K. H. Wesseling, "Reconstruction of brachial artery pressure from noninvasive finger pressure measurements," *Circulation*, 94(8), 1870-1875, 1996. https://doi.org/10.1161/01.cir.94.8.1870

<a id="ref-20"></a>
[20] P. Segers, D. Mahieu, J. Kips, E. Rietzschel, M. De Buyzere, D. De Bacquer, S. Bekaert, G. De Backer et al., "Amplification of the pressure pulse in the upper limb in healthy, middle-aged men and women," *Hypertension*, 54(2), 414-420, 2009. https://doi.org/10.1161/hypertensionaha.109.133009

<a id="ref-21"></a>
[21] B. W. Zweifach, "Quantitative studies of microcirculatory structure and function. I. Analysis of pressure distribution in the terminal vascular bed in cat mesentery," *Circulation Research*, 34(6), 841-857, 1974. PMID 4832709. https://doi.org/10.1161/01.res.34.6.841

<a id="ref-22"></a>
[22] G. L. Baumbach, J. E. Siems, D. D. Heistad, "Effects of local reduction in pressure on distensibility and composition of cerebral arterioles," *Circulation Research*, 68(2), 338-351, 1991. https://doi.org/10.1161/01.RES.68.2.338

<a id="ref-23"></a>
[23] J. Fenger-Gron, M. J. Mulvany, K. L. Christensen, "Mesenteric blood pressure profile of conscious, freely moving rats," *Journal of Physiology*, 488(3), 753-760, 1995. https://doi.org/10.1113/jphysiol.1995.sp021006

<a id="ref-24"></a>
[24] P. Basu, U. Sen, N. Tyagi, S. C. Tyagi, "Blood flow interplays with elastin:collagen and MMP:TIMP ratios to maintain healthy vascular structure and function," *Vascular Health and Risk Management*, 6, 215-228, 2010. https://doi.org/10.2147/vhrm.s9472

<a id="ref-25"></a>
[25] R. P. Cambria, J. Megerman, D. C. Brewster, D. F. Warnock, J. Hasson, W. M. Abbott, "The evolution of morphologic and biomechanical changes in reversed and in-situ vein grafts," *Annals of Surgery*, 205(2), 167-174, 1987. https://doi.org/10.1097/00000658-198702000-00011

<a id="ref-26"></a>
[26] C. D. Owens, N. Wake, J. G. Jacot, M. Gerhard-Herman, P. Gaccione, M. Belkin, M. A. Creager, M. S. Conte, "Early biomechanical changes in lower extremity vein grafts: distinct temporal phases of remodeling and wall stiffness," *Journal of Vascular Surgery*, 44(4), 740-746, 2006. https://doi.org/10.1016/j.jvs.2006.06.005

<a id="ref-27"></a>
[27] P. B. Dobrin, F. N. Littooy, J. Golan, B. Blakeman, J. Fareed, "Mechanical and histologic changes in canine vein grafts," *Journal of Surgical Research*, 44(3), 259-265, 1988. https://doi.org/10.1016/0022-4804(88)90056-x

<a id="ref-28"></a>
[28] R. L. Wesly, R. N. Vaishnav, J. C. Fuchs, D. J. Patel, J. C. Greenfield Jr., "Static linear and nonlinear elastic properties of normal and arterialized venous tissue in dog and man," *Circulation Research*, 37(4), 509-520, 1975. https://doi.org/10.1161/01.res.37.4.509

<a id="ref-29"></a>
[29] R. Walden, G. J. L'Italien, J. Megerman, W. M. Abbott, "Matched elastic properties and successful arterial grafting," *Archives of Surgery*, 115(10), 1166-1169, 1980. https://doi.org/10.1001/archsurg.1980.01380100018004

<a id="ref-30"></a>
[30] D. B. Camasão, D. Mantovani, "The mechanical characterization of blood vessels and their substitutes in the continuous quest for physiological-relevant performances. A critical review," *Materials Today Bio*, 10, 100106, 2021. https://doi.org/10.1016/j.mtbio.2021.100106

<a id="ref-31"></a>
[31] J. E. Hasson, J. Megerman, W. M. Abbott, "Increased compliance near vascular anastomoses," *Journal of Vascular Surgery*, 2(3), 419-423, 1985. https://doi.org/10.1016/0741-5214(85)90095-3

<a id="ref-32"></a>
[32] S. Laurent, J. Cockcroft, L. Van Bortel, P. Boutouyrie, C. Giannattasio, D. Hayoz, B. Pannier, C. Vlachopoulos et al., "Expert consensus document on arterial stiffness: methodological issues and clinical applications," *European Heart Journal*, 27(21), 2588-2605, 2006. https://doi.org/10.1093/eurheartj/ehl254

<a id="ref-33"></a>
[33] L. H. Peterson, R. E. Jensen, J. Parnell, "Mechanical properties of arteries in vivo," *Circulation Research*, 8(3), 622-639, 1960. https://doi.org/10.1161/01.res.8.3.622

<a id="ref-34"></a>
[34] K. Rhee, J. M. Tarbell, "A study of the wall shear rate distribution near the end-to-end anastomosis of a rigid graft and a compliant artery," *Journal of Biomechanics*, 27(3), 329-338, 1994. https://doi.org/10.1016/0021-9290(94)90009-4

<a id="ref-35"></a>
[35] M. W. Weston, K. Rhee, J. M. Tarbell, "Compliance and diameter mismatch affect the wall shear rate distribution near an end-to-end anastomosis," *Journal of Biomechanics*, 29(2), 187-198, 1996. https://doi.org/10.1016/0021-9290(95)00028-3

<a id="ref-36"></a>
[36] Y. Qiu, J. M. Tarbell, "Computational simulation of flow in the end-to-end anastomosis of a rigid graft and a compliant artery," *ASAIO Journal*, 42(5), M702-M709, 1996. https://doi.org/10.1097/00002480-199609000-00078
