#!/bin/bash
# live_patchwork.py on one revision of an action-ci clone, in the bot's own image. Network on, to read
# patchwork.kernel.org; no token, nothing is written anywhere.
# usage: run-live-in-container.sh <action-ci clone> <rev>
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
IMG=${IMG:-bluez-action-ci:c7d077f185cd}
T=$(mktemp -d)
git -C "$1" archive "$2" | tar -x -C "$T"
chmod -R a+rX "$T"
echo "== $(git -C "$1" log -1 --format='%h %s' "$2")"
docker run --rm --user 65534:65534 --read-only --cap-drop ALL \
    -e ACTION_CI=/src -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$T:/src:ro" -v "$HERE:/test:ro" --entrypoint python3 "$IMG" /test/live_patchwork.py
rm -rf "$T"
