#!/bin/bash
# measure-master-track0.sh — INSIDE ubuntu:26.04: what does master (cb179822, no !369 change) do for
# Track 0 and Track 00 on the simulated drive, with and without a pregap?
#   /cases3  base/daemon/gvfsbackendcdda.c ;  /t  tests (v3/) ;  /out  output directory
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources
apt-get update -qq
apt-get install -y -qq gcc python3 pkg-config dpkg-dev libglib2.0-dev libcdio-dev libcdio-paranoia-dev > /out/deps.log 2>&1
mkdir /w
cd /w
apt-get source -qq libcdio > /dev/null 2>&1
LIB=$(find /w -maxdepth 1 -type d -name "libcdio-*" | head -1)
SOURCES="base"
src_of() { echo "/cases3/$2/daemon/gvfsbackendcdda.c"; }
printf "test\ttarget\tcase\tsource\texit\tlast line\n" > /out/results.tsv
. /t/v3/matrix.inc
{
run_cases master open-track0 $TRACK <<CASES
pregap-750_Track-0 1 0 --pregap 750
pregap-750_Track-00 1 0 --pregap 750 --number-text 00
pregap-1_Track-0 1 0 --pregap 1
no-pregap_Track-0 1 0
no-pregap_Track-00 1 0 --number-text 00
pregap-750_Track-1 1 1 --pregap 750
CASES
run_cases master listing-pregap $LISTING <<CASES
pregap-750_tracks-1-3 1 --pregap 750
no-pregap_tracks-1-3 1
CASES
} > /out/run.log 2>&1
echo done > /out/done.txt
