#!/bin/sh
# Step 4 and 5: 10 runs of the page-back headset, then 3 runs of the control.
# Each rep boots two fresh guests (one pytest item per rep).
# Usage: run-batch.sh [tag]    (runs/<tag>-pageback, runs/<tag>-control)
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
tag=${1:-batch}
echo "== pageback x10 $(date -Is)"
U36_REPS=10 $s/run-u36.sh "$tag-pageback" -k pages_back
echo "== control x3 $(date -Is)"
U36_REPS=3 $s/run-u36.sh "$tag-control" -k control_no_pageback
echo "== done $(date -Is)"
