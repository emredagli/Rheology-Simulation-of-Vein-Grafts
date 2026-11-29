#!/usr/bin/env python3
"""Derive and verify the graft length rule from the simulations.

1. Recovery length after every suture step: distance after the step until the
   time-averaged wall shear vector |tau_mean| stays within 10 % of the fully
   developed (Poiseuille) value of the downstream vessel. Fit
   recovery = c * Re_peak * h, with h = (D_down - D_up)/2 and Re_peak based on
   the upstream vessel.
2. Graft length sweep: disturbance metrics versus graft length L.

Usage (after paraview_post.py):  python3 scripts/verify_length_rule.py
Writes results/length_rule.md and results/img/length_rule.png
"""
import math
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import analyze as a

NU, MU = 3.3e-6, 0.0035
PEAK_OVER_MEAN = 3.93 / 0.8268


def q_mean(case):
    txt = (a.RUN / case / "0" / "U").read_text()
    return float(re.search(r"Qmean = ([\d.eE+-]+);", txt).group(1))


def wall(case):
    pcs = a.pieces(case)
    m = a.load(case, "mean")
    lat = a.lateral(m, pcs)
    x = m["x"][lat]
    tau = np.linalg.norm(m["wallShearStressMean"][lat], axis=1)
    tawss = m["magWSSMean"][lat]
    o = np.argsort(x)
    return pcs, x[o], tau[o], tawss[o]


def expansions(pcs):
    """(k_up, k_down, x_end) for every widening: sudden step or taper.

    k_up / k_down index the cylinders before / after it, x_end is where the
    widening ends (suture line, or end of the taper) [mm].
    """
    out, xs = [], 0.0
    for k, (l, d0, d1, shape) in enumerate(pcs):
        xs += l
        if shape != "cyl" and d1 > d0:
            out.append((k - 1, k + 1, xs))
        elif shape == "cyl" and k + 1 < len(pcs) and pcs[k + 1][3] == "cyl" and pcs[k + 1][1] > d0:
            out.append((k, k + 1, xs))
    return out


def recovery_points(case):
    """(h, Re_peak, recovery length or None) for every expansion, measured from
    the suture line (sudden step) or from the end of the taper."""
    pcs, x, tau, _ = wall(case)
    q = q_mean(case)
    pts = []
    for k_up, k_dn, xs in expansions(pcs):
        d_up, d_dn, seg_len = pcs[k_up][1], pcs[k_dn][1], pcs[k_dn][0]
        # only steps with fully developed inflow: first suture, or after a long vessel
        if k_up > 0 and pcs[k_up][0] < 4.0:
            continue
        tau_p = 4 * MU * q / (math.pi * (d_dn / 2e3) ** 3)
        last = k_dn == len(pcs) - 1
        # skip the last 0.5 mm before a following suture (its upstream influence)
        m = (x > xs) & (x < xs + seg_len - (0 if last else 0.5))
        xx, ok = x[m] - xs, np.abs(tau[m] / tau_p - 1) < 0.1
        bad = np.where(~ok)[0]
        rec = xx[bad.max() + 1] if len(bad) and bad.max() + 1 < len(xx) else None
        if rec is not None and not last and rec > seg_len - 1.0:
            rec = None          # did not settle before the next suture line
        re_pk = 4 * q * PEAK_OVER_MEAN / (math.pi * NU * d_up * 1e-3)
        pts.append((case, d_up, d_dn, (d_dn - d_up) / 2, re_pk, rec))
    return pts


def disturbance(case):
    """Recirculation length (peak systole) and wall length with OSI > 0.1."""
    pcs, x, tau, tawss = wall(case)
    osi = 0.5 * (1 - tau / tawss)
    p = a.load(case, "peak")
    lp = a.lateral(p, pcs)
    rec = a.recirculation_length(p["x"][lp], p["wallShearStress"][lp, 0], pcs)
    return rec, float(np.sum(np.diff(x) * (osi[1:] > 0.1)))


def main():
    # sudden steps only (steps 1-4); smooth transitions: compare_smooth.py
    cases = sorted(p.name for p in a.RUN.iterdir()
                   if p.name.startswith(("step1", "step2", "step3", "step4")) and (a.DATA / f"{p.name}_wall_mean.csv").exists())
    pts = [pt for c in cases for pt in recovery_points(c)]
    # graft-relevant steps only (diameter ratio <= 2); the 1 -> 3 mm step is shown but not fitted
    fit = [(h, re_, r) for _, du, dd, h, re_, r in pts if r is not None and dd / du <= 2.01]
    X = np.array([re_ * h for h, re_, _ in fit])
    Y = np.array([r for _, _, r in fit])
    c = float(X @ Y / (X @ X))                       # least squares through origin
    pred = c * X
    r2 = 1 - np.sum((Y - pred) ** 2) / np.sum((Y - Y.mean()) ** 2)
    err = np.abs(Y / pred - 1)

    # unique steps (several cases share the same first step)
    seen, rows = set(), []
    for case, du, dd, h, re_, r in pts:
        key = (du, dd, round(re_))
        if r is None or key in seen:
            continue
        seen.add(key)
        rows.append((du, dd, h, re_, r, c * re_ * h))
    rows.sort(key=lambda t: (t[3], t[2]))

    md = [f"Fit: recovery length = {c:.3f} · Re_peak · h  (R² = {r2:.3f}, "
          f"max deviation {err.max() * 100:.0f} %, {len(Y)} measurements, steps with ratio <= 2)", "",
          "| Suture step | h [mm] | Re_peak upstream | Recovery, simulated [mm] | Recovery, formula [mm] |",
          "|---|---|---|---|---|"]
    for du, dd, h, re_, r, f in rows:
        md.append(f"| {du:g} → {dd:g} mm | {h:.3f} | {re_:.0f} | {r:.2f} | {f:.2f} |")

    md += ["", "| Graft | L [mm] | L / recovery length | Recirculation [mm] | OSI > 0.1 wall length [mm] |",
           "|---|---|---|---|---|"]
    fams = {"1.41": [], "1.73": []}
    for cs in cases:
        secs = a.sections(cs)
        if len(secs) != 3 or q_mean(cs) > 3e-8:
            continue
        d3, L = secs[1][1], secs[1][0]
        if f"{d3:g}" not in fams:
            continue
        rec_len = c * (4 * q_mean(cs) * PEAK_OVER_MEAN / (math.pi * NU * 1e-3)) * (d3 - 1) / 2
        rec, osi_len = disturbance(cs)
        fams[f"{d3:g}"].append((L, L / rec_len, rec, osi_len))
    for d3, lst in fams.items():
        for L, ratio, rec, osi_len in sorted(lst):
            md.append(f"| 1 → {d3} → {'2' if d3 == '1.41' else '3'} mm | {L:g} | {ratio:.2f} | {rec:.2f} | {osi_len:.2f} |")
    (a.RES / "length_rule.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))

    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    for case, du, dd, h, re_, r in pts:
        if r is None:
            continue
        col = "lightgrey" if dd / du > 2.01 else ("tab:red" if re_ > 50 else "tab:blue")
        ax[0].scatter(re_ * h, r, color=col, s=40, zorder=3)
    xl = np.linspace(0, X.max() * 1.1, 50)
    ax[0].plot(xl, c * xl, "k--", label=f"recovery = {c:.3f}·Re·h  (R² = {r2:.2f})")
    ax[0].scatter([], [], color="tab:blue", label="normal flow (Re ≤ 44)")
    ax[0].scatter([], [], color="tab:red", label="doubled flow (Re 62 to 88)")
    ax[0].scatter([], [], color="lightgrey", label="1 → 3 mm step (ratio 3, not fitted)")
    ax[0].set_xlabel("Re_peak · h  [mm]")
    ax[0].set_ylabel("recovery length after the suture [mm]")
    ax[0].set_title("Recovery length after a suture step")
    ax[0].legend(fontsize=9)
    ax[0].grid(alpha=0.3)
    for d3, lst in fams.items():
        lst.sort()
        r_ = [t[1] for t in lst]
        ax[1].plot(r_, [t[3] for t in lst], "o-", label=f"OSI > 0.1 length, graft {d3} mm")
        ax[1].plot(r_, [t[2] for t in lst], "s--", label=f"recirculation, graft {d3} mm")
    ax[1].axvline(1, color="grey", ls=":")
    ax[1].axvline(2, color="k", ls=":")
    ax[1].text(1.03, ax[1].get_ylim()[1] * 0.9, "L = recovery", fontsize=8)
    ax[1].text(2.03, ax[1].get_ylim()[1] * 0.8, "L = 2 × recovery\n(recommended)", fontsize=8)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("graft length / recovery length  [-]")
    ax[1].set_ylabel("[mm]  (lower = better)")
    ax[1].set_title("Effect of graft length")
    ax[1].legend(fontsize=8)
    ax[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(a.IMG / "length_rule.png", dpi=120)


if __name__ == "__main__":
    main()
