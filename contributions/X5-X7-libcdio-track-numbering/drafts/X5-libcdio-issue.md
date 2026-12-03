# Issue draft for libcdio (X5)

Title: cdio_get_track_sec_count() returns 0 or a wrong count when the first track is not 1

`cdio_get_track_sec_count()` compares its track argument with the number of tracks
(`cdio_get_num_tracks()`), and since a790e8c2 (2.3.0, PR 34) takes the track whose number equals
that count as the last track. The other track functions use the disc's own numbers, from
`cdio_get_first_track_num()` to `cdio_get_last_track_num()`, and a disc need not start at 1
(a later disc of a multi-disc set may continue the numbering; image drivers accept CUE sheets
and TOC files from 1 to 99).

Reproduction: BIN/CUE images of three audio tracks of 10, 20 and 30 s (750, 1500 and 2250 sectors),
numbered 1 to 3, 11 to 13 and 2 to 4. A small program prints `cdio_get_track_sec_count()` for every
track from `cdio_get_first_track_num()` to `cdio_get_last_track_num()`.

| numbering | track | expected | 2.1.0 (Ubuntu 24.04) | master (09b62abc) |
|---|---|---|---|---|
| 1 to 3   | 1, 2, 3 | 750, 1500, 2250 | right | right |
| 11 to 13 | 11, 12, 13 | 750, 1500, 2250 | 0, 0, 0 | 0, 0, 0 |
| 2 to 4   | 2, 3, 4 | 750, 1500, 2250 | 750, 1500, 0 | 750, **3750**, 0 |

(3750 is track 3 running to the lead-out, since 3 is the track count.)

Effect: programs that show durations from it show 0 s for the affected tracks. gvfs's cdda backend
does, so file managers and players show 0 s for such discs' tracks (gvfs issue 812 is the
related report for the last track). `cdio_guess_cd_type()` reads blocks through the same call
(`_cdio_read_block()` in `cd_types.c` skips a block when the count is smaller than the block number),
so its result for such discs may be affected as well (read in the source, not tested).

Fix: compare with the first and last track numbers, and take the last track number as the one that
runs to the lead-out. Patch with a regression test in `test/driver/track.c` follows.
