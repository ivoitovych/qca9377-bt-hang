#!/bin/sh
# Anomaly rate: page-back test N times on master and on 5.72 base (N default 50);
# raw logs of normal runs are not kept (U36_RAW=anomaly).
# Usage: run-batch3.sh [N] [tag]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
n=${1:-50}
tag=${2:-batch3}
export U36_RAW=anomaly
export U36_REPS=$n
export U36_HOST0=master
echo "== master pageback x$n $(date -Is)"
$s/run-u36.sh "$tag-master" -k pages_back
export U36_HOST0=base
echo "== base pageback x$n $(date -Is)"
$s/run-u36.sh "$tag-base" -k pages_back
echo "== done $(date -Is)"
