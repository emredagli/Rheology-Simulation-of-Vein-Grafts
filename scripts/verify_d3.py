#!/usr/bin/env python3
"""Check that D3 = sqrt(D1*D2) is the best graft diameter.

Theory (from the verified recovery formula, recovery = 0.07 * Re_up * (D_down - D_up),
Re_up proportional to 1/D_up for a fixed flow):

    total disturbed length  f(D3) = 0.07 * Re1 * [ (D3 - D1) + D1 * (D2 - D3) / D3 ]
    df/dD3 = 0  ->  D3 = sqrt(D1 * D2)

Usage (after paraview_post.py):  python3 scripts/verify_d3.py
Writes results/d3_sweep.md and results/img/d3_sweep.png
"""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import analyze as a
import verify_length_rule as v

D1 = 1.0
C = 0.07          # recovery = C * Re_peak * (D_down - D_up), see verify_length_rule.py


def main():
    cases = [p.name for p in a.RUN.iterdir()
             if p.name.startswith(("step1_direct_D2-2.0", "step1_direct_D2-3.0", "step2", "step4")) and (a.DATA / f"{p.name}_wall_mean.csv").exists()]
    fams = {}
    for c in cases:
        secs = a.sections(c)
        if len(secs) == 2:                 # direct suture = "graft" with D3 = D1
            d3, d2 = D1, secs[1][1]
        elif secs[1][0] >= 5:
            d3, d2 = secs[1][1], secs[2][1]
        else:
            continue
        pts = v.recovery_points(c)
        recs = [p[5] for p in pts]
        total = sum(recs) if all(r is not None for r in recs) else float("nan")
        rec, osi_len = v.disturbance(c)
        re1 = 4 * v.q_mean(c) * v.PEAK_OVER_MEAN / (math.pi * v.NU * D1 * 1e-3)
        fams.setdefault(d2, {})[d3] = (total, rec, osi_len, re1)

    md = ["| D2 [mm] | D3 [mm] | Ratio step 1 / step 2 | Total recovery length, simulated [mm] | predicted [mm] | Recirculation [mm] | OSI > 0.1 wall length [mm] |",
          "|---|---|---|---|---|---|---|"]
    fig, axes = plt.subplots(1, len(fams), figsize=(6.5 * len(fams), 4.6))
    for ax, d2 in zip(np.atleast_1d(axes), sorted(fams)):
        rows = sorted(fams[d2].items())
        re1 = rows[0][1][3]
        f = lambda d3: C * re1 * ((d3 - D1) + D1 * (d2 - d3) / d3)
        dd = np.linspace(rows[0][0] - 0.05, rows[-1][0] + 0.05, 100)
        ax.plot(dd, f(dd), "k--", lw=1, label="predicted total recovery")
        d3s = [r[0] for r in rows]
        ax.plot(d3s, [r[1][0] for r in rows], "o-", label="total recovery length (simulated)")
        ax.plot(d3s, [r[1][1] for r in rows], "s-", label="recirculation length")
        ax.plot(d3s, [r[1][2] for r in rows], "^-", label="OSI > 0.1 wall length")
        gm = math.sqrt(D1 * d2)
        ax.axvline(gm, color="tab:red", ls=":")
        ax.text(gm + 0.01, 0.03, f"√(D1·D2) = {gm:.2f} mm", color="tab:red", fontsize=9,
                transform=ax.get_xaxis_transform())
        ax.set_title(f"1 mm donor → {d2:g} mm recipient")
        ax.set_xlabel("graft diameter D3 [mm]")
        ax.set_ylabel("[mm]  (lower = better)")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8, loc="upper right")
        for d3, (tot, rec, osi_len, _) in rows:
            md.append(f"| {d2:g} | {d3:g} | {d3 / D1:.2f} / {d2 / d3:.2f} | {tot:.2f} | {f(d3):.2f} | {rec:.2f} | {osi_len:.2f} |")
    fig.tight_layout()
    fig.savefig(a.IMG / "d3_sweep.png", dpi=120)
    (a.RES / "d3_sweep.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
