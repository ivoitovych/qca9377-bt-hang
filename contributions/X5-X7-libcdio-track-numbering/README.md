# X5 and X7: libcdio and libcdio-paranoia mistake a track number for a table position

Found during the gvfs !369 work (`docs/issues.md`, X5 and X7). Written and tested 2026-12-03 in containers. Nothing
is filed or sent. The bug reports and the patches are the operator's to file.

## X5: libcdio, `cdio_get_track_sec_count()` (0 s track durations)

- **Defect:** the function checks its track number against the track count instead of the first and last track
  numbers.
  - On a disc numbered 11–13 or 5–7 every track gets 0 sectors.
  - On a disc numbered 2–4, the last track gets 0.
  - From libcdio 2.3.0 (`a790e8c2`, libcdio PR 34, which named gvfs issue 812) a track whose number equals the track
    count runs to the lead-out, so its length is wrong.
- **Upstream (GitHub `libcdio/libcdio`, master `09b62abc0e3c`):** not fixed, no open issue or PR. PR 115 fixes only the
  BIN/CUE driver's own count.
- **Measured** (Ubuntu 24.04 containers, BIN/CUE images with 10, 20 and 30 s tracks):

  | numbering | Ubuntu 24.04 (2.1.0) | master |
  |---|---|---|
  | 1–3 (control) | right | right |
  | 11–13, also with a data track first | 0, 0, 0 | 0, 0, 0 |
  | 5–7 | 0, 0, 0 | 0, 0, 0 |
  | 2–4 | 750, 1500, 0 | 750, 3750, 0 |

  A data track first does not matter on its own; the numbering does.
- **User impact:** gvfs's cdda backend takes each track's duration from this function (for all but the last track in
  its current code). File managers and players show 0 s for discs numbered above 1, which is common on discs 2+ of a
  set.
- **Fix** (`libcdio/0001-…patch`): compare with the first and last track numbers, and let the last track number run to
  the lead-out. Regression test `test/driver/track.c` writes small BIN/CUE images (numbered 1, 11 and 2, and
  data-first from 11) and checks every count.
- **`make check`:** master 38 PASS, 14 SKIP, 1 XFAIL. With the new test and no fix, `track` fails (8 wrong counts).
  With the fix, 38 PASS, 14 SKIP, 1 XFAIL.
- **Also affected, by reading:** `_cdio_read_block()` in `cd_types.c` uses the same call, so disc-type detection on
  such discs may skip block reads. Not tested.

## X7: libcdio-paranoia, `FixupTOC()` (CD-Extra discs numbered above 1)

- **Defect:** `FixupTOC()` passes table positions where libcdio expects track numbers. On a multi-session disc
  numbered from 11, `audio_last_sector` stays `CDIO_INVALID_LSN`, so the last audio track would run on through lead-out,
  lead-in and pregap (inferred from the source).
- **Upstream (GitHub `libcdio/libcdio-paranoia`, master `4ca4784e58bf`):** these lines are unchanged since the 2011
  import, and there is no issue or PR.
- **Measured:** BIN/CUE drivers cannot reach this code (no last-session support), so the test compiles
  `common_interface.c` with fakes for the two libcdio calls, describing an audio, audio, data disc with a second
  session.
  - Numbered from 1: right.
  - Numbered from 11: `audio_last_sector` = -45301 instead of 49999, both on master and on Ubuntu 24.04's source.
  - No real two-session disc was tested.
- **Fix** (`libcdio-paranoia/0001-…patch`): use `disc_toc[j].bTrack` and `[j-1].bTrack`, reindented to the project's
  clang-format rule (checked with clang-format 18.1.3). New test `test/cdda_interface/fixup_toc.c`.
- **`make check`:** master 5 PASS, 4 SKIP. With the new test and no fix, `fixup_toc` fails. With the fix, 6 PASS,
  4 SKIP.
- **User impact:** only rippers and players reading a CD-Extra disc numbered above 1 through libcdio-paranoia. Rare.

## Drafts

`drafts/X5-libcdio-issue.md` and `drafts/X7-libcdio-paranoia-issue.md`: issue texts for the operator to read and,
if he wants, file in his own words.

## Limits

- No real disc or drive was used.
- libcdio 2.2.0 (Ubuntu 26.04) was not run.
- The gvfs side (durations from sector positions) is untouched.
- The patches carry no Signed-off-by; the operator adds his own if the project asks for one.
- Raw logs and the image-generating scripts are kept privately with SHA256SUMS.
