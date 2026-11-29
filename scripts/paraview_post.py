"""ParaView batch script: wall data export (CSV) + screenshots for every case.

Usage (from the repository root):
    /Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_post.py [case ...]

For each run/<case>/ it writes
    results/data/<case>_wall_mean.csv   time-averaged WSS on the wall (cycles 2-3)
    results/data/<case>_wall_peak.csv   instantaneous WSS at peak systole (cycle 3)
    results/img/<case>.png              velocity + streamlines at peak systole
    results/data/<case>_wall_radius.csv wall radius at the middle of every cylindrical
                                        section over the 3rd heartbeat (step6 cases)
"""
import os
import re
import sys
from paraview.simple import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(ROOT, "run")
DATA = os.path.join(ROOT, "results", "data")
IMG = os.path.join(ROOT, "results", "img")
os.makedirs(DATA, exist_ok=True)
os.makedirs(IMG, exist_ok=True)

T = 0.857
T_PEAK = 2 * T + 0.157       # peak systole in the 3rd heartbeat


def sections(case_dir):
    """Read the (length, max diameter) of every piece (cylinder or taper) from the blockMeshDict header."""
    txt = open(os.path.join(case_dir, "system", "blockMeshDict")).read()
    return [(float(l), max(float(d or 0), float(d1 or 0)))
            for _, d1, d, l in re.findall(r"(?:taper ([\d.]+)-([\d.]+) mm [\w.:]+|D=([\d.]+) mm), L=([\d.]+) mm", txt)]


def reader_for(case_dir, regions):
    name = os.path.basename(case_dir)
    r = OpenFOAMReader(FileName=os.path.join(case_dir, name + ".foam"))
    r.MeshRegions = regions
    r.CellArrays = ["U", "p", "wallShearStress", "wallShearStressMean", "magWSSMean"]
    r.UpdatePipelineInformation()
    return r


def closest(times, t):
    return min(times, key=lambda x: abs(x - t))


def export_wall(case_dir, name):
    r = reader_for(case_dir, ["patch/wall"])
    times = list(r.TimestepValues)
    cc = CellCenters(Input=MergeBlocks(Input=r))
    for tag, t in (("mean", times[-1]), ("peak", closest(times, T_PEAK))):
        cc.UpdatePipeline(t)
        SaveData(os.path.join(DATA, f"{name}_wall_{tag}.csv"), proxy=cc,
                 PointDataArrays=["wallShearStress", "wallShearStressMean", "magWSSMean"])
    Delete(cc)
    if name.startswith("step6"):
        export_radius(r, times, case_dir, name)
    Delete(r)


def export_radius(r, times, case_dir, name):
    """Wall radius [mm] at the middle of every cylindrical section, 3rd heartbeat."""
    import numpy as np
    from paraview import servermanager as sm
    from vtk.util.numpy_support import vtk_to_numpy
    txt = open(os.path.join(case_dir, "system", "blockMeshDict")).read()
    pcs = re.findall(r"(?:taper [\d.]+-[\d.]+ mm [\w.:]+|D=([\d.]+) mm), L=([\d.]+) mm", txt)
    mids, x = [], 0.0
    for d, l in pcs:
        if d:
            mids.append(x + float(l) / 2 if x + float(l) < 15 else x + 2.0)  # long recipient: 2 mm in
        x += float(l)
    m = MergeBlocks(Input=r)
    with open(os.path.join(DATA, f"{name}_wall_radius.csv"), "w") as f:
        f.write("t," + ",".join(f"r_at_x{xm:g}mm" for xm in mids) + "\n")
        for t in times:
            if t < 2 * T - 1e-6:
                continue
            m.UpdatePipeline(t)
            P = vtk_to_numpy(sm.Fetch(m).GetPoints().GetData())
            px, pr = P[:, 0] * 1e3, np.hypot(P[:, 1], P[:, 2]) * 1e3
            rs = [pr[np.abs(px - xm) < 0.3].max() for xm in mids]   # lateral wall, no step faces here
            f.write(f"{t:.6g}," + ",".join(f"{v:.7g}" for v in rs) + "\n")
    Delete(m)


def screenshot(case_dir, name):
    secs = sections(case_dir)
    x_step = secs[0][0] * 1e-3                 # first suture line (or taper start) [m]
    x_last = sum(l for l, _ in secs[:-1]) * 1e-3   # last suture line (or taper end) [m]
    r_max = max(d for _, d in secs) / 2 * 1e-3

    r = reader_for(case_dir, ["internalMesh"])
    t = closest(list(r.TimestepValues), T_PEAK)
    full = Reflect(Input=r, Plane="Y", CopyInput=1)   # mirror the wedge -> full vessel section
    merged = MergeBlocks(Input=full)

    view = CreateView("RenderView")
    view.ViewSize = [1800, 700]
    view.ViewTime = t
    view.OrientationAxesVisibility = 0
    view.Background = [1, 1, 1]
    view.UseColorPaletteForBackground = 0

    # Mid-plane slice (z = 0) of the mirrored wedge: a clean 2D section.
    sl = Slice(Input=merged)
    sl.SliceType = "Plane"
    sl.SliceType.Origin = [0, 0, 0]
    sl.SliceType.Normal = [0, 0, 1]
    pts = CellDatatoPointData(Input=sl)

    disp = Show(pts, view)
    ColorBy(disp, ("POINTS", "U", "Magnitude"))
    lut = GetColorTransferFunction("U")
    lut.ApplyPreset("Turbo", True)
    lut.RescaleTransferFunction(0.0, 0.25)
    lut.AutomaticRescaleRangeMode = "Never"
    bar = GetScalarBar(lut, view)
    bar.Title = "Velocity |U| [m/s]"
    bar.ComponentTitle = ""
    bar.TitleColor = bar.LabelColor = [0, 0, 0]
    bar.Orientation = "Horizontal"
    bar.WindowLocation = "Any Location"
    bar.Position = [0.62, 0.04]
    bar.ScalarBarLength = 0.33
    disp.SetScalarBarVisibility(view, True)

    # White streamlines seeded on radial lines before and after each suture line.
    seeds_x = sorted({x_step - 1e-3, x_step + 0.15e-3, x_last + 0.15e-3, x_last + 1.5e-3})
    for xs in seeds_x:
        st = StreamTracer(Input=pts, SeedType="Line")
        st.Vectors = ["POINTS", "U"]
        st.SurfaceStreamlines = 1
        st.SeedType.Point1 = [xs, -0.995 * r_max, 0]
        st.SeedType.Point2 = [xs, 0.995 * r_max, 0]
        st.SeedType.Resolution = 30
        st.IntegrationDirection = "BOTH"
        st.MaximumStreamlineLength = 0.05
        sd = Show(st, view)
        ColorBy(sd, None)
        sd.AmbientColor = sd.DiffuseColor = [1, 1, 1]
        sd.LineWidth = 1.0

    # Black line: boundary of the backflow (recirculation) zone, where U_x = 0.
    ux = Calculator(Input=pts, ResultArrayName="Ux", Function="U_X")
    ct = Contour(Input=ux, ContourBy=["POINTS", "Ux"], Isosurfaces=[0.0])
    cd = Show(ct, view)
    cd.ColorArrayName = ["POINTS", ""]
    cd.AmbientColor = cd.DiffuseColor = [0, 0, 0]
    cd.LineWidth = 3.0

    txt = Text(Text=f"{name}   |   peak systole, t = {t:.3f} s   |   black line: axial velocity = 0 (backflow between it and the wall)")
    td = Show(txt, view)
    td.Color = [0, 0, 0]
    td.FontSize = 22
    td.WindowLocation = "Upper Left Corner"

    x0, x1 = x_step - 2e-3, x_last + 7e-3
    Render(view)   # the first render resets the camera, so set it afterwards
    view.CameraParallelProjection = 1
    view.CameraPosition = [(x0 + x1) / 2, 0, 1]
    view.CameraFocalPoint = [(x0 + x1) / 2, 0, 0]
    view.CameraViewUp = [0, 1, 0]
    view.CameraParallelScale = (x1 - x0) / 2 * 700 / 1800
    Render(view)
    SaveScreenshot(os.path.join(IMG, f"{name}.png"), view, ImageResolution=[1800, 700])
    Delete(view)
    for s in list(GetSources().values()):
        Delete(s)


cases = sys.argv[1:] or sorted(c for c in os.listdir(RUN) if c.startswith("step"))
for name in cases:
    case_dir = os.path.join(RUN, name)
    export_wall(case_dir, name)
    screenshot(case_dir, name)
    print("ok", name)
