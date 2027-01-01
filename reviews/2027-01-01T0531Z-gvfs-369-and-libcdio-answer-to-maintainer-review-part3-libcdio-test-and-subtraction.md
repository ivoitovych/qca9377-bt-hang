# libcdio: a test for the new refusal, and an unsigned subtraction (part 3 of 3)

Written 2027-01-01. This page can be read alone. It is one of three parts of one review request; the
whole, with all five commits, exists as a single page too. Nothing here has been pushed, posted or
opened upstream. Section and item numbers are those of the whole page, so some are skipped here, and a
reference to a section that is not on this page points into one of the other parts.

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
`cdio_private.h` by its relative path, as upstream's `mmc_timeout.c` and `mmc_blocksize.c` do. It is a separate
commit so that the fix can be taken without it. The small driver has a start for every track number, also for
those it does not report, so that only the library's own checks can give a track 0 sectors: with the
function's comparison against the disc's first and last track removed (the 1 to 99 check kept) the test fails
with 389 lines; with a driver that refuses such tracks itself, as the image drivers do, that removal passed
every test.

**3.5 libcdio: the signed subtraction.** The function ends with `next_lba - start_lba` on a signed 32-bit type.
For most back ends the starts come from minute, second and frame fields and are bounded. The FreeBSD driver takes
each start as a 32-bit value from the drive (`freebsd.c`, through `ntohl()` and `cdio_lsn_to_lba()`, which adds
150); its real code, run in a FreeBSD 15.1 guest with the `ioctl()` answers supplied by the test program, reports
`signed integer overflow: 2147483647 - -1 cannot be represented in type 'lba_t'`. Not shown: that a physical drive
hands such a table through. (A hand-made cdrdao TOC file also ends in our subtraction with such values, but only
after a signed overflow in the cdrdao parser itself, the `START` handling (`start_lba += lba`) of `cdrdao.c`; that parser is not changed here.) Commit 3
subtracts as unsigned; by then the function has returned 0 unless the next start is above the track's own, so the
difference fits. The old expression has undefined behaviour in that case; on the builds tested it happened to
return the same value, so the added test case fails only where a UBSan report is fatal.

## The commits, in full (libcdio commits 2 and 3 of 3, on main `dac414ae` with commit 1)

### 5.2 libcdio commit 2 of 3

```
Date: Fri, 1 Jan 2027 06:15:00 +0100
Subject: [PATCH 2/3] test: check cdio_get_track_sec_count() with out-of-range
 track numbers

The BIN/CUE parser accepts only track numbers from 1 to 99, and the
driver answers only for the disc's tracks and the lead-out, so the
BIN/CUE test still passes when cdio_get_track_sec_count() loses its own
checks on u_track, against CDIO_CD_MIN_TRACK_NO and CDIO_CD_MAX_TRACKS
and against the first and last track of the disc.

Add a small driver to test/driver/track.c that reports the first track
and the number of tracks it is told to, and that has a start for every
track number, also for those it does not report. Check every track
number from 0 to 255 on discs that start at track 1, 0, 2 and 97 (one
of them ending at track 99, one beyond it), and on one that starts at
250. Tracks 1 to 99 of the driver's range have
their length, any other track has 0, also when the range that the
driver reports goes beyond 1 to 99.

These checks need no image driver, so they run before the part of the
test that is skipped without one. The driver is set up as in
mmc_timeout.c and mmc_blocksize.c, with cdio_private.h included by its
relative path.
---
 test/driver/track.c | 83 +++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 83 insertions(+)

diff --git a/test/driver/track.c b/test/driver/track.c
index 7a2cf791..202fa369 100644
--- a/test/driver/track.c
+++ b/test/driver/track.c
@@ -43,6 +43,7 @@ gcc -g3 -Wall -DHAVE_CONFIG_H -I../.. -I../../include track.c ../../lib/driver/.
 #include <cdio/cdio.h>
 #include <cdio/cd_types.h>
 #include <cdio/logging.h>
+#include "../../lib/driver/cdio_private.h"
 
 #ifndef DATA_DIR
 #define DATA_DIR "../data"
@@ -60,15 +61,97 @@ log_handler (cdio_log_level_t level, const char message[])
   }
 }
 
+/* A driver that reports the first track and the number of tracks it is
+   told to. Every track number answers, 100 sectors apart, also those
+   that the driver does not report, and the lead-out follows the last
+   track that it reports. */
+static track_t fake_first, fake_num;
+
+static track_t
+fake_get_first_track_num(void *p_env)
+{
+  (void) p_env;
+  return fake_first;
+}
+
+static track_t
+fake_get_num_tracks(void *p_env)
+{
+  (void) p_env;
+  return fake_num;
+}
+
+static lba_t
+fake_get_track_lba(void *p_env, track_t i_track)
+{
+  (void) p_env;
+  if (CDIO_CDROM_LEADOUT_TRACK == i_track)
+    return 100 * fake_num;
+  /* Every track number has a start, so only the library's own checks
+     give a track that is not on the disc 0 sectors. The numbers above
+     the last track start 50 sectors after the lead-out, so that one of
+     them used in place of the lead-out is noticed */
+  if (i_track >= fake_first + fake_num)
+    return 100 * (i_track - fake_first) + 50;
+  return 100 * (i_track - fake_first);
+}
+
+/* A CD has tracks 1 to 99, so the sector count of any other track number
+   is 0 even if a driver reports it; the tracks that the driver reports
+   within 1 to 99 have their length, wherever the numbering starts, also
+   when the range that the driver reports goes beyond 1 to 99. A track
+   that the driver does not report has 0 */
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
+  ret |= check_sec_count(97, 3);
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
Subject: [PATCH 3/3] track: subtract as unsigned in cdio_get_track_sec_count()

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
 test/driver/track.c | 47 ++++++++++++++++++++++++++++++++++++++++++---
 2 files changed, 47 insertions(+), 4 deletions(-)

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
index 202fa369..4b2a1929 100644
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
@@ -62,10 +65,11 @@ log_handler (cdio_log_level_t level, const char message[])
 }
 
 /* A driver that reports the first track and the number of tracks it is
-   told to. Every track number answers, 100 sectors apart, also those
-   that the driver does not report, and the lead-out follows the last
-   track that it reports. */
+   told to. Unless fake_extreme is set, every track number answers, 100
+   sectors apart, also those that the driver does not report, and the
+   lead-out follows the last track that it reports. */
 static track_t fake_first, fake_num;
+static int fake_extreme;
 
 static track_t
 fake_get_first_track_num(void *p_env)
@@ -85,6 +89,13 @@ static lba_t
 fake_get_track_lba(void *p_env, track_t i_track)
 {
   (void) p_env;
+  if (fake_extreme) {
+    /* only the first track, at sector -1, and the one after it, at
+       INT32_MAX, have a start */
+    if (i_track == fake_first)
+      return -1;
+    return i_track == fake_first + 1 ? INT32_MAX : CDIO_INVALID_LBA;
+  }
   if (CDIO_CDROM_LEADOUT_TRACK == i_track)
     return 100 * fake_num;
   /* Every track number has a start, so only the library's own checks
@@ -130,6 +141,35 @@ check_sec_count(track_t i_first, track_t i_num)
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
@@ -149,6 +189,7 @@ main(int argc, const char *argv[])
   ret |= check_sec_count(97, 3);
   ret |= check_sec_count(97, 4);
   ret |= check_sec_count(250, 5);
+  ret |= check_extreme();
   if (ret)
     return 5;
 
```

## Tests

### 6.2 libcdio, on main `dac414ae`

- **The BIN/CUE test under the new parser.** libcdio's BIN/CUE driver changed much while this work was in review: a stricter parser (an INDEX must not move backwards within its FILE; one PREGAP and POSTGAP a track, in their places; every track needs an INDEX 01), several FILEs per sheet, WAVE files and other decoders, and sessions read from `REM SESSION` lines. Our test's sheets (first track 1, 2, 5 and 97 on a 4-sector image, INDEX at 00:00:00, 00:00:01 and 00:00:02) are still accepted and still give 1, 1 and 2 sectors: observed by the test passing on all three commits; the reasons were read in the new `bincue.c` (our sheets have no REM lines, so the session code is not taken). Of upstream's new BIN/CUE tests, `bincue_files`, `bincue_gaps`, `bincue_wave` and `bincue_decoder` never call `cdio_get_track_sec_count()`; `bincue_sessions` calls it for track 1 only, on sheets that start at track 1. None of them exercises the function on a disc whose first track is above 1.
- **Each of the three commits checked out and tested exactly** (Ubuntu 26.04 container; configured as the
  project's `autogen.sh` does):

| Tree | autotools `make check` | Meson `meson test` (70 tests) |
  |---|---|---|
  | main `dac414ae` | exit 0; driver tests 28: 20 pass, 8 skipped, 0 fail | 55 ok, 1 expected failure, 14 skipped |
  | commit 1 `730ec230` | the same | the same |
  | commit 2 `ce0553d5` | the same | the same |
  | commit 3 `69746248` | the same | the same |

  `bincue`, upstream's five other BIN/CUE tests and `track` pass in every row. Each tree was checked out exactly (tree id compared, no modified file). The ids are those of the commits as they are in section 5; commit 1 was run with an earlier wording of its message and the same tree.

- **What fails without each change.** With only the test part of commit 1 on main, `bincue` fails with eight lines (track 3 of tracks 2 to 4 has 3 sectors, not 1; track 4 has 0, not 2; tracks 5, 6, 7 of 5 to 7 have 0; tracks 97, 98, 99 of 97 to 99 have 0). The other checks change the library on the tip and run the `track` test of commits 2 and 3:

  | Change made to the library | `track` as it is | without the disc numbered 97 to 99 | with a driver that refuses tracks outside its range itself |
  |---|---|---|---|
  | none | passes | passes | passes |
  | the 1 to 99 check removed | fails, 8 lines | 8 | 8 |
  | the comparison with the disc's first and last track removed | fails, 485 lines | 389 | **passes** |
  | only the comparison with the first track removed | fails, 292 lines | 196 | **passes** |
  | only the comparison with the last track removed | fails, 193 lines | 193 | **passes** |
  | the lead-out taken as the end of every track | fails, 107 lines (`bincue` fails too) | 105 | 105 |
  | the lead-out never used | fails, 3 lines | 2 | 2 |
  | the lead-out used only when the disc's first track is 0 or 1 | fails, 1 line | **passes** | not run |
  | the lead-out not used for track 99 | fails, 1 line | **passes** | not run |

  The right-hand column is why the small driver has a start for every track number: an earlier form of it refused such tracks itself, as the BIN/CUE driver does, and so hid the removal of the function's own comparison. The middle column is why one of its discs is numbered 97 to 99: without it no disc numbered above 1 had a last track within 1 to 99, and the last two mistakes passed, `bincue` included (the BIN/CUE driver answers a lookup of the number after the last track with the lead-out's position). With the one-line change of commit 3 reverted and the flags of the project's `clang-ubsan` workflow (clang, `-fsanitize=undefined -fno-sanitize-recover=undefined`, `halt_on_error=1`; the workflow file is unchanged at this head), `make check` exits 2 and `track` fails with `track.c:442: runtime error: signed integer overflow: 2147483647 - -1`; with the change, exit 0. With gcc and no sanitizer the test passes either way. The extreme case of commit 3, run alone against the "lead-out for every track" library, fails too (one line, "has 0 sectors, not 2147483648"), because in that mode the driver gives a start only to the first track and the one after it.
- **The sanitizer grid** of 3.3. Run again on the tip, 13,824 cases in each of four variants (driver that checks its index or does not; ordinary or extreme start values), AddressSanitizer and UBSan: no answer outside the disc's tracks, no memory report, no overflow report; every return value equal, case by case, to the runs on the earlier bases.
- **Hand-made images.** 27 hand-made disc images with unusual numbering: the outputs on the tip are byte-identical to those on the earlier bases, with no sanitizer output; upstream's changes to the image drivers read none of them differently. (Plain main differs from the tip on two of them, sheets whose tracks are numbered 98 to 99 and 99 alone: that difference is commit 1.)
- **Other platforms.** On the tip: FreeBSD 15.1 (clang 19) and NetBSD 11.1 (gcc 12) in QEMU, autotools: `bincue` and `track` pass, with upstream's other BIN/CUE tests (on FreeBSD `mmc_read` and `mmc_write` fail for lack of a drive, as on every earlier base without our commits; not run again on plain main at this head). MinGW cross build under Wine: `track.exe` and `bincue.exe` exit 0. Linux: as in the table.
- **Both full suites under sanitizers.** On plain main and on the tip of the series: autotools `make check` built with gcc with `-fsanitize=address,undefined -fno-sanitize-recover=undefined` (leak detection on, reports fatal), and `meson test` with `-Db_sanitize=address,undefined` plus the no-recover flag given explicitly in `c_args` (it is on 164 of 168 compile lines; the other four are C++ files; `-Db_sanitize` alone does not add it) and `UBSAN_OPTIONS=halt_on_error=1`: no sanitizer report and no failing test in any run; totals as in the table. On an earlier base the autotools suite was also run with clang, with the same result. Control programs with a leak, a heap overflow and a signed overflow were reported in the same container, so the silence is not a blind checker.
- **Out-of-tree build.** Configured from a separate empty build directory, the tip builds and `track`, `bincue` and upstream's BIN/CUE tests pass: the relative include of `cdio_private.h` in `test/driver/track.c` resolves there. `make distcheck`, run in the source tree on the tip, passes, with `track` and `bincue` passing inside its build, once two lines of the generated Makefile's ChangeLog rule are replaced (the rule needs `git2cl`, which was not installed; without that, `distcheck` stops at the ChangeLog before it reaches anything of ours). `lib/driver/Makefile.am` lists `cdio_private.h` under `noinst_HEADERS`, and upstream's `mmc_timeout.c` and `mmc_blocksize.c` rely on the same include.
- **The Solaris driver's arithmetic.** No Solaris system was at hand. A small program copies how `read_toc_solaris()` fills its table (entry `number - first`) and how the driver reads it (`number - 1`), takes the last track number for the track count as the driver does, and links the real `track.c`. For three tracks of 300, 150 and 450 sectors: numbered 1 to 3, 300, 150, 450 on main and on the tip; numbered 2 to 4, 150, 0, 0 on main and 150, 0, 1050 on the tip; numbered 5 to 7, 0, 0, 0 on main and 0, 0, 1050 on the tip. So on that driver the counts are wrong either way for a disc numbered above 1, and commit 1 changes the last track's from 0 to another wrong value. The ioctls are replaced by a supplied table; the result holds for the index arithmetic, not for a drive.
- **What our texts say about other upstream code, read again at this head:** `cd-info`'s loop over data tracks (`src/cd-info.c`, `i <= i_tracks`); `cddb_discid()` (`src/cddb.c`, from track 1, lookups unchecked); the `START` addition in `cdrdao.c`; `cdio_lsn_to_lba()` in `sector.c`; the FreeBSD driver's loop and lookups; the Solaris driver's count and indices; `cdtext_data_init()`; `_cdio_read_block()` in `cd_types.c`; and a newer caller, `example/flac-decoder.c`, which prints this function's result for every track from the first to the last. All as described.
- **Compiler warnings:** gcc and clang with `-Wextra` give none for the code these commits add to `test/driver/track.c`.

## What remains untested or unchanged, with the reason

4. **libcdio's Solaris, AIX, OS X and Windows drive back ends were read, not run.** The FreeBSD driver's code ran
   with supplied `ioctl()` answers, not with a drive.
5. **Defects found on the way and not fixed here,** each for a change of its own. gvfs: `track_free()` does not
   free the track structure (72 bytes per mount of a three-track disc, measured); `do_seek_on_read()` reports the
   requested offset instead of the new position. libcdio: `cddb_discid()` starts at track 1; `cd-info` loses its
   session and ISO 9660 lines on the tested images numbered above 1; the FreeBSD driver's loop and lookups compare
   with the count; the cdrdao parser's `START` addition can overflow; `cdio_lsn_to_lba()` adds 150 to a signed
   value without a check; the CD-TEXT decoder numbers the strings that end in the pack in which the
   disc's own string ends from 1, whatever the first track is (6.3); the Solaris driver takes the last track number for the track count and reads its table at another index than it fills it (read; its index arithmetic run in a harness, 6.2). gvfs also: a track's duration is not taken from the sectors it is read
   from (a reviewer's Enhanced CD image showed a 4 s last audio track as 156 s; not yet run by us); `do_mount()`
   may unref a NULL device and never releases its udev client (read, not run); `gvfsd-fuse` crashes when it is
   started before any gvfs daemon of the session (seen in the guest, also with the distribution's binary); the
   name parser looks at the last path component only, so `/x/y/Track 7.wav` is track 7 (as on master). GLib:
   `g_ascii_string_to_unsigned()` accepts a leading vertical tab, against its documentation (3.8).
7. **Not run on this libcdio head:** the BSD guests on plain main (only with our commits); clang with Meson; the project's macOS and MSVC jobs. **gvfs:** the daemon on the virtual drive is Ubuntu's 1.54.4 with the backend file replaced, not master; master with both commits was built, not run as a daemon; the leak checker was not run on the daemon again after the digit check (the harness was). **Older libcdio-paranoia:** gvfs's build accepts libcdio-paranoia from 0.78.2 on. Everything mounted here used 10.2+2.0.1 (the harness also 2.0.2). With a BIN/CUE image numbered 2 to 4, release 10.2+0.90 opens the disc and reports wrong sector ranges (0 to 449, 300 to 449, 450 to 449), releases 0.93+1 to 0.94+2 fail to open it, and 2.0.0 is the first tested release that is right. On those old releases the files of a disc numbered above 1 would be wrong or absent with or without these commits; nothing here changes that. Only the library's sector ranges were run with them, not the gvfs backend.


## Text to post: the pull request, from its paragraph on commit 2 to the end

> **Commit 2.** The BIN/CUE check still passes when the function's own track-number checks are taken out: the
> parser accepts only track numbers from 1 to 99, and the driver answers only for the disc's tracks and the
> lead-out. Commit 2 adds a small driver to `test/driver/track.c` that has a start for every track number: with
> it the test fails when the 1 to 99 check or the comparison with the disc's first and last track is taken out. It includes
> `cdio_private.h` by its relative path, as `mmc_timeout.c` and `mmc_blocksize.c` do, and touches no build
> file. The commit can be dropped (the test case of commit 3 would go with it).
>
> **Commit 3** fixes a signed overflow in the function's final subtraction, which is undefined behaviour when a
> track's start is negative and the next start is large. The FreeBSD driver can supply such a pair (32-bit values
> from the drive's table of contents, through `cdio_lsn_to_lba()`): seen by running that driver's code with
> the `ioctl()` answers supplied by a test program, not with a drive. The library change does not depend on commits
> 1 and 2; its test case uses the driver of commit 2. On the builds I tested, the old expression happened to
> return the same value, so the test case fails without the change only where a UBSan report is fatal; I ran it
> locally with the flags of the clang-ubsan workflow. A negative start could also simply be refused, but
> that would change results that are well defined today (a track from -1 to 99 has 100 sectors); this commit
> only makes the subtraction defined for larger differences.
>
> Tested on Linux: `make check` and `meson test` at each commit, and both suites in ASan+UBSan builds of the
> last one (no report).
> `bincue` and `track` also pass on FreeBSD 15.1 and NetBSD 11.1 in QEMU (autotools) and built with MinGW under
> Wine; that covers the image drivers and the test driver, not the drive back ends of those systems. Found through gvfs's audio-CD backend
> ([GNOME/gvfs!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369)), which takes track durations from
> this function for every track but the last. I have no physical disc numbered above 1; this is tested with
> BIN/CUE images and with drivers that report chosen numbers.
>
> Not changed here:
>
> - With BIN/CUE images of the same audio numbered differently, `cd-info` printed different CDDB disc ids:
>   `cddb_discid()` in `src/cddb.c` starts at track 1 and does not check whether its MSF lookups succeed. With a
>   data track, the session and ISO 9660 lines were missing when the first track was above 1.
> - The Linux driver keeps its table by position, so this fix is enough there (tested on a virtual drive). Two
>   other drive back ends keep giving wrong sector counts for a disc numbered above 1. The FreeBSD driver's
>   table-of-contents loop and its track lookups compare the track number with the track count. The Solaris
>   driver stores the last track number as the track count and reads its table at `i_track - 1` where it fills
>   it at `i - first`; by that arithmetic (run in a harness, not on Solaris) three tracks of 300, 150 and 450
>   sectors numbered 2 to 4 give 150, 0, 0 on main and 150, 0, 1050 with this change, and numbered 5 to 7 give
>   0, 0, 0 and 0, 0, 1050: the last track changes from 0 to another wrong value.
> - Two unchecked additions on signed values: the cdrdao image driver's `START` handling
>   (`start_lba += lba` in `cdrdao.c`), which overflows for a hand-made TOC file, and `cdio_lsn_to_lba()`
>   (`sector.c`), which on the FreeBSD path comes before the subtraction of commit 3.
> - With the CD-TEXT packs I tested, `cdtext_data_init()` numbered the strings that end in the same pack as the
>   disc's own string from 1, so on a disc numbered above 1 short titles or performers at its start were missing
>   or landed on another track.

## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs` (mirrored on GitHub as `GNOME/gvfs`), master `7e915c7b`;
  `daemon/gvfsbackendcdda.c`, `daemon/gvfsjob.c`.
- libcdio: `github.com/libcdio/libcdio-C`, main `dac414ae`; `lib/driver/track.c`, `lib/driver/cd_types.c`,
  `lib/driver/FreeBSD/freebsd.c`, `lib/driver/image/cdrdao.c`, `lib/driver/image/bincue.c`,
  `test/driver/bincue.c`, `test/driver/track.c`, `src/cddb.c`, `src/cd-info.c`, `.github/workflows/`.
- libcdio-paranoia: `github.com/libcdio/libcdio-paranoia`, `lib/cdda_interface/toc.c`.
- CDemu: `github.com/cdemu/cdemu`.
