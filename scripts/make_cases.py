#!/usr/bin/env python3
"""Generate all OpenFOAM cases of the study into experiments/.

Every case is an axisymmetric (2D wedge) vessel made of straight sections
joined end to end:

    donor D1 = 1 mm  ->  [optional vein graft D3, length L]  ->  recipient D2

Steps 1-4: sudden diameter change at each suture line.
Step 5: smooth transition (taper of length T) at each suture line; the
cylindrical section lengths stay the same, the taper is inserted between them.

Usage:  python3 scripts/make_cases.py
"""
import math
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiments"
TEMPLATE = ROOT / "scripts" / "case_template"

D1 = 1.0            # donor (inlet) diameter [mm], fixed for the whole study
L_IN = 5.0          # donor length upstream of the first suture [mm]

# name -> list of (length_mm, diameter_mm) sections, inlet first
CASES = {
    # Step 1: direct end-to-end anastomosis, recipient diameter grows
    "step1_direct_D2-1.0mm": [(L_IN, D1), (20.0, 1.0)],
    "step1_direct_D2-1.5mm": [(L_IN, D1), (20.0, 1.5)],
    "step1_direct_D2-2.0mm": [(L_IN, D1), (20.0, 2.0)],
    "step1_direct_D2-3.0mm": [(L_IN, D1), (30.0, 3.0)],
    # Step 2: vein graft between 1 mm donor and 2 mm recipient,
    # D3 = sqrt(1*2) = 1.41 mm so both suture ratios are 1.41 (< 3/2)
    "step2_graft_D2-2.0mm_L2.5mm": [(L_IN, D1), (2.5, 1.41), (20.0, 2.0)],
    "step2_graft_D2-2.0mm_L5mm":   [(L_IN, D1), (5.0, 1.41), (20.0, 2.0)],
    "step2_graft_D2-2.0mm_L10mm":  [(L_IN, D1), (10.0, 1.41), (20.0, 2.0)],
    # 3 mm recipient with one graft D3 = sqrt(1*3) = 1.73 mm
    "step2_graft_D2-3.0mm_L5mm":   [(L_IN, D1), (5.0, 1.73), (30.0, 3.0)],
    # Step 3: verification of the graft length rule
    #   grafts shorter than the rule, extra step heights, and doubled flow (Re)
    "step3_graft_D2-2.0mm_L0.6mm": [(L_IN, D1), (0.6, 1.41), (20.0, 2.0)],
    "step3_graft_D2-2.0mm_L1.2mm": [(L_IN, D1), (1.2, 1.41), (20.0, 2.0)],
    "step3_graft_D2-3.0mm_L1.1mm": [(L_IN, D1), (1.1, 1.73), (30.0, 3.0)],
    "step3_graft_D2-3.0mm_L2.2mm": [(L_IN, D1), (2.2, 1.73), (30.0, 3.0)],
    "step3_direct_D2-1.25mm":      [(L_IN, D1), (20.0, 1.25)],
    "step3_direct_D2-1.75mm":      [(L_IN, D1), (20.0, 1.75)],
    "step3_flow2x_direct_D2-1.5mm":      [(L_IN, D1), (20.0, 1.5)],
    "step3_flow2x_graft_D2-2.0mm_L10mm": [(L_IN, D1), (10.0, 1.41), (20.0, 2.0)],
    # Step 4: graft diameter sweep around D3 = sqrt(D1*D2) (lengths above L_min)
    "step4_d3_D2-2.0mm_D3-1.2mm":  [(L_IN, D1), (5.0, 1.2), (20.0, 2.0)],
    "step4_d3_D2-2.0mm_D3-1.3mm":  [(L_IN, D1), (5.0, 1.3), (20.0, 2.0)],
    "step4_d3_D2-2.0mm_D3-1.55mm": [(L_IN, D1), (5.0, 1.55), (20.0, 2.0)],
    "step4_d3_D2-2.0mm_D3-1.7mm":  [(L_IN, D1), (5.0, 1.7), (20.0, 2.0)],
    "step4_d3_D2-3.0mm_D3-1.4mm":  [(L_IN, D1), (8.0, 1.4), (30.0, 3.0)],
    "step4_d3_D2-3.0mm_D3-2.1mm":  [(L_IN, D1), (8.0, 2.1), (30.0, 3.0)],
}


def smooth(sections, alpha_deg=7.0, shape="linear"):
    """Insert a taper ("taper", T, shape) between sections of different diameter.

    T is set by the taper half-angle: T = h / tan(alpha), h = step height.
    """
    out = [sections[0]]
    for (_, d0), sec in zip(sections[:-1], sections[1:]):
        h = abs(sec[1] - d0) / 2
        out.append(("taper", round(h / math.tan(math.radians(alpha_deg)), 2), shape))
        out.append(sec)
    return out


# Step 5: the key cases again with smooth transitions (half-angle 7 deg)
CASES.update({
    "step5_direct_D2-1.5mm": smooth([(L_IN, D1), (20.0, 1.5)]),
    "step5_direct_D2-2.0mm": smooth([(L_IN, D1), (20.0, 2.0)]),
    "step5_direct_D2-3.0mm": smooth([(L_IN, D1), (30.0, 3.0)]),
    # taper angle variants on the 1 -> 2 mm case, and an S-shaped (cosine) taper
    "step5_direct_D2-2.0mm_a3.5":  smooth([(L_IN, D1), (20.0, 2.0)], 3.5),
    "step5_direct_D2-2.0mm_a10":   smooth([(L_IN, D1), (20.0, 2.0)], 10.0),
    "step5_direct_D2-2.0mm_a14":   smooth([(L_IN, D1), (20.0, 2.0)], 14.0),
    "step5_direct_D2-2.0mm_a20":   smooth([(L_IN, D1), (20.0, 2.0)], 20.0),
    "step5_direct_D2-2.0mm_cos":   smooth([(L_IN, D1), (20.0, 2.0)], 7.0, "cosine"),
    # vein graft D3 = sqrt(D1*D2); L = cylindrical graft length between the tapers
    "step5_graft_D2-2.0mm_L0.6mm": smooth([(L_IN, D1), (0.6, 1.41), (20.0, 2.0)]),
    "step5_graft_D2-2.0mm_L1.2mm": smooth([(L_IN, D1), (1.2, 1.41), (20.0, 2.0)]),
    "step5_graft_D2-2.0mm_L2.5mm": smooth([(L_IN, D1), (2.5, 1.41), (20.0, 2.0)]),
    "step5_graft_D2-2.0mm_L5mm":   smooth([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)]),
    "step5_graft_D2-2.0mm_L10mm":  smooth([(L_IN, D1), (10.0, 1.41), (20.0, 2.0)]),
    "step5_graft_D2-3.0mm_L2.5mm": smooth([(L_IN, D1), (2.5, 1.73), (30.0, 3.0)]),
    "step5_graft_D2-3.0mm_L5mm":   smooth([(L_IN, D1), (5.0, 1.73), (30.0, 3.0)]),
    "step5_graft_D2-3.0mm_L10mm":  smooth([(L_IN, D1), (10.0, 1.73), (30.0, 3.0)]),
    # short graft diameter sweep around sqrt(1*2) = 1.41 mm
    "step5_d3_D2-2.0mm_D3-1.3mm":  smooth([(L_IN, D1), (5.0, 1.3), (20.0, 2.0)]),
    "step5_d3_D2-2.0mm_D3-1.55mm": smooth([(L_IN, D1), (5.0, 1.55), (20.0, 2.0)]),
    # steep tapers (20 deg, these still separate): does the graft rule come back?
    "step5_graft_D2-2.0mm_L0.6mm_a20": smooth([(L_IN, D1), (0.6, 1.41), (20.0, 2.0)], 20.0),
    "step5_graft_D2-2.0mm_L5mm_a20":   smooth([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], 20.0),
    "step5_d3_D2-2.0mm_D3-1.3mm_a20":  smooth([(L_IN, D1), (5.0, 1.3), (20.0, 2.0)], 20.0),
    "step5_d3_D2-2.0mm_D3-1.55mm_a20": smooth([(L_IN, D1), (5.0, 1.55), (20.0, 2.0)], 20.0),
})

# Step 5 "real": the geometry a surgeon actually makes with interrupted sutures
# (simple vein graft or direct end-to-end, mismatch handled by dilation of the
# smaller end and unequal bites on the larger end). See STUDY_3 for the sources.
DILATION = 1.15     # mechanical dilation of the smaller end (radius factor at the suture line)
WAIST = 0.15        # diameter narrowing at the suture line (OCT: 28-39 % area, Huang 2014)
BITE = 0.15         # half-width of the narrowed suture zone [mm] (bite ~1.5 wall thicknesses)
GATHER = 0.5        # length over which the gathered larger end opens up again [mm]
DX_SUTURE = 0.02    # axial cell size in the suture zone [mm]


def real(sections, kd=DILATION, waist=WAIST, bite=BITE, gather=GATHER):
    """Replace every suture line by a sutured-anastomosis piece ("taper", L, "suture:...").

    The piece takes ld = 1 upstream diameter from the end of the upstream section
    (dilated zone) and gather mm from the start of the downstream one.
    """
    out = [list(sections[0])]
    for sec in sections[1:]:
        ld = out[-1][1]
        # a gathered wall cannot fold steeper than about 45 deg: the cosine opening has a
        # max slope of (pi/2)*dr/lg, so lg >= (pi/2)*dr
        dr = sec[1] / 2 - min(ld / 2 * kd, sec[1] / 2)
        lg = round(max(gather, math.pi / 2 * dr), 2)
        out[-1][0] = round(out[-1][0] - ld, 3)
        out.append(["taper", round(ld + lg, 3), f"suture:{kd}:{waist}:{ld}:{lg}:{bite}"])
        out.append([round(sec[0] - lg, 3), sec[1]])
    return [tuple(s) for s in out]


CASES.update({
    # equal 1 mm vessels: the suture line alone
    "step5_real_D2-1.0mm":         real([(L_IN, D1), (20.0, 1.0)]),
    "step5_real_D2-1.5mm":         real([(L_IN, D1), (20.0, 1.5)]),
    "step5_real_D2-2.0mm":         real([(L_IN, D1), (20.0, 2.0)]),
    "step5_real_graft_D2-2.0mm_L5mm": real([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)]),
    "step5_real_graft_D2-3.0mm_L5mm": real([(L_IN, D1), (5.0, 1.73), (30.0, 3.0)]),
    # graft length sweep: does L_min = 0.14*Re_peak*(D3 - D1) (2.5 mm here) hold with sutures?
    # The suture zones take about 1.9 mm of the graft, so L must stay above that.
    "step5_real_graft_D2-2.0mm_L2.5mm": real([(L_IN, D1), (2.5, 1.41), (20.0, 2.0)]),
    "step5_real_graft_D2-2.0mm_L3.5mm": real([(L_IN, D1), (3.5, 1.41), (20.0, 2.0)]),
    "step5_real_graft_D2-2.0mm_L10mm": real([(L_IN, D1), (10.0, 1.41), (20.0, 2.0)]),
    # sensitivity of the main graft case to the uncertain suture parameters
    "step5_real_graft_D2-2.0mm_L5mm_nowaist": real([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], waist=0.0),
    "step5_real_graft_D2-2.0mm_L5mm_waist25": real([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], waist=0.25),
    "step5_real_graft_D2-2.0mm_L5mm_nodil":   real([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], kd=1.0),
    "step5_real_graft_D2-2.0mm_L5mm_gather1": real([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], gather=1.0),
})

# Step 6: compliant (elastic) walls with prescribed motion
#   R(x, t) = R0(x) * (1 + Cd(x) * dp(t)),  Cd = diametral compliance = C_area / 2
# Diametral compliance Cd = (dD/D)/dp [1/mmHg] at the operating pressure (mean about
# 90-100 mmHg), not averaged down to 30 mmHg, where veins and arteries are far softer.
#   artery 3.0 %/100 mmHg: Tai 2000 thesis table, human artery at mean 100 mmHg 2.6, at 90 mmHg
#          3.2; in vivo radial artery 2.8 (Laurent 1994) and 3.6 (Bortolotto 1999)
#   vein   1.5 %/100 mmHg: Tai 2000, saphenous vein at mean 100 mmHg; in vivo vein grafts 1.74
#          (Cambria 1987)
#   ePTFE  0.9 %/100 mmHg: Tai 2000 at mean 100 mmHg
# Pulse pressure 40 mmHg: still undamped at 1 mm (pulse is amplified out to the finger
# arteries and attenuates only below about 100 um), rat femoral about 38 mmHg (Basu 2010).
CD_ARTERY = 3.0e-4      # native muscular artery
CD_VEIN = 1.5e-4        # saphenous vein under arterial pressure
CD_EPTFE = 0.9e-4       # ePTFE prosthesis (stiff graft)
PULSE_MMHG = 40.0       # systolic - diastolic pressure
CD_UPPER = 1.5e-3       # sensitivity: upper end of small-artery data (6 % per beat)
SUTURE_BLEND = 1.0      # length over which Cd changes at a sudden step [mm] (centred on it)
# Only the anastomosis region is elastic: the recipient is compliant for RECIPIENT_ELASTIC mm
# after the last suture (or taper end), then blends to rigid over RIGID_BLEND mm. The rest of
# the recipient is only an outlet extension; if all of it were elastic it would store more
# blood in systole than the 1 mm donor delivers and suck flow back in through the outlet.
RECIPIENT_ELASTIC = 7.0
RIGID_BLEND = 2.0
A, V = CD_ARTERY, CD_VEIN
# name -> (sections, Cd of every cylindrical section)
COMPLIANT = {
    "step6_rigid_direct_D2-2.0mm":   ([(L_IN, D1), (20.0, 2.0)], [0, 0]),
    "step6_direct_D2-2.0mm":         ([(L_IN, D1), (20.0, 2.0)], [A, A]),
    # upper bound: 6 % diameter change per beat (digital artery estimate, Bruno 2018)
    "step6_direct_D2-2.0mm_upper":   ([(L_IN, D1), (20.0, 2.0)], [CD_UPPER, CD_UPPER]),
    "step6_direct_D2-2.0mm_taper":   (smooth([(L_IN, D1), (20.0, 2.0)]), [A, A]),
    "step6_direct_D2-3.0mm":         ([(L_IN, D1), (30.0, 3.0)], [A, A]),
    "step6_graft_D2-2.0mm_L5mm_vein":       ([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], [A, V, A]),
    "step6_graft_D2-2.0mm_L5mm_vein_taper": (smooth([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)]), [A, V, A]),
    # sutured geometry (Study 3) with elastic walls (Study 4); rigid twins are step5_real_*
    "step6_real_direct_D2-2.0mm":           (real([(L_IN, D1), (20.0, 2.0)]), [A, A]),
    "step6_real_graft_D2-2.0mm_L5mm_vein":  (real([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)]), [A, V, A]),
    # compliance mismatch sweep: graft as compliant as the artery, stiffer (ePTFE), more compliant
    "step6_graft_D2-2.0mm_L5mm_matched":    ([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], [A, A, A]),
    "step6_graft_D2-2.0mm_L5mm_stiff":      ([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], [A, CD_EPTFE, A]),
    "step6_graft_D2-2.0mm_L5mm_compliant":  ([(L_IN, D1), (5.0, 1.41), (20.0, 2.0)], [A, 2 * A, A]),
    # compliance mismatch alone: straight 1 mm vessel with a rigid 5 mm segment
    "step6_straight_D2-1.0mm_rigidgraft":   ([(L_IN, D1), (5.0, 1.0), (20.0, 1.0)], [A, 0, A]),
}
# Cases that need tighter pressure-velocity coupling: with 2 outer correctors the steep
# 1.73 -> 3 mm gathered end sent spurious wall-shear spikes upstream into the straight donor.
STRICT_PIMPLE = {"step5_real_graft_D2-3.0mm_L5mm"}
VIDEO_CASES = {"step6_direct_D2-2.0mm", "step6_graft_D2-2.0mm_L5mm_vein",
               "step6_graft_D2-2.0mm_L5mm_vein_taper"}
VIDEO_WRITES = 150      # writes per heartbeat for the video cases (otherwise 35)
# Pulse pressure shape phi(t) in [0, 1] over one heartbeat: upstroke starts with
# the flow upstroke (no transit delay over a few cm), peak 35 ms after peak flow,
# dicrotic notch at the flow minimum (valve closure), then diastolic decay.
P_TT = [0, 0.087, 0.105, 0.122, 0.140, 0.157, 0.175, 0.192, 0.21, 0.24, 0.28, 0.32, 0.35,
        0.3665, 0.38, 0.40, 0.43, 0.48, 0.55, 0.62, 0.70, 0.78, 0.857]
P_PHI = [0, 0, 0.12, 0.38, 0.66, 0.86, 0.97, 1.0, 0.98, 0.93, 0.85, 0.76, 0.69,
         0.64, 0.66, 0.67, 0.65, 0.58, 0.47, 0.36, 0.24, 0.11, 0]
CASES.update({k: v[0] for k, v in COMPLIANT.items()})

# Cases run with a multiple of the normal donor flow (higher Reynolds number)
FLOW_FACTOR = {
    "step3_flow2x_direct_D2-1.5mm": 2.0,
    "step3_flow2x_graft_D2-2.0mm_L10mm": 2.0,
}

DR = 0.03           # radial cell size [mm]
DX_FINE = 0.08      # axial cell size near suture lines [mm]
DX_COARSE = 0.2     # axial cell size far downstream [mm]
FINE_AFTER_STEP = 6.0  # fine region length after the last suture [mm]
WEDGE_DEG = 5.0
NU = 3.3e-6         # kinematic viscosity [m2/s]
# The PISO solver oscillates when the viscous number nu*dt/dr^2 is much above
# its value in steps 1-4 (3.7 at dr = 0.03 mm, dt = 1 ms). Smooth cases have
# finer radial cells in the narrow vessels, so their max time step is reduced.
MAX_VISC_NUMBER = 3.5
# Steep tapers (> 10 deg) give skewed cells (non-orthogonality up to 20 deg) and
# PISO oscillates there: use 2 outer and 1 non-orthogonal corrector instead.
STEEP_TAPER_DEG = 10.0


def graded_cells(length, first, last):
    """Cells and expansion ratio for a geometric axial grading first -> last."""
    if length <= first or last <= first:
        return max(1, round(length / first)), 1.0
    r = (length - first) / (length - last)
    n = 1 + math.log(last / first) / math.log(r)
    return max(1, round(n)), last / first


def axial_segments(sections):
    """Split sections into (x0, x1, R, cells, grading) axial segments [mm]."""
    segs, x = [], 0.0
    for i, (length, d) in enumerate(sections):
        r = d / 2
        last = i == len(sections) - 1
        if last and length > FINE_AFTER_STEP:
            nf = round(FINE_AFTER_STEP / DX_FINE)
            segs.append((x, x + FINE_AFTER_STEP, r, nf, 1.0))
            n, g = graded_cells(length - FINE_AFTER_STEP, DX_FINE, DX_COARSE)
            segs.append((x + FINE_AFTER_STEP, x + length, r, n, g))
        else:
            segs.append((x, x + length, r, max(1, round(length / DX_FINE)), 1.0))
        x += length
    return segs


def block_mesh_dict(sections):
    segs = axial_segments(sections)
    radii = sorted({s[2] for s in segs})
    bands = list(zip([0.0] + radii[:-1], radii))  # radial bands (ra, rb)
    a = math.radians(WEDGE_DEG / 2)

    verts, index = [], {}

    def v(x, r, side):
        key = (round(x, 6), round(r, 6), 0 if r == 0 else side)
        if key not in index:
            index[key] = len(verts)
            z = 0.0 if r == 0 else side * r * math.sin(a)
            verts.append((x * 1e-3, r * math.cos(a) * 1e-3, z * 1e-3))
        return index[key]

    blocks, wall, inlet, outlet = [], [], [], []
    front, back = [], []
    for k, (x0, x1, R, nx, gx) in enumerate(segs):
        for (ra, rb) in bands:
            if rb > R + 1e-9:
                break
            nr = max(1, round((rb - ra) / DR))
            b00, b10, b11, b01 = v(x0, ra, -1), v(x1, ra, -1), v(x1, rb, -1), v(x0, rb, -1)
            f00, f10, f11, f01 = v(x0, ra, 1), v(x1, ra, 1), v(x1, rb, 1), v(x0, rb, 1)
            blocks.append(f"    hex ({b00} {b10} {b11} {b01} {f00} {f10} {f11} {f01}) "
                          f"({nx} {nr} 1) simpleGrading ({gx:.4f} 1 1)")
            front.append(f"({f00} {f10} {f11} {f01})")
            back.append(f"({b00} {b01} {b11} {b10})")
            if abs(rb - R) < 1e-9:
                wall.append(f"({b01} {b11} {f11} {f01})")
            # x0 face: inlet, or step wall if previous segment is narrower here
            prevR = segs[k - 1][2] if k > 0 else None
            if k == 0:
                inlet.append(f"({b00} {f00} {f01} {b01})")
            elif ra >= prevR - 1e-9:
                wall.append(f"({b00} {f00} {f01} {b01})")
            nextR = segs[k + 1][2] if k + 1 < len(segs) else None
            if nextR is None:
                outlet.append(f"({b10} {b11} {f11} {f10})")
            elif ra >= nextR - 1e-9:
                wall.append(f"({b10} {b11} {f11} {f10})")

    def patch(name, typ, faces):
        body = "\n".join("            " + f for f in faces)
        return f"    {name}\n    {{\n        type {typ};\n        faces\n        (\n{body}\n        );\n    }}"

    vtxt = "\n".join(f"    ({x:.9g} {y:.9g} {z:.9g}) // {i}" for i, (x, y, z) in enumerate(verts))
    geo = " -> ".join(f"D={d} mm, L={l} mm" for l, d in sections)
    return f"""FoamFile
{{
    version 2.0;
    format  ascii;
    class   dictionary;
    object  blockMeshDict;
}}
// Generated by scripts/make_cases.py. Do not edit by hand.
// Axisymmetric wedge ({WEDGE_DEG} deg), x = flow direction, sections:
// {geo}

scale 1;

vertices
(
{vtxt}
);

blocks
(
{chr(10).join(blocks)}
);

boundary
(
{patch("inlet", "patch", inlet)}
{patch("outlet", "patch", outlet)}
{patch("wall", "wall", wall)}
{patch("front", "wedge", front)}
{patch("back", "wedge", back)}
);
"""


def cos_ramp(s):
    s = min(max(s, 0.0), 1.0)
    return (1 - math.cos(math.pi * s)) / 2


def taper_radius(x0, x1, r0, r1, shape, x):
    if shape.startswith("suture"):
        return suture_radius(x - x0, r0, r1, *map(float, shape.split(":")[1:]))
    s = (x - x0) / (x1 - x0)
    if shape == "cosine":
        s = cos_ramp(s)
    return r0 + (r1 - r0) * s


def suture_radius(x, r_up, r_dn, kd, waist, ld, lg, bite):
    """Wall radius of a sutured end-to-end anastomosis, x from the piece start [mm].

    The smaller upstream end is dilated by kd over ld, the larger downstream end
    is gathered by unequal bites down to that radius at the suture line (x = ld)
    and opens up again over lg, and the suture line itself narrows the lumen by
    the diameter fraction waist over +-bite (cosine profile).
    """
    r_m = min(r_up * kd, r_dn) if r_dn > r_up else r_up
    if x < ld:
        r = r_up + (r_m - r_up) * cos_ramp(x / ld)
    else:
        r = r_m + (r_dn - r_m) * cos_ramp((x - ld) / lg)
    if abs(x - ld) < bite:
        r -= waist * r_m * math.cos(math.pi * (x - ld) / (2 * bite)) ** 2
    return r


def pieces(sections):
    """(length, d_start, d_end, shape) for every piece, cylinders and tapers."""
    out = []
    for i, sec in enumerate(sections):
        if sec[0] == "taper":
            out.append((sec[1], sections[i - 1][1], sections[i + 1][1], sec[2]))
        else:
            out.append((sec[0], sec[1], sec[1], "cyl"))
    return out


def block_mesh_dict_smooth(sections):
    """Mesh for a vessel with tapers: one radial block per axial segment, the
    wall vertices follow the taper (cosine tapers get polyLine wall edges)."""
    pcs = pieces(sections)
    nr = round(max(p[2] for p in pcs) / 2 / DR)
    segs, x = [], 0.0          # (x0, x1, r0, r1, shape, nx, grading)
    for i, (length, d0, d1, shape) in enumerate(pcs):
        r0, r1 = d0 / 2, d1 / 2
        if i == len(pcs) - 1 and length > FINE_AFTER_STEP:
            segs.append((x, x + FINE_AFTER_STEP, r0, r1, shape, round(FINE_AFTER_STEP / DX_FINE), 1.0))
            n, g = graded_cells(length - FINE_AFTER_STEP, DX_FINE, DX_COARSE)
            segs.append((x + FINE_AFTER_STEP, x + length, r0, r1, shape, n, g))
        else:
            dx = DX_SUTURE if shape.startswith("suture") else DX_FINE
            segs.append((x, x + length, r0, r1, shape, max(1, round(length / dx)), 1.0))
        x += length
    a = math.radians(WEDGE_DEG / 2)

    verts, index = [], {}

    def pt(x, r, side):
        z = 0.0 if r == 0 else side * r * math.sin(a)
        return (x * 1e-3, r * math.cos(a) * 1e-3, z * 1e-3)

    def v(x, r, side):
        key = (round(x, 6), round(r, 6), 0 if r == 0 else side)
        if key not in index:
            index[key] = len(verts)
            verts.append(pt(x, r, side))
        return index[key]

    blocks, edges, wall, front, back = [], [], [], [], []
    for x0, x1, r0, r1, shape, nx, gx in segs:
        b00, b10, b11, b01 = v(x0, 0, -1), v(x1, 0, -1), v(x1, r1, -1), v(x0, r0, -1)
        f00, f10, f11, f01 = v(x0, 0, 1), v(x1, 0, 1), v(x1, r1, 1), v(x0, r0, 1)
        blocks.append(f"    hex ({b00} {b10} {b11} {b01} {f00} {f10} {f11} {f01}) "
                      f"({nx} {nr} 1) simpleGrading ({gx:.4f} 1 1)")
        front.append(f"({f00} {f10} {f11} {f01})")
        back.append(f"({b00} {b01} {b11} {b10})")
        wall.append(f"({b01} {b11} {f11} {f01})")
        if shape != "linear" and shape != "cyl":
            npts = 400 if shape.startswith("suture") else 40
            for side, (va, vb) in ((-1, (b01, b11)), (1, (f01, f11))):
                xs = [x0 + (x1 - x0) * k / npts for k in range(1, npts)]
                p = " ".join("({:.9g} {:.9g} {:.9g})".format(*pt(xx, taper_radius(x0, x1, r0, r1, shape, xx), side))
                             for xx in xs)
                edges.append(f"    polyLine {va} {vb} ({p})")
    inlet = [f"({v(0, 0, -1)} {v(0, 0, 1)} {v(0, segs[0][2], 1)} {v(0, segs[0][2], -1)})"]
    xe, re_ = segs[-1][1], segs[-1][3]
    outlet = [f"({v(xe, 0, -1)} {v(xe, re_, -1)} {v(xe, re_, 1)} {v(xe, 0, 1)})"]

    def patch(name, typ, faces):
        body = "\n".join("            " + f for f in faces)
        return f"    {name}\n    {{\n        type {typ};\n        faces\n        (\n{body}\n        );\n    }}"

    vtxt = "\n".join(f"    ({x:.9g} {y:.9g} {z:.9g}) // {i}" for i, (x, y, z) in enumerate(verts))
    geo = " -> ".join(f"taper {d0}-{d1} mm {shape}, L={l} mm" if shape != "cyl" else f"D={d0} mm, L={l} mm"
                      for l, d0, d1, shape in pcs)
    return f"""FoamFile
{{
    version 2.0;
    format  ascii;
    class   dictionary;
    object  blockMeshDict;
}}
// Generated by scripts/make_cases.py. Do not edit by hand.
// Axisymmetric wedge ({WEDGE_DEG} deg), x = flow direction, sections:
// {geo}

scale 1;

vertices
(
{vtxt}
);

blocks
(
{chr(10).join(blocks)}
);

edges
(
{chr(10).join(edges)}
);

boundary
(
{patch("inlet", "patch", inlet)}
{patch("outlet", "patch", outlet)}
{patch("wall", "wall", wall)}
{patch("front", "wedge", front)}
{patch("back", "wedge", back)}
);
"""


def compliance_knots(sections, cds):
    """(x [mm], Cd) knots; Cd is cosine-blended between consecutive knots: over the
    taper, or over SUTURE_BLEND centred on a sudden step. The recipient turns rigid
    RECIPIENT_ELASTIC mm after its start."""
    knots, x, k = [], 0.0, 0
    for i, sec in enumerate(sections):
        if sec[0] == "taper":
            x += sec[1]
            continue
        prev_cyl = i > 0 and sections[i - 1][0] != "taper"
        next_cyl = i + 1 < len(sections) and sections[i + 1][0] != "taper"
        knots.append((x + (SUTURE_BLEND / 2 if prev_cyl else 0), cds[k]))
        if i == len(sections) - 1:          # recipient: elastic part, then rigid extension
            knots.append((x + RECIPIENT_ELASTIC, cds[k]))
            knots.append((x + RECIPIENT_ELASTIC + RIGID_BLEND, 0.0))
        knots.append((x + sec[0] - (SUTURE_BLEND / 2 if next_cyl else 0), cds[k] if i < len(sections) - 1 else 0.0))
        x += sec[0]
        k += 1
    return knots


def c_array(name, vals, fmt):
    return f"static const scalar {name}[{len(vals)}] = {{{', '.join(format(v, fmt) for v in vals)}}};"


def write_compliant(case, sections, cds, video):
    """Moving-mesh files: wall point displacement R0*Cd(x)*dp(t), moving-wall U."""
    knots = compliance_knots(sections, cds)
    xs = [k[0] * 1e-3 for k in knots]
    cs = [k[1] * PULSE_MMHG for k in knots]          # radial strain at full pulse
    (case / "constant" / "dynamicMeshDict").write_text("""FoamFile
{
    version 2.0;
    format  ascii;
    class   dictionary;
    object  dynamicMeshDict;
}
// Prescribed wall motion (0/pointDisplacement), interior points follow a Laplace equation.
dynamicFvMesh   dynamicMotionSolverFvMesh;
motionSolverLibs (fvMotionSolvers);
motionSolver    displacementLaplacian;
displacementLaplacianCoeffs { diffusivity uniform; }
""")
    (case / "0" / "pointDisplacement").write_text(f"""FoamFile
{{
    version 2.0;
    format  ascii;
    class   pointVectorField;
    object  pointDisplacement;
}}
// Generated by scripts/make_cases.py. Wall: R(x,t) = R0(x)*(1 + Cd(x)*dp(t)),
// dp(t) = {PULSE_MMHG:g} mmHg * phi(t). Knots (x [mm], Cd [1/mmHg]):
// {' '.join(f'({x:g}, {c:g})' for x, c in knots)}
dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);

boundaryField
{{
    wall
    {{
        type            codedFixedValue;
        value           uniform (0 0 0);
        name            compliantWall;
        codeInclude
        #{{
            #include "pointIOField.H"
            #include "polyMesh.H"
        #}};
        code
        #{{
            const scalar T = 0.857;
            {c_array("tt", P_TT, ".4f")}
            {c_array("ph", P_PHI, ".3f")}
            const int NP = {len(P_TT)};
            {c_array("xk", xs, ".6g")}
            {c_array("ck", cs, ".6g")}      // Cd * pulse pressure
            const int NK = {len(xs)};

            const scalar tm = fmod(this->db().time().value(), T);
            scalar phi = 0;
            for (int i = 0; i < NP-1; i++)
            {{
                if (tm >= tt[i] && tm < tt[i+1])
                {{
                    phi = ph[i] + (tm - tt[i])/(tt[i+1] - tt[i])*(ph[i+1] - ph[i]);
                    break;
                }}
            }}

            // undeformed wall points from constant/polyMesh/points
            static autoPtr<vectorField> p0Ptr;
            if (!p0Ptr)
            {{
                pointIOField allPts
                (
                    IOobject("points", this->db().time().constant(), polyMesh::meshSubDir,
                             this->db(), IOobject::MUST_READ, IOobject::NO_WRITE, false)
                );
                p0Ptr.reset(new vectorField(allPts, this->patch().meshPoints()));
            }}
            const vectorField& p0 = p0Ptr();

            vectorField d(p0.size(), Zero);
            forAll(p0, i)
            {{
                const scalar x = p0[i].x();
                scalar c = ck[NK-1];
                if (x <= xk[0]) c = ck[0];
                else
                {{
                    for (int k = 0; k < NK-1; k++)
                    {{
                        if (x < xk[k+1])
                        {{
                            scalar s = (x - xk[k])/max(xk[k+1] - xk[k], SMALL);
                            s = 0.5*(1 - cos(M_PI*s));
                            c = ck[k] + (ck[k+1] - ck[k])*s;
                            break;
                        }}
                    }}
                }}
                d[i] = vector(0, p0[i].y(), p0[i].z())*c*phi;
            }}
            this->operator==(d);
        #}};
    }}
    inlet   {{ type fixedNormalSlip; n (1 0 0); value uniform (0 0 0); }}
    outlet  {{ type fixedNormalSlip; n (1 0 0); value uniform (0 0 0); }}
    front   {{ type wedge; }}
    back    {{ type wedge; }}
}}
""")
    u = case / "0" / "U"
    u.write_text(u.read_text()
                 .replace("wall    { type noSlip; }", "wall    { type movingWallVelocity; value uniform (0 0 0); }")
                 .replace("            const scalar R0 = 0.0005;         // donor radius [m] (D1 = 1 mm)\n", "")
                 .replace("            const scalar Umean =",
                          "            // donor radius now: the inlet edge moves with the wall\n"
                          "            scalar R0 = 0;\n"
                          "            const pointField& pp = patch().patch().localPoints();\n"
                          "            forAll(pp, i) { R0 = max(R0, sqrt(sqr(pp[i].y()) + sqr(pp[i].z()))); }\n"
                          "            const scalar Umean ="))
    fs = case / "system" / "fvSolution"
    fs.write_text(fs.read_text()
                  .replace("    UFinal { $U; }",
                           "    UFinal { $U; }\n"
                           "    \"pcorr.*\" { $p; tolerance 1e-08; relTol 0; }\n"
                           "    \"cellDisplacement.*\" { solver GAMG; smoother GaussSeidel; tolerance 1e-12; relTol 0; }")
                  .replace("    nNonOrthogonalCorrectors",
                           "    correctPhi               yes;\n    moveMeshOuterCorrectors  no;\n"
                           "    nNonOrthogonalCorrectors"))
    cd = case / "system" / "controlDict"
    txt = cd.read_text().replace("    pInlet\n", """    flowIn
    {
        type            surfaceFieldValue;
        libs            (fieldFunctionObjects);
        regionType      patch;
        name            inlet;
        operation       sum;
        fields          (phi);
        writeFields     false;
        writeControl    timeStep;
        log             false;
    }
    flowOut
    {
        $flowIn;
        name            outlet;
    }
    pInlet
""")
    if video:
        txt = txt.replace("writeInterval   0.0244857;     // T/35 -> one write lands near peak systole",
                          f"writeInterval   {0.857 / VIDEO_WRITES:.7g};     // T/{VIDEO_WRITES} for the video")
    cd.write_text(txt)


def main():
    for name, sections in CASES.items():
        case = EXP / name
        if case.exists():
            shutil.rmtree(case)
        shutil.copytree(TEMPLATE, case)
        smooth_case = any(sec[0] == "taper" for sec in sections)
        bmd = block_mesh_dict_smooth(sections) if smooth_case else block_mesh_dict(sections)
        (case / "system" / "blockMeshDict").write_text(bmd)
        if smooth_case:
            pcs = pieces(sections)
            nr = round(max(p[2] for p in pcs) / 2 / DR)
            r_min = min(p[1] for p in pcs) / 2
            for sec, (l, d0, d1, shape) in zip(sections, pcs):
                if shape.startswith("suture"):
                    r_min = min(r_min, *(taper_radius(0, l, d0 / 2, d1 / 2, shape, l * k / 400) for k in range(401)))
            dr_min = r_min / nr * 1e-3
            dt = min(1e-3, MAX_VISC_NUMBER * dr_min ** 2 / NU)
            cd = case / "system" / "controlDict"
            cd.write_text(cd.read_text().replace("maxDeltaT       1e-03;",
                                                 f"maxDeltaT       {dt:.3g};   // nu*dt/dr_min^2 <= {MAX_VISC_NUMBER}"))
            steep = max(math.degrees(math.atan(abs(d1 - d0) / 2 / l)) for l, d0, d1, _ in pcs)
            # suture pieces: the gathered end opens at up to ~55 deg, mesh non-orthogonality 60-76 deg
            sutured = any(p[3].startswith("suture") for p in pcs)
            if steep > STEEP_TAPER_DEG or sutured:
                fs = case / "system" / "fvSolution"
                fs.write_text(fs.read_text().replace("nOuterCorrectors         1;", "nOuterCorrectors         2;")
                              .replace("nNonOrthogonalCorrectors 0;",
                                       f"nNonOrthogonalCorrectors {2 if sutured else 1};"))
            if sutured:   # standard remedy for non-orthogonality above ~70 deg
                fsch = case / "system" / "fvSchemes"
                fsch.write_text(fsch.read_text()
                                .replace("default Gauss linear corrected;", "default Gauss linear limited corrected 0.33;")
                                .replace("{ default corrected; }", "{ default limited corrected 0.33; }"))
            if name in STRICT_PIMPLE:
                fs = case / "system" / "fvSolution"
                fs.write_text(fs.read_text().replace("nOuterCorrectors         2;", "nOuterCorrectors         3;")
                              .replace("relTol 0.05;", "relTol 0.01;"))
        if name in COMPLIANT:
            write_compliant(case, sections, COMPLIANT[name][1], name in VIDEO_CASES)
        if name in FLOW_FACTOR:
            u = case / "0" / "U"
            q = 2.404e-8 * FLOW_FACTOR[name]
            u.write_text(u.read_text().replace("Qmean = 2.404e-8;    // mean flow [m3/s] = 0.024 mL/s",
                                               f"Qmean = {q:.4g};    // mean flow [m3/s] = {q * 1e6:.3f} mL/s"))
        print(f"{name}: {sections}")


if __name__ == "__main__":
    main()
