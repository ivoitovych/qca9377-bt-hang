#!/bin/sh
# Upstream functional tests (test/functional of the given source tree) in the VM harness.
# Usage: run-func.sh <run name> <dir under the area, e.g. build/master or src/protoA> <test file> [pytest args...]
# host0 and host1 both run <dir>/src/bluetoothd (--bluez-src-dir).
set -eu
top=/root/exp/work-area/u36-emu-20261215
run=$1
dir=$2
file=$3
shift 3
mkdir -p "$top/runs/$run"
exec docker run --rm --cpu-shares 256 \
    --device /dev/kvm \
    -v "$top:/u36" \
    -w "/u36/runs/$run" \
    -e FUNCTIONAL_TESTING_CONTROLLERS=none \
    co03-noble-vm:1 \
    nice -n 10 ionice -c 2 -n 7 \
    python3 -m pytest -c /u36/tests/pytest.ini --rootdir "/u36/$dir/test/functional" \
        "/u36/$dir/test/functional/$file" \
        --kernel "${U36_KERNEL:-/bluez-kernel/bzImage}" --bluez-src-dir "/u36/$dir" \
        -ra -vv --vm-timeout 60 -p no:cacheprovider \
        -o log_file="/u36/runs/$run/pytest.log" -o log_file_level=0 \
        "$@"
