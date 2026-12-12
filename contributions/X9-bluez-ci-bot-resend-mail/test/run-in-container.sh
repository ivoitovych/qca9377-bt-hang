#!/bin/bash
# Run test_cleanup_pr.py on one or more revisions of an action-ci clone, in the bot's own image: no network, an
# unprivileged user, everything mounted read-only. Upstream's code never runs on the host.
# usage: run-in-container.sh <action-ci clone> <rev>...
# The test is put where the pull request puts it, tests/test_cleanup_pr.py, in a copy of each revision.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$1; shift
IMG=${IMG:-bluez-action-ci:c7d077f185cd}
for rev in "$@"; do
    T=$(mktemp -d)
    git -C "$REPO" archive "$rev" | tar -x -C "$T"
    mkdir -p "$T/tests"
    cp "$HERE/test_cleanup_pr.py" "$T/tests/"
    chmod -R a+rX "$T"
    echo "== $(git -C "$REPO" log -1 --format='%h %s' "$rev")"
    docker run --rm --network none --user 65534:65534 --read-only --cap-drop ALL \
        -e PYTHONDONTWRITEBYTECODE=1 -w /src \
        -v "$T:/src:ro" --entrypoint python3 "$IMG" -m unittest discover -s tests -v 2>&1 \
        | grep -E ' \.\.\. (FAIL|ERROR)$|^Ran|^OK|^FAILED' || true
    rm -rf "$T"
done
