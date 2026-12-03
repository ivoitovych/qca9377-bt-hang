# Task 2: gvfs track durations independent of cdio_get_track_sec_count() (X5, gvfs side)

> **Copied into the project 2026-12-03.** Path mapping:
> - `patches/gvfs/` here = `patch-B/`;
> - `patches/gvfs-alternative-A/` = `patch-A-alternative/`;
> - the two `table-images.md` = `table-libcdio-master.md` and `table-ubuntu-24.04-libraries.md`.
>
> `gvfs/`, `logs/` and `cases/` stayed in the private work area. **Checked on copy:** the master table's cells
> (B right in every image on master and on !369; A and base wrong on the 2–4 disc).
>
> **The recommendation:** patch B, sent with or after !369. It does not depend on !369's code.

Worked in a private scratch area (raw logs kept privately). Nothing posted, no sign-in. Labels: measured =
run here; inferred = from source. The libcdio and libcdio-paranoia work of task 1 is in `README.md`.

## Sources

- GNOME gvfs master `926dd3cdda7b2c8b4dfabe98e88ddc24e4a9365f` (2026-11-30), cloned over https into `gvfs/`.
- The fork's !369 branch `cdda-refuse-invalid-tracks` (`5b722652`, one commit) is already based on that master
  (merge-base is `926dd3cd`, measured).
- Branches in `gvfs/` (all local): `x5-durations` (patch B), `x5-durations-alt-A` (patch A),
  `p369-plus-B`, `p369-plus-A` (the patches on top of !369), `rev-order` (B first, then !369).

## What gvfs does now (read in `daemon/gvfsbackendcdda.c`, measured below)

- `fetch_metadata()` takes each listed track's duration from `cdio_get_track_sec_count()`, except the last
  track of the table, which it measures from the minutes and seconds of the TOC (to the lead-out).
- `set_info_for_track()` finds the metadata (title, artist, duration) of a track with
  `g_list_nth_data (tracks, track_num - 1)`, that is by position from track 1. Master also lists
  `Track 1` to `Track <count>` and refuses numbers above the count, so on master a disc numbered above 1
  is not usable anyway; !369 lists the real numbers and indexes the list from the first track
  (`track_num - first track`). Master with a disc numbered 2 to 4 hands out the neighbour's metadata
  (measured, table below, column base).
- The file size comes from libcdio-paranoia (`cdio_cddap_track_firstsector/lastsector`), which uses the
  disc's real numbers and ends the last audio track of a CD Extra disc at `audio_last_sector`.

## The patch (one commit, no Signed-off-by)

`patches/gvfs/0001-cdda-Take-track-durations-from-the-sectors-the-file-.patch` (patch B), on GNOME master.
In `set_info_for_track()` the duration is `(last - first + 1) / CDIO_CD_FRAMES_PER_SEC` from the same
`first`/`last` sectors as the size; `fetch_metadata()` loses its duration code (no more
`cdio_get_track_sec_count()`, `cdio_get_track_msf()` or BCD conversion) and the struct loses `duration`.
7 insertions, 16 deletions.

Why not only `cdio_get_track_lsn()` of the track and the next one, as asked? That is patch A,
`patches/gvfs-alternative-A/0001-cdda-Compute-track-durations-from-the-track-start-se.patch`: correct for
numbering (measured), but (1) it keeps the duration in the metadata list, so master's `track_num - 1`
lookup still hands a disc numbered 2 to 4 the neighbour's duration (measured: A is still wrong on base for
`from2`), and (2) for the last audio track of a CD Extra disc the next track is the data track, placed
after the session gap, so the duration includes the gap while the file ends before it (measured, below).
B takes the sectors the size already uses, which are `cdio_get_track_lsn()` values through libcdio-paranoia's
TOC (`disc_toc[]` is filled from `cdio_get_track_lsn()` in `cddap_readtoc()`), so it follows "how the rest of
the backend addresses tracks". If you want A anyway, it is ready and tested the same way.

### Interaction with !369

- !369 changes `get_track_num_from_name()`, adds three helpers, changes `do_open_for_read()`,
  `do_query_info()`, `do_enumerate()` and one line of `set_info_for_track()` (the metadata lookup). Patch B changes
  the struct, `fetch_metadata()` and the end of `set_info_for_track()`. They apply in either order without
  conflict (cherry-pick both ways; the two results are identical, `git diff p369-plus-B rev-order` is empty:
  measured).
- Without !369 the patch is visible on master only for the cases master can show: the last track's rounding,
  the CD Extra gap, a disc numbered 2 to 4 (wrong neighbour metadata fixed by B, not by A) and libcdio 2.3.0+'s
  doubled length. The 0 s on discs numbered above 1 appears only with !369, because master cannot list those
  discs. So the two are best sent together or B after !369; B does not depend on !369's code.
- The finding in !369's README ("durations of 0 s on discs numbered above the count") is what B closes. !369's
  commit message needs no change; B's message does not mention !369.

## Measurements (BIN/CUE images and the fake drive; `ubuntu:24.04` containers, `--cpus 2`, nothing privileged)

Harness: copied and adapted from the X1 revision 12-02d tests (`t/`): `gvfs-cdda-duration-test.py` (new, from
`gvfs-cdda-image-test.py`) compiles the backend's real code (`fetch_metadata()`, `do_enumerate()`,
`do_query_info()`, `set_info_for_track()`) from each source file and runs it against libcdio's image
driver opened as `do_mount()` does it; `gvfs-cdda-cdextra-test.py` (new, from the listing test) uses the
fake drive for a two-session disc. `gio info` itself was not run (no daemon; the attribute is the one
`do_query_info()` returns, `xattr::org.gnome.audio.duration`).
Sources (`cases/<name>/daemon/gvfsbackendcdda.c`): base = GNOME master; A, B = base + patch; p369 = the fork
branch; p369A, p369B = the fork branch + patch.
Libraries: stock = Ubuntu 24.04 libcdio 2.1.0-4.1ubuntu1.2 and libcdio-paranoia 10.2+2.0.1-1.1build2
(`logs/gvfs-stock/versions.txt`); master = libcdio 09b62abc (2.4.1dev0, includes a790e8c2) and libcdio-paranoia
4ca4784e (10.3dev+2.1.1), built in the container (`logs/gvfs-master/versions.txt`).

Images are three-track discs of 10, 20 and 30 s (the data track of `datafirst*` is 5 s). Cell = duration in
seconds that `do_query_info()` reports for `Track N.wav`; "-" = not listed or refused; WRONG = not the
track's real length. Complete tables: `logs/gvfs-stock/table-images.md`, `logs/gvfs-master/table-images.md`;
raw: `all-images.log` in each.

Libraries = libcdio master (the stock 24.04 table differs only in two cells: base `from2` track 2 is 20 not 50
and p369 `from2` track 3 is 20 not 50, because 2.1.0 lacks the number == count change):

| image | track | real s | base | A | B | !369 | !369+A | !369+B |
|---|---|---|---|---|---|---|---|---|
| from1 (1-3) | 1, 2, 3 | 10, 20, 30 | right | right | right | right | right | right |
| from11 (11-13) | 11, 12, 13 | 10, 20, 30 | not listed | not listed | not listed | 0, 0, 30 | right | right |
| from2 (2-4) | 2, 3, 4 | 10, 20, 30 | 50, 30, - | 20, 30, - | 10, 20, - | 10, 50, 30 | right | right |
| from5 (5-7) | 5, 6, 7 | 10, 20, 30 | not listed | not listed | not listed | 0, 0, 30 | right | right |
| datafirst (data 1; audio 2, 3) | 2, 3 | 10, 20 | right | right | right | right | right | right |
| datafirst11 (data 11; audio 12, 13) | 12, 13 | 10, 20 | not listed | not listed | not listed | 0, 20 | right | right |
| extra11 (audio 11, 12; data 13) | 11, 12 | 10, 20 | not listed | not listed | not listed | 0, 0 | right | right |

"Not listed": master lists `Track 1` to `Track 3` and refuses the real numbers (tracks 1 to 3 exist only on
from1 and datafirst).
In the !369 column for from2 on libcdio master, 50 s is tracks 3 and 4 together (the a790e8c2 change); on libcdio
2.1.0 that cell is 20, right. Data tracks are never listed or described by any source (same on all), and a data track first does not change any
duration (datafirst rows).

### Multi-session (CD Extra), fake drive, same numbers on both library sets (`all-cdextra.log`)

Disc: audio 20 s and 30 s, then a data track 11400 sectors ((90+60+2) s, the gap FixupTOC assumes) after the end
of the last audio track. `audio_last_sector` set = libcdio-paranoia found the end of the first session.

| numbering | audio_last_sector | track | file covers | base / A / !369 / !369+A | B / !369+B |
|---|---|---|---|---|---|
| 1 | set | 1, 2 | 20 s, 30 s | 20, **182** | 20, 30 |
| 1 | unset | 1, 2 | 20 s, 182 s of sectors | 20, 182 | 20, 182 (matches the file) |
| 11 | set | 11, 12 | 20 s, 30 s | !369: 0, 0; !369+A: 20, **182** | 20, 30 |
| 11 | unset (X7 unfixed) | 11, 12 | 20 s, 182 s | !369: 0, 0; !369+A: 20, 182 | 20, 182 |

So today gvfs reports 182 s for a 30 s last audio track of a CD Extra disc whenever the file itself stops at the end of
the session (the normal CD Extra case, where `FixupTOC()` works), and A does not change that. B reports 30 s. The
rows with `audio_last_sector` unset are what libcdio-paranoia leaves on discs numbered above 1 until the X7 fix
(task 1): the file then covers the gap too, and B's duration equals that file (not wrong relative to the file,
wrong relative to the music). Not tested on a real two-session disc; the images cannot reach this code (the
image drivers have no session information).

## Build

Only the cdda backend, in `ubuntu:26.04` (X1's `build-in-container.sh`): `logs/build-B/` (master + B) and
`logs/build-p369B/` (!369 + B). Both built, 0 warnings (measured, `warning-count.txt`; build trees not kept).
Patch A was not built separately (its harness compile ran on both library sets).

## Files

`t/` the harness (copied from X1 12-02d and adapted); `tmp/export-cases.sh` rebuilds `cases/` (the six source files,
deleted at the end because they carry upstream copyright lines with addresses) from the branches in `gvfs/`;
`tmp/in-container-gvfs-matrix.sh`, `tmp/run-builds.sh`, `tmp/make-tables.sh`, `tmp/summarize-gvfs.py`;
images from `python3 -I tmp/make-images.py t/images` (seeded; deleted, 64 MB); logs in `logs/gvfs-stock`,
`logs/gvfs-master`, `logs/build-*`; `SHA256SUMS`; export of the commit in `export/gvfs/`.

## Not done

- No real disc, drive or `gio` run; the daemon's D-Bus layer is not exercised (the harness replaces the job types,
  as in X1).
- libcdio 2.2.0 not run (24.04 = 2.1.0 and master measured).
- Hidden-track (track 0) and the other X1 matrix cases were not rerun; B does not touch them.
- The gvfs CI job was not run.
