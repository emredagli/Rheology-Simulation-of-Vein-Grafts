#!/usr/bin/env python3
"""Step 6: compliant (elastic) walls versus the rigid twins of Studies 1 and 2.

Usage (after paraview_post.py):  python3 scripts/compare_compliant.py
Writes results/compliant.md and results/img/step6_*.png
"""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import analyze as a
import compare_smooth as cs
import make_cases as mc

# compliant case -> rigid twin (Studies 1 to 3)
TWIN = {
    "step6_rigid_direct_D2-2.0mm": "step1_direct_D2-2.0mm",
    "step6_direct_D2-2.0mm": "step1_direct_D2-2.0mm",
    "step6_direct_D2-2.0mm_upper": "step1_direct_D2-2.0mm",
    "step6_direct_D2-2.0mm_taper": "step5_direct_D2-2.0mm",
    "step6_direct_D2-3.0mm": "step1_direct_D2-3.0mm",
    "step6_graft_D2-2.0mm_L5mm_vein": "step2_graft_D2-2.0mm_L5mm",
    "step6_graft_D2-2.0mm_L5mm_vein_taper": "step5_graft_D2-2.0mm_L5mm",
    "step6_graft_D2-2.0mm_L5mm_matched": "step2_graft_D2-2.0mm_L5mm",
    "step6_graft_D2-2.0mm_L5mm_stiff": "step2_graft_D2-2.0mm_L5mm",
    "step6_graft_D2-2.0mm_L5mm_compliant": "step2_graft_D2-2.0mm_L5mm",
    "step6_straight_D2-1.0mm_rigidgraft": "step1_direct_D2-1.0mm",
    "step6_real_direct_D2-2.0mm": "step5_real_D2-2.0mm",
    "step6_real_graft_D2-2.0mm_L5mm_vein": "step5_real_graft_D2-2.0mm_L5mm",
}
NAMES = {0: "rigid", mc.CD_ARTERY: "artery", mc.CD_VEIN: "vein", mc.CD_EPTFE: "ePTFE",
         2 * mc.CD_ARTERY: "2× artery", mc.CD_UPPER: "upper bound"}


def wall_text(c):
    return " / ".join(NAMES[cd] for cd in mc.COMPLIANT[c][1])


def label(c):
    secs = a.sections(c)
    if len(secs) == 3 and secs[1][1] == 1.0:
        base = "Straight 1 mm, 5 mm segment"
    elif "_real_graft" in c:  # suture zones shorten the cylinder; name the graft by its total length
        base = "Graft 1.41 mm × 5 mm, 1 → 2 mm, sutured"
    else:
        base = a.label(c)
    return f"{base} [{wall_text(c)}]"


def radius(c):
    """t and wall radius [mm] at the middle of every cylindrical section (3rd heartbeat)."""
    arr = np.loadtxt(a.DATA / f"{c}_wall_radius.csv", delimiter=",", skiprows=1)
    return arr[:, 0], arr[:, 1:]


def flows(c):
    """t, inflow, outflow [mL/s] (full vessel, not the 5° wedge)."""
    pp = a.RUN / c / "postProcessing"
    qi = np.loadtxt(next((pp / "flowIn").glob("*/surfaceFieldValue.dat")))
    qo = np.loadtxt(next((pp / "flowOut").glob("*/surfaceFieldValue.dat")))
    n = min(len(qi), len(qo))
    w = 360 / mc.WEDGE_DEG * 1e6
    return qi[:n, 0], -qi[:n, 1] * w, qo[:n, 1] * w


def volume(c, t):
    """Analytic vessel volume [mL] of the prescribed wall motion R0(x)(1 + Cd dp(t))."""
    pcs = a.pieces(c)
    x = np.linspace(0, sum(p[0] for p in pcs), 20001)
    r0 = a.wall_radius(x, pcs)
    return np.array([np.trapezoid(np.pi * (r0 * (1 + a.wall_strain(c, x, tt))) ** 2, x) * 1e-3 for tt in t])


def wall_motion(c):
    t, r = radius(c)
    dist = (r.max(axis=0) / r.min(axis=0) - 1) * 100            # % diameter change per section
    ratios = r[:, 1:] / r[:, :-1]                                # radius ratio across every suture
    tq, qi, qo = flows(c)
    m = tq >= 2 * a.T
    tq, qi, qo = tq[m], qi[m], qo[m]
    cum = np.concatenate([[0], np.cumsum(0.5 * (qi[1:] - qo[1:] + qi[:-1] - qo[:-1]) * np.diff(tq))])
    v = volume(c, tq)
    dv = v - v[0]
    err = np.abs(cum - dv).max() / max(np.abs(dv).max(), 1e-30) if np.abs(dv).max() > 0 else np.abs(cum).max() / v[0]
    return {"dist": dist, "ratio_min": ratios.min(axis=0), "ratio_max": ratios.max(axis=0),
            "ratio_rest": ratios[0], "vol_err": err, "dv_pct": dv.max() / v[0] * 100,
            "q_out_peak": qo.max() / qi.max(), "q_out_min": qo.min() / qi.max(), "q_mean_ratio": np.trapezoid(qo, tq) / np.trapezoid(qi, tq),
            "t": t, "r": r, "tq": tq, "qi": qi, "qo": qo}


def main():
    finished = lambda c: "\nEnd" in (a.RUN / c / "log.pimpleFoam").read_text(errors="ignore")
    cases = [c for c in mc.COMPLIANT if (a.DATA / f"{c}_wall_mean.csv").exists() and finished(c)]
    m, prof, wm = {}, {}, {}
    for c in cases + sorted({TWIN[c] for c in cases}):
        row, prof[c] = a.case_metrics(c)
        row["min_ratio"] = cs.min_shear_ratio(c)
        m[c] = row
    for c in cases:
        wm[c] = wall_motion(c)

    md = ["## Wall motion (3rd heartbeat, 40 mmHg pulse pressure)", "",
          "Only the anastomosis region is elastic: the recipient turns rigid 7 to 9 mm after the last "
          "suture line (outlet extension). Diameter change = (max/min − 1) of the wall radius at the "
          "middle of each cylindrical section (recipient: 2 mm after the suture). Radius ratio across a suture: at diastole → range over the heartbeat. Volume check: "
          "largest difference between the time integral of (inflow − outflow) and the volume change of "
          "the moving vessel, relative to the volume change.", "",
          "| Case | Wall (donor / graft / recipient) | Diameter change per section [%] | Radius ratio across suture(s) | "
          "Vessel volume change [%] | Peak outflow / peak inflow | Min outflow / peak inflow | Volume check error |",
          "|---|---|---|---|---|---|---|---|"]
    for c in cases:
        w = wm[c]
        rr = "; ".join(f"{r0:.4f} → {lo:.4f} to {hi:.4f}" for r0, lo, hi in zip(w["ratio_rest"], w["ratio_min"], w["ratio_max"]))
        md.append(f"| {label(c)} | {wall_text(c)} | {' / '.join(f'{d:.2f}' for d in w['dist'])} | {rr} "
                  f"| {w['dv_pct']:.2f} | {w['q_out_peak']:.2f} | {w['q_out_min']:.3f} | {w['vol_err']:.1e} |")

    md += ["", "## Compliant vs rigid twin", "",
           "Values are rigid / compliant. Rigid twins: the Study 1 to 3 cases with the same sections.", "",
           "| Case | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | Max RRT [1/Pa] | Min shear ratio "
           "| TAWSS in recipient [Pa] |",
           "|---|---|---|---|---|---|---|"]
    f2 = lambda k, s, r, fmt: f"{s[k]:{fmt}} / {r[k]:{fmt}}"
    for c in cases:
        r, s = m[c], m[TWIN[c]]
        md.append(f"| {label(c)} | {f2('recirc_mm', s, r, '.2f')} | {f2('osi_len_mm', s, r, '.2f')} "
                  f"| {f2('max_osi', s, r, '.3f')} | {f2('max_rrt', s, r, '.0f')} | {f2('min_ratio', s, r, '.2f')} "
                  f"| {f2('tawss_recipient', s, r, '.3f')} |")
    (a.RES / "compliant.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))

    plot_profiles(prof, cases)
    plot_motion(wm, cases)


def plot_profiles(prof, cases):
    sets = [("Direct 1 → 2 mm, sudden step", ["step6_direct_D2-2.0mm", "step6_rigid_direct_D2-2.0mm"]),
            ("Graft 1.41 mm × 5 mm, sudden steps",
             ["step6_graft_D2-2.0mm_L5mm_stiff", "step6_graft_D2-2.0mm_L5mm_vein",
              "step6_graft_D2-2.0mm_L5mm_matched", "step6_graft_D2-2.0mm_L5mm_compliant"]),
            ("Straight 1 mm, rigid 5 mm segment", ["step6_straight_D2-1.0mm_rigidgraft"])]
    fig, ax = plt.subplots(2, 3, figsize=(18, 7), sharex=True)
    for j, (title, cl) in enumerate(sets):
        twins = []
        for c in cl:
            if c not in prof:
                continue
            x, tawss, osi, _, secs = prof[c]
            ax[0, j].semilogy(x - secs[0][0], tawss, "-", label=label(c))
            ax[1, j].plot(x - secs[0][0], osi, "-")
            twins.append(TWIN[c])
        for t in sorted(set(twins)):
            if t in prof:
                x, tawss, osi, _, secs = prof[t]
                ax[0, j].semilogy(x - secs[0][0], tawss, "k--", lw=1, label=a.label(t) + " (rigid, Study 1)")
                ax[1, j].plot(x - secs[0][0], osi, "k--", lw=1)
        ax[0, j].axhline(0.4, color="k", lw=0.8, ls=":")
        ax[0, j].set_title(title)
        ax[0, j].legend(fontsize=7, loc="upper right")
        ax[1, j].set_xlabel("Distance from the first suture line [mm]")
        for aa in ax[:, j]:
            aa.grid(alpha=0.3)
            aa.axvline(0, color="grey", lw=0.8)
    ax[0, 0].set_ylabel("TAWSS [Pa]")
    ax[1, 0].set_ylabel("OSI [-]")
    ax[1, 0].set_xlim(-3, 15)
    fig.suptitle("Compliant walls (solid) vs rigid wall (dashed)")
    fig.tight_layout()
    fig.savefig(a.IMG / "step6_wall_profiles.png", dpi=120)
    plt.close(fig)


def plot_motion(wm, cases):
    c = "step6_graft_D2-2.0mm_L5mm_vein"
    if c not in wm:
        return
    w = wm[c]
    tt = w["t"] - 2 * a.T
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.6))
    for k, name in enumerate(("donor artery 1 mm", "vein graft 1.41 mm", "recipient artery 2 mm")):
        ax[0].plot(tt, (w["r"][:, k] / w["r"][0, k] - 1) * 100, label=name)
    ax[0].set_ylabel("radius change [%]")
    ax[0].set_title("Wall distension, graft 1 → 1.41 → 2 mm [artery / vein / artery]")
    for cc in cases:
        if len(mc.COMPLIANT[cc][1]) == 3 and cc.startswith("step6_graft") and not cc.endswith("taper"):
            r = wm[cc]["r"]
            ax[1].plot(wm[cc]["t"] - 2 * a.T, r[:, 1] / r[:, 0], label=f"donor → graft [{wall_text(cc)}]")
    ax[1].set_ylabel("radius ratio graft / donor [-]")
    ax[1].set_title("Dynamic step at the first suture")
    ax[2].plot(w["tq"] - 2 * a.T, w["qi"], label="inflow (donor, prescribed)")
    ax[2].plot(w["tq"] - 2 * a.T, w["qo"], label="outflow (end of recipient)")
    ax[2].set_ylabel("Q [mL/s]")
    ax[2].set_title("Inflow vs outflow: the elastic wall stores blood in systole")
    for aa in ax:
        aa.set_xlabel("time in the 3rd heartbeat [s]")
        aa.grid(alpha=0.3)
        aa.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(a.IMG / "step6_wall_motion.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
