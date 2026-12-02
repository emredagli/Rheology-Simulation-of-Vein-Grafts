#!/bin/bash
# Runs Study 5 Phase 0 cases in parallel inside Docker (one core each).
# Cases: study5/phase0/cases/<case>  ->  output: run/study5_phase0/<case>
# Usage: study5/phase0/run.sh [case-name ...]   (no names: all cases)
set -e
cd "$(dirname "$0")/../.."
cases=("$@")
[ ${#cases[@]} -eq 0 ] && cases=($(cd study5/phase0/cases && ls -d *))
docker run --rm -u "$(id -u)":"$(id -g)" -v "$PWD":/work \
  --entrypoint /bin/bash opencfd/openfoam-default:2512 -c '
    source /usr/lib/openfoam/openfoam2512/etc/bashrc 2>/dev/null || true
    one() {
      d=/work/run/study5_phase0/$1
      rm -rf "$d"; mkdir -p /work/run/study5_phase0
      cp -r "/work/study5/phase0/cases/$1" "$d"; cd "$d"; touch "$1.foam"
      app=$(foamDictionary -entry application -value system/controlDict)
      blockMesh > log.blockMesh 2>&1
      checkMesh > log.checkMesh 2>&1
      postProcess -func writeCellCentres -time 0 > log.cellCentres 2>&1
      $app > log.solver 2>&1 && echo "done: $1" || echo "FAILED: $1"
    }
    for c in '"${cases[*]}"'; do one $c & done; wait'
