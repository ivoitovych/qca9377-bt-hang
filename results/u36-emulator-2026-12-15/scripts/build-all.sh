#!/bin/sh
# Build, in co03-noble-build:1 and at low priority:
#   build/base  ASan/UBSan build of unmodified 5.72-0ubuntu5.8 (daemon for host0 and host1)
#   build/tools plain build of the same source (client tools for the guests)
# Same configure options as co03's build-asan.sh and build-tools.sh.
# Logs: logs/build-base.log, logs/build-tools.log
set -u
top=/root/exp/work-area/u36-emu-20261215
conf_asan='./configure --enable-asan --enable-ubsan --enable-debug --disable-silent-rules --enable-tools --enable-testing --enable-experimental --enable-deprecated --enable-external-ell --enable-library --enable-monitor --enable-client --enable-udev --disable-obex --disable-cups --disable-mesh --disable-midi --disable-manpages --localstatedir=/var --sysconfdir=/etc --prefix=/usr'
conf_plain='./configure CFLAGS="-std=gnu17 -g -O2" --enable-tools --enable-testing --enable-experimental --enable-deprecated --enable-external-ell --enable-monitor --enable-client --disable-obex --disable-cups --disable-mesh --disable-midi --disable-manpages --localstatedir=/var --sysconfdir=/etc --prefix=/usr'
docker run --rm --cpu-shares 256 -v "$top/build/base:/b" -w /b co03-noble-build:1 \
    nice -n 10 ionice -c 2 -n 7 sh -c "
set -e; [ -f Makefile ] || $conf_asan; make -j4; echo \"make exit \$?\"
ls -la src/bluetoothd client/bluetoothctl tools/btmgmt monitor/btmon" \
    > "$top/logs/build-base.log" 2>&1
echo "base: $(tail -1 "$top/logs/build-base.log")"
docker run --rm --cpu-shares 256 -v "$top/build/tools:/b" -w /b co03-noble-build:1 \
    nice -n 10 ionice -c 2 -n 7 sh -c "
set -e; [ -f Makefile ] || $conf_plain; make -j4; echo \"make exit \$?\"
ls -la client/bluetoothctl tools/btmgmt monitor/btmon" \
    > "$top/logs/build-tools.log" 2>&1
echo "tools: $(tail -1 "$top/logs/build-tools.log")"
