#!/bin/sh
# Build a guest kernel from kbuild/<name> in co03-noble-build:1 at low priority.
# Config: BlueZ master doc/tester.config (what pytest-bluezenv's own kernel build uses), then make olddefconfig.
# Usage: build-kernel.sh <k-before|k-after>
# Logs: logs/kernel-<name>.log, logs/kernel-<name>-olddefconfig.txt; result kbuild/<name>/arch/x86/boot/bzImage
set -u
top=/root/exp/work-area/u36-emu-20261215
name=$1
cp "$top/build/master/doc/tester.config" "$top/kbuild/$name/.config"
cp "$top/kbuild/$name/.config" "$top/logs/kernel-$name-config-before-olddefconfig"
docker run --rm --cpu-shares 256 -v "$top/kbuild/$name:/k" -w /k co03-noble-build:1 \
    nice -n 10 ionice -c 2 -n 7 sh -c '
set -e
command -v bc >/dev/null || (apt-get update -qq && apt-get install -y -qq bc >/dev/null)
make olddefconfig > /k/olddefconfig.out 2>&1
make -j6 bzImage
make kernelrelease
ls -la arch/x86/boot/bzImage' > "$top/logs/kernel-$name.log" 2>&1
echo "$name: $(tail -2 "$top/logs/kernel-$name.log")"
cp "$top/kbuild/$name/olddefconfig.out" "$top/logs/kernel-$name-olddefconfig.txt"
