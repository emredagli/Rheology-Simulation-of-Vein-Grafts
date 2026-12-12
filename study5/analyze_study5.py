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


def metrics(case):
    meta = json.loads((RUN / case / "case.json").read_text())
    d1, q, mu = meta["d1"], meta["q"], meta["mu"]
    pcs = mc.pieces([tuple(s) for s in meta["sections"]])
    ts = times(case)
    steady = bool(meta["steady"])
    t_peak = (meta["beats"] - 1) * T + 7 * T / N_WRITE
    peak = wall(case, meta, ts[-1][1] if steady else min(ts, key=lambda tp: abs(tp[0] - t_peak))[1])
    mean = wall(case, meta, ts[-1][1])
    row = dict(case=case, d1=d1, re_peak=meta["re_peak"], alpha=meta["alpha"], solver=meta["solver"],
               nomp=meta["nomp"], s=meta["s"], **log_info(case))

    # backflow at peak flow (OpenFOAM sign: forward flow gives wss_x < 0)
    lat = a.lateral(peak, pcs)
    xp, wp = peak["x"][lat], peak["wallShearStress"][lat, 0]
    o = np.argsort(xp)
    xp, wp = xp[o], wp[o]
    row["backflow"] = a.recirculation_length(xp, wp, pcs)
    exps = expansions(pcs)
    # every reversed stretch downstream of the donor (analyze.py counts only the first one per
    # suture line, which on sutured walls can be a two-cell blip in front of the main bubble)
    x_first = pcs[0][0] - (pcs[1][0] if pcs[1][3] != "cyl" else 0) if len(pcs) > 1 else 0.0
    rev = (wp > 0) & (xp > min(x_first, pcs[0][0]) - 1e-9)
    seg = np.diff(xp, append=xp[-1]) * rev
    runs, cur = [], 0.0
    for sgm, r in zip(seg, rev):
        if r:
            cur += sgm
        elif cur:
            runs.append(cur); cur = 0.0
    if cur:
        runs.append(cur)
    row["backflow_sum"] = float(sum(runs))
    row["backflow_main"] = float(max(runs)) if runs else 0.0
    k_up, k_dn, xs = exps[-1] if exps else (0, len(pcs) - 1, pcs[0][0])
    h = (pcs[k_dn][1] - pcs[k_up][1]) / 2 if exps else float("nan")
    cr = crossings(xp, wp)
    cr = cr[cr > xs - 1e-9]
    row["xr_last"] = float(cr.max() - xs) if len(cr) else 0.0       # last reattachment after the last suture
    row["h_last"] = h
    row["backflow_um"] = row["backflow"] * d1 * 1e3

    # developed-flow check in the donor (x = 1.5 to 3.5 D1): wall shear against Poiseuille
    pm = (1 + meta["s"] * (3.93 / 0.8268 - 1)) * (steady or 1) if steady else 1 + meta["s"] * (3.93 / 0.8268 - 1)
    tau_p_donor = 4 * mu * q * pm / (math.pi * (d1 / 2e3) ** 3)
    don = (xp > 1.5) & (xp < 3.5)
    row["donor_wss_ratio"] = float(np.mean(-wp[don]) / tau_p_donor)
    row["donor_wss_spread"] = float((wp[don].max() - wp[don].min()) / tau_p_donor)
    row["peak_shear_rate"] = float(np.abs(wp).max() / mu)             # 1/s, anywhere on the lateral wall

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


def main():
    pre = tuple(sys.argv[1:])
    cases = sorted(p.name for p in RUN.iterdir() if p.is_dir() and (not pre or p.name.startswith(pre)))
    rows = []
    for c in cases:
        if not finished(c):
            print(f"{c}: not finished, skipped")
            continue
        try:
            rows.append(metrics(c))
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
    cols = ["case", "d1", "re_peak", "backflow", "backflow_main", "backflow_sum", "xr_last", "osi_len_0.1", "max_osi", "recovery", "mean_reattach",
            "donor_wss_ratio", "donor_wss_spread", "peak_shear_rate", "steps", "dt_min", "cpu_h"]
    fmt = lambda v: v if isinstance(v, str) else ("" if v is None else f"{v:.4g}")
    md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(fmt(r.get(k)) for k in cols) + " |" for r in rows]
    (RES / f"{name}.md").write_text("Lengths in units of D1.\n\n" + "\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
