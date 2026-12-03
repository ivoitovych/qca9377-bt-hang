# Task 3: list Track 0 (hidden track one audio) in gvfs's cdda backend (X6)

Worked in a private scratch area (raw logs kept privately). Nothing posted. Labels: measured = run here; read = read in a
source; judgment = my choice, no authority found.

## The patch

`patches/gvfs-x6/0001-cdda-List-hidden-track-one-audio-as-Track-0.patch`: one commit, on the
!369 branch `cdda-refuse-invalid-tracks` (`5b722652`), 39 insertions, 9 deletions in `daemon/gvfsbackendcdda.c`.
Branch `x6-list-track0` in `gvfs/`. Built (only the cdda backend, ubuntu:26.04, X1's build script): 0 warnings
(`logs/build-x6/`).

**Does it apply on master?** No. It uses !369's `has_pregap()`, `get_track_range()` and the offset-from-first lookup;
cherry-picking it on GNOME master `926dd3cd` conflicts (measured). It depends on !369.
**On top of task 2's patch B as well:** the last hunk of `set_info_for_track()` conflicts textually (both touch
the duration). `patches/gvfs-x6-on-top-of-task2-B/` is the resolved version (B already sets the duration of every
track from its sectors, so the X6 version drops its own duration line); it is the same commit otherwise
(branch `x6-on-p369B`). Tested both ways below.

## Design (read the code; sources below)

1. **What libcdio calls a pregap.** libcdio reports sectors as LSN = LBA - 150, so the standard two seconds before
   track 1 are not a pregap: `cdda_track_firstsector(0)` fails with 402 ("no initial pregap") when track 1 starts at
   LSN 0 (read, `toc.c`; measured: images pg0 have no Track 0 range, pg2 has sectors 0 to 149). So "the normal 2 s
   pregap" is already excluded; what libcdio reports is extra. The existing `has_pregap()` says exactly that.
2. **When to list.** `has_hidden_track()` = `has_pregap()` and valid track numbers (as before) **and** the first track
   is an audio track **and** the pregap is at least 5 s (375 sectors). Then `Track 0.wav` is listed first and
   `do_query_info()` accepts it; otherwise listing and query_info are as in !369.
3. **Floor of 5 s (judgment).** I found no published number. Facts that bound it: Red Book discs have the standard
   2 s that libcdio hides; extra pregaps of 32 to 37 frames and of 2 s (150 frames) occur and are silence (the X1
   research, `reviews/2026-12-02T0002Z-...`; not checked by me); real hidden tracks are songs, so longer. whipper,
   which rips hidden track one audio, has no length floor: it takes the audio when the first track has an index 0
   (`whipper/common/program.py` `getHTOA()`, read: start = index 0, stop = index 1 minus 1) and drops the file
   afterwards if it is digital silence (`whipper/command/cd.py`, read: "HTOA discarded, contains digital silence").
   A file manager cannot rip and test first, so a floor stands in for that check: 5 s is above the common silent
   pregaps (up to 2 s), short enough not to lose a short hidden recording. It is one `#define`
   (`CDDA_MIN_HIDDEN_TRACK_SECTORS`) if the maintainers prefer another. Wikipedia ("Hidden track", "Compact Disc
   Digital Audio", read) describes the pregap/index 0 mechanism, with the known examples at around five minutes, but
   gives no threshold.
4. **Data first disc.** Not listed and refused by query_info: the pregap before a data first track belongs to the
   data track, and CD-i Ready discs put data there (X1 research). `has_hidden_track()` checks
   `cdio_cddap_track_audiop(first track)`. Typed `gio cat 'Track 0.wav'` keeps its !369 behaviour (works whenever
   `has_pregap()` holds): nothing that works is taken away. Measured: opening Track 0 over a data pregap returned the
   right sectors on a disc numbered 1 and did **not return within 40 s** on a disc numbered 11 (all four sources, i.e.
   existing behaviour, not caused by X6); it is why the harness opens Track 0 last.
5. **Name.** `Track 0.wav`, because the name parser maps it to track 0; it sorts before `Track 1.wav` and does not
   read as the first song.
6. **Size and duration.** Same as other tracks: header + sectors from `cdio_cddap_track_firstsector/lastsector(0)`;
   duration = sectors / 75 (set explicitly for track 0, since the CD-Text list has no entry for it).
7. **Metadata.** None: libcdio's CD-Text index 0 is the album (the backend already uses it for the folder), so Track 0
   gets no title or artist. The metadata lookup now skips numbers below the first track.
8. **Numbering.** Works with discs numbered from 1 or above (the listing loop goes 0, then first..last).
9. **Open question for the operator:** whether a file manager should show a 5 s to a few seconds mostly silent file;
   the floor can be raised.

## Measurements (BIN/CUE images, the backend's own functions, `ubuntu:24.04` containers, `--cpus 2`)

Harness: `t/gvfs-cdda-hidden-test.py` (new, from X1's image test; `do_enumerate()`, `do_query_info()`,
`do_open_for_read()`, `do_read()` compiled from each source file, libcdio's image driver). Images
(`tmp/make-hidden-images.py`, deleted at the end): `pgS_nF` = S seconds of pregap (INDEX 00 at 0) before audio
track F, tracks of 4 s and 3 s; `dfS_nF` = track F is a 4 s data track, then two audio tracks of 3 s; S in
0, 2, 4, 5, 60 (df: 0, 60), F in 1, 11. Libraries: stock (Ubuntu 24.04 libcdio 2.1.0, libcdio-paranoia 10.2+2.0.1)
and master (libcdio 09b62abc, libcdio-paranoia 4ca4784e), `logs/hidden-stock`, `logs/hidden-master`.
Sources: master = GNOME master; !369; !369 + X6; !369 + task 2 B + X6.
Cell: Track 0 listed or not / query_info / opening Track 0 and comparing the PCM with the image at the sectors the
handle reports. Full tables: `table-track0.md` in each log directory; raw: `all-hidden.log`.

| image | master | !369 | !369 + X6 (also !369 + B + X6) |
|---|---|---|---|
| no pregap (pg0, df0), F = 1 or 11 | not listed, refused, no pregap | same | same |
| 2 s pregap (pg2), F = 1, 11 | not listed, refused, opens sectors 0-149 IDENTICAL | same | **same: not listed**, refused, opens IDENTICAL |
| 4 s pregap (pg4), F = 1, 11 | not listed, refused, 0-299 IDENTICAL | same | **not listed** (below 5 s), refused, IDENTICAL |
| 5 s pregap (pg5), F = 1, 11 | not listed, refused, 0-374 IDENTICAL | same | **listed**, 882114 bytes, 5 s, 0-374 IDENTICAL |
| 60 s HTOA (pg60), F = 1, 11 | not listed, refused, 0-4499 IDENTICAL | same | **listed**, 10584114 bytes, 60 s, 0-4499 IDENTICAL |
| data first, 60 s pregap (df60), F = 1 | not listed, refused, 0-4499 IDENTICAL | same | not listed, refused, IDENTICAL (unchanged) |
| data first, 60 s pregap (df60), F = 11 | not listed, refused, open does not return | same | unchanged (open does not return) |

- "opens ... IDENTICAL" = opening Track 0 returned exactly the pregap sectors (0 to start - 1), byte for byte: 36 of 36
  Track 0 opens on each library set (4 sources x 9 images with a pregap that open; the tenth, df60 F = 11, times out
  in each source), and 0 DIFFERENT anywhere in both logs (all track opens too).
- Header size: 114 bytes with the stock libraries, 118 with master's (the size column differs by 4; same files).
- With F = 11 on !369 + X6 alone (no task 2) the audio tracks' durations are 0, 3 s (the X5 finding); with B they are
  4 s, 3 s (`logs/hidden-*/all-hidden.log`, source p369BX6). Track 0's duration is right in both.
- Listing example, !369 + X6, pg60_n11: `Track 0.wav (10584114) Track 11.wav (705714) Track 12.wav (529314)`.
- master and !369 never list Track 0 or answer query_info for it, as the X6 entry says.

### An earlier artefact, kept as evidence

The first runs (`logs/*-superseded-*`) used images of seeded random bytes and showed DIFFERENT for many cases, "no
image sector equal" (`logs/hidden-diag/`). Cause: libcdio-paranoia guesses the drive's byte order by an FFT vote over the
data, and for random noise it guessed big-endian and byte-swapped every read, on every source (master too). Tone-based
images give the right guess, and all comparisons are IDENTICAL. Unrelated to X6, but a note for any future image test:
do not use random bytes as audio.

## Not done

- No real HTOA disc or drive (Blur, *Think Tank* is the known example); drives that return silence or errors for the
  pregap are not modelled. `cdio_cddap_track_audiop(first)` comes from the TOC control bits only.
- No silence detection and no "is the data in the pregap audio" check beyond the first track's flag.
- No `gio` run, no daemon, no GUI.
- The CI of gvfs was not run.
