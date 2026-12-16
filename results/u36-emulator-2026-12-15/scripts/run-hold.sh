#!/bin/sh
# Prototype A scenarios. Usage: run-hold.sh <run name> <host0 dir under build/ or ../src/protoA> <reps> <-k expression>
# e.g. run-hold.sh hold-a ../src/protoA 5 hold_a
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
export U36_HOST0=$2
export U36_REPS=$3
exec $s/run-u36.sh "$1" -k "$4"
