#!/usr/bin/env python3
"""Step 5: smooth transitions (tapers) versus sudden steps at the suture lines.

Every step5_* case is compared with the sudden-step case of the same geometry
(steps 1 to 4). Recovery lengths after a taper are measured from the END of
the taper and compared with the sudden-step formula 0.07 * Re_peak * (D_down - D_up).

Usage (after paraview_post.py):  python3 scripts/compare_smooth.py
Writes results/smooth.md and results/img/step5_*.png
"""
import math
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import analyze as a
import verify_length_rule as v

C = 0.07          # sudden-step recovery = C * Re_peak * (D_down - D_up)


def sudden_twin(case):
    """Sudden-step case with the same sections (None if it was not simulated)."""
    rest = re.sub(r"_(a[\d.]+|cos)$", "", case[len("step5_"):])   # angle / shape variants
    for name in (f"step1_{rest}", f"step2_{rest}", f"step3_{rest}", f"step4_{rest}"):
        if (a.DATA / f"{name}_wall_mean.csv").exists():
            return name
    return None


def total_recovery(case):
    pts = v.recovery_points(case)
    recs = [p[5] for p in pts]
    return sum(recs) if recs and all(r is not None for r in recs) else float("nan")


def min_shear_ratio(case):
    """Lowest time-averaged wall shear relative to the local Poiseuille value
    4*mu*Q/(pi*R(x)^3); 1 = undisturbed, about 0 = flow separates."""
    pcs, x, tau, _ = v.wall(case)
    tp = 4 * v.MU * v.q_mean(case) / (math.pi * (a.wall_radius(x, pcs) / 1e3) ** 3)
    m = (x > 1) & (x < sum(p[0] for p in pcs) - 1)
    return float((tau / tp)[m].min())


def half_angle(case):
    """Half-angle of the first widening [deg]; 90 for a sudden step."""
    t = next((p for p in a.pieces(case) if p[3] != "cyl"), None)
    return 90.0 if t is None else math.degrees(math.atan((t[2] - t[1]) / 2 / t[0]))


def taper_lengths(case):
    return [p[0] for p in a.pieces(case) if p[3] != "cyl"]


def pct(new, old):
    return f"{(new / old - 1) * 100:+.0f} %" if old > 1e-9 else "n/a"


def main():
    finished = lambda c: "\nEnd" in (a.RUN / c / "log.pimpleFoam").read_text(errors="ignore")
    cases = sorted(p.name for p in a.RUN.iterdir()
                   if p.name.startswith("step5") and not p.name.startswith("step5_real") and (a.DATA / f"{p.name}_wall_mean.csv").exists() and finished(p.name))
    m, prof = {}, {}
    for c in cases + [t for t in {sudden_twin(c) for c in cases} if t]:
        row, prof[c] = a.case_metrics(c)
        row["recovery_mm"] = total_recovery(c)
        row["min_ratio"] = min_shear_ratio(c)
        m[c] = row

    md = ["## Sudden step vs smooth taper (same sections)", "",
          "Values are sudden / smooth. Recovery is summed over all widenings and measured from the "
          "suture line (sudden) or from the end of the taper (smooth). Min shear ratio: lowest "
          "time-averaged wall shear divided by the local Poiseuille value (1 = undisturbed, "
          "near 0 = separated flow).", "",
          "| Case | Taper length(s) [mm] | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | "
          "Max RRT [1/Pa] | Min shear ratio | Recovery [mm] |",
          "|---|---|---|---|---|---|---|---|"]
    f2 = lambda k, s, r, fmt: (f"{s[k]:{fmt}} / " if s else "- / ") + f"{r[k]:{fmt}}"
    for c in cases:
        r, t = m[c], sudden_twin(c)
        s = m[t] if t else None
        tl = " + ".join(f"{x:g}" for x in taper_lengths(c))
        md.append(f"| {r['label']} | {tl} | {f2('recirc_mm', s, r, '.2f')} | {f2('osi_len_mm', s, r, '.2f')} "
                  f"| {f2('max_osi', s, r, '.2f')} | {f2('max_rrt', s, r, '.0f')} | {f2('min_ratio', s, r, '.2f')} "
                  f"| {f2('recovery_mm', s, r, '.2f')} |")

    # taper angle sweep, 1 -> 2 mm direct
    ang = sorted((half_angle(c), c) for c in m
                 if c.startswith(("step5_direct_D2-2.0mm", "step1_direct_D2-2.0mm")))
    md += ["", "## Taper angle, direct 1 → 2 mm (90° = sudden step)", "",
           "| Half-angle | Shape | Taper length [mm] | Recirculation [mm] | OSI > 0.1 wall length [mm] | Max OSI | "
           "Min shear ratio | Recovery after taper [mm] |",
           "|---|---|---|---|---|---|---|---|"]
    for an, c in ang:
        r = m[c]
        shape = "sudden" if an == 90 else ("S-curve" if c.endswith("_cos") else "linear")
        md.append(f"| {an:.3g}° | {shape} | {sum(taper_lengths(c)):g} | {r['recirc_mm']:.2f} | {r['osi_len_mm']:.2f} "
                  f"| {r['max_osi']:.2f} | {r['min_ratio']:.2f} | {r['recovery_mm']:.2f} |")

    # recovery after every taper vs the sudden-step formula
    md += ["", "## Recovery length after a taper (from the end of the taper)", "",
           "| Case | Widening | Taper half-angle | Re_peak upstream | Recovery after taper [mm] | "
           "Sudden-step formula 0.07·Re·ΔD [mm] | ratio |",
           "|---|---|---|---|---|---|---|"]
    rec_pts = []
    for c in cases:
        pcs = a.pieces(c)
        tapers = {round(p[1], 3): p for p in pcs if p[3] != "cyl"}
        for _, du, dd, h, re_, rec in v.recovery_points(c):
            if rec is None:
                continue
            tp = tapers[round(du, 3)]
            hang = math.degrees(math.atan(h / tp[0]))
            f = C * re_ * (dd - du)
            rec_pts.append((c, du, dd, hang, tp[3], re_, rec, f))
            md.append(f"| {a.label(c)} | {du:g} → {dd:g} mm | {hang:.3g}°{' S' if tp[3] == 'cosine' else ''} "
                      f"| {re_:.0f} | {rec:.2f} | {f:.2f} | {rec / f:.2f} |")

    # graft length sweep
    md += ["", "## Graft length sweep (L = cylindrical graft length between the tapers)", "",
           "| Graft | Taper half-angle | L [mm] | L / sudden-step recovery | Recirculation [mm] sudden / smooth | "
           "OSI > 0.1 wall length [mm] sudden / smooth |",
           "|---|---|---|---|---|---|"]
    fams = {}
    for c in cases:
        secs = a.sections(c)
        if len(secs) == 3 and (c.startswith("step5_graft")):
            d3, L, d2 = secs[1][1], secs[1][0], secs[2][1]
            fams.setdefault((d3, d2, round(half_angle(c))), []).append((L, c))
    re1 = 4 * a.Q_MEAN * v.PEAK_OVER_MEAN / (math.pi * v.NU * 1e-3)
    for (d3, d2, an), lst in sorted(fams.items()):
        rec_s = C * re1 * (d3 - 1)
        for L, c in sorted(lst):
            t = sudden_twin(c)
            s = f"{m[t]['recirc_mm']:.2f}" if t else "-"
            so = f"{m[t]['osi_len_mm']:.2f}" if t else "-"
            md.append(f"| 1 → {d3:g} → {d2:g} mm | {an}° | {L:g} | {L / rec_s:.2f} | {s} / {m[c]['recirc_mm']:.2f} "
                      f"| {so} / {m[c]['osi_len_mm']:.2f} |")

    # graft diameter sweep, 1 -> 2 mm (D3 = 1 is the direct suture)
    md += ["", "## Graft diameter sweep, 1 → 2 mm (D3 = 1 is the direct suture)", "",
           "| Taper half-angle | D3 [mm] | Recirculation [mm] sudden / smooth | OSI > 0.1 wall length [mm] sudden / smooth | "
           "Min shear ratio sudden / smooth | Total taper length [mm] |",
           "|---|---|---|---|---|---|"]
    sweep = {}
    for an, suf in ((7, ""), (20, "_a20")):
        d3c = {1.0: "step5_direct_D2-2.0mm", 1.41: "step5_graft_D2-2.0mm_L5mm",
               1.3: "step5_d3_D2-2.0mm_D3-1.3mm", 1.55: "step5_d3_D2-2.0mm_D3-1.55mm"}
        for d3, c in sorted(d3c.items()):
            c += suf
            if c not in m:
                continue
            t = sudden_twin(c)
            sweep.setdefault(an, []).append((d3, m[t], m[c]))
            md.append(f"| {an}° | {d3:g} | {m[t]['recirc_mm']:.2f} / {m[c]['recirc_mm']:.2f} "
                      f"| {m[t]['osi_len_mm']:.2f} / {m[c]['osi_len_mm']:.2f} "
                      f"| {m[t]['min_ratio']:.2f} / {m[c]['min_ratio']:.2f} | {sum(taper_lengths(c)):.2f} |")

    # full metrics, like results/metrics.md
    md += ["", "## All smooth cases", "",
           "| Case | Recirculation length at peak systole [mm] | Wall length with OSI > 0.1 [mm] | Max OSI [-] | "
           "TAWSS in recipient [Pa] | RRT in recipient [1/Pa] | Max RRT [1/Pa] |",
           "|---|---|---|---|---|---|---|"]
    for c in cases:
        r = m[c]
        md.append(f"| {r['label']} | {r['recirc_mm']:.2f} | {r['osi_len_mm']:.2f} | {r['max_osi']:.2f} | {r['tawss_recipient']:.3f} "
                  f"| {r['rrt_recipient']:.1f} | {r['max_rrt']:.0f} |")
    (a.RES / "smooth.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))

    plot_profiles(prof)
    plot_bars(cases, m)
    plot_sweeps(fams, m, sweep, ang)


def plot_profiles(prof):
    sets = [("1 → 2 mm, direct suture", ["step1_direct_D2-2.0mm", "step5_direct_D2-2.0mm_a20",
                                         "step5_direct_D2-2.0mm", "step5_direct_D2-2.0mm_cos",
                                         "step5_direct_D2-2.0mm_a3.5"]),
            ("1 → 2 mm, graft 1.41 mm × 5 mm", ["step1_direct_D2-2.0mm", "step2_graft_D2-2.0mm_L5mm",
                                                "step5_graft_D2-2.0mm_L5mm"])]
    fig, ax = plt.subplots(2, 2, figsize=(14, 7), sharex=True)
    for j, (title, cs) in enumerate(sets):
        for c in cs:
            if c not in prof:
                continue
            x, tawss, osi, _, secs = prof[c]
            x0 = secs[0][0]
            ls = "--" if not c.startswith("step5") else "-"
            ax[0, j].semilogy(x - x0, tawss, ls, label=a.label(c))
            ax[1, j].plot(x - x0, osi, ls)
        ax[0, j].axhline(0.4, color="k", lw=0.8, ls=":")
        ax[0, j].set_title(title)
        ax[0, j].legend(fontsize=8, loc="upper right")
        ax[1, j].set_xlabel("Distance from the first suture line / taper start [mm]")
        for aa in ax[:, j]:
            aa.grid(alpha=0.3)
            aa.axvline(0, color="grey", lw=0.8)
    ax[0, 0].set_ylabel("TAWSS [Pa]")
    ax[1, 0].set_ylabel("OSI [-]")
    ax[1, 0].set_xlim(-3, 20)
    fig.suptitle("Dashed: sudden step, solid: smooth taper")
    fig.tight_layout()
    fig.savefig(a.IMG / "step5_wall_profiles.png", dpi=120)
    plt.close(fig)


def plot_bars(cases, m):
    # one row per geometry: the 7 deg linear tapers, plus the 20 deg direct 1 -> 2 mm case
    keep = [c for c in cases if sudden_twin(c) and (abs(half_angle(c) - 7) < 0.5 and not c.endswith("_cos")
                                                    or c == "step5_direct_D2-2.0mm_a20")]
    pairs = [(c, sudden_twin(c)) for c in sorted(keep, key=lambda c: (a.sections(c)[-1][1], len(a.sections(c)), c))]
    labels = [m[c]["label"].replace(", ", "\n", 1) for c, _ in pairs]
    y = np.arange(len(pairs))
    fig, ax = plt.subplots(1, 2, figsize=(14, 0.45 * len(pairs) + 2))
    for aa, key, t in zip(ax, ("recirc_mm", "osi_len_mm"),
                          ("Recirculation length at peak systole [mm]", "Wall length with OSI > 0.1 [mm]")):
        aa.barh(y - 0.2, [m[s][key] for _, s in pairs], 0.4, color="tab:grey", label="sudden step")
        aa.barh(y + 0.2, [m[c][key] for c, _ in pairs], 0.4, color="tab:green", label="smooth taper")
        aa.set_yticks(y)
        aa.set_yticklabels(labels, fontsize=7)
        aa.invert_yaxis()
        aa.set_title(t + "\n(lower = better)", fontsize=10)
        aa.grid(axis="x", alpha=0.3)
    ax[1].set_yticklabels([])
    ax[0].legend(fontsize=9, loc="lower right")
    fig.tight_layout()
    fig.savefig(a.IMG / "step5_comparison.png", dpi=120)
    plt.close(fig)


def plot_sweeps(fams, m, sweep, ang):
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.8))
    lin = [(an, c) for an, c in ang if not c.endswith("_cos")]
    xs = [an for an, _ in lin]
    ax[0].plot(xs, [m[c]["recirc_mm"] for _, c in lin], "s-", label="recirculation [mm]")
    ax[0].plot(xs, [m[c]["osi_len_mm"] for _, c in lin], "^-", label="OSI > 0.1 wall length [mm]")
    ax[0].plot(xs, [m[c]["min_ratio"] for _, c in lin], "o--", color="tab:green",
               label="min shear ratio [-] (1 = undisturbed)")
    cos = [(an, c) for an, c in ang if c.endswith("_cos")]
    if cos:
        ax[0].plot([cos[0][0]], [m[cos[0][1]]["min_ratio"]], "*", ms=12, color="tab:purple", label="S-curve taper, min shear ratio")
    ax[0].set_xscale("log")
    ax[0].set_xticks([3.5, 7, 10, 14, 20, 90])
    ax[0].set_xticklabels(["3.5°", "7°", "10°", "14°", "20°", "sudden"])
    ax[0].set_xlabel("taper half-angle")
    ax[0].set_title("Direct 1 → 2 mm: effect of the taper angle")
    ax[0].legend(fontsize=8)
    ax[0].grid(alpha=0.3)

    for (d3, d2, an), lst in sorted(fams.items()):
        lst = sorted(lst)
        Ls = [L for L, _ in lst]
        ax[1].plot(Ls, [m[c]["recirc_mm"] for _, c in lst], "s-", label=f"recirculation, {an}° taper, 1→{d3:g}→{d2:g}")
        ax[1].plot(Ls, [m[c]["osi_len_mm"] for _, c in lst], "o-", label=f"OSI > 0.1, {an}° taper, 1→{d3:g}→{d2:g}")
    for (d3, d2), names in {(1.41, 2.0): ["step3_graft_D2-2.0mm_L0.6mm", "step3_graft_D2-2.0mm_L1.2mm",
                                          "step2_graft_D2-2.0mm_L2.5mm", "step2_graft_D2-2.0mm_L5mm",
                                          "step2_graft_D2-2.0mm_L10mm"]}.items():
        tw = [(a.sections(t)[1][0], t) for t in names if t in m]
        ax[1].plot([L for L, _ in tw], [m[t]["recirc_mm"] for _, t in tw], "s:", color="grey",
                   label=f"recirculation, sudden, 1→{d3:g}→{d2:g}")
        ax[1].plot([L for L, _ in tw], [m[t]["osi_len_mm"] for _, t in tw], "o:", color="grey",
                   label=f"OSI > 0.1, sudden, 1→{d3:g}→{d2:g}")
        lmin = 0.14 * 44 * (d3 - 1)
        ax[1].axvline(lmin, color="k", ls=":", lw=0.8)
        ax[1].text(lmin * 1.03, 0.6, f"sudden-step\nL_min {lmin:.1f} mm", fontsize=7, transform=ax[1].get_xaxis_transform())
    ax[1].set_xscale("log")
    ax[1].set_xlabel("graft length L [mm]")
    ax[1].set_ylabel("[mm]  (lower = better)")
    ax[1].set_title("Effect of graft length")
    ax[1].legend(fontsize=7)
    ax[1].grid(alpha=0.3)

    for i, (an, sw) in enumerate(sorted(sweep.items())):
        d3s = [s[0] for s in sw]
        for key, mk, name in (("recirc_mm", "s", "recirculation"), ("osi_len_mm", "^", "OSI > 0.1 length")):
            ax[2].plot(d3s, [s[2][key] for s in sw], mk + "-", label=f"{name}, {an}° taper")
            if i == 0:
                ax[2].plot(d3s, [s[1][key] for s in sw], mk + ":", color="grey", label=f"{name}, sudden")
    ax[2].axvline(math.sqrt(2), color="tab:red", ls=":")
    ax[2].set_xlabel("graft diameter D3 [mm] (1 = direct suture)")
    ax[2].set_ylabel("[mm]  (lower = better)")
    ax[2].set_title("Graft diameter sweep, 1 → 2 mm")
    ax[2].legend(fontsize=8)
    ax[2].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(a.IMG / "step5_sweeps.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
