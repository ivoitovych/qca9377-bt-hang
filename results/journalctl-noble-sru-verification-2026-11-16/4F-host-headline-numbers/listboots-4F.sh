#!/bin/bash
# Edited 2026-12-05 (no change in behaviour): the published "<work dir>" placeholder became ${WORK:?...}, valid shell.
# 4F: `journalctl --list-boots` (also sos's --disk-usage is trivial), 10 alternating runs per build at 25/50/100 files, host.
W=${WORK:?set WORK to the work directory these runs used}
TIMEFORMAT='%R'
printf 'set\tbuild\trun\trc\twall_s\n'
for set in sys-100 mixed-100 sys-50 sys-25; do
    for r in 1 2 3 4 5 6 7 8 9 10; do
        for who in stock patched; do
            if [ $who = stock ]; then jc=$W/pkgx/hjc-s819; else jc=$W/pkgx/hjc-p820; fi
            t=$( { time $jc --directory=$W/verify/data/4F/$set --no-pager --list-boots > /dev/null 2>&1 ; echo "rc=$?" >&2; } 2>&1 )
            set -- $t
            printf '%s\t%s\t%s\t%s\t%s\n' ${SETN:-$set} $who $r "${2#rc=}" "$1"
        done
    done
done
