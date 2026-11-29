#!/usr/bin/env python3
"""Compute the key hemodynamic metrics and graphs from the ParaView CSV exports.

Usage (after scripts/paraview_post.py):  python3 scripts/analyze.py
Writes results/metrics.md, results/metrics.csv and results/img/*.png
"""
import csv
import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RUN, RES = ROOT / "run", ROOT / "results"
DATA, IMG = RES / "data", RES / "img"
RHO = 1060.0                 # kg/m3, kinematic -> Pa
MU, Q_MEAN = 0.0035, 2.404e-8
T = 0.857
COS_A = math.cos(math.radians(2.5))


def pieces(case):
    """(length, d_start, d_end, shape) of every piece: cylinders ("cyl") and tapers."""
    txt = (RUN / case / "system" / "blockMeshDict").read_text()
    out = []
    for d0, d1, shape, d, l in re.findall(
            r"(?:taper ([\d.]+)-([\d.]+) mm ([\w.:]+)|D=([\d.]+) mm), L=([\d.]+) mm", txt):
        out.append((float(l), float(d), float(d), "cyl") if d else (float(l), float(d0), float(d1), shape))
    return out


def sections(case):
    """(length, diameter) of the cylindrical sections only."""
    return [(l, d0) for l, d0, _, shape in pieces(case) if shape == "cyl"]


def is_smooth(case):
    return any(p[3] != "cyl" for p in pieces(case))


def wall_radius(x, pcs):
    """Wall radius [mm] at axial positions x [mm] (cylinders and tapers)."""
    edges = np.cumsum([0] + [p[0] for p in pcs])
    idx = np.minimum(np.searchsorted(edges[1:], x), len(pcs) - 1)
    R = np.empty(len(x))
    for i, (l, d0, d1, shape) in enumerate(pcs):
        m = idx == i
        if shape.startswith("suture"):
            import make_cases as mc
            R[m] = [mc.taper_radius(0, l, d0 / 2, d1 / 2, shape, xx - edges[i]) for xx in x[m]]
            continue
        s = np.clip((x[m] - edges[i]) / l, 0, 1)
        if shape == "cosine":
            s = (1 - np.cos(np.pi * s)) / 2
        R[m] = (d0 + (d1 - d0) * s) / 2
    return R


def wall_strain(case, x, t):
    """Radial wall strain Cd(x)*dp(t) of a compliant (step6) case, x in mm, t in s."""
    import make_cases as mc
    xk, ck = (np.array(v) for v in zip(*mc.compliance_knots(*mc.COMPLIANT[case])))
    i = np.clip(np.searchsorted(xk, x) - 1, 0, len(xk) - 2)
    s = np.clip((x - xk[i]) / np.maximum(xk[i + 1] - xk[i], 1e-12), 0, 1)
    cd = ck[i] + (ck[i + 1] - ck[i]) * (1 - np.cos(np.pi * s)) / 2
    return cd * mc.PULSE_MMHG * np.interp(t % T, mc.P_TT, mc.P_PHI)


def tag_time(case, tag):
    """Time of the mean / peak export (same choice as paraview_post.py)."""
    times = sorted(float(p.name) for p in (RUN / case).iterdir() if re.fullmatch(r"[\d.e+-]+", p.name))
    return times[-1] if tag == "mean" else min(times, key=lambda t: abs(t - (2 * T + 0.157)))


def load(case, tag):
    with open(DATA / f"{case}_wall_{tag}.csv") as f:
        rows = list(csv.DictReader(f))
    col = lambda k: np.array([float(r[k]) for r in rows])
    d = {"x": col("Points:0") * 1e3, "r": col("Points:1") / COS_A * 1e3}
    if case.startswith("step6"):   # moving wall: back to the undeformed radius
        d["r"] /= 1 + wall_strain(case, d["x"], tag_time(case, tag))
    for k in ("wallShearStress", "wallShearStressMean"):
        if f"{k}:0" in rows[0]:
            d[k] = np.stack([col(f"{k}:{i}") for i in range(3)], axis=1) * RHO
    if "magWSSMean" in rows[0]:
        d["magWSSMean"] = col("magWSSMean") * RHO
    return d


def lateral(d, pcs):
    """Mask of faces on the lateral wall (cylinders and tapers), not on the annular step faces."""
    return np.abs(d["r"] - wall_radius(d["x"], pcs)) < 0.01


def recirculation_length(x, wss_x, pcs):
    """Sum over suture lines of the wall length with reversed flow (wss_x > 0).

    Sudden step: measured from the suture line. Taper: the bubble may start
    anywhere on the taper, so it is measured from its first reversed point.
    """
    total, xs = 0.0, 0.0
    for k, (l, d0, d1, shape) in enumerate(pcs):
        x0, xs = xs, xs + l
        if shape != "cyl":
            if d1 <= d0:
                continue
            start, x_from, x_to = None, x0, xs + 0.3
        elif k + 1 < len(pcs) and pcs[k + 1][3] == "cyl" and pcs[k + 1][1] > d0:
            start, x_from, x_to = xs, xs, xs + 0.3
        else:
            continue
        m = x > x_from
        xx, rev = x[m], wss_x[m] > 0      # OpenFOAM sign: forward flow gives wss_x < 0
        order = np.argsort(xx)
        xx, rev = xx[order], rev[order]
        # A tiny counter-rotating corner vortex can sit in the first cells, so
        # the main bubble may start up to 0.3 mm after the suture line.
        first = np.argmax(rev)
        if rev.any() and xx[first] < x_to:
            after = ~rev[first:]
            end = first + (np.argmax(after) if after.any() else len(after) - 1)
            total += xx[end] - (xx[first] if start is None else start)
    return total


def pressure_drop(case):
    f = next((RUN / case / "postProcessing" / "pInlet").glob("*/surfaceFieldValue.dat"))
    a = np.loadtxt(f, comments="#")
    t, p = a[:, 0], a[:, 1] * RHO
    m = t >= T
    return np.trapezoid(p[m], t[m]) / (t[m][-1] - t[m][0])


def taper_text(case):
    """e.g. ", taper 7°" or ", S-taper 7°" (half-angle of the first taper)."""
    t = next((p for p in pieces(case) if p[3] != "cyl"), None)
    if t is None:
        return ""
    if t[3].startswith("suture"):
        return ", sutured"
    ang =math.degrees(math.atan((t[2] - t[1]) / 2 / t[0]))
    return f", {'S-' if t[3] == 'cosine' else ''}taper {ang:.3g}°"


def label(case):
    secs = sections(case)
    if len(secs) == 2:
        return f"Direct 1 → {secs[1][1]:g} mm" + taper_text(case)
    return f"Graft {secs[1][1]:g} mm × {secs[1][0]:g} mm, 1 → {secs[2][1]:g} mm" + taper_text(case)


def case_metrics(c):
    """Metrics row and sorted wall profiles (x, TAWSS, OSI, RRT, sections) of one case."""
    secs, pcs = sections(c), pieces(c)
    mean, peak = load(c, "mean"), load(c, "peak")
    lat = lateral(mean, pcs)
    x = mean["x"][lat]
    tawss = mean["magWSSMean"][lat]
    vmean = np.linalg.norm(mean["wallShearStressMean"][lat], axis=1)
    osi = np.clip(0.5 * (1 - vmean / tawss), 0, 0.5)
    rrt = 1 / vmean
    o = np.argsort(x)

    latp = lateral(peak, pcs)
    rec = recirculation_length(peak["x"][latp], peak["wallShearStress"][latp, 0], pcs)
    dp = pressure_drop(c)
    x_out = sum(p[0] for p in pcs) - 2
    far = np.abs(x - x_out) < 0.5
    D2 = secs[-1][1]
    row = {
        "case": c, "label": label(c),
        "ratio": D2 / 1.0,
        "recirc_mm": rec,
        "max_osi": osi.max(),
        "osi_len_mm": float(np.sum(np.diff(x[o]) * (osi[o][1:] > 0.1))),
        "tawss_recipient": tawss[far].mean(),
        "tawss_poiseuille": 4 * MU * Q_MEAN / (math.pi * (D2 / 2e3) ** 3),
        "rrt_recipient": rrt[far].mean(),
        "max_rrt": rrt.max(),
        "dp_pa": dp, "dp_mmhg": dp / 133.322,
    }
    return row, (x[o], tawss[o], osi[o], rrt[o], secs)


def main():
    cases = sorted((p.name for p in RUN.iterdir() if p.name.startswith(("step1", "step2"))),
                   key=lambda c: (c[:5], sections(c)[-1][1], sections(c)[1][0]))
    rows, prof = [], {}
    for c in cases:
        row, prof[c] = case_metrics(c)
        rows.append(row)

    with open(RES / "metrics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    md = ["| Case | Recirculation length at peak systole [mm] | Wall length with OSI > 0.1 [mm] | Max OSI [-] | TAWSS in recipient [Pa] | RRT in recipient [1/Pa] | Max RRT [1/Pa] |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['label']} | {r['recirc_mm']:.2f} | {r['osi_len_mm']:.2f} | {r['max_osi']:.2f} | {r['tawss_recipient']:.3f} "
                  f"| {r['rrt_recipient']:.1f} | {r['max_rrt']:.0f} |")
    (RES / "metrics.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))

    plot_profiles(prof, [c for c in cases if c.startswith("step1")], "step1_wall_profiles.png",
                  "Step 1: direct anastomosis, 1 mm donor → larger recipient")
    plot_profiles(prof, [c for c in cases if c.startswith("step2") or c == "step1_direct_D2-2.0mm"
                         or c == "step1_direct_D2-3.0mm"], "step2_wall_profiles.png",
                  "Step 2: direct vs. vein graft")
    plot_bars(rows)
    plot_waveform()


def plot_profiles(prof, cases, fname, title):
    fig, ax = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    for c in cases:
        x, tawss, osi, rrt, secs = prof[c]
        x0 = secs[0][0]
        ls = "-" if c.startswith("step1") else "--"
        ax[0].semilogy(x - x0, tawss, ls, label=label(c))
        ax[1].plot(x - x0, osi, ls)
        ax[2].semilogy(x - x0, rrt, ls)
    ax[0].axhline(0.4, color="k", lw=0.8, ls=":")
    ax[0].text(-4.8, 0.45, "0.4 Pa: below this the wall is at risk", fontsize=8)
    ax[0].set_ylabel("TAWSS [Pa]\n(time-averaged wall shear)")
    ax[1].set_ylabel("OSI [-]\n(0 = steady, 0.5 = back and forth)")
    ax[2].set_ylabel("RRT [1/Pa]\n(blood residence time)")
    ax[2].set_xlabel("Distance from the first suture line [mm]")
    for a in ax:
        a.grid(alpha=0.3)
        a.axvline(0, color="grey", lw=0.8)
    ax[0].legend(fontsize=8, loc="upper right")
    ax[0].set_title(title)
    ax[2].set_xlim(-5, 15)
    fig.tight_layout()
    fig.savefig(IMG / fname, dpi=120)
    plt.close(fig)


def plot_bars(rows):
    labels = [r["label"].replace(", ", "\n") for r in rows]
    fig, ax = plt.subplots(1, 3, figsize=(15, 5))
    for a, key, t in zip(ax, ("recirc_mm", "osi_len_mm", "rrt_recipient"),
                         ("Recirculation length [mm]\n(peak systole, lower = better)",
                          "Wall length with OSI > 0.1 [mm]\n(flow flips direction, lower = better)",
                          "RRT in recipient vessel [1/Pa]\n(lower = better)")):
        colors = ["tab:blue" if r["case"].startswith("step1") else "tab:orange" for r in rows]
        a.barh(labels, [r[key] for r in rows], color=colors)
        a.set_title(t, fontsize=10)
        a.invert_yaxis()
        a.grid(axis="x", alpha=0.3)
        a.tick_params(axis="y", labelsize=8)
    for a in ax[1:]:
        a.set_yticklabels([])
    fig.tight_layout()
    fig.savefig(IMG / "summary_metrics.png", dpi=120)
    plt.close(fig)


# Biphasic inlet waveform (Holdsworth 1999 shape): time [s] and relative flow
WAVE_T = [0, .0175, .0349, .0524, .0698, .0873, .1047, .1222, .1396, .1571, .1745, .1920, .2094, .2269, .2443,
          .2618, .2793, .2967, .3142, .3316, .3491, .3665, .3840, .4014, .4189, .4363, .4538, .4712, .4887,
          .5061, .5236, .5411, .5585, .5760, .5934, .6109, .6283, .6458, .6632, .6807, .6981, .7156, .7330,
          .7505, .7679, .7854, .8029, .8203, .8378, .8570]
WAVE_Q = [.4, .415, .435, .46, .52, .65, 1.25, 2.15, 3.75, 3.93, 3.5, 2.8, 2.0, 1.4, 1.05, .8, .65, .55, .47, .4,
          .25, .075, .15, .35, .55, .62, .63, .61, .59, .57, .55, .53, .51, .49, .48, .47, .46, .45, .445, .44,
          .435, .43, .425, .42, .418, .414, .41, .406, .402, .4]


def inlet_flow(t):
    """Inlet flow [mL/s] at time t [s] (periodic)."""
    return np.interp(np.asarray(t) % T, WAVE_T, np.array(WAVE_Q) / 0.8268 * Q_MEAN * 1e6)


def plot_waveform():
    tt = WAVE_T
    q = inlet_flow(np.array(tt))   # mL/s
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.plot(tt, q)
    ax.axhline(Q_MEAN * 1e6, color="grey", ls=":", lw=0.8)
    ax.text(0.6, Q_MEAN * 1e6 + 0.003, "mean 0.024 mL/s", fontsize=8)
    ax.set_xlabel("time in one heartbeat [s] (70 bpm)")
    ax.set_ylabel("Q [mL/s]")
    ax.set_title("Inlet flow in the 1 mm donor artery")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(IMG / "inlet_waveform.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
