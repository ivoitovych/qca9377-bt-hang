#!/bin/bash
# laptop-build.sh — INSIDE ubuntu:24.04: Ubuntu's gvfs source + !368 + !369 (12-02b), build gvfsd-cdda --werror.
#   /patches  1-*.patch (!368, cb179822) and 2-*.patch (!369, 12-02b) ;  /out  output directory
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources
apt-get update -qq
apt-get build-dep -y -qq gvfs > /out/build-dep.log 2>&1
apt-get install -y -qq dpkg-dev patch >> /out/build-dep.log 2>&1
mkdir -p /work
cd /work
apt-get source -qq gvfs > /out/source.log 2>&1
SRC="$(find /work -maxdepth 1 -type d -name 'gvfs-*' | head -n 1)"
dpkg-parsechangelog -l "$SRC/debian/changelog" -S Version > /out/ubuntu-version.txt
patch -p1 -d "$SRC" < /patches/1-*.patch > /out/apply-1-368.log 2>&1
echo "exit $?" >> /out/apply-1-368.log
patch -p1 -d "$SRC" < /patches/2-*.patch > /out/apply-2-369.log 2>&1
echo "exit $?" >> /out/apply-2-369.log

opts=()
for o in admin afc afp archive dnssd goa google gphoto2 http mtp nfs onedrive sftp smb udisks2 \
         wsdd bluray fuse gcr gcrypt keyring logind libusb man devel_utils installed_tests unit_tests; do
    if grep -q "option('$o'" "$SRC/meson_options.txt"; then opts+=("-D$o=false"); fi
done
for o in systemduserunitdir tmpfilesdir; do
    if grep -q "option('$o'" "$SRC/meson_options.txt"; then opts+=("-D$o=no"); fi
done
meson setup /build "$SRC" --werror --prefix=/usr --libexecdir=lib/gvfs -Dcdda=true -Dgudev=true "${opts[@]}" > /out/meson-setup.log 2>&1
echo "meson setup exit $?" > /out/build-status.txt
ninja -C /build daemon/gvfsd-cdda > /out/compile.log 2>&1
echo "ninja exit $?" >> /out/build-status.txt
echo "warnings: $(grep -c -E 'warning:' /out/compile.log)" >> /out/build-status.txt
grep -E "cachemodel" /out/meson-setup.log >> /out/build-status.txt
cp /build/daemon/gvfsd-cdda /out/gvfsd-cdda
sha256sum /out/gvfsd-cdda >> /out/build-status.txt
ls -l /out/gvfsd-cdda >> /out/build-status.txt
cp "$SRC/daemon/gvfsbackendcdda.c" /out/gvfsbackendcdda.c.patched
{
echo "gcc $(gcc -dumpfullversion); glib $(pkg-config --modversion glib-2.0)"
echo "libcdio (pkg-config) $(pkg-config --modversion libcdio); libcdio_paranoia (pkg-config) $(pkg-config --modversion libcdio_paranoia)"
dpkg-query -W -f='  ${Package} ${Version}\n' 'libcdio*' 'libcdio-paranoia*'
} > /out/versions.txt
echo done >> /out/build-status.txt
