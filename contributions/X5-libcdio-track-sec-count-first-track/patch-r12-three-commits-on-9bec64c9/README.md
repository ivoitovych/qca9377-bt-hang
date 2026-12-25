# The three libcdio commits on main `9bec64c9` (2026-12-25)

libcdio's main moved from `643d9b5b` to `9bec64c9` between 2026-12-21 and 12-24 (37 commits, most of them on the
BIN/CUE image driver). These are the three commits of `../patch-r11-three-commits/` rebased onto the new head:
`a767f9b0` (the fix), `4f87b321` (a test with a small driver), `8c09e9e1` (subtract as unsigned). The rebase met no
conflict; `git range-diff` shows the three commits unchanged.

Everything was run again on the new head, in containers and guests. The results, with what fails without each
change, are in section 6.2 of
`reviews/2026-12-25T0529Z-gvfs-369-and-libcdio-answer-to-maintainer-review-fresh-round11-selfcontained.md`:

- the defect is unchanged on the new head (300, 600, 0 and 0, 0, 0 against 300, 150, 450) and the fix corrects it;
- our BIN/CUE test's sheets are still accepted by the stricter parser and give the same counts; upstream's new
  tests do not overlap with it;
- each commit checked out exactly: `make check` exit 0 (driver tests 22: 14 pass, 8 skipped) and Meson 48 ok,
  1 expected failure, 14 skipped, the same as plain main;
- the three "fails without the change" checks fail as before; the sanitizer grid and the 27 crafted images give
  the same answers as on the old base;
- `bincue` and `track` pass on FreeBSD 15.1, NetBSD 11.1 and under Wine.

Not run on this head: the BSD guests and the sanitizer grid on plain main; Meson with sanitizers; the project's
macOS and MSVC jobs.

The two gvfs commits as rebased on gvfs master `7d620adb` (one translation commit later; the backend file is
byte-identical) are in `contributions/X1-gvfs-cdda-readahead/revision-369-20261225-on-master/`.
