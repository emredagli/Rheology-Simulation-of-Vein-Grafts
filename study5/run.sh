#!/bin/bash
# Runs Study 5 cases inside Docker, JOBS at a time (one core each).
# Cases: study5/cases/<case>  ->  output: run/study5/<case>
# Usage: [JOBS=9] [NAME=batch1] study5/run.sh case-name [case-name ...]
# With CLAIM=tag several containers can share overlapping case lists: each case runs once.
# With NAME the container runs detached (docker logs / docker wait NAME); every finished
# case adds a line to run/study5/_status.log.
set -e
cd "$(dirname "$0")/.."
[ $# -eq 0 ] && { echo "usage: study5/run.sh case-name ..."; exit 1; }
mode=(--rm); [ -n "$NAME" ] && mode=(-d --name "$NAME")
mkdir -p run/study5
[ -n "$CLAIM" ] && mkdir -p "run/study5/_claim_$CLAIM"
queue=run/study5/_queue_${NAME:-$$}.txt
printf "%s\n" "$@" | tr -s " \n" "\n\n" | grep -v "^$" > "$queue"
docker run "${mode[@]}" -u "$(id -u)":"$(id -g)" -v "$PWD":/work -e JOBS="${JOBS:-9}" -e QUEUE="/work/$queue" -e CLAIM="$CLAIM" \
  --entrypoint /bin/bash opencfd/openfoam-default:2512 -c '
    source /usr/lib/openfoam/openfoam2512/etc/bashrc 2>/dev/null || true
    one() {
      d=/work/run/study5/$1
      if [ -n "$CLAIM" ]; then mkdir "/work/run/study5/_claim_$CLAIM/$1" 2>/dev/null || return 0; fi
      rm -rf "$d"
      cp -r "/work/study5/cases/$1" "$d" && cd "$d" || { echo "$(date +%F_%T) FAILED (copy): $1" | tee -a /work/run/study5/_status.log; return; }
      touch "$1.foam"
      app=$(foamDictionary -entry application -value system/controlDict)
      blockMesh > log.blockMesh 2>&1 && checkMesh > log.checkMesh 2>&1 || { echo "$(date +%F_%T) FAILED (mesh): $1" | tee -a /work/run/study5/_status.log; return; }
      start=$(date +%s)
      if $app > log.solver 2>&1; then msg="done: $1 ($(( $(date +%s) - start )) s)"; else
        msg="FAILED: $1"; [ -n "$CLAIM" ] && rmdir "/work/run/study5/_claim_$CLAIM/$1" 2>/dev/null
      fi
      rm -rf dynamicCode
      echo "$(date +%F_%T) $msg" | tee -a /work/run/study5/_status.log
    }
    export -f one
    xargs -P "$JOBS" -I{} bash -c "one {}" < "$QUEUE"'
