#!/bin/sh
# Run the U36 tests in co03-noble-vm:1 (two QEMU/KVM guests, btvirt controllers).
# host0 and host1 both run build/base/src/bluetoothd (unmodified 5.72-0ubuntu5.8).
# Usage: run-u36.sh <run name> [pytest args...]
#   U36_REPS, U36_DELAY_MS, U36_RETRIES, U36_STREAM, U36_OBSERVE_S (environment)
# Output: runs/<run name>/{pytest.log,results.jsonl,stdout.log,raw-*.log}
set -eu
top=/root/exp/work-area/u36-emu-20261215
run=$1
shift 1
mkdir -p "$top/runs/$run"
exec docker run --rm --cpu-shares 256 \
    --device /dev/kvm \
    -v "$top:/u36" \
    -w "/u36/runs/$run" \
    -e FUNCTIONAL_TESTING_CONTROLLERS=none \
    -e U36_HOST0_BLUETOOTHD="/u36/build/${U36_HOST0:-base}/src/bluetoothd" \
    -e U36_RAW="${U36_RAW:-all}" \
    -e U36_HOST0_BLUETOOTHD_ARGS="${U36_HOST0_ARGS:-}" \
    -e U36_HOST1_BLUETOOTHD=/u36/build/base/src/bluetoothd \
    -e U36_RESULTS="/u36/runs/$run/results.jsonl" \
    -e U36_REPS="${U36_REPS:-1}" \
    -e U36_DELAY_MS="${U36_DELAY_MS:-1400}" \
    -e U36_RETRIES="${U36_RETRIES:-2}" \
    -e U36_STREAM="${U36_STREAM:-0}" \
    -e U36_OBSERVE_S="${U36_OBSERVE_S:-15}" \
    co03-noble-vm:1 \
    nice -n 10 ionice -c 2 -n 7 \
    python3 -m pytest -c /u36/tests/pytest.ini --rootdir /u36/tests /u36/tests/u36 \
        --kernel "${U36_KERNEL:-/bluez-kernel/bzImage}" --bluez-src-dir /u36/build/tools \
        -ra -vv --vm-timeout 60 -p no:cacheprovider \
        -o log_file="/u36/runs/$run/pytest.log" -o log_file_level=0 \
        "$@"
