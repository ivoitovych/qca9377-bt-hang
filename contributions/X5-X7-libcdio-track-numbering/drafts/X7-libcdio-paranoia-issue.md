# Issue draft for libcdio-paranoia (X7)

Title: FixupTOC() passes disc_toc[] indices to cdio_get_track_format(), wrong when the first track is not 1

`FixupTOC()` (`lib/cdda_interface/common_interface.c`) looks for the audio track before the
data track of a CD-Extra disc with `cdio_get_track_format(d->p_cdio, j+1)` and `(…, j)`, where
`j` indexes `disc_toc[]`. That is the track number only on a disc numbered from 1.
`cddap_readtoc()` stores the real numbers in `disc_toc[].bTrack`, and
`cdda_track_firstsector()` and `cdda_track_lastsector()` already map numbers to indices with
`cdio_get_first_track_num()`.

On a CD-Extra disc numbered from 11 (audio 11 and 12, data 13), libcdio has no track 3 or 4, so
the test fails, `audio_last_sector` stays `CDIO_INVALID_LSN`, and the last audio track then runs
to the start of the data track, through the second session's lead-out, lead-in and pregap
(11400 sectors in the test disc).

The line is unchanged since the 2011 import; Debian 10.2+2.0.1-1 (Ubuntu 24.04's base) has it.

Reproduction: the image drivers cannot report a last session, so a BIN/CUE image does not reach
this code. The test compiles `common_interface.c` with fakes for the two libcdio calls and
checks `audio_last_sector` for the same disc numbered from 1 (passes) and from 11 (fails before
the fix).

Fix: use `d->disc_toc[j].bTrack` and `d->disc_toc[j-1].bTrack`. Patch with the test follows.
