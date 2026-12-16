#!/bin/sh
# ASan/UBSan in-tree build of src/<name> in co03-noble-build:1, low priority.
# Usage: build-src.sh <name>   Log: logs/build-<name>.log
set -u
top=/root/exp/work-area/u36-emu-20261215
name=$1
conf='./configure --enable-asan --enable-ubsan --enable-debug --disable-silent-rules --enable-tools --enable-testing --enable-experimental --enable-deprecated --enable-external-ell --enable-library --enable-monitor --enable-client --enable-udev --disable-obex --disable-cups --disable-mesh --disable-midi --disable-manpages --localstatedir=/var --sysconfdir=/etc --prefix=/usr'
docker run --rm --cpu-shares 256 -v "$top/src/$name:/b" -w /b co03-noble-build:1 \
    nice -n 10 ionice -c 2 -n 7 sh -c "
set -e; [ -f configure ] || autoreconf -fi; [ -f Makefile ] || $conf; make -j4; echo \"make exit \$?\"
ls -la src/bluetoothd" \
    > "$top/logs/build-$name.log" 2>&1
echo "$name: $(tail -1 "$top/logs/build-$name.log")"
