#!/bin/bash
# Runs every case in experiments/ in parallel inside Docker (one core each).
# Usage: scripts/run_all.sh [case-name ...]
set -e
cd "$(dirname "$0")/.."
cases=("$@")
[ ${#cases[@]} -eq 0 ] && cases=($(cd experiments && ls -d step*))
docker run --rm -u "$(id -u)":"$(id -g)" -v "$PWD":/work \
  --entrypoint /bin/bash opencfd/openfoam-default:2512 -c "
    for c in ${cases[*]}; do bash /work/scripts/run_case.sh \$c & done; wait"
