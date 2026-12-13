#!/usr/bin/env python3
"""Study 5: tables and graphs of the metrics against donor diameter (Series B) and against
Re_peak (Series A), the "no graft needed" classes, the length-rule and D3 checks, the twin
pairs and the sensitivity cases.

Usage (after analyze_study5.py):  python3 study5/compare_scale.py
Writes study5/results/scale.md and study5/results/img/scale_*.png

Measures (all from analyze_study5.py, lengths in units of D1):
- backflow_peak: at peak flow; last reattachment point behind sharp steps, total reversed axial
  length on tapers and sutured walls. backflow_cycle_max: the largest value in the last heartbeat.
- osi_len_0.1: axial wall length with OSI > 0.1 (also 0.08 and 0.12).
- recovery: distance behind the last suture line until |cycle-mean shear vector| stays within
  10 % of the Poiseuille value.
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
IMG = RES / "img"
CASES = HERE / "cases"
KINDS = [("step", "Sudden step"), ("graft", "Graft √(D1·D2), rule length"), ("taper", "7° taper"),
         ("sut", "Sutured direct"), ("sutgraft", "Sutured graft")]
DIAMS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
RE_A = (0.42, 1, 3, 7.2, 13, 24.4, 44)
H2, H141 = 0.5, 0.205          # step heights of 1 -> 2 and 1 -> 1.41 [D1]
X_BAND = (5, 15, 30)            # backflow above the creeping value [%]
OSI_LIMIT = 0.1                 # OSI > 0.1 length limit [D1]
CREEP_BENCH = 0.529 * H2        # Oliveira 1998, ratio 2, Re 0.5: x_R/h = 0.529 (plan: "from the benchmark")
CELL_STEP = 0.025               # axial cell behind a refined step [D1]
CELL_SUT = 0.02                 # axial cell at the suture line, where the OSI zones of the sutured meshes lie [D1]
RE1 = {"perforator": 24.4, "high-pulsatility": 44.06}    # Re_peak at 1 mm with the anchor flow


def load():
    rows = {}
    for r in csv.DictReader(open(RES / "metrics.csv")):
        rows[r["case"]] = {k: (float(v) if k not in ("case", "solver") and v not in ("", "True", "False") else v)
                           for k, v in r.items()}
    return rows


def num(r, k):
    v = r.get(k, "") if r else ""
    return v if isinstance(v, float) else float("nan")


def bcase(R, d, kind, high=False):
    return R.get(f"b_d{d:g}{'_high' if high else ''}_{kind}")


def glen(name):
    """Graft length [D1] of a case, from its case.json."""
    secs = json.loads((CASES / name / "case.json").read_text())["sections"]
    cyl = [s for s in secs if s[0] != "taper"]
    return float(cyl[1][0]) if len(cyl) > 2 else float("nan")


def rule(re):
    return max(0.5, 0.14 * re * (2 ** 0.5 - 1))


def near(v, thr, cell):
    return abs(v - thr) <= max(0.05 * thr, cell)


def verdict_step(r, creep=CREEP_BENCH):
    """Plan section 9, sudden step: no graft needed when the backflow is at most 15 % above the
    creeping value AND the OSI > 0.1 length is below 0.1 D1; "borderline" when no metric clearly
    fails and one lies within the numerical tolerance (5 % or one cell) of its threshold. A clear
    fail of one metric gives "useful" even when the other is near its threshold."""
    bf, osi, thr = r["backflow_peak"], r["osi_len_0.1"], 1.15 * creep
    state = []
    for v, t in ((bf, thr), (osi, OSI_LIMIT)):
        state.append("near" if near(v, t, CELL_STEP) else ("pass" if v < t else "fail"))
    if "fail" in state:
        return "graft or taper useful"
    return "borderline" if "near" in state else "no graft needed"


def verdict_sut(direct):
    """Sutured (and tapered) direct joint, as applied in Study 5 (a stated deviation from the
    plan: set after the results were seen, the matched graft is not compared, the recovery length
    is not counted, and backflow alone never gives "useful"): no graft needed when the joint has
    no backflow at any of the 41 write instants and no OSI > 0.1 zone, so a graft has nothing to
    remove; graft useful when its OSI > 0.1 length is at or above 0.1 D1 beyond one cell;
    otherwise borderline (a backflow zone around peak flow, OSI zone absent or below the limit)."""
    osi, writes = direct["osi_len_0.1"], direct.get("backflow_writes", "")
    if writes == "":
        return "no data"
    if writes == 0 and direct["backflow_peak"] == 0 and osi == 0:
        return "no graft needed"
    if osi >= OSI_LIMIT and not near(osi, OSI_LIMIT, CELL_SUT):
        return "graft or taper useful"
    return "borderline"


def crossing(xs, ys, level):
    for (x0, y0), (x1, y1) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if y0 < level <= y1:
            return x0 + (level - y0) * (x1 - x0) / (y1 - y0)
    return None


def ds_of(R, kind, high=False):
    return [d for d in DIAMS if bcase(R, d, kind, high)]


# ------------------------------------------------------------------ tables
def table_b(R, high=False):
    out = ["| D1 [mm] | Re_peak | " + " | ".join(lbl for _, lbl in KINDS) + " |", "|---|---|" + "---|" * len(KINDS)]
    for d in ds_of(R, "sut", high):
        cells = []
        for kind, _ in KINDS:
            r = bcase(R, d, kind, high)
            cells.append("n/a" if r is None else f"{r['backflow_peak']:.2f} / {r['osi_len_0.1']:.2f}")
        out.append(f"| {d:g} | {bcase(R, d, 'sut', high)['re_peak']:.3g} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def table_sut(R, high=False):
    out = ["| D1 [mm] | Re_peak | Direct: backflow at peak / largest in the heartbeat [D1] | Write instants with backflow (of 41) | "
           "Direct: OSI length at 0.08 / 0.1 / 0.12 [D1] | Direct: recovery [D1] | Graft: backflow at peak / largest [D1] | "
           "Graft: OSI > 0.1 [D1] | Graft: recovery [D1] | Class |", "|---|---|---|---|---|---|---|---|---|---|"]
    for d in ds_of(R, "sut", high):
        u, g = bcase(R, d, "sut", high), bcase(R, d, "sutgraft", high)
        out.append(f"| {d:g} | {u['re_peak']:.3g} | {u['backflow_peak']:.2f} / {num(u, 'backflow_cycle_max'):.2f} | "
                   f"{num(u, 'backflow_writes'):.0f} | {u['osi_len_0.08']:.2f} / {u['osi_len_0.1']:.2f} / {u['osi_len_0.12']:.2f} | "
                   f"{u['recovery']:.2f} | {g['backflow_peak']:.2f} / {num(g, 'backflow_cycle_max'):.2f} | {g['osi_len_0.1']:.2f} | "
                   f"{g['recovery']:.2f} | {verdict_sut(u)} |")
    return "\n".join(out)


def table_ratio(R):
    """1 everywhere would be exact for a quasi-steady flow; the physical (Womersley) deviation is nil at 0.1 mm
    and about 0.957 to 1.067 at 1 mm, the rest is the time-step error of the solver setting."""
    kinds = ("step", "taper", "sut", "sutgraft")
    out = ["| D1 [mm] | Womersley number | " + " | ".join(dict(KINDS)[k] for k in kinds) + " |", "|---|---|" + "---|" * len(kinds)]
    for d in DIAMS:
        cs = [bcase(R, d, k) for k in kinds]
        if not any(cs):
            continue
        al = next(c["alpha"] for c in cs if c)
        out.append(f"| {d:g} | {al:.2f} | " + " | ".join(
            "n/a" if not c or np.isnan(num(c, "donor_ratio_min")) else f"{num(c, 'donor_ratio_min'):.3f} to {num(c, 'donor_ratio_max'):.3f}"
            for c in cs) + " |")
    return "\n".join(out)


def table_step(R, high=False):
    out = ["| D1 [mm] | Re_peak | Step: backflow at peak [D1] | Above the creeping value (benchmark 0.265 D1) | "
           "OSI length at 0.08 / 0.1 / 0.12 [D1] | Class | Graft (sharp): total reversed length [D1], step / graft |",
           "|---|---|---|---|---|---|---|"]
    for d in ds_of(R, "step", high):
        s, g = bcase(R, d, "step", high), bcase(R, d, "graft", high)
        out.append(f"| {d:g} | {s['re_peak']:.3g} | {s['backflow_peak']:.3f} | {100 * (s['backflow_peak'] / CREEP_BENCH - 1):+.0f} % | "
                   f"{s['osi_len_0.08']:.3f} / {s['osi_len_0.1']:.3f} / {s['osi_len_0.12']:.3f} | {verdict_step(s)} | "
                   f"{s['backflow_sum']:.2f} / {g['backflow_sum']:.2f} |")
    return "\n".join(out)


def table_um(R):
    out = ["| D1 [mm] | Sutured direct: backflow at peak [µm] | OSI > 0.1 [µm] | Peak shear rate at the suture line [1/s] | "
           "Donor's own Poiseuille value at peak flow [1/s] | Ratio | Sutured graft [1/s] | 7° taper [1/s] | "
           "Pressure drop over the model, sutured direct / sutured graft [Pa] |", "|---|---|---|---|---|---|---|---|---|"]
    for d in ds_of(R, "sut"):
        u, g, t = bcase(R, d, "sut"), bcase(R, d, "sutgraft"), bcase(R, d, "taper")
        out.append(f"| {d:g} | {u['backflow_peak'] * d * 1e3:.0f} | {u['osi_len_0.1'] * d * 1e3:.0f} | {u['peak_shear_rate']:.0f} | "
                   f"{u['donor_shear_rate']:.0f} | {u['peak_shear_rate'] / u['donor_shear_rate']:.2f} | {g['peak_shear_rate']:.0f} | "
                   f"{t['peak_shear_rate']:.0f} | {u['dp_pa']:.1f} / {g['dp_pa']:.1f} |")
    return "\n".join(out)


def boundaries(R):
    ds = ds_of(R, "step")
    step = [bcase(R, d, "step")["backflow_peak"] for d in ds]
    out = ["| Criterion (sudden step, perforator pulse) | Creeping value from the benchmark (0.265 D1) | "
           "Creeping value from the 0.1 mm case |", "|---|---|---|"]
    for x in X_BAND:
        cells = []
        for creep in (CREEP_BENCH, step[0]):
            c = crossing(ds, step, creep * (1 + x / 100))
            cells.append("no crossing in 0.1 to 1 mm" if c is None else f"about {c:.1f} mm ({c:.2f})")
        note = " (below one cell)" if x == 5 else ""
        out.append(f"| Backflow more than {x} % above the creeping value{note} | {cells[0]} | {cells[1]} |")
    osi_s = crossing(ds, [bcase(R, d, "step")["osi_len_0.1"] for d in ds], OSI_LIMIT)
    out.append(f"| OSI > 0.1 length reaches 0.1 D1 (one cell is 0.025 D1) | "
               f"{'no crossing' if osi_s is None else f'about {osi_s:.1f} mm'} | same |")
    return "\n".join(out)


def re_thresholds(R):
    """Re_peak brackets of the sutured direct joint, from the neighbouring simulated points."""
    out = {}
    for high in (False, True):
        ds = ds_of(R, "sut", high)
        rows = [(bcase(R, d, "sut", high)["re_peak"], verdict_sut(bcase(R, d, "sut", high))) for d in ds]
        none = max((re for re, v in rows if v == "no graft needed"), default=float("nan"))
        useful = min((re for re, v in rows if v == "graft or taper useful"), default=float("nan"))
        bord = [re for re, v in rows if v == "borderline"]
        out["high-pulsatility" if high else "perforator"] = (none, bord, useful)
    return out


def table_re(R):
    th = re_thresholds(R)
    out = ["| Pulse | No backflow at any write instant, no OSI zone: highest simulated Re_peak | Womersley number there | "
           "Borderline at Re_peak | Graft or taper useful: lowest simulated Re_peak |", "|---|---|---|---|---|"]
    for pulse, (none, bord, useful) in th.items():
        al = next((r["alpha"] for r in R.values() if r["case"].startswith("b_d") and r["case"].endswith("_sut")
                   and ("_high" in r["case"]) == (pulse != "perforator") and abs(r["re_peak"] - none) < 1e-9), float("nan"))
        out.append(f"| {pulse} | {none:.3g} | {al:.2f} | {', '.join(f'{b:.3g}' for b in bord) or 'none simulated'} | {useful:.3g} |")
    out += ["", "These are simulated points of Series B, not boundaries. The class rests on the backflow within the heartbeat, "
            "whose timing Re_peak alone does not carry. The 1 mm twin of the 0.6 mm case (same Re_peak 9.9, Womersley number 0.75) "
            "shows a backflow at one write instant with the production time step and none with T/16000, so at Re_peak 9.9 "
            "the two sizes agree once the time step is fine enough; at Re_peak 13 both are borderline with different timing "
            "(twin table).", "",
            "A Re_peak as a donor diameter [mm], for the flow law Q = k·0.024·D^n mL/s (k = 1 is the anchor of this "
            "study; digital arteries carry about 2 to 2.5 times more, plan section 11). This is arithmetic, valid for what "
            "Re_peak carries (backflow at peak, recovery length); for the class it is a hypothetical scenario, and for the "
            "high-pulsatility pulse only Re_peak 0.76, 13 and 36.5 were simulated:", "",
            "| Re_peak | Perforator pulse: n = 2.5 / 2.76 / 3, k = 1 | Perforator pulse, n = 2.76, k = 2 | "
            "High-pulsatility pulse: n = 2.5 / 2.76 / 3, k = 1 | High-pulsatility pulse, n = 2.76, k = 2 |", "|---|---|---|---|---|"]
    for re in (5, 7.2, 10, 13, 16, 20, 24):
        cells = []
        for pulse in ("perforator", "high-pulsatility"):
            cells.append(" / ".join(f"{(re / RE1[pulse]) ** (1 / (n - 1)):.2f}" for n in (2.5, 2.76, 3.0)))
            cells.append(f"{(re / (2 * RE1[pulse])) ** (1 / 1.76):.2f}")
        out.append(f"| {re:g} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def table_a(R):
    out = ["| Re_peak | Step 1 → 2: backflow / OSI > 0.1 / recovery [D1] | Step 1 → 1.41: backflow / OSI > 0.1 / recovery [D1] | "
           "Graft 1.41 (longest), second suture line: backflow / OSI > 0.1 [D1] |", "|---|---|---|---|"]
    for re in RE_A:
        s2, s1 = R.get(f"a_step2_re{re:g}"), R.get(f"a_step141_re{re:g}")
        gs = sorted((n for n in R if n.startswith(f"a_graft_re{re:g}_L")), key=glen)
        if not (s2 and s1 and gs):
            continue
        g = R[gs[-1]]
        out.append(f"| {re:g} | {s2['backflow_peak']:.2f} / {s2['osi_len_0.1']:.2f} / {s2['recovery']:.2f} | "
                   f"{s1['backflow_peak']:.2f} / {s1['osi_len_0.1']:.2f} / {s1['recovery']:.2f} | "
                   f"{g['backflow_peak']:.2f} / {g['osi_len_0.1']:.2f} |")
    return "\n".join(out)


def length_groups(R):
    groups = []
    for re in RE_A:
        names = sorted((n for n in R if n.startswith(f"a_graft_re{re:g}_L")), key=glen)
        if len(names) > 1:
            groups.append(("A", 1.0, R[names[0]]["re_peak"], names))
    for d in (0.7, 0.9):
        names = [n for n in (f"b_d{d:g}_graft", f"b_d{d:g}_graft_x1.2", f"b_d{d:g}_graft_x1.5", f"b_d{d:g}_graft_long") if n in R]
        if len(names) > 1:
            groups.append(("B", d, R[names[0]]["re_peak"], names))
    return groups


def length_rule(R):
    out = ["| Series | D1 [mm] | Re_peak | Rule length [D1] | Graft length [D1] | Length / rule | Reattachment behind the graft [D1] | "
           "Deviation from the longest graft | In cells of 0.02 D1 | Recovery behind the graft [D1] |", "|---|---|---|---|---|---|---|---|---|---|"]
    pts = []
    for series, d, re, names in length_groups(R):
        ref = R[names[-1]]
        for n in names:
            r, L = R[n], glen(n)
            dev = 100 * (r["xr_last"] / ref["xr_last"] - 1)
            out.append(f"| {series} | {d:g} | {re:.3g} | {rule(re):.2f} | {L:g} | {L / rule(re):.2f} | {r['xr_last']:.3f} | {dev:+.1f} % | "
                       f"{(r['xr_last'] - ref['xr_last']) / 0.02:+.1f} | {r['recovery']:.2f} |")
            pts.append((series, re, L / rule(re), dev))
    return "\n".join(out), pts


def fits(R):
    """The two fit forms of plan section 2 on the Series A recovery lengths of the direct steps."""
    rows = [(re, h, d_down, R[f"a_step{tag}_re{re:g}"]["recovery"]) for re in RE_A
            for tag, h, d_down in (("2", H2, 2.0), ("141", H141, 1.41)) if f"a_step{tag}_re{re:g}" in R]
    if len(rows) < 6:
        return "Not enough Series A cases yet."
    re, h, dd, y = (np.array(c, float) for c in zip(*rows))
    out = ["| Form | a | b | RMS deviation [D1] | Largest deviation [D1] |", "|---|---|---|---|---|"]
    for name, cols in (("recovery = h·(a + b·Re_peak)", (h, h * re)), ("recovery = a·D_down + b·Re_peak·h", (dd, h * re)),
                       ("recovery = b·Re_peak·h (Study 1 form, no floor)", (h * re,))):
        A = np.column_stack(cols)
        coef = np.linalg.lstsq(A, y, rcond=None)[0]
        res = A @ coef - y
        a_txt = f"{coef[0]:.3f}" if len(coef) == 2 else "0"
        out.append(f"| {name} | {a_txt} | {coef[-1]:.4f} | {np.sqrt((res ** 2).mean()):.3f} | {np.abs(res).max():.3f} |")
    return "\n".join(out)


def table_d3(R):
    out = ["| Re_peak | D3 / D1 | Recovery [D1] (plan: first criterion) | Backflow behind the second suture line [D1] (second) | "
           "Reversed length, longest stretch / both lines [D1] | OSI > 0.1 [D1] |", "|---|---|---|---|---|---|"]
    for re in (1, 13):
        for d3, name in ((1.3, f"a_d3-1.3_re{re}_L6"), (1.41, f"a_graft_re{re}_L6"), (1.55, f"a_d3-1.55_re{re}_L6")):
            r = R.get(name)
            if r:
                out.append(f"| {re} | {d3} | {r['recovery']:.2f} | {r['xr_last']:.2f} | {r['backflow_main']:.2f} / {r['backflow_sum']:.2f} | "
                           f"{r['osi_len_0.1']:.2f} |")
    return "\n".join(out)


def twins(R):
    pairs = [("step", "a_step2_re0.42", "b_d0.1_step", ""), ("step", "a_step2_re7.2", "b_d0.5_step", ""),
             ("step", "a_step2_re13", "b_d0.7_step", ""), ("step", "a_step2_re13", "b_d0.5_high_step", "different pulse (peak/mean 2.63 against 4.75)"),
             ("graft", "a_graft_re0.42_L3", "b_d0.1_graft", "graft 3 against 0.5 D1"), ("graft", "a_graft_re3_L3", "b_d0.3_graft", "graft 3 against 0.5 D1"),
             ("graft", "a_graft_re7.2_L3", "b_d0.5_graft", "graft 3 against 0.5 D1"), ("graft", "a_graft_re13_L0.75", "b_d0.7_graft", ""),
             ("sutured", "r_twin_d0.6_sut_1mm", "b_d0.6_sut", "production time step T/4000"),
             ("sutured", "r_twin_d0.6_sut_1mm_dt4", "r_d0.6_sut_dt4", "both with T/16000"),
             ("sutured", "r_twin_d0.7_sut_1mm", "b_d0.7_sut", "production time step T/4000"),
             ("sutured", "r_twin_d0.7_sut_1mm_dt4", "r_d0.7_sut_dt4", "both with T/16000")]
    out = ["| Geometry | Re_peak | 1 mm case | Small case | Womersley, 1 mm / small | Backflow at peak [D1] | Difference | "
           "Largest backflow in the heartbeat [D1] | OSI > 0.1 [D1] | Recovery [D1] | Note |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for geo, an, bn, note in pairs:
        a, b = R.get(an), R.get(bn)
        if not (a and b):
            continue
        diff = f"{100 * (b['backflow_peak'] / a['backflow_peak'] - 1):+.0f} %" if a["backflow_peak"] > 0 else "n/a"
        out.append(f"| {geo} | {b['re_peak']:.3g} | `{an}` | `{bn}` | {a['alpha']:.2f} / {b['alpha']:.2f} | "
                   f"{a['backflow_peak']:.3f} / {b['backflow_peak']:.3f} | {diff} | "
                   f"{num(a, 'backflow_cycle_max'):.3f} / {num(b, 'backflow_cycle_max'):.3f} | {a['osi_len_0.1']:.3f} / {b['osi_len_0.1']:.3f} | "
                   f"{a['recovery']:.2f} / {b['recovery']:.2f} | {note} |")
    return "\n".join(out)


def sensitivity(R):
    rows = [("Flow law n = 2.5 / base 2.76 / n = 3", "0.3 mm step", ("s_n2.5_d0.3_step", "b_d0.3_step", "s_n3_d0.3_step")),
            ("", "0.5 mm step", ("s_n2.5_d0.5_step", "b_d0.5_step", "s_n3_d0.5_step")),
            ("", "0.3 mm sutured direct", ("s_n2.5_d0.3_sut", "b_d0.3_sut", "s_n3_d0.3_sut")),
            ("", "0.5 mm sutured direct", ("s_n2.5_d0.5_sut", "b_d0.5_sut", "s_n3_d0.5_sut")),
            ("", "0.7 mm sutured direct (decision boundary)", ("r_n2.5_d0.7_sut", "b_d0.7_sut", "r_n3_d0.7_sut")),
            ("Waist 0 % / base 15 % / 25 %", "0.3 mm sutured direct", ("s_waist0_d0.3_sut", "b_d0.3_sut", "s_waist25_d0.3_sut")),
            ("", "0.7 mm sutured direct (decision boundary)", ("r_waist0_d0.7_sut", "b_d0.7_sut", "r_waist25_d0.7_sut")),
            ("Bite scaled 0.15·D1 / base (0.125 mm floor)", "0.3 mm sutured direct", ("s_bitescaled_d0.3_sut", "b_d0.3_sut")),
            ("", "0.7 mm sutured direct (decision boundary)", ("r_bitescaled_d0.7_sut", "b_d0.7_sut")),
            ("Viscosity 2.7 mPa·s / base 3.5", "0.1 mm step", ("s_mu2.7_d0.1_step", "b_d0.1_step")),
            ("", "0.1 mm sutured direct", ("s_mu2.7_d0.1_sut", "b_d0.1_sut")),
            ("Steady flow at the peak rate / pulsatile", "0.5 mm step", ("s_steady_d0.5_step", "b_d0.5_step")),
            ("Outer correctors 5 / production 3", "0.1 mm step", ("r_d0.1_step_out5", "b_d0.1_step")),
            ("", "0.5 mm step", ("r_d0.5_step_out5", "b_d0.5_step")),
            ("Outer correctors 3 / production 2", "0.8 mm sutured direct", ("r_d0.8_sut_out3", "b_d0.8_sut")),
            ("Fine mesh and T/16000 / production", "0.7 mm sutured direct", ("r_d0.7_sut_fine", "b_d0.7_sut")),
            ("Time step T/16000 / production T/4000", "0.6 mm sutured direct", ("r_d0.6_sut_dt4", "b_d0.6_sut")),
            ("", "0.7 mm sutured direct", ("r_d0.7_sut_dt4", "b_d0.7_sut")),
            ("", "0.8 mm sutured direct", ("r_d0.8_sut_dt4", "b_d0.8_sut")),
            ("", "0.9 mm sutured direct", ("r_d0.9_sut_dt4", "b_d0.9_sut")),
            ("", "0.5 mm sutured direct, high-pulsatility pulse", ("r_d0.5_high_sut_dt4", "b_d0.5_high_sut")),
            ("", "1 mm twin of 0.6 mm, sutured", ("r_twin_d0.6_sut_1mm_dt4", "r_twin_d0.6_sut_1mm")),
            ("", "1 mm twin of 0.7 mm, sutured", ("r_twin_d0.7_sut_1mm_dt4", "r_twin_d0.7_sut_1mm"))]
    out = ["| Changed | Case | Re_peak | Backflow at peak [D1] | Largest in the heartbeat [D1] | Write instants with backflow | "
           "OSI > 0.1 [D1] | Peak shear rate [1/s] | Pressure drop [Pa] | Donor wall shear / Poiseuille in the heartbeat, min to max | Class |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for what, case, names in rows:
        rs = [R.get(n) for n in names]
        if not all(rs):
            continue
        j = lambda k, f: " / ".join(("n/a" if np.isnan(num(r, k)) else format(num(r, k), f)) for r in rs)
        cls = " / ".join((verdict_sut(r) if "sut" in n else verdict_step(r)) if r.get("backflow_writes", "") != "" else "n/a"
                         for r, n in zip(rs, names))
        rat = " / ".join("n/a" if np.isnan(num(r, "donor_ratio_min")) else f"{num(r, 'donor_ratio_min'):.3f} to {num(r, 'donor_ratio_max'):.3f}"
                         for r in rs)
        out.append(f"| {what} | {case} | {j('re_peak', '.3g')} | {j('backflow_peak', '.3f')} | {j('backflow_cycle_max', '.3f')} | "
                   f"{j('backflow_writes', '.0f')} | {j('osi_len_0.1', '.3f')} | {j('peak_shear_rate', '.0f')} | {j('dp_pa', '.1f')} | {rat} | {cls} |")
    return "\n".join(out)


# ------------------------------------------------------------------ figures
def figures(R, pts):
    IMG.mkdir(exist_ok=True)
    col = dict(step="#c0392b", graft="#2471a3", taper="#1e8449", sut="#b9770e", sutgraft="#6c3483")
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    for kind, lbl in KINDS:
        ds = ds_of(R, kind)
        ax[0].plot(ds, [bcase(R, d, kind)["backflow_peak"] for d in ds], "o-", color=col[kind], label=lbl)
        ax[1].plot(ds, [bcase(R, d, kind)["osi_len_0.1"] for d in ds], "o-", color=col[kind], label=lbl)
    ax[1].axhline(OSI_LIMIT, color="gray", ls="--", lw=1)
    ds = ds_of(R, "sut")
    for kind in ("sut", "sutgraft", "taper"):       # smooth walls only: at a sharp corner the value is set by the mesh
        ax[2].plot(ds, [bcase(R, d, kind)["peak_shear_rate"] for d in ds], "o-", color=col[kind], label=dict(KINDS)[kind])
    ax[2].plot(ds, [bcase(R, d, "sut")["donor_shear_rate"] for d in ds], "k--", label="Donor vessel alone (Poiseuille)")
    ax[2].legend(fontsize=8)
    for a, t in zip(ax, ("Backflow at peak flow [D1]", "Wall length with OSI > 0.1 [D1]", "Peak wall shear rate at peak flow [1/s]")):
        a.set_xlabel("Donor diameter D1 [mm]"); a.set_title(t); a.grid(alpha=0.3)
    ax[0].legend(fontsize=8)
    fig.suptitle("Series B: 1 → 2 anastomosis against donor diameter (perforator pulse, assumed flow law)")
    fig.tight_layout(); fig.savefig(IMG / "scale_diameter.png", dpi=130); plt.close(fig)

    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    res = [re for re in RE_A if f"a_step2_re{re:g}" in R and f"a_step141_re{re:g}" in R]
    for name, lbl, c in (("a_step2_re", "Step 1 → 2, 1 mm (Series A)", col["step"]), ("a_step141_re", "Step 1 → 1.41, 1 mm (Series A)", col["graft"])):
        for a, k in zip(ax, ("backflow_peak", "osi_len_0.1", "recovery")):
            a.plot(res, [R[f"{name}{re:g}"][k] for re in res], "o-", color=c, label=lbl)
    for high, mk, lbl in ((False, "s", "Step 1 → 2, 0.1 to 1 mm (Series B)"), (True, "^", "Step 1 → 2, strong pulse (Series B)")):
        ds = ds_of(R, "step", high)
        for a, k in zip(ax, ("backflow_peak", "osi_len_0.1", "recovery")):
            a.plot([bcase(R, d, "step", high)["re_peak"] for d in ds], [bcase(R, d, "step", high)[k] for d in ds], mk, mfc="none",
                   color="k", label=lbl)
    for a, t in zip(ax, ("Backflow at peak flow [D1]", "Wall length with OSI > 0.1 [D1]", "Recovery length [D1]")):
        a.set_xscale("log"); a.set_xlabel("Re_peak"); a.set_title(t); a.grid(alpha=0.3, which="both")
    ax[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(IMG / "scale_reynolds.png", dpi=130); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    sc = None
    for series, mk in (("A", "o"), ("B", "s")):
        p = [q for q in pts if q[0] == series and q[2] < 6]
        if p:
            sc = ax.scatter([q[2] for q in p], [q[3] for q in p], c=[q[1] for q in p], marker=mk, cmap="viridis", vmin=0, vmax=44,
                            edgecolors="k", linewidths=0.4, label=f"Series {series} ({'1 mm' if series == 'A' else '0.7 and 0.9 mm'})")
    ax.axhline(5, color="gray", ls="--", lw=1); ax.axhline(-5, color="gray", ls="--", lw=1); ax.axvline(1, color="gray", ls=":", lw=1)
    ax.set_xlabel("Graft length / rule length"); ax.set_ylabel("Reattachment point against the longest graft [%]")
    ax.set_xscale("log"); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
    if sc is not None:
        fig.colorbar(sc, label="Re_peak")
    fig.tight_layout(); fig.savefig(IMG / "scale_length_rule.png", dpi=130); plt.close(fig)


def main():
    R = load()
    lr, pts = length_rule(R)
    figures(R, pts)
    md = ["# Study 5: results against diameter and Reynolds number", "",
          "Generated by `study5/compare_scale.py` from `study5/results/metrics.csv`. Lengths are axial and in units of the donor",
          "diameter D1 unless a unit is given. Backflow at peak flow: the last reattachment point behind a sharp step, the total",
          "reversed length on tapers and sutured walls. All transient cases use the same production setting.", "",
          "## Series B, perforator pulse: backflow at peak / wall length with OSI > 0.1 [D1]", "", table_b(R), "",
          "## Series B, high-pulsatility pulse: backflow at peak / wall length with OSI > 0.1 [D1]", "", table_b(R, True), "",
          "## Sutured direct joint against its matched sutured graft, perforator pulse", "", table_sut(R), "",
          "## Sutured direct joint against its matched sutured graft, high-pulsatility pulse", "", table_sut(R, True), "",
          "Classes (sutured): no graft needed = no backflow at any write instant and no OSI > 0.1 zone; graft or taper useful = OSI > 0.1",
          "length at or above 0.1 D1 by more than one cell (0.02 D1); borderline = in between. This rule was set after the results",
          "were seen; it does not compare with the matched graft and backflow alone never gives \"useful\".", "",
          "## Whole-heartbeat check: donor wall shear against Poiseuille for the instantaneous inlet flow (min to max of 41 instants)", "",
          table_ratio(R), "",
          "## Sudden step, perforator pulse: the plan's rule", "", table_step(R), "",
          "## Sudden step, high-pulsatility pulse", "", table_step(R, True), "",
          "Classes (step, plan section 9): no graft needed = backflow at most 15 % above the creeping value and OSI > 0.1 length below",
          "0.1 D1; borderline = no metric clearly fails and one lies within 5 % or one cell (0.025 D1) of its threshold; graft or",
          "taper useful = a metric clearly fails (also when the other one is near its threshold, as at 0.5 mm).", "",
          "## Boundaries of the sudden step by interpolation between the simulated diameters", "", boundaries(R), "",
          "## The sutured result as a Reynolds number, and as a diameter for other flow assumptions", "", table_re(R), "",
          "## Micrometres, shear rate against the donor vessel alone, pressure drop (perforator pulse)", "", table_um(R), "",
          "## Series A: Re sweep at D1 = 1 mm", "", table_a(R), "",
          "## Length rule", "", "Rule length = max(0.5, 0.14·Re_peak·(D3 − D1)) [D1].", "", lr, "",
          "## The two fit forms of the plan on the Series A recovery lengths", "", fits(R), "",
          "## Graft diameter (Series A, long grafts)", "", table_d3(R), "",
          "## Twin pairs: same Re_peak, different diameter", "", twins(R), "",
          "## Sensitivity and control cases (first value: changed case; then the base case; a third value: the opposite change)", "",
          sensitivity(R), "",
          "## Graphs", "", "![Metrics against diameter](img/scale_diameter.png)", "",
          "![Metrics against Re_peak](img/scale_reynolds.png)", "", "![Length rule](img/scale_length_rule.png)", ""]
    (RES / "scale.md").write_text("\n".join(md))
    print((RES / "scale.md").read_text())


if __name__ == "__main__":
    main()
