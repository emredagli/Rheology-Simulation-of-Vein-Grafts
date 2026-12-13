#!/usr/bin/env python3
"""Study 5 analysis: metrics of every finished case in run/study5/, in units of D1.

Reads the wall samples (postProcessing/wallSample/<time>/*_wall.raw) and case.json.
All lengths are computed in units of the donor diameter D1 (the geometry is similar at
every size), so the millimetre windows of scripts/analyze.py apply unchanged.

Usage:  python3 study5/analyze_study5.py [case-prefix ...]
Writes study5/results/metrics.csv and study5/results/metrics.md
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
import analyze as a          # noqa: E402
import make_cases as mc      # noqa: E402

RUN = ROOT / "run" / "study5"
RES = HERE / "results"
T, RHO = 0.857, 1060.0
N_WRITE = 40
COS_A = math.cos(math.radians(2.5))


def read_raw(path):
    return np.loadtxt(path, comments="#", ndmin=2)


def times(case):
    d = RUN / case / "postProcessing" / "wallSample"
    return sorted((float(p.name), p) for p in d.iterdir()) if d.exists() else []


def wall(case, meta, path):
    """Wall faces of one sample time: x, r [D1], and the sampled fields [Pa]."""
    s = meta["d1"] * 1e-3
    out = {}
    for f in path.glob("*_wall.raw"):
        arr = read_raw(f)
        out.setdefault("x", arr[:, 0] / s)
        out.setdefault("r", arr[:, 1] / COS_A / s)
        out[f.name[:-9]] = arr[:, 3:] * RHO if arr.shape[1] > 4 else arr[:, 3] * RHO
    return out


def finished(case):
    log = RUN / case / "log.solver"
    if not log.exists():
        return False
    tail = log.read_text(errors="ignore")[-3000:]
    return "\nEnd" in tail or "SIMPLE solution converged" in tail


def log_info(case):
    txt = (RUN / case / "log.solver").read_text(errors="ignore")
    dts = [float(v) for v in re.findall(r"^deltaT = ([\d.eE+-]+)", txt, re.M)]
    clock = re.findall(r"ExecutionTime = ([\d.]+) s", txt)
    return dict(steps=len(re.findall(r"^Time = ", txt, re.M)), dt_min=min(dts) if dts else float("nan"),
                dt_med=float(np.median(dts)) if dts else float("nan"),
                cpu_h=float(clock[-1]) / 3600 if clock else float("nan"),
                converged="SIMPLE solution converged" in txt, nan=bool(re.search(r"\bnan\b", txt)))


def expansions(pcs):
    """(k_up, k_down, x_end) of every widening (sudden step, taper or suture piece)."""
    out, xs = [], 0.0
    for k, (l, d0, d1, shape) in enumerate(pcs):
        xs += l
        if shape != "cyl" and d1 > d0:
            out.append((k - 1, k + 1, xs))
        elif shape == "cyl" and k + 1 < len(pcs) and pcs[k + 1][3] == "cyl" and pcs[k + 1][1] > d0:
            out.append((k, k + 1, xs))
    return out


def crossings(x, v):
    """x where v changes sign (linear interpolation), x sorted."""
    i = np.where(np.sign(v[:-1]) * np.sign(v[1:]) < 0)[0]
    return x[i] - v[i] * (x[i + 1] - x[i]) / (v[i + 1] - v[i])


def reversed_runs(x, v, x_from):
    """Axial lengths of the stretches with reversed wall shear (v > 0) at x > x_from, x sorted.
    Both ends of a stretch are the zero crossings (linear interpolation); a stretch that reaches
    the first or the last sample ends at that sample. Lengths are axial, not along the wall."""
    rev = (v > 0) & (x > x_from - 1e-9)
    runs, i, n = [], 0, len(x)
    while i < n:
        if not rev[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and rev[j + 1]:
            j += 1
        x0 = x[i] if i == 0 or v[i - 1] > 0 else x[i - 1] - v[i - 1] * (x[i] - x[i - 1]) / (v[i] - v[i - 1])
        x1 = x[j] if j == n - 1 else x[j] - v[j] * (x[j + 1] - x[j]) / (v[j + 1] - v[j])
        runs.append(float(x1 - max(x0, x_from)))
        i = j + 1
    return runs


def final_residual(case, field="p"):
    """Initial residual of `field` in the last solver step of the log."""
    txt = (RUN / case / "log.solver").read_text(errors="ignore")[-20000:]
    m = re.findall(rf"Solving for {field}, Initial residual = ([\d.eE+-]+)", txt)
    return float(m[-1]) if m else float("nan")


def metrics(case):
    meta = json.loads((RUN / case / "case.json").read_text())
    d1, q, mu = meta["d1"], meta["q"], meta["mu"]
    pcs = mc.pieces([tuple(s) for s in meta["sections"]])
    ts = times(case)
    steady = bool(meta["steady"])
    t_peak = (meta["beats"] - 1) * T + 7 * T / N_WRITE
    t_used, p_used = ts[-1] if steady else min(ts, key=lambda tp: abs(tp[0] - t_peak))
    peak = wall(case, meta, p_used)
    mean = wall(case, meta, ts[-1][1])
    row = dict(case=case, d1=d1, re_peak=meta["re_peak"], alpha=meta["alpha"], solver=meta["solver"],
               nomp=meta["nomp"], s=meta["s"], **log_info(case))
    # the peak sample must be the peak: short diagnostic runs (q2) end long before it
    row["peak_time_error"] = 0.0 if steady else float(t_used - t_peak)
    row["converged"] = ""       # steady runs only; a finished transient run says nothing about convergence
    if steady:      # simpleFoam runs a fixed number of iterations; convergence is the final residual
        row["p_residual_final"] = final_residual(case)
        row["converged"] = bool(row["p_residual_final"] < 1e-6)

    # backflow at peak flow (OpenFOAM sign: forward flow gives wss_x < 0)
    lat = a.lateral(peak, pcs)
    xp, wp = peak["x"][lat], peak["wallShearStress"][lat, 0]
    o = np.argsort(xp)
    xp, wp = xp[o], wp[o]
    row["backflow_study3"] = a.recirculation_length(xp, wp, pcs)    # Studies 1 to 4 measure (first stretch per suture line)
    exps = expansions(pcs)
    # every reversed stretch downstream of the donor (the Studies 1 to 4 function counts only the
    # first one per suture line, which on sutured walls can be a two-cell blip in front of the main zone)
    x_first = pcs[0][0] - (pcs[1][0] if pcs[1][3] != "cyl" else 0) if len(pcs) > 1 else 0.0
    x_from = min(x_first, pcs[0][0])
    runs = reversed_runs(xp, wp, x_from)
    row["backflow_sum"] = float(sum(runs))
    row["backflow_main"] = float(max(runs)) if runs else 0.0
    k_up, k_dn, xs = exps[-1] if exps else (0, len(pcs) - 1, pcs[0][0])
    h = (pcs[k_dn][1] - pcs[k_up][1]) / 2 if exps else float("nan")
    cr = crossings(xp, wp)
    cr = cr[cr > xs - 1e-9]
    row["xr_last"] = float(cr.max() - xs) if len(cr) else 0.0       # last reattachment after the last suture
    row["h_last"] = h
    # the Study 5 backflow at peak flow: last reattachment point behind sharp steps, total
    # reversed axial length where the wall is curved (taper, sutured)
    sharp = all(pc[3] == "cyl" for pc in pcs)
    row["backflow_peak"] = row["xr_last"] if sharp else row["backflow_sum"]
    row["backflow_um"] = row["backflow_peak"] * d1 * 1e3
    if not steady:      # the zone keeps growing after peak flow: largest value in the last heartbeat
        vals = []
        t0 = (meta["beats"] - 1) * T
        beat = [tp for tp in ts if tp[0] >= t0 - 1e-9]
        if len(beat) > N_WRITE + 1:     # cases that sample at every step: the 41 write instants only
            beat = [min(beat, key=lambda tp: abs(tp[0] - (t0 + k * T / N_WRITE))) for k in range(N_WRITE + 1)]
        fl = np.loadtxt(next((RUN / case / "postProcessing" / "flowIn").glob("*/surfaceFieldValue.dat")), comments="#", ndmin=2)
        ratio = []
        for t, pth in beat:
            w = wall(case, meta, pth)
            lw = a.lateral(w, pcs)
            xw, vw = w["x"][lw], w["wallShearStress"][lw, 0]
            # donor wall shear against Poiseuille for the flow rate through the inlet at the same
            # instant (5 degree wedge: 1/72 of the tube). Away from 1 by more than the Womersley
            # effect means the run is not converged in the time step at that instant.
            q_now = abs(np.interp(t, fl[:, 0], fl[:, 1])) * 72
            dn = (xw > 1.5) & (xw < 3.5)
            ratio.append(float(np.mean(-vw[dn]) / (4 * mu * q_now / (math.pi * (d1 / 2e3) ** 3))))
            ow = np.argsort(xw)
            xw, vw = xw[ow], vw[ow]
            if sharp:
                c = crossings(xw, vw)
                c = c[c > xs - 1e-9]
                vals.append(float(c.max() - xs) if len(c) else 0.0)
            else:
                vals.append(float(sum(reversed_runs(xw, vw, x_from))))
        row["backflow_cycle_max"] = max(vals) if vals else float("nan")
        row["backflow_writes"] = int(sum(v > 0 for v in vals))
        row["writes_last_beat"] = len(vals)
        row["donor_ratio_min"], row["donor_ratio_max"] = (min(ratio), max(ratio)) if ratio else ("", "")

    # developed-flow check in the donor (x = 1.5 to 3.5 D1): wall shear against Poiseuille
    pm = (1 + meta["s"] * (3.93 / 0.8268 - 1)) * (float(meta["steady"]) if steady else 1.0)
    tau_p_donor = 4 * mu * q * pm / (math.pi * (d1 / 2e3) ** 3)
    don = (xp > 1.5) & (xp < 3.5)
    row["donor_wss_ratio"] = float(np.mean(-wp[don]) / tau_p_donor)
    row["donor_wss_spread"] = float((wp[don].max() - wp[don].min()) / tau_p_donor)
    # highest axial wall shear rate at peak flow anywhere on the lateral wall, and where it is
    # (x from the inlet, D1); the donor's own Poiseuille value at peak flow for comparison
    k_max = int(np.abs(wp).argmax())
    row["peak_shear_rate"] = float(np.abs(wp[k_max]) / mu)
    row["peak_shear_x"] = float(xp[k_max])
    row["donor_shear_rate"] = float(tau_p_donor / mu)

    if steady or "wallShearStressMean" not in mean:
        return row
    # cycle averages
    latm = a.lateral(mean, pcs)
    x = mean["x"][latm]
    o = np.argsort(x)
    x = x[o]
    tawss = mean["magWSSMean"][latm][o]
    vec = mean["wallShearStressMean"][latm][o]
    vmag = np.linalg.norm(vec, axis=1)
    osi = np.clip(0.5 * (1 - vmag / tawss), 0, 0.5)
    for thr in (0.08, 0.1, 0.12):
        row[f"osi_len_{thr:g}"] = float(np.sum(np.diff(x) * (osi[1:] > thr)))
    row["osi_len_um"] = row["osi_len_0.1"] * d1 * 1e3
    row["max_osi"] = float(osi.max())
    x_out = sum(p[0] for p in pcs) - 2
    d2 = pcs[-1][1]
    tau_p = 4 * mu * q / (math.pi * (d2 * d1 / 2e3) ** 3)
    row["tawss_recipient_ratio"] = float(tawss[np.abs(x - x_out) < 0.5].mean() / tau_p)
    cm = crossings(x, vec[:, 0])
    cm = cm[cm > xs - 1e-9]
    row["mean_reattach"] = float(cm.max() - xs) if len(cm) else 0.0
    # recovery length after the last suture line: |mean shear vector| within 10 % of Poiseuille
    m = x > xs
    xx, ok = x[m] - xs, np.abs(vmag[m] / tau_p - 1) < 0.1
    bad = np.where(~ok)[0]
    row["recovery"] = float(xx[bad.max() + 1]) if len(bad) and bad.max() + 1 < len(xx) else (0.0 if not len(bad) else float("nan"))
    row["recovery_um"] = row["recovery"] * d1 * 1e3
    # pressure drop inlet to outlet, cycle mean [Pa]
    f = next((RUN / case / "postProcessing" / "pInlet").glob("*/surfaceFieldValue.dat"))
    pa = np.loadtxt(f, comments="#", ndmin=2)
    mm = pa[:, 0] >= (meta["beats"] - 2 if meta["beats"] > 2 else 1) * T if meta["beats"] > 1 else pa[:, 0] >= 0
    row["dp_pa"] = float(np.trapezoid(pa[mm, 1], pa[mm, 0]) / (pa[mm, 0][-1] - pa[mm, 0][0]) * RHO) if mm.sum() > 1 else float("nan")
    return row


PEAK_KEYS = ("backflow_study3", "backflow_sum", "backflow_main", "xr_last", "backflow_peak", "backflow_um",
             "donor_wss_ratio", "donor_wss_spread", "peak_shear_rate", "peak_shear_x")
BEAT_KEYS = ("backflow_cycle_max", "backflow_writes", "donor_ratio_min", "donor_ratio_max")


def checked(row):
    """Blank what the samples cannot support: peak metrics when the sample used is not the peak
    instant (short diagnostic runs), whole-heartbeat metrics when the 41 write instants are not
    all there. An empty cell means "no data", never zero."""
    if abs(row["peak_time_error"]) > 0.25 * T / N_WRITE:
        row.update({k: "" for k in PEAK_KEYS if k in row})
    if "writes_last_beat" in row and row["writes_last_beat"] != N_WRITE + 1:
        row.update({k: "" for k in BEAT_KEYS if k in row})
    return row


def main():
    pre = tuple(sys.argv[1:])
    cases = sorted(p.name for p in RUN.iterdir() if p.is_dir() and (not pre or p.name.startswith(pre)))
    rows = []
    for c in cases:
        if not finished(c):
            print(f"{c}: not finished, skipped")
            continue
        try:
            rows.append(checked(metrics(c)))
        except Exception as e:           # one broken case must not hide the others
            print(f"{c}: ERROR {type(e).__name__}: {e}")
    if not rows:
        return
    RES.mkdir(exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    name = "metrics" if not pre else "metrics_" + "_".join(pre)
    with open(RES / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    cols = ["case", "d1", "re_peak", "backflow_peak", "backflow_cycle_max", "backflow_sum", "xr_last", "osi_len_0.1", "max_osi", "recovery", "mean_reattach",
            "donor_wss_ratio", "donor_wss_spread", "peak_shear_rate", "steps", "dt_min", "cpu_h"]
    fmt = lambda v: v if isinstance(v, str) else ("" if v is None else f"{v:.4g}")
    md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(fmt(r.get(k)) for k in cols) + " |" for r in rows]
    (RES / f"{name}.md").write_text("Lengths in units of D1.\n\n" + "\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
