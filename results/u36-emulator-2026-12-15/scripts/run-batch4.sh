#!/bin/sh
# Page-back delay variants on master: 0.2 s and 5 s, 10 runs each (raw logs of normal runs not kept).
# Usage: run-batch4.sh [tag]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
tag=${1:-batch4}
export U36_RAW=anomaly
export U36_REPS=10
export U36_HOST0=master
export U36_DELAY_MS=200
echo "== master delay 200 ms x10 $(date -Is)"
$s/run-u36.sh "$tag-master-d200" -k pages_back
export U36_DELAY_MS=5000
echo "== master delay 5000 ms x10 $(date -Is)"
$s/run-u36.sh "$tag-master-d5000" -k pages_back
echo "== done $(date -Is)"
