#!/usr/bin/env python3
"""Generate all OpenFOAM cases of the study into experiments/.

Every case is an axisymmetric (2D wedge) vessel made of straight sections
joined end to end (sudden diameter change at each suture line):

    donor D1 = 1 mm  ->  [optional vein graft D3, length L]  ->  recipient D2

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


def main():
    for name, sections in CASES.items():
        case = EXP / name
        if case.exists():
            shutil.rmtree(case)
        shutil.copytree(TEMPLATE, case)
        (case / "system" / "blockMeshDict").write_text(block_mesh_dict(sections))
        if name in FLOW_FACTOR:
            u = case / "0" / "U"
            q = 2.404e-8 * FLOW_FACTOR[name]
            u.write_text(u.read_text().replace("Qmean = 2.404e-8;    // mean flow [m3/s] = 0.024 mL/s",
                                               f"Qmean = {q:.4g};    // mean flow [m3/s] = {q * 1e6:.3f} mL/s"))
        print(f"{name}: {sections}")


if __name__ == "__main__":
    main()
