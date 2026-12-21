# gvfs !369 and the libcdio fix: round 10, the findings, the checks and the texts as they stand

Round 10 (request: `2026-12-21T0530Z-gvfs-369-and-libcdio-answer-after-round9-checks-round10-selfcontained.md`)
was run by the owner. Five answers came back (reviewers 1, 2, 3, 8, 9; the texts of 8 and 9 are identical as
pasted; reviewer 6 answered later, see section 7; reviewer 7 was not available). Nothing has been sent, pushed or opened upstream.

## 1. What the reviewers said, in one paragraph

All five found **no defect in the code of any of the five commits** (two gvfs, three libcdio) and would send them.
All five asked for corrections in the texts to post, and they agree with each other on most of them. One reviewer
found that a comment was corrected in one file and left wrong in the public header. Two asked for one more
experiment on the cdrdao case before it is named in a commit message. The reviews are opinions; each point below
was checked against the source or put to a run before anything was changed.

## 2. Findings and what was done

| # | Finding | Who | Check | Result | Change |
|---|---|---|---|---|---|
| 1 | The doc comment was corrected in `lib/driver/track.c`, but the comment users and Doxygen get is in `include/cdio/track.h` ("an the next", and "usually 1", the very sentence the commit says it replaces), with a copy of the typo in `include/cdio++/track.hpp` | 1 | read at `643d9b5b` | right | both headers corrected in commit 1 |
| 2 | "On a disc numbered above 1, master lists no tracks" is too general: on a disc numbered 2 to 4 master's loop visits 1 to 3 and should list 2 and 3 | 2, 8, 9 | read in gvfs master; **run** on a virtual disc numbered 2 to 4 (section 4) | see section 4 | the bullet reworded to what was measured |
| 3 | The public gvfs texts do not say that CDemu was changed locally for numbering above 1 | 1, 2, 3 | our own section 7.1 says it | right | one clause in the push comment and in the description update |
| 4 | The pull-request text calls commit 3 "independent of the other two", but its test case uses the driver of commit 2 | 2, 3 | — | right | reworded |
| 5 | "The returned bits are the same before and after": the old expression has undefined behaviour, so nothing is guaranteed about it | 2, 3, 8, 9 | — | right | commit message and pull-request text reworded |
| 6 | The pull-request text can be read as if the whole series had been tested on FreeBSD, NetBSD and Windows; and "in the clang-ubsan job" should be "locally, with that workflow's flags" | 2 | — | right | reworded; and the new tests were run on those platforms (section 4) |
| 7 | `cdrdao.c:1001` is the `START` offset, not "a sum of track lengths" (that is lines 961–962); and if that addition wraps it is itself a signed overflow, before our function is reached. Rerun with a fatal sanitizer and record the first report | 1, 2, 3, 8, 9 | read at `643d9b5b`; **run** (section 4) | the line reference was wrong; see section 4 for the run | cdrdao is no longer named as a source of the pair in commit 3; its own overflow is listed as a separate defect |
| 8 | FreeBSD: the 32-bit word is not the start itself; it goes through `ntohl()` and `cdio_lsn_to_lba()`, which adds 150 | 1 | read | right | said so |
| 9 | Meson adds the private include directory to every driver test, autotools only to `track` | 1, 2, 3 | read | right | limited to `track` in commit 2 |
| 10 | The new checks run after the part of `main()` that returns 77 when no image driver is built, so they can be skipped though they need no image | 2 | read | right | moved to the start of `main()` in commit 2 |
| 11 | `INT32_MAX` and `UINT32_C()` say what is meant better than `INT_MAX` and `2147483648u` | 2, 3 | — | a preference; cheap | adopted in commit 3's test case |
| 12 | The pull-request text says in two places, far apart, that `cdio_guess_cd_type()` now sees the file system and that `cd-info` does not change; it reads like a contradiction | 1 | read `cd-info.c` | right: `cd-info` does not call it on the data track and its own loop counts from 1 | one paragraph says both |
| 13 | "Preserves the rejection of track 0 and explicitly rejects numbers above 99" can still be read as if both were refused before | 1 | — | right | the new refusal is named as new |
| 14 | Section 3.11: "#34 … none covers this function" is false as written; #34 changes this very function | 3 | — | right | "none covers this defect"; #34 is named in the pull-request text |
| 15 | Our leak report seems to contradict itself: master "leaks at three places of `do_query_info`" and "master's leaks for a track above the range could not be measured" | 2 | the raw reports | not a contradiction, but unclear: the file-info paths were measured (master leaks); the *open* of a track far above the range and of a data track hangs master's daemon, so those open paths wrote no report | said clearly below |
| 16 | "the other caller" → "another caller"; "nothing changes for discs numbered from 1" → "results for valid discs numbered from 1 are unchanged"; the `cd-info` remarks in terms of the tested images; "any valid track number" | 2, 8, 9 | — | fair | adopted |
| 17 | Run the new `track` test on FreeBSD, NetBSD and under Wine too | 2, 3 | **run** (section 4) | see section 4 | — |
| 18 | The 4,851 predicate should be stated exactly | 3 | — | fair | "otherwise in-range requests for tracks 1 to 99, refused solely because a nonzero first and count make the computed last track 255" |
| 19 | Failing in file info for a track with a broken sector range would not change the listing; only failing in the enumeration would | 1 | — | right; our limit 3 was imprecise | noted; still not part of this change |

Not adopted: nothing. Left as it is, with the reviewers' agreement: Track 0 kept; the other defects not folded in;
no search for physical discs.

Counts the reviewers reproduced independently: 4,851; 82,075; 503; 16,777,216; the eight failure lines.

## 3. The code after round 10

gvfs: the code is unchanged (`1dc3993b`, `c1ed15b9`). After reviewer 6 (section 7) the second commit's message
names the virtual-drive runs; that commit is now `292256d0`, with the same tree.

libcdio: three commits on main `643d9b5b`, in
`contributions/X5-libcdio-track-sec-count-first-track/patch-r11-three-commits/`. No library line changed since
round 10; the differences are two header comments, the test file and one build file.

| Commit | Id | Changed since round 10 |
|---|---|---|
| 1, the fix | `9054b91e` (tree `ac8b9c29`) | `include/cdio/track.h`: "and the next"; "usually 1" replaced by "i_track is a track number of the disc, from its first to its last track. The first need not be 1."; `include/cdio++/track.hpp`: "and the next"; the message |
| 2, the test with a small driver | `11432960` (tree `8323d5d4`) | Meson: the private include directory for `track` only; the checks moved to the start of `main()`; the message |
| 3, subtract as unsigned | `2fb1d056` (tree `5781720a`; `e8aa9855` before one word of its message was corrected, section 7) | the test case uses `INT32_MAX` and `UINT32_C(2147483648)`; the message no longer names cdrdao and no longer says "the same bits" |

## 4. The runs made for round 10

**4.1 gvfs master on a disc numbered 2 to 4 (finding 2): the reviewers are right.** The real daemon on the virtual
drive (`contributions/X1-gvfs-cdda-readahead/revision-369-20261218-final/e2e-virtual-drive/disc-numbered-2-to-4-table.txt`):

| | master | pushed commit | final revision |
|---|---|---|---|
| listing | Track 2, Track 3 | 2, 3, 4 | 2, 3, 4 |
| Track 2, Track 3 | file info and read right | the same | the same |
| Track 4 | file info refused; read by name returns its audio | file info and read right | the same |
| Track 1 | hangs | refused | refused |
| Track 5 | an empty 114-byte file | refused | refused |

So master loses the tracks whose number is above the track count: one of three on this disc, all three on the disc
numbered 5 to 7. "Lists no tracks" was true of the one disc we had run.

**4.2 The crafted cdrdao file (finding 7).** Sanitizer build of the new third commit, once halting at the first
report and once not: the first and only report is `image/cdrdao.c:1001: signed integer overflow: 2147476500 +
2147476650`, in the parser, at open, before our function is called; nothing is reported in `track.c`. In this file
it is the `START` addition at line 1001 that wraps (lines 961–962 still fit). So the cdrdao case reaches our
subtraction only through undefined behaviour of the parser itself. It is no longer given as a source of the pair,
and the parser's overflow is registered as a defect of its own (X15). The FreeBSD driver remains: observed with its
real code and supplied `ioctl()` answers.

**4.3 The three revised commits, each checked out and tested exactly** (Linux container, configured as the
project's `autogen.sh` does): on each, `make check` exit 0 (driver tests 16: 9 pass, 7 skipped; `bincue` and
`track` pass) and Meson 43 ok, 1 expected failure, 13 skipped.

| Check on the new third commit | Result |
|---|---|
| guard line of commit 1 removed | `track` fails with the eight lines, autotools and Meson |
| library change of commit 3 reverted, the `clang-ubsan` workflow's flags | `make check` exit 2, `track` fails with the overflow report |
| the same with the change | exit 0 |
| gcc, no sanitizer, with and without the change | passes both ways |
| image part forced to skip (a temporary edit, not committed) | the new checks still run: exit 77 when they pass, exit 5 and the eight lines when the guard is removed |
| MinGW build under Wine | `track.exe` and `bincue.exe` exit 0 |
| FreeBSD 15.1 (clang 19) in QEMU, autotools | `bincue` and `track` pass |
| NetBSD 11.1 (gcc 12) in QEMU, autotools | `bincue` and `track` pass |

Not run again: the sanitizer grid and the 27 images (no library line changed); Meson on the BSD guests; the
project's macOS and MSVC jobs.

**4.4 The pushed gvfs commit under the leak checker (a limit of the request).** Bad names and out-of-range tracks:
no leak, as on the final revision. Unmount while a file is open: the pushed commit still leaks in `do_unmount`,
master the same; the final revision does not. That is the sixth site, which the separate leak commit adds.

**4.5 The leak report made clear (finding 15).** Measured on master: leaks on the file-info paths (bad name, a
track just above the range, a non-audio track, Track 0 on a pregap disc), on open with a bad name, and on the busy
unmount. Not measurable on master: the *open* of a track far above the range and of a data track, because master's
daemon hangs there and never writes its report.

## 5. The texts as they stand

### 5.1 gvfs, replies to the four review notes

Unchanged from the round-10 request (its section 9.1); every reviewer would send them as written.

### 5.2 gvfs, the comment with the push

> Sorry for the late reply; I missed the notification. Pushed two commits, rebased on master: the leak fixes, and
> the change itself with the points above. Master with them builds with its current dependencies. On my 13-track
> disc (no initial pregap), with the two commits on Ubuntu's gvfs 1.54.4, the invalid names are refused at once and
> the PCM of all 13 tracks matches direct cd-paranoia reads. Track 0 and discs numbered above 1 I can only test
> without a physical disc: with BIN/CUE images, and with gvfsd-cdda mounted on a CDemu virtual drive in a VM. CDemu
> renumbers tracks from 1, so for numbering above 1 I changed it locally to keep the image's track numbers. There
> `gio info` then `gio cat` of `Track 0.wav` gives the pregap with a matching size, discs numbered 2 to 4 and 5 to
> 7 list and read, and Track 0 is refused when the first track is data.

### 5.3 gvfs, the update appended to the merge-request description

> **Update, revision of December 2026** (after the second review)
>
> - Two commits now: the leak fixes on failure paths first, then this change.
> - `Track 0.wav` (the hidden pregap) is kept: it opens when the disc has an initial pregap before an audio first
>   track, `query_info` answers for it, and it is not listed. On a disc without such a pregap it is refused.
> - Track numbers are parsed strictly (digits only, 0 to 99), and the sector range of a track is looked up once
>   per open or query.
> - Track durations come from `cdio_get_track_sec_count()` for every track but the last; that function is wrong
>   for discs numbered above 1, which is reported to libcdio with a fix: <link>.
> - On a disc numbered above 1, master loses the tracks whose number is above the track count: they are missing
>   from the listing and file information is refused for them, though one opened by name is read. Numbered 2 to
>   4, it lists 2 and 3; numbered 5 to 7, it lists nothing. With this change all tracks are listed and can be
>   queried and read. Tested on a CDemu virtual drive changed locally to keep the image's track numbers; I have
>   no such disc.
> - Tested as in the comment of the push.

### 5.4 libcdio, the commit messages

Commit 1:

    cdio_get_track_sec_count: use the disc's track numbers, not their count

    cdio_get_track_sec_count() compares the track number with the number of
    tracks, so it is only right for a disc whose first track is 1. The
    first track number need not be 1; a CUE sheet may start at any valid
    track number.

    For a BIN/CUE image of three tracks of 300, 150 and 450 sectors:

      tracks 1 to 3: 300, 150, 450 sectors (correct)
      tracks 2 to 4: 300, 600, 0 sectors
      tracks 5 to 7: 0, 0, 0 sectors

    A track number above the number of tracks is refused. The track whose
    number equals the number of tracks is taken for the last one and gets
    everything up to the lead-out (track 3 above). That second error came
    with a790e8c2; 2.1.1 and 2.2.0 only have the first.

    Compare the track number with the first and last track numbers of the
    disc, and take the last track, not the track numbered as the count, for
    the one that ends at the lead-out.

    Keep refusing track 0, and explicitly refuse track numbers above 99
    even when the driver reports a larger range: several back ends take
    the first and last track numbers from the drive without checking them.

    Say in the doc comments, in track.c and in the public header, that the
    first track need not be 1; the header said "usually 1".

    test/driver/bincue.c checks the sector count of every track of sheets
    that start at track 1, 2, 5 and 97, and that the track numbers next to
    them have none.

    Found through gvfs's audio-CD backend, which takes track durations
    from this function for every track but the last.

Commit 2:

    test: check cdio_get_track_sec_count() with a driver that reports odd numbers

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
    test that is skipped without one. The test needs lib/driver for
    cdio_private.h when it is built.

Commit 3:

    cdio_get_track_sec_count: subtract as unsigned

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

### 5.5 libcdio, the pull request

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
> 2.2.0 return 300, 150, 0 there. I found no earlier report of this.
>
> **Commit 1** compares with the disc's first and last track numbers and uses the lead-out for the actual last
> track. Track 0 is refused as before. One refusal is new: a track number above 99 is now always refused; until
> now it was refused only when it was also above the track count. Several back ends take track numbers from the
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
> **Commit 2.** The image drivers never report a track number outside 1 to 99, so the BIN/CUE check cannot tell
> whether the new refusal works. Commit 2 adds a small driver to `test/driver/track.c` for that. It includes
> `cdio_private.h`; if you would rather have that done differently, or not at all, the commit can be dropped
> (the test case of commit 3 would go with it).
>
> **Commit 3** fixes a signed overflow in the function's final subtraction, which is undefined behaviour when a
> track's start is negative and the next start is large. The FreeBSD driver can supply such a pair (32-bit values
> from the drive's table of contents, through `cdio_lsn_to_lba()`). The library change does not depend on commits
> 1 and 2; its test case uses the driver of commit 2. On the builds I tested, the old expression happened to
> return the same value, so the test case fails without the change only where a UBSan report is fatal; I ran it
> locally with the flags of the clang-ubsan workflow.
>
> Tested: the whole series with the autotools tests and `meson test` on Linux, also in ASan and UBSan builds.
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
> `START` handling (`cdrdao.c:1001`) adds two signed values, which overflows for a crafted TOC file.

## 6. What remains

- Reviewer 6's answer came later; it is weighed in section 7, and the texts above include its corrections.
- Untested, as before and for the same reasons: physical discs with these layouts; a physical drive on FreeBSD;
  the Solaris, AIX, OS X and Windows drive back ends; the projects' own CI (it runs after the push and the pull
  request).
- The steps are the owner's: open the libcdio pull request (its link goes into the third gvfs reply and the
  description update), then push the two gvfs commits and post the replies, the comment and the update. Before
  posting, the posted description is to be compared with the update once more.

## 7. Reviewer 6 (arrived after the other five)

No defect in the code of any of the five commits; every commit applied and the main test claims were reproduced
by the reviewer (`make check` exit 0 on main and on each commit; the two mutation failures with the same eight
lines; the UBSan pair; the 300, 150, 450 table; an own driver over every first track and count: 792,382 wrong
answers on main, none with the three commits).

| # | Finding | Check | Result | Change |
|---|---|---|---|---|
| 1 | The description's bullet on master and discs numbered above 1 is wrong for 2 to 4 | run already made (section 4.1) | the same conclusion | already reworded (5.3) |
| 2 | The cdrdao example overflows earlier, in the parser; line 1001 is the `START` offset | run already made (4.2); the reviewer's own run agrees | the same conclusion | already done: cdrdao is not named in commit 3; X15 |
| 3 | The FreeBSD driver problem is larger than we said: its track lookups also compare the track number with the count (`freebsd.c` 720, 755, 780) and index by `track - first`. For a disc numbered 5 to 7, tracks 5 to 7 are refused, so the count stays 0 even with our fix | read at `643d9b5b`; our own run of the driver's code with supplied answers had shown exactly that (0 for every track of 5 to 7 with the fix) without our drawing the conclusion | right | the pull-request text says that the BSD runs cover the image drivers and the test driver, and that a real drive on FreeBSD still gets wrong counts on such a disc; X14 extended |
| 4 | "the other caller": say "the only caller inside the library" | — | the phrase is gone since section 5.5 | none |
| 5 | "now recognises" an ISO 9660 file system is too broad: one layout was recognised before | our own table says so | right | "in the layouts where the count had been 0" |
| 6 | The public header has its own copy of the comment | — | found by another reviewer too | done in commit 1 |
| 7 | Meson include path for every driver test | — | the same | done in commit 2 |
| 8 | "an UBSan report" → "a UBSan report" in commit 3's message | — | right | corrected; the commit is `2fb1d056`, tree unchanged |
| 9 | gvfs commit 2's message mentions only simulated drives and disc images; the virtual-drive run is stronger evidence | — | fair | two sentences of the message now end "and, with the backend mounted, on a virtual drive"; the commit is `292256d0`, tree unchanged (`contributions/X1-gvfs-cdda-readahead/revision-369-20261218-final/patches-message-r11/`) |
| 10 | The patches in sections 4 and 6.3 of the request lost a trailing blank context line, so `git apply` calls them corrupt | the page generator strips trailing blank lines of each embedded patch | right; a fault of the page, not of the commits | the patch files in the dossiers are intact; the generator is to be corrected before any further request |
| 11 | On master, tracks 2 and 3 of a disc numbered 2 to 4 also get the wrong metadata (index `track - 1`) | read only; our images carry no CD-Text | plausible, not run | none; the commit indexes by the offset from the first track |
| 12 | Meson totals 42 ok, 14 skipped against our 43, 13 | — | no failure either way; a difference in installed tools | none |

The reviewer also names a read outside the driver's table in the same FreeBSD code as worth a report of its own.
It is not part of this pull request and is kept with the other finding in that driver for a separate report.
