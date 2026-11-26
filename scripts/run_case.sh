#!/bin/bash
# Runs one case INSIDE the OpenFOAM container: /work/run/<case>
# Usage: run_case.sh <case-name>
set -e
source /usr/lib/openfoam/openfoam2512/etc/bashrc 2>/dev/null || true
name="$1"
rm -rf "/work/run/$name"
mkdir -p /work/run
cp -r "/work/experiments/$name" "/work/run/$name"
cd "/work/run/$name"
touch "$name.foam"
blockMesh  > log.blockMesh  2>&1
checkMesh  > log.checkMesh  2>&1
pimpleFoam > log.pimpleFoam 2>&1
echo "done: $name"
