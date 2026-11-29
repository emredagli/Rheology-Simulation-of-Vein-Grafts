"""ParaView batch script: side-by-side MP4 videos for Studies 1 to 3 (rigid walls).

Each video compares two cases during the 3rd heartbeat, in slow motion, written for
clinicians: plain labels, the backflow zone outlined, and the wall shear stress along
the wall of both cases.

First re-run the 3rd heartbeat of both cases with 150 writes per beat (run_video/<case>):
    docker run --rm -u "$(id -u)":"$(id -g)" -v "$PWD":/work --entrypoint /bin/bash \\
      opencfd/openfoam-default:2512 -c "bash /work/scripts/run_video_case.sh <case>"
Then, from the repository root:
    /Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_compare_video.py [video ...]

Writes results/video/<video>.mp4: 3840x2160 (4K), 30 fps, H.264 (ffmpeg -crf 18, yuv420p).
The heartbeat (0.857 s) is shown twice in 5 s each: the whole anastomosis, then a zoom on
the upper wall at the first suture line.
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from paraview.simple import *
from paraview import servermanager
from vtk.util.numpy_support import vtk_to_numpy

import analyze as a

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN_VIDEO = os.path.join(ROOT, "run_video")
VIDEO = os.path.join(ROOT, "results", "video")
os.makedirs(VIDEO, exist_ok=True)
W, H, HV = 3840, 2160, 620     # frame size and height of each flow view [px]
FPS = 30
T = a.T
U_MAX = 0.3                    # colour scale top [m/s]
ARROWS_X = 70                  # flow-direction arrows across the view
ARROW_GRIDS = {}               # id(view) -> (grid plane, arrow glyphs) of that view
SYSTOLE = (0.087, 0.367)       # flow upstroke to dicrotic notch [s]
PREVIEW = os.environ.get("PREVIEW")   # folder: write one PNG per shot there instead of a video

# video: (title, question, case A, label A, case B, label B)
VIDEOS = {
    "study1_direct_vs_graft": (
        "Study 1: sudden diameter steps",
        "Does a vein graft help when a 1 mm artery is joined to a 2 mm vessel?",
        "step1_direct_D2-2.0mm", "A. Direct suture: 1 mm artery joined to a 2 mm vessel (sudden step)",
        "step2_graft_D2-2.0mm_L5mm", "B. Vein graft 1.41 mm wide and 5 mm long in between (two smaller steps)"),
    "study2_step_vs_taper": (
        "Study 2: wedge-excision taper",
        "Does a gentle 7° taper (wedge excision) remove the disturbed flow of a 1 mm to 2 mm joint?",
        "step1_direct_D2-2.0mm", "A. Direct suture with a sudden step, 1 → 2 mm",
        "step5_direct_D2-2.0mm", "B. Direct suture with a 7° taper (wedge excision), 1 → 2 mm"),
    "study3_sutured_direct_vs_graft": (
        "Study 3: hand-sewn (sutured) anastomosis",
        "Does a vein graft still help when the joint has the shape of a usual hand-sewn anastomosis?",
        "step5_real_D2-2.0mm", "A. Hand-sewn direct suture, 1 → 2 mm (dilated small end, narrowed suture line)",
        "step5_real_graft_D2-2.0mm_L5mm", "B. Hand-sewn vein graft, 1.41 mm wide and 5 mm long, 1 → 1.41 → 2 mm"),
}
COLORS = ("tab:blue", "tab:orange")


def build_view(case):
    """Velocity, flow-direction arrows, backflow boundary and wall outline on the mid-plane."""
    r = OpenFOAMReader(FileName=os.path.join(RUN_VIDEO, case, case + ".foam"))
    r.MeshRegions = ["internalMesh"]
    r.CellArrays = ["U"]
    r.UpdatePipelineInformation()
    full = Reflect(Input=r, Plane="Y", CopyInput=1)
    sl = Slice(Input=MergeBlocks(Input=full))
    sl.SliceType = "Plane"
    sl.SliceType.Origin = [0, 0, 0]
    sl.SliceType.Normal = [0, 0, 1]
    pts = CellDatatoPointData(Input=sl)

    view = CreateView("RenderView")
    view.ViewSize = [W, HV]
    view.OrientationAxesVisibility = 0
    view.Background = [1, 1, 1]
    view.UseColorPaletteForBackground = 0

    disp = Show(pts, view)
    ColorBy(disp, ("POINTS", "U", "Magnitude"))
    lut = GetColorTransferFunction("U")
    lut.ApplyPreset("Turbo", True)
    lut.RescaleTransferFunction(0.0, U_MAX)
    lut.AutomaticRescaleRangeMode = "Never"
    disp.SetScalarBarVisibility(view, False)

    # white arrows on a fixed grid: direction of the blood flow (constant length). Streamlines
    # were tried first, but near the narrowed suture line they jump from frame to frame and
    # make the video flicker; arrows at fixed points stay steady.
    grid = Plane()
    th = Threshold(Input=ResampleWithDataset(SourceDataArrays=pts, DestinationMesh=grid),
                   Scalars=["POINTS", "vtkValidPointMask"], LowerThreshold=0.5, UpperThreshold=1.5)
    arrows = Glyph(Input=th, GlyphType="Arrow")
    arrows.OrientationArray = ["POINTS", "U"]
    arrows.ScaleArray = ["POINTS", "No scale array"]
    arrows.GlyphMode = "All Points"
    arrows.GlyphType.ShaftRadius = 0.06
    arrows.GlyphType.TipRadius = 0.16
    ad = Show(arrows, view)
    ad.ColorArrayName = ["POINTS", ""]
    ad.AmbientColor = ad.DiffuseColor = [1, 1, 1]

    # black line: axial velocity = 0, the edge of the backflow zone
    ct = Contour(Input=Calculator(Input=pts, ResultArrayName="Ux", Function="U_X"),
                 ContourBy=["POINTS", "Ux"], Isosurfaces=[0.0])
    cd = Show(ct, view)
    cd.ColorArrayName = ["POINTS", ""]
    cd.AmbientColor = cd.DiffuseColor = [0, 0, 0]
    cd.LineWidth = 6.0

    # dark grey vessel wall
    wall = FeatureEdges(Input=sl)
    wd = Show(wall, view)
    wd.ColorArrayName = ["POINTS", ""]
    wd.AmbientColor = wd.DiffuseColor = [0.3, 0.3, 0.3]
    wd.LineWidth = 5.0

    ARROW_GRIDS[id(view)] = (grid, arrows)
    Render(view)   # the first render resets the camera, so set the camera afterwards
    return r, view


def wall_data(case):
    """Per write time: x [mm], forward wall shear stress [Pa] on the lateral wall, backflow length [mm]."""
    pcs = a.pieces(case)
    r = OpenFOAMReader(FileName=os.path.join(RUN_VIDEO, case, case + ".foam"))
    r.MeshRegions = ["patch/wall"]
    r.CellArrays = ["wallShearStress"]
    r.UpdatePipelineInformation()
    cc = CellCenters(Input=MergeBlocks(Input=r))
    out = []
    for t in r.TimestepValues:
        cc.UpdatePipeline(t)
        d = servermanager.Fetch(cc)
        p = vtk_to_numpy(d.GetPoints().GetData())
        wss_x = vtk_to_numpy(d.GetPointData().GetArray("wallShearStress"))[:, 0] * a.RHO
        x, rr = p[:, 0] * 1e3, p[:, 1] / a.COS_A * 1e3
        lat = np.abs(rr - a.wall_radius(x, pcs)) < 0.01
        x, wss_x = x[lat], wss_x[lat]
        order = np.argsort(x)
        # OpenFOAM sign: forward flow gives wss_x < 0, so plot -wss_x (positive = forward)
        out.append((t, x[order], -wss_x[order], a.recirculation_length(x, wss_x, pcs)))
    Delete(cc)
    Delete(r)
    return out


def set_camera(view, xa, xb, yc):
    """Show x in [xa, xb] [mm], centred at height yc [mm], with ARROWS_X arrows across."""
    grid, arrows = ARROW_GRIDS[id(view)]
    dx = (xb - xa) / ARROWS_X
    hy = (xb - xa) / 2 * HV / W
    ny = max(2, round(2 * hy / dx))
    grid.Origin = [(xa + dx / 2) * 1e-3, (yc - hy + dx / 2) * 1e-3, 0]
    grid.Point1 = [(xb - dx / 2) * 1e-3, (yc - hy + dx / 2) * 1e-3, 0]
    grid.Point2 = [(xa + dx / 2) * 1e-3, (yc + hy - dx / 2) * 1e-3, 0]
    grid.XResolution, grid.YResolution = ARROWS_X - 1, ny - 1
    arrows.ScaleFactor = 0.8 * dx * 1e-3
    view.CameraParallelProjection = 1
    view.CameraPosition = [(xa + xb) / 2e3, yc * 1e-3, 1]
    view.CameraFocalPoint = [(xa + xb) / 2e3, yc * 1e-3, 0]
    view.CameraViewUp = [0, 1, 0]
    view.CameraParallelScale = (xb - xa) / 2e3 * HV / W


def shots(cases):
    """(title, xa, xb, yc) in mm, the same window for both cases (both start at the first suture)."""
    pcs = [a.pieces(c) for c in cases]
    x_step = sum(p[0] for p in pcs[0][:1])
    x_last = max(np.cumsum([0] + [p[0] for p in pc])[-2] for pc in pcs)
    d_max = max(max(p[1], p[2]) for pc in pcs for p in pc)
    xa = x_step - 2
    xb = max(x_last + 6, xa + 1.15 * d_max * W / HV)
    y_lo, y_hi = 0.25, d_max / 2 + 0.1
    za = x_step - 0.8
    zb = za + 1.1 * (y_hi - y_lo) * W / HV
    return x_step, [("Whole anastomosis", xa, xb, 0.0),
                    ("Zoom on the upper wall at the first suture line", za, zb, (y_lo + y_hi) / 2)]


def make_video(key):
    title, question, ca, la, cb, lb = VIDEOS[key]
    cases, labels = (ca, cb), (la, lb)
    x_step, shot_list = shots(cases)
    walls = [wall_data(c) for c in cases]
    views = [build_view(c) for c in cases]
    times = [list(rd.TimestepValues) for rd, _ in views]
    n = min(len(tt) for tt in times)
    t0 = times[0][0]

    fig = plt.figure(figsize=(19.2, 10.8), dpi=200)
    fig.text(0.01, 0.985, title, fontsize=22, va="top", weight="bold")
    fig.text(0.01, 0.945, question, fontsize=16, va="top")
    clock = fig.text(0.99, 0.985, "", fontsize=19, va="top", ha="right", family="monospace")
    phase = fig.text(0.99, 0.945, "", fontsize=16, va="top", ha="right", weight="bold")
    shot_txt = fig.text(0.99, 0.912, "", fontsize=14, va="top", ha="right", color="0.3")
    imgs, tops = [], (200, 200 + HV + 25)
    for k in range(2):
        ax = fig.add_axes([0, (H - tops[k] - HV) / H, 1, HV / H])
        ax.axis("off")
        imgs.append(ax.imshow(np.ones((HV, W, 3)), interpolation="none"))
        fig.text(0.01, (H - tops[k] - 8) / H, labels[k], fontsize=15, va="top", weight="bold",
                 color=COLORS[k], bbox=dict(facecolor="white", edgecolor=COLORS[k], alpha=0.9, pad=6))

    y_leg = (H - tops[1] - HV - 45) / H
    fig.text(0.01, y_leg, "Colour: blood speed.   White arrows: direction of the blood (pointing left = backwards).   "
             "Black line: edge of the backflow zone.",
             fontsize=13, va="center")
    cax = fig.add_axes([0.76, y_leg - 0.012, 0.21, 0.012])
    sm = plt.cm.ScalarMappable(cmap="turbo", norm=plt.Normalize(0, U_MAX))
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=np.arange(0, U_MAX + 1e-9, 0.05))
    cb.ax.tick_params(labelsize=11)
    cax.set_title("blood speed [m/s]", fontsize=12)

    ax1 = fig.add_axes([0.05, 0.07, 0.36, 0.17])
    tt = np.linspace(0, T, 400)
    ax1.plot(tt, a.inlet_flow(tt), color="tab:red", lw=2)
    ax1.axvspan(*SYSTOLE, color="tab:red", alpha=0.07)
    ax1.set_xlim(0, T)
    ax1.set_xlabel("time in the heartbeat [s] (70 beats per minute)", fontsize=12)
    ax1.set_ylabel("blood flow [mL/s]", fontsize=12)
    ax1.set_title("Blood flow from the 1 mm donor artery (shaded: systole)", fontsize=12)
    ax1.grid(alpha=0.3)
    marker = ax1.axvline(0, color="k", lw=2)

    ax2 = fig.add_axes([0.48, 0.07, 0.49, 0.17])
    # a few faces on the steep sutured wall give extreme values; keep the axis readable
    y_top = min(8.0, 1.1 * max(w[2].max() for wd in walls for w in wd))
    y_bot = max(-1.5, min(-0.5, 1.2 * min(w[2].min() for wd in walls for w in wd)))
    ax2.axhspan(y_bot, 0, color="tab:red", alpha=0.08)
    ax2.axhline(0, color="k", lw=1)
    # A thin on top of a thick B, so both stay visible where they coincide (upstream of the suture)
    lines = [ax2.plot([], [], color=COLORS[k], lw=(2.5, 5)[k], zorder=(3, 2)[k],
                      label=labels[k][:2].strip(" ."))[0] for k in range(2)]
    ax2.fill_between([], [], color="tab:red", alpha=0.08, label="below 0: blood flows backwards along the wall")
    ax2.legend(loc="upper right", fontsize=11)
    ax2.set_ylim(y_bot, y_top)
    ax2.set_xlabel("distance from the first suture line [mm]", fontsize=12)
    ax2.set_ylabel("wall shear stress [Pa]", fontsize=12)
    ax2.grid(alpha=0.3)
    zoom_box = ax2.axvspan(0, 0, color="0.5", alpha=0.12)
    wall_title = ax2.set_title("", fontsize=12)

    tmp = tempfile.mkdtemp(prefix=f"{key}_")
    raw = os.path.join(tmp, "raw.png")
    i = 0
    for shot, xa, xb, yc in shot_list:
        shot_txt.set_text(shot)
        ax2.set_xlim(shot_list[0][1] - x_step, shot_list[0][2] - x_step)
        zoom_box.set_visible(xa != shot_list[0][1])
        zoom_box.set_xy([[xa - x_step, 0], [xa - x_step, 1], [xb - x_step, 1], [xb - x_step, 0]])
        for k, (_, view) in enumerate(views):
            set_camera(view, xa, xb, yc)
        frames = range(n)
        if PREVIEW:   # one frame at peak systole per shot, kept as PNG
            frames = [min(range(n), key=lambda j: abs(times[0][j] - t0 - 0.166))]
        for j in frames:
            tc = times[0][j] - t0
            for k, (_, view) in enumerate(views):
                view.ViewTime = times[k][j]
                Render(view)
                SaveScreenshot(raw, view, ImageResolution=[W, HV])
                imgs[k].set_data(plt.imread(raw)[:, :, :3])
                _, x, wss, _ = walls[k][j]
                lines[k].set_data(x - x_step, wss)
            marker.set_xdata([tc, tc])
            clock.set_text(f"t = {tc:.3f} s")
            sys_on = SYSTOLE[0] <= tc < SYSTOLE[1]
            phase.set_text("systole (heart contracting)" if sys_on else "diastole (heart filling)")
            phase.set_color("tab:red" if sys_on else "tab:blue")
            wall_title.set_text(f"Wall shear stress along the upper wall now.   Backflow zone: "
                                f"A {walls[0][j][3]:.2f} mm,  B {walls[1][j][3]:.2f} mm")
            fig.savefig(os.path.join(tmp, f"f_{i:04d}.png"), dpi=200)
            i += 1
    plt.close(fig)
    if PREVIEW:
        for f in sorted(os.listdir(tmp)):
            if f.startswith("f_"):
                os.replace(os.path.join(tmp, f), os.path.join(PREVIEW, f"{key}_{f}"))
        return

    out = os.path.join(VIDEO, f"{key}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(tmp, "f_%04d.png"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", out], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    for _, view in views:
        Delete(view)
    for s in list(GetSources().values()):
        Delete(s)
    print(f"ok {out}: {i} frames, {i / FPS:.0f} s, {os.path.getsize(out) / 1e6:.1f} MB")


for key in sys.argv[1:] or list(VIDEOS):
    make_video(key)
