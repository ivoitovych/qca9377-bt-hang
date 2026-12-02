#!/usr/bin/env python3
"""Run the cdda backend's own open, read, query_info and listing code against a BIN/CUE image.

Usage: gvfs-cdda-image-test.py BACKEND_C IMAGE.cue IMAGE.bin

The drive comes from libcdio's image driver, opened as gvfs does it in do_mount():
cdio_cddap_identify(path, 0, NULL), the backend's own fetch_metadata() (which opens the
same path), then cdio_cddap_open(). BACKEND_C (daemon/gvfsbackendcdda.c) is compiled from
get_track_num_from_name() to do_seek_on_read(), from set_info_for_track() to do_query_fs_info()
and the metadata code before on_uevent(), unchanged; only the job and backend types are
stand-ins. The program prints
  - the TOC as libcdio-paranoia sees it, and the sector range of track 0 (the pregap) and each track,
  - a low-level check: paranoia as gvfs sets it (PARANOIA_MODE_DISABLE, cache model 150), seek and
    read of every sector of track 0, 1 and 2, compared byte for byte with IMAGE.bin,
  - for the names Track 0, 00, 1, 2, 3, 99: do_open_for_read(), do_read() to the end, and a
    byte-for-byte comparison of the PCM with the image at the sector range the handle reports,
  - do_enumerate() and do_query_info() for Track 0 to 4 and "Track 00".
No privilege, daemon or drive is needed.
"""
import importlib.util
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("listing_test", HERE / "gvfs-cdda-listing-test.py")
listing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(listing)

PREAMBLE = listing.PREAMBLE.replace('#include "cdio_private.h"\n', "")

MAIN = r"""
static const char *bin_path;
static unsigned char *bin_data;
static long bin_size;

static int compare_range(const unsigned char *got, long first, long count)
{
  if ((first + count) * CDIO_CD_FRAMESIZE_RAW > bin_size) return 0;
  return memcmp(got, bin_data + first * CDIO_CD_FRAMESIZE_RAW, count * CDIO_CD_FRAMESIZE_RAW) == 0;
}

static void lowlevel(cdrom_drive_t *d, const char *what, long first, long last)
{
  if (first < 0 || last < first) {
    printf("lowlevel %s: sectors %ld to %ld: not readable (error codes from libcdio-paranoia)\n", what, first, last);
    return;
  }
  cdrom_paranoia_t *p = cdio_paranoia_init(d);
  cdio_paranoia_modeset(p, PARANOIA_MODE_DISABLE);
  cdio_paranoia_cachemodel_size(p, 2 * CDIO_CD_FRAMES_PER_SEC);
  cdio_paranoia_seek(p, first, SEEK_SET);
  long bad = 0, n = 0;
  for (long s = first; s <= last; s++, n++) {
    int16_t *buf = cdio_paranoia_read(p, paranoia_callback);
    if (buf == NULL || !compare_range((unsigned char *)buf, s, 1)) bad++;
  }
  cdio_paranoia_free(p);
  printf("lowlevel %s: sectors %ld to %ld, %ld read, %ld differ from the image: %s\n",
         what, first, last, n, bad, bad == 0 ? "IDENTICAL" : "DIFFERENT");
}

static void backend_open(GVfsBackendCdda *backend, const char *name)
{
  char path[64];
  snprintf(path, sizeof(path), "/%s", name);
  GVfsJobOpenForRead job = { .filename = path, .error = -1 };
  int inits = paranoia_inits;
  do_open_for_read(backend, &job, job.filename);
  if (job.handle == NULL) {
    printf("backend %s: open refused (%s), paranoia initialised %d time(s)\n", name,
           job.error == G_IO_ERROR_NOT_FOUND ? "not found" : job.error == G_IO_ERROR_FAILED ? "failed" : "other",
           paranoia_inits - inits);
    return;
  }
  ReadHandle *h = job.handle;
  if (h->first_sector < 0 || h->last_sector < h->first_sector) {
    printf("backend %s: OPENED a bad sector range, %ld to %ld (not read)\n", name, h->first_sector, h->last_sector);
    free_read_handle(h);
    return;
  }
  long first = h->first_sector, last = h->last_sector;
  long want = (last - first + 1) * CDIO_CD_FRAMESIZE_RAW;
  unsigned char *pcm = g_malloc(want + CDIO_CD_FRAMESIZE_RAW);
  unsigned char buffer[CDIO_CD_FRAMESIZE_RAW];
  long got = 0;
  GVfsJobRead rjob = { .error = -1 };
  do_read(backend, &rjob, h, (char *)buffer, sizeof(buffer));   /* the WAV header */
  long header = rjob.bytes;
  for (;;) {
    do_read(backend, &rjob, h, (char *)buffer, sizeof(buffer));
    if (rjob.error != -1 || rjob.bytes == 0) break;
    if (got + (long)rjob.bytes > want) break;
    memcpy(pcm + got, buffer, rjob.bytes);
    got += rjob.bytes;
  }
  int same = got == want && compare_range(pcm, first, last - first + 1);
  printf("backend %s: opened sectors %ld to %ld, header %ld bytes, PCM %ld bytes read: %s\n", name, first, last,
         header, got, same ? "IDENTICAL to the image" : "DIFFERENT from the image");
  g_free(pcm);
  free_read_handle(h);
}

int main(int argc, char **argv)
{
  const char *cue = argv[1];
  bin_path = argv[2];
  g_file_get_contents(bin_path, (char **)&bin_data, (gsize *)&bin_size, NULL);

  GVfsBackendCdda backend = { .device_path = cue };
  backend.drive = cdio_cddap_identify(cue, 0, NULL);
  if (backend.drive == NULL) { printf("cdio_cddap_identify failed\n"); return 3; }
  fetch_metadata(&backend);
  if (cdio_cddap_open(backend.drive) != 0) { printf("cdio_cddap_open failed\n"); return 3; }
  cdrom_drive_t *d = backend.drive;
  track_t first = cdio_get_first_track_num(d->p_cdio), last = cdio_get_last_track_num(d->p_cdio);
  printf("TOC: first track %d, last track %d, tracks %d; start sectors:", first, last, d->tracks);
  for (int i = 0; i <= d->tracks; i++) printf(" %ld", (long)d->disc_toc[i].dwStartSector);
  printf(" (last is the lead-out)\n");
  printf("audio flag (cdio_cddap_track_audiop): track 0 = %d", cdio_cddap_track_audiop(d, 0));
  for (int t = first; t <= last; t++) printf(", track %d = %d", t, cdio_cddap_track_audiop(d, t));
  printf("\n");
  long f0 = cdio_cddap_track_firstsector(d, 0), l0 = cdio_cddap_track_lastsector(d, 0);
  printf("track 0 (pregap): first sector %ld, last sector %ld\n", f0, l0);
  for (int t = first; t <= last; t++)
    printf("track %d: first sector %ld, last sector %ld\n", t,
           (long)cdio_cddap_track_firstsector(d, t), (long)cdio_cddap_track_lastsector(d, t));

  lowlevel(d, "track 0", f0, l0);
  for (int t = first; t <= last; t++)
    lowlevel(d, t == first ? "track 1" : "track 2", cdio_cddap_track_firstsector(d, t), cdio_cddap_track_lastsector(d, t));

  const char *names[] = { "Track 0.wav", "Track 00.wav", "Track 1.wav", "Track 2.wav", "Track 3.wav", "Track 99.wav" };
  for (int i = 0; i < 6; i++) backend_open(&backend, names[i]);

  GVfsJobEnumerate ejob = { .error = -1 };
  do_enumerate(&backend, &ejob, "/", NULL, 0);
  printf("listing:");
  for (int i = 0; i < listed_count; i++) printf(" %s (%ld bytes)", listed_name[i], listed_size[i]);
  if (listed_count == 0) printf(" nothing");
  printf("\n");
  const char *qnames[] = { "/Track 0.wav", "/Track 00.wav", "/Track 1.wav", "/Track 2.wav", "/Track 3.wav" };
  for (int i = 0; i < 5; i++) {
    GFileInfo *info = g_file_info_new();
    GVfsJobQueryInfo qjob = { .filename = qnames[i], .error = -1 };
    do_query_info(&backend, &qjob, qnames[i], 0, info, NULL);
    if (qjob.error == -1)
      printf("query_info %s: ok, size %ld, duration %lu s\n", qnames[i] + 1, (long)g_file_info_get_size(info),
             (unsigned long)g_file_info_get_attribute_uint64(info, "xattr::org.gnome.audio.duration"));
    else
      printf("query_info %s: refused\n", qnames[i] + 1);
    g_object_unref(info);
  }
  return 0;
}
"""


def main():
    backend, cue, binfile = (Path(a) for a in sys.argv[1:4])
    source = backend.read_text()
    start = source.index("static int\nget_track_num_from_name")
    end = source.index("static void\ndo_seek_on_read", start)
    start2 = source.index("static void\nset_info_for_track")
    end2 = source.index("static void\ndo_query_fs_info", start2)
    start3 = source.index("#if LIBCDIO_VERSION_NUM < 84\nstatic char *\ncdtext_string_to_utf8")
    end3 = source.index("static void\non_uevent", start3)
    flags = shlex.split(subprocess.check_output(
        ["pkg-config", "--cflags", "--libs", "gio-2.0", "libcdio_paranoia"], text=True))
    with tempfile.TemporaryDirectory() as directory:
        harness = Path(directory) / "test.c"
        binary = Path(directory) / "test"
        harness.write_text(PREAMBLE + source[start3:end3] + source[start:end] +
                           source[start2:end2] + MAIN)
        subprocess.run(["cc", "-std=gnu11", "-DHAVE_STRNDUP", "-Wno-unused-function", str(harness),
                        *flags, "-o", str(binary)], check=True)
        return subprocess.run([str(binary), str(cue), str(binfile)], timeout=60).returncode


if __name__ == "__main__":
    raise SystemExit(main())
