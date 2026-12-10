#!/usr/bin/env python3
"""Study 5 case generator: graft rules for 0.1 to 0.9 mm donor vessels.

Every geometry is built in units of the donor diameter (D1 = 1) with the mesh code of
scripts/make_cases.py, and `scale <D1 in mm>` in blockMeshDict makes it exactly similar
at any size (plan section 7, Phase 0b step 1). What depends on D1 is set here:

- inlet: donor radius, mean flow and pulse amplitude s,  Q(t) = Qmean*(1 + s*(f(t) - 1));
  the discrete inlet profile is scaled so that it carries exactly the target flow
- viscous time-step limit  maxDeltaT <= 3.5*(dmin*D1)^2/nu, dmin = smallest cell edge
- solver setting by mesh type: non-sutured = Studies 1 to 4 setting with the viscous limit,
  sutured = momentum predictor off with maxDeltaT = T/4000
- solver tolerances scaled with the pressure and velocity scale of the case

The waveform is shifted by T0 = 7.1 ms so that peak flow lands exactly on a write time
(T/40). Wall data are sampled to small ASCII files at every write (postProcessing/wallSample);
only the last few full fields are kept.

Usage:  python3 study5/make_study5.py [group ...]     (writes study5/cases/<case>/)
        python3 study5/make_study5.py --list
"""
import json
import math
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
import make_cases as mc  # noqa: E402

OUT = HERE / "cases"
T = 0.857
RHO, MU = 1060.0, 0.0035
SHAPE_PEAK = 3.93 / 0.8268          # peak/mean of the carotid shape f(t): 4.753
S_PERF, S_HIGH = 0.434, 1.0         # pulse amplitude: perforator (peak/mean 2.63), high pulsatility
T_PEAK = 0.1571                     # peak flow in the waveform table [s]
N_WRITE = 40                        # writes per heartbeat
T0 = T_PEAK - 7 * T / N_WRITE       # waveform shift: peak flow at write 7 of every heartbeat
N_EXP = 2.76                        # Qmean = 0.024*D^n mL/s (plan section 5)
BITE_FLOOR_MM = 0.125               # absolute suture bite: 2 to 3 diameters of a 50 um needle
U_PEAK_1MM = 2.404e-8 * SHAPE_PEAK / (math.pi * 0.0005 ** 2)   # Studies 1 to 4 peak mean velocity


def peak_over_mean(s):
    return 1 + s * (SHAPE_PEAK - 1)


def q_from_re(re_peak, d1, s, mu=MU):
    """Mean flow [m3/s] that gives Re_peak in a donor of d1 mm."""
    return re_peak * math.pi * mu * d1 * 1e-3 / (4 * RHO * peak_over_mean(s))


def q_from_d(d1, n=N_EXP):
    """Mean flow [m3/s] of the scaling law Qmean = 0.024*D^n mL/s."""
    return 0.024e-6 * d1 ** n


def re_peak(q, d1, s, mu=MU):
    return 4 * RHO * q * peak_over_mean(s) / (math.pi * mu * d1 * 1e-3)


# ---------------------------------------------------------------- geometry (units of D1)
def step(d2, l2=20.0):
    return [(mc.L_IN, 1.0), (l2, d2)]


def graft(d3, length, d2, l2=20.0):
    return [(mc.L_IN, 1.0), (length, d3), (l2, d2)]


def bite_units(d1):
    """Half-width of the narrowed suture zone in units of D1: scaled, with an absolute floor."""
    return max(mc.BITE, BITE_FLOOR_MM / d1)


def real5(sections, bite, kd=mc.DILATION, waist=mc.WAIST, gather=mc.GATHER):
    """mc.real with room for a long bite: the dilated zone (ld) and the gathered zone (lg)
    are at least 1.1 bites long, so the cosine waist is not cut off at the piece ends."""
    out = [list(sections[0])]
    for sec in sections[1:]:
        ld = max(out[-1][1], round(1.1 * bite, 2)) if bite > mc.BITE else out[-1][1]
        dr = sec[1] / 2 - min(out[-1][1] / 2 * kd, sec[1] / 2)
        lg = round(max(gather, math.pi / 2 * dr, 1.1 * bite if bite > mc.BITE else 0), 2)
        out[-1][0] = round(out[-1][0] - ld, 3)
        out.append(["taper", round(ld + lg, 3), f"suture:{kd}:{waist}:{ld}:{lg}:{bite:.4g}"])
        out.append([round(sec[0] - lg, 3), sec[1]])
    if any(s[0] != "taper" and s[0] <= 0.1 for s in out):
        raise SystemExit(f"sutured sections do not fit: {out}")
    return [tuple(s) for s in out]


def sewable_min(d3, d2, bite):
    """Shortest sutured graft [D1] with 0.2 D1 of free vein between the two suture zones."""
    s = real5(graft(d3, 50.0, d2), bite)
    return round(50.0 - s[2][0] + 0.2, 2)


def is_smooth(sections):
    return any(s[0] == "taper" for s in sections)


def is_sutured(sections):
    return any(s[0] == "taper" and str(s[2]).startswith("suture") for s in sections)


# ---------------------------------------------------------------- mesh
def cell_sizes(length, n, g):
    """(first, last) cell size of n cells over length with total expansion ratio g."""
    if n == 1 or abs(g - 1) < 1e-9:
        return length / n, length / n
    r = g ** (1 / (n - 1))
    first = length * (r - 1) / (r ** n - 1)
    return first, first * g


def graded(length, first, last):
    """Cells and expansion ratio for sizes first -> last (either direction)."""
    if first <= last:
        return mc.graded_cells(length, first, last)
    n, g = mc.graded_cells(length, last, first)
    return n, 1 / g


def axial_segments_refined(sections, nref):
    """mc.axial_segments with axial cells of h/nref behind every sudden step (h = step
    height): 2h uniform, then graded back to DX_FINE; graded down to h/nref before the step."""
    segs, x = [], 0.0
    for i, (length, d) in enumerate(sections):
        r, last = d / 2, i == len(sections) - 1
        h_in = (d - sections[i - 1][1]) / 2 if i > 0 else 0.0
        h_out = (sections[i + 1][1] - d) / 2 if not last else 0.0
        dx_in = h_in / nref if h_in > 1e-9 else None
        dx_out = h_out / nref if h_out > 1e-9 else None
        parts = []                                    # (length, first dx, last dx)
        la = 2 * h_in if dx_in else 0.0
        lb = (mc.DX_FINE - dx_in) / 0.15 + dx_in if dx_in and dx_in < mc.DX_FINE else 0.0
        lc = (mc.DX_FINE - dx_out) / 0.15 + dx_out if dx_out and dx_out < mc.DX_FINE else 0.0
        fine_end = mc.FINE_AFTER_STEP if last and length > mc.FINE_AFTER_STEP else length
        if la + lb + lc > fine_end - mc.DX_FINE:      # short section: uniform at the smallest size
            dx = min(v for v in (dx_in, dx_out, mc.DX_FINE) if v)
            parts.append((fine_end, dx, dx))
        else:
            if la:
                parts.append((la, dx_in, dx_in))
            if lb:
                parts.append((lb, dx_in, mc.DX_FINE))
            parts.append((fine_end - la - lb - lc, mc.DX_FINE, mc.DX_FINE))
            if lc:
                parts.append((lc, mc.DX_FINE, dx_out))
        if fine_end < length:
            parts.append((length - fine_end, mc.DX_FINE, mc.DX_COARSE))
        for ln, a, b in parts:
            if abs(a - b) < 1e-12:
                n, g = max(1, round(ln / a)), 1.0
            else:
                n, g = graded(ln, a, b)
            segs.append((x, x + ln, r, n, g))
            x += ln
    return segs


def build_mesh(sections, nref, fine=1):
    """blockMeshDict text and the smallest radial and axial cell edge [D1].
    fine = 2 halves every cell (mesh convergence)."""
    saved = {k: getattr(mc, k) for k in ("DR", "DX_FINE", "DX_COARSE", "DX_SUTURE", "axial_segments")}
    for k in ("DR", "DX_FINE", "DX_COARSE", "DX_SUTURE"):
        setattr(mc, k, saved[k] / fine)
    try:
        if is_smooth(sections):
            txt = mc.block_mesh_dict_smooth(sections)
            pcs = mc.pieces(sections)
            nr = round(max(p[2] for p in pcs) / 2 / mc.DR)
            r_min = min(min(mc.taper_radius(0, l, d0 / 2, d1 / 2, sh, l * k / 400) for k in range(401))
                        if sh.startswith("suture") else min(d0, d1) / 2 for l, d0, d1, sh in pcs)
            dr = r_min / nr
            dx = mc.DX_SUTURE if is_sutured(sections) else mc.DX_FINE
        else:
            if nref:
                mc.axial_segments = lambda s: axial_segments_refined(s, nref * fine)
            segs = mc.axial_segments(sections)
            txt = mc.block_mesh_dict(sections)
            radii = sorted({s[2] for s in segs})
            dr = min((rb - ra) / max(1, round((rb - ra) / mc.DR)) for ra, rb in zip([0.0] + radii[:-1], radii))
            dx = min(min(cell_sizes(x1 - x0, n, g)) for x0, x1, _, n, g in segs)
    finally:
        for k, v in saved.items():
            setattr(mc, k, v)
    return txt, dr, dx


# ---------------------------------------------------------------- case writer
def sub(path, old, new, count=1):
    txt = path.read_text()
    if txt.count(old) != count:
        raise SystemExit(f"{path}: expected {count} x '{old}', found {txt.count(old)}")
    path.write_text(txt.replace(old, new))


SAMPLERS = """    flowIn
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
    wallSample
    {
        type            surfaces;
        libs            (sampling);
        writeControl    writeTime;
        surfaceFormat   raw;
        fields          (wallShearStress wallShearStressMean magWSSMean p);
        interpolationScheme cell;
        surfaces
        {
            wall { type patch; patches (wall); interpolate false; }
        }
    }
    pInlet
"""

STEADY_SOLUTION = """FoamFile
{
    version 2.0;
    format  ascii;
    class   dictionary;
    object  fvSolution;
}
// Steady SIMPLEC run at a fixed flow (benchmark and quasi-steady references).
// The run stops after a fixed number of iterations; the analysis checks the final residuals.
solvers
{
    p { solver GAMG; smoother DIC; nCellsInCoarsestLevel 50; tolerance 1e-11; relTol 0.01; }
    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }
}
SIMPLE
{
    consistent               yes;
    nNonOrthogonalCorrectors NONORTH;
    residualControl { p 1e-8; U 1e-9; }
}
relaxationFactors { equations { U 0.9; ".*" 0.9; } }
"""


def write_case(name, d1, sections, q, s=S_PERF, mu=MU, nref=0, fine=1, solver=None,
               beats=3, end=None, steady=None, maxco=1.0, dt_div=1.0, visc="dmin",
               ncorr=None, nomp=None, tmax_div=None, wss_steps=False, note=""):
    """One OpenFOAM case in study5/cases/<name>.

    d1 [mm], sections in units of D1, q = mean flow [m3/s], s = pulse amplitude.
    solver: "std" (Studies 1 to 4 setting + viscous limit) or "nomp" (momentum predictor
            off, maxDeltaT T/4000); default by mesh type.
    visc:   "dmin" (smallest cell edge), "dr" (radial edge only) or "off".
    steady: fraction of the peak flow for a simpleFoam run (1.0 = peak), else transient.
    dt_div: divides maxCo and maxDeltaT (time-step convergence); tmax_div: maxDeltaT = T/tmax_div.
    """
    case = OUT / name
    if case.exists():
        shutil.rmtree(case)
    shutil.copytree(mc.TEMPLATE, case)
    sutured = is_sutured(sections)
    solver = solver or ("nomp" if sutured else "std")
    nomp = (solver == "nomp") if nomp is None else nomp
    nu = mu / RHO if mu != MU else mc.NU
    txt, dr, dx = build_mesh(sections, nref, fine)
    sub_txt = txt.replace("scale 1;", f"scale {d1:g};   // geometry in units of D1; D1 = {d1:g} mm")
    if sub_txt == txt:
        raise SystemExit("blockMeshDict: 'scale 1;' not found")
    (case / "system" / "blockMeshDict").write_text(sub_txt)

    # inlet
    pm = peak_over_mean(s)
    r0 = d1 / 2 * 1e-3
    u_peak = q * (steady if steady else pm) / (math.pi * r0 ** 2)
    u = case / "0" / "U"
    sub(u, "const scalar R0 = 0.0005;         // donor radius [m] (D1 = 1 mm)",
        f"const scalar R0 = {r0:g};         // donor radius [m] (D1 = {d1:g} mm)")
    sub(u, "const scalar Qmean = 2.404e-8;    // mean flow [m3/s] = 0.024 mL/s",
        f"const scalar Qmean = {q:.6g};    // mean flow [m3/s] = {q * 6e10:.4g} uL/min")
    sub(u, "const scalar tm = fmod(this->db().time().value(), T);",
        f"const scalar tm = fmod(this->db().time().value() + {T0:.6f}, T);   // peak flow on a write time")
    if steady:
        flow = f"            const scalar Umean = Qmean*{steady * pm:.6g}/(M_PI*R0*R0);   // steady: {steady:g} x peak flow\n"
    else:
        flow = (f"            const scalar amp = {s:g};   // pulse amplitude s: Q = Qmean*(1 + s*(f - 1))\n"
                "            const scalar Umean = Qmean*(1.0 + amp*(q/shapeMean - 1.0))/(M_PI*R0*R0);\n")
    sub(u, "            const scalar Umean = Qmean*q/shapeMean/(M_PI*R0*R0);\n", flow)
    sub(u, "                Up[i] = vector(max(2.0*Umean*(1.0 - r2/sqr(R0)), 0.0), 0, 0);\n            }\n",
        "                Up[i] = vector(max(2.0*Umean*(1.0 - r2/sqr(R0)), 0.0), 0, 0);\n            }\n"
        "            // the discrete profile must carry exactly the target flow\n"
        "            const scalarField& magSf = patch().magSf();\n"
        "            scalar qd = 0, area = 0;\n"
        "            forAll(Cf, i) { qd += Up[i].x()*magSf[i]; area += magSf[i]; }\n"
        "            if (qd > VSMALL) { Up *= Umean*area/qd; }\n")
    if mu != MU:
        sub(case / "constant" / "transportProperties", "nu             3.3e-06;", f"nu             {nu:.6g};")

    # time step
    dmin = {"dmin": min(dr, dx), "dr": dr, "off": None}[visc]
    dt_visc = mc.MAX_VISC_NUMBER * (dmin * d1 * 1e-3) ** 2 / nu if dmin else 1.0
    if solver == "nomp":
        dt_max = T / (tmax_div or 4000)
        why = f"T/{tmax_div or 4000:g}"
    else:
        dt_max = min(1e-3, dt_visc) if not tmax_div else T / tmax_div
        why = f"min(1 ms, nu*dt/d^2 <= {mc.MAX_VISC_NUMBER}, d = {dmin} D1)" if not tmax_div else f"T/{tmax_div:g}"
    dt_max /= dt_div
    end_t = end if end else beats * T
    steps = end_t / dt_max

    cd = case / "system" / "controlDict"
    fs, fsch = case / "system" / "fvSolution", case / "system" / "fvSchemes"
    sub(cd, "endTime         2.571;", f"endTime         {end_t:.7g};")
    sub(cd, "maxCo           1.0;", f"maxCo           {maxco / dt_div:g};")
    sub(cd, "maxDeltaT       1e-03;", f"maxDeltaT       {dt_max:.4g};   // {why}")
    sub(cd, "deltaT          1e-05;", f"deltaT          {min(1e-5, dt_max / 10):.3g};")
    sub(cd, "writeInterval   0.0244857;     // T/35 -> one write lands near peak systole",
        f"writeInterval   {T / N_WRITE:.9g};     // T/{N_WRITE}: write 7 of every heartbeat is peak flow")
    sub(cd, "purgeWrite      0;", "purgeWrite      4;")
    sub(cd, "timePrecision   6;", "timePrecision   8;")
    sub(cd, "        timeStart       0.857;", f"        timeStart       {max(beats - 2, 1) * T:.7g};")
    sub(cd, "    pInlet\n", SAMPLERS)
    every = 1 if wss_steps else max(1, round(steps / 20000))
    extra = ""
    if wss_steps:      # area-averaged wall shear at every step (straight-tube checks)
        extra = """    wssWall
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
"""
        sub(cd, "    flowIn\n", extra + "    flowIn\n")
    txt = cd.read_text()
    n = txt.count("        writeControl    timeStep;\n")
    cd.write_text(txt.replace("        writeControl    timeStep;\n",
                              f"        writeControl    timeStep;\n        writeInterval   {every};\n"))
    if n != (3 if wss_steps else 2):
        raise SystemExit(f"{cd}: {n} per-step samplers, expected {3 if wss_steps else 2}")

    # tolerances follow the pressure and velocity scale (Phase 0b step 9)
    p_scale = max(u_peak ** 2, nu * u_peak / (d1 * 1e-3))
    p_tol = 1e-6 * min(1.0, p_scale / U_PEAK_1MM ** 2)
    u_tol = 1e-7 * min(1.0, u_peak / U_PEAK_1MM)

    if steady:
        sub(cd, "application     pimpleFoam;", "application     simpleFoam;")
        sub(cd, f"endTime         {end_t:.7g};", "endTime         3000;")   # fixed count: residuals reach 1e-11 well before
        sub(cd, f"deltaT          {min(1e-5, dt_max / 10):.3g};", "deltaT          1;")
        sub(cd, "adjustTimeStep  yes;", "adjustTimeStep  no;")
        sub(cd, f"writeInterval   {T / N_WRITE:.9g};     // T/{N_WRITE}: write 7 of every heartbeat is peak flow",
            "writeInterval   3000;")
        sub(cd, "writeControl    adjustableRunTime;", "writeControl    timeStep;")
        sub(fsch, "ddtSchemes           { default backward; }", "ddtSchemes           { default steadyState; }")
        sub(fsch, "div(phi,U)      Gauss linearUpwind grad(U);", "div(phi,U)      bounded Gauss linearUpwind grad(U);")
        fs.write_text(STEADY_SOLUTION.replace("NONORTH", "2" if sutured else "0"))
    else:
        sub(fs, "tolerance 1e-06; relTol 0.05;", f"tolerance {p_tol:.3g}; relTol 0.05;")
        sub(fs, "tolerance 1e-07; relTol 0;", f"tolerance {u_tol:.3g}; relTol 0;")
        pcs = mc.pieces(sections) if is_smooth(sections) else []
        steep = max([math.degrees(math.atan(abs(p[2] - p[1]) / 2 / p[0])) for p in pcs] or [0])
        if steep > mc.STEEP_TAPER_DEG or sutured:
            sub(fs, "nOuterCorrectors         1;", "nOuterCorrectors         2;")
            sub(fs, "nNonOrthogonalCorrectors 0;", f"nNonOrthogonalCorrectors {2 if sutured else 1};")
        if nomp:
            sub(fs, "    nNonOrthogonalCorrectors", "    momentumPredictor        no;\n    nNonOrthogonalCorrectors")
        if ncorr:
            sub(fs, "nCorrectors              2;", f"nCorrectors              {ncorr};")
    if sutured:        # skewed suture cells: same remedy as in make_cases.py
        sub(fsch, "default Gauss linear corrected;", "default Gauss linear limited corrected 0.33;")
        sub(fsch, "{ default corrected; }", "{ default limited corrected 0.33; }")

    meta = dict(name=name, d1=d1, sections=[list(s_) for s_ in sections], q=q, s=s, mu=mu, nu=nu,
                re_peak=re_peak(q, d1, s, mu) if not steady else 4 * RHO * q * pm * steady / (math.pi * mu * d1 * 1e-3),
                re_mean=4 * RHO * q / (math.pi * mu * d1 * 1e-3),
                alpha=d1 / 2 * 1e-3 * math.sqrt(2 * math.pi / T / nu),
                solver="steady" if steady else solver, nomp=bool(nomp) and not steady, steady=steady,
                nref=nref, fine=fine, dr=dr, dx=dx, dt_max=dt_max, visc_number=nu * dt_max / (min(dr, dx) * d1 * 1e-3) ** 2,
                beats=beats, end=end_t, est_steps=None if steady else round(steps), note=note)
    (case / "case.json").write_text(json.dumps(meta, indent=1) + "\n")
    return meta


# ---------------------------------------------------------------- case groups
GROUPS = {}


def group(fn):
    GROUPS[fn.__name__] = fn
    return fn


def low_re(re):
    """Axial refinement behind sudden steps for Re_peak <= 3 (h/20)."""
    return 20 if re <= 3.01 else 0


@group
def smoke():
    """Pipeline test: the 1 mm sudden step at Re_peak 24 (perforator pulse), one heartbeat."""
    return [dict(name="smoke_step2_re24", d1=1.0, sections=step(2.0), q=q_from_re(24.4, 1.0, S_PERF), beats=1)]


@group
def q2():
    """Phase 0b step 2: non-sutured setting at 0.1 mm, short stability runs (30 ms)."""
    q = q_from_d(0.1)
    return [
        dict(name="q2_step01_ref_dmin", d1=0.1, sections=step(2.0), q=q, nref=20, visc="dmin", end=0.03),
        dict(name="q2_step01_ref_dr", d1=0.1, sections=step(2.0), q=q, nref=20, visc="dr", end=0.03),
        dict(name="q2_step141_ref_dr", d1=0.1, sections=step(1.41), q=q, nref=20, visc="dr", end=0.03),
        dict(name="q2_step01_std", d1=0.1, sections=step(2.0), q=q, visc="dr", end=0.03),
        dict(name="q2_taper01", d1=0.1, sections=mc.smooth(step(2.0)), q=q, end=0.03),
    ]


@group
def q7():
    """Phase 0b step 7: steady sudden expansions against Oliveira 1998 Table 3."""
    out = []
    for ratio in (2.0, 1.5):
        for re in (0.5, 1, 2, 5):
            for nref in (10, 20):
                out.append(dict(name=f"q7_exp{ratio:g}_re{re:g}_h{nref}", d1=1.0, sections=step(ratio),
                                q=q_from_re(re, 1.0, 0.0), s=0.0, steady=1.0, nref=nref))
    return out


CAROTID_Q = 2.404e-8        # Studies 1 to 4 mean flow at 1 mm [m3/s] (Re_peak 44 with s = 1)
RE_A = (0.42, 1, 3, 7.2, 13, 24.4, 44)


def lmin_guess(re, d3=1.41):
    """Provisional L_min with a floor [D1] (fit of the Study 1 table: 2 x recovery)."""
    return round(0.30 * d3 + 0.25 * re * (d3 - 1) / 2, 2)


def wave_fraction(write, s):
    """Flow at write `write` of a heartbeat as a fraction of the peak flow."""
    import numpy as np
    sys.path.insert(0, str(ROOT / "scripts"))
    tt = [0.0000, 0.0175, 0.0349, 0.0524, 0.0698, 0.0873, 0.1047, 0.1222, 0.1396, 0.1571, 0.1745, 0.1920, 0.2094, 0.2269]
    qq = [0.4000, 0.4150, 0.4350, 0.4600, 0.5200, 0.6500, 1.2500, 2.1500, 3.7500, 3.9300, 3.5000, 2.8000, 2.0000, 1.4000]
    f = float(np.interp(write * T / N_WRITE + T0, tt, qq)) / 0.8268
    return (1 + s * (f - 1)) / peak_over_mean(s)


@group
def q3():
    """Phase 0b step 3: time step at 1 mm (Study 1 step with the carotid pulse, and a sharp graft at Re 1)."""
    st, q1 = step(2.0), q_from_re(1, 1.0, S_PERF)
    g = graft(1.41, 3.0, 2.0)
    return [
        dict(name="q3_step_on_co1", d1=1.0, sections=st, q=CAROTID_Q, s=S_HIGH),
        dict(name="q3_step_on_co025", d1=1.0, sections=st, q=CAROTID_Q, s=S_HIGH, dt_div=4),
        dict(name="q3_step_on_co00625", d1=1.0, sections=st, q=CAROTID_Q, s=S_HIGH, dt_div=16),
        dict(name="q3_step_nomp", d1=1.0, sections=st, q=CAROTID_Q, s=S_HIGH, solver="nomp"),
        dict(name="q3_step_nomp_nc4", d1=1.0, sections=st, q=CAROTID_Q, s=S_HIGH, solver="nomp", ncorr=4),
        dict(name="q3_graft_re1_on", d1=1.0, sections=g, q=q1, nref=20),
        dict(name="q3_graft_re1_on_fine", d1=1.0, sections=g, q=q1, nref=20, dt_div=4),
        dict(name="q3_graft_re1_nomp", d1=1.0, sections=g, q=q1, nref=20, solver="nomp"),
        dict(name="q3_graft_re1_nomp_nc4", d1=1.0, sections=g, q=q1, nref=20, solver="nomp", ncorr=4),
    ]


@group
def q4():
    """Phase 0b step 4: sutured setting at 1 mm (three time-step levels) and 0.1 mm (two), steady references."""
    s1 = real5(step(2.0), mc.BITE)
    s01 = real5(step(2.0), bite_units(0.1))
    q01 = q_from_d(0.1)
    out = []
    for div in (4000, 8000, 16000):
        for nc in (None, 4):
            out.append(dict(name=f"q4_sut1_t{div}" + ("_nc4" if nc else ""), d1=1.0, sections=s1, q=CAROTID_Q,
                            s=S_HIGH, tmax_div=div, ncorr=nc))
    for div in (4000, 16000):
        for nc in (None, 4):
            out.append(dict(name=f"q4_sut01_t{div}" + ("_nc4" if nc else ""), d1=0.1, sections=s01, q=q01,
                            tmax_div=div, ncorr=nc, beats=2))
    for w in (5, 6, 7, 9):       # upstroke, upstroke, peak, downstroke
        out.append(dict(name=f"q4_sut01_steady_w{w}", d1=0.1, sections=s01, q=q01, steady=wave_fraction(w, S_PERF)))
    return out


@group
def q5():
    """Phase 0b step 5: straight 0.1 mm tube over whole heartbeats, both pulses, wall shear at every step."""
    tube, q = [(mc.L_IN, 1.0), (20.0, 1.0)], q_from_d(0.1)
    return [dict(name="q5_tube01_perf", d1=0.1, sections=tube, q=q, s=S_PERF, wss_steps=True),
            dict(name="q5_tube01_high", d1=0.1, sections=tube, q=q, s=S_HIGH, wss_steps=True)]


@group
def q6():
    """Phase 0b step 6: mesh convergence (cells halved) at Re_peak 0.42, 3 and 24 on the step and the sutured case."""
    out = []
    for re in (0.42, 3, 24.4):
        q = q_from_re(re, 1.0, S_PERF)
        out.append(dict(name=f"q6_step_re{re:g}_fine", d1=1.0, sections=step(2.0), q=q, nref=low_re(re), fine=2))
        out.append(dict(name=f"q6_sut_re{re:g}", d1=1.0, sections=real5(step(2.0), mc.BITE), q=q))
        out.append(dict(name=f"q6_sut_re{re:g}_fine", d1=1.0, sections=real5(step(2.0), mc.BITE), q=q, fine=2,
                        tmax_div=16000))
        out.append(dict(name=f"q6_sut_re{re:g}_fine_dtcoarse", d1=1.0, sections=real5(step(2.0), mc.BITE), q=q, fine=2))
    out.append(dict(name="q6_step_re3_std", d1=1.0, sections=step(2.0), q=q_from_re(3, 1.0, S_PERF)))
    return out


@group
def q8():
    """Phase 0b step 8: the sutured Study 3 cases behind the published conclusions, with the sutured setting."""
    return [dict(name="q8_real_graft_L5", d1=1.0, sections=real5(graft(1.41, 5.0, 2.0), mc.BITE), q=CAROTID_Q, s=S_HIGH),
            dict(name="q8_real_D2-1.5", d1=1.0, sections=real5(step(1.5), mc.BITE), q=CAROTID_Q, s=S_HIGH)]


@group
def a():
    """Phase 1, Series A: controlled Re sweep at D1 = 1 mm, perforator pulse."""
    out = []
    for re in RE_A:
        q, nref, tag = q_from_re(re, 1.0, S_PERF), low_re(re), f"re{re:g}"
        out.append(dict(name=f"a_step141_{tag}", d1=1.0, sections=step(1.41), q=q, nref=nref))
        out.append(dict(name=f"a_step2_{tag}", d1=1.0, sections=step(2.0), q=q, nref=nref))
        if re >= 10:
            p = lmin_guess(re)
            lengths = [round(0.5 * p, 2), p, round(2 * p, 2), max(round(4 * p, 1), 6.0)]
        elif re == 1:
            lengths = [lmin_guess(1), 3.0, 6.0]
        else:
            lengths = [3.0]
        for ln in lengths:
            out.append(dict(name=f"a_graft_{tag}_L{ln:g}", d1=1.0, sections=graft(1.41, ln, 2.0), q=q, nref=nref))
    for re in (1, 13):
        ln = 6.0 if re == 1 else max(round(4 * lmin_guess(re), 1), 6.0)
        for d3 in (1.3, 1.55):
            out.append(dict(name=f"a_d3-{d3:g}_re{re:g}_L{ln:g}", d1=1.0, sections=graft(d3, ln, 2.0),
                            q=q_from_re(re, 1.0, S_PERF), nref=low_re(re)))
    return out


def all_cases(names):
    cases = []
    for g in names:
        if g not in GROUPS:
            raise SystemExit(f"unknown group '{g}'; groups: {', '.join(GROUPS)}")
        cases += GROUPS[g]()
    return cases


def regression_check():
    """With D1 = 1 and no refinement the generator must give the Studies 1 to 4 meshes."""
    ok = True
    for name, secs in (("step1_direct_D2-2.0mm", step(2.0)),
                       ("step5_direct_D2-2.0mm", mc.smooth(step(2.0))),
                       ("step5_real_D2-2.0mm", real5(step(2.0), mc.BITE)),
                       ("step5_real_graft_D2-2.0mm_L5mm", real5(graft(1.41, 5.0, 2.0), mc.BITE))):
        new = build_mesh(secs, 0)[0]
        old = (mc.EXP / name / "system" / "blockMeshDict").read_text()
        print(f"regression {name}: {'identical' if new == old else 'DIFFERENT'}")
        ok &= new == old
    return ok


def main():
    args = sys.argv[1:]
    if args == ["--list"] or not args:
        for g, fn in GROUPS.items():
            print(f"{g}: {fn.__doc__.strip()}  ({len(fn())} cases)")
        return
    if not regression_check():
        raise SystemExit("mesh generator no longer reproduces the 1 mm cases")
    OUT.mkdir(exist_ok=True)
    for c in all_cases(args):
        m = write_case(**c)
        print(f"{m['name']}: D1 {m['d1']} mm, Re_peak {m['re_peak']:.3g}, {m['solver']}, dr {m['dr']:.4g}, dx {m['dx']:.4g}, "
              f"maxDeltaT {m['dt_max']:.3g} s (visc number {m['visc_number']:.3g}), steps >= {m['est_steps']}")


if __name__ == "__main__":
    main()
