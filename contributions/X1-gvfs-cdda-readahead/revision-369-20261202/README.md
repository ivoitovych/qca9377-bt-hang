# !369, revision of 2026-12-02 (round-1 review fixes on the 2026-11-27 revision)

The review of the maintainer is `../review-369-2026-11-26.md`. This package changes the 2026-11-27 revision
(`../revision-369-20261127/`, untouched) after the first review round. **Nothing is pushed or posted.**

## What changed since 2026-11-27

- **Code** (`patches/delta-from-20261127.diff`, on gvfs master `cb179822`):
  - `get_track_range()` keeps both `CDIO_INVALID_TRACK` checks and also requires `first_track >= CDIO_CD_MIN_TRACK_NO`,
    `first_track <= last_track` and `last_track <= CDIO_CD_MAX_TRACKS`, so a listing never produces a name that the
    1 to 99 name parser refuses.
  - `do_enumerate()`: when `get_track_range()` fails it sets `first_track = 1; last_track = 0`, so nothing is listed.
- **Commit message:** `do_query_info()` "used the track count as its upper bound"; the sentence about
  `Track 4294967297.wav` is removed; a sentence says a disc numbered above 1 was not at hand and listing and file info
  were checked against a simulated drive; one phrase says the numbers must be within 1 to 99 and in order. The last
  paragraph (Track 0, 14, 99, 257 and 1junk fail at once with "No such file", Track 1 to 13 still read) is unchanged:
  it was observed on the posted build on the real drive, not on this revision.
- **Files:** `patches/squashed-0001-…patch` is the single commit for the force-push. The two 24.04 binaries built
  here are not in the repository (binary files are not tracked). Their hashes are in
  `results/ubuntu-24.04/BINARY-SHA256SUMS`, and the files are in the private local backup of 2026-12-02. The same backup holds the apt log of the master build
  (`results/master-ubuntu-26.04/build-dep.log`), which the publish scan refuses: it reads a package version as an
  address.
- **Why:** the round-1 review, `reviews/2026-12-01T2323Z-gvfs-369-revision-round1-findings-and-checks.md`. The
  reply texts are in its §6, and they replace `../revision-369-20261127/reply-drafts.md`.
- **Not run on the real drive.** Before the push, either run this build on the laptop's drive (the 13-track disc,
  the old `gio cat` cases, `gio list -a 'xattr::*'`, and `gio info` on Track 13 and 14), or reword the commit
  message's last paragraph to say it describes the posted build. This is the operator's choice.

## Tests (all in simulated-drive programs, in containers)

The programs are version 2 of the 11-27 ones; without options they behave as before.
- `tests/gvfs-cdda-track-test.py`: new options for the driver's track-count answer, TOC start sectors, and "the disc's
  numbers are not usable"; it counts paranoia initialisations and drive reads.
- `tests/gvfs-cdda-listing-test.py`: new options for the answers above, tracks of different lengths, and
  `--real-metadata`, which runs the backend's own `fetch_metadata()` (the program makes `cdio_open()` answer the fake
  drive; there is no CD-Text) and checks `xattr::org.gnome.audio.duration` of each listed track.
- Tables for master, the posted patch, the 11-27 revision and the new revision, on three trees: `results/tables.md`
  (raw: `results/*/results.tsv`, `run.log`).
- "3,528,000" in the results is the audio payload of a 1500-sector track (1500 × 2352 bytes); the whole WAV file in
  the listing is 3,528,114 bytes (114 bytes of header).

## Builds (`--werror`, only the cdda backend, 0 warnings in all three)

| Tree | Image | libcdio-paranoia package / pkg-config | libcdio package / pkg-config |
|---|---|---|---|
| gvfs master + new commit | ubuntu:26.04 | 10.2+2.0.2-2 / 10.2+2.0.2 | 2.2.0-4build1 / 2.2.0 |
| upstream tag 1.54.4 + new commit | ubuntu:24.04 | 10.2+2.0.1-1.1build2 / 10.2+2.0.0 | 2.1.0-4.1ubuntu1.2 / 2.1.0 |
| Ubuntu 1.54.4-0ubuntu1~24.04.5 + new commit | ubuntu:24.04 | same | same |

The 2026-11-27 text said 10.2+2.0.0 for 24.04: that was the pkg-config version, not the package version.

## Open before the push: Track 0 and the hidden track before track 1 (found 2026-12-02)

- **The library's convention:** libcdio-paranoia treats track 0 as the pregap of the first track, from sector 0 to
  the sector before track 1 (`lib/cdda_interface/toc.c`, `cdda_track_firstsector()` and `cdda_track_lastsector()`).
  It is how cdparanoia reaches a "hidden track one audio".
- **Before the fix:** master never lists Track 0, but on such a disc `Track 0.wav` probably plays the hidden audio.
  [inferred from the source; not tried on such a disc]
- **After the fix:** Track 0 is refused.
- **What to settle before the push:** this and the other real-world cases are in the research request
  `reviews/2026-12-01T2348Z-gvfs-369-real-world-discs-research-request.md`. The X5 durations are registered in
  `docs/issues.md`.
- **Research, 2026-12-02** (`reviews/2026-12-02T0002Z-gvfs-369-real-world-discs-findings-and-checks.md`, six
  answers):
  - nothing that GNOME lists today is lost;
  - Track 0 / HTOA is the one credible loss, through a typed direct open only. One reviewer read the pregap back
    byte for byte through the library on a disc image (not reproduced by us);
  - all five reviewers keep refusing Track 0 here, and the extra answer does too unless a disc test shows otherwise;
  - three ask that the cost be stated.
- **Proposed:** keep refusing Track 0, state the cost in one sentence to the maintainer (that page, §4), and handle
  HTOA as X6. The operator decides.

## Finding while testing (not fixed here)

With the real `fetch_metadata()`, the durations of listed tracks are wrong on a disc whose track numbers run above its
track count (numbered 5 to 7: tracks 5 and 6 get 0 s, track 7 is right on master; on the 1.54.4 code the last track also
gets 0 s). Cause: libcdio's `cdio_get_track_sec_count()` accepts only numbers from 1 to the track count. It is the same
in all four sources, so it is not caused by this patch. Only the `org.gnome.audio.duration` attribute is affected,
not file sizes or reading. A fix would compute a duration from `cdio_get_track_lba()` of the track and the next one in
`fetch_metadata()`; it is not in this revision.
