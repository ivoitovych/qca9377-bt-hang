#!/bin/bash
# Edited 2026-12-05 (no change in behaviour): the published "<work dir>" placeholder became ${WORK:?...}, valid shell.
W=${WORK:?set WORK to the work directory these runs used}
mkdir -p $W/verify/results
$W/verify/bin/vk.sh inside-4B.sh > $W/verify/results/4B.tsv 2> $W/verify/results/4B.err
echo 4BDONE
