#!/usr/bin/env python3
"""Study 5, Phase 0: numerical test cases for a 0.1 mm donor vessel.

Why 0.1 mm was slow or failed (plan section 3): the case generator works in
absolute millimetres (2 radial cells at 0.1 mm), and with a mesh scaled to the
diameter the viscous time-step limit nu*dt/dr^2 <= 3.5 makes the time step
100 times smaller than at 1 mm. These cases test both causes and the remedies.

It reuses the mesh code of scripts/make_cases.py; only the mesh constants are
scaled with the donor diameter. The inlet is the first-draft Study 5 Q(t):
    Qmean = 0.024 * D^2.76 mL/s, pulse amplitude M(D) = 1.3*sqrt(D) (peak/mean 1.33 at 0.1 mm).
The plan has since replaced M(D) by two pulse scenarios (peak/mean 2.05 and 4.75).

Usage:  python3 study5/phase0/make_phase0.py      (writes study5/phase0/cases/)
"""
import math
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import make_cases as mc  # noqa: E402

OUT = HERE / "cases"
D1 = 0.1                     # donor diameter [mm]
S = D1 / 1.0                 # length scale relative to the 1 mm studies
N_EXP = 2.76                 # Q ~ D^n (Riva 1985), plan section 5
QMEAN = 0.024e-6 * D1 ** N_EXP          # [m3/s]
M_H = 4.66                   # (max - min)/mean of the carotid shape
AMP = 1.3 * math.sqrt(D1) / M_H         # pulse amplitude factor s(D)
T_PEAK = 0.1571              # time of peak flow in the waveform table [s]
END = 0.3                    # past peak systole; the start-up lasts R^2/nu < 1 ms here

# mesh constants of make_cases.py in mm (1 mm studies)
MESH_1MM = dict(DR=0.03, DX_FINE=0.08, DX_COARSE=0.2, FINE_AFTER_STEP=6.0, DX_SUTURE=0.02)

TUBE = [(5.0 * S, D1), (20.0 * S, D1)]                       # straight 0.1 mm vessel
SUTURED = mc.real([(5.0 * S, D1), (20.0 * S, 2 * D1)],       # sutured direct 0.1 -> 0.2 mm
                  bite=mc.BITE * S, gather=mc.GATHER * S)

# name -> (sections, mesh scaled?, solver settings)
#   dt: "co" = Courant limit only, "visc" = viscous limit as in make_cases.py
CASES = {
    "tube_absmesh":   (TUBE, False, dict(dt="co", outer=1)),
    "tube_visc":      (TUBE, True,  dict(dt="visc", outer=1)),
    "tube_piso_co":   (TUBE, True,  dict(dt="co", outer=1)),
    "tube_pimple_co": (TUBE, True,  dict(dt="co", outer=3)),
    "sut_visc":       (SUTURED, True, dict(dt="visc", outer=2, end=0.005)),   # timing only
    "sut_co":         (SUTURED, True, dict(dt="co", outer=2)),
    "sut_co_fine":    (SUTURED, True, dict(dt="co", outer=2, maxco=0.25)),   # time-step check
    "sut_co_outer3":  (SUTURED, True, dict(dt="co", outer=3)),
    "sut_steady":     (SUTURED, True, dict(steady=True)),                     # quasi-steady fallback
}

# Round 2: with only the Courant limit the tube oscillates (spurious velocities 50x the
# physical ones). Short runs (to 30 ms) that try the usual remedies one at a time.
# Each entry: extra (file, old, new) replacements on top of tube_piso_co.
CONSISTENT = ("fvSolution", "    nNonOrthogonalCorrectors", "    consistent               yes;\n    nNonOrthogonalCorrectors")
REMEDIES = {
    "consistent": [CONSISTENT],
    "euler":      [("fvSchemes", "ddtSchemes           { default backward; }", "ddtSchemes           { default Euler; }")],
    "nomompred":  [("fvSolution", "    nNonOrthogonalCorrectors", "    momentumPredictor        no;\n    nNonOrthogonalCorrectors")],
    "ncorr4":     [("fvSolution", "nCorrectors              2;", "nCorrectors              4;")],
    "euler_consistent": [("fvSchemes", "ddtSchemes           { default backward; }", "ddtSchemes           { default Euler; }"),
                         CONSISTENT],
    "converged":  [("fvSolution", "nOuterCorrectors         1;", "nOuterCorrectors         30;"),
                   ("fvSolution", "    nNonOrthogonalCorrectors",
                    "    outerCorrectorResidualControl { p { tolerance 1e-6; relTol 0; } U { tolerance 1e-8; relTol 0; } }\n"
                    "    nNonOrthogonalCorrectors"),
                   ("fvSolution", "PIMPLE", "relaxationFactors { fields { p 0.3; pFinal 1; } equations { U 0.7; UFinal 1; } }\n\nPIMPLE")],
}
for k, reps in REMEDIES.items():
    CASES[f"tube_r_{k}"] = (TUBE, True, dict(dt="co", outer=1, end=0.03, reps=reps))

# Round 3: momentumPredictor off was the cheapest stable remedy. Full checks with it.
NOMP = REMEDIES["nomompred"]
CASES.update({
    "tube_nomp":         (TUBE, True, dict(dt="co", outer=1, reps=NOMP)),
    "sut_nomp":          (SUTURED, True, dict(dt="co", outer=2, reps=NOMP)),
    "sut_nomp_fine":     (SUTURED, True, dict(dt="co", outer=2, maxco=0.25, reps=NOMP)),   # time-step check
    "tube_nomp_fine":    (TUBE, True, dict(dt="co", outer=1, maxco=0.25, reps=NOMP)),
})
# 1 mm regression: an existing case with momentumPredictor off must give the same flow
# name -> (source case, momentumPredictor off?, maxCo)
REGRESSION = {"reg_step1_direct_D2-2.0mm_nomp": ("step1_direct_D2-2.0mm", True, 1.0),
              "reg_step5_real_D2-2.0mm_nomp": ("step5_real_D2-2.0mm", True, 1.0),
              # time-step reference at 1 mm: which of the two is closer to the converged answer?
              "reg_step1_direct_D2-2.0mm_co025": ("step1_direct_D2-2.0mm", False, 0.25),
              "reg_step1_direct_D2-2.0mm_nomp_co025": ("step1_direct_D2-2.0mm", True, 0.25)}


def write_regression(name, src, nomp=True, maxco=1.0):
    case = OUT / name
    if case.exists():
        shutil.rmtree(case)
    shutil.copytree(mc.EXP / src, case)
    for fname, old, new in (NOMP if nomp else []):
        sub(case / "system" / fname, old, new)
    cd = case / "system" / "controlDict"
    sub(cd, "maxCo           1.0;", f"maxCo           {maxco};")
    txt, n = re.subn(r"maxDeltaT\s+[^;]+;.*", "maxDeltaT       1e-03;   // viscous limit removed", cd.read_text())
    if n != 1:
        raise SystemExit(f"{cd}: expected one maxDeltaT entry, found {n}")
    cd.write_text(txt)
    print(f"{name}: copy of {src}, momentumPredictor {'off' if nomp else 'on'}, maxCo {maxco}, no viscous limit")


def set_mesh(scaled):
    for k, v in MESH_1MM.items():
        setattr(mc, k, v * S if scaled else v)


def sub(path, old, new):
    txt = path.read_text()
    if old not in txt:
        raise SystemExit(f"{path}: '{old}' not found")
    path.write_text(txt.replace(old, new))


def write_case(name, sections, scaled, opt):
    case = OUT / name
    if case.exists():
        shutil.rmtree(case)
    shutil.copytree(mc.TEMPLATE, case)
    set_mesh(scaled)
    smooth = any(s[0] == "taper" for s in sections)
    bmd = mc.block_mesh_dict_smooth(sections) if smooth else mc.block_mesh_dict(sections)
    (case / "system" / "blockMeshDict").write_text(bmd)

    # inlet: 0.1 mm radius, Study 5 base-case mean flow and pulse amplitude
    u = case / "0" / "U"
    sub(u, "const scalar R0 = 0.0005;         // donor radius [m] (D1 = 1 mm)",
        f"const scalar R0 = {D1 / 2 * 1e-3:g};         // donor radius [m] (D1 = {D1} mm)")
    sub(u, "const scalar Qmean = 2.404e-8;    // mean flow [m3/s] = 0.024 mL/s",
        f"const scalar Qmean = {QMEAN:.5g};    // mean flow [m3/s] = 0.024*D^{N_EXP} mL/s")
    peak_fix = "            q = 3.93;   // steady run at peak flow\n" if opt.get("steady") else ""
    sub(u, "            const scalar Umean = Qmean*q/shapeMean/(M_PI*R0*R0);",
        peak_fix +
        f"            const scalar amp = {AMP:.5f};  // pulse amplitude s(D) = 1.3*sqrt(D)/4.66\n"
        "            const scalar Umean = Qmean*(1.0 + amp*(q/shapeMean - 1.0))/(M_PI*R0*R0);")

    # control: short run, ascii fields, per-step wall shear and inlet flow
    cd = case / "system" / "controlDict"
    sub(cd, "endTime         2.571;", f"endTime         {opt.get('end', END)};")
    sub(cd, "writeInterval   0.0244857;     // T/35 -> one write lands near peak systole",
        f"writeInterval   {T_PEAK / 10:.7g};     // T_peak/10 -> a write at peak flow")
    sub(cd, "writeFormat     binary;", "writeFormat     ascii;")
    sub(cd, "writeCompression on;", "writeCompression off;")
    sub(cd, "maxCo           1.0;", f"maxCo           {opt.get('maxco', 1.0)};")
    sub(cd, "    pInlet\n", """    wssWall
    {
        type            surfaceFieldValue;
        libs            (fieldFunctionObjects);
        regionType      patch;
        name            wall;
        operation       areaAverage;
        fields          (wallShearStress);
        writeFields     false;
        writeControl    timeStep;
        log             false;
    }
    flowIn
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
    pInlet
""")
    fs = case / "system" / "fvSolution"
    fsch = case / "system" / "fvSchemes"
    sutured = any(isinstance(s[2], str) and s[2].startswith("suture") for s in sections if s[0] == "taper")

    if opt.get("steady"):
        sub(cd, "application     pimpleFoam;", "application     simpleFoam;")
        sub(cd, f"endTime         {END};", "endTime         5000;")
        sub(cd, "deltaT          1e-05;", "deltaT          1;")
        sub(cd, "adjustTimeStep  yes;", "adjustTimeStep  no;")
        sub(cd, f"writeInterval   {T_PEAK / 10:.7g};     // T_peak/10 -> a write at peak flow",
            "writeInterval   5000;")
        sub(cd, "writeControl    adjustableRunTime;", "writeControl    timeStep;")
        sub(fsch, "ddtSchemes           { default backward; }", "ddtSchemes           { default steadyState; }")
        sub(fsch, "div(phi,U)      Gauss linearUpwind grad(U);", "div(phi,U)      bounded Gauss linearUpwind grad(U);")
        fs.write_text("""FoamFile
{
    version 2.0;
    format  ascii;
    class   dictionary;
    object  fvSolution;
}
// Steady SIMPLEC run at peak flow: quasi-steady check (Womersley 0.075).
solvers
{
    p { solver GAMG; smoother DIC; nCellsInCoarsestLevel 50; tolerance 1e-12; relTol 0.01; }
    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-14; relTol 0.1; }
}
SIMPLE
{
    consistent               yes;
    nNonOrthogonalCorrectors 2;
    residualControl { p 1e-7; U 1e-9; }
}
relaxationFactors { equations { U 0.9; ".*" 0.9; } }
""")
    else:
        sub(fs, "nOuterCorrectors         1;", f"nOuterCorrectors         {opt['outer']};")
        if sutured:
            sub(fs, "nNonOrthogonalCorrectors 0;", "nNonOrthogonalCorrectors 2;")
        if opt["dt"] == "visc":
            if smooth:
                pcs = mc.pieces(sections)
                nr = round(max(p[2] for p in pcs) / 2 / mc.DR)
                r_min = min(min(mc.taper_radius(0, l, d0 / 2, d1 / 2, sh, l * k / 400) for k in range(401))
                            if sh.startswith("suture") else min(d0, d1) / 2 for l, d0, d1, sh in pcs)
                dr = r_min / nr * 1e-3
            else:
                dr = mc.DR * 1e-3
            dt = min(1e-3, mc.MAX_VISC_NUMBER * dr ** 2 / mc.NU)
            sub(cd, "maxDeltaT       1e-03;", f"maxDeltaT       {dt:.3g};   // nu*dt/dr_min^2 <= {mc.MAX_VISC_NUMBER}")
    for fname, old, new in opt.get("reps", []):
        sub(case / "system" / fname, old, new)
    if sutured:   # same remedy for the skewed suture cells as in make_cases.py
        sub(fsch, "default Gauss linear corrected;", "default Gauss linear limited corrected 0.33;")
        sub(fsch, "{ default corrected; }", "{ default limited corrected 0.33; }")
    print(f"{name}: {'scaled' if scaled else 'absolute'} mesh, {opt}")


def regression_check():
    """With the scale left at 1 mm, the generator must give the existing blockMeshDict."""
    set_mesh(False)
    ok = True
    for name in ("step1_direct_D2-2.0mm", "step5_real_D2-2.0mm"):
        secs = mc.CASES[name]
        smooth = any(s[0] == "taper" for s in secs)
        new = mc.block_mesh_dict_smooth(secs) if smooth else mc.block_mesh_dict(secs)
        old = (mc.EXP / name / "system" / "blockMeshDict").read_text()
        ok &= new == old
        print(f"regression {name}: {'identical' if new == old else 'DIFFERENT'}")
    return ok


def main():
    if not regression_check():
        raise SystemExit("mesh generator no longer reproduces the 1 mm cases")
    OUT.mkdir(exist_ok=True)
    for name, (sections, scaled, opt) in CASES.items():
        write_case(name, sections, scaled, opt)
    for name, args in REGRESSION.items():
        write_regression(name, *args)
    print(f"Qmean = {QMEAN:.4g} m3/s ({QMEAN * 6e10:.2f} uL/min), pulse factor s = {AMP:.4f}")


if __name__ == "__main__":
    main()
