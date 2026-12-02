#!/bin/bash
# in-container-image.sh — INSIDE ubuntu:26.04: build BIN/CUE images and run the backend's own
# open/read/query_info/listing code against them, for each backend source.
#   /cases5  base/ posted/ rev1127/ rev1202/ rev1202b/ rev1202c/ rev1202d/ daemon/gvfsbackendcdda.c
#   /t       tests: v5/ ;  /out  output directory
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources
apt-get update -qq
apt-get install -y -qq gcc python3 pkg-config libglib2.0-dev libcdio-dev libcdio-paranoia-dev libcdio-utils > /out/deps.log 2>&1
{
echo "image ubuntu:26.04; gcc $(gcc -dumpfullversion); glib $(pkg-config --modversion glib-2.0)"
echo "libcdio (pkg-config) $(pkg-config --modversion libcdio); libcdio_paranoia (pkg-config) $(pkg-config --modversion libcdio_paranoia)"
dpkg-query -W -f='  ${Package} ${Version}\n' 'libcdio*' 'libcdio-paranoia*' 'cd-paranoia'
} > /out/versions.txt
mkdir -p /w/img-pregap /w/img-nopregap
python3 -I /t/v5/make-image.py /w/img-pregap 10
python3 -I /t/v5/make-image.py /w/img-nopregap 0
cp /w/img-pregap/disc.cue /w/img-pregap/layout.txt /out/
cp /w/img-pregap/layout.txt /out/layout-pregap.txt
cp /w/img-pregap/disc.cue /out/disc-pregap.cue
cp /w/img-nopregap/disc.cue /out/disc-nopregap.cue
cp /w/img-nopregap/layout.txt /out/layout-nopregap.txt
rm /out/disc.cue /out/layout.txt
sha256sum /w/img-pregap/disc.bin /w/img-nopregap/disc.bin > /out/image-sha256.txt
for img in pregap nopregap; do
  for s in base posted rev1127 rev1202 rev1202b rev1202c rev1202d; do
    {
      echo "=== image $img, source $s"
      timeout 120 python3 -I /t/v5/gvfs-cdda-image-test.py /cases5/$s/daemon/gvfsbackendcdda.c /w/img-$img/disc.cue /w/img-$img/disc.bin 2>&1
      echo "exit $?"
    } >> /out/image-run.log
  done
done
# the library alone: what cd-paranoia says about the same image (information only)
cd-paranoia -d /w/img-pregap/disc.cue -Q > /out/cd-paranoia-Q-pregap.txt 2>&1
echo done > /out/done.txt
