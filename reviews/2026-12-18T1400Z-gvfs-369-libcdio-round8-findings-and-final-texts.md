# gvfs !369 and libcdio, round 8: findings, checks and the texts as they now stand

Six outside reviewers (1, 2, 3, 6, 8, 9; reviewer 7 was not available) answered the request
`2026-12-18T1101Z-gvfs-369-and-libcdio-final-revision-round8-selfcontained.md`. Their full texts are kept privately.
They are opinions we weighed; where we follow one, the reason is given. Nothing is pushed, posted or opened.

## 1. Verdicts

| | gvfs commit 1 | gvfs commit 2 | libcdio commit | Texts |
|---|---|---|---|---|
| Reviewer 1 | push as is | push as is | open as is | post as is |
| Reviewer 2 | push as is | push as is | open after minor changes | minor edits |
| Reviewer 3 | push as is | push as is | open after one message edit | small edits |
| Reviewer 6 | push as is | push as is | open as is | two small changes |
| Reviewer 8 | push as is | push as is | open as is | small edits |
| Reviewer 9 | push as is | push as is | open as is | edits to two texts |

**No reviewer found a code defect in any of the three commits.** All six agree that the two changes folded in
after round 7 are right and belong in this merge request. Three say in so many words: no further round; the next
review worth having is the maintainer's.

## 2. Findings, and what we did with each

| # | Finding | Who | Decision |
|---|---|---|---|
| 1 | The condition "audio first track" does not prove that the pregap holds audio: on a **CD-i Ready** disc the first track is audio and the long pause before it holds program data. The table of contents cannot tell that from hidden audio | 2, 6, 9 | **Recorded as a known limit, not changed.** It is what master does today, and our texts do not claim otherwise. The comment above `has_pregap()` no longer says the disc "has" a pregap only when the first track is audio; it says when Track 0 is accepted (finding 2) |
| 2 | The `has_pregap()` comment mixes "a pregap exists" with "gvfs offers it" | 2, 9 | **Adopted** (comment only) |
| 3 | Commit message: "those sectors were readable as audio" could be read as "they held audio"; "fail with an error naming libcdio" holds for open only | 2, 9 | **Adopted:** "those data sectors were returned as a WAV stream"; "when a track is opened" |
| 4 | Layout B (a data track after a pregap) is not image-only: a CD-R burned from such a sheet has it | 6 | Noted; our texts say "in a BIN/CUE image", which stays true |
| 5 | libcdio message: "2.2.0 and earlier" claims more history than was checked | 3 | **Adopted:** "2.1.1 and 2.2.0" |
| 6 | libcdio test: add a sheet ending at track 99 (the case the rewrite of 2025 was for), and check the number below the first one also for the sheet starting at 1 (track 0) | 2, 8, 9 | **Adopted:** the test now runs sheets starting at 1, 2, 5 and 97; rerun under both build systems (section 4) |
| 7 | libcdio test: a clearer failure message | 8 | **Adopted** |
| 8 | libcdio: add range sanity checks on what the driver reports (first below 1, last above 99) | 2 (asks), 9 (would not) | ~~Not adopted. No driver was shown to report such values, and the function still refuses any number outside the reported range.~~ **Wrong, corrected 2026-12-19, section 6.1:** measured; a per-track guard adopted |
| 9 | libcdio test: call the new check on its own line, not inside the existing chain | 2 (asks), 9 (the chain is the local style) | Not adopted; the file's style is kept |
| 10 | libcdio pull-request text: `GNOME/gvfs!369` does not link on GitHub | 6, 8 | **Adopted:** the full address |
| 11 | libcdio pull-request text: say that `make check` ends with a documentation-build error on every tree | 2, 9 | **Adopted** |
| 12 | libcdio pull-request text: the paragraph on other loops that count from 1 | keep: 1, 6; leave out: 2, 3, 8, 9 | ~~Left out.~~ **Decided by experiment 2026-12-19, section 6.2:** two of the loops give wrong output; one sentence in the text, and their own registration |
| 13 | gvfs texts: say that the real-disc run used these changes on Ubuntu's gvfs 1.54.4, not the master build; say "PCM" for what was compared | 2, 8, 9 | **Adopted.** Checked: the comparison script hashes the audio data of each file with the header ignored |
| 14 | gvfs reply on Track 0: put "audio first track" in its first sentence; shorter | 3, 9 (first sentence), 6 (shorter) | **Adopted** |
| 15 | gvfs reply on libcdio: no "last year" | 8 | **Adopted** |
| 16 | Possible later: one helper for the eight lines that open and file info now share; a CD-R burned from the audio-pregap sheet would give a real Track 0 test through the mounted file system | 6 | Not now; both noted |
| 17 | Our page said the real-disc run was "this exact code" | 9 | True of the two commits; the surrounding gvfs was Ubuntu's 1.54.4. Said so in the texts |

## 3. The texts as they now stand (drafts)

### 3.1 gvfs, replies to the four review notes

On `has_pregap()`:

> Done: `has_pregap()` takes the first and last sector, and `do_open_for_read()` looks them up once.
> `do_query_info()` does the same now and passes them to `set_info_for_track()`.

On Track 0:

> Done: `query_info` now answers for `Track 0.wav` when there is an initial pregap before an audio first track (a
> regular `audio/x-wav` file with its size, no track metadata). It is still not listed. `has_pregap()` now also
> requires the first track to be audio: libcdio-paranoia reports a Track 0 range for a data first track that
> starts above sector 0 too, and in a BIN/CUE image like that those data sectors were returned as a WAV stream.

On the libcdio report:

> Reported with a fix and a test: <link to the libcdio pull request>. The function compares the track number with
> the track count, also when it decides which track is the last.

On the separate leak commit:

> Done: the leak fixes are the first commit now. While splitting I found one more of the same kind, the busy
> error in `do_unmount()`, and added it there.

### 3.2 gvfs, the comment with the push

> Sorry for the late reply; I missed the notification. Pushed two commits, rebased on master: the leak fixes, and
> the change itself with the points above. Master with them builds with its current dependencies. On my 13-track
> disc (no initial pregap), with the two commits on Ubuntu's gvfs 1.54.4, the invalid names are refused at once and
> the PCM of all 13 tracks matches direct cd-paranoia reads. Track 0 and discs numbered above 1 are tested on
> simulated drives and BIN/CUE images only; there the output differs from the previous push in the file-info
> answers for `Track 0.wav` and `Track 00.wav` on a disc with a pregap, and in Track 0 being refused when the first
> track is data.

### 3.3 libcdio, the pull request

Title: the commit's subject. Body:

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
> The change compares with the disc's first and last track numbers and uses the lead-out for the actual last
> track. `test/driver/bincue.c` gets a check for sheets starting at track 1, 2, 5 and 97; it fails without the fix
> and passes with it, under the autotools driver tests and under `meson test`, on Linux. (`make check` as a whole
> ends with a documentation-build error here, the same with and without the change.)
>
> Found through gvfs's audio-CD backend
> ([GNOME/gvfs!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369)), which takes track durations from
> this function for every track but the last. I have no physical disc numbered above 1; this is tested with
> BIN/CUE images.

## 4. Checks made after the changes of section 2

- **libcdio, the amended patch file** applies to a fresh checkout of main (`b4d38cf1`, unmoved) with `git am`; its
  library part is byte-identical to the one reviewed. Autotools driver tests: 9 pass on main and with the patch,
  `bincue` fails with only the test applied. Meson: 41 pass, 14 skipped, 1 expected failure on main and with the
  patch; `bincue` fails with only the test. With only the test, the failure lines are the five of before and three
  more: tracks 97, 98 and 99 of tracks 97 to 99 have 0 sectors.
- **gvfs, final commits `1dc3993b` and `c1ed15b9`:** against the commit the reviewers saw, only the four comment
  lines above `has_pregap()` differ; builds with `--werror`, no warning; 70 of 70 matrix blocks, 12 of 12 Track 0
  cases and 6 of 6 images identical to the run before the comment change.
- The backend on the laptop was built before the comment change; its code is the same.

## 6. Correction, 2026-12-19: two decisions of section 2 rested on votes, not on data

The owner, on reading this page: a doubt or a disagreement between reviewers is settled by research and
experiment, not by the balance of votes and not by "no case was shown". Two rows above were decided the wrong way.

### 6.1 Row 8, the range guard in libcdio: declined with "no driver was shown to report such values"

That sentence was false and unmeasured. What reading and experiment show (details and raw output:
`contributions/X5-libcdio-track-sec-count-first-track/guard-study/`):

- **Reading every driver:** the Linux and the image drivers validate track numbers (1 to 99, consecutive). The
  FreeBSD, NetBSD, Solaris, AIX and two of the Windows back ends take the first and last track number from the
  drive without validating them. (Read, not run.)
- **Experiment:** a fake driver reporting any first track F and count N, every requested track 0 to 255, 13,824
  combinations, under AddressSanitizer and UBSan, on four builds:

  | | old code | our fix as reviewed | + the reviewer's guard | + a per-track guard |
  |---|---|---|---|---|
  | answers for a track outside 1 to 99 or outside the driver's range | 1,075 | 603 | 0 | 0 |
  | of these, where the old code refused and the fix answered | — | **598** (track 0 when F = 0: 4; tracks 100 and up: 594) | 0 | 0 |
  | out-of-bounds reads with a driver that indexes without checking | **1,372** | 0 | 0 | 0 |
  | valid tracks (1 to 99, inside the driver's range) refused although the fix answered them | — | — | **503** | 0 |

- **So:** our fix did lose a refusal the old code had; the reviewer was right about that. His guard restores it
  but also refuses whole discs whose reported numbers look odd. A one-line guard on the requested track
  (`u_track < CDIO_CD_MIN_TRACK_NO || u_track > CDIO_CD_MAX_TRACKS`) restores exactly what was lost and nothing
  more.
- **Reachability:** through image files, not at all (of 27 crafted images the 15 with bad numbering are refused by
  the drivers; no sanitizer report on any build). Through a real drive on the systems whose back ends do not
  validate: possible by reading, not run.
- **Decision, from the data:** the per-track guard is in the commit. Rerun on libcdio's current head (`04eff54b`):
  the patch applies; autotools driver tests 9 pass, Meson 41 pass, `bincue` fails with only the test applied
  (eight lines); the grid and the 27 images give the numbers of the last column.

### 6.2 Row 12, the other loops that count from 1: left out of the pull-request text on a 4 to 2 count

Tested instead, with libcdio's own `cd-info` on the same layout numbered 1 to 3, 2 to 4 and 5 to 7 (CDDB pointed at
a closed local port; no outside contact), on sanitizer builds, with and without our patch (identical output):

| Loop | Reached | Observed |
|---|---|---|
| `cddb_discid()` in `src/cddb.c` | yes | **a wrong disc id:** `10000c03` for tracks 1 to 3 (the value computed by hand), `08000e03` for 2 to 4, `00000e03` for 5 to 7; the same with a ten times longer image (`10007803`, `08007a03`, `00007a03`) |
| the data-track loop in `src/cd-info.c` | yes, on a disc with a data track | **output lost:** the "session #2 starts at track …" and "ISO 9660 …" lines print for 1 to 3 and are missing for 2 to 4 and 5 to 7 |
| the two loops in `src/cdinfo-linux.c` | no | that program is not built by the project and needs a real device |

So two of the loops are real defects with visible effects, separate from this function. **Decision, from the
data:** the pull-request text names them in one sentence with the observed effect, and they are registered here
for a fix of their own.

### 6.3 What stays as decided, and why

- Row 9 (the new test on its own line): nothing measurable; any failing check in that chain already fails the test.
- Row 1 (CD-i Ready): recorded on three reviewers' word and their sources; **not verified by us**, no such disc
  here. It is stated as unverified.

### 6.4 The libcdio pull-request text, replacing section 3.3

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
> The change compares with the disc's first and last track numbers and uses the lead-out for the actual last
> track. It keeps refusing track 0 and numbers above 99 whatever the driver reports: the old comparison with the
> count refused track 0, and several back ends pass the drive's first and last track numbers on unchecked.
> `test/driver/bincue.c` gets a check for sheets starting at track 1, 2, 5 and 97; it fails without the fix and
> passes with it, under the autotools driver tests and under `meson test`, on Linux. (`make check` as a whole ends
> with a documentation-build error here, the same with and without the change.)
>
> Found through gvfs's audio-CD backend
> ([GNOME/gvfs!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369)), which takes track durations from
> this function for every track but the last. I have no physical disc numbered above 1; this is tested with
> BIN/CUE images.
>
> Not changed here, seen while testing: for the same images `cd-info` prints a different CDDB disc id for each
> numbering (`cddb_discid()` in `src/cddb.c` starts at track 1), and on a disc with a data track its session and
> ISO 9660 lines are missing when the first track is above 1.

## 5. Order of the remaining steps (all the owner's)

1. Open the libcdio pull request (a fork, a branch with the one commit, the text of 3.3).
2. Push the two rebased gvfs commits; post the four replies with the pull request's link, and the push comment;
   append the update section to the merge request's description.
