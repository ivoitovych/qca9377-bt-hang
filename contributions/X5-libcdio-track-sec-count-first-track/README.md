# X5: libcdio, `cdio_get_track_sec_count()` confuses track numbers with the track count

**State (2026-12-18): one commit ready for a pull request; nothing pushed, nothing opened.** The gvfs maintainer asked
for this report in his review of !369 (2026-12-10).

- **Target:** `github.com/libcdio/libcdio-C`, default branch `main` at `b4d38cf1` (2026-12-17). Form: a pull request
  (the owner's choice, 12-18). The owner opens it.
- **The commit:** `patch/0001-cdio_get_track_sec_count-use-the-disc-s-track-number.patch` (fix in
  `lib/driver/track.c`, a regression test in `test/driver/bincue.c`).
- **The defect, verified here in containers** (`1b-results.txt`; three BIN/CUE images of 300, 150 and 450 sectors):

  | Image | 2.2.0 | `main` | `main` + fix |
  |---|---|---|---|
  | tracks 1 to 3 | 300, 150, 450 | 300, 150, 450 | 300, 150, 450 |
  | tracks 2 to 4 | 300, 150, **0** | 300, **600**, **0** | 300, 150, 450 |
  | tracks 5 to 7 | **0, 0, 0** | **0, 0, 0** | 300, 150, 450 |

- **History** (`1a-function-at-tags.txt`): 2.1.1 and 2.2.0 have the simple form; `a790e8c2` (2025-09-04) rewrote the
  function and added the second error (the track numbered as the count is taken for the last one); 2.3.0, 2.4.0 and
  `main` are identical.
- **Tests:** the new test fails on unpatched `main` and passes with the fix; libcdio's own `make check` gives the same
  counts with and without it (no failures either way). Not checked: the Meson build of the test; other platforms.
- **No existing report found** (`1g.txt`): searches of the repository's issues and pull requests and of its history.
  A merged pull request (#115) fixed a related error inside the BIN/CUE driver, not this function.
- **The same assumption elsewhere, not touched:** the CDDB disc-id loops in `src/cddb.c` and `src/cdinfo-linux.c`,
  and loops in `src/cd-info.c`, start at track 1 and compare with a count; the `cdrdao` and `nrg` image drivers do so
  safely because they always number from 1 (a reading).
- **Origin of the report and patch:** an outside reviewer of our gvfs revision supplied a rewritten report and the
  fix; every claim of it was reproduced here before this dossier was written. The test and the commit are ours.
- The project's own recent commits carry no sign-off line; ours has none.
- **The guard, decided by experiment (2026-12-19, `guard-study/`):** the fix as first written answered for track 0
  (when a driver reports first track 0) and for tracks above 99 (when a driver reports such numbers), which the
  old code refused: 598 of 13,824 fake-driver combinations. A reviewer's guard on the disc's range closes that
  but refuses 503 valid tracks; a one-line guard on the requested track closes it and refuses none. The commit
  has the per-track guard. The image drivers refuse every badly numbered image tried (15 of 27 crafted images).
- **Two neighbouring defects, observed with `cd-info` (2026-12-19, `guard-study/cmp-cli.txt`):** `cddb_discid()`
  gives a different CDDB disc id for the same audio numbered 1 to 3, 2 to 4 and 5 to 7 (`10000c03`, `08000e03`,
  `00000e03`); on a disc with a data track the session and ISO 9660 lines are missing when the first track is
  above 1. Registered as X12 and X13; not in this commit.

**After review round 8 (2026-12-18):** the test also covers a sheet with tracks 97 to 99 and track 0; the message names
the releases checked (2.1.1, 2.2.0). Rerun under autotools and Meson on three trees: `bincue` passes with the patch and
fails with only the test (eight failure lines). The pull-request text is in
`../../reviews/2026-12-18T1400Z-gvfs-369-libcdio-round8-findings-and-final-texts.md`, section 3.3.

**2026-12-21:** rebased onto libcdio main `643d9b5b` (2026-12-20; none of the new commits touches the files concerned).
Rerun there: `git am` clean; autotools driver tests 9 pass, Meson 42 pass; `bincue` fails with only the test (eight
lines); the sanitizer grid and the 27 images as before; the two `cd-info` effects reproduced. Round-9 request:
`../../reviews/2026-12-21T0349Z-gvfs-369-and-libcdio-complete-answer-final-check-round9-selfcontained.md`.
