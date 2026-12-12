#!/usr/bin/env python3
"""Study 5: tables and graphs of the metrics against donor diameter (Series B) and against
Re_peak (Series A), the length-rule check and the "no graft needed" boundary.

Usage (after analyze_study5.py):  python3 study5/compare_scale.py
Writes study5/results/scale.md and study5/results/img/scale_*.png
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
IMG = RES / "img"
KINDS = [("step", "Sudden step"), ("graft", "Graft √(D1·D2), rule length"), ("taper", "7° taper"),
         ("sut", "Sutured direct"), ("sutgraft", "Sutured graft")]
DIAMS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
X_BAND = (5, 15, 30)        # backflow above the creeping value [%]
OSI_LIMIT = 0.1             # OSI > 0.1 length limit [D1]


def load():
    rows = {}
    for r in csv.DictReader(open(RES / "metrics.csv")):
        rows[r["case"]] = {k: (float(v) if v not in ("", "True", "False") and k not in ("case", "solver") else v)
                           for k, v in r.items()}
    return rows


def bcase(R, d, kind, high=False):
    """Series B case; at 1 mm the step and graft are the Series A points at Re_peak 24.4."""
    name = f"b_d{d:g}{'_high' if high else ''}_{kind}"
    if name in R:
        return R[name]
    if d == 1.0 and not high:
        return R.get({"step": "a_step2_re24.4", "graft": "a_graft_re24.4_L1.67"}.get(kind, ""))
    return None


def back(r, kind):
    """Backflow at peak flow [D1]: last reattachment point behind a sharp step, total reversed
    wall length where the wall is curved (taper, sutured)."""
    return r["xr_last"] if kind in ("step", "graft") else r["backflow_sum"]


def verdict(bf, osi, creep):
    if bf <= 1e-9 and osi <= 1e-9:
        return "none"
    if osi >= OSI_LIMIT - 1e-9:
        return "disturbed"
    return "borderline" if (creep is None or bf > 1.15 * creep or osi > 0) else "plateau"


def crossing(xs, ys, level):
    """First x where ys rises through level (linear interpolation)."""
    for (x0, y0), (x1, y1) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if y0 < level <= y1:
            return x0 + (level - y0) * (x1 - x0) / (y1 - y0)
    return None


def table_b(R, high=False):
    ds = [d for d in DIAMS if bcase(R, d, "step", high)]
    out = ["| D1 [mm] | Re_peak | " + " | ".join(lbl for _, lbl in KINDS) + " |", "|---|---|" + "---|" * len(KINDS)]
    for d in ds:
        cells = []
        for kind, _ in KINDS:
            r = bcase(R, d, kind, high)
            cells.append("n/a" if r is None else f"{back(r, kind):.2f} / {r['osi_len_0.1']:.2f}")
        out.append(f"| {d:g} | {bcase(R, d, 'step', high)['re_peak']:.3g} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def table_um(R):
    out = ["| D1 [mm] | Sudden step: backflow [µm] | OSI > 0.1 [µm] | Sutured direct: backflow [µm] | OSI > 0.1 [µm] | "
           "Suture-line peak shear rate [1/s] | Pressure drop, sutured direct / sutured graft [Pa] |", "|---|---|---|---|---|---|---|"]
    for d in DIAMS:
        s, u, g = bcase(R, d, "step"), bcase(R, d, "sut"), bcase(R, d, "sutgraft")
        out.append(f"| {d:g} | {back(s, 'step') * d * 1e3:.0f} | {s['osi_len_0.1'] * d * 1e3:.0f} | "
                   f"{back(u, 'sut') * d * 1e3:.0f} | {u['osi_len_0.1'] * d * 1e3:.0f} | {u['peak_shear_rate']:.0f} | "
                   f"{u['dp_pa']:.1f} / {g['dp_pa']:.1f} |")
    return "\n".join(out)


def table_a(R):
    res = (0.42, 1, 3, 7.2, 13, 24.4, 44)
    out = ["| Re_peak | Step 1 → 2: backflow / OSI / recovery [D1] | Step 1 → 1.41: backflow / OSI / recovery [D1] | "
           "Graft 1.41 (long), second step: backflow / OSI [D1] |", "|---|---|---|---|"]
    for re in res:
        s2, s1 = R[f"a_step2_re{re:g}"], R[f"a_step141_re{re:g}"]
        gs = sorted((r for n, r in R.items() if n.startswith(f"a_graft_re{re:g}_L")), key=lambda r: -float(r["case"].split("_L")[1]))
        g = gs[0]
        out.append(f"| {re:g} | {s2['xr_last']:.2f} / {s2['osi_len_0.1']:.2f} / {s2['recovery']:.2f} | "
                   f"{s1['xr_last']:.2f} / {s1['osi_len_0.1']:.2f} / {s1['recovery']:.2f} | "
                   f"{g['xr_last']:.2f} / {g['osi_len_0.1']:.2f} |")
    return "\n".join(out)


def length_rule(R):
    """Deviation of the last reattachment point from the longest graft, per graft length."""
    out = ["| Series | D1 [mm] | Re_peak | Rule length 0.14·Re·(D3−D1), floor 0.5 [D1] | Graft length [D1] | "
           "Reattachment after the graft [D1] | Deviation from the longest graft |", "|---|---|---|---|---|---|---|"]
    pts = []
    groups = [("A", 1.0, re, sorted(((float(n.split("_L")[1]), r) for n, r in R.items() if n.startswith(f"a_graft_re{re:g}_L"))))
              for re in (1, 13, 24.4, 44)]
    for d in (0.7, 0.9):
        base = R[f"b_d{d:g}_graft"]
        rule = max(0.5, 0.14 * base["re_peak"] * 0.41)
        groups.append(("B", d, base["re_peak"], [(round(rule, 2), base), (round(1.2 * rule, 2), R[f"b_d{d:g}_graft_x1.2"]),
                                                  (round(1.5 * rule, 2), R[f"b_d{d:g}_graft_x1.5"]), (6.0, R[f"b_d{d:g}_graft_long"])]))
    for series, d, re, lst in groups:
        ref = lst[-1][1]["xr_last"]
        rule = max(0.5, 0.14 * re * 0.41)
        for L, r in lst:
            dev = 100 * (r["xr_last"] / ref - 1)
            out.append(f"| {series} | {d:g} | {re:.3g} | {rule:.2f} | {L:g} | {r['xr_last']:.3f} | {dev:+.1f} % |")
            pts.append((series, re, L / rule, dev))
    return "\n".join(out), pts


def twins(R):
    out = ["| Re_peak | 1 mm (Series A) | Small diameter (Series B) | Womersley number, 1 mm / small | "
           "Backflow [D1], 1 mm / small | Difference |", "|---|---|---|---|---|---|"]
    for a_name, b_name in (("a_step2_re0.42", "b_d0.1_step"), ("a_step2_re7.2", "b_d0.5_step"), ("a_step2_re13", "b_d0.7_step"),
                           ("a_step2_re13", "b_d0.5_high_step")):
        a, b = R[a_name], R[b_name]
        out.append(f"| {b['re_peak']:.3g} | `{a_name}` | `{b_name}` | {a['alpha']:.2f} / {b['alpha']:.2f} | "
                   f"{a['xr_last']:.3f} / {b['xr_last']:.3f} | {100 * (b['xr_last'] / a['xr_last'] - 1):+.0f} % |")
    return "\n".join(out)


def boundaries(R):
    ds = list(DIAMS)
    step = [back(bcase(R, d, "step"), "step") for d in ds]
    creep = step[0]
    out = [f"Creeping-flow backflow of the sudden step (0.1 mm): {creep:.3f} D1.", "",
           "| Criterion | Sudden step | Sutured direct |", "|---|---|---|"]
    for x in X_BAND:
        c = crossing(ds, step, creep * (1 + x / 100))
        out.append(f"| Backflow more than {x} % above the creeping value | from {c:.2f} mm | not applicable (no backflow below 0.7 mm) |")
    osi_s = crossing(ds, [bcase(R, d, "step")["osi_len_0.1"] for d in ds], OSI_LIMIT)
    osi_u = crossing(ds, [bcase(R, d, "sut")["osi_len_0.1"] for d in ds], OSI_LIMIT)
    bf_u = next(d for d in ds if back(bcase(R, d, "sut"), "sut") > 0)
    out.append(f"| OSI > 0.1 length reaches 0.1 D1 | from {osi_s:.2f} mm | from {osi_u:.2f} mm |")
    out.append(f"| First backflow at peak flow | at every diameter | at {bf_u:g} mm (none at {bf_u - 0.1:g} mm) |")
    return "\n".join(out)


def figures(R, pts):
    IMG.mkdir(exist_ok=True)
    col = dict(step="#c0392b", graft="#2471a3", taper="#1e8449", sut="#b9770e", sutgraft="#6c3483")
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    for kind, lbl in KINDS:
        ds = [d for d in DIAMS if bcase(R, d, kind)]
        ax[0].plot(ds, [back(bcase(R, d, kind), kind) for d in ds], "o-", color=col[kind], label=lbl)
        ax[1].plot(ds, [bcase(R, d, kind)["osi_len_0.1"] for d in ds], "o-", color=col[kind], label=lbl)
        ax[2].plot(ds, [bcase(R, d, kind)["peak_shear_rate"] for d in ds], "o-", color=col[kind], label=lbl)
    ax[1].axhline(OSI_LIMIT, color="gray", ls="--", lw=1)
    ax[2].axhline(1000, color="gray", ls="--", lw=1)
    for a, t in zip(ax, ("Backflow at peak flow [D1]", "Wall length with OSI > 0.1 [D1]", "Peak wall shear rate [1/s]")):
        a.set_xlabel("Donor diameter D1 [mm]"); a.set_title(t); a.grid(alpha=0.3)
    ax[0].legend(fontsize=8)
    fig.suptitle("Series B: 1 → 2 anastomosis against donor diameter (perforator pulse)")
    fig.tight_layout(); fig.savefig(IMG / "scale_diameter.png", dpi=130); plt.close(fig)

    res = (0.42, 1, 3, 7.2, 13, 24.4, 44)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
    for name, lbl, c in (("a_step2_re", "Step 1 → 2", col["step"]), ("a_step141_re", "Step 1 → 1.41", col["graft"])):
        ax[0].plot(res, [R[f"{name}{re:g}"]["xr_last"] for re in res], "o-", color=c, label=lbl + " (1 mm, Series A)")
        ax[1].plot(res, [R[f"{name}{re:g}"]["osi_len_0.1"] for re in res], "o-", color=c, label=lbl)
    ds = [d for d in DIAMS if f"b_d{d:g}_step" in R]
    ax[0].plot([R[f"b_d{d:g}_step"]["re_peak"] for d in ds], [R[f"b_d{d:g}_step"]["xr_last"] for d in ds], "s", mfc="none",
               color="k", label="Step 1 → 2, 0.1 to 0.9 mm (Series B)")
    ax[1].plot([R[f"b_d{d:g}_step"]["re_peak"] for d in ds], [R[f"b_d{d:g}_step"]["osi_len_0.1"] for d in ds], "s", mfc="none", color="k")
    for a, t in zip(ax, ("Backflow at peak flow [D1]", "Wall length with OSI > 0.1 [D1]")):
        a.set_xscale("log"); a.set_xlabel("Re_peak"); a.set_title(t); a.grid(alpha=0.3, which="both")
    ax[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(IMG / "scale_reynolds.png", dpi=130); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4.2))
    for series, mk in (("A", "o"), ("B", "s")):
        p = [q for q in pts if q[0] == series and q[2] < 6]
        sc = ax.scatter([q[2] for q in p], [q[3] for q in p], c=[q[1] for q in p], marker=mk, cmap="viridis", vmin=0, vmax=44,
                        label=f"Series {series}")
    ax.axhline(5, color="gray", ls="--", lw=1); ax.axvline(1, color="gray", ls=":", lw=1)
    ax.set_xlabel("Graft length / rule length"); ax.set_ylabel("Reattachment point above the long-graft value [%]")
    ax.set_xscale("log"); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
    fig.colorbar(sc, label="Re_peak")
    fig.tight_layout(); fig.savefig(IMG / "scale_length_rule.png", dpi=130); plt.close(fig)


def main():
    R = load()
    lr, pts = length_rule(R)
    figures(R, pts)
    md = ["# Study 5: results against diameter and Reynolds number", "",
          "Generated by `study5/compare_scale.py` from `study5/results/metrics.csv`. Lengths are in units of the donor",
          "diameter D1 unless a unit is given. Backflow is taken at peak flow: the last reattachment point behind a",
          "sharp step, and the total reversed wall length on tapers and sutured walls.", "",
          "## Series B, perforator pulse: backflow / wall length with OSI > 0.1 [D1]", "", table_b(R), "",
          "At 1 mm the step and graft columns are the Series A cases at Re_peak 24.4 (graft length 1.67 D1).", "",
          "## Series B, high-pulsatility pulse: backflow / wall length with OSI > 0.1 [D1]", "", table_b(R, True), "",
          "## Series B in micrometres, suture-line shear rate and pressure drop", "", table_um(R), "",
          "## \"No graft needed\" boundaries (perforator pulse, D2 = 2·D1)", "", boundaries(R), "",
          "## Series A: Re sweep at D1 = 1 mm", "", table_a(R), "",
          "## Length rule", "", lr, "",
          "## Twin pairs: same Re_peak, different diameter", "", twins(R), "",
          "## Graphs", "", "![Metrics against diameter](img/scale_diameter.png)", "",
          "![Metrics against Re_peak](img/scale_reynolds.png)", "", "![Length rule](img/scale_length_rule.png)", ""]
    (RES / "scale.md").write_text("\n".join(md))
    print((RES / "scale.md").read_text())


if __name__ == "__main__":
    main()
