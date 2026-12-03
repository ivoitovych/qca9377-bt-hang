# X8: libcdio-paranoia spins forever before a data first track

Traced and fixed 2026-12-03 (not filed). The full notes are in `WORK-README.md`.

## Where it loops (gdb, libcdio-paranoia master `4ca4784e`, libcdio master `09b62abc`)

- **The stack:** `i_read_c_block()` (`lib/paranoia/paranoia.c:2692`) ← `cdio_paranoia_read_limited()` (`:2985`) ← the
  gvfs backend's `do_read()`.
- **A CPU spin, not a block:** the paranoia state shows `current_lastsector = -401`.
- **The cause:** `i_paranoia_firstlast()` (`lib/paranoia/p_block.c:344`) ends the readable span with
  `cdda_track_lastsector(d, i - 1)`.
  - For a data first track numbered from 1, `i - 1` is track 0 (the pregap), so it works by accident.
  - Numbered from 11, track 10 does not exist, so the span ends at the error code -401.
  - The read loop clamps every request to that empty span, and its retry handling (`paranoia.c:3059-3086`) never
    gives up.
- **Same code in Ubuntu 24.04's `10.2+2.0.1`:** the hang reproduces with its packages.

## Who meets it

- **Through gvfs:**
  - on master, opening the data first track itself, whatever the numbering (measured);
  - on master, !369 and X6 alike, a typed `Track 0.wav` on a data-first disc numbered above 1.
- **!369 refuses data tracks**, so on !369 only the second case remains.
- **The same loop is reachable** from any caller reading from that region.

## The fix (`libcdio-paranoia/0001-…patch`, one commit on master)

- For the first track, end the span at `cdda_track_firstsector(d, i) - 1` instead of asking for track `i - 1`. That is
  the same sector on a disc numbered from 1.
- **New test** `test/cdda_interface/pregap_read.c`: a BIN/CUE image with a data first track and a 4 s pregap,
  numbered 1 and 11, every sector compared with the image.
- **`make check`:**

  | tree | result |
  |---|---|
  | master | 5 PASS |
  | new test without the fix | `pregap_read` FAIL |
  | with the fix | 6 PASS |

  The project's clang-format lint passes.
- **The fix is in the library, not gvfs:** a gvfs guard would take away the numbered-from-1 Track 0 read that works
  today, and would not protect other callers.

## gvfs harness, before and after (`gvfs-harness-unfixed-vs-fixed.diff`)

- **Fixed:**
  - `Track 0` on the data-first disc numbered from 11: it reads sectors 0–4499, byte-identical to the image;
  - opening the data tracks of `df0_n1` and `df0_n11` on GNOME master: they now return, as audio, identical.
- **Not fixed:** opening the data track of a data-first disc *with* a pregap still spins, because the cursor sits past
  the span's end.
  - The real cure is `cdio_paranoia_read_limited()` returning NULL when nothing is readable. That is a larger change,
    not done.
  - !369 refuses data tracks, so through gvfs only master is exposed.
- **Everything else in the matrix** is identical line for line.

## Limits

- No real disc or drive.
- No upstream report text yet, beyond the commit message.
- This patch and the X7 patch both touch `test/cdda_interface/Makefile.am` and `.gitignore` in adjacent lines, so
  applying both needs a trivial merge.
