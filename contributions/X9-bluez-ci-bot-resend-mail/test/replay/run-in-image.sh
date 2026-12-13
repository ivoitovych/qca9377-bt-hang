#!/bin/bash
# Inside the replay image: run the bot as bluez/bluez's sync.yml does (cleanup, then patchwork) against the fake world.
# usage: run-in-image.sh <variant> <scenario>     (the variants: Dockerfile; the scenarios: fake_world.py)
# A scenario whose name ends in -then-ok runs the two steps twice, as two workflow runs.
# Writes /out/<variant>-<scenario>.jsonl (what happened) and .log (the bot's own output).
set -eu
variant=$1 scenario=$2
export HOME=/tmp/home STATE=/tmp/world
mkdir -p "$HOME" "$STATE" /out
cp -r "/bots/$variant/." /                     # the layout the bot's own Dockerfile makes

python3 /replay/fake_world.py /replay/cases.json "$STATE" "$scenario" &
for _ in $(seq 100); do [ -e "$STATE/ready" ] && break; sleep 0.1; done
[ -e "$STATE/ready" ]

# the checked-out repository the patchwork step works in, with the files the recorded patches touch
export GITHUB_WORKSPACE=/tmp/ws GITHUB_REPOSITORY=bluez/bluez GITHUB_ACTOR=replay
git init -q -b master "$GITHUB_WORKSPACE"
git -C "$GITHUB_WORKSPACE" remote add origin https://github.com/bluez/bluez
python3 /replay/touched_files.py /replay/cases.json "$GITHUB_WORKSPACE"
cd "$GITHUB_WORKSPACE"

export ACTION_TOKEN=fake EMAIL_TOKEN=fake PATCHWORK_TOKEN=fake PATCHWORK_USER=1
export REQUESTS_CA_BUNDLE=/certs/world.crt
log=/out/$variant-$scenario.log
: > "$log"
rounds=1
case "$scenario" in *-then-ok) rounds=2 ;; esac
for round in $(seq "$rounds"); do
    echo "$round" > "$STATE/round"
    echo cleanup > "$STATE/step"
    rc=0; /entrypoint.sh cleanup base default master master master kernel >> "$log" 2>&1 || rc=$?
    printf '{"round": %s, "step": "cleanup", "kind": "exit", "code": %s}\n' "$round" "$rc" >> "$STATE/events.jsonl"
    if [ "$rc" = 0 ]; then                      # a failed step ends the job: the next one does not run
        echo patchwork > "$STATE/step"
        /entrypoint.sh patchwork base default master master master user >> "$log" 2>&1 || rc=$?
        printf '{"round": %s, "step": "patchwork", "kind": "exit", "code": %s}\n' "$round" "$rc" >> "$STATE/events.jsonl"
    fi
done
cp "$STATE/events.jsonl" "/out/$variant-$scenario.jsonl"
