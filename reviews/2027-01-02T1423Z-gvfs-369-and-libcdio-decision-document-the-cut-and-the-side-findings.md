# gvfs !369 and the libcdio fix: what to send, in what pieces, and what to do with the side findings

**A decision document for outside reviewers, 2027-01-02 14:23 UTC.** It stands on its own: every fact a
decision needs is on this page, with how it was obtained and what it does not show. Nothing described here has
been sent upstream. The full patches of the two main contributions are on a companion page, also
self-contained, which some readers have seen:
<https://github.com/ivoitovych/qca9377-bt-hang/blob/2f6d778d/reviews/2027-01-01T0531Z-gvfs-369-and-libcdio-answer-to-maintainer-review-selfcontained.md>.
The two pieces of code a decision turns on are reproduced below.

## Corrections of 2027-01-02, after the first answers

Eight readers answered within hours. Each point below was checked against the code before it was changed here;
the places are marked in the text.

- 4.2 said the “libcdio” error string was on master. It is not; the second commit introduces it.
- 4.5 put both libcdio tests in the second commit. The image-file test is in the first.
- 4.4 said each track gets its own metadata without the limit that L1 leaves a field missing.
- The reason given for the `Track 0` rule was stated as a fact about discs; it is a conservative rule.
- G1 gave the signed and the unsigned conversion one contract; only the unsigned one refuses a sign.
- V1 was called small; upstream history of that code says otherwise.
- D4 said every side finding reproduces from image files; only the ones proposed for fixing do.
- 4.2 said no report of a broken range on a real disc was known; a reader cites three (not yet read by us).
- D1 c: the listed-but-refused track appears on discs numbered from 1 too, and already in the reviewed revision.
- G1, as a reader reports and the mechanism implies (not run by us): after a leading vertical tab any further
  whitespace passes as well; and `"\v-1"` is accepted only when the caller's maximum allows the result.
- 4.1 said the reviewed revision shared a helper for a track's sector range; the helper is for the disc's range
  of track numbers.
- 4.7 was incomplete and in one row wrong, as a reader showed from our own earlier work: a patch for V1
  (durations) has existed since 2026-12-03, and four findings of that time were missing from the table (rows V6,
  P2, P3 and the corrected V1 row below). V5 may already be fixed on master, and P1 did not reproduce for him.
- D1 has a fourth option (d), proposed by a reader; the table of 4.2 has a note on which rows a disc can reach.
- **Closed, 2027-01-02 14:46 UTC:** a reader removed the check for an unavailable track count from the fixed
  libcdio function and every test still passed. Confirmed by us: 0 failing lines, and a request for track 1 then
  returned 100 sectors. A case was added to the second commit's test: a driver that reports no track count, or no
  first track number, must get 0 for every track number from 0 to 255 and must not be asked for any start. With
  it, removing that check fails 100 lines; the eight counts of 4.5 are unchanged; each commit prefix passes both
  suites and the sanitizer run is clean. One thing learned on the way: the companion check for an unavailable
  *first* track number cannot be caught by any test, because the other comparisons already return 0 in that
  case; it is kept for plain reading.
- **Run, 2027-01-02 14:52 UTC: option d of D1, and which ranges a disc can reach.** In the harness (Debian, with
  address sanitizer, no report):
  - *The empty track with option d:* on both same-start images it is listed with 114 bytes, file info agrees,
    and open succeeds; reading returns the 114-byte header (data length 0), then end of file with no error; the
    drive is never read; the output is byte for byte what master returns for that track. Of the 70 regression
    blocks 69 are identical to the other trees; the one that differs is an empty track in a simulated table,
    which option d opens. The 12 `Track 0` cases and 6 image cases are identical. No leak in nine cases.
  - *The other eight ranges of 4.2 with option d:* unchanged from the tree without the piece: listed with those
    sizes, open refuses.
  - *Reachability:* 400,000 constructed tables of contents were put through libcdio-paranoia's real identify
    and open (release 10.2+2.0.2 and its git head, same counts); 175,052 were accepted. Of the 1,883,709
    in-range tracks after open: start below 0: none; end more than one sector before the start: none; empty
    (end one sector before start): 925,922; normal: 957,787. With 20,000 random cue sheets: the image driver
    passed on 10,551 reversed tracks, and after the library's repair there were none.
  - *By reading libcdio-paranoia* (`lib/cdda_interface/toc.c`): for a track inside the disc's range the two
    sector functions return no error code after a successful open, as long as the driver's first track and
    track count stay what they were at open.
  - *So:* through this library only the empty track reaches gvfs. This agrees with the reader's result. Not
    shown: what a real drive or the Linux driver returns; what happens if the disc is changed after open; the
    daemon and a real disc on the option-d tree; the proportions are the generator's, not real discs'.

## State after the second round of answers (2027-01-02 15:10 UTC)

Eight readers answered the corrected page. What their answers and our runs establish:

- **Every reader says: send the two main contributions; do not wait for the side findings.**
- **D1.** Through libcdio-paranoia only the empty track reaches gvfs (our run above; two readers derive it from
  the library's code: the table repair runs over the tracks and the lead-out, a start of 0 after the first
  track refuses the disc, and a track's last sector is the next start minus one). Option d then restores what
  master does for that track. One reader objects that option d would accept ranges such as −401..−402: it does
  not, the test `first_sector < 0` stays in front. One reader adds an explicit `last_sector < 0` to it, which
  also refuses 0..−1; that is the form now being tested as a two-commit branch (66 lines added, 31 removed
  against the reviewed revision). Two readers propose a fifth option, **e**: open and show the empty track, and
  additionally hide any other broken range in listing and file info (options b and d combined, as a third
  commit). One reader prefers c: leave the piece out and change nothing in open.
- **D2.** Unchanged split between one request with three commits and the subtraction later. All agree the
  request text must not offer the second commit as removable, since the third commit's test uses its driver.
- **New facts from readers, not yet repeated by us:** the table-repair code is the same in every
  libcdio-paranoia release from 0.90 to 2.0.2; a 2001 cdparanoia log shows a real disc on which that repair left
  two tracks of length 0; with track 100 refused by the driver, the reverted gvfs change gives track 99 of a
  99-track disc 0 s, while master and the V1 patch give 4 s; the V1 patch changes a last track's duration by one
  second where master drops the frame fields before subtracting (374 sectors: master 5 s, V1 4 s); the P2 patch
  leaves a layout of one audio track before a data track as it was.
- **Corrected in this version:** three clock times on this page were written ahead of the clock (the
  corrections were made between 14:34 and 14:52 UTC); the counts and summaries that the completed table of 4.7
  had made stale; the wording of V6 and of the durations sentence in 4.4.

## 1. What is asked of you

The work has grown: one answer to a maintainer's review, one library fix, and seventeen defects found on the
way. The author has to decide what to send, in what pieces and in what order, and does not feel the facts are
weighed well enough yet. Please:

- check the facts below wherever you can (read the code, run it, compute);
- weigh the options of section 5, or propose one that is not there;
- say what is missing for a sound decision, and where this page is wrong or one-sided.

Section 6 holds the drafter's own view, kept apart so that it can be ignored or attacked. Agreement is not the
aim; a wrong fact found is worth more than a vote.

## 2. The situation in one page

- **gvfs merge request !369** changes the audio-CD backend (`daemon/gvfsbackendcdda.c`). Its revision of
  2026-12-03 was reviewed by the maintainer on 2026-12-10. He asked four things:
  1. `has_pregap()` should take the two sector numbers instead of looking them up again;
  2. file info (`query_info`) should work for `Track 0` (the audio before the first track), which that revision
     could open but not describe;
  3. the bug in libcdio's `cdio_get_track_sec_count()` should be reported to libcdio;
  4. the leak fixes should be a commit of their own.
  The review has not been answered yet (23 days).
- **libcdio** has the bug of request 3: `cdio_get_track_sec_count()` compares a track *number* with the *count*
  of tracks, so it is wrong for any disc whose first track is not numbered 1. A fix with a test exists (4.5).
- **On the way**, defects were found in libcdio's tools and drivers, in GLib and in gvfs itself (section 4.7).
  The texts prepared so far mention several of them as "not changed here".

## 3. What exists today

| Piece | Form | State |
|---|---|---|
| gvfs, two commits on master `7e915c7b` (unchanged today) | 1: leak fixes. 2: everything else | tested (4.3, 4.4) |
| gvfs, three commits, same final tree | 1: leak fixes. 2: as above without the broken-range check. 3: the broken-range check | each commit built and tested (4.2) |
| libcdio, three commits | 1: the fix. 2: its test. 3: an unsigned subtraction with its test case | tested on main `dac414ae` and, after main moved on 2027-01-01 to `e073f224` (one commit in the Linux driver, with a new test), rebased without conflict and re-run there on 2027-01-02: both suites pass for each commit, the sanitizer runs are clean on the tip, the table of 4.5 is unchanged (updated 14:34 UTC) |
| Side findings | reproduction for eight of them on unmodified upstream code; a patch or candidate fix for four (L1, V1, P2, P3), at different stages of readiness; none for the others | 4.7 |

## 4. The facts

### 4.1 What the maintainer has already seen

The revision he reviewed already contained: the strict parser of track names; one helper for the disc's
range of track numbers, shared by open and file info; listing by the disc's own track numbers; the metadata index counted from
the disc's first track; open failing with an error when the sector range is bad; the leak fixes; `Track 0`
openable.

New since his review, measured against that revision (`daemon/gvfsbackendcdda.c`):

| Change | Why | Asked by him? |
|---|---|---|
| `has_pregap()` takes the sectors | request 1 | yes |
| file info for `Track 0` | request 2 | yes |
| leak fixes in their own commit | request 4 | yes |
| `Track 0` only when the first track is audio | a conservative rule: a sector range before the first track does not show what the sectors hold; on the tested image with a data first track they were data | no; follows from request 2 |
| one more condition in the name parser (the character after "Track " must be a digit) | GLib's strict conversion lets a vertical tab, and then a sign, through (4.7, G1): `Track \v1.wav` opened track 1 | no; a defect in the reviewed parser |
| a track with a broken sector range is not listed and has no file info | open refuses it already; listing and file info did not | no |

Size against the reviewed revision: 80 lines added, 31 removed with everything; 62 added, 29 removed without the
last row.

### 4.2 The piece the cut is about

The last row of the table is the only change that is both new and independent of his four requests. As a commit
of its own it is this (22 lines added, 6 removed):

```diff
-static void
+static gboolean
 set_info_for_track (GVfsBackendCdda *cdda_backend,
                     GFileInfo *info,
                     int track_num,
@@
   GVfsBackendCddaTrack *track;
   int first_track;
 
+  /* libcdio returns negative error codes on failure */
+  if (first < 0 || last < first)
+    return FALSE;
+
   content_size = (last - first + 1) * CDIO_CD_FRAMESIZE_RAW;
@@
   g_object_unref (icon);
 
+  return TRUE;
 }
@@ do_query_info
-      set_info_for_track (cdda_backend, info, track_num, first_sector, last_sector);
+      if (!set_info_for_track (cdda_backend, info, track_num, first_sector, last_sector))
+        {
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_FAILED,
+                            /* Translators: libcdio is the name of the cd access library */
+                            _("Error from “libcdio” on drive %s"), cdda_backend->device_path);
+          return;
+        }
@@ do_enumerate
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
```

Master has only the string naming “paranoia”. The string naming “libcdio” is introduced by the second commit, in the open path; this commit reuses it for file info and adds no further translatable string. (Corrected 2027-01-02: this sentence first said the string was on master.)

**What the tree does without this piece** (the middle commit of the three-commit form; run on 2027-01-01 with
the backend's functions compiled unchanged against real libcdio and libcdio-paranoia, on Debian and Fedora):

An image whose tracks 5 and 6 have the same start, numbered 5 to 7 (track 5 has the range 750..749):

| Track | Listed (size) | File info | Open |
|---|---|---|---|
| 5 | yes, 114 bytes (a WAV header and no audio), readable | ok, 114 | refused |
| 6 | yes, 1,411,314 | ok | ok |
| 7 | yes, 1,058,514 | ok | ok |

With the piece: track 5 is not listed, file info fails, open refuses; tracks 6 and 7 as above. The image
numbered 1 to 3 behaves the same with track 1.

A simulated drive that returns error codes or reversed ranges: every track that open refuses is still listed as
readable, with these sizes:

| Range returned | Size published (as an unsigned 64-bit number) |
|---|---|
| 0..−402 | 18446744073708608578 |
| −401..2999 | 7,999,266 |
| 0..−403 | 18446744073708606226 |
| −402..2999 | 8,001,618 |
| 1500..1499 | 114 |
| 1500..1498 | 18446744073709549378 |
| 1500..−401 | 18446744073705082930 |
| −400..4499 | 11,524,914 |
| 3000..−401 | 18446744073701554930 |

**A reader's result on reachability (not yet repeated by us):** libcdio-paranoia repairs the table of contents
before gvfs sees it, making track starts non-negative and non-decreasing. Feeding it random and hostile tables,
he found among 30,648 in-range tracks none negative and none reversed by more than one sector, and 8,218 of zero
length. If that holds, only the row 1500..1499 can come from a disc through that library; the other eight show
what the backend does with answers it may never get.

With the piece none of the nine is listed. (Five of the nine are negative sizes; the table shows them as the
file-size attribute holds them. 114 is the WAV header of this build; its length depends on the library's
version string, and another build gave 112.)

**What master does** in the same cases: on the image numbered 5 to 7 it lists nothing at all (it lists from 1
to the count, and 1 to 3 are not tracks of that disc); on the image numbered 1 to 3 it lists track 1 with a
header-only size and opening it returns the header and no error.

**Limits.** The image case is real libraries on an image file, not a pressed disc. The simulated drive shows
what the backend does with such answers, not that a drive gives them. We have not read a report of such a disc ourselves. A reader points to three: a copy-protected disc shown by
a ripping program with a track of negative length, a 2001 cdparanoia log on a protected disc with negative and
non-increasing offsets in its table of contents, and a 2004 post about a disc whose track numbers begin at 27.
We have not yet read them; and none shows whether libcdio-paranoia hands such a range on to gvfs or repairs it
first. The middle commit was not run as a daemon or on the real drive; the final tree was (4.4).

### 4.3 Checks of the gvfs code (final tree; the middle commit where stated)

| Check | Result |
|---|---|
| 70 output blocks over disc layouts, 12 `Track 0` cases, 6 image cases, against the previous state | identical where no change is intended; the same for the middle commit |
| 1,173 candidate names through the parser | none accepted that is not digits only (before the extra condition: 22) |
| calls into the drive for malformed names | 0 (the reviewed revision: 3) |
| leak check, nine failure and success paths, with a deliberate leak as control | no report; master reports leaks in 7 of the 9 |
| build with warnings as errors on master, Fedora, GLib 2.91: commit 1; 1+2; 1+2+3 | all build, no warning |

Not run: a leak check on Fedora; gvfs master itself as a daemon.

### 4.4 The backend as a running daemon

- **A real disc** (13 audio tracks, numbered from 1, nothing before track 1) in a real drive, with Ubuntu's
  gvfs 1.54.4 plus the already merged read-ahead change plus these commits: all 13 tracks identical in audio data
  to direct reads with `cd-paranoia`; 15 wrong names refused in 13 to 16 ms. Before the extra parser condition,
  `Track \v1.wav` returned all 54,503,010 bytes of track 1; after it, "No such file". This disc says nothing
  about discs numbered above 1, audio before track 1, data tracks, or broken ranges.
- **A virtual drive** (CDemu in a virtual machine, changed locally in two places because it renumbers tracks
  from 1): discs numbered 1 to 3, 2 to 4, 5 to 7, with and without audio before the first track, with a data
  track first or in the middle, with CD-TEXT, and with two tracks at one start. gvfs takes each track's name, length and metadata entry by the disc's own numbering; on the discs numbered
  above 1 the first track's performer is still missing, which is the decoder defect L1 of 4.7, not gvfs; a data
  track is refused (master hangs reading it); the broken track is omitted.
  On the discs numbered above 1, this backend's durations are right only with the fixed libcdio (or with the
  separate patch of V1); on the disc numbered from 1 they are right with either. Whether a pressed disc presents CD-TEXT the way the virtual
  drive does is not known.

### 4.5 The libcdio fix

The whole change to the library (`lib/driver/track.c`; the first commit is everything but the last hunk, the
third commit is the last hunk):

```diff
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
@@
   /* For the last track, use the leadout track to calculate sector count */
-  if (u_track == u_tracks) {
+  if (u_track == u_last_track) {
     next_lba = cdio_get_track_lba(p_cdio, CDIO_CDROM_LEADOUT_TRACK);
@@
   if (next_lba <= start_lba)
     return 0;
 
-  return (unsigned int)(next_lba - start_lba);
+  /* next_lba > start_lba here, so the difference is below 2^32; subtract
+     as unsigned so that it is well defined also when it exceeds INT_MAX. */
+  return (unsigned int) next_lba - (unsigned int) start_lba;
 }
```

Plus comment corrections in two headers. How the tests are divided: the first commit carries a regression test
with image files (54 lines in `test/driver/bincue.c`); the second adds a small test driver to
`test/driver/track.c` (83 lines), which alone can show that the function itself refuses out-of-range tracks,
because the image drivers refuse them too; the third adds its extreme case to that file (47 lines added, 3
removed). (Corrected 2027-01-02: this paragraph first put both tests in the second commit.)

**The defect, in numbers.** Three tracks of 300, 150 and 450 sectors. Numbered 1 to 3 the function returns 300,
150, 450. Numbered 2 to 4 it returns 300, 600, 0 on releases 2.3.0 and 2.4.0 (300, 150, 0 on 2.1.1 and 2.2.0);
numbered 5 to 7 it returns 0, 0, 0. With the fix: 300, 150, 450 in all three.

**How the test was judged:** by putting deliberate mistakes into the fixed function and counting failing lines
of the test (on `dac414ae`, and the same numbers on `e073f224`):

| Mistake | Failing lines |
|---|---|
| the 1..99 check removed | 8 |
| both range comparisons removed | 485 |
| only the lower comparison removed | 292 |
| only the upper comparison removed | 193 |
| lead-out used for every track | 107 (one of them from the third commit's case) |
| lead-out never used | 3 |
| lead-out used only when the first track is 1 or lower | 1 |
| lead-out not used for track 99 | 1 |

The third commit reverted, built with clang's undefined-behaviour check: `track.c:442:34: signed integer
overflow: 2147483647 - -1`; with the commit: clean. Without a sanitizer the result is the same either way.

**Other checks:** each commit prefix (1; 1+2; 1+2+3) passes `make check` and `meson test`; both suites under address and
undefined-behaviour sanitizers are clean on main and on the tip; 4 × 13,824 generated cases and 27 hand-made
images give the intended values; builds and the two tests pass on FreeBSD 15.1, NetBSD 11.1 and under Wine.

**A choice inside the fix** that is the maintainers' to reverse: when a driver reports track numbers beyond
1..99, requests for tracks inside 1..99 are still answered. The alternatives are to refuse the whole disc, or
only the request that needs a start outside 1..99.

**A consequence to state, not to hide:** on the Solaris driver, which has a numbering defect of its own (4.7,
L5), the fix changes the function's error result into a plausible wrong length: the last track of the 2-to-4 disc
goes from 0 to 1050 (right would be 450). A caller will trust 1050 where it would not trust 0. This is from the driver's index arithmetic in a harness on Linux, not from a Solaris system.

### 4.6 What is not known anywhere on this page

- No pressed disc numbered above 1, with audio before track 1, or with a data first track has been read.
- No drive on FreeBSD or Solaris; macOS and MSVC builds not run.
- On today's libcdio head `e073f224`: the FreeBSD, NetBSD and Wine builds, the generated cases and the hand-made
  images were not repeated; the two suites, the sanitizer runs and the table of mistakes were.
- What either maintainer prefers: a few larger commits or many small ones. The gvfs maintainer asked for the
  leak fixes to be split out; that is one data point.

### 4.7 The side findings

The reproductions of L1 to L7 and G1 are on unmodified upstream code (libcdio `dac414ae`, GLib 2.80), in a
container, each with input files, commands and output kept; L4 and L5 there are the drivers' code in a harness.
The other rows rest on what their own "Reproduced" cell says: reading, the virtual machine, or earlier work. "Fix" is the drafter's estimate unless a fix is said to exist.

| Id | Where | What happens | Reproduced | Fix |
|---|---|---|---|---|
| L1 | libcdio CD-TEXT decoder | on a disc numbered above 1, track strings are attached to the wrong tracks; a "same as previous" mark on the disc's second track makes the decoder reject the whole text | yes, with libcdio's own `cdtext-raw` example; 1,302 generated discs: right on all 434 numbered from 1, wrong on 159 of 434 numbered from 2 and 159 of 434 from 5 | **exists:** one statement; two independent candidates give identical results on the 1,302 discs. No branch or upstream-style test yet. Inputs are constructed, not captured from a disc |
| L2 | `cddb_discid()` in libcdio's tools | loops from track 1, ignores failed lookups, reads uninitialised locals: the disc id is wrong for discs numbered above 1 | yes: ids `10000c03` (1 to 3, equal to the hand calculation), `08000e03` (2 to 4), `00000e03` (5 to 7) for identical layouts; a memory checker reports the uninitialised reads | small: loop over the disc's own numbers, check the lookups |
| L3 | `cd-info` analysis report | disc numbered 2 to 4 loses the second-session and ISO 9660 lines; numbered 5 to 7 with data first loses all ISO lines and is called "CD-Plus/Extra" where the same layout numbered from 1 is "mixed mode CD" | yes | small, three places |
| L4 | libcdio FreeBSD driver | tracks of a disc numbered above 1 get wrong starts; sector counts stay wrong (300, 600, 0) with our fix, so the error is the driver's | the driver's code in a harness on Linux; no FreeBSD drive | not small; cannot be tested on a real drive by us |
| L5 | libcdio Solaris driver | takes the last track number for the count; wrong starts and counts | harness on Linux; no Solaris system | as L4 |
| L6 | libcdio cdrdao image driver | adds two signed values without a check (`cdrdao.c:1171`): undefined behaviour on a crafted two-track TOC file; without a sanitizer the image opens with a garbled second track | yes | not one check: a reader shows a plain `START` beyond the track's length puts track 1 after track 2 with no overflow at all, so the check must be "START lies within the track" |
| L7 | `cdio_lsn_to_lba()` | adds 150 to a signed value: overflow for values above `INT32_MAX − 150` | yes | one check |
| G1 | GLib `g_ascii_string_to_unsigned()` / `_to_signed()` | both are documented to refuse leading whitespace, the unsigned one also a sign; a leading vertical tab is accepted by both, and by the unsigned one a sign after it (`"\v-1"` is accepted as unsigned 18446744073709551615). The conversion runs first; the first-character check does not know the vertical tab | yes, GLib 2.80, 2.88, 2.91 | GLib's to decide; gvfs is protected by its own extra condition |
| V1 | gvfs cdda: durations | a track's duration is not computed from the sectors it is read from | by reading and on the virtual drive | **a patch exists** (2026-12-03; 7 lines added, 16 removed): it takes each duration from the same first and last sectors as the file size, and gave right durations on discs numbered 1 to 3, 2 to 4, 5 to 7 and 11 to 13 with unfixed libcdio. But **not small** to send: master computes the last track's duration differently from the others, after an earlier all-tracks change was reverted upstream (`a0538104`, reverted by `297da298`, replaced by `ad91bff5`, for 99-track discs); any new change must repeat that case. Same file as !369 |
| V2 | gvfs cdda: `track_free()` | does not free the track structure itself (24 bytes per track on 64-bit) | measured | one line; same file |
| V3 | gvfs cdda: seek | a seek from the end reports the wrong position | by reading | small; same file |
| V4 | gvfs cdda: mount path | two object-lifetime slips | by reading | small; same file |
| V5 | `gvfsd-fuse` | crashes at start when no gvfs daemon of the session is running yet | seen once in the virtual machine, on gvfs 1.54.4 | probably fixed already: master has `b9f62334` "fuse: Fix UAF crash and startup deadlock when gvfsd is unreachable"; to be retested on master or dropped |
| V6 | gvfs cdda: read | the result of the seek is ignored and the sector cursor moves on even when the seek failed; what the following read then returns has not been measured | by reading (found 2026-11) | no patch |
| P2 | libcdio-paranoia `FixupTOC()` | tests track formats by table index, which assumes numbering from 1 | yes | **a patch with a test exists** (2026-12-03): the test fails without the fix |
| P3 | libcdio-paranoia | opening the audio before a data first track on a disc numbered above 1 never returns (a CPU spin) | yes, traced | **a patch with a test exists** (2026-12-03) |
| P1 | `cd-paranoia -Q` | crashes on a disc whose two tracks have the same start | seen once; a reader could not reproduce it with current heads and image files | needs a backtrace before anything is said |

Which of these touch the main contributions:

- **G1** explains one line of the gvfs change. The change is right whether or not GLib is ever changed.
- **L4 and L5** limit what our libcdio fix achieves on those two systems: on FreeBSD the wrong results stay as
  they are; on Solaris one result changes from 0 to a wrong positive number (4.5). The fix's commit message says so.
- **V1 to V4** are in the file !369 changes; fixes would have to be stacked on it or wait for it.
- **V6** is in the same file as !369.
- **P2** can affect the sector range gvfs is given on some multi-session discs numbered above 1. **P3** is the
  hang that the `Track 0` rule of !369 avoids rather than fixes.
- **L1, L2, L3, L6, L7, V5, P1** are independent of both contributions (L1 is visible in the metadata test of
  4.4 as a missing field).

## 5. The decisions and their options

### D1. The broken-range piece of 4.2

| Option | For | Against |
|---|---|---|
| a. Two commits (the piece inside commit 2) | tested longest in this form; fewest things to explain | commit 2 mixes his requests with an unrequested behaviour change |
| b. Three commits inside !369 | final tree identical to the tested one; commit 2 becomes "his requests plus two small corrections"; he can take or leave commit 3; no intermediate state is shipped | one more commit to review in a request he has already reviewed twice; the middle commit is tested only in the harness |
| d. (a reader's proposal, 2027-01-02) Drop the piece and instead let open accept an empty track, as master does: in the open path test `last_sector < first_sector - 1` instead of `last_sector < first_sector` | listing, file info and open then agree on the same-start images, and the empty track is a header-only WAV as on master, so nothing that works on master is taken away; 22 lines and one commit fewer; the reader ran it on the middle tree | changes a line the maintainer has already reviewed; for the other eight ranges of 4.2 listing and open would still disagree, which matters only if a drive or library can return them (the reader says libcdio-paranoia's table repair excludes them; see the note under the table of 4.2); run by us in the harness on 2027-01-02 (see the corrections list at the top): the empty track behaves as on master, and through libcdio-paranoia no other broken range reached the backend; not yet run as a daemon or on the real disc |
| c. Leave it out of !369; a separate request later | smallest answer to his review | until the second request lands, the tree lists tracks it refuses to open, with the sizes of 4.2, on discs where master shows nothing, and also on a disc numbered from 1, where master at least agrees with itself (it lists the empty track and opens it); that disagreement is already in the revision he reviewed, which refuses the open; two requests for one file |

### D2. libcdio

| Option | For | Against |
|---|---|---|
| a. One request, three commits | one review; the third commit's test needs the second commit's driver | the third commit is a different kind of change (defined behaviour at an extreme, no visible effect without a sanitizer) |
| b. Request A = fix and test; request B = the subtraction, after A | each request has one purpose | B cannot be opened until A lands; more waiting |
| c. Fold the test into the fix commit | one commit, bisectable | a larger single commit |

### D3. The side findings

| Option | For | Against |
|---|---|---|
| a. Send the two main contributions now and say nothing of the side findings, except what the fix itself changes (L4, L5) | shortest texts; nothing waits; side findings can follow at any time | the maintainers do not learn what else we know until later |
| b. Send now and list the side findings in the texts as "not changed here" (the present drafts) | complete disclosure | gives the maintainers questions without answers; lengthens every text |
| c. First fix and file what can be fixed in about a day (candidates: L1, L2, L3, L6, L7; G1 as a report), then send the main contributions with links | the main texts can point at finished work; more answers than questions | the answer to the gvfs review waits longer; five more requests to one project at once; "a day" has been underestimated before in this work; each fix needs its own tests and checks to the same standard |
| d. Send the main contributions now as in (a), do the fixes of (c) in parallel, and file them when each is ready | nothing waits; each side fix is judged alone | two streams of work at once; the first texts cannot link fixes that do not exist yet |

Not proposed for the day under any option: L4 and L5 (no system to test on; several readers say: report them
now, so that someone with such a system can confirm), V1 to V4 and V6 (stack on !369), V5 and P1 (not
reproduced). P2 and P3 go to a third project, libcdio-paranoia, and have patches with tests; two readers would
put them before L1.

### D4. Where the side work is done

A second machine would carry the side fixes while the first finishes the main contributions. Facts: the side
findings proposed for fixing (L1, L2, L3, L6, L7) and G1 reproduce from image files or plain function calls in
containers, so no disc drive is needed for them; L4 and L5 are driver code in a harness, V3 and V4 are read
from source, V5 and P1 were each seen once; the real-disc check of
the gvfs backend is complete on the first machine; the reproduction material must be copied first.

## 6. The drafter's view (one opinion, to be tested)

D1 b, D2 b, D3 d, with L1 first among the side fixes because its fix and test set exist. The reasoning: the
answer to the gvfs review is the oldest debt and its code is done, so nothing should be put in front of it; the
data of 4.2 say the tree without the piece is worse than with it, so the piece should travel with !369, and a
commit of its own lets the maintainer decide; the side findings help only when they arrive as fixes, and they
can arrive later without loss.

Where this view is weakest: it assumes a maintainer prefers three small commits to two; it assumes the side
fixes lose nothing by arriving after the main texts; and it rests on a harness for the middle commit.

## 7. Questions

1. Is any fact in section 4 wrong, overstated, or missing a limit?
2. D1: which option, and does the answer change if the broken-range cases never occur on real discs?
3. D2: which option?
4. D3: which option? If (c) or (d): which findings first, and which should be reports without a fix?
5. Is there a finding in 4.7 that should not be reported in public before a fix exists?
6. What would you need to see, that is not here, before sending anything?
