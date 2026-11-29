#!/bin/bash
# Re-runs only the 3rd heartbeat of a finished case with 150 writes per beat, for a video.
# Runs INSIDE the OpenFOAM container. Restarts from run/<case> at t = 2T and writes run_video/<case>
# Usage (from the repository root):
#   docker run --rm -u "$(id -u)":"$(id -g)" -v "$PWD":/work --entrypoint /bin/bash \
#     opencfd/openfoam-default:2512 -c "bash /work/scripts/run_video_case.sh <case>"
set -e
source /usr/lib/openfoam/openfoam2512/etc/bashrc 2>/dev/null || true
name="$1"
src="/work/run/$name"
dst="/work/run_video/$name"
t2=$(ls "$src" | grep -E '^1\.71[0-9]*$' | head -1)   # write at t = 2T = 1.714 s
[ -n "$t2" ] || { echo "no restart time at 2T in $src"; exit 1; }
rm -rf "$dst"
mkdir -p "$dst"
cp -r "$src/constant" "$src/system" "$src/$t2" "$dst/"
cd "$dst"
sed -i 's|^writeInterval .*|writeInterval   0.005713333;   // T/150 for the video|' system/controlDict
touch "$name.foam"
pimpleFoam > log.pimpleFoam 2>&1
echo "done: video $name"
