#!/bin/sh
# Step 7 part 1: where does the BR/EDR Create Connection after an LE-only Disconnect come from?
# P3 on prototype B (no kernel block), prototype A without the policy plugin.
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
echo "== P3 protoB $(date -Is)"
$s/run-hold.sh batch10-P3-protoB ../src/protoB 2 hold_p3_
echo "== P3 protoA no policy $(date -Is)"
export U36_HOST0_ARGS="-P policy"
$s/run-hold.sh batch10-P3-protoA-nopolicy ../src/protoA 2 hold_p3_
export U36_HOST0_ARGS=
echo "== done $(date -Is)"
