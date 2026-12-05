#!/bin/bash
# Edited 2026-12-05 (no change in behaviour): the published "<work dir>" placeholder became ${WORK:?...}, valid shell.
W=${WORK:?set WORK to the work directory these runs used}
mkdir -p $W/verify/results
$W/verify/bin/vk.sh inside-4A.sh > $W/verify/results/4A.txt 2>&1
echo 4ADONE
