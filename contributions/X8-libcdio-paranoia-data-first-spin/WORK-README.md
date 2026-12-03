# Task 4: the hang when opening Track 0 on a data-first disc numbered from 11 (X8)

Worked in a private scratch area (raw logs kept privately). Nothing posted. Labels: measured = run here; read = read in
a source; inferred = reasoned, not run.

## Where it loops (measured under gdb, libcdio-paranoia master `4ca4784e` + libcdio master `09b62abc`, -g -O2)

Harness `t/gvfs-cdda-hang-debug.py` runs the backend harness (GNOME master `daemon/gvfsbackendcdda.c`, image
`df60_n11`) under gdb, interrupts it after 10 s, prints the stack with locals, continues 3 s, interrupts again
(`logs/hang-master/master-df60_n11/gdb.txt`; the same stack for master, !369, !369 + X6 and !369 + B + X6:
`logs/hang-master/*/gdb.txt`).

- Stack (both samples): `i_read_c_block()` at `lib/paranoia/paranoia.c:2692` (calloc/memset) called from
  `cdio_paranoia_read_limited()` at `paranoia.c:2985`, called from the backend's `do_read()` (harness read loop in
  `backend_open()` for `Track 0.wav`); the backend code is not at fault.
- It is a CPU loop, not a block: utime 968 -> 1266 ticks between the samples, 3 s apart (100 % of one CPU).
- State of the paranoia object, frame `cdio_paranoia_read_limited`: `cursor = 2`, `current_firstsector = 0`,
  **`current_lastsector = -401`**, `enable = 0` (PARANOIA_MODE_DISABLE, as gvfs sets it), `root.vector = NULL`.

## Why (read in `lib/paranoia/p_block.c` and `paranoia.c`)

1. `i_paranoia_firstlast()` (`p_block.c:324`, called by `paranoia_seek()` at `paranoia.c:2520` and by `paranoia_init()`)
   sets `current_lastsector` for a cursor in the pregap: `i = gettrack(cursor) = 0` becomes the first track number; the
   loop at `p_block.c:342` finds the first non-audio track `i` and takes `cdda_track_lastsector(d, i - 1)` (line 344
   before the fix).
2. With a data first track, `i` is the first track. `i - 1` is track **0** when the disc is numbered from 1: the pregap
   (`toc.c:101-109`), so the span ends at its last sector, 4499 in the image: fine. When the disc is numbered from 11,
   `i - 1` is track **10**, which the disc does not have: `cdda_track_lastsector()` answers error code **-401**
   (`toc.c:110-114`, "401: Invalid track number"), and that error code is stored as the last sector.
3. `paranoia_seek()` then overwrites `current_firstsector` with the sector (`paranoia.c:2523`). In
   `i_read_c_block()` the read loop clamps each request to the span (`paranoia.c:2720-2725`): `secread =
   current_lastsector - adjread + 1` is negative, the `else` branch at `2834-2838` breaks, nothing is read, no c_block
   is returned (`2860-2866`: NULL).
4. `cdio_paranoia_read_limited()` loops `while (rv(root) == NULL || ...)` (`paranoia.c:2917`); each pass calls
   `i_read_c_block()` (2985) and gets NULL; `retry_count` cycles (`3059-3086`: `verify_skip_case()` and reset to 0 every
   20 passes) and nothing ever makes the root grow or the loop end. There is no exit for "nothing is readable". gvfs'
   `do_read()` waits for it.
5. Measured side effect: before the first spin, reads of the pregap return data that is not the disc's (the unit
   test below: "sector 0 differs from the image" for the disc numbered 11).

Numbering matters only through step 2: with 1 the "track before the first" is the pregap by accident, with 11 it
is an error code. The same assumption (index = number) is the one behind X5 and X7.

Stock Ubuntu 24.04 (libcdio-paranoia 10.2+2.0.1): the same line is in Debian's `10.2+2.0.1-1` source (read, line 396
there before reformatting), and the hang reproduces with the 24.04 packages (measured, `logs/hidden-stock/all-hidden.log`,
`df60_n11`: no return in 40 s; gdb was run only on the master build, which has symbols).

## Is the loop reachable with other numbers? (read; measured where noted)

Condition: `i_paranoia_firstlast()` with the cursor in the pregap or in track `first`, and track `first` is not audio.
- Data first, numbered from 1, **with** a pregap: `i - 1` = track 0 = the pregap, fine (measured: IDENTICAL reads).
- Data first, numbered from 1, **no** pregap, cursor in the data track: `lastsector(0)` is error **-402** ("no initial
  pregap") -> same loop. Measured: opening the data `Track 1.wav` on GNOME master (which does not refuse data
  tracks; !369 does) times out (`logs/datatrack-unfixed`, df0_n1; the first matrix run showed it too). The hang
  location itself was not shown for this case.
- Data first, numbered from 1, with a pregap, cursor in the data track: the span ends at the pregap's last sector, before
  the cursor -> same loop (measured, same logs, df60_n1, master backend, data track open).
- Data first, numbered from N > 1, with or without pregap, any cursor in the pregap or in track N: -401 -> loop.
- A data track that is not the first never triggers it.
So the trigger is "first track is data" with the cursor in the pregap or in that track; numbering decides only whether
the pregap read hits it (numbered from 1 the pregap case works by accident). Reads that reach it in gvfs: master (any
data track, Track 0 over a data pregap) and !369 + X6 (typed `Track 0.wav` over a data pregap numbered above 1; X6
does not list it).

## The fix (library layer)

`patches/paranoia-firstlast/0001-paranoia-fix-the-audio-span-before-a-data-first-trac.patch`, branch
`first-last-numbering` in `dev-paranoia/` on libcdio-paranoia master `4ca4784e`: in `i_paranoia_firstlast()`
take `cdda_track_lastsector(d, i - 1)` only when `i > first track`; for the first track use the sector before it,
`cdda_track_firstsector(d, i) - 1` (equal to the pregap's last sector on a disc numbered from 1). Plus the test
`test/cdda_interface/pregap_read.c` (+ `Makefile.am`, `.gitignore`): a BIN/CUE image with a data first track and a
4 s pregap, numbered 1 and 11; reads every pregap sector and the audio track through `cdio_paranoia_read()` and
compares each sector with the image (or its byte-swapped form: paranoia's byte-order guess may swap, see X6);
`alarm(60)` turns a hang into a failure. The commit message and the lint (`git clang-format`, clean) follow the project.

Why the library and not gvfs: the loop is in the library for every caller; a gvfs guard (refuse Track 0 on a
data-first disc) would remove the working numbered-from-1 behaviour, which the operator's rule forbids, and would not
protect other callers. Two limits: when the data track starts at sector 0 the new value is -1, which
`i_paranoia_firstlast()` treats as "not set" and replaces by the disc's last sector (line 356), so a cursor in such a
data track now reads the data bytes as audio instead of looping (measured: df0 images). A cursor inside a data first track
that has a pregap still loops (see "Corrections"). Hardening `cdio_paranoia_read_limited()` so that it returns NULL when
nothing is readable would be a separate, larger change (not done).

## Results (measured)

**Library test** (`make check`, Ubuntu 24.04 libcdio 2.1.0, libcdio-paranoia master; `logs/pf-*`):

| tree | result |
|---|---|
| master | 5 PASS, 4 SKIP (`logs/pf-before`) |
| master + the new test, no fix | `pregap_read` FAIL: "pregap-read-11: sector 0 differs from the image" (`logs/pf-testonly/pregap_read.log`), 5 PASS, 4 SKIP |
| master + fix | 6 PASS, 4 SKIP (`logs/pf-after`) |

The numbered-from-1 case passes in all three. (The test fails with wrong data rather than a hang, so its timer is a
safety net; the spin appears in longer reads, as in the gvfs harness below.)

**gvfs harness, libcdio master, libcdio-paranoia master without and with the fix**, `logs/datatrack-unfixed`,
`logs/datatrack-fixed`, difference `logs/compare-datatrack-unfixed-vs-fixed.diff`, tables `table-track0.md`.
Sources: GNOME master backend (opens any track number, data tracks included) and !369 + X6. The harness here also
opens the data tracks (`OPEN_DATA=1`), 10 images, 20 runs per variant, each run compared byte for byte with the image:

| image | source | Track 0 / data track open, unfixed | with the fix |
|---|---|---|---|
| df60_n11 (data first, 60 s pregap, numbered 11) | !369 + X6 | **Track 0: no return in 40 s** | **Track 0: sectors 0-4499, IDENTICAL** |
| df60_n1 | !369 + X6 | Track 0 IDENTICAL | unchanged, IDENTICAL |
| df0_n1, df0_n11 (data first, no pregap) | master backend | opening data Track 1 / 11: no return in 40 s | opens, sectors 0-299 IDENTICAL (data read as audio) |
| df60_n1, df60_n11 | master backend | opening the data track: no return | **still no return** (cursor inside the data track; not fixed) |
| pg0_n11, pg2_n1, pg5_n1, pg5_n11, pg60_n1, pg60_n11 | both sources | all opens IDENTICAL, X6 listing as before | identical output, line for line |

So the diff of the two logs contains exactly three changes (df60_n11 and the two df0 data-track opens);
nothing else differs (listings, query_info sizes, durations, every PCM comparison).

## Corrections to what I first assumed

- The fix covers the **pregap** (cursor before the first track) of a data-first disc numbered above 1, and, as a side
  effect, a data first track that starts at sector 0 (the span end becomes -1, which the code replaces by the disc's last
  sector). It does **not** cover a cursor inside a data first track when a pregap precedes it: there
  `firstsector(first) - 1`, like the old `lastsector(0)`, is before the cursor, so the same empty-span loop remains
  (measured: master backend, df60 images, data track open still times out). That case is only reachable by a caller that
  reads a data track as audio; !369 refuses data tracks, master does not. A real cure needs
  `cdio_paranoia_read_limited()` to give up when nothing is readable (library, larger change, not done).
- The gdb samples are from the master build (symbols); the stock 24.04 build was measured only by the hang itself.

## Not done

- No real disc or drive; no hardening of `cdio_paranoia_read_limited()`; no gvfs change (none needed for Track 0 once the
  library is fixed; until then the hang is reachable by `gio cat 'Track 0.wav'` on a data-first disc numbered above 1,
  from master, !369 and !369 + X6 alike).
- The library patch is separate from task 1's FixupTOC patch; both edit `test/cdda_interface/Makefile.am`
  and `.gitignore` next to each other, so applying both needs a trivial merge of those lines.
- Reports to Ubuntu or upstream not drafted beyond the commit message.

## Files

`patches/paranoia-firstlast/` (patch), `export/dev-paranoia-task4-x8/` (export of the commit), `t/gvfs-cdda-hang-debug.py`,
`t/gvfs-cdda-hidden-test.py` (with `OPEN_DATA`), `tmp/in-container-hang.sh`, `tmp/in-container-datatrack.sh`,
`tmp/run-paranoia-firstlast.sh`, `tmp/run-datatrack*.sh`, `tmp/in-container-phase4.sh`, logs under `logs/hang-master*`,
`logs/pf-*`, `logs/datatrack-*`, `SHA256SUMS`. Superseded or aborted runs are kept, named `*-superseded-*` or `*-aborted-*`
(gdb run without `--args`; the first apt stall; an apt error).
