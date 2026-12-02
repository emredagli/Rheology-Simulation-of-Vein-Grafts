#!/usr/bin/env python3
"""Study 5, Phase 0: accuracy, stability and run time of the 0.1 mm test cases.

Reads run/study5_phase0/<case>/ (and the original 1 mm runs in run/) and writes
study5/phase0/RESULTS_DATA.md. The 1 mm study metrics need the wall export first:
    /Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch study5/phase0/export_wall_1mm.py
Usage:  python3 study5/phase0/analyze_phase0.py
"""
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RUN = ROOT / "run" / "study5_phase0"
ORIG = ROOT / "run"
RHO, MU = 1060.0, 0.0035
WEDGE = 5.0                      # wedge angle [deg]
T = 0.857                        # heartbeat [s]
T_PEAK = 0.1571                  # peak flow in the waveform table [s]
BEATS3 = 2.571                   # 3 heartbeats [s], the run length of Studies 1 to 4
REF_1MM = RUN / "reg_step1_direct_D2-2.0mm_co025"   # momentum predictor on, Courant 0.25


def numbers(line):
    """All numbers of a function-object line; vectors '(a b c)' become a b c."""
    return [float(v) for v in line.replace("(", " ").replace(")", " ").split() if _is_num(v)]


def _is_num(v):
    try:
        float(v)
        return True
    except ValueError:
        return False


def series(case_dir, name, fname="surfaceFieldValue.dat"):
    """Rows of a function-object file (time first); fails if the file is missing."""
    files = sorted((case_dir / "postProcessing" / name).glob(f"*/{fname}"))
    if len(files) != 1:
        raise SystemExit(f"{case_dir.name}: expected one {name}/*/{fname}, found {len(files)}")
    rows = [numbers(l) for l in files[0].read_text().splitlines() if l.strip() and not l.startswith("#")]
    if len({len(r) for r in rows}) != 1:
        raise SystemExit(f"{files[0]}: rows with different column counts")
    return np.array(rows)


def log_file(case_dir):
    return case_dir / ("log.solver" if (case_dir / "log.solver").exists() else "log.pimpleFoam")


def log_info(case_dir):
    log = log_file(case_dir).read_text()
    ex = re.findall(r"ExecutionTime = ([0-9.e+]+) s", log)
    t_last = re.findall(r"\nTime = ([0-9.e+-]+)", log)
    fatal = "FOAM FATAL" in log or re.search(r"\bnan\b", log, re.IGNORECASE) is not None
    return dict(steps=log.count("\nTime = "), exec=float(ex[-1]) if ex else float("nan"),
                t_end=float(t_last[-1]) if t_last else 0.0, ended="\nEnd" in log, fatal=fatal)


def read_patch(path, patch="wall"):
    """Face values of one boundary patch of an ascii volVectorField (count checked)."""
    txt = path.read_text()
    b = txt[txt.index("boundaryField"):]
    m = re.search(rf"\n\s*{patch}\s*\n\s*{{(.*?)\n\s*}}", b, re.S)
    if m is None:
        raise SystemExit(f"{path}: patch {patch} not found")
    block = m.group(1)
    h = re.search(r"value\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", block)
    if h is None:
        raise SystemExit(f"{path}: patch {patch} has no nonuniform vector list")
    n = int(h.group(1))
    vals = re.findall(r"\(([-+0-9.eE]+) ([-+0-9.eE]+) ([-+0-9.eE]+)\)", block[h.end():])
    if len(vals) != n:
        raise SystemExit(f"{path}: {len(vals)} values, header says {n}")
    return np.array(vals, dtype=float)


def time_dirs(case_dir):
    return [d for d in case_dir.iterdir() if re.fullmatch(r"[0-9.e+-]+", d.name) and d.name != "0"]


def tube(case):
    """Area-averaged wall shear vs the Poiseuille value 4*mu*Q/(pi*R^3), matched by time stamp."""
    w = series(RUN / case, "wssWall")       # time, wss_x, wss_y, wss_z (kinematic)
    q = series(RUN / case, "flowIn")        # time, sum(phi) over the wedge inlet
    common, iw, iq = np.intersect1d(np.round(w[:, 0], 9), np.round(q[:, 0], 9), return_indices=True)
    if len(common) < 0.99 * max(len(w), len(q)):
        raise SystemExit(f"{case}: wall shear and flow time stamps do not match")
    t, wss = common, np.abs(w[iw, 1]) * RHO
    Q = np.abs(q[iq, 1]) * 360.0 / WEDGE
    exact = 4 * MU * Q / (np.pi * (0.05e-3) ** 3)   # nominal radius; the flat wedge wall is 0.1 % closer
    err = (wss - exact) / exact
    m = t > 0.05                                     # skip the start from rest
    i = np.argmin(np.abs(t - T_PEAK))
    return dict(err_peak=err[i], err_max=np.max(np.abs(err[m])), wss_peak=wss[i], exact_peak=exact[i],
                jump=np.max(np.abs(np.diff(wss[m]))) / np.mean(wss[m]),
                at={tt: err[np.argmin(np.abs(t - tt))] for tt in (0.10, 0.13, T_PEAK, 0.21)})


def sutured(case, steady=False):
    """Wall shear along the wall at peak flow: reversed-flow axial projection, peak shear, inlet pressure."""
    dirs = time_dirs(RUN / case)
    tdir = max(dirs, key=lambda d: float(d.name)) if steady else min(dirs, key=lambda d: abs(float(d.name) - T_PEAK))
    wss = read_patch(tdir / "wallShearStress") * RHO
    c = read_patch(RUN / case / "0" / "C")
    if len(c) != len(wss):
        raise SystemExit(f"{case}: face centres and wall shear differ in length")
    order = np.argsort(c[:, 0])
    x, wx = c[order, 0] * 1e3, wss[order, 0]          # x in mm
    rev = wx > 0                                      # OpenFOAM: forward flow gives wss_x < 0
    p = series(RUN / case, "pInlet")
    pin = p[-1, 1] * RHO if steady else p[np.argmin(np.abs(p[:, 0] - T_PEAK)), 1] * RHO
    return dict(time=tdir.name, rev_len=float(np.sum(np.gradient(x)[rev])),
                wss_max=float(np.linalg.norm(wss, axis=1).max()), p_in=float(pin), x=x, wx=wx)


def wss_extremes(case_dir):
    """time -> [most negative, most positive] wall shear x-component [Pa] (function object log)."""
    a = series(case_dir, "wallShearStress", "wallShearStress.dat")
    return {round(r[0], 4): np.array([r[1], r[4]]) * RHO for r in a}


def metrics_1mm(case_dir):
    """The Studies 1 to 4 metrics, computed by scripts/analyze.py from run/study5_phase0/_wall/."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import analyze
    analyze.RUN, analyze.DATA = case_dir.parent, RUN / "_wall"
    row, _ = analyze.case_metrics(case_dir.name)
    return row


def main():
    out = ["# Study 5 Phase 0: raw results (generated by analyze_phase0.py)", "",
           "CPU times come from a shared machine (up to 10 cases at once). The 3-beat column extrapolates",
           "the simulated part linearly; for runs of a few ms it includes start-up and compile time.", ""]
    out += ["## Run time and stability", "",
            "| Case | Simulated [s] | Ended | Steps | CPU time [s] | CPU time for 3 beats, extrapolated [h] | Fatal / NaN |",
            "|---|---|---|---|---|---|---|"]
    infos = {}
    for d in sorted(RUN.iterdir()):
        if not (d / "log.solver").exists():
            continue
        i = infos[d.name] = log_info(d)
        extra = "(steady: iterations)" if d.name.endswith("steady") else \
            f"{i['exec'] * BEATS3 / max(i['t_end'], 1e-9) / 3600:.2f}"
        out.append(f"| {d.name} | {i['t_end']:g} | {'yes' if i['ended'] else 'no'} | {i['steps']} | "
                   f"{i['exec']:.0f} | {extra} | {'yes' if i['fatal'] else 'no'} |")

    out += ["", "## Straight 0.1 mm tube: wall shear vs Poiseuille", "",
            "Error = (simulated - Poiseuille) / Poiseuille, with the run's own inlet flow. 'Max' is after 50 ms.", "",
            "| Case | Peak WSS [Pa] | Poiseuille [Pa] | t = 0.10 s | 0.13 s | 0.157 s (peak) | 0.21 s | Max error | Max step jump / mean |",
            "|---|---|---|---|---|---|---|---|---|"]
    for c in ("tube_absmesh", "tube_visc", "tube_piso_co", "tube_pimple_co", "tube_nomp", "tube_nomp_fine"):
        if c in infos and infos[c]["t_end"] > 0.21:
            r = tube(c)
            at = " | ".join(f"{v:+.2%}" for v in r["at"].values())
            out.append(f"| {c} | {r['wss_peak']:.3f} | {r['exact_peak']:.3f} | {at} | {r['err_max']:.2%} | {r['jump']:.2%} |")

    out += ["", "## Sutured 0.1 to 0.2 mm direct anastomosis at peak flow", "",
            "Reversed-flow length = axial projection of the wall faces with wss_x > 0.", "",
            "| Case | Time | Reversed-flow length [mm] | Max WSS [Pa] | Inlet pressure [Pa] |",
            "|---|---|---|---|---|"]
    res = {}
    for c in ("sut_nomp", "sut_nomp_fine", "sut_steady"):
        ok = c in infos and (infos[c]["ended"] if c.endswith("steady") else infos[c]["t_end"] > T_PEAK)
        if ok:
            r = res[c] = sutured(c, steady=c.endswith("steady"))
            out.append(f"| {c} | {r['time']} | {r['rev_len']:.4f} | {r['wss_max']:.2f} | {r['p_in']:.2f} |")
    if "sut_nomp_fine" in res:
        ref = res["sut_nomp_fine"]
        out += ["", "Wall shear (x component) difference against sut_nomp_fine, relative to its max |WSS| (peak flow only):", ""]
        for c in ("sut_nomp", "sut_steady"):
            if c in res:
                d = np.max(np.abs(np.interp(ref["x"], res[c]["x"], res[c]["wx"]) - ref["wx"])) / np.max(np.abs(ref["wx"]))
                out.append(f"- {c}: max difference {d:.2%}")
        out.append("- sut_steady stopped at the 5000-iteration limit, above its residual targets.")

    # 1 mm regression ---------------------------------------------------------------------------
    runs = [("Studies 1 to 4 setting (pred. on, Co 1)", ORIG / "step1_direct_D2-2.0mm"),
            ("reference (pred. on, Co 0.25)", REF_1MM),
            ("pred. off, Co 1", RUN / "reg_step1_direct_D2-2.0mm_nomp"),
            ("pred. off, Co 0.25", RUN / "reg_step1_direct_D2-2.0mm_nomp_co025")]
    sutured_runs = [("Study 3 sutured, original run", ORIG / "step5_real_D2-2.0mm"),
                    ("Study 3 sutured, pred. off, Co 1", RUN / "reg_step5_real_D2-2.0mm_nomp")]
    missing = [d.name for _, d in runs + sutured_runs if not d.exists() or not log_info(d)["ended"]]
    if missing:
        raise SystemExit(f"1 mm comparison: runs missing or unfinished: {', '.join(missing)}")
    need = [RUN / "_wall" / f"{d.name}_wall_{t}.csv" for _, d in runs + sutured_runs for t in ("mean", "peak")]
    stale = [f.name for f in need if not f.exists() or
             f.stat().st_mtime < log_file(ORIG / f.name.rsplit("_wall_", 1)[0]
                                          if (ORIG / f.name.rsplit("_wall_", 1)[0]).exists()
                                          else RUN / f.name.rsplit("_wall_", 1)[0]).stat().st_mtime]
    if stale:
        raise SystemExit("1 mm metrics: wall export missing or older than its run: " + ", ".join(stale) +
                         "; run study5/phase0/export_wall_1mm.py with pvbatch")

    ext = {lab: wss_extremes(d) for lab, d in runs}
    ref = ext["reference (pred. on, Co 0.25)"]
    phases = [0.857 + p for p in (0.0979, 0.1469, 0.2449, 0.2938, 0.3673, 0.3918, 0.6000)]
    phases = [min(ref, key=lambda t: abs(t - p)) for p in phases]
    out += ["", "## 1 mm direct 1 -> 2 mm step: wall-shear extremes over the heartbeat (beat 2)", "",
            "Most negative (forward) and most positive (reversed) wall shear x-component [Pa] at write times.",
            "Peak systole is at about 1.004 s; the dicrotic notch at about 1.224 s.", "",
            "| Run | " + " | ".join(f"{t:.4f}" for t in phases) + " |",
            "|---|" + "---|" * len(phases)]
    for lab, _ in runs:
        out.append(f"| {lab} | " + " | ".join(f"{ext[lab][t][0]:.3f} / {ext[lab][t][1]:.3f}" for t in phases) + " |")

    out += ["", "Inlet pressure, heartbeats 2 and 3 only (t > 0.857 s):", "",
            "| Run | Max inlet pressure [Pa] | Cycle-mean inlet pressure [Pa] | Max difference to reference [Pa] |",
            "|---|---|---|---|"]
    pr = series(REF_1MM, "pInlet")
    pr = pr[pr[:, 0] > T]
    for lab, d in runs:
        p = series(d, "pInlet")
        p = p[p[:, 0] > T]
        if p[0, 0] > pr[0, 0] + 1e-3 or p[-1, 0] < pr[-1, 0] - 1e-3:
            raise SystemExit(f"{d.name}: inlet pressure does not cover beats 2 and 3")
        diff = np.max(np.abs(np.interp(pr[:, 0], p[:, 0], p[:, 1]) - pr[:, 1])) * RHO
        mean = np.trapezoid(p[:, 1], p[:, 0]) / (p[-1, 0] - p[0, 0]) * RHO
        out.append(f"| {lab} | {np.max(np.abs(p[:, 1])) * RHO:.1f} | {mean:.2f} | {diff:.1f} |")

    out += ["", "## 1 mm study metrics (scripts/analyze.py definitions)", "",
            "Max RRT is listed for completeness only: it depends on how close a cell centre lies to the",
            "point where the mean wall shear changes sign, not on the flow.", "",
            "| Run | Backflow length at peak [mm] | OSI > 0.1 length [mm] | Max OSI | TAWSS recipient [Pa] | RRT recipient [1/Pa] | Max RRT [1/Pa] |",
            "|---|---|---|---|---|---|---|"]
    for lab, d in runs + sutured_runs:
        m = metrics_1mm(d)
        out.append(f"| {lab} | {m['recirc_mm']:.2f} | {m['osi_len_mm']:.2f} | {m['max_osi']:.3f} | "
                   f"{m['tawss_recipient']:.3f} | {m['rrt_recipient']:.2f} | {m['max_rrt']:.1f} |")

    (HERE / "RESULTS_DATA.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
