# !369, revision of 2026-12-02b: the 12-02 revision plus a narrow Track 0 exception

The maintainer's review is `../review-369-2026-11-26.md`. This package adds one change to the 2026-12-02 revision
(commit `d54a2c7a`, package `revision-369-20261202`): `Track 0.wav` keeps working on a disc that has audio before
track 1, as it does on gvfs master today. **Nothing is pushed or posted.**

## Why

On master, a typed `Track 0.wav` reaches libcdio-paranoia's track 0, which is the pregap before track 1:
sectors 0 to (track 1 start - 1). On a disc with hidden audio there, it plays that audio today. On a disc without a
pregap, libcdio-paranoia answers -402 and master uses it as a sector number: that is the bug this MR fixes. The 12-02
revision refused Track 0 everywhere, which took away the working half. The rule for this fix is that it must not take
away anything that works today; showing Track 0 in the listing would be a separate design change and is not done.

## What changed (`patches/delta-from-d54a2c7a.diff`)

- The name parser accepts 0 as the lowest number (`Track 0.wav`, `Track 00.wav`); every other rule is the same:
  1 to 99, no sign, no trailing characters.
- `has_pregap()`: track 0 opens only if `cdio_cddap_track_firstsector (drive, 0) >= 0` and
  `cdio_cddap_track_lastsector (drive, 0)` is not below it. The audio flag is not checked for track 0 (it belongs to
  track 1; master did not check it either). A short comment says what track 0 is.
- `do_open_for_read()` uses `has_pregap()` for number 0 and `is_audio_track()` for the others.
- Not changed: `do_enumerate()` never lists Track 0. `do_query_info()` refuses Track 0 as master does (libcdio's
  audio flag for track 0 is 0 on the image driver, see below).
- Commit message: one added sentence, "Track 0, which libcdio-paranoia uses for the pregap before track 1, still
  opens when the disc has one, as before; it is not listed."
- `patches/squashed-0001-…patch` is the single commit for the force-push, on gvfs master `cb179822`.
- **Edited after staging, in the patch file's commit message only:** "Track 0 opens too" now reads "Track 0 opens
  too, at that error code when the disc has no pregap before track 1". With the exception, the old sentence was no
  longer true for every disc. The code is unchanged. The binaries and build logs are kept in the private local backup
  of 2026-12-02.
- **Real drive, 2026-12-02 (`results/real-drive-20261202/`).**
  - **The build:** Ubuntu's 1.54.4-0ubuntu1~24.04.5 + !368 + this commit, installed on the laptop by the usual
    divert. It replaced the posted build, which is kept as `gvfsd-cdda.prev`.
  - **The 13-track disc** (no pregap):
    - every bad name is refused at once;
    - tracks 1, 01 and 13 read identically to the posted build and to a direct `cd-paranoia` read;
    - the listing is identical.
  - **The commit message's last paragraph** now also holds for this build.
- **Still for the operator:**
  - the replies are to be updated for the exception. Their round-2 text is in the round-2 review request.

## Tests

Simulated drive (`tests/`, version 3 of the programs; without options they behave as before). New options: `--pregap N`
(the first track starts at sector N), `--number-text T` (open `Track T.wav`); the track test also prints the SHA-256 of
the PCM it read. Tables for master, the posted patch, the 11-27 revision, the 12-02 revision and the new one:
`results/tables.md` (raw: `results/*/results.tsv`, `run.log`).
- Track 0 with a pregap of 750 sectors (also 1 sector, and a disc numbered from 2): master and the new revision open
  sectors 0 to 749 with the same PCM (SHA-256 `84fbf409…5261a`); the posted patch, the 11-27 and the 12-02 revisions
  refuse. `Track 00.wav` and `Track 000.wav` behave like `Track 0.wav`.
- Track 0 without a pregap: master opens sectors -402 to -402 (wrong); all revisions refuse, with "No such file".
- Listing: never shows Track 0, on any source. `query_info` for `Track 0.wav` and `Track 00.wav`: refused, as on master.
- All 183 rows of the earlier matrix (open, invalid disc, sector ranges, listing, real metadata) give the same result
  for the new revision as for the 12-02 revision except the new Track 0 rows.
- Names that master read as track 0 through `sscanf` but the patch has always rejected (`Track +0.wav`, `Track 0x.wav`)
  are still refused; that is the parser rule of the MR, not part of this change.

Image test (`tests/make-image.py`, `tests/gvfs-cdda-image-test.py`, `tests/in-container-image.sh`): a BIN/CUE image with
10 s of identifiable audio before track 1 (INDEX 00 at 00:00:00, INDEX 01 at 00:10:00), track 1 of 4 s, track 2 of 3 s,
read through libcdio's image driver opened the way `do_mount()` does it (`cdio_cddap_identify`, the backend's own
`fetch_metadata()`, `cdio_cddap_open`). The backend's own `do_open_for_read()`, `do_read()`, `do_query_info()` and
`do_enumerate()` run unchanged against it.
- libcdio-paranoia sees the TOC 750 1050 1275 (lead-out); track 0 is sectors 0 to 749; track 1 750 to 1049; track 2
  1050 to 1274. A low-level read with paranoia set as gvfs sets it (mode disable, cache model 150) of all three ranges
  is identical to the image, byte for byte.
- Through the backend, master and the new revision read `Track 0.wav` and `Track 00.wav` (sectors 0 to 749, 1,764,000
  PCM bytes) identical to the image; the posted patch, the 11-27 and the 12-02 revisions refuse them. Tracks 1 and 2
  read identically on all sources.
- Image without a pregap: track 0 is -402 to -402; master opens it (a bad range, not read in the test), all revisions
  refuse it.
- Track 3 and Track 99: master opens bad ranges; every revision refuses.

## Builds (`--werror`, only the cdda backend, 0 warnings)

| Tree | Image | Result |
|---|---|---|
| gvfs master + new commit | ubuntu:26.04 | 0 warnings |
| upstream tag 1.54.4 + new commit | ubuntu:24.04 | 0 warnings; applies with offsets -16 and -21, no fuzz |
| Ubuntu 1.54.4-0ubuntu1~24.04.5 + new commit | ubuntu:24.04 | 0 warnings; same offsets, no fuzz |

Versions (package and pkg-config, kept apart) are in `results/*/versions.txt`. The built binaries and the apt
build-dependency logs are beside this directory, in `revision-369-20261202b-staged-build-extras/`.

## Things to know

- The commit message still says, in its first part, "Track 0 opens too", and, in its last paragraph, "With this change,
  Track 0, 14, 99, 257 and 1junk fail at once". Both are now true only for a disc without a pregap. That last paragraph
  also describes the posted build on the real drive, not this revision. The operator decides how to word them.
- The new check does not require a valid track range for number 0, as master did not. It was not tested with an
  unusable TOC; libcdio-paranoia would then most likely answer -402 for track 0 (inferred from `toc.c`, not run).
- The simulated-drive results and the image results come from libcdio-paranoia 10.2+2.0.2 (26.04) and 10.2+2.0.0/2.0.1
  (24.04). A real disc with a pregap was not available and the laptop was not touched.
- In the image run `cd-paranoia` was not installed, so the informational `cd-paranoia -Q` line failed; nothing depends on it.
