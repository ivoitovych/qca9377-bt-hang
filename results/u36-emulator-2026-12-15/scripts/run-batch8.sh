#!/bin/sh
# Step 6: outgoing connections K0 to K5 and prototype A open cases P1, P2 (3 runs each).
# Usage: run-batch8.sh [tag]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
tag=${1:-batch8}
echo "== K0 master $(date -Is)"
$s/run-hold.sh "$tag-K0" master 3 hold_q0_
echo "== K1 protoA $(date -Is)"
$s/run-hold.sh "$tag-K1" ../src/protoA 3 hold_q1_
echo "== K2 master blocked $(date -Is)"
$s/run-hold.sh "$tag-K2" master 3 hold_q2_
echo "== K3 protoA after hold $(date -Is)"
$s/run-hold.sh "$tag-K3" ../src/protoA 3 hold_q3_
echo "== K4 test variant $(date -Is)"
$s/run-hold.sh "$tag-K4" ../src/protoA-TESTVARIANT-K4 3 hold_q4_
echo "== K5a ConnectProfile $(date -Is)"
$s/run-hold.sh "$tag-K5a" ../src/protoA 3 hold_q5a_
echo "== K5b Connect $(date -Is)"
$s/run-hold.sh "$tag-K5b" ../src/protoA 3 hold_q5b_
echo "== P1 power cycle $(date -Is)"
$s/run-hold.sh "$tag-P1" ../src/protoA 3 hold_p1_
echo "== P2 remove $(date -Is)"
$s/run-hold.sh "$tag-P2" ../src/protoA 3 hold_p2_
echo "== done $(date -Is)"
