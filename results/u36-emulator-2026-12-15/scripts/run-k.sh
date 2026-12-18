#!/bin/sh
# Page-back test (step 3) with host0 = master on a chosen guest kernel.
# Usage: run-k.sh <run name> <k-before|k-after|stock> <reps> <delay ms>
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
run=$1
k=$2
if [ "$k" = stock ]; then
    unset U36_KERNEL
else
    export U36_KERNEL=/u36/kbuild/$k/arch/x86/boot/bzImage
fi
export U36_HOST0=master
export U36_REPS=$3
export U36_DELAY_MS=$4
export U36_RAW=anomaly
exec $s/run-u36.sh "$run" -k pages_back
