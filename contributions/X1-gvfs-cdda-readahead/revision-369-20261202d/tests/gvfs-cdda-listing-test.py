#!/usr/bin/env python3
"""List and describe the tracks of a simulated audio CD with the cdda backend's own code.

Usage: gvfs-cdda-listing-test.py BACKEND_C LIBCDIO_SRC FIRST [options]

Same fake drive as gvfs-cdda-track-test.py (three tracks numbered FIRST to FIRST+2). The
program compiles the backend's code from get_track_num_from_name() up to do_seek_on_read()
and from set_info_for_track() up to do_query_fs_info(), taken unchanged from BACKEND_C, then
  - runs do_enumerate() and prints the names and sizes it lists,
  - runs do_query_info() for "Track 0.wav" to "Track <FIRST+4>.wav" and prints the result
    and what it attaches: the title, or with --real-metadata the duration.

Options:
  --data N            track N is a data track
  --count-reported N  what the driver answers to "how many tracks" (default 3)
  --invalid-disc      the disc's track numbers are not usable (sentinel, 0, above 99, first
                      above last): nothing may be listed and every query must be refused
  --varlen            the tracks are 10, 20 and 30 seconds long (750, 1500, 2250 sectors)
  --pregap N          the first track starts at sector N (a pregap, "Track 0", before it)
  --real-metadata     do not seed the metadata list: run the backend's own fetch_metadata()
                      (with cdio_open() answering the fake drive; there is no CD-Text) and
                      check xattr::org.gnome.audio.duration of every track against its length.
                      Without this option the list is seeded with "Title <n>" for track n and
                      the title is checked.
Exit 0: the listing is exactly the audio tracks of the disc, every listed track and no other
can be queried, and each carries its own title (or duration). Exit 1: anything else.
"""
import argparse
import importlib.util
from pathlib import Path
import shlex
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("track_test", HERE / "gvfs-cdda-track-test.py")
track_test = importlib.util.module_from_spec(spec)
spec.loader.exec_module(track_test)

PREAMBLE = track_test.PREAMBLE + r"""
#include <cdio/cdio.h>
#include <cdio/util.h>
typedef struct { char *artist; char *title; int duration; } GVfsBackendCddaTrack;
typedef struct { const char *filename; int error; } GVfsJobQueryInfo;
typedef struct { int error; GList *infos; } GVfsJobEnumerate;
/* do_enumerate() frees the infos after adding them, so record name and size here */
static char listed_name[100][32];
static long listed_size[100];
static int listed_count;
static void record_infos (GList *l)
{
  for (; l; l = l->next, listed_count++) {
    g_strlcpy (listed_name[listed_count], g_file_info_get_name (l->data), 32);
    listed_size[listed_count] = g_file_info_get_size (l->data);
  }
}
#define g_vfs_job_enumerate_add_infos(j,l) record_infos (l)
#define g_vfs_job_enumerate_done(j) ((void)0)
"""

FIXTURE_HEAD = r"""
enum { track_count = 3 };
#if VARLEN
static const long lengths[track_count] = { 750, 1500, 2250 };
#else
static const long lengths[track_count] = { 1500, 1500, 1500 };
#endif
static long start_of(int i)   /* first sector of TOC entry i, 3 is the lead-out */
{
  long s = PREGAP;
  for (int k = 0; k < i; k++) s += lengths[k];
  return s;
}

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
  int i = track == CDIO_CDROM_LEADOUT_TRACK ? track_count : track - FIRST_TRACK;
  if (i < 0 || i > track_count)
    return CDIO_INVALID_LBA;
  return cdio_lsn_to_lba(start_of(i));
}

static long read_audio(cdrom_drive_t *drive, void *dest, lsn_t sector, long count)
{
  drive_reads++;
  if (dest != NULL)
    for (long i = 0; i < count; i++)
      memset((char *)dest + i * CDIO_CD_FRAMESIZE_RAW,
             (sector + i) % 251, CDIO_CD_FRAMESIZE_RAW);
  return count;
}

/* fetch_metadata() opens its own libcdio handle: answer with the fake drive */
static CdIo_t fake_io;
#define cdio_open(path, driver) (&fake_io)
#define cdio_destroy(p) ((void)0)
"""

MAIN = r"""
int main(void)
{
  fake_io = (CdIo_t) { .op = { .get_first_track_num = first, .get_num_tracks = count,
                               .get_track_lba = start_lba, .get_track_format = format } };
  cdrom_drive_t drive = { .p_cdio = &fake_io, .opened = 1, .tracks = track_count,
                          .nsectors = 16, .read_audio = read_audio };
  GVfsBackendCdda backend = { .drive = &drive, .device_path = "fixture" };
  int failures = 0;

  for (int i = 0; i <= track_count; i++) {
    drive.disc_toc[i].bTrack = FIRST_TRACK + i;
    drive.disc_toc[i].dwStartSector = start_of(i);
  }
#if REAL_METADATA
  fetch_metadata(&backend);
  assert(g_list_length(backend.tracks) == track_count);
#else
  for (int i = 0; i < track_count; i++) {
    GVfsBackendCddaTrack *t = g_new0 (GVfsBackendCddaTrack, 1);
    t->title = g_strdup_printf ("Title %d", FIRST_TRACK + i);
    backend.tracks = g_list_append (backend.tracks, t);
  }
#endif
  printf("disc: first track answer %d, count answer %d%s%s\n", FIRST_TRACK, COUNT_REPORTED,
         DATA_TRACK ? ", one of the tracks is a data track" : "",
         INVALID_DISC ? ", numbers not usable" : "");

  GVfsJobEnumerate ejob = { .error = -1 };
  char listed[128] = { 0 };
  do_enumerate(&backend, &ejob, "/", NULL, 0);
  for (int i = 0; i < listed_count; i++) {
    int n = 0;
    sscanf(listed_name[i], "Track %d.wav", &n);
    printf("listed: %s (%ld bytes)\n", listed_name[i], listed_size[i]);
    if (n >= 0 && n < 128) listed[n] = 1;
  }
  if (listed_count == 0) printf("listed: nothing\n");

  for (int n = 0; n <= FIRST_TRACK + track_count + 1 && n < 127; n++) {
    char name[32];
    snprintf(name, sizeof(name), "/Track %d.wav", n);
    GFileInfo *info = g_file_info_new();
    GVfsJobQueryInfo qjob = { .filename = name, .error = -1 };
    do_query_info(&backend, &qjob, name, 0, info, NULL);
    int exists = !INVALID_DISC && n >= FIRST_TRACK && n < FIRST_TRACK + track_count && n != DATA_TRACK;
    int ok = qjob.error == -1;
    const char *title = ok ? g_file_info_get_attribute_string(info, "xattr::org.gnome.audio.title") : NULL;
    guint64 duration = ok ? g_file_info_get_attribute_uint64(info, "xattr::org.gnome.audio.duration") : 0;
    char want[32];
    snprintf(want, sizeof(want), "Title %d", n);
    long want_duration = exists ? lengths[n - FIRST_TRACK] / 75 : 0;
#if REAL_METADATA
    int meta_ok = !ok || duration == (guint64)want_duration;
#else
    int meta_ok = !ok || (title != NULL && strcmp(title, want) == 0);
#endif
    int good = (ok == exists) && (listed[n] ? 1 : 0) == exists && meta_ok;
#if REAL_METADATA
    printf("query_info Track %d.wav: %s", n, ok ? "ok" : "refused");
    if (ok) printf(", duration %lu s (expected %ld s)", (unsigned long)duration, want_duration);
    printf("%s\n", good ? "" : "  <-- UNEXPECTED");
#else
    printf("query_info Track %d.wav: %s%s%s%s\n", n, ok ? "ok" : "refused",
           ok ? ", title " : "", title ? title : "", good ? "" : "  <-- UNEXPECTED");
#endif
    if (!ok) printf("  error: code %d (NOT_FOUND is %d), message \"%s\"\n", qjob.error, G_IO_ERROR_NOT_FOUND, last_message);
    if (!good) failures++;
    g_object_unref(info);
  }
  /* Names that must be refused: Track 00 parses as track 0 (neither listed nor described, as
   * Track 0), the others are a track above 99, trailing characters, a number that does not fit
   * a track, and a name that is not a track at all. */
  const char *refused_names[] = { "/Track 00.wav", "/Track 14.wav", "/Track 100.wav", "/Track 1junk.wav",
                                  "/Track 4294967297.wav", "/Track -1.wav", "/Foo.wav" };
  for (int i = 0; i < 7; i++) {
    GFileInfo *info = g_file_info_new();
    GVfsJobQueryInfo qjob = { .filename = refused_names[i], .error = -1 };
    do_query_info(&backend, &qjob, refused_names[i], 0, info, NULL);
    printf("query_info %s: %s%s\n", refused_names[i] + 1, qjob.error == -1 ? "ok" : "refused",
           qjob.error == -1 ? "  <-- UNEXPECTED" : "");
    if (qjob.error != -1)
      printf("  error: code %d (NOT_FOUND is %d), message \"%s\"\n", qjob.error, G_IO_ERROR_NOT_FOUND, last_message);
    if (qjob.error == -1) failures++;
    g_object_unref(info);
  }
  printf(failures ? "FAIL: %d unexpected\n" : "PASS: listing and query_info agree\n", failures);
  return failures ? 1 : 0;
}
"""


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("backend", type=Path)
    parser.add_argument("libcdio_source", type=Path)
    parser.add_argument("first", type=int)
    parser.add_argument("--data", type=int, default=0)
    parser.add_argument("--count-reported", type=int, default=3)
    parser.add_argument("--invalid-disc", action="store_true")
    parser.add_argument("--varlen", action="store_true")
    parser.add_argument("--real-metadata", action="store_true")
    parser.add_argument("--pregap", type=int, default=0)
    args = parser.parse_args()

    source = args.backend.read_text()
    start = source.index("static int\nget_track_num_from_name")
    end = source.index("static void\ndo_seek_on_read", start)
    start2 = source.index("static void\nset_info_for_track")
    end2 = source.index("static void\ndo_query_fs_info", start2)
    # fetch_metadata() and the helper before it, only when its real code is wanted
    start3 = source.index("#if LIBCDIO_VERSION_NUM < 84\nstatic char *\ncdtext_string_to_utf8")
    end3 = source.index("static void\non_uevent", start3)
    fetch = source[start3:end3] if args.real_metadata else ""
    flags = shlex.split(subprocess.check_output(
        ["pkg-config", "--cflags", "--libs", "gio-2.0", "libcdio_paranoia"], text=True))
    lib = args.libcdio_source.resolve()
    with tempfile.TemporaryDirectory() as directory:
        harness = Path(directory) / "test.c"
        binary = Path(directory) / "test"
        harness.write_text(PREAMBLE + FIXTURE_HEAD + fetch + source[start:end] +
                           source[start2:end2] + MAIN)
        subprocess.run(
            ["cc", "-std=gnu11", "-DHAVE_STRNDUP", "-Wno-unused-function",
             f"-DFIRST_TRACK={args.first}", f"-DDATA_TRACK={args.data}",
             f"-DCOUNT_REPORTED={args.count_reported}",
             f"-DINVALID_DISC={int(args.invalid_disc)}", f"-DVARLEN={int(args.varlen)}",
             f"-DREAL_METADATA={int(args.real_metadata)}", f"-DPREGAP={args.pregap}",
             "-I" + str(lib / "lib/driver"), str(harness),
             *flags, "-I" + str(lib / "include"), "-o", str(binary)],
            check=True)
        return subprocess.run([str(binary)], timeout=15).returncode


if __name__ == "__main__":
    raise SystemExit(main())
