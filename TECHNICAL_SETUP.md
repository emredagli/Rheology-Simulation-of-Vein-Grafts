# Technical setup: running the simulations and opening the results

[Overview (README)](README.md) · **Technical setup**

This guide is for someone new to the repository. It explains how to install the
tools on macOS and Windows, run one OpenFOAM case, run the post-processing scripts,
and open the results in ParaView.

## Contents

- [What you need](#what-you-need)
- [macOS setup](#macos-setup)
- [Windows setup](#windows-setup)
- [First test: run one case](#first-test-run-one-case)
- [Run several cases and the analysis](#run-several-cases-and-the-analysis)
- [Open the results in ParaView](#open-the-results-in-paraview)
- [Tips](#tips)
- [Troubleshooting](#troubleshooting)

## What you need

| Tool | Version | Used for |
|---|---|---|
| Git | any | cloning the repository |
| Docker Desktop | recent | runs OpenFOAM in a container, so OpenFOAM itself needs no installation |
| OpenFOAM image `opencfd/openfoam-default:2512` | v2512 | the solver (`blockMesh`, `pimpleFoam`), pulled by Docker |
| ParaView | 6.x | viewing results, and `pvbatch` for the post-processing scripts |
| Python 3 with numpy and matplotlib | 3.10 or newer | metrics, tables and graphs |
| ffmpeg | any | only for the Study 4 videos |

Disk and time:

- A simple case (Study 1) takes about **5 minutes** on one core and about 65 to 120 MB
  in `run/`.
- The sutured (Study 3) and compliant-wall (Study 4) cases have a much finer mesh
  near the suture lines and take **2 to 4 hours** each.
- All cases together need about **19 GB** in `run/`. `scripts/run_all.sh` runs every
  case it is given in parallel, one core each.
- Neither `run/` (solver output) nor `results/video/` is in git. The videos are
  shared through Google Drive ([shared folder](https://drive.google.com/drive/folders/16dngKU7HhURb8KmF1R8l4wt8pDQRjPmd)).

## macOS setup

Tested on macOS 15 with Apple Silicon (M-series). Intel Macs work the same way.

1. **Docker Desktop:** download it from
   [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/),
   install it and start it once. In *Settings → Resources*, give it as many CPUs as
   you want to run cases in parallel (for example 8 to 10) and at least 8 GB of memory.
2. **OpenFOAM image** (about 1.3 GB; there is a native arm64 build for Apple Silicon):

   ```bash
   docker pull opencfd/openfoam-default:2512
   ```

3. **ParaView:** download the macOS `.dmg` for your chip (arm64 or x86_64) from
   [paraview.org/download](https://www.paraview.org/download/) and drag ParaView to
   *Applications*. `pvbatch` is then inside the app, for example:

   ```bash
   /Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch --version
   ```

   The commands in this repository use that path. With another version, change the
   app name in the commands.
4. **Python, numpy, matplotlib and ffmpeg** (with [Homebrew](https://brew.sh)):

   ```bash
   brew install python ffmpeg
   ```

   ```bash
   python3 -m pip install numpy matplotlib
   ```

5. **Clone the repository:**

   ```bash
   git clone https://github.com/emredagli/Rheology-Simulation-of-Vein-Grafts.git
   ```

## Windows setup

The scripts are bash scripts, so on Windows everything runs inside **WSL 2**
(Windows Subsystem for Linux) with Ubuntu. ParaView can stay a normal Windows program.
The author works on macOS; the Windows steps follow the standard Docker and WSL
documentation but have not been run on a Windows machine for this project.

1. **WSL 2 with Ubuntu:** open PowerShell as administrator and run

   ```bash
   wsl --install -d Ubuntu
   ```

   Restart Windows, open *Ubuntu* from the Start menu and create a Linux user.
2. **Docker Desktop:** install it from
   [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/).
   In *Settings → General* keep *Use the WSL 2 based engine* on, and in
   *Settings → Resources → WSL integration* turn on *Ubuntu*. Check in the Ubuntu
   terminal:

   ```bash
   docker run --rm hello-world
   ```

3. **OpenFOAM image** (in the Ubuntu terminal):

   ```bash
   docker pull opencfd/openfoam-default:2512
   ```

4. **Python and ffmpeg** (in the Ubuntu terminal):

   ```bash
   sudo apt update && sudo apt install -y git python3 python3-numpy python3-matplotlib ffmpeg
   ```

5. **Clone the repository inside the Linux file system** (your Ubuntu home folder),
   not under `/mnt/c/...`. On `/mnt/c` the solver is many times slower and file
   permissions break the Docker mount.

   ```bash
   cd ~ && git clone https://github.com/emredagli/Rheology-Simulation-of-Vein-Grafts.git
   ```

6. **ParaView for Windows:** install the Windows `.msi` from
   [paraview.org/download](https://www.paraview.org/download/). Windows programs see
   the Ubuntu files under `\\wsl.localhost\Ubuntu\home\<your-linux-user>\`, so a case
   is at for example
   `\\wsl.localhost\Ubuntu\home\<user>\Rheology-Simulation-of-Vein-Grafts\run\step1_direct_D2-2.0mm\step1_direct_D2-2.0mm.foam`.
7. **pvbatch for the post-processing scripts:** the simplest way is the Linux build
   of ParaView inside Ubuntu. Download the Linux `.tar.gz` from
   [paraview.org/download](https://www.paraview.org/download/) (choose the
   *osmesa* or *egl* variant, which renders without a screen), unpack it in your
   home folder and use its `bin/pvbatch` wherever this repository writes
   `/Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch`.

From here on, Windows users type every command in the **Ubuntu terminal**, in the
repository folder.

## First test: run one case

Every case is a folder in `experiments/` (generated by `scripts/make_cases.py`).
`scripts/run_all.sh` copies it to `run/<case>/` and runs `blockMesh`, `checkMesh`
and `pimpleFoam` inside the OpenFOAM container. Start with a simple case:

```bash
cd Rheology-Simulation-of-Vein-Grafts
```

```bash
scripts/run_all.sh step1_direct_D2-2.0mm
```

After about 5 minutes it prints `done: step1_direct_D2-2.0mm`. Check the result:

```bash
tail -3 run/step1_direct_D2-2.0mm/log.pimpleFoam
```

The last lines show `End`. `run/step1_direct_D2-2.0mm/` now holds one folder per
saved time (0 to 2.571 s, three heartbeats), the logs and
`step1_direct_D2-2.0mm.foam`, the empty file that ParaView opens.

Make the wall data and the picture for this case, then the metrics:

```bash
/Applications/ParaView-6.1.0-RC1.app/Contents/bin/pvbatch scripts/paraview_post.py step1_direct_D2-2.0mm
```

```bash
python3 scripts/analyze.py
```

`paraview_post.py` writes `results/data/<case>_wall_*.csv` and
`results/img/<case>.png`. `analyze.py` reads every case that has wall data and writes
`results/metrics.md` and `results/metrics.csv`.

## Run several cases and the analysis

```bash
scripts/run_all.sh step1_direct_D2-1.5mm step2_graft_D2-2.0mm_L5mm
```

Without names, `run_all.sh` runs **all** cases at once, which takes many hours and
19 GB. Pass names instead, at most about as many as Docker has CPUs. Long runs can be
followed with:

```bash
grep "^Time = " run/step2_graft_D2-2.0mm_L5mm/log.pimpleFoam | tail -1
```

The full order of all post-processing commands is in the README under
[How to reproduce](README.md#how-to-reproduce). To add a case, add one line to
`CASES` in `scripts/make_cases.py`, run `python3 scripts/make_cases.py` and run the
new case.

## Open the results in ParaView

1. **Open the case:** start ParaView, choose *File → Open* and select
   `run/<case>/<case>.foam`. In the *Properties* panel on the left, check that
   *Mesh Regions* has `internalMesh` ticked, then click **Apply**.
2. **Go to peak systole:** the time selector in the toolbar at the top lists the saved
   times. The most useful time is **1.86 s**, peak systole of the 3rd heartbeat, the
   moment the images in this repository show. The 1st heartbeat is the start-up and is
   not used for any result.
3. **Colour by velocity:** in the toolbar, change the colouring from *Solid Color* to
   `U` and *Magnitude*. Use *Rescale to Data Range* if the colours look flat.

   What you see is a thin wedge, not a tube: the model is **axisymmetric**, a 5° slice
   of the vessel around its axis. That is why it looks like a sliver in 3D:

   ![The raw 5 degree wedge after Apply, coloured by velocity](docs/img/setup_paraview_wedge.png)

4. **See the full vessel section:** with the reader selected, add *Filters →
   Alphabetical → Reflect*, set *Plane* to `Y` and click **Apply** (this mirrors the
   wedge across the axis). Then add *Filters → Slice* on the Reflect output, set
   *Normal* to `0, 0, 1`, untick *Show Plane* and click **Apply**. Colour the slice by
   `U` and press the *2D* button above the view. Now you see a longitudinal section
   through the whole vessel, here a vein graft from 1 to 1.41 to 2 mm:

   ![Reflect plus Slice: longitudinal section coloured by velocity](docs/img/setup_paraview_slice.png)

5. **Plot values along a line:** select the Reflect output and add
   *Filters → Data Analysis → Plot Over Line*. Set *Point1* to `0, 0, 0` and *Point2*
   to `0.03, 0, 0` (the axis, in metres) and click **Apply**. A chart opens; in its
   properties show only `U_X`. The axial velocity on the axis drops at each suture
   line as the vessel gets wider:

   ![Plot Over Line: axial velocity along the axis](docs/img/setup_paraview_plot.png)

6. **Look at the wall shear stress:** open the `.foam` file a second time, set
   *Mesh Regions* to `patch/wall` only and *Cell Arrays* to `wallShearStressMean` and
   `magWSSMean`, click **Apply**, go to the **last** time step (2.571 s) and colour by
   `magWSSMean`. That is the time-averaged wall shear over heartbeats 2 and 3.
7. **Streamlines (optional):** on the Slice output add *Filters → Cell Data to Point
   Data*, then *Filters → Stream Tracer* with *Seed Type* `Line` across the vessel
   just after a suture line, and *Surface Streamlines* ticked. The ready-made images in
   `results/img/` were made this way by `scripts/paraview_post.py`; reading that
   script is the fastest way to see every setting.

The images above were rendered with ParaView 6.1 from
`run/step2_graft_D2-2.0mm_L5mm`, using exactly the filters and settings of steps 3
to 5.

## Tips

- **Units are SI:** lengths in metres (a 1 mm vessel has a radius of 0.0005), velocity
  in m/s, time in s.
- **Pressure and wall shear are kinematic.** `pimpleFoam` stores p and
  `wallShearStress` divided by the blood density. Multiply by 1060 kg/m³ to get Pa,
  as `scripts/analyze.py` does (`RHO = 1060.0`).
- **Patch names:** `inlet`, `outlet`, `wall`, and `front` / `back` (the two wedge
  faces).
- **Ready-made data:** `run/<case>/postProcessing/` holds the inlet pressure
  (`pInlet`) and the wall shear stress over time; the compliant cases also have the
  flow rates. These are plain text files, readable with Python without ParaView.
- **Save your ParaView setup** with *File → Save State* (`.pvsm`) and load it for
  another case with *File → Load State*, choosing *Search files under specified
  directory*.
- **Large runs:** close ParaView while many cases run; it competes for memory.
- **Do not edit `run/`:** `run_all.sh` deletes and rebuilds `run/<case>/` every time
  the case is run. Change `scripts/make_cases.py` or `scripts/case_template/` instead.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop is not running. Start it and wait until it says *running*. |
| `permission denied` when running `scripts/run_all.sh` | The script lost its execute bit (for example after copying on Windows). Run `chmod +x scripts/*.sh`. |
| Windows: the run is extremely slow or files are missing | The repository is under `/mnt/c/...`. Clone it again in the Ubuntu home folder. |
| `log.pimpleFoam` ends without `End` | Read the last 30 lines of the log. `FOAM FATAL` or `nan` means the case diverged; compare `system/` with a case that works. |
| ParaView shows nothing after *Apply* | *Mesh Regions* is empty or only a patch is ticked; tick `internalMesh`. |
| ParaView colours are all one colour | Click *Rescale to Data Range*, or check that the time is not 0 (the fluid is at rest at t = 0). |
| `pvbatch: command not found` | Use the full path to `pvbatch` (macOS: inside the `.app`; Linux: `bin/` of the unpacked folder). |
