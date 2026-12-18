#!/bin/sh
# Step 9 part 1: page-back delay sweep on K-before, 20 runs per delay, two streams in parallel.
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
(
for d in 0 100 200; do
    echo "== A delay $d $(date -Is)"
    $s/run-k.sh k9-p1-d$d k-before 20 $d > /dev/null 2>&1
done
echo "== A done"
) &
(
for d in 500 1400; do
    echo "== B delay $d $(date -Is)"
    $s/run-k.sh k9-p1-d$d k-before 20 $d > /dev/null 2>&1
done
echo "== B done"
) &
wait
echo "== done $(date -Is)"
