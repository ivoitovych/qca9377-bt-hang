# gvfs !369 and the libcdio fix: round 9, the findings and what the checks showed

Round 9 (request: `2026-12-21T0349Z-gvfs-369-and-libcdio-complete-answer-final-check-round9-selfcontained.md`) was
answered by seven reviewers. None found a defect in the code of either change. They found sentences of ours that
claimed more than had been checked, and questions that only an experiment could settle. This page records each
finding, the experiment, and the texts as they stand now. Nothing has been sent, pushed or opened upstream.

The request itself had two faults, both the owner's observations: it was started while limits remained that we
could close ourselves, and its wording narrowed what the reviewers might answer. The limits were closed first
(sections 2 and 3); the next request asks in neutral words.

## 1. Sentences of ours that were wrong or unchecked (kept visible)

| What we wrote | What is true | Found by |
|---|---|---|
| ~~"Keep refusing track 0 and track numbers above 99 whatever the driver reports, as the comparison with the count did"~~ | The old code always refused track 0. It refused a number above 99 only when the number was above the track count. The new guard on numbers above 99 is new behaviour, wanted for a stated reason. | reviewer 7 |
| ~~"The start values come from minute/second/frame fields, so the overflow in the subtraction cannot be reached"~~ | Two back ends can reach it: FreeBSD (a 32-bit value from the drive) and cdrdao images (a sum that wraps). Observed with both. | reviewers 2 and 9 asked; experiment |
| ~~"`make check` as a whole ends with a documentation-build error here, the same with and without the change"~~ | Our own set-up: the documentation needs maintainer mode, which the project's `autogen.sh` switches on. Configured that way `make check` exits 0 with and without the change. | reviewer 6 asked; experiment |
| "1,372 out-of-bounds reads on the old code" | 1,372 is what the memory checker reported. 2,127 cases index outside the table; 755 of them land in other live memory where the checker is blind. | reviewer 7's arithmetic; experiment |

## 2. Findings and what was done

The reviewer numbers in brackets are from my working notes. Row 9 showed that those notes can distort a remark,
so the numbers are a pointer, not a record; the answers are kept word for word.

| # | Finding | Check | Result | Change |
|---|---|---|---|---|
| 1 | The "above 99" sentence overstates what the old code refused (reviewer 7) | read the old code again | reviewer 7 is right | commit message and pull-request text reworded (section 4) |
| 2 | Is the signed overflow reachable? (2, 9) | every back end's source of a track start read; FreeBSD driver code run in a FreeBSD guest; a crafted cdrdao TOC | reachable in two back ends | a one-line candidate commit, separate (section 3) |
| 3 | 2,127 against 1,372 (7) | fake driver recording every index | both right; see section 1 | numbers corrected wherever quoted |
| 4 | The other caller, `cdio_guess_cd_type()` (6) | images with a real ISO 9660 data track | old code fails to recognise the data track on three of the four layouts numbered above 1; the fix recognises all; no change for numbering from 1 | one sentence in the pull-request text |
| 5 | The BIN/CUE test does not protect the guard line (2, 7, 9) | guard line removed: `bincue` and `track` still pass | reviewers are right | a candidate test with a small driver, separate (section 3) |
| 6 | The documentation error is unexplained (6) | configured as the project does | ours; gone | sentence removed |
| 7 | 4,851 valid-looking combinations refused (6) | all 16.7 million combinations through the real function | confirmed: 4,851, all with a last track of 255, the library's error value; none with first, last and track within 1…99 | none needed |
| 8 | Typo "an the next" (7) | — | upstream's own, in the comment our commit edits | fixed in that comment |
| 9 | "Be careful with the parenthetical statement" that start values come from minute/second/frame fields: FreeBSD takes them directly; and the fix lets more requests reach the subtraction (one reviewer) | the same experiment as row 2 | the reviewer is right on both points | as row 2. (My working note had turned this remark into "unbalanced parentheses in two sentences"; there was no such remark.) |
| 10 | The update text for the merge-request description was never shown (7) | — | true | section 5 |
| 11 | Other platforms are not covered (several) | FreeBSD and NetBSD guests, a Windows cross build under Wine | `bincue` passes with the fix and fails with only the test hunk on all three | recorded; one line in the pull-request text |
| 12 | Only library-level tests for unusual layouts in gvfs (the request's own limit) | the real daemon against a virtual CD drive in a guest | the final revision right on every layout; details in the gvfs dossier | the push comment reworded (section 5) |

Evidence: `contributions/X5-libcdio-track-sec-count-first-track/round9-checks/README.md` and
`contributions/X1-gvfs-cdda-readahead/revision-369-20261218-final/e2e-virtual-drive/README.md`.

Two defects met on the way are registered: X14 (libcdio's FreeBSD driver loses tracks of a disc numbered above 1)
and the leak X10, now measured.

## 3. Two candidate commits for libcdio, each separate from the fix

Both are finished and tested; whether the pull request carries one, two or three commits is the owner's decision.

| Commit | What | Why separate | Tested |
|---|---|---|---|
| the fix | compare with the disc's first and last track numbers; BIN/CUE test | — | Linux (autotools, Meson, sanitizers), FreeBSD, NetBSD, MinGW/Wine |
| candidate: a test with a small driver | `test/driver/track.c` reports any first track and count; checks every track 0…255 on five numberings | touches the test's include path to reach a private header; a maintainer may prefer it another way | fails without the guard line (eight lines), passes with it; autotools and Meson |
| candidate: subtract as unsigned | one line at the end of the function | an older defect, not caused by the fix | overflow reports 314 → 0 on the grid; every return value unchanged |

My recommendation: all three in one pull request, in this order, so that each can be taken or dropped. The test of
the three commits together, one by one, is running as this is written; its result is appended below.

## 4. libcdio: the texts as they stand

### 4.1 Commit message of the fix

    cdio_get_track_sec_count: use the disc's track numbers, not their count

    cdio_get_track_sec_count() compares the track number with the number of
    tracks, so it is only right for a disc whose first track is 1. The
    first track number need not be 1; a CUE sheet may start at any track
    number.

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

    Say in the doc comment that the first track need not be 1.

    test/driver/bincue.c checks the sector count of every track of sheets
    that start at track 1, 2, 5 and 97, and that the track numbers next to
    them have none.

    Found through gvfs's audio-CD backend, which takes track durations
    from this function for every track but the last.

### 4.2 Pull-request text (for three commits; the two marked paragraphs go if their commit goes)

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
> The 600 came with a790e8c2, which takes the track numbered as the count for the last track; 2.1.1 and 2.2.0
> return 300, 150, 0 there.
>
> The first commit compares with the disc's first and last track numbers and uses the lead-out for the actual last
> track. It preserves the rejection of track 0 and explicitly rejects track numbers above 99: several back ends
> take track numbers from the drive without validating their range. `test/driver/bincue.c` gets a check for sheets
> starting at track 1, 2, 5 and 97; it fails without the fix and passes with it. `cdio_guess_cd_type()`, the other
> caller, now recognises an ISO 9660 data track on such a disc; nothing changes for discs numbered from 1.
>
> *(second commit)* The image drivers never report a track number outside 1 to 99, so the BIN/CUE check cannot
> tell whether that rejection works. The second commit adds a small driver to `test/driver/track.c` for it. It
> includes `cdio_private.h`; if you would rather have that done differently, or not at all, the commit can be
> dropped.
>
> *(third commit)* The third commit is independent of the other two: the function's final subtraction is done on
> a signed type and overflows for a negative start with a large next start, which the FreeBSD driver (32-bit
> values from the drive) and the cdrdao image driver (a wrapping sum) can both supply. UBSan reports it; the
> returned bits do not change.
>
> Tested with the autotools tests and `meson test` on Linux (also in ASan and UBSan builds), on FreeBSD 15.1 and
> NetBSD 11.1 in QEMU (NetBSD: autotools only), and `bincue` cross-built with MinGW under Wine. Found through
> gvfs's audio-CD backend ([GNOME/gvfs!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369)), which
> takes track durations from this function for every track but the last. I have no physical disc numbered above
> 1; this is tested with BIN/CUE images and with drivers that report chosen numbers.
>
> Not changed here, seen while testing: for the same images `cd-info` prints a different CDDB disc id for each
> numbering (`cddb_discid()` in `src/cddb.c` starts at track 1); on a disc with a data track its session and
> ISO 9660 lines are missing when the first track is above 1; and the FreeBSD driver's table-of-contents loop
> runs the track number up to the track count, so it loses entries on such a disc.

## 5. gvfs: the texts as they stand

The four replies are unchanged from the round-8 page (its section 3.1), except the reply on Track 0, whose last
sentence gains what the virtual drive showed:

> Done: `query_info` now answers for `Track 0.wav` when there is an initial pregap before an audio first track (a
> regular `audio/x-wav` file with its size, no track metadata). It is still not listed. `has_pregap()` now also
> requires the first track to be audio: libcdio-paranoia reports a Track 0 range for a data first track that
> starts above sector 0 too, and opening it returned those data sectors as a WAV stream from a BIN/CUE image and
> hung on a virtual drive.

The comment with the push:

> Sorry for the late reply; I missed the notification. Pushed two commits, rebased on master: the leak fixes, and
> the change itself with the points above. Master with them builds with its current dependencies. On my 13-track
> disc (no initial pregap), with the two commits on Ubuntu's gvfs 1.54.4, the invalid names are refused at once and
> the PCM of all 13 tracks matches direct cd-paranoia reads. Track 0 and discs numbered above 1 I can only test
> without a physical disc: with BIN/CUE images, and with gvfsd-cdda mounted on a CDemu virtual drive in a VM. There
> `gio info` then `gio cat` of `Track 0.wav` gives the pregap with a matching size, a disc numbered 5 to 7 lists
> and reads, and Track 0 is refused when the first track is data.

The update to the merge-request description, appended under the existing text (the existing text stays):

> **Update, revision of December 2026** (after the second review)
>
> - Two commits now: the leak fixes on failure paths first, then this change.
> - `Track 0.wav` (the hidden pregap) is kept: it opens when the disc has an initial pregap before an audio first
>   track, `query_info` answers for it, and it is not listed. On a disc without such a pregap it is refused.
> - Track numbers are parsed strictly (digits only, 0 to 99), and the sector range of a track is looked up once
>   per open or query.
> - Track durations come from `cdio_get_track_sec_count()` for every track but the last; that function is wrong
>   for discs numbered above 1, which is reported to libcdio with a fix: <link>.
> - Tested as in the comment of the push.

Before this is posted, the sentences of the existing description are to be read against the new results once
more; one of them (that master reads tracks of a disc numbered above 1 when opened by name) is being run on the
virtual drive as this is written, and its result is appended below.

## 6. What stays untested, with the reason

- A physical disc numbered above 1, with a pregap, or with a data first track: none at hand.
- A physical drive on FreeBSD; the Solaris, AIX, OS X and Windows drive back ends: read, not run.
- NetBSD with Meson (could not be installed in the guest); the full suite under Wine.
- gvfs master's leak paths for a track above the range: master's daemon hangs there and writes no report.

## 7. Results appended after this page was first saved

### 7.1 The three libcdio commits, each checked out and tested exactly

Branch of three commits on libcdio main `643d9b5b`
(`contributions/X5-libcdio-track-sec-count-first-track/patch-r10-three-commits/`):

| Commit | Tree | autotools `make check` (configured as the project does) | Meson |
|---|---|---|---|
| `531acbba` the fix | `f35be81f` | exit 0; driver tests 16: 9 pass, 7 skip, 0 fail; `bincue`, `track` pass | 43 ok, 1 expected fail, 13 skipped; both ok |
| `dde3a53c` the test with a small driver | `89e2d137` | the same | the same |
| `57c0f75d` subtract as unsigned (before its test case was added) | `12ae8afa` | the same | the same |

The first commit's tree differs from the tree all earlier tests ran on in one comment word ("an" → "and").
Sanitizer build of the third commit, grid of 13,824 cases in four variants and the 27 images
(`round9-checks/three-commits-sanitizer-grid.txt`): 0 answers outside the disc's tracks, 0 memory reports, 0
overflow reports (314 before, in each of the two variants with extreme start values), every return value equal to
the fix alone.

**Can a test protect the third commit? Yes, in the project's own CI.** One more case for the small driver (track
1 at sector −1, the next at the largest value; expected 2,147,483,648 sectors), built with the flags of the
project's `clang-ubsan` workflow, which make an overflow report fatal:

| Build | third commit's change reverted | with it |
|---|---|---|
| clang, the workflow's flags | `make check` exit 2, `track` fails with the overflow report | exit 0, `track` passes |
| gcc, no sanitizer | passes | passes (the returned bits are the same) |

The case is folded into the third commit, which is now `9f58f143` (tree `6715c155`); a last run of that exact
tree is appended in 7.3.

### 7.2 gvfs: the sentence about master and discs numbered above 1, run on the virtual drive

`contributions/X1-gvfs-cdda-readahead/revision-369-20261218-final/e2e-virtual-drive/open-by-name-table.txt`.
Discs numbered 5 to 7, tracks opened by name:

| Build | listing | `gio info` of Track 5, 6, 7 | `gio cat` of Track 5, 6, 7 |
|---|---|---|---|
| upstream master | empty | refused | the right audio |
| the pushed commit | 5, 6, 7 | answers, size = bytes read | the right audio |
| the final revision | 5, 6, 7 | answers, size = bytes read | the right audio |

On master, `Track 2.wav` and `Track 3.wav` of such a disc (numbers within the count, not tracks of the disc) hang.

So the existing description's sentence holds only in a narrow sense: master returns the audio when the track is
opened by name without asking for file information first; it lists nothing and refuses file information. A file
manager shows such a disc as empty on master. One bullet is added to the description's update for this:

> - On a disc numbered above 1, master lists no tracks and refuses file information for them, though it reads one
>   opened by name. With this change such a disc lists and reads normally (tested on a virtual drive; I have no
>   such disc).

### 7.3 The amended third commit, its exact tree

`9f58f143` (tree `6715c155`) is identical, by tree id and by an empty diff, to the tree of the clang and gcc
pairs of 7.1. Checked out exactly: `make check` exit 0 (driver tests 16: 9 pass, 7 skip, 0 fail; `bincue` and
`track` pass); Meson 43 ok, 1 expected fail, 13 skipped, both ok. The library code is that of `57c0f75d`, so its
sanitizer grid stands; the grid was not run again on this commit.

So the branch for the pull request is `531acbba`, `dde3a53c`, `9f58f143` on libcdio main `643d9b5b`. In the
pull-request text of section 4.2, the third commit's paragraph gains: "It adds a case to the second commit's
test, which fails without the change in the clang-ubsan job and passes with it."
