# gvfs !369 and libcdio: a follow-up for those who reviewed the page of 2027-01-01

Written 2027-01-01, 13:23 UTC. For reviewers who read the self-contained page of this work issued at 04:48 UTC
that day (five commits: two for gvfs, three for libcdio). This page has three parts: what changed after your
answers, a plan to cut the work into smaller contributions, and the texts of the issues we would file. Nothing
here has been pushed, posted, opened or filed upstream.

## What we ask of you

Please read this as you see fit. We would like your view of three things: whether the changes of section 1 are
right; whether the cut of section 2 is the right one, and what you would cut differently; and whether each issue
text in section 3 is correct, complete enough to act on, and free of anything it should not claim. Anything else
you notice is welcome, and so is disagreement. Treat every statement as a claim to check.

## 1. What changed after your answers

### 1.1 One line of code, in libcdio's test file

Seven of you advised sending; nobody found a defect in the library or backend code. One of you found a hole in our
own test: none of the small driver's discs numbered above 1 had a last track within 1 to 99, so nothing reached the
lead-out branch of `cdio_get_track_sec_count()` on such a disc. The BIN/CUE test did not cover it either, because
the BIN/CUE driver answers a lookup of the number after the last track with the lead-out's position
(`_get_lba_track_bincue()`: `i_track <= i_tracks + i_first_track`).

```
--- a/test/driver/track.c
+++ b/test/driver/track.c
@@ -186,6 +186,7 @@ main(int argc, const char *argv[])
   ret = check_sec_count(1, 3);
   ret |= check_sec_count(0, 3);
   ret |= check_sec_count(2, 99);
+  ret |= check_sec_count(97, 3);
   ret |= check_sec_count(97, 4);
   ret |= check_sec_count(250, 5);
   ret |= check_extreme();
```

Measured on libcdio main `dac414ae` with the three commits, the library changed as the first column says, failing
lines of the `track` test:

| Change made to the library | with the added disc | without it |
|---|---|---|
| none | passes | passes |
| the 1 to 99 check removed | 8 | 8 |
| the comparison with the disc's first and last track removed | 485 | 389 |
| only the comparison with the first track removed | 292 | 196 |
| only the comparison with the last track removed | 193 | 193 |
| the lead-out taken as the end of every track | 107 | 105 |
| the lead-out never used | 3 | 2 |
| the lead-out used only when the disc's first track is 0 or 1 | 1 | **passes** |
| the lead-out not used for track 99 | 1 | **passes** |

`bincue` fails only for "the lead-out taken as the end of every track". With the added line: commits 2 and 3
checked out exactly pass `make check` (driver tests 28: 20 pass, 8 skipped) and `meson test` (70: 55 ok, 1 expected
failure, 14 skipped); both suites under ASan and UBSan give no report; the out-of-tree build passes; `track` passes
on FreeBSD 15.1, NetBSD 11.1 and under Wine; with commit 3's subtraction reverted and the clang-ubsan flags,
`make check` exits 2 at `track.c:442`.

### 1.2 One claim checked and not taken

One answer repeats that gvfs commit 1 removes the `g_free (basename)` of the success path in
`get_track_num_from_name()` and so leaks there. It does not. On master the function frees on the success path
(inside the `if`) and returns -1 without freeing; the commit adds one `g_free (basename)` before that `return -1`
and touches nothing else in the function. The hunk on the page is that single added line.

### 1.3 Wording

- The message of libcdio commit 2 said the image drivers refuse "tracks that are not on the disc". Exact now:
  the BIN/CUE parser accepts only track numbers from 1 to 99, and the driver answers only for the disc's tracks
  and the lead-out.
- gvfs texts: "a track of no length, which read as a WAV header alone" (a larger reversal did not read so);
  "the CDDA backend no longer uses `File doesn't exist`" (other backends do); the update of the merge-request
  description is headed January 2027 and says that gvfs accepts much older libcdio-paranoia releases, some of
  which misreport or refuse a disc numbered above 1.
- libcdio pull-request text: "I found no report of this in the repository's issues or pull requests"; a negative
  start is not refused because that would change results that are well defined today (a track from -1 to 99 has
  100 sectors); refusing only track 99 when a driver reports a track 100 is named as a third way.
- Dates on the page that still said December.

## 2. Cutting the work into smaller contributions

### 2.1 Why

The set has grown with every round: each addition was true, and each made the next reading heavier. The last
rounds spent most of their effort on its edges. A maintainer who asked for four things would now receive five
commits, a description update that explains three other projects' defects, and a pull request whose last
paragraph lists seven more.

### 2.2 What the gvfs maintainer has already seen

This decides what can leave the merge request. The commit he reviewed on 2026-12-10 (pushed 2026-12-03) already
has, in one commit:

- the strict name parser, 0 to 99;
- the range helper (`get_track_range()`, `is_audio_track()`), shared by open and file info;
- the listing from the disc's first to its last track, and the metadata looked up by the offset from the first
  track;
- the open that fails with an error naming libcdio when the sector range is bad;
- `Track 0` opened when the disc has a pregap, not listed, file info refused;
- the leak fixes.

He reviewed that and asked for four things: `has_pregap()` taking the two sectors; file info for `Track 0`; a
report of the libcdio bug; the leak fixes as a commit of their own. He objected to nothing else. So the listing
and metadata by the disc's numbering are reviewed code and stay. Against that commit, the backend as it is now
differs by 80 added and 31 removed lines.

### 2.3 What is new since his review, and where it would go

| Piece | Asked by him? | Where |
|---|---|---|
| Leak fixes as commit 1 (with the busy-unmount one found while splitting) | yes | **!369** |
| `has_pregap()` takes the two sectors; sectors looked up once | yes | **!369** |
| File info for `Track 0` | yes | **!369** |
| `Track 0` only when the first track is audio | no; it is the function he asked to change, and without it a data track's pregap is returned as a WAV | **!369**, said plainly in the reply |
| A name that does not parse is refused before the range is asked for (`track_num > 0 &&`) | no; one condition, same purpose as the merge request | **!369** |
| The number must start with a digit (the vertical tab) | no; it repairs the "digits only" claim of the commit he reviewed | **!369** |
| File info and the listing refuse a broken sector range; such a track is not listed | no; new behaviour, also on discs numbered from 1 | **a merge request of its own, after !369** |

So the answer to his review becomes: the leak commit, and one commit that holds his requests and three small
corrections of the reviewed code. The one piece that leaves is the refusal of a broken sector range in file info
and the listing. It is independent of his requests, it changes what master does on an ordinary disc (a track of
no length stops being an empty WAV file), and its evidence, a hand-made image and a simulated drive, is of
another kind than the rest. It needs `set_info_for_track()` as !369 leaves it, so it follows !369.

Cost of that cut: commit 2 without the range check in `set_info_for_track()` is a tree we have not run. It has to
go through the harness, the virtual drive and the disc once more; and on a disc numbered above 1 it lists a
broken track with a size, as the reviewed commit does. The description would say so and point to the follow-up.

### 2.4 libcdio

| Piece | Where |
|---|---|
| Commit 1: the fix, its BIN/CUE test, the doc comments | **pull request A**; this is the report the gvfs maintainer asked for |
| Commit 2: the test with the small driver | **pull request A**, as its second commit: it is the only test of the checks commit 1 adds |
| Commit 3: the unsigned subtraction | **pull request B**, after A: a different defect (undefined behaviour for a table no valid disc has), and its test needs A's driver |
| "Not changed here": seven other findings | **issues**, one each (section 3); the pull request links them instead of describing them |

The text of pull request A then shrinks to: the defect with its table, what commit 1 checks, the choice about a
driver's range beyond 1 to 99, the test commit, what was run, and one line of links. The FreeBSD and Solaris
consequences stay in commit 1's message, because they are consequences of that commit.

### 2.5 Other contributions that were never part of this set

Each has a register entry and evidence; none is needed for the answer to the maintainer.

- gvfs: a track's duration taken from the sectors it is read from (also right for an Enhanced CD); the track
  structures never freed (72 bytes per mount of a three-track disc); the seek that reports the requested offset;
  two object-lifetime slips in the mount path.
- libcdio: the CD-TEXT decoder's numbering, with a one-statement fix and a generated test set.

### 2.6 Order

1. libcdio pull request A (its link goes into the gvfs reply).
2. gvfs !369: push, four replies, the description update.
3. The issues of section 3; their links go into pull request A's text as they exist.
4. gvfs: the broken-range merge request. libcdio: pull request B.
5. The contributions of 2.5, one at a time.

### 2.7 What we are unsure of

- Whether the "audio first track" condition should also leave !369. We think not: he asked for file info for
  `Track 0`, and answering file info for a data track's pregap would advertise a WAV that is not audio.
- Whether pull request A should hold one commit or two. Several of you said the test commit is worth keeping;
  one said to fold it into commit 1; one said to offer no menu.
- Whether to file the issues before the pull request (so that it can link them) or after (so that they can link
  the fix).

## 3. Issue texts

Each is written to stand alone. Line numbers are at libcdio main `dac414ae` and gvfs master `7e915c7b`.

### 3.1 GLib: `g_ascii_string_to_unsigned()` accepts a leading vertical tab, and a sign after it

> The documentation says the function refuses leading whitespace and signs. It lets one byte through: a vertical
> tab (0x0B).
>
> ```c
> guint64 n;
> g_ascii_string_to_unsigned ("\v1", 10, 0, 99, &n, NULL);   /* TRUE, n = 1 */
> g_ascii_string_to_unsigned ("\v+1", 10, 0, 99, &n, NULL);  /* TRUE, n = 1 */
> g_ascii_string_to_unsigned ("\v-0", 10, 0, 99, &n, NULL);  /* TRUE, n = 0 */
> g_ascii_string_to_unsigned (" 1", 10, 0, 99, &n, NULL);    /* FALSE */
> g_ascii_string_to_unsigned ("+1", 10, 0, 99, &n, NULL);    /* FALSE */
> ```
>
> Of all 255 non-zero bytes placed before `1`, only 0x0B and the digits are accepted; before `+1`, only 0x0B.
> The same on 2.80.0, 2.88.0 and 2.91.0.
>
> The function tests `str[0]` with `g_ascii_isspace()`, which does not count the vertical tab; the conversion
> that follows skips it, and the sign check looks at the first character only. (The behaviour above is what I
> ran; this explanation is from reading `glib/gstrfuncs.c`.)
>
> Found through gvfs's cdda backend, where a file name `Track \v1.wav` was taken for track 1.

### 3.2 libcdio: `cddb_discid()` starts at track 1 and does not check its lookups

> `cddb_discid()` (`src/cddb.c`, lines 58 to 64) loops `for (i = 1; i <= i_tracks; i++)` and takes the start of
> track 1 for the disc's start, whatever the disc's first track number is; it does not look at what
> `cdio_get_track_msf()` returns, so a failed lookup leaves `msf` as it was.
>
> With BIN/CUE images of the same audio numbered from 1, from 2 and from 5, `cd-info` prints three different
> CDDB disc ids.

### 3.3 libcdio: `cd-info` loses its data-track lines on a disc numbered above 1

> In `src/cd-info.c` the loop over data tracks (line 1267) is `for (...; i <= i_tracks; i++)` with `i_tracks` the
> track *count*. For a disc whose data track has a number above the count (audio, audio, data numbered 2 to 4;
> any layout numbered 5 to 7) the loop ends before that track, and the session and ISO 9660 lines are missing.
> The hidden-track check (line 1249) asks about track 1 whatever the first track is.

### 3.4 libcdio: the FreeBSD driver compares track numbers with the track count

> In `lib/driver/FreeBSD/freebsd.c`, `read_toc_freebsd()` loops `for (i = i_first_track; i <= i_tracks; i++)`
> (lines 282 to 286) with `i_tracks` the count, and the lookups (lines 720, 755, 780) refuse a track above
> `TOTAL_TRACKS + 1`, which is the count plus one.
>
> For a disc numbered 2 to 4 the loop stops after track 3 and takes the next entry for the lead-out; for a disc
> numbered 5 to 7 it reads no entry and every lookup is refused. Seen by running the driver's code in a FreeBSD
> 15.1 guest with the `ioctl()` answers supplied by a test program: of three tracks of 300, 150 and 450 sectors
> numbered 2 to 4, track 3 is reported with 600 sectors; numbered 5 to 7, every track has 0. Not tried with a
> drive.

### 3.5 libcdio: the Solaris driver takes the last track number for the track count

> In `lib/driver/solaris.c`, `read_toc_solaris()` sets `gen.i_tracks = tochdr.cdth_trk1` (line 688), the last
> track *number*, and the driver registers the generic track-count getter. It fills its table at `i - first`
> (line 693) and `get_track_msf_solaris()` reads it at `i_track - 1` (line 1102).
>
> For a disc numbered 5 to 7 the library sees a first track of 5 and a count of 7. By that index arithmetic,
> copied into a small program and linked with the real `track.c` (no Solaris system was at hand), three tracks of
> 300, 150 and 450 sectors numbered 2 to 4 give sector counts of 150, 0, 0.

### 3.6 libcdio: the cdrdao image driver adds two signed values without a check

> In `lib/driver/image/cdrdao.c` the `START` handling does `cd->tocent[i_track].start_lba += lba` (line 1171).
> A TOC file with a track of 477217:00:00 followed by `START 477217:00:00` makes a build with
> `-fsanitize=undefined` report `signed integer overflow: 2147476500 + 2147476650` there, when the file is
> opened.

### 3.7 libcdio: `cdio_lsn_to_lba()` adds 150 to a signed value without a check

> `lib/driver/sector.c`, lines 114 to 118: `return lsn + CDIO_PREGAP_SECTORS;`. For an `lsn` within 150 of
> `INT32_MAX` the addition overflows. The FreeBSD driver passes a 32-bit value from the drive's table of contents
> through it (`freebsd.c`, line 783).

### 3.8 libcdio: the CD-TEXT decoder misnumbers strings on a disc whose first track is not 1

> `cdtext_data_init()` (`lib/driver/cdtext.c`) takes the track number from each pack's header
> (`cur_track = pack.i_track`, line 785) and adds one at every end of string (`++cur_track`, line 877). After the
> disc's own string (track 0) the next string is therefore numbered 1, also when the disc's first track is 2 or
> 5; the first track number read from the block-size pack is not used there.
>
> So every string that *ends* in the pack in which the disc's string ends is stored under track 1, 2, 3 and so
> on instead of the first track onward. A string that only starts there and ends in a later pack is right,
> because that pack's header carries its number.
>
> Example, a disc numbered 2 to 4, album title "Album", titles "One", "Two", "Three", album performer "Band",
> performers "A1", "A2", "A3": track 2 decodes with no title and performer "A2", track 3 with "Two" and no
> performer, track 4 right; track 1, which the disc does not have, gets "One" and "A1".
>
> Of 1,302 generated discs (disc string of 0 to 30 bytes, track strings of 1 to 14, three tracks, first track 1,
> 2 or 5) the decoder is right on all 434 numbered from 1 and wrong on 159 of the 434 numbered from 2 and on 159
> of the 434 numbered from 5. Setting `cur_track` to the block's first track number when it leaves 0 decodes all
> of them right; I can send that with a test.
>
> First seen with a virtual drive (CDemu) whose packs I fed to the decoder; I have not checked its encoder
> against the standard, nor a pressed disc.

### 3.9 gvfs: four findings in the cdda backend, outside !369

To be filed separately, or offered as merge requests directly, since each is small:

> **A track's duration is not taken from the sectors it is read from.** `fetch_metadata()` takes
> `cdio_get_track_sec_count()` / 75 (the lead-out minus the start for the last track); the bytes come from
> libcdio-paranoia's first and last sector of the track. On an Enhanced CD the last audio track's count runs up to
> the data track of the second session, so it includes the gap between the sessions.
>
> **`track_free()` does not free the track structure.** It frees the two strings; `release_metadata()` uses it as
> the list's destroy function. 24 bytes a track at every unmount.
>
> **`do_seek_on_read()` reports the requested offset, not the new position,** for a seek relative to the current
> position or to the end.
>
> **In `do_mount()`,** `g_object_unref (gudev_device)` is called on the result of
> `g_udev_client_query_by_device_file()`, which may be NULL; and `gudev_client` is never released.

## 4. What this page does not contain

The five commits themselves are unchanged from the page you read except for the line of 1.1 and the message of
libcdio commit 2. No tree has been cut yet as section 2 proposes; the cut is a plan to be judged first.
