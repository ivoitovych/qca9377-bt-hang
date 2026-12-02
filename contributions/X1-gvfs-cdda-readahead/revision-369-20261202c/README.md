# !369, revision of 2026-12-02c: final amendments after round 2

The maintainer's review is `../review-369-2026-11-26.md`. This package changes the 12-02b revision (the Track 0 exception,
branch `track0`, commit `d70ae23a`) after the second review round. The result is branch `final`, commit `a4b465ea`, one
commit on gvfs master `cb179822`. **Nothing is pushed or posted.**

## What changed since 12-02b (`patches/delta-from-12-02b.diff`, 15 lines added, 9 removed)

- `has_pregap()` first asks `get_track_range()` and answers FALSE when the disc's track numbers are unusable; only then
  does it check the first and last sector of track 0. So Track 0 opens only when the disc has an initial pregap and valid
  track numbers.
- Comments: `has_pregap()` says "initial pregap before the first track ... valid track numbers, as before; it is not
  listed"; `get_track_range()` no longer mentions the name parser (which now accepts 0 to 99).
- `do_query_info()`: its two remaining failure paths ("No such file" for a bad name, "The file does not exist or isn’t an
  audio track") use `g_vfs_job_failed()` with the same strings and the same code (`G_IO_ERROR_NOT_FOUND`); the unused
  local `GError` is gone. This removes the last leaks of that kind in the function (the rest of the file is untouched).
- The commit message body is the text given for this round (initial pregap, query_info still refuses Track 0, "leaks"
  in the plural, and the 13-track disc paragraph "which has no initial pregap").
- `git diff --check` is clean.

## Tests (simulated drive and BIN/CUE image, in containers)

Programs in `tests/` are version 4. The stand-in for `g_vfs_job_failed()` now records the message, and the listing test
prints the error code and message of every refused `query_info`, and also queries `Track 14`, `Track 100`, `Track 1junk`,
`Track 4294967297`, `Track -1` and `Foo.wav`. Tables for master, the posted patch, the 11-27, 12-02, 12-02b and the final
revision, on three trees: `results/tables.md` (raw: `results/*/results.tsv`, `run.log`).
- Track 0 with a 750-sector pregap but unusable track numbers (first-track sentinel, last-track sentinel, both, first 0,
  last 100, first above last): the final revision refuses all six, and paranoia is never initialised. The 12-02b revision
  and master opened sectors 0 to 749 on them.
- Track 0 with a valid pregap (750 sectors, 1 sector, disc numbered from 2), `Track 00.wav`, `Track 000.wav`: the same
  PCM as before (SHA-256 `84fbf409…5261a`), identical to master and 12-02b.
- Track 0 when track 1 starts at sector -10 (last sector before the first) or at 0 (no pregap): refused; track 1 starting
  at sector 1 (a one-sector pregap): reads.
- `query_info`: the error codes and messages for a bad name, Track 14, a data track and Track 0 are identical to 12-02b
  (`blockdiff.py` compares every block of output between the two: 64 of 70 blocks identical on master, 128 of 140 on
  the two 24.04 trees; the differing blocks are exactly the six Track 0 cases above on each tree).
- Earlier matrix (210 rows over three trees): the final column equals the 12-02b column except the new Track 0
  rows with unusable track numbers.
- Image test (BIN/CUE with 10 s of audio before track 1, opened as gvfs does it): master and the final revision read
  `Track 0.wav` and `Track 00.wav`, sectors 0 to 749, 1,764,000 PCM bytes, identical to the image; the posted patch, the
  11-27 and the 12-02 revisions refuse them. Tracks 1 and 2 identical on all sources. Without a pregap, master opens
  track 0 at -402 and every revision refuses it. `query_info` refuses Track 0 on all sources. See
  `results/image-ubuntu-26.04/image-run.log`.

## Builds (`--werror`, only the cdda backend, 0 warnings in all)

| Tree | Image | Result |
|---|---|---|
| gvfs master + final commit | ubuntu:26.04 | 0 warnings |
| upstream tag 1.54.4 + final commit | ubuntu:24.04 | 0 warnings; hunks at offsets -16 and -21, no fuzz |
| Ubuntu 1.54.4-0ubuntu1~24.04.5 + final commit | ubuntu:24.04 | 0 warnings; same offsets, no fuzz |
| Ubuntu source + !368 + final commit (laptop build) | ubuntu:24.04 | 0 warnings; offsets -16, no fuzz; built in the worker's area (`laptop-test-20261202c/`), not part of this package |

Package and pkg-config versions are in `results/*/versions.txt`. Built binaries and apt logs are not in this package.

## Not done

A real disc was not available; the laptop was not touched. The gvfs CI job was not run (its registry refuses this machine).
The commit message text was taken as given; nothing else in it was changed.
