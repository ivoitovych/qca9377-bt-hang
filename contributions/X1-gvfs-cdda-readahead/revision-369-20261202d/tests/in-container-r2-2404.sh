#!/bin/bash
# in-container-r2-2404.sh — INSIDE ubuntu:24.04.
#   /patches  posted.patch rev1127.patch rev1202.patch (each applies alone, as in the 11-27 run)
#   /tag      gvfs-1.54.4.tar (git archive of the upstream tag)
#   /t        tests: v5/ (test programs, matrix.inc)
#   /out      output directory
# For the upstream tag and for Ubuntu's source package: apply the three patches (patch -p1,
# offsets and fuzz logged), build gvfsd-cdda --werror from the rev1202 tree, run the matrix.
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources
apt-get update -qq
apt-get build-dep -y -qq gvfs > /out/build-dep.log 2>&1
apt-get install -y -qq dpkg-dev patch python3 pkg-config libcdio-dev libcdio-paranoia-dev >> /out/build-dep.log 2>&1
mkdir -p /w
cd /w
tar -xf /tag/gvfs-1.54.4.tar
mv gvfs-1.54.4 tag
apt-get source -qq gvfs > /out/source.log 2>&1
mv "$(find /w -maxdepth 1 -type d -name 'gvfs-*' | head -n 1)" ubuntu
dpkg-parsechangelog -l ubuntu/debian/changelog -S Version > /out/ubuntu-version.txt
apt-get source -qq libcdio > /dev/null 2>&1
LIB=$(find /w -maxdepth 1 -type d -name "libcdio-*" | head -1)
{
echo "image ubuntu:24.04; gcc $(gcc -dumpfullversion); glib (pkg-config) $(pkg-config --modversion glib-2.0)"
echo "libcdio (pkg-config) $(pkg-config --modversion libcdio); libcdio_paranoia (pkg-config) $(pkg-config --modversion libcdio_paranoia)"
echo "libcdio source used by the tests: $LIB"
echo "ubuntu gvfs source version $(cat /out/ubuntu-version.txt)"
echo "installed packages:"
dpkg-query -W -f='  ${Package} ${Version}\n' 'libcdio*' 'libcdio-paranoia*'
} > /out/versions.txt

opts=()
for o in admin afc afp archive dnssd goa google gphoto2 http mtp nfs onedrive sftp smb udisks2 \
         wsdd bluray fuse gcr gcrypt keyring logind libusb man devel_utils installed_tests unit_tests; do
    if grep -q "option('$o'" /w/tag/meson_options.txt; then opts+=("-D$o=false"); fi
done
for o in systemduserunitdir tmpfilesdir; do
    if grep -q "option('$o'" /w/tag/meson_options.txt; then opts+=("-D$o=no"); fi
done

for T in tag ubuntu; do
  for P in posted rev1127 rev1202 rev1202b rev1202c rev1202d; do
    cp -a /w/$T /w/$T-$P
    patch -p1 -d /w/$T-$P < /patches/$P.patch > /out/$T-$P-patch.log 2>&1
    echo "exit $?" >> /out/$T-$P-patch.log
  done
done

for T in tag ubuntu; do
  extra=()
  if [ "$T" = ubuntu ]; then extra=(--prefix=/usr --libexecdir=lib/gvfs); fi
  meson setup /build-$T /w/$T-rev1202d --werror "${extra[@]}" -Dcdda=true -Dgudev=true "${opts[@]}" > /out/$T-meson-setup.log 2>&1
  echo "meson setup exit $?" > /out/$T-build-status.txt
  ninja -C /build-$T daemon/gvfsd-cdda > /out/$T-compile.log 2>&1
  echo "ninja exit $?" >> /out/$T-build-status.txt
  echo "warnings: $(grep -c -E 'warning:' /out/$T-compile.log)" >> /out/$T-build-status.txt
  grep -E "cachemodel" /out/$T-meson-setup.log >> /out/$T-build-status.txt
  cp /build-$T/daemon/gvfsd-cdda /out/$T-gvfsd-cdda
  sha256sum /out/$T-gvfsd-cdda >> /out/$T-build-status.txt
  ls -l /out/$T-gvfsd-cdda >> /out/$T-build-status.txt
done

grep -n -B2 -A24 "^cdio_get_track_sec_count" "$LIB/lib/driver/track.c" > /out/libcdio-sec-count.txt
SOURCES="base posted rev1127 rev1202 rev1202b rev1202c rev1202d"
src_of() {
  case "$2" in
    base) echo "/w/$1/daemon/gvfsbackendcdda.c" ;;
    *) echo "/w/$1-$2/daemon/gvfsbackendcdda.c" ;;
  esac
}
printf "test\ttarget\tcase\tsource\texit\tlast line\n" > /out/results.tsv
. /t/v5/matrix.inc
{
run_matrix tag
run_matrix ubuntu
} > /out/run.log 2>&1
echo done >> /out/build-status.txt
