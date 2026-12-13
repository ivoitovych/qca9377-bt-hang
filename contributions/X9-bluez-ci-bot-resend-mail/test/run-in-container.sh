#!/bin/bash
# Run the unit tests on one or more revisions of an action-ci clone, in the bot's own image: no network, an
# unprivileged user, everything mounted read-only. Upstream's code never runs on the host.
# usage: [TESTS="test_a.py test_b.py"] [SHOW=all|summary] run-in-container.sh <action-ci clone> <rev>...
# The tests named in TESTS (default: test_cleanup_pr.py) are put where the pull requests put them, tests/, in a
# copy of each revision, replacing what the revision has there. SHOW=summary prints only the totals.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$1; shift
IMG=${IMG:-bluez-action-ci:c7d077f185cd}
TESTS=${TESTS:-test_cleanup_pr.py}
case "${SHOW:-all}" in
    summary) KEEP='^Ran|^OK|^FAILED' ;;
    *)       KEEP=' \.\.\. (FAIL|ERROR)$|^Ran|^OK|^FAILED' ;;
esac
for rev in "$@"; do
    T=$(mktemp -d)
    git -C "$REPO" archive "$rev" | tar -x -C "$T"
    rm -rf "$T/tests"; mkdir -p "$T/tests"
    for t in $TESTS; do cp "$HERE/$t" "$T/tests/"; done
    chmod -R a+rX "$T"
    echo "== $(git -C "$REPO" log -1 --format='%h %s' "$rev")"
    docker run --rm --network none --user 65534:65534 --read-only --cap-drop ALL \
        -e PYTHONDONTWRITEBYTECODE=1 -w /src \
        -v "$T:/src:ro" --entrypoint python3 "$IMG" -m unittest discover -s tests -v 2>&1 \
        | grep -E "$KEEP" || true
    rm -rf "$T"
done
