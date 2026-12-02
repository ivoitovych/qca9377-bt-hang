#!/usr/bin/env python3
"""Open one track of a simulated audio CD with the cdda backend's own code.

Usage: gvfs-cdda-track-test.py BACKEND_C LIBCDIO_SRC FIRST TRACK [options]

The simulated disc has three tracks numbered FIRST, FIRST+1 and FIRST+2, 1500 sectors
each. The program compiles the backend's code from get_track_num_from_name() up to
do_seek_on_read(), taken unchanged from BACKEND_C (daemon/gvfsbackendcdda.c), against a
fake libcdio driver, opens "Track TRACK.wav" and, if it opens, reads it to the end.

Options (version 2; without them the program behaves as version 1):
  --data N          track N is a data track
  --count-reported N  what the driver answers to "how many tracks" (default 3; 0 and 255
                    (CDIO_INVALID_TRACK) are the interesting ones). FIRST = 255 makes the
                    first-track answer the sentinel.
  --toc I=S         set the start sector of TOC entry I (0 = first track, 3 = lead-out) to S
                    (repeatable); used for negative and inverted sector ranges
  --invalid-disc    the disc's track numbers are not usable (sentinel, 0, above 99, first
                    above last): opening any track counts as wrong
  --pregap N        the first track starts at sector N (default 0, no pregap). "Track 0" is
                    libcdio-paranoia's pregap, sectors 0 to N-1: expected to open if N > 0
  --number-text T   open "Track T.wav" instead of "Track TRACK.wav" (e.g. 00 for "Track 00.wav");
                    TRACK still says which track the program expects to see

Exit 0: an audio track on the disc opened and read with the expected PCM, then EOF.
Exit 1: the open was refused.
Exit 2: a track that is not an audio track on the disc opened, or the wrong sectors did,
        or a bad sector range (negative start, end before start) was accepted.
A failed assertion means that a read returned the wrong data.
Every run prints how often paranoia was initialised and the drive was read.

Needs a C compiler, pkg-config and the gio-2.0, libcdio and libcdio_paranoia development
files. LIBCDIO_SRC is an unpacked libcdio source tree of the installed version: the fake
driver fills libcdio's private driver struct (lib/driver/cdio_private.h). No disc, daemon,
privilege or network is needed.
"""
import argparse
from pathlib import Path
import shlex
import subprocess
import tempfile

PREAMBLE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <gio/gio.h>
#include <cdio/version.h>
#define DO_NOT_WANT_PARANOIA_COMPATIBILITY
#include <cdio/paranoia/paranoia.h>
#include "cdio_private.h"

/* Stand-ins for the daemon types; job results are recorded instead of sent over D-Bus. */
typedef struct {
  cdrom_drive_t *drive;
  int num_open_files;
  const char *device_path;
  char *album_title, *album_artist, *genre;
  GList *tracks;
} GVfsBackendCdda;
typedef GVfsBackendCdda GVfsBackend;
typedef struct {
  const char *filename;
  int error;
  gsize bytes;
  void *handle;
} GVfsJobOpenForRead;
typedef GVfsJobOpenForRead GVfsJobRead;
typedef void *GVfsBackendHandle;
#define G_VFS_BACKEND_CDDA(x) (x)
#define G_VFS_JOB(x) (x)
#define _(x) (x)
static char last_message[256];
#define g_vfs_job_failed(j,domain,code,...) ((j)->error=(code), g_snprintf(last_message, sizeof(last_message), __VA_ARGS__))
#define g_vfs_job_failed_from_error(j,e) ((j)->error=(e)->code, g_strlcpy(last_message, (e)->message, sizeof(last_message)), g_error_free(e))
#define g_vfs_job_succeeded(j) ((void)0)
#define g_vfs_job_open_for_read_set_can_seek(j,v) ((void)0)
#define g_vfs_job_open_for_read_set_handle(j,v) ((j)->handle=(v))
#define g_vfs_job_read_set_size(j,n) ((j)->bytes=(n))

/* Counters: how often the backend starts paranoia, how often the fake drive is read. */
static int paranoia_inits;
static long drive_reads;
#define cdio_paranoia_init(d) (paranoia_inits++, (cdio_paranoia_init)(d))
"""

# The fake drive. COUNT_REPORTED is what the driver says; the real disc has three tracks.
FIXTURE_HEAD = r"""
enum { track_count = 3, sectors_per_track = 1500 };

static track_t first(void *unused) { return FIRST_TRACK; }
static track_t count(void *unused) { return COUNT_REPORTED; }

static track_format_t format(void *unused, track_t track)
{
  if (track >= FIRST_TRACK && track < FIRST_TRACK + track_count)
    return track == DATA_TRACK ? TRACK_FORMAT_DATA : TRACK_FORMAT_AUDIO;
  return TRACK_FORMAT_ERROR;
}

static lba_t start_lba(void *unused, track_t track)
{
  if (track == CDIO_CDROM_LEADOUT_TRACK)
    track = FIRST_TRACK + track_count;
  return cdio_lsn_to_lba(PREGAP + (track - FIRST_TRACK) * sectors_per_track);
}

/* Every byte of sector s is s % 251, so a read from the wrong place shows. */
static long read_audio(cdrom_drive_t *drive, void *dest, lsn_t sector, long count)
{
  drive_reads++;
  /* A timed cache-management read can use a null data pointer. */
  if (dest != NULL)
    for (long i = 0; i < count; i++)
      memset((char *)dest + i * CDIO_CD_FRAMESIZE_RAW,
             (sector + i) % 251, CDIO_CD_FRAMESIZE_RAW);
  return count;
}
"""

MAIN = r"""
static void counters(void)
{
  printf("  paranoia initialised %d time(s), drive read %ld time(s)\n", paranoia_inits, drive_reads);
}

int main(void)
{
  CdIo_t io = { .op = { .get_first_track_num = first, .get_num_tracks = count,
                        .get_track_lba = start_lba, .get_track_format = format } };
  cdrom_drive_t drive = { .p_cdio = &io, .opened = 1, .tracks = track_count,
                          .nsectors = 16, .read_audio = read_audio };
  GVfsBackendCdda backend = { .drive = &drive, .device_path = "fixture" };
  char name[32];
  unsigned char buffer[CDIO_CD_FRAMESIZE_RAW];

  for (int i = 0; i <= track_count; i++) {
    drive.disc_toc[i].bTrack = FIRST_TRACK + i;
    drive.disc_toc[i].dwStartSector = PREGAP + i * sectors_per_track;
  }
  TOC_OVERRIDES
  int idx = OPEN_TRACK - FIRST_TRACK;
  /* Track 0 is libcdio-paranoia's pregap before the first track: sectors 0 to the first
   * track's start - 1, there only if the first track does not start at sector 0 */
  int is_pregap = OPEN_TRACK == 0 && FIRST_TRACK >= 1;
  int on_disc = is_pregap ? (!INVALID_DISC && drive.disc_toc[0].dwStartSector > 0)
                          : (!INVALID_DISC && idx >= 0 && idx < track_count && OPEN_TRACK != DATA_TRACK);
  long want_first = on_disc ? (is_pregap ? 0 : drive.disc_toc[idx].dwStartSector) : 0;
  long want_last = on_disc ? (is_pregap ? drive.disc_toc[0].dwStartSector - 1
                                        : drive.disc_toc[idx + 1].dwStartSector - 1) : 0;

  if (NAME_TEXT[0])
    snprintf(name, sizeof(name), "/%s", NAME_TEXT);
  else
    snprintf(name, sizeof(name), "/Track %d.wav", OPEN_TRACK);
  GVfsJobOpenForRead job = { .filename = name, .error = -1 };

  printf("disc: first track answer %d, count answer %d%s\n", FIRST_TRACK, COUNT_REPORTED,
         DATA_TRACK ? ", one of the tracks is a data track" : "");
  do_open_for_read(&backend, &job, job.filename);
  if (job.handle == NULL) {
    printf("%s: open refused (%s)\n", name + 1,
           job.error == G_IO_ERROR_NOT_FOUND ? "not found" :
           job.error == G_IO_ERROR_FAILED ? "failed" : "other error");
    counters();
    return 1;
  }

  ReadHandle *h = job.handle;
  if (!on_disc) {
    printf("%s: opened sectors %ld to %ld, but it is not an audio track on the disc\n",
           name + 1, h->first_sector, h->last_sector);
    free_read_handle(h);
    counters();
    return 2;
  }
  if (h->first_sector < 0 || h->last_sector < h->first_sector) {
    printf("%s: opened a bad sector range, %ld to %ld\n", name + 1, h->first_sector, h->last_sector);
    free_read_handle(h);
    counters();
    return 2;
  }
  if (h->first_sector != want_first || h->last_sector != want_last) {
    printf("%s: opened sectors %ld to %ld, the wrong ones\n", name + 1, h->first_sector, h->last_sector);
    free_read_handle(h);
    counters();
    return 2;
  }
  do_read(&backend, &job, h, (char *)buffer, sizeof(buffer));
  assert(job.bytes == (gsize)h->header_size && memcmp(buffer, "RIFF", 4) == 0);
  GChecksum *sum = g_checksum_new(G_CHECKSUM_SHA256);
  for (long sector = want_first; sector <= want_last; sector++) {
    do_read(&backend, &job, h, (char *)buffer, sizeof(buffer));
    assert(job.error == -1 && job.bytes == sizeof(buffer));
    for (size_t i = 0; i < sizeof(buffer); i++)
      assert(buffer[i] == sector % 251);
    g_checksum_update(sum, buffer, sizeof(buffer));
  }
  do_read(&backend, &job, h, (char *)buffer, sizeof(buffer));
  assert(job.error == -1 && job.bytes == 0);
  free_read_handle(h);
  printf("  PCM sectors %ld to %ld, SHA-256 %s\n", want_first, want_last, g_checksum_get_string(sum));
  g_checksum_free(sum);
  printf("%s: read all %ld PCM bytes, then EOF\n", name + 1,
         (want_last - want_first + 1) * CDIO_CD_FRAMESIZE_RAW);
  counters();
  return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("backend", type=Path)
    parser.add_argument("libcdio_source", type=Path)
    parser.add_argument("first", type=int)
    parser.add_argument("track", type=int)
    parser.add_argument("--data", type=int, default=0)
    parser.add_argument("--count-reported", type=int, default=3)
    parser.add_argument("--toc", action="append", default=[])
    parser.add_argument("--invalid-disc", action="store_true")
    parser.add_argument("--pregap", type=int, default=0)
    parser.add_argument("--number-text", default="")
    args = parser.parse_args()

    overrides = ""
    for item in args.toc:
        index, sector = item.split("=")
        overrides += f"  drive.disc_toc[{int(index)}].dwStartSector = {int(sector)};\n"

    source = args.backend.read_text()
    start = source.index("static int\nget_track_num_from_name")
    end = source.index("static void\ndo_seek_on_read", start)
    flags = shlex.split(subprocess.check_output(
        ["pkg-config", "--cflags", "--libs", "gio-2.0", "libcdio_paranoia"], text=True))
    lib = args.libcdio_source.resolve()
    with tempfile.TemporaryDirectory() as directory:
        harness = Path(directory) / "test.c"
        binary = Path(directory) / "test"
        harness.write_text(PREAMBLE + FIXTURE_HEAD + source[start:end] +
                           MAIN.replace("TOC_OVERRIDES", overrides))
        subprocess.run(
            ["cc", "-std=gnu11", "-DHAVE_STRNDUP", "-Wno-unused-function",
             f"-DFIRST_TRACK={args.first}", f"-DOPEN_TRACK={args.track}",
             f"-DDATA_TRACK={args.data}", f"-DCOUNT_REPORTED={args.count_reported}",
             f"-DINVALID_DISC={int(args.invalid_disc)}", f"-DPREGAP={args.pregap}",
             '-DNAME_TEXT="' + ("Track " + args.number_text + ".wav" if args.number_text else "") + '"',
             "-I" + str(lib / "lib/driver"), str(harness),
             *flags, "-I" + str(lib / "include"), "-o", str(binary)],
            check=True)
        return subprocess.run([str(binary)], timeout=15).returncode


if __name__ == "__main__":
    raise SystemExit(main())
