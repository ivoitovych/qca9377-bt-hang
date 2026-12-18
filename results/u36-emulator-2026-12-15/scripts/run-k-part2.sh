#!/bin/sh
# Step 9 part 2: A/B at the chosen delay (ms, default 0), N runs (default 100) on K-before and K-after in parallel.
# Usage: run-k-part2.sh [delay ms] [runs]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
d=${1:-0}
n=${2:-100}
echo "== part 2 delay $d runs $n $(date -Is)"
$s/run-k.sh k9-p2-before k-before $n $d > /dev/null 2>&1 &
$s/run-k.sh k9-p2-after k-after $n $d > /dev/null 2>&1 &
wait
echo "== done $(date -Is)"
