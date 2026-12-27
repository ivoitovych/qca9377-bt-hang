# libcdio: a test for the new refusal, and an unsigned subtraction (part 3 of 3)

Written 2026-12-27. This page can be read alone. It is one of three parts of one review request; the
whole, with all five commits, is `reviews/2026-12-27T1108Z-gvfs-369-and-libcdio-answer-to-maintainer-review-revised-selfcontained.md` in the same repository. Nothing here has
been pushed, posted or opened upstream.

**This part holds:** the second and third of three libcdio commits, the decisions behind them, the tests, and the rest of the pull-request text.

**The other parts:** part 1, the gvfs commits; part 2, libcdio commit 1, which these two follow: it makes `cdio_get_track_sec_count()` compare a track number with the disc's first and last track numbers instead of the track count, and refuse a track number outside 1 to 99.

## What we ask of you

Please review this as you see fit. We would like your view of each piece shown here: the code and each text to be
posted. Corrections of any kind are welcome, and so is anything else you notice, whether or not it fits a heading
here. If you disagree with a choice of ours, please say so. Treat every statement on this page as a claim to
check; where you checked one yourself, say against which source. If something should be tested that was not, say
what.

A note on reading the patches: they are the patch files as `git format-patch` wrote them, without their first
lines (sender) and their last (git version). In a diff, an unchanged empty line is a line holding one space; if
your copy of this page lost such a space at the end of a block, `git apply` will call the patch corrupt.

## Background, in short

`cdio_get_track_sec_count()` (libcdio, `lib/driver/track.c`) returns the number of sectors of a track. Commit 1
of this series (part 2) corrects it for discs whose first track is not numbered 1 and adds one guard: a track
number outside 1 to 99 is refused. The two commits here add a test for that guard and change the function's
final subtraction.

## The decisions in these commits, and the evidence for each

**3.4 libcdio: a test for that guard.** With the guard line removed, the BIN/CUE test and the existing `track`
test still pass, because the image drivers never report a track number outside 1 to 99. Commit 2 adds a small
driver inside `test/driver/track.c`; without the guard line it fails with eight lines such as "Incorrect: track
100 of a disc with 99 tracks from 2 has 100 sectors, not 0." It includes the library's private header
`cdio_private.h`, which is why it is a separate commit a maintainer can drop.

**3.5 libcdio: the signed subtraction.** The function ends with `next_lba - start_lba` on a signed 32-bit type.
For most back ends the starts come from minute, second and frame fields and are bounded. The FreeBSD driver takes
each start as a 32-bit value from the drive (`freebsd.c`, through `ntohl()` and `cdio_lsn_to_lba()`, which adds
150); its real code, run in a FreeBSD 15.1 guest with the `ioctl()` answers supplied by the test program, reports
`signed integer overflow: 2147483647 - -1 cannot be represented in type 'lba_t'`. Not shown: that a physical drive
hands such a table through. (A hand-made cdrdao TOC file also ends in our subtraction with such values, but only
after a signed overflow in the cdrdao parser itself, `cdrdao.c:1001`; that parser is not changed here.) Commit 3
subtracts as unsigned; by then the function has returned 0 unless the next start is above the track's own, so the
difference fits. The old expression has undefined behaviour in that case; on the builds tested it happened to
return the same value, so the added test case fails only where a UBSan report is fatal.

## The commits, in full (libcdio commits 2 and 3 of 3, on main `de2cb63a` with commit 1)

### 5.2 libcdio commit 2 of 3

```
Date: Sun, 27 Dec 2026 11:38:46 +0100
Subject: [PATCH 2/3] test: check cdio_get_track_sec_count() with out-of-range
 track numbers

The image drivers refuse track numbers outside 1 to 99, so a test with
BIN/CUE images can't tell whether cdio_get_track_sec_count() answers 0
for such a track when a driver reports it, as the check on u_track
against CDIO_CD_MIN_TRACK_NO and CDIO_CD_MAX_TRACKS makes it do.

Add a small driver to test/driver/track.c that reports the first track
and the number of tracks it is told to, and check every track number
from 0 to 255 on discs that start at track 1, 0, 2 and 97, and on one
that starts at 250. Tracks 1 to 99 of the driver's range have their
length, any other track has 0.

These checks need no image driver, so they run before the part of the
test that is skipped without one. The driver is set up as in
mmc_timeout.c and mmc_blocksize.c, with cdio_private.h included by its
relative path.
---
 test/driver/track.c | 72 +++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 72 insertions(+)

diff --git a/test/driver/track.c b/test/driver/track.c
index 7a2cf791..48a384c7 100644
--- a/test/driver/track.c
+++ b/test/driver/track.c
@@ -43,6 +43,7 @@ gcc -g3 -Wall -DHAVE_CONFIG_H -I../.. -I../../include track.c ../../lib/driver/.
 #include <cdio/cdio.h>
 #include <cdio/cd_types.h>
 #include <cdio/logging.h>
+#include "../../lib/driver/cdio_private.h"
 
 #ifndef DATA_DIR
 #define DATA_DIR "../data"
@@ -60,15 +61,86 @@ log_handler (cdio_log_level_t level, const char message[])
   }
 }
 
+/* A driver that reports the first track and the number of tracks it is
+   told to, and whose tracks are 100 sectors long. Like the real drivers
+   it only answers for the tracks it reports and for the lead-out. */
+static track_t fake_first, fake_num;
+
+static track_t
+fake_get_first_track_num(void *p_env)
+{
+  return fake_first;
+}
+
+static track_t
+fake_get_num_tracks(void *p_env)
+{
+  return fake_num;
+}
+
+static lba_t
+fake_get_track_lba(void *p_env, track_t i_track)
+{
+  if (CDIO_CDROM_LEADOUT_TRACK == i_track)
+    return 100 * fake_num;
+  if (i_track < fake_first || i_track >= fake_first + fake_num)
+    return CDIO_INVALID_LBA;
+  return 100 * (i_track - fake_first);
+}
+
+/* A CD has tracks 1 to 99, so the sector count of any other track number
+   is 0 even if a driver reports it; the tracks that the driver reports
+   within 1 to 99 have their length, wherever the numbering starts */
+static int
+check_sec_count(track_t i_first, track_t i_num)
+{
+  CdIo_t cdio;
+  unsigned int u;
+  int ret = 0;
+
+  memset(&cdio, 0, sizeof(cdio));
+  cdio.op.get_first_track_num = fake_get_first_track_num;
+  cdio.op.get_num_tracks = fake_get_num_tracks;
+  cdio.op.get_track_lba = fake_get_track_lba;
+  fake_first = i_first;
+  fake_num = i_num;
+
+  for (u = 0; u < 256; u++) {
+    unsigned int want = (u >= 1 && u <= 99 && u >= i_first
+                         && u < (unsigned int) i_first + i_num) ? 100 : 0;
+    unsigned int got = cdio_get_track_sec_count(&cdio, u);
+
+    if (got != want) {
+      printf("Incorrect: track %u of a disc with %u tracks from %u has %u "
+             "sectors, not %u.\n", u, (unsigned int) i_num,
+             (unsigned int) i_first, got, want);
+      ret = 1;
+    }
+  }
+  return ret;
+}
+
 int
 main(int argc, const char *argv[])
 {
   CdIo_t *cdObj;
   track_t i_track;
   lsn_t lsn;
+  int ret;
 
   cdio_log_set_handler (log_handler);
 
+  /* These need no image driver, so they come before the test that is
+     skipped without one: first track 0, the first track above 1, and
+     numbers above 99 */
+  ret = check_sec_count(1, 3);
+  ret |= check_sec_count(0, 3);
+  ret |= check_sec_count(2, 99);
+  ret |= check_sec_count(97, 4);
+  ret |= check_sec_count(250, 5);
+  if (ret)
+    return 5;
+
   if (cdio_have_driver(DRIVER_BINCUE)) {
       cdObj = cdio_open(DATA_DIR "/cdda.cue", DRIVER_UNKNOWN);
   } else if (cdio_have_driver(DRIVER_CDRDAO)) {
```

### 5.3 libcdio commit 3 of 3

```
Date: Mon, 21 Dec 2026 06:19:03 +0100
Subject: [PATCH 3/3] cdio_get_track_sec_count: subtract as unsigned

cdio_get_track_sec_count() subtracts two lba_t values and converts the
result to unsigned int. lba_t is signed, and the subtraction overflows
when a track's start is negative and the next start is large:

  track.c: runtime error: signed integer overflow: 2147483647 - -1
  cannot be represented in type 'lba_t' (aka 'int')

The FreeBSD driver can supply such a pair: it takes each start as a
32-bit value from the drive's table of contents and passes it through
cdio_lsn_to_lba().

The function has returned 0 by then unless the next start is above the
track's own, so the difference is below 2^32. Subtract as unsigned,
which is well defined and gives that difference.

test/driver/track.c gets a case with such a pair. The old expression
has undefined behaviour there; on the builds tested it happened to
return the same value, so the case fails only where a UBSan report is
fatal, as with the flags of the clang-ubsan workflow.
---
 lib/driver/track.c  |  4 +++-
 test/driver/track.c | 40 ++++++++++++++++++++++++++++++++++++++++
 2 files changed, 43 insertions(+), 1 deletion(-)

diff --git a/lib/driver/track.c b/lib/driver/track.c
index df66dbdf..aa0b69fb 100644
--- a/lib/driver/track.c
+++ b/lib/driver/track.c
@@ -439,5 +439,7 @@ cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
   if (next_lba <= start_lba)
     return 0;
 
-  return (unsigned int)(next_lba - start_lba);
+  /* next_lba > start_lba here, so the difference is below 2^32; subtract
+     as unsigned so that it is well defined also when it exceeds INT_MAX. */
+  return (unsigned int) next_lba - (unsigned int) start_lba;
 }
diff --git a/test/driver/track.c b/test/driver/track.c
index 48a384c7..b9c23478 100644
--- a/test/driver/track.c
+++ b/test/driver/track.c
@@ -39,6 +39,9 @@ gcc -g3 -Wall -DHAVE_CONFIG_H -I../.. -I../../include track.c ../../lib/driver/.
 #ifdef HAVE_STRING_H
 #include <string.h>
 #endif
+#ifdef HAVE_STDINT_H
+#include <stdint.h>
+#endif
 
 #include <cdio/cdio.h>
 #include <cdio/cd_types.h>
@@ -65,6 +68,7 @@ log_handler (cdio_log_level_t level, const char message[])
    told to, and whose tracks are 100 sectors long. Like the real drivers
    it only answers for the tracks it reports and for the lead-out. */
 static track_t fake_first, fake_num;
+static int fake_extreme;
 
 static track_t
 fake_get_first_track_num(void *p_env)
@@ -81,6 +85,12 @@ fake_get_num_tracks(void *p_env)
 static lba_t
 fake_get_track_lba(void *p_env, track_t i_track)
 {
+  if (fake_extreme) {
+    /* the first track starts at sector -1, the next one at INT32_MAX */
+    if (CDIO_CDROM_LEADOUT_TRACK == i_track)
+      return INT32_MAX;
+    return i_track == fake_first ? -1 : INT32_MAX;
+  }
   if (CDIO_CDROM_LEADOUT_TRACK == i_track)
     return 100 * fake_num;
   if (i_track < fake_first || i_track >= fake_first + fake_num)
@@ -120,6 +130,35 @@ check_sec_count(track_t i_first, track_t i_num)
   return ret;
 }
 
+/* Sector numbers that are far apart: the length of track 1 is 2^31
+   sectors, which an lba_t (int32_t) can't hold. The subtraction must not
+   overflow (a build with -fsanitize=undefined
+   -fno-sanitize-recover=undefined stops at the overflow) and gives the
+   length as an unsigned number */
+static int
+check_extreme(void)
+{
+  CdIo_t cdio;
+  unsigned int got;
+
+  memset(&cdio, 0, sizeof(cdio));
+  cdio.op.get_first_track_num = fake_get_first_track_num;
+  cdio.op.get_num_tracks = fake_get_num_tracks;
+  cdio.op.get_track_lba = fake_get_track_lba;
+  fake_first = 1;
+  fake_num = 2;
+  fake_extreme = 1;
+  got = cdio_get_track_sec_count(&cdio, 1);
+  fake_extreme = 0;
+  if (got != UINT32_C(2147483648)) {
+    printf("Incorrect: track 1 from sector -1 to sector %ld has %lu sectors, "
+           "not %lu.\n", (long) INT32_MAX, (unsigned long) got,
+           (unsigned long) UINT32_C(2147483648));
+    return 1;
+  }
+  return 0;
+}
+
 int
 main(int argc, const char *argv[])
 {
@@ -138,6 +177,7 @@ main(int argc, const char *argv[])
   ret |= check_sec_count(2, 99);
   ret |= check_sec_count(97, 4);
   ret |= check_sec_count(250, 5);
+  ret |= check_extreme();
   if (ret)
     return 5;
 
```

## Tests

### 6.2 libcdio, on main `de2cb63a`

- **The BIN/CUE test under the new parser.** libcdio's BIN/CUE driver changed much between our first base and this head: a stricter parser (an INDEX must not move backwards within its FILE; one PREGAP and POSTGAP a track, in their places; every track needs an INDEX 01), several FILEs per sheet, WAVE files, and sessions read from `REM SESSION` lines. Our test's sheets (first track 1, 2, 5 and 97 on a 4-sector image, INDEX at 00:00:00, 00:00:01 and 00:00:02) are still accepted and still give 1, 1 and 2 sectors: observed by the test passing on all three commits; the reasons were read in the new `bincue.c` (our sheets have no REM lines, so the session code is not taken). Of upstream's new tests, `bincue_files`, `bincue_gaps` and `bincue_wave` never call `cdio_get_track_sec_count()`; `bincue_sessions` calls it for track 1 only, and every sheet there starts at track 1. None has a first track above 1, so nothing overlaps.
- **Each of the three commits checked out and tested exactly** (Ubuntu 26.04 container; configured as the
  project's `autogen.sh` does):

| Tree | autotools `make check` | Meson `meson test` (64 tests) |
  |---|---|---|
  | main `de2cb63a` | exit 0; driver tests 23: 15 pass, 8 skipped, 0 fail | 49 ok, 1 expected failure, 14 skipped |
  | commit 1 `51cdfa57` | the same | the same |
  | commit 2 `6770b4ad` | the same | the same |
  | commit 3 `f08bbf2d` | the same | the same |

  `bincue`, upstream's four new BIN/CUE tests and `track` pass in every row. Each tree was checked out exactly (tree id compared, no modified file).

- **What fails without each change.** With only the test part of commit 1 on main, `bincue` fails with eight lines (track 3 of tracks 2 to 4 has 3 sectors, not 1; track 4 has 0, not 2; tracks 5, 6, 7 of 5 to 7 have 0; tracks 97, 98, 99 of 97 to 99 have 0). With the guard line of commit 1 removed from the tip, `track` fails with eight lines (track 0 of a disc numbered from 0; track 100 of discs numbered 2 to 100 and 97 to 100; tracks 250 to 254 of a disc numbered from 250: each "has 100 sectors, not 0"), under autotools and Meson. With the one-line change of commit 3 reverted and the flags of the project's `clang-ubsan` workflow (clang, `-fsanitize=undefined -fno-sanitize-recover=undefined`, `halt_on_error=1`; the workflow file is unchanged at this head), `make check` exits 2 and `track` fails with `track.c:442: runtime error: signed integer overflow: 2147483647 - -1`; with the change, exit 0. With gcc and no sanitizer the test passes either way.
- **The sanitizer grid** of 3.3. Run again on the tip, 13,824 cases in each of four variants (driver that checks its index or does not; ordinary or extreme start values), AddressSanitizer and UBSan: no answer outside the disc's tracks, no memory report, no overflow report; every return value equal, case by case, to the runs on the two earlier bases.
- **Hand-made images.** 27 hand-made disc images with unusual numbering: the outputs on the tip are byte-identical to those on the earlier bases, with no sanitizer output; the changed driver reads none of them differently.
- **Other platforms.** On the tip: FreeBSD 15.1 (clang 19) and NetBSD 11.1 (gcc 12) in QEMU, autotools: `bincue`, the four new BIN/CUE tests and `track` pass (on FreeBSD `mmc_read` and `mmc_write` fail for lack of a drive, as on the earlier bases without our commits; not run again on plain main at this head). MinGW cross build under Wine: `track.exe` and `bincue.exe` exit 0. Linux: as in the table.
- **Both full suites under sanitizers.** On plain main and on the tip of the series: autotools `make check` built with gcc and again with clang with `-fsanitize=address,undefined -fno-sanitize-recover=undefined` (leak detection on, reports fatal), and `meson test` with `-Db_sanitize=address,undefined`: no sanitizer report and no failing test in any run; totals as in the table. Control programs with a leak, a heap overflow and a signed overflow were reported in the same container, so the silence is not a blind checker. Not confirmed for the Meson build: that the no-recover flag reached every compile line.
- **Out-of-tree build.** Configured from a separate empty build directory, the tip builds and `track`, `bincue` and upstream's four BIN/CUE tests pass: the relative include of `cdio_private.h` in `test/driver/track.c` resolves there. `make dist` and `make distcheck` could not be run in our container (the ChangeLog rule needs a tool that is not installed); read instead: `lib/driver/Makefile.am` lists `cdio_private.h` under `noinst_HEADERS`, so it is distributed, and upstream's `mmc_timeout.c` and `mmc_blocksize.c` rely on the same include.

## What remains untested or unchanged, with the reason

4. **libcdio's Solaris, AIX, OS X and Windows drive back ends were read, not run.** The FreeBSD driver's code ran
   with supplied `ioctl()` answers, not with a drive.
5. **Defects found on the way and not fixed here,** each for a change of its own. gvfs: `track_free()` does not
   free the track structure (72 bytes per mount of a three-track disc, measured); `do_seek_on_read()` reports the
   requested offset instead of the new position. libcdio: `cddb_discid()` starts at track 1; `cd-info` loses its
   session and ISO 9660 lines on the tested images numbered above 1; the FreeBSD driver's loop and lookups compare
   with the count; the cdrdao parser's `START` addition can overflow; `cdio_lsn_to_lba()` adds 150 to a signed
   value without a check; the CD-TEXT decoder numbers the string after the disc's own as track 1 whatever the
   first track is (6.3). Found in this round, gvfs: a track's duration is not taken from the sectors it is read
   from (a reviewer's Enhanced CD image showed a 4 s last audio track as 156 s; not yet run by us); `do_mount()`
   may unref a NULL device and never releases its udev client (read, not run); `gvfsd-fuse` crashes when it is
   started before any gvfs daemon of the session (seen in the guest, also with the distribution's binary).
7. **libcdio, after the last revision of commit 2** (one include line and the build files; the library code and commit 1 are unchanged): the sanitizer grid, the 27 images and the test-only check of commit 1 were not repeated; the per-commit suites, the two other "fails without" checks, the sanitizer suites, the out-of-tree build and the other platforms were. **Not run on the new libcdio head:** the BSD guests on plain main, and the sanitizer grid and the 27 images on plain main and on commits 1 and 2 separately (only on the tip); Meson with clang and sanitizers; the project's macOS and MSVC jobs. **gvfs:** the real disc was not read again with the revised backend (it differs from the one that read it by the one condition of 3.8); the daemon on the virtual drive was built from Ubuntu's 1.54.4 with the backend file replaced, not from master; master with both commits was built, not run as a daemon.


## Text to post: the pull request, from its paragraph on commit 2 to the end

> **Commit 2.** The image drivers never report a track number outside 1 to 99, so the BIN/CUE check cannot tell
> whether the new refusal works. Commit 2 adds a small driver to `test/driver/track.c` for that. It includes
> `cdio_private.h` by its relative path, as `mmc_timeout.c` and `mmc_blocksize.c` do, and touches no build
> file. The commit can be dropped (the test case of commit 3 would go with it).
>
> **Commit 3** fixes a signed overflow in the function's final subtraction, which is undefined behaviour when a
> track's start is negative and the next start is large. The FreeBSD driver can supply such a pair (32-bit values
> from the drive's table of contents, through `cdio_lsn_to_lba()`): seen by running that driver's code with
> the `ioctl()` answers supplied by a test program, not with a drive. The library change does not depend on commits
> 1 and 2; its test case uses the driver of commit 2. On the builds I tested, the old expression happened to
> return the same value, so the test case fails without the change only where a UBSan report is fatal; I ran it
> locally with the flags of the clang-ubsan workflow.
>
> Tested on Linux: `make check` and `meson test` at each commit, and both suites in ASan+UBSan builds of the
> last one (no report).
> `bincue` and `track` also pass on FreeBSD 15.1 and NetBSD 11.1 in QEMU (autotools) and built with MinGW under
> Wine; that covers the image drivers and the test driver, not the drive back ends of those systems. Found through gvfs's audio-CD backend
> ([GNOME/gvfs!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369)), which takes track durations from
> this function for every track but the last. I have no physical disc numbered above 1; this is tested with
> BIN/CUE images and with drivers that report chosen numbers.
>
> Not changed here, seen while testing with those images: `cd-info` prints a different CDDB disc id for each
> numbering of the same audio (`cddb_discid()` in `src/cddb.c` starts at track 1); with a data track its session
> and ISO 9660 lines were missing when the first track was above 1; the FreeBSD driver's table-of-contents loop
> and its track lookups compare the track number with the track count, so with a real drive on FreeBSD such a
> disc still gets wrong sector counts after this change; and the cdrdao image driver's
> `START` handling (`cdrdao.c:1001`) adds two signed values, which overflows for a hand-made TOC file; and `cdio_lsn_to_lba()` (`sector.c`) adds 150 to
> a signed value without a check, which on the FreeBSD path comes before the subtraction of commit 3.

## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs` (mirrored on GitHub as `GNOME/gvfs`), master `e1ce3a75`;
  `daemon/gvfsbackendcdda.c`, `daemon/gvfsjob.c`.
- libcdio: `github.com/libcdio/libcdio-C`, main `de2cb63a`; `lib/driver/track.c`, `lib/driver/cd_types.c`,
  `lib/driver/FreeBSD/freebsd.c`, `lib/driver/image/cdrdao.c`, `lib/driver/image/bincue.c`,
  `test/driver/bincue.c`, `test/driver/track.c`, `src/cddb.c`, `src/cd-info.c`, `.github/workflows/`.
- libcdio-paranoia: `github.com/libcdio/libcdio-paranoia`, `lib/cdda_interface/toc.c`.
- CDemu: `github.com/cdemu/cdemu`.
