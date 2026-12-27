# gvfs !369 and libcdio: what changed since the review request of 2026-12-27 (an interim page)

Written 2026-12-27, 16:24 UTC, for reviewers who have read
`reviews/2026-12-27T1108Z-gvfs-369-and-libcdio-answer-to-maintainer-review-revised-selfcontained.md` as it stood at
commit `876a5df4` of this repository. This page holds only the differences against that version. Nothing has been
pushed, posted or opened upstream.

**It is interim only in form:** every run it names is finished (section 5); the full page with these changes
folded in follows. It will hold nothing that is not announced here, unless your answers change something.

## What we ask of you

Please look at the changes below as you see fit: is each one right, is anything in it wrong or missing, and does
any of it change your view of the whole. Short answers are welcome. If you disagree with a change, or with our
leaving something out, please say so. As before, treat every statement as a claim to check.

## 1. In short

| What | As reviewed | Now |
|---|---|---|
| libcdio base | main `de2cb63a` | main `df3f8427` (one upstream commit more, in the BIN/CUE driver and its session test); rebased without conflict, `git range-diff` shows our three commits unchanged by the rebase |
| gvfs base | master `e1ce3a75` | the same |
| gvfs commit 1 | `e1bc4dd2` | unchanged |
| gvfs commit 2 | `5d47176e` | **code changed** (section 2.1): file info and the listing now refuse a track whose sector range is broken, as open already did; message rewrapped and made exact |
| libcdio commit 1 | `51cdfa57` | code unchanged; message made exact on two points (section 3.2) |
| libcdio commit 2 | `6770b4ad` | one comment in the test file |
| libcdio commit 3 | `f08bbf2d` | library change unchanged; **its test driver tightened** (section 3.1) |
| The 13-track disc | read with the revision before the last code change | **read again with the final gvfs code** (section 4.1) |
| Texts to post | section 8 of the page | sentences changed as listed in section 6 |

Commit ids now: gvfs `e1bc4dd2`, `7f66aa1d`; libcdio `0acdd08f`, `1b280f68`, `38d28929`.

## 2. gvfs commit 2

### 2.1 The code change, in full

Why: with this commit a disc numbered above 1 is listed by its own track numbers. A reviewer showed, with the real
libraries on a BIN/CUE image whose tracks 5 and 6 have the same start, that a track whose sector range is broken
(first 750, last 749) was then **listed with a size of 114 bytes and "can read"**, and had file info, while open
refused it; master did not list such a track at all on that disc. On a simulated drive a range with the last
sector two before the first gave a size of 18446744073709549378. We had left "file info for a broken range" for a
later change as an old behaviour; on discs numbered above 1 it is this commit that makes it visible, so it belongs
here.

```
diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index 49cd69a9..b17d658f 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -899,7 +899,7 @@ do_close_read (GVfsBackend *backend,
   g_vfs_job_succeeded (G_VFS_JOB (job));
 }
 
-static void
+static gboolean
 set_info_for_track (GVfsBackendCdda *cdda_backend,
                     GFileInfo *info,
                     int track_num,
@@ -913,6 +913,10 @@ set_info_for_track (GVfsBackendCdda *cdda_backend,
   GVfsBackendCddaTrack *track;
   int first_track;
 
+  /* libcdio returns negative error codes on failure */
+  if (first < 0 || last < first)
+    return FALSE;
+
   content_size = (last - first + 1) * CDIO_CD_FRAMESIZE_RAW;
 
   header = create_header (cdda_backend, &header_size, content_size);
@@ -948,6 +952,7 @@ set_info_for_track (GVfsBackendCdda *cdda_backend,
   g_file_info_set_icon (info, icon);
   g_object_unref (icon);
 
+  return TRUE;
 }
 
 #define SET_INFO(attr, value) if (value) g_file_info_set_attribute_string (info, attr, value);
@@ -1023,7 +1028,13 @@ do_query_info (GVfsBackend *backend,
           return;
         }
 
-      set_info_for_track (cdda_backend, info, track_num, first_sector, last_sector);
+      if (!set_info_for_track (cdda_backend, info, track_num, first_sector, last_sector))
+        {
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_FAILED,
+                            /* Translators: libcdio is the name of the cd access library */
+                            _("Error from “libcdio” on drive %s"), cdda_backend->device_path);
+          return;
+        }
     }
   
 
@@ -1068,10 +1079,15 @@ do_enumerate (GVfsBackend *backend,
       g_file_info_set_display_name (info, name);
       g_free (name);
 
-      set_info_for_track (cdda_backend, info, n,
-                          cdio_cddap_track_firstsector (cdda_backend->drive, n),
-                          cdio_cddap_track_lastsector (cdda_backend->drive, n));
-      
+      /* a track whose sectors libcdio can't tell could not be opened */
+      if (!set_info_for_track (cdda_backend, info, n,
+                               cdio_cddap_track_firstsector (cdda_backend->drive, n),
+                               cdio_cddap_track_lastsector (cdda_backend->drive, n)))
+        {
+          g_object_unref (info);
+          continue;
+        }
+
       l = g_list_append (l, info);
     }
 
```

The error is the one the open path of the same commit already uses; no new translated string, no extra lookup.

### 2.2 The commit message

```
--- gvfs commit 2, message (as reviewed)
+++ gvfs commit 2, message (now)
@@ -5,7 +5,7 @@
 Track 257.wav returned track 1.
 
 do_open_for_read() passes whatever number sscanf() finds in the file
-name to libcdio without checking it. For a track that is not on the
+name to libcdio without checking it. For Track 99 on that
 disc, libcdio returns a negative error code where a sector number is
 expected, and the first read that needs disc data sends paranoia
 there. libcdio's track number is 8 bits wide, so 257 becomes 1.
@@ -15,18 +15,19 @@
 well.
 
 Parse the number with g_ascii_string_to_unsigned(), accepting digits
-only, 0 to 99. Leading zeros still work:
-Track 01.wav is track 1. query_info uses the same parser, so a name
-such as Track 1junk.wav, which it treated as track 1, is now refused
-there too.
+only, 0 to 99. Leading zeros still work: Track 01.wav is track 1.
+query_info uses the same parser, so a name such as Track 1junk.wav,
+which it treated as track 1, is now refused there too.
 
 Open only audio tracks between the disc's first and last track
 numbers; the first need not be 1. Check this in one helper shared
 with do_query_info(), which used the track count as its upper bound.
 Reject track access when libcdio cannot report the first or last
 track number, or they are outside 1 to 99 or in the wrong order. If
-libcdio still reports a bad sector range when a track is opened, fail
-with an error naming libcdio instead of reading.
+libcdio still reports a bad sector range for an ordinary track, fail
+its open and its file info with an error naming libcdio, and leave it
+out of the listing: until now such a track was listed with a size
+computed from the bad range.
 
 Keep direct reads of Track 0, which libcdio-paranoia uses for the
 initial pregap before the first track, when the disc has valid track
@@ -47,9 +48,9 @@
 the last track number in do_enumerate(), and look up the metadata of a
 track by its offset from the first track in set_info_for_track();
 indexed by the track number, a listed track of a disc numbered above 1
-got the title and duration of a later track. A disc numbered above 1 was not at hand, so listing and file info were
-checked against a simulated drive and, with the backend mounted, on a
-virtual drive.
+got the metadata entry of a later track. A disc numbered above 1
+was not at hand, so listing and file info were checked against a
+simulated drive and, with the backend mounted, on a virtual drive.
 
 On that 13-track disc, which has no initial pregap, Track 0, 14, 99,
 257 and 1junk fail at once with "No such file", and Track 1 to 13
```

## 3. libcdio

### 3.1 The test file (commits 2 and 3); the library code is unchanged

Why: in its "extreme" mode the small driver answered `INT32_MAX` for every track but the first, the lead-out
included, so a mistake that asked for the lead-out where the next track was meant would have passed. Now only the
first track and the one after it have a start. The comment no longer says "like the real drivers".

```
diff --git a/test/driver/track.c b/test/driver/track.c
index b9c23478..fa0ede3f 100644
--- a/test/driver/track.c
+++ b/test/driver/track.c
@@ -65,8 +65,8 @@ log_handler (cdio_log_level_t level, const char message[])
 }
 
 /* A driver that reports the first track and the number of tracks it is
-   told to, and whose tracks are 100 sectors long. Like the real drivers
-   it only answers for the tracks it reports and for the lead-out. */
+   told to. Its tracks are 100 sectors long, and it only answers for the
+   tracks it reports and for the lead-out. */
 static track_t fake_first, fake_num;
 static int fake_extreme;
 
@@ -86,10 +86,11 @@ static lba_t
 fake_get_track_lba(void *p_env, track_t i_track)
 {
   if (fake_extreme) {
-    /* the first track starts at sector -1, the next one at INT32_MAX */
-    if (CDIO_CDROM_LEADOUT_TRACK == i_track)
-      return INT32_MAX;
-    return i_track == fake_first ? -1 : INT32_MAX;
+    /* only the first track, at sector -1, and the one after it, at
+       INT32_MAX, have a start */
+    if (i_track == fake_first)
+      return -1;
+    return i_track == fake_first + 1 ? INT32_MAX : CDIO_INVALID_LBA;
   }
   if (CDIO_CDROM_LEADOUT_TRACK == i_track)
     return 100 * fake_num;
```

### 3.2 The message of commit 1

Why: the old check was `u_track < 1 || u_track > u_tracks`, so a track *below* the disc's first was passed on to
the driver, and so was any track when the count was the error value; both are refused now, which the message did
not say. And "only right for a disc whose first track is 1" was not exact: some tracks of such discs were right.

```
--- libcdio commit 1, message (as reviewed)
+++ libcdio commit 1, message (now)
@@ -1,9 +1,9 @@
 cdio_get_track_sec_count: use the disc's track numbers, not their count
 
 cdio_get_track_sec_count() compares the track number with the number of
-tracks, so it is only right for a disc whose first track is 1. The
-first track number need not be 1; a CUE sheet may start at any valid
-track number.
+tracks, which gives wrong sector counts when the first track of the
+disc is numbered above 1. A CUE sheet may start at any valid track
+number.
 
 For a BIN/CUE image of three tracks of 300, 150 and 450 sectors:
 
@@ -18,8 +18,9 @@
 the first.
 
 Compare the track number with the first and last track numbers of the
-disc, and take the last track, not the track numbered as the count, for
-the one that ends at the lead-out.
+disc, and use the lead-out for the actual last track. A track number
+below the first track is now refused without asking the driver, and so
+is any track when the first or last track number is not known.
 
 Keep refusing track 0, and explicitly refuse track numbers above 99
 even when the driver reports a larger range: several back ends take
```

## 4. New evidence

### 4.1 The 13-track disc, with the final gvfs code

Ubuntu's gvfs `1.54.4-0ubuntu1~24.04.5` with the merged read-ahead change and the two commits as they are now,
built in a container against the same library versions as the laptop's; as a control the binary of 2026-12-18 was
first rebuilt by the same recipe and came out bit-identical. On the laptop, the disc of 12-18 (its listing is
byte-identical to that day's):

- refused in about 18 ms each: Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk, +1, -2, two spaces before the
  number, and no number;
- file info refused for Track 0 and Track 14 ("The file does not exist or isn't an audio track") and for
  `Track 1junk.wav` ("No such file");
- all 13 tracks read through gio and through `cd-paranoia`: 13 of 13 identical, the same checksums as on 12-18;
  `Track 01.wav` equals `Track 1.wav`.

Summary: `contributions/X1-gvfs-cdda-readahead/revision-369-20261227-r16-on-master/real-drive-summary-20261227.txt`.

### 4.2 The change of 2.1

The backend compiled unchanged from each tree against the real libcdio (2.2.0, and main `de2cb63a`) and
libcdio-paranoia, the job functions replaced by stand-ins. On the reviewer's image, numbered 5 to 7:

| | master | as reviewed | now |
|---|---|---|---|
| listing | nothing | Tracks 5, 6, 7 | Tracks 6, 7 |
| file info, Track 5 | refused (not found) | size 114, can-read | refused, "Error from "libcdio"" |
| open, Track 5 | opens sectors 750 to 749 | refused | refused |

- The same sheet numbered 1 to 3: master and the reviewed revision list the broken track with size 114; now it is
  left out and its file info is refused. **This is a change for discs numbered from 1 as well.**
- Simulated drive, six set-ups with broken ranges (last before first by one and by two, first negative, last
  negative, the track after the last): the reviewed revision publishes a size for every such track, in most
  cases a negative one shown as a huge number, in one a header-only 114 bytes, in one a plausible-looking
  7,999,266 bytes for a track that open refuses; now none gets a size, and valid tracks are unchanged.
- Against the reviewed revision: 70 of 70 regression blocks, 12 of 12 Track 0 cases and 6 of 6 image blocks
  identical; the five malformed names still make no driver call; no leak report on the new paths (control: with
  the release in the new skip branch removed, the same run reports a leak).
- Builds on master with warnings as errors (glib 2.91.0): commit 1 alone and both.
- Not run for this change: the daemon on the virtual drive.

Raw outputs: `contributions/X1-gvfs-cdda-readahead/revision-369-20261227-r16-on-master/real-debian/` and `sim/`.

### 4.3 The CD-TEXT decoder: wider than the page said

The page said the first track's artist is lost on discs numbered above 1. Two reviewers showed more with their
own packs; we repeated it with libcdio's real decoder. The rule the runs support: every string that **ends** in
the pack in which the disc's own string ends is stored under track 1, 2, 3 ... instead of the disc's first track
onward; a string that only starts there and ends in a later pack is right. So short titles can be lost or moved
as well. Of 1,302 generated discs the decoder is right on all 434 numbered from 1 and wrong on 159 of 434 numbered
from 2 and 159 of 434 from 5. A one-statement fix decodes all of them right; it is for a pull request of its own.
Not checked: CDemu's encoder, the standard's wording, a pressed disc. (`docs/issues.md`, X19.)

### 4.4 A count corrected

Section 3.7 of the page quoted a reviewer's 161,799; it was wrong. Recounted by us over all combinations with a
count below 255: 4,851 where the computed last track is 255, and 156,849 where it exceeds 255 and wraps.

## 5. The libcdio runs on `df3f8427`

- **The rebased series before the change of 3.1** (identical library code): main and each of the three commits
  checked out exactly: `make check` exit 0 (driver tests 23: 15 pass, 8 skipped) and `meson test` 64 tests: 49 ok,
  1 expected failure, 14 skipped. The defect on main (300, 600, 0 and 0, 0, 0) and its correction by commit 1.
  Without each change: `bincue` fails with eight lines; `track` fails with eight lines; with the clang-ubsan flags
  `make check` exits 2 on the overflow at `track.c:442`, and 0 with the change. Both suites under ASan and UBSan
  on main and on the tip (gcc): no report, no failure. The sanitizer grid (4 x 13,824) and the 27 images: equal,
  case by case, to the earlier runs. Out-of-tree build: the six tests pass. FreeBSD 15.1, NetBSD 11.1, Wine: our
  tests pass (FreeBSD `mmc_read` and `mmc_write` fail for lack of a drive, as before).
- **With the change of 3.1:** commits 2 and 3 checked out exactly, both build systems: the same totals. Guard
  removed: `track` fails with eight lines. Commit-3 change reverted under the clang-ubsan flags: exit 2 with the
  same report; with it 0; gcc without a sanitizer passes both ways. Both suites under ASan and UBSan on the tip:
  no report. Out-of-tree, FreeBSD, NetBSD, Wine: `track` passes.
- **What the tightened driver adds, measured.** The library was made to use the lead-out for every track
  (`if (u_track == u_last_track)` replaced by `if (1)`). The ordinary cases of the test already catch that in both
  versions (104 failing lines). The extreme case on its own passes with the old driver and fails with the new one
  (one line, "has 0 sectors, not 2147483648"). So the tightening makes the extreme case able to catch such a
  mistake by itself; it does not make the test as a whole catch something it missed.
- **A reviewer's point about Meson, confirmed:** `-Db_sanitize` alone does not add `-fno-sanitize-recover`. In
  our Meson runs it came from explicit `c_args` (157 of 160 compile lines; the other three are C++ files) and
  `UBSAN_OPTIONS=halt_on_error=1` was set for the tests.
- **A reviewer's report that `make distcheck` fails on plain main for a data file missing from a list:** not
  supported by reading: `test/data/Makefile.am` does not list `cdda2.cue`, but the top-level `Makefile.am` has
  `EXTRA_DIST` with `$(wildcard test/data/*.cue)`. We did not run `distcheck`.
- **Not run:** the sanitizer grid and the 27 images after the change of 3.1 (it touches only the test driver);
  clang with Meson; `make dist` and `distcheck`; the daemon on the virtual drive with the change of 2.1.

## 6. The texts to post: sentences that change

Old as in section 8 of the page, new as intended.

**gvfs, the comment with the push (8.2)**

- The sentence about the 13-track disc stays; it is now true of the final code (4.1).
- "... and with gvfsd-cdda mounted on a CDemu virtual drive in a VM." becomes
  "... and with gvfsd-cdda (Ubuntu's 1.54.4 with these commits) mounted on a CDemu virtual drive in a VM."

**gvfs, the update of the merge-request description (8.3)**

- "it lists 2 and 3, each with the title, artist and duration of the track after it" becomes
  "it lists 2 and 3, each with the metadata entry of the track after it".
- The sentence on interim durations and on the artist becomes:
  "Until libcdio has it, such a disc shows some wrong durations with this change too (on the test discs: 8 s for a
  2 s track with libcdio 2.3.0 or later; 0 s for tracks 5 and 6 of a disc numbered 5 to 7). File sizes are right:
  they come from the sectors that are read. Titles and artists are looked up by the right track; on such discs
  short CD-TEXT strings can still be missing or belong to a neighbouring track, because libcdio's CD-TEXT decoder
  numbers some of them from 1 (on both test discs the first track's artist was missing; a separate bug, not
  changed here)."
- New line: "A track whose sector range libcdio reports as broken is refused by open and by `query_info` with an
  error naming libcdio, and is not listed; until now it was listed with a size computed from the bad range."

**libcdio, the pull request (8.4)**

- "One refusal is new: a track number above 99 is now always refused; until now the track-number check refused it
  only when it was also above the track count." becomes
  "New refusals: a track below the disc's first track (it was passed on to the driver), any track when the first
  or last track number is not known, and a requested track number above 99, also when a driver reports a larger
  range."
- The last paragraph ("Not changed here, seen while testing with those images: ...") becomes:

  > Not changed here:
  >
  > - With BIN/CUE images of the same audio numbered differently, `cd-info` printed different CDDB disc ids:
  >   `cddb_discid()` in `src/cddb.c` starts at track 1 and does not check whether its MSF lookups succeed. With a
  >   data track, the session and ISO 9660 lines were missing when the first track was above 1.
  > - The FreeBSD driver's table-of-contents loop and its track lookups compare the track number with the track
  >   count, so with a real drive on FreeBSD such a disc still gets wrong sector counts after this change. The
  >   Solaris driver stores the last track number as the track count (read, not run).
  > - Two unchecked additions on signed values: the cdrdao image driver's `START` handling (`cdrdao.c:1001`),
  >   which overflows for a hand-made TOC file, and `cdio_lsn_to_lba()` (`sector.c`), which on the FreeBSD path
  >   comes before the subtraction of commit 3.
  > - `cdtext_data_init()` numbers the strings that end in the same pack as the disc's own string from 1, so on a
  >   disc numbered above 1 short titles or performers at its start can be missing or land on a neighbouring
  >   track.

## 7. Raised in the round and not taken, with the reason

- Deriving a track's duration from its sectors in gvfs (it would also correct an Enhanced CD): a change of its
  own after this one (`docs/issues.md`, X16).
- A single helper for the block that open and file info share; a comment on the basename truncation; moving the
  test notes out of the gvfs commit message; a shorter pull-request text: matters of taste, left as they are.
- An extra test case from `INT32_MIN` to `INT32_MAX`; a sector-count assertion on the existing one-track disc
  numbered 99: the existing cases cross the same boundaries.
- For track 99 of a driver that reports a track 100, the function still asks the driver for the start of track
  100: true, and the texts now say "refuses a requested track above 99", which is what the code does.
