"""ParaView batch script: MP4 video of the 3rd heartbeat of a compliant-wall (step6) case.

Usage (from the repository root):
    /Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_video.py [case ...]

Writes results/video/<case>.mp4: 3840x2160 (4K), 30 fps, H.264 (ffmpeg -crf 18, yuv420p).
Top: velocity magnitude, streamlines and the backflow boundary on the mid-plane, with the
radial wall motion exaggerated EXAG times. Bottom: inlet flow and pulse pressure with a
time marker, and the true (not exaggerated) radius change along the vessel.
The 3rd heartbeat (0.857 s) is shown in slow motion (150 frames, 5 s) once for the whole
anastomosis and then once more zoomed on the upper wall at every suture line / taper.
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from paraview.simple import *

import analyze as a
import compare_compliant as cc
import make_cases as mc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO = os.path.join(ROOT, "results", "video")
os.makedirs(VIDEO, exist_ok=True)
EXAG = 10            # radial wall displacement scale factor in the top view
W, H, H_TOP = 3840, 2160, 1240
FPS = 30
T = a.T


def build_view(case_dir, name, r_max, seeds_x):
    r = OpenFOAMReader(FileName=os.path.join(case_dir, name + ".foam"))
    r.MeshRegions = ["internalMesh"]
    r.CellArrays = ["U"]
    r.PointArrays = ["pointDisplacement"]
    r.UpdatePipelineInformation()

    def section(src):
        full = Reflect(Input=src, Plane="Y", CopyInput=1)
        sl = Slice(Input=MergeBlocks(Input=full))
        sl.SliceType = "Plane"
        sl.SliceType.Origin = [0, 0, 0]
        sl.SliceType.Normal = [0, 0, 1]
        return sl

    warp = WarpByVector(Input=r, Vectors=["POINTS", "pointDisplacement"], ScaleFactor=EXAG - 1)
    pts = CellDatatoPointData(Input=section(warp))

    view = CreateView("RenderView")
    view.ViewSize = [W, H_TOP]
    view.OrientationAxesVisibility = 0
    view.Background = [1, 1, 1]
    view.UseColorPaletteForBackground = 0

    disp = Show(pts, view)
    ColorBy(disp, ("POINTS", "U", "Magnitude"))
    lut = GetColorTransferFunction("U")
    lut.ApplyPreset("Turbo", True)
    lut.RescaleTransferFunction(0.0, 0.25)
    lut.AutomaticRescaleRangeMode = "Never"
    disp.SetScalarBarVisibility(view, False)   # colour bar is drawn by matplotlib below the view

    # white streamlines seeded on radial lines before the first suture and just after each suture
    for xs in seeds_x:
        st = StreamTracer(Input=pts, SeedType="Line")
        st.Vectors = ["POINTS", "U"]
        st.SurfaceStreamlines = 1
        st.SeedType.Point1 = [xs, -0.99 * r_max, 0]
        st.SeedType.Point2 = [xs, 0.99 * r_max, 0]
        st.SeedType.Resolution = 40
        st.IntegrationDirection = "BOTH"
        st.MaximumStreamlineLength = 0.05
        sd = Show(st, view)
        ColorBy(sd, None)
        sd.AmbientColor = sd.DiffuseColor = [1, 1, 1]
        sd.LineWidth = 2.0

    # black line: axial velocity = 0 (backflow between it and the wall)
    ct = Contour(Input=Calculator(Input=pts, ResultArrayName="Ux", Function="U_X"),
                 ContourBy=["POINTS", "Ux"], Isosurfaces=[0.0])
    cd = Show(ct, view)
    cd.ColorArrayName = ["POINTS", ""]
    cd.AmbientColor = cd.DiffuseColor = [0, 0, 0]
    cd.LineWidth = 6.0

    # grey: wall outline at rest (diastole, t = 0) for reference
    rest = FeatureEdges(Input=section(ForceTime(Input=r, ForcedTime=0.0, IgnorePipelineTime=1)))
    rd = Show(rest, view)
    rd.ColorArrayName = ["POINTS", ""]
    rd.AmbientColor = rd.DiffuseColor = [0.45, 0.45, 0.45]
    rd.LineWidth = 4.0
    rd.Opacity = 0.8

    Render(view)   # the first render resets the camera, so set_camera afterwards
    return r, view


def set_camera(view, xa, xb, yc):
    """Show x in [xa, xb] [mm], centred at height yc [mm]."""
    view.CameraParallelProjection = 1
    view.CameraPosition = [(xa + xb) / 2e3, yc * 1e-3, 1]
    view.CameraFocalPoint = [(xa + xb) / 2e3, yc * 1e-3, 0]
    view.CameraViewUp = [0, 1, 0]
    view.CameraParallelScale = (xb - xa) / 2e3 * H_TOP / W


def shots(name, pcs):
    """(title, xa, xb, yc) in mm: overview, then a zoom on the upper wall at every suture
    line (between two cylinders) or taper."""
    edges = np.cumsum([0] + [p[0] for p in pcs])
    x_step, x_last = edges[1], edges[-2]
    out = [("Whole anastomosis", x_step - 2, x_last + 7, 0.0)]
    smax = max(ck for _, ck in mc.compliance_knots(*mc.COMPLIANT[name])) * mc.PULSE_MMHG
    sites = []
    for i, p in enumerate(pcs):
        if p[3] != "cyl":
            sites.append((edges[i], edges[i + 1], p[1], p[2]))
        elif i + 1 < len(pcs) and pcs[i + 1][3] == "cyl":
            sites.append((edges[i + 1], edges[i + 1], p[1], pcs[i + 1][1]))
    for k, (s0, s1, d_up, d_dn) in enumerate(sites):
        y_lo = 0.5 * d_up / 2
        y_hi = max(d_up, d_dn) / 2 * (1 + EXAG * smax) + 0.12
        xa, xb = s0 - 0.5, s1 + 1.5
        need = 1.1 * (y_hi - y_lo) * W / H_TOP
        if need > xb - xa:
            xb = xa + need
        what = "taper" if s1 > s0 else "suture line"
        out.append((f"Zoom: upper wall at {what} {k + 1} ({d_up:g} → {d_dn:g} mm)", xa, xb, (y_lo + y_hi) / 2))
    return out


def make_video(name):
    case_dir = os.path.join(a.RUN, name)
    pcs = a.pieces(name)
    edges = np.cumsum([0] + [p[0] for p in pcs])
    x_step = edges[1]
    r_max = max(p[2] for p in pcs) / 2 * 1e-3
    seeds_x = [(x_step - 1) * 1e-3] + [(e + 0.15) * 1e-3 for e in edges[1:-1]]
    reader, view = build_view(case_dir, name, r_max, seeds_x)
    times = [t for t in reader.TimestepValues if 2 * T - 1e-6 <= t <= 3 * T + 1e-6]
    shot_list = shots(name, pcs)

    # bottom panels: inlet flow + pulse pressure, true radius change along x
    tq, qi, _ = cc.flows(name)
    k = tq >= 2 * T
    tq, qi = tq[k] - 2 * T, qi[k]
    tp = np.linspace(0, T, 400)
    dp = mc.PULSE_MMHG * np.interp(tp, mc.P_TT, mc.P_PHI)
    xx = np.linspace(0, edges[-1], 4000)

    fig = plt.figure(figsize=(19.2, 10.8), dpi=200)
    top = fig.add_axes([0, (H - 140 - H_TOP) / H, 1, H_TOP / H])
    top.axis("off")
    img = top.imshow(np.ones((H_TOP, W, 3)), interpolation="none")
    fig.text(0.01, 0.985, f"{cc.label(name)}", fontsize=19, va="top", weight="bold")
    clock = fig.text(0.99, 0.985, "", fontsize=19, va="top", ha="right", family="monospace")
    shot_txt = fig.text(0.01, 0.948, "", fontsize=15, va="top", color="tab:blue", weight="bold")
    smax_all = a.wall_strain(name, np.linspace(0, edges[-1], 4000), 0.192).max() * 100
    fig.text(0.99, 0.948, f"WALL MOTION DRAWN {EXAG}× LARGER THAN REAL  (true diameter change: "
             f"at most {smax_all:.1f} %)", fontsize=15, va="top", ha="right", color="tab:red", weight="bold")
    fig.text(0.99, 0.918, "Mid-plane section. Grey line: wall at rest. White: streamlines. "
             "Black: axial velocity = 0.", fontsize=13, va="top", ha="right", color="0.25")

    cax = fig.add_axes([0.35, 0.335, 0.30, 0.012])
    sm = plt.cm.ScalarMappable(cmap="turbo", norm=plt.Normalize(0, 0.25))
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=[0, 0.05, 0.10, 0.15, 0.20, 0.25])
    cb.ax.tick_params(labelsize=11)
    fig.text(0.34, 0.341, "velocity magnitude [m/s]", fontsize=12, ha="right", va="center")

    ax1 = fig.add_axes([0.05, 0.07, 0.40, 0.21])
    ax1.plot(tq, qi, color="tab:blue", lw=2)
    ax1.set_ylabel("inlet flow Q [mL/s]", color="tab:blue", fontsize=12)
    ax1.set_xlabel("time in the heartbeat [s] (70 bpm)", fontsize=12)
    ax1.set_xlim(0, T)
    ax1.grid(alpha=0.3)
    ax1b = ax1.twinx()
    ax1b.plot(tp, dp, color="tab:red", lw=2)
    ax1b.set_ylabel("pulse pressure Δp [mmHg]", color="tab:red", fontsize=12)
    ax1b.set_ylim(-2, 44)
    marker = ax1.axvline(0, color="k", lw=2)

    ax2 = fig.add_axes([0.56, 0.07, 0.41, 0.21])
    for i, p in enumerate(pcs):
        if p[3] != "cyl":
            ax2.axvspan(edges[i] - x_step, edges[i + 1] - x_step, color="0.9")
    for e in edges[1:-1]:
        ax2.axvline(e - x_step, color="0.6", lw=0.8)
    smax = a.wall_strain(name, xx, 0.192).max() * 100
    line, = ax2.plot(xx - x_step, np.zeros_like(xx), color="tab:purple", lw=2.5)
    zoom_box = Rectangle((0, 0), 0, 1, transform=ax2.get_xaxis_transform(), color="tab:blue", alpha=0.12)
    ax2.add_patch(zoom_box)
    _, xa0, xb0, _ = shot_list[0]
    ax2.set_xlim(xa0 - x_step, xb0 - x_step)
    ax2.set_ylim(-0.1, max(smax, 0.5) * 1.15)
    ax2.set_xlabel("distance from the first suture line [mm]  (blue: zoomed region)", fontsize=12)
    ax2.set_ylabel("true radius change [%]", fontsize=12)
    ax2.set_title("Wall distension along the vessel (not exaggerated)", fontsize=12)
    ax2.grid(alpha=0.3)

    tmp = tempfile.mkdtemp(prefix=f"{name}_")
    i = 0
    for title, xa, xb, yc in shot_list:
        set_camera(view, xa, xb, yc)
        shot_txt.set_text(title)
        zoom_box.set_visible(i > 0)
        zoom_box.set_x(xa - x_step)
        zoom_box.set_width(xb - xa)
        for t in times:
            view.ViewTime = t
            Render(view)
            raw = os.path.join(tmp, "raw.png")
            SaveScreenshot(raw, view, ImageResolution=[W, H_TOP])
            img.set_data(plt.imread(raw)[:, :, :3])
            tc = t - 2 * T
            marker.set_xdata([tc, tc])
            line.set_ydata(a.wall_strain(name, xx, t) * 100)
            clock.set_text(f"t = {tc:.3f} s   Δp = {mc.PULSE_MMHG * np.interp(tc, mc.P_TT, mc.P_PHI):4.1f} mmHg")
            fig.savefig(os.path.join(tmp, f"f_{i:04d}.png"), dpi=200)
            i += 1
        os.remove(raw)
    plt.close(fig)

    out = os.path.join(VIDEO, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(tmp, "f_%04d.png"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", out], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    Delete(view)
    for s in list(GetSources().values()):
        Delete(s)
    print(f"ok {out}: {i} frames, {i / FPS:.0f} s, {os.path.getsize(out) / 1e6:.1f} MB")


for c in sys.argv[1:] or sorted(mc.VIDEO_CASES):
    make_video(c)
