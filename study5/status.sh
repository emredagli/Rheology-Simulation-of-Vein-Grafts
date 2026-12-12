#!/bin/bash
# Progress of every Study 5 batch: finished cases, and per running case the percentage and remaining time.
cd "$(dirname "$0")/../run/study5" || exit 1
date; docker ps --format '{{.Names}} {{.Status}}'; echo "failed: $(grep -c FAILED _status.log)"
now=$(date +%s)
for Q in _queue_*.txt; do
  # only "done" lines written after the queue was created count (a rerun reuses the case name);
  # the log has container time (UTC)
  since=$(date -u -r "$(stat -f %m $Q)" +%F_%T)
  isdone() { awk -v s="$since" '$1 >= s' _status.log | grep -q "done: $1 "; }
  d=0; n=0; for c in $(cat $Q); do n=$((n+1)); isdone $c && d=$((d+1)); done
  [ $d -eq $n ] && { echo "== $Q done $d/$n"; continue; }
  echo "== $Q done $d/$n"
  for c in $(cat $Q); do
    isdone $c && continue; [ -f $c/log.solver ] || continue
    t=$(grep "^Time = " $c/log.solver | tail -1 | awk '{print $3}' | tr -d s)
    e=$(grep -E "^endTime" $c/system/controlDict | awk '{print $2}' | tr -d ';')
    el=$((now - $(stat -f %B $c/log.solver)))
    python3 -c "t=float('${t:-0}') or 1e-9;e=float('$e');el=$el;print(f'  $c {100*t/e:.0f}% elapsed {el/60:.0f} min, remaining ~{el*(e-t)/t/3600:.1f} h')"
  done
done
