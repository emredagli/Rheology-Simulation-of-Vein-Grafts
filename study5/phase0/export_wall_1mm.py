"""ParaView batch: wall data of the 1 mm regression runs, same export as scripts/paraview_post.py.

Writes run/study5_phase0/_wall/<case>_wall_{mean,peak}.csv (outside git) for the original
1 mm runs in run/ and their Phase 0 reruns in run/study5_phase0/.

Usage (from the repository root):
    /Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch study5/phase0/export_wall_1mm.py
"""
import os
from paraview.simple import *

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "run", "study5_phase0", "_wall")
os.makedirs(OUT, exist_ok=True)
T_PEAK = 2 * 0.857 + 0.157   # peak systole in the 3rd heartbeat, as in paraview_post.py
CASES = [os.path.join(ROOT, "run", c) for c in ("step1_direct_D2-2.0mm", "step5_real_D2-2.0mm")] + \
        [os.path.join(ROOT, "run", "study5_phase0", c) for c in (
            "reg_step1_direct_D2-2.0mm_co025", "reg_step1_direct_D2-2.0mm_nomp",
            "reg_step1_direct_D2-2.0mm_nomp_co025", "reg_step5_real_D2-2.0mm_nomp")]

for case_dir in CASES:
    name = os.path.basename(case_dir)
    r = OpenFOAMReader(FileName=os.path.join(case_dir, name + ".foam"))
    r.MeshRegions = ["patch/wall"]
    r.CellArrays = ["wallShearStress", "wallShearStressMean", "magWSSMean"]
    r.UpdatePipelineInformation()
    times = list(r.TimestepValues)
    cc = CellCenters(Input=MergeBlocks(Input=r))
    for tag, t in (("mean", times[-1]), ("peak", min(times, key=lambda x: abs(x - T_PEAK)))):
        cc.UpdatePipeline(t)
        SaveData(os.path.join(OUT, f"{name}_wall_{tag}.csv"), proxy=cc,
                 PointDataArrays=["wallShearStress", "wallShearStressMean", "magWSSMean"])
    Delete(cc)
    Delete(r)
    print("exported", name)
