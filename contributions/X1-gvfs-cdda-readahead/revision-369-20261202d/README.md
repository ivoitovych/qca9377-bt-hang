# !369, revision of 2026-12-02d: round-3 edits (comments and commit message only)

The maintainer's review is `../review-369-2026-11-26.md`. This package changes the 12-02c revision (commit `a4b465ea`,
branch `final`) in comments and in the commit message only. The result is branch `final2`, commit `f11b5795`, one commit
on gvfs master `cb179822`. **Nothing is pushed or posted.** There is no functional change.

## What changed since 12-02c (`patches/delta-from-a4b465ea.diff`)

- Comment of `has_pregap()`: "Track 0 is libcdio-paranoia's initial pregap before the first track. It opens only when
  the disc has one and valid track numbers; it is not listed".
- Comment of `is_audio_track()`: "Only accept audio tracks within the disc's track-number range. The first track
  number need not be 1."
- The commit message body is the text given for this round (same subject and trailer). `git diff --check` is clean.

## Checks

`results/summary.txt` has the numbers; `results/tables.md`, `results/*/run.log` and `results/*/results.tsv` the details.
- The simulated-drive matrix and the BIN/CUE image test were run again on all sources: every output block of 12-02d is
  identical to 12-02c (70 of 70 on the 26.04 master tree, 140 of 140 on the two 24.04 trees, 2 of 2 image blocks).
- Builds with `--werror`, only the cdda backend, 0 warnings: master (ubuntu:26.04), tag 1.54.4 and Ubuntu
  `1.54.4-0ubuntu1~24.04.5` (ubuntu:24.04). Offsets as before (-16 and -21), no fuzz.
- Built binaries and apt logs are not in this package.

## Not done

A real disc was not available and nothing was run on the laptop. The gvfs CI job was not run (its registry refuses this
machine).
