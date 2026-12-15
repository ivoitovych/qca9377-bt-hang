#!/bin/bash
# U36, experiment 1: a stream suspended a chosen time before the disconnect, mixed with started-stream runs.
# Twelve single runs in a fixed mixed order: suspended with 0, 0.5, 1 and 2 s of delay (twice each), started (four).
# TOUCHES THE REAL BLUETOOTH (one device: disconnect and connect only). usage: batch-suspend.sh <address>
set -u
A=$1
P=/root/exp/qca9377-bt-hang/tmp/u36-20261214/disconnect-probe-v2.py
s() { python3 -I "$P" --addr "$A" --mode bus --stream suspended --delay "$1" --observe 20 --yes; }
t() { python3 -I "$P" --addr "$A" --mode bus --stream started --observe 20 --yes; }
s 0
t
s 2
s 0.5
t
s 1
s 0
t
s 1
s 2
t
s 0.5
