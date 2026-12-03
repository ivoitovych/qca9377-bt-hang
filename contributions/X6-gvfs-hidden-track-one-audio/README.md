# X6: list hidden track one audio (HTOA) as Track 0 in gvfs's cdda backend

**The separate widening change** that the operator's rule allows: a fix keeps what works today, and widening comes
separately. !369 keeps master's behaviour (a typed `Track 0.wav` opens the initial pregap, unlisted, and query_info
refuses it). This patch lists Track 0 and answers query_info for it **only when the disc has a real, playable initial
pregap.** Written and tested 2026-12-03, not posted. Details, sources and design notes: `WORK-README.md`.

## Files

- `on-369/0001-…patch`: one commit on !369 (`5b722652`), +39/−9 in `daemon/gvfsbackendcdda.c`. It uses !369's
  `has_pregap()`, `get_track_range()` and first-track offset, so it does not apply to master alone.
- `on-369-and-X5-B/0001-…patch`: the same, resolved on top of the X5 duration patch B
  (`../X5-X7-libcdio-track-numbering/gvfs/`), since both touch the duration in `set_info_for_track()`.
- `table-libcdio-master.md` and `table-ubuntu-24.04-libraries.md`: the results.

## When Track 0 is listed

`has_hidden_track()` requires all three:
- `has_pregap()` (as in !369);
- an audio first track;
- a pregap of at least 5 s (`CDDA_MIN_HIDDEN_TRACK_SECTORS`, one `#define`).

**The 5 s floor is a judgment, not a published number.** No authority was found. The ripper whipper keeps HTOA
without a floor but drops a pregap of digital silence after ripping, which a file manager cannot do.
- libcdio counts from the disc address minus 150, so the standard 2 s before track 1 is already "no pregap".
- The floor keeps short silent pregaps (2–4 s) unlisted.
- A data-first disc is not listed (its pregap belongs to the data track). A typed open keeps !369's behaviour.

## Measured (BIN/CUE images, the backend's own functions, libcdio master and Ubuntu 24.04's libraries)

| image | master and !369 | !369 + X6 |
|---|---|---|
| no pregap, numbered 1 or 11 | not listed, refused | same |
| 2 s or 4 s pregap | not listed, refused; opens sectors 0–149 / 0–299 | same |
| 5 s pregap, numbered 1 or 11 | not listed, refused; opens 0–374 | **listed, query ok, 5 s**; opens 0–374 |
| 60 s pregap, numbered 1 or 11 | not listed, refused; opens 0–4499 | **listed, query ok, 60 s**; opens 0–4499 |
| data first with a 60 s pregap, numbered 1 | not listed, refused; opens 0–4499 | same |
| data first with a 60 s pregap, numbered 11 | **open does not return in 40 s** | same (not changed by X6) |

- **Byte check:** every Track 0 open's PCM was compared byte for byte with the image: 148 IDENTICAL, 0 DIFFERENT
  (master-library log). Checked on copy.
- **The last row is a separate hang** in master and !369, registered as X8 in `docs/issues.md`.

## Limits

- No real HTOA disc or drive, no silence detection, no `gio` or daemon run.
- gvfs CI not run.
- The 5 s floor is open to review.
