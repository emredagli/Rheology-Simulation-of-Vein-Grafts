#!/usr/bin/env python3
"""Step 5 "real": sutured-anastomosis geometry versus the idealised sudden step and 7 deg taper.

The step5_real_* cases model what a surgeon actually builds with interrupted sutures:
the smaller end is dilated, the larger end gathered by unequal bites, and the suture
line narrows the lumen (see make_cases.real and STUDY_3_SUTURED_ANASTOMOSIS.md).

Usage (after paraview_post.py):  python3 scripts/compare_real.py
Writes results/real.md and results/img/step5_real_*.png
"""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import analyze as a
import compare_smooth as cs
import make_cases as mc
import verify_length_rule as v

MU = 0.0035
SSR_PLATELET = 1000.0    # shear rate above which platelets activate directly [1/s] (Wain 2014)

# realistic case -> (sudden-step twin, 7 deg taper twin)
TWINS = {
    "step5_real_D2-1.0mm": ("step1_direct_D2-1.0mm", None),
    "step5_real_D2-1.5mm": ("step1_direct_D2-1.5mm", "step5_direct_D2-1.5mm"),
    "step5_real_D2-2.0mm": ("step1_direct_D2-2.0mm", "step5_direct_D2-2.0mm"),
    "step5_real_graft_D2-2.0mm_L5mm": ("step2_graft_D2-2.0mm_L5mm", "step5_graft_D2-2.0mm_L5mm"),
    "step5_real_graft_D2-3.0mm_L5mm": ("step2_graft_D2-3.0mm_L5mm", "step5_graft_D2-3.0mm_L5mm"),
}
VARIANTS = {
    "step5_real_graft_D2-2.0mm_L5mm": "base: dilation 1.15, waist 15 %, gather 0.5 mm",
    "step5_real_graft_D2-2.0mm_L5mm_nowaist": "no waist (dilation and gather only)",
    "step5_real_graft_D2-2.0mm_L5mm_waist25": "waist 25 %",
    "step5_real_graft_D2-2.0mm_L5mm_nodil": "no dilation of the smaller end",
    "step5_real_graft_D2-2.0mm_L5mm_gather1": "gather over 1 mm instead of 0.5 mm",
}
# graft length sweep, 1 -> 1.41 -> 2 mm: sutured case -> (length [mm], sudden-step twin)
LENGTHS = {
    "step5_real_graft_D2-2.0mm_L2.5mm": (2.5, "step2_graft_D2-2.0mm_L2.5mm"),
    "step5_real_graft_D2-2.0mm_L3.5mm": (3.5, None),
    "step5_real_graft_D2-2.0mm_L5mm": (5.0, "step2_graft_D2-2.0mm_L5mm"),
    "step5_real_graft_D2-2.0mm_L10mm": (10.0, "step2_graft_D2-2.0mm_L10mm"),
}
L_MIN = 2.5   # 0.14 * Re_peak * (D3 - D1) for 1 -> 1.41 -> 2 mm (Study 1)

NAMES = {
    "step5_real_D2-1.0mm": "1 → 1 mm (suture line only)",
    "step5_real_D2-1.5mm": "Direct 1 → 1.5 mm",
    "step5_real_D2-2.0mm": "Direct 1 → 2 mm",
    "step5_real_graft_D2-2.0mm_L5mm": "Graft 1.41 mm × 5 mm, 1 → 2 mm",
    "step5_real_graft_D2-3.0mm_L5mm": "Graft 1.73 mm × 5 mm, 1 → 3 mm",
}


def peak_shear(case):
    """Max wall shear stress at peak systole [Pa] and the matching shear rate [1/s]."""
    pk = a.load(case, "peak")
    lat = a.lateral(pk, a.pieces(case))
    w = np.linalg.norm(pk["wallShearStress"][lat], axis=1).max()
    return w, w / MU


def metrics(c):
    row, prof = a.case_metrics(c)
    row["min_ratio"] = cs.min_shear_ratio(c)
    row["peak_wss"], row["peak_ssr"] = peak_shear(c)
    return row, prof


def main():
    finished = lambda c: (a.RUN / c / "log.pimpleFoam").exists() and \
        "\nEnd" in (a.RUN / c / "log.pimpleFoam").read_text(errors="ignore")
    have = lambda c: c and finished(c) and (a.DATA / f"{c}_wall_mean.csv").exists()
    m, prof = {}, {}
    for c in set(TWINS) | set(VARIANTS) | {t for pair in TWINS.values() for t in pair if t} \
            | set(LENGTHS) | {t for _, t in LENGTHS.values() if t}:
        if have(c):
            m[c], prof[c] = metrics(c)

    f = lambda c, k, fmt: f"{m[c][k]:{fmt}}" if c in m else "-"
    md = ["## Sutured geometry vs sudden step vs 7° taper", "",
          "Values: sudden step / 7° taper / sutured. Peak WSS and shear rate are the highest values on the "
          "wall at peak systole; a shear rate above 1000 1/s activates platelets directly (Wain 2014).", "",
          "| Case | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | Max RRT [1/Pa] | Min shear ratio "
          "| Peak WSS [Pa] | Peak shear rate [1/s] |",
          "|---|---|---|---|---|---|---|---|"]
    for c, (s, t) in TWINS.items():
        cells = [" / ".join(f(x, k, fmt) for x in (s, t, c)) for k, fmt in
                 (("recirc_mm", ".2f"), ("osi_len_mm", ".2f"), ("max_osi", ".2f"), ("max_rrt", ".0f"),
                  ("min_ratio", ".2f"), ("peak_wss", ".1f"), ("peak_ssr", ".0f"))]
        md.append(f"| {NAMES[c]} | " + " | ".join(cells) + " |")

    md += ["", "## Sensitivity: graft 1.41 mm × 5 mm, 1 → 2 mm, sutured", "",
           "| Variant | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | Max RRT [1/Pa] | Min shear ratio "
           "| Peak WSS [Pa] | Peak shear rate [1/s] |",
           "|---|---|---|---|---|---|---|---|"]
    for c, txt in VARIANTS.items():
        md.append(f"| {txt} | {f(c, 'recirc_mm', '.2f')} | {f(c, 'osi_len_mm', '.2f')} | {f(c, 'max_osi', '.2f')} "
                  f"| {f(c, 'max_rrt', '.0f')} | {f(c, 'min_ratio', '.2f')} | {f(c, 'peak_wss', '.1f')} "
                  f"| {f(c, 'peak_ssr', '.0f')} |")

    md += ["", "## Graft length: graft 1.41 mm, 1 → 2 mm, sutured", "",
           f"Values: sudden steps (Study 1) / sutured. L_min = 0.14·Re_peak·(D3 − D1) = {L_MIN} mm. "
           "Recovery: distance from the end of the first sutured transition until the time-averaged wall "
           "shear stays within 10 % of the Poiseuille value of the graft (as in Study 1); "
           "'-' where the graft is too short for the flow to settle before the second suture.", "",
           "| Graft length L [mm] | L / L_min | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI "
           "| Max RRT [1/Pa] | Min shear ratio | Recovery after the 1st suture [mm] |",
           "|---|---|---|---|---|---|---|---|"]
    for c, (L, t) in LENGTHS.items():
        cells = [" / ".join(f(x, k, fmt) for x in (t, c)) for k, fmt in
                 (("recirc_mm", ".2f"), ("osi_len_mm", ".2f"), ("max_osi", ".2f"), ("max_rrt", ".0f"),
                  ("min_ratio", ".2f"))]
        md.append(f"| {L:g} | {L / L_MIN:.1f} | " + " | ".join(cells) + f" | {recovery(t)} / {recovery(c)} |")
    (a.RES / "real.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    plot_geometry()
    plot_profiles(prof)


def recovery(case):
    """Recovery length after the first suture line [mm], or '-'."""
    if not case or not (a.DATA / f"{case}_wall_mean.csv").exists():
        return "-"
    pts = v.recovery_points(case)
    return f"{pts[0][-1]:.2f}" if pts and pts[0][-1] is not None else "-"


def radius_profile(case, x):
    return a.wall_radius(x, a.pieces(case))


def plot_geometry():
    """Wall radius of the three geometries around the first suture line of the 1 -> 2 mm graft."""
    fig, ax = plt.subplots(figsize=(12, 3.6))
    x = np.linspace(2, 13, 3000)
    for c, lab, st in (("step2_graft_D2-2.0mm_L5mm", "sudden steps (Study 1)", "--"),
                       ("step5_graft_D2-2.0mm_L5mm", "7° tapers (wedge excision)", "-."),
                       ("step5_real_graft_D2-2.0mm_L5mm", "sutured (dilation, waist, gathered end)", "-")):
        if (a.RUN / c / "system" / "blockMeshDict").exists():
            r = radius_profile(c, x)
            ax.plot(x - 5, r, st, lw=2, label=lab)
            ax.plot(x - 5, -r, st, lw=2, color=ax.lines[-1].get_color())
    ax.axhline(0, color="grey", lw=0.6)
    ax.set_xlabel("Distance from the first suture line [mm]")
    ax.set_ylabel("Radius [mm]")
    ax.set_title("Graft 1.41 mm × 5 mm between a 1 mm donor and a 2 mm recipient: lumen shape")
    ax.set_aspect("equal")
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(a.IMG / "step5_real_geometry.png", dpi=130)
    plt.close(fig)


def plot_profiles(prof):
    sets = [("Direct 1 → 2 mm", ["step1_direct_D2-2.0mm", "step5_direct_D2-2.0mm", "step5_real_D2-2.0mm"]),
            ("Graft 1.41 mm × 5 mm, 1 → 2 mm", ["step2_graft_D2-2.0mm_L5mm", "step5_graft_D2-2.0mm_L5mm",
                                                "step5_real_graft_D2-2.0mm_L5mm"])]
    style = {"step1": ("--", "sudden step"), "step2": ("--", "sudden steps"),
             "step5_real": ("-", "sutured"), "step5": ("-.", "7° taper")}
    fig, ax = plt.subplots(2, 2, figsize=(14, 7), sharex=True)
    for j, (title, cases) in enumerate(sets):
        for c in cases:
            if c not in prof:
                continue
            ls, lab = next(v for k, v in style.items() if c.startswith(k))
            x, tawss, osi, _, _ = prof[c]
            ax[0, j].semilogy(x - 5, tawss, ls, label=lab)
            ax[1, j].plot(x - 5, osi, ls)
        ax[0, j].axhline(0.4, color="k", lw=0.8, ls=":")
        ax[0, j].set_title(title)
        ax[0, j].legend(fontsize=8, loc="upper right")
        ax[1, j].set_xlabel("Distance from the first suture line [mm]")
        for aa in ax[:, j]:
            aa.grid(alpha=0.3)
            aa.axvline(0, color="grey", lw=0.8)
    ax[0, 0].set_ylabel("TAWSS [Pa]")
    ax[1, 0].set_ylabel("OSI [-]")
    ax[1, 0].set_xlim(-3, 15)
    fig.tight_layout()
    fig.savefig(a.IMG / "step5_real_wall_profiles.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
