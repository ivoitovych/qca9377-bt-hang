#!/bin/sh
# Master on host0: pageback x10, control x3, link-only x5; then link-only x5 on 5.72 (base).
# Usage: run-batch2.sh [tag]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
tag=${1:-batch2}
export U36_HOST0=master
echo "== master pageback x10 $(date -Is)"
U36_REPS=10 $s/run-u36.sh "$tag-master-pageback" -k pages_back
echo "== master control x3 $(date -Is)"
U36_REPS=3 $s/run-u36.sh "$tag-master-control" -k control_no_pageback
echo "== master link-only x5 $(date -Is)"
U36_REPS=5 $s/run-u36.sh "$tag-master-linkonly" -k link_only
export U36_HOST0=base
echo "== base link-only x5 $(date -Is)"
U36_REPS=5 $s/run-u36.sh "$tag-base-linkonly" -k link_only
echo "== done $(date -Is)"
