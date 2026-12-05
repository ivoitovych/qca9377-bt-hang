#!/bin/bash
# Edited 2026-12-05 (no change in behaviour): the published "<work dir>" placeholder became ${WORK:?...}, valid shell.
W=${WORK:?set WORK to the work directory these runs used}
$W/verify/bin/vk.sh inside-4B3.sh > $W/verify/results/4B3.tsv 2> $W/verify/results/4B3.err
echo 4B3DONE
