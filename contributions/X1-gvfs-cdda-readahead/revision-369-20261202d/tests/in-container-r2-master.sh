#!/bin/bash
# in-container-r2-master.sh — INSIDE ubuntu:26.04.
#   /src     gvfs source tree at the new squashed commit (read-only)
#   /cases5  base/ posted/ rev1127/ rev1202/ rev1202b/ rev1202c/ rev1202d/ daemon/gvfsbackendcdda.c
#   /t       tests: v5/ (test programs, matrix.inc)
#   /out     output directory
# Builds gvfsd-cdda from /src with every other backend off and --werror, then runs the
# simulated-drive matrix against the four backend sources.
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources
apt-get update -qq
apt-get build-dep -y -qq gvfs > /out/build-dep.log 2>&1
apt-get install -y -qq python3 pkg-config dpkg-dev libcdio-dev libcdio-paranoia-dev >> /out/build-dep.log 2>&1

opts=()
for o in admin afc afp archive dnssd goa google gphoto2 http mtp nfs onedrive sftp smb udisks2 \
         wsdd bluray fuse gcr gcrypt keyring logind libusb man devel_utils installed_tests unit_tests; do
    if grep -q "option('$o'" /src/meson_options.txt; then opts+=("-D$o=false"); fi
done
for o in systemduserunitdir tmpfilesdir; do
    if grep -q "option('$o'" /src/meson_options.txt; then opts+=("-D$o=no"); fi
done
meson setup /build /src --werror -Dcdda=true -Dgudev=true "${opts[@]}" > /out/meson-setup.log 2>&1
echo "meson setup exit $?" > /out/build-status.txt
ninja -C /build daemon/gvfsd-cdda > /out/compile.log 2>&1
echo "ninja exit $?" >> /out/build-status.txt
echo "warnings: $(grep -c -E 'warning:' /out/compile.log)" >> /out/build-status.txt
grep -E "cachemodel" /out/meson-setup.log >> /out/build-status.txt
sha256sum /build/daemon/gvfsd-cdda >> /out/build-status.txt

mkdir /w
cd /w
apt-get source -qq libcdio > /dev/null 2>&1
LIB=$(find /w -maxdepth 1 -type d -name "libcdio-*" | head -1)
{
echo "image ubuntu:26.04; gcc $(gcc -dumpfullversion); glib (pkg-config) $(pkg-config --modversion glib-2.0)"
echo "libcdio (pkg-config) $(pkg-config --modversion libcdio); libcdio_paranoia (pkg-config) $(pkg-config --modversion libcdio_paranoia)"
echo "libcdio source used by the tests: $LIB"
echo "installed packages:"
dpkg-query -W -f='  ${Package} ${Version}\n' 'libcdio*' 'libcdio-paranoia*'
} > /out/versions.txt

grep -n -B2 -A24 "^cdio_get_track_sec_count" "$LIB/lib/driver/track.c" > /out/libcdio-sec-count.txt
SOURCES="base posted rev1127 rev1202 rev1202b rev1202c rev1202d"
src_of() { echo "/cases5/$2/daemon/gvfsbackendcdda.c"; }
printf "test\ttarget\tcase\tsource\texit\tlast line\n" > /out/results.tsv
. /t/v5/matrix.inc
run_matrix master > /out/run.log 2>&1
echo done >> /out/build-status.txt
