#!/bin/sh
# Prototype A tests a to h, 5 runs each (f = control on unmodified master).
# Usage: run-batch5.sh [tag]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
tag=${1:-batch5}
echo "== a $(date -Is)"
$s/run-hold.sh "$tag-a" ../src/protoA 5 hold_a
echo "== b $(date -Is)"
$s/run-hold.sh "$tag-b" ../src/protoA 5 hold_b
echo "== c $(date -Is)"
$s/run-hold.sh "$tag-c" ../src/protoA 5 hold_c
echo "== d $(date -Is)"
$s/run-hold.sh "$tag-d" ../src/protoA 5 hold_d
echo "== e $(date -Is)"
$s/run-hold.sh "$tag-e" ../src/protoA 5 hold_e
echo "== f control master $(date -Is)"
$s/run-hold.sh "$tag-f" master 5 hold_f
echo "== g $(date -Is)"
$s/run-hold.sh "$tag-g" ../src/protoA 5 hold_g
echo "== h $(date -Is)"
$s/run-hold.sh "$tag-h" ../src/protoA 5 hold_h
echo "== done $(date -Is)"
