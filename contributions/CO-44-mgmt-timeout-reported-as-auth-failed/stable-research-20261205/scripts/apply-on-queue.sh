#!/bin/bash
# Does CO-44's kernel patch apply to a stable branch once the queued RFKILLED backport and its prerequisite are in?
# Usage: apply-on-queue.sh <stable tag, e.g. v6.6.163> <lore mail commit of prerequisite> <lore mail commit of RFKILLED>
# Builds net/bluetooth/mgmt.c of the tag in a scratch tree under tmp/co44-stable-research/apply-<tag>/, applies the
# two mails (as sent to the stable list) with git apply, then CO-44 with git apply --check and --verbose.
# Read-only for the repositories; writes only its scratch tree.
set -euo pipefail
tag=$1 dep=$2 rfk=$3
here=/root/exp/qca9377-bt-hang/tmp/co44-stable-research
lin=/root/exp/qca9377-bt-hang/cache/linux
lore=/root/exp/qca9377-bt-hang/cache/lore-stable-2.git
co44=/root/exp/qca9377-bt-hang/contributions/CO-44-mgmt-timeout-reported-as-auth-failed/send-20261204/kernel/0001-Bluetooth-MGMT-Report-a-timed-out-command-as-MGMT_ST.patch
w=$here/apply-$tag
rm -rf "$w"
mkdir -p "$w/net/bluetooth"
git -C "$lin" show "$tag:net/bluetooth/mgmt.c" > "$w/net/bluetooth/mgmt.c"
git -C "$lore" show "$dep:m" > "$w/dep.eml"
git -C "$lore" show "$rfk:m" > "$w/rfk.eml"
cd "$w"
git init -q .
echo "== CO-44 directly on $tag"
git apply --check --verbose --include=net/bluetooth/mgmt.c "$co44" 2>&1 || echo "DOES NOT APPLY directly"
echo "== prerequisite mail $dep"
git apply --verbose --include=net/bluetooth/mgmt.c dep.eml 2>&1
echo "== RFKILLED mail $rfk"
git apply --verbose --include=net/bluetooth/mgmt.c rfk.eml 2>&1
echo "== CO-44 on $tag + both"
git apply --check --verbose --include=net/bluetooth/mgmt.c "$co44" 2>&1 || echo "DOES NOT APPLY on the queue"
