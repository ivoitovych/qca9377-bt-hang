#!/bin/bash
# Build the replay image and run every variant of the bot in it. Nothing of upstream's runs on the host.
# usage: run.sh [output dir]     (default: a new temporary directory)
# Each run: no network, no capabilities, its own loopback where the three host names point.
set -euo pipefail      # pipefail: the report is written through tee, and a failed comparison must fail this script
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
each() { scenario=$1; shift; for variant in "$@"; do run /replay/run-in-image.sh "$variant" "$scenario"; done; }
each at-mail                original commit1 fixed both
each patch-error            original fixed
each series-error           original fixed
each series-error-then-ok   fixed
each series-error-lasting   original fixed
each series-gone            original fixed
each none-new               original fixed sync both
each none-new-young         original sync
each malformed-empty-young  original naive sync
each valid-empty-young      sync
{
    echo "bot revisions: original $(run cat /bots/original.rev); pull request A: commit 1 $(run cat /bots/commit1.rev)," \
         "all three $(run cat /bots/fixed.rev); pull request B alone $(run cat /bots/sync.rev); A then B $(run cat /bots/both.rev)"
    echo
    run python3 /replay/compare.py /replay/cases.json /out
} | tee "$OUT/REPORT.md"
