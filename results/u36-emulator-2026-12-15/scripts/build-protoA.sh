#!/bin/sh
# ASan/UBSan build of src/protoA (master + prototype A, in-tree) in co03-noble-build:1, low priority.
# Log: logs/build-protoA.log
set -u
top=/root/exp/work-area/u36-emu-20261215
conf='./configure --enable-asan --enable-ubsan --enable-debug --disable-silent-rules --enable-tools --enable-testing --enable-experimental --enable-deprecated --enable-external-ell --enable-library --enable-monitor --enable-client --enable-udev --disable-obex --disable-cups --disable-mesh --disable-midi --disable-manpages --localstatedir=/var --sysconfdir=/etc --prefix=/usr'
docker run --rm --cpu-shares 256 -v "$top/src/protoA:/b" -w /b co03-noble-build:1 \
    nice -n 10 ionice -c 2 -n 7 sh -c "
set -e; [ -f configure ] || autoreconf -fi; [ -f Makefile ] || $conf; make -j4; echo \"make exit \$?\"
ls -la src/bluetoothd" \
    > "$top/logs/build-protoA.log" 2>&1
echo "protoA: $(tail -1 "$top/logs/build-protoA.log")"
