#!/bin/sh
# Step 6 extras: K1b (prototype A, policy plugin off, socket in hold) and P3 (LE-only), 3 runs each.
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
echo "== K1b $(date -Is)"
export U36_HOST0_ARGS="-P policy"
$s/run-hold.sh batch9-K1b ../src/protoA 3 hold_q1b_
export U36_HOST0_ARGS=
echo "== P3 $(date -Is)"
$s/run-hold.sh batch9-P3 ../src/protoA 3 hold_p3_
echo "== done $(date -Is)"
