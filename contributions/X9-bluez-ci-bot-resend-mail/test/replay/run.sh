#!/bin/bash
# Build the replay image and run every variant of the bot in it. Nothing of upstream's runs on the host.
# usage: run.sh [output dir]     (default: a new temporary directory)
# Each run: no network, no capabilities, its own loopback where the three host names point.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
X9=$(cd "$HERE/../.." && pwd)
OUT=${1:-$(mktemp -d)}
mkdir -p "$OUT"
docker build -q -t x9-replay -f "$HERE/Dockerfile" "$X9" > "$OUT/image-id.txt"
run() {
    docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
        --sysctl net.ipv4.ip_unprivileged_port_start=0 \
        --add-host api.github.com:127.0.0.1 --add-host patchwork.kernel.org:127.0.0.1 \
        --add-host smtp.gmail.com:127.0.0.1 -v "$OUT:/out" x9-replay "$@"
}
for variant in original commit1 fixed; do run /replay/run-in-image.sh "$variant" at-mail; done
for variant in original fixed; do
    run /replay/run-in-image.sh "$variant" patch-error
    run /replay/run-in-image.sh "$variant" series-error
done
{
    echo "bot revisions: original $(run cat /bots/original.rev), commit 1 $(run cat /bots/commit1.rev), fixed $(run cat /bots/fixed.rev)"
    echo
    run python3 /replay/compare.py /replay/cases.json /out
} | tee "$OUT/REPORT.md"
