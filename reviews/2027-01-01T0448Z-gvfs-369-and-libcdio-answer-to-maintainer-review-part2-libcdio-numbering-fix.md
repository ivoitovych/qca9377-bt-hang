# libcdio: cdio_get_track_sec_count() on discs whose first track is not 1 (part 2 of 3)

Written 2027-01-01. This page can be read alone. It is one of three parts of one review request; the
whole, with all five commits, exists as a single page too. Nothing here has been pushed, posted or
opened upstream. Section and item numbers are those of the whole page, so some are skipped here, and a
reference to a section that is not on this page points into one of the other parts.

**This part holds:** the first of three libcdio commits (the fix and its BIN/CUE test), the decisions behind it, the tests, and the opening of the pull-request text.

**The other parts:** part 1, the gvfs commits through which the bug was found; part 3, the two further libcdio commits (a test with a small driver, and an arithmetic change at the end of the same function) and the rest of the pull-request text.

## What we ask of you

Please review this as you see fit. We would like your view of each piece shown here: the code and each text to be
posted. Corrections of any kind are welcome, and so is anything else you notice, whether or not it fits a heading
here. If you disagree with a choice of ours, please say so. Treat every statement on this page as a claim to
check; where you checked one yourself, say against which source. If something should be tested that was not, say
what.

A note on reading the patches: they are the patch files as `git format-patch` wrote them, without their first
lines (sender) and their last (git version). In a diff, an unchanged empty line is a line holding one space; if
your copy of this page lost such a space at the end of a block, `git apply` will call the patch corrupt.

## 1. Background

- **gvfs** is GNOME's virtual file system. Its `cdda` backend presents an audio CD as a folder of files named
  `Track 1.wav`, `Track 2.wav`, …, using the libraries libcdio and libcdio-paranoia.
- **The defect** (gvfs work item 894, ours): `do_open_for_read()` passed whatever number it found in the file name
  to the library unchecked. On a 13-track disc, opening `Track 99.wav` kept the drive busy for more than five
  minutes, and `Track 257.wav` returned track 1 (the library's track number is 8 bits wide).
- **The merge request** (!369, "cdda: Refuse to open invalid and non-audio tracks"). Its last pushed state is one
  commit of 2026-12-03.
- **"Track 0"** is libcdio-paranoia's name for the audio before the first track (the initial pregap, where some
  discs hide a track). gvfs opens `Track 0.wav` when asked by name and never lists it.
- **The first track of a disc need not be numbered 1.**
- **The maintainer's second review (2026-12-10)** asked for four things:
  1. `has_pregap()` should take the two sector values as arguments instead of looking them up again;
  2. "Not sure it is worth supporting the pregap, but ok, it is hidden on cds, so it can be hidden here as well,
     however, in that case I would also add support for `query_info` to make it a bit more usable.";
  3. "Can you please report the `cdio_get_track_sec_count` bug upstream?" (a libcdio function gvfs takes track
     durations from; we had told him it miscounts on a disc numbered above 1);
  4. "It would be also nice to make the leak fixes as separate commit."
- We missed his notification for eight days. The answer below is: two gvfs commits, three libcdio commits for a pull
  request, four replies, a push comment and a pull-request text.

## The decisions in this commit, and the evidence for each

**3.2 libcdio: the defect.** `cdio_get_track_sec_count()` compared the track number with the number of tracks.
For a BIN/CUE image of three tracks of 300, 150 and 450 sectors, numbered from 1, 2 or 5:

| tracks | main `dac414ae` | with commit 1 |
|---|---|---|
| 1 to 3 | 300, 150, 450 | 300, 150, 450 |
| 2 to 4 | 300, **600**, **0** | 300, 150, 450 |
| 5 to 7 | **0, 0, 0** | 300, 150, 450 |

Releases 2.1.1 and 2.2.0 have the simple form of the error (300, 150, 0 for tracks 2 to 4); commit `a790e8c2`
(pull request #34, 2025-09-04) rewrote the function and added the 600. gvfs takes track durations from this
function for every track but the last. A search of libcdio's issues and pull requests found changes for numbering
above 1 in individual drivers (#85, #115, #122, #129, #132) and none for this defect.

**3.3 libcdio: which guard.** The fix compares with the disc's first and last track numbers. The old comparison
with the count had, as a side effect, refused every track number above the count, so a plain fix would answer for
numbers the old code refused. A driver that reports whatever numbers it is told stood in for back ends we cannot
run: 9 first tracks x 6 counts x 256 track numbers = 13,824 cases, under AddressSanitizer and UBSan, with a
driver that checks its index and one that does not. Without a guard the fix answered for 598 out-of-domain requests the old code
refused (track 0 with a first track of 0: 4; track numbers of 100 and above: 594). A guard on the whole range
(refuse when first or last is outside 1 to 99) removed them but refused 503 in-range track requests on discs whose reported range was partly outside 1 to 99. A guard on the
track asked for (refuse a track number outside 1 to 99) removed them and refused no valid track. That one is in
commit 1. So: track 0 is refused as before; a number above 99 is now always refused, where before it was refused
only when it was also above the count. Two more refusals are new, seen by reading the old check
(`u_track < 1 || u_track > u_tracks`): a track below the disc's first, which went on to the driver when it was
within the count, is now refused before the driver is asked for its start; and so is any track when the first
or last track number is not known. What the guard does not do: for track 99 of a driver that reports a track
100, the function still asks the driver for the start of track 100, as the end of track 99. That is a choice:
the tracks within 1 to 99 of such a range stay usable. The two alternatives are to refuse only that one
request, or to refuse every track of a disc whose reported range leaves 1 to 99 (the whole-range guard above,
at the price of the 503 requests). No valid disc is affected either way. The pull-request text names the
choice as the maintainers' to reverse, and the test of commit 2 states it in a comment. With the unchecked driver the old code indexed outside the table in 2,127
cases (the memory checker saw 1,372 of them; the other 755 landed in other live memory); with the fix: none.
Those index uses are inside the stand-in driver, which passes the track number on unchecked as it is told to:
they show what the library hands down to a driver, not a fault found in a shipped back end.

**3.6 libcdio: one effect outside the function.** `cdio_guess_cd_type()` bounds its reads with this function.
On images with a real ISO 9660 data track: numbered from 1, no change; for audio-audio-data numbered 2 to 4 and 5
to 7, and data-audio-audio numbered 5 to 7, the old code does not recognise the file system (the length is 0) and
the fix does. `cd-info`'s output does not change for these images: its own loop compares the track number with the
count and stops before it asks.

**3.7 libcdio: what the fix deliberately leaves.** A separate count, over every first track, track count and track number from 0 to 255 (16,777,216 combinations)
through the real function: with the fix, 4,851 combinations with a track number in 1 to
99 and a count below 255 are refused because the last track computes to 255, the library's error value; in none of them are first, last
and track all within 1 to 99. A further 156,849 are refused because first + count - 1 exceeds 255 and wraps. (Both figures are for a first
track of 1 or more, a count of 1 to 254, and a track asked for within 1 to 99 and within first to
first + count - 1; counted by running the function over all combinations.) None of those is a disc either. The FreeBSD driver's own table-of-contents loop and track lookups also compare the
track number with the count, so a real drive on FreeBSD still gets wrong counts for a disc numbered above 1 after
this change; that is said in the pull-request text.

## The commit, in full (libcdio commit 1 of 3, on main `dac414ae`)

### 5.1 libcdio commit 1 of 3

```
Date: Fri, 18 Dec 2026 10:52:33 +0100
Subject: [PATCH 1/3] track: use the disc's track numbers in
 cdio_get_track_sec_count()

cdio_get_track_sec_count() compares the track number with the number of
tracks, which gives wrong sector counts when the first track of the
disc is numbered above 1. A CUE sheet may start at any valid track
number.

For a BIN/CUE image of three tracks of 300, 150 and 450 sectors:

  tracks 1 to 3: 300, 150, 450 sectors (correct)
  tracks 2 to 4: 300, 600, 0 sectors
  tracks 5 to 7: 0, 0, 0 sectors

A track number above the number of tracks is refused. The track whose
number equals the number of tracks is taken for the last one and gets
everything up to the lead-out (track 3 above). That second error came
with a790e8c2 and is in 2.3.0 and 2.4.0; 2.1.1 and 2.2.0 only have
the first.

Compare the track number with the first and last track numbers of the
disc, and use the lead-out for the actual last track. A track number
below the first track is now refused without asking the driver for its
start, and so is any track when the first or last track number is not
known.

Keep refusing track 0, and explicitly refuse track numbers above 99
even when the driver reports a larger range: several back ends take
the first and last track numbers from the drive without checking them.

Say in the doc comments, in track.c and in the public header, that the
first track need not be 1; the header said "usually 1".

test/driver/bincue.c checks the sector count of every track of sheets
that start at track 1, 2, 5 and 97, and that the track numbers next to
them have none.

Two drive back ends have errors of their own with such discs, which
this does not fix. The FreeBSD driver compares track numbers with the
track count in its table-of-contents loop and its lookups. The Solaris
driver takes the last track number for the track count and reads its
table at another index than it fills it; by that arithmetic the last
track of a disc numbered above 1 changes there from 0 to another wrong
count.

Found through gvfs's audio-CD backend, which takes track durations
from this function for every track but the last.
---
 include/cdio++/track.hpp |  2 +-
 include/cdio/track.h     |  6 ++---
 lib/driver/track.c       | 14 +++++++----
 test/driver/bincue.c     | 54 +++++++++++++++++++++++++++++++++++++++-
 4 files changed, 66 insertions(+), 10 deletions(-)

diff --git a/include/cdio++/track.hpp b/include/cdio++/track.hpp
index e33f0fae..6d977b3e 100644
--- a/include/cdio++/track.hpp
+++ b/include/cdio++/track.hpp
@@ -123,7 +123,7 @@ track_flag_t getPreemphasis()
 }
 
 /**
-  Get the number of sectors between this track an the next.  This
+  Get the number of sectors between this track and the next.  This
   includes any pregap sectors before the start of the next track.
 
   @return the number of sectors or 0 if there is an error.
diff --git a/include/cdio/track.h b/include/cdio/track.h
index 18d19c5f..7084cab8 100644
--- a/include/cdio/track.h
+++ b/include/cdio/track.h
@@ -239,10 +239,10 @@ extern "C" {
                                           track_t i_track);
 
   /**
-    Get the number of sectors between this track an the next.  This
+    Get the number of sectors between this track and the next.  This
     includes any pregap sectors before the start of the next track.
-    Track numbers usually start at something
-    greater than 0, usually 1.
+    i_track is a track number of the disc, from its first to its last
+    track. The first need not be 1.
 
     @return the number of sectors or 0 if there is an error.
   */
diff --git a/lib/driver/track.c b/lib/driver/track.c
index bb9c56fd..df66dbdf 100644
--- a/lib/driver/track.c
+++ b/lib/driver/track.c
@@ -403,18 +403,22 @@ cdio_get_track_preemphasis(const CdIo *p_cdio, track_t u_track)
 }
 
 /**
-  Return the number of sectors between this track an the next.  This
+  Return the number of sectors between this track and the next.  This
   includes any pregap sectors before the start of the next track.
-  Tracks start at 1.
+  u_track is a track number of the disc, from its first to its last
+  track. The first need not be 1.
   0 is returned if there is an error.
 */
 unsigned int
 cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
 {
-  const track_t u_tracks = cdio_get_num_tracks(p_cdio);
+  const track_t u_first_track = cdio_get_first_track_num(p_cdio);
+  const track_t u_last_track = cdio_get_last_track_num(p_cdio);
   lba_t start_lba, next_lba;
 
-  if (u_track < 1 || u_track > u_tracks)
+  if (u_first_track == CDIO_INVALID_TRACK || u_last_track == CDIO_INVALID_TRACK
+      || u_track < CDIO_CD_MIN_TRACK_NO || u_track > CDIO_CD_MAX_TRACKS
+      || u_track < u_first_track || u_track > u_last_track)
     return 0;
 
   start_lba = cdio_get_track_lba(p_cdio, u_track);
@@ -422,7 +426,7 @@ cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
     return 0;
 
   /* For the last track, use the leadout track to calculate sector count */
-  if (u_track == u_tracks) {
+  if (u_track == u_last_track) {
     next_lba = cdio_get_track_lba(p_cdio, CDIO_CDROM_LEADOUT_TRACK);
   } else {
     next_lba = cdio_get_track_lba(p_cdio, u_track + 1);
diff --git a/test/driver/bincue.c b/test/driver/bincue.c
index a6535597..866356e9 100644
--- a/test/driver/bincue.c
+++ b/test/driver/bincue.c
@@ -429,6 +429,58 @@ check_track_sequence(void)
   return ret;
 }
 
+/* The sector count of a track is the same whatever the number of the
+   first track is. A track numbered above the number of tracks used to
+   get 0, and the track numbered as the number of tracks was taken for
+   the last one */
+static int
+check_track_sec_count(void)
+{
+  static const track_t first[] = { 1, 2, 5, 97 };
+  static const unsigned int want[] = { 1, 1, 2 };
+  unsigned int i, j;
+  int ret = 0;
+
+  for (i = 0; i < sizeof(first) / sizeof(first[0]); i++) {
+    char body[200];
+    CdIo_t *p_cdio;
+
+    snprintf(body, sizeof(body),
+             "  TRACK %02u AUDIO\n    INDEX 01 00:00:00\n"
+             "  TRACK %02u AUDIO\n    INDEX 01 00:00:01\n"
+             "  TRACK %02u AUDIO\n    INDEX 01 00:00:02\n",
+             (unsigned int) first[i], (unsigned int) first[i] + 1,
+             (unsigned int) first[i] + 2);
+    p_cdio = open_bin_cue(body);
+    if (!p_cdio) {
+      printf("Can't open a cue sheet whose tracks are %u to %u\n",
+             (unsigned int) first[i], (unsigned int) first[i] + 2);
+      remove_bin_cue(NULL);
+      ret = 1;
+      continue;
+    }
+    for (j = 0; j < 3; j++) {
+      unsigned int n = cdio_get_track_sec_count(p_cdio, first[i] + j);
+
+      if (n != want[j]) {
+        printf("Incorrect: track %u of tracks %u to %u has %u sectors, "
+               "not %u.\n", (unsigned int) first[i] + j,
+               (unsigned int) first[i], (unsigned int) first[i] + 2, n,
+               want[j]);
+        ret = 1;
+      }
+    }
+    if (0 != cdio_get_track_sec_count(p_cdio, first[i] + 3)
+        || 0 != cdio_get_track_sec_count(p_cdio, first[i] - 1)) {
+      printf("Incorrect: a track outside %u to %u has sectors.\n",
+             (unsigned int) first[i], (unsigned int) first[i] + 2);
+      ret = 1;
+    }
+    remove_bin_cue(p_cdio);
+  }
+  return ret;
+}
+
 /* A keyword given twice replaces the first value. The first value
    used to be leaked, which only a memory checker sees */
 static int
@@ -531,7 +583,7 @@ main(int argc, const char *argv[])
   if (check_read_past_end())
     ret = 1;
   if (check_track_range() || check_track_sequence()
-      || check_repeated_keywords())
+      || check_track_sec_count() || check_repeated_keywords())
     ret = 1;
   if (check_mode2_seek("mode2-2048.cue", "MODE2/2048")
       || check_mode2_seek("mode2-2324.cue", "MODE2/2324"))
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
  | commit 2 `4630cf7d` | the same | the same |
  | commit 3 `45431a53` | the same | the same |

  `bincue`, upstream's five other BIN/CUE tests and `track` pass in every row. Each tree was checked out exactly (tree id compared, no modified file); the commit messages of 1 and 3 were reworded after this run, which changes their ids and not their trees.

- **What fails without each change.** With only the test part of commit 1 on main, `bincue` fails with eight lines (track 3 of tracks 2 to 4 has 3 sectors, not 1; track 4 has 0, not 2; tracks 5, 6, 7 of 5 to 7 have 0; tracks 97, 98, 99 of 97 to 99 have 0). The other checks change the library on the tip and run the `track` test of commits 2 and 3:

  | Change made to the library | `track` with the small driver as it is | with a driver that refuses tracks outside its range itself |
  |---|---|---|
  | none | passes | passes |
  | the 1 to 99 check removed | fails, 8 lines | fails, 8 lines |
  | the comparison with the disc's first and last track removed | fails, 389 lines | **passes** |
  | only the comparison with the first track removed | fails, 196 lines | **passes** |
  | only the comparison with the last track removed | fails, 193 lines | **passes** |
  | the lead-out taken as the end of every track | fails, 105 lines (`bincue` fails too) | fails, 105 lines |
  | the lead-out never used | fails, 2 lines | fails, 2 lines |

  The right-hand column is why the small driver has a start for every track number: an earlier form of it, like the image drivers, refused such tracks itself and so hid the removal of the function's own comparison. With the one-line change of commit 3 reverted and the flags of the project's `clang-ubsan` workflow (clang, `-fsanitize=undefined -fno-sanitize-recover=undefined`, `halt_on_error=1`; the workflow file is unchanged at this head), `make check` exits 2 and `track` fails with `track.c:442: runtime error: signed integer overflow: 2147483647 - -1`; with the change, exit 0. With gcc and no sanitizer the test passes either way. The extreme case of commit 3, run alone against the "lead-out for every track" library, fails too (one line, "has 0 sectors, not 2147483648"), because in that mode the driver gives a start only to the first track and the one after it.
- **The sanitizer grid** of 3.3. Run again on the tip, 13,824 cases in each of four variants (driver that checks its index or does not; ordinary or extreme start values), AddressSanitizer and UBSan: no answer outside the disc's tracks, no memory report, no overflow report; every return value equal, case by case, to the runs on the earlier bases.
- **Hand-made images.** 27 hand-made disc images with unusual numbering: the outputs on the tip are byte-identical to those on the earlier bases, with no sanitizer output; upstream's changes to the image drivers read none of them differently. (Plain main differs from the tip on two of them, sheets whose tracks are numbered 98 to 99 and 99 alone: that difference is commit 1.)
- **Other platforms.** On the tip: FreeBSD 15.1 (clang 19) and NetBSD 11.1 (gcc 12) in QEMU, autotools: `bincue` and `track` pass, with upstream's other BIN/CUE tests (on FreeBSD `mmc_read` and `mmc_write` fail for lack of a drive, as on every earlier base without our commits; not run again on plain main at this head). MinGW cross build under Wine: `track.exe` and `bincue.exe` exit 0. Linux: as in the table.
- **Both full suites under sanitizers.** On plain main and on the tip of the series: autotools `make check` built with gcc with `-fsanitize=address,undefined -fno-sanitize-recover=undefined` (leak detection on, reports fatal), and `meson test` with `-Db_sanitize=address,undefined` plus the no-recover flag given explicitly in `c_args` (it is on 164 of 168 compile lines; the other four are C++ files; `-Db_sanitize` alone does not add it) and `UBSAN_OPTIONS=halt_on_error=1`: no sanitizer report and no failing test in any run; totals as in the table. On an earlier base the autotools suite was also run with clang, with the same result. Control programs with a leak, a heap overflow and a signed overflow were reported in the same container, so the silence is not a blind checker.
- **Out-of-tree build.** Configured from a separate empty build directory, the tip builds and `track`, `bincue` and upstream's BIN/CUE tests pass: the relative include of `cdio_private.h` in `test/driver/track.c` resolves there. `make distcheck`, run in the source tree on the tip, passes, with `track` and `bincue` passing inside its build, once two lines of the generated Makefile's ChangeLog rule are replaced (the rule needs `git2cl`, which was not installed; without that, `distcheck` stops at the ChangeLog before it reaches anything of ours). `lib/driver/Makefile.am` lists `cdio_private.h` under `noinst_HEADERS`, and upstream's `mmc_timeout.c` and `mmc_blocksize.c` rely on the same include.
- **The Solaris driver's arithmetic.** No Solaris system was at hand. A small program copies how `read_toc_solaris()` fills its table (entry `number - first`) and how the driver reads it (`number - 1`), takes the last track number for the track count as the driver does, and links the real `track.c`. For three tracks of 300, 150 and 450 sectors: numbered 1 to 3, 300, 150, 450 on main and on the tip; numbered 2 to 4, 150, 0, 0 on main and 150, 0, 1050 on the tip; numbered 5 to 7, 0, 0, 0 on main and 0, 0, 1050 on the tip. So on that driver the counts are wrong either way for a disc numbered above 1, and commit 1 changes the last track's from 0 to another wrong value. The ioctls are replaced by a supplied table; the result holds for the index arithmetic, not for a drive.
- **What our texts say about other upstream code, read again at this head:** `cd-info`'s loop over data tracks (`src/cd-info.c`, `i <= i_tracks`); `cddb_discid()` (`src/cddb.c`, from track 1, lookups unchecked); the `START` addition in `cdrdao.c`; `cdio_lsn_to_lba()` in `sector.c`; the FreeBSD driver's loop and lookups; the Solaris driver's count and indices; `cdtext_data_init()`; `_cdio_read_block()` in `cd_types.c`; and a newer caller, `example/flac-decoder.c`, which prints this function's result for every track from the first to the last. All as described.
- **Compiler warnings:** gcc and clang with `-Wextra` give none for the code these commits add to `test/driver/track.c`.

## Text to post: the pull request, its opening and the paragraph on this commit

The pull request is for three commits; its paragraphs on commits 2 and 3, on what was tested and on what is
not changed are in part 3.


> `cdio_get_track_sec_count()` compares the track number with the number of tracks instead of the disc's track
> numbers, which gives wrong results when the numbering starts above 1. For a BIN/CUE image of three tracks of
> 300, 150 and 450 sectors:
>
> | tracks | main | with this change |
> |---|---|---|
> | 1 to 3 | 300, 150, 450 | 300, 150, 450 |
> | 2 to 4 | 300, 600, 0 | 300, 150, 450 |
> | 5 to 7 | 0, 0, 0 | 300, 150, 450 |
>
> The 600 came with a790e8c2 (#34), which takes the track numbered as the count for the last track; 2.1.1 and
> 2.2.0 return 300, 150, 0 there; 2.3.0 and 2.4.0 have the 600. I found no earlier report of this.
>
> **Commit 1** compares with the disc's first and last track numbers and uses the lead-out for the actual last
> track. Track 0 is refused as before. New in the initial check: a track number below the disc's first track is refused before the driver is
> asked for its start (until now it went on to the driver when it was within the track count); the function
> returns 0 when the first or last track number is not known; and a requested track number above 99 is always
> refused, also when a driver reports a larger range. The tracks within 1 to 99 of such a range are still
> answered (for track 99 the driver is then asked for the start of track 100). If you would rather refuse
> every track of a disc whose reported range leaves 1 to 99, that is a small change to this check and to the
> test of commit 2; I chose the one that keeps more tracks usable. Several back ends take track numbers from the
> drive without validating their range. `test/driver/bincue.c` gets a check for sheets starting at track 1, 2, 5
> and 97; it fails without the fix and passes with it. The doc comments in `track.c` and `track.h` now say that
> the first track need not be 1.
>
> One effect outside the function: `cdio_guess_cd_type()` bounds its reads with it (in `_cdio_read_block()`), so
> for a data track of a disc numbered above 1 it now recognises an ISO 9660 file system in the layouts where the
> count had been 0 (tested with images). Results for valid discs numbered from 1 are unchanged. `cd-info`'s output did not change for these images:
> its own loop over the data tracks compares the track number with the track count and stops before it asks (see
> the end).
>
## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs` (mirrored on GitHub as `GNOME/gvfs`), master `7e915c7b`;
  `daemon/gvfsbackendcdda.c`, `daemon/gvfsjob.c`.
- libcdio: `github.com/libcdio/libcdio-C`, main `dac414ae`; `lib/driver/track.c`, `lib/driver/cd_types.c`,
  `lib/driver/FreeBSD/freebsd.c`, `lib/driver/image/cdrdao.c`, `lib/driver/image/bincue.c`,
  `test/driver/bincue.c`, `test/driver/track.c`, `src/cddb.c`, `src/cd-info.c`, `.github/workflows/`.
- libcdio-paranoia: `github.com/libcdio/libcdio-paranoia`, `lib/cdda_interface/toc.c`.
- CDemu: `github.com/cdemu/cdemu`.
