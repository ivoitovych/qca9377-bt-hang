#!/bin/sh
# Step 5: part 1 (A1, A2, A3 on prototype A), part 2 (prototype B tests a, b, c, d, e, g, i, j).
# Usage: run-batch7.sh [tag]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
tag=${1:-batch7}
echo "== A1 hard kill $(date -Is)"
$s/run-hold.sh "$tag-A1" ../src/protoA 3 hold_k1
echo "== A2 test variant $(date -Is)"
$s/run-hold.sh "$tag-A2" ../src/protoA-TESTVARIANT-A2 3 hold_k2
echo "== A3 mgmt events $(date -Is)"
$s/run-hold.sh "$tag-A3" ../src/protoA 3 hold_k3
for t in a b c d e g i; do
    echo "== B $t $(date -Is)"
    $s/run-hold.sh "$tag-B-$t" ../src/protoB 5 "hold_${t}_"
done
echo "== B j x30 $(date -Is)"
$s/run-hold.sh "$tag-B-j" ../src/protoB 30 hold_j_
echo "== done $(date -Is)"
