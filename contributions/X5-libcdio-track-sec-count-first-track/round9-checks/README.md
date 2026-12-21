# libcdio fix: the checks made after review round 9 (2026-12-21)

Round 9 found no defect in the code and left questions that only data could answer. Each was put to an experiment.
All runs were in containers or QEMU guests; the numbers below were recomputed or re-read from the raw results.
"Old" is libcdio main (`643d9b5b`), "fix" is main with our commit.

## 1. Can the signed subtraction overflow with a real back end? Yes, with two.

The function ends with `next_lba - start_lba` on a signed type. We had written that a real back end cannot supply
values that overflow it. **That was wrong.**

| Back end | Where a track's start comes from | Can it overflow? |
|---|---|---|
| Linux, NetBSD, Solaris, Windows, NRG images | minute/second/frame fields, converted | no: bounded to 0…755,040 |
| BIN/CUE images | the sheet's index times | no: starts are never negative |
| **FreeBSD** | a 32-bit value straight from the drive's table of contents (`freebsd.c:783`) | **yes** |
| **cdrdao (TOC) images** | sums of track lengths, which can wrap (`cdrdao.c:1001`) | **yes** |
| OS X | converted minute/second/frame | no (inferred; Apple's macro is not in the tree) |

Observed: libcdio's FreeBSD driver code, run in a FreeBSD 15.1 guest with the `ioctl()` answers supplied by the
test program (`freebsd-mock.c`), reports

    track.c: runtime error: signed integer overflow: 2147483647 - -1 cannot be represented in type 'lba_t' (aka 'int')

and a crafted cdrdao TOC file does the same. Not shown: that a physical drive on FreeBSD hands such a table through.

**Candidate fix** (`candidate-unsigned.diff`, one line): subtract as unsigned. By then the function has returned 0
unless the next start is above the track's own, so the difference fits. With it the sanitizer grid goes from 314
overflow reports to 0, every return value stays the same, the 27 images are identical.

## 2. The count a reviewer could not reconcile: 2,127 against 1,372. Both are right.

The fake driver now records every index it is asked for (`fake2.c`, `q1-out-of-range-index-counts.txt`). On the old
code, with a driver that does not check its index, 2,127 of 13,824 cases ask for an index outside the table. The
memory checker reported 1,372 of them. The other 755 read 108 to 1,016 bytes before the table, inside another live
allocation, where the checker cannot see it. With the fix: 0 and 0.

## 3. The `make check` documentation error was our own set-up

`doc/version.texi` is built only in maintainer mode, which the project's `autogen.sh` switches on and we had not.
Configured as the project does: `make check` exits 0 on main and on main with the fix; with only the test hunk it
exits 2, `bincue` being the one failure. The sentence about this error leaves the pull-request text.

## 4. The other caller: `cdio_guess_cd_type()` benefits

`cd_types.c` uses the function to bound its reads of a data track. Images with a real ISO 9660 data track
(`q3-data-track-guess.txt`):

| Layout, numbering | old | fix |
|---|---|---|
| audio, audio, data; 1 to 3 | ISO 9660 recognised | the same |
| audio, audio, data; 2 to 4 | **not recognised** (length 0) | recognised |
| audio, audio, data; 5 to 7 | **not recognised** | recognised |
| data, audio, audio; 1 to 3 and 2 to 4 | recognised | the same |
| data, audio, audio; 5 to 7 | **not recognised** | recognised |

No sanitizer report in any run. `cd-info`'s own output does not change (its own loops decide what it prints; X13).

## 5. The 4,851 combinations a reviewer counted: confirmed, and none is a usable disc

Every first track, count and track number 0…255 through the real function: with the fix, 4,950 cases with a track
in 1…99 are refused because the last track computes to 255, the library's error value; 99 of them have the count
255 itself, which leaves the reviewer's 4,851. In none are first, last and track all within 1…99. The old code
refused 82,075 cases in which all three are within 1…99 (every numbering above 1); the fix refuses none.

## 6. Does a test protect the guard line? Not the BIN/CUE one; a candidate does.

With the guard line removed, `bincue` and `track` still pass: the image drivers never report such numbers.
**Candidate test** (`candidate-test.diff`, 3 files, +73 −2): a small driver inside `test/driver/track.c` that
reports the first track and count it is told to; discs starting at 1, 0, 2, 97 and 250, every track 0…255. With
the guard: passes. Without it: fails with eight lines such as

    Incorrect: track 100 of a disc with 99 tracks from 2 has 100 sectors, not 0.

It needs the library's private header, so the test's include path gains `lib/driver`.

## 7. Other platforms

| Platform | How | Result |
|---|---|---|
| FreeBSD 15.1 (clang 19), QEMU | autotools and Meson, three trees | `bincue` passes on main and with the fix, fails with only the test hunk (the same eight lines as on Linux) |
| NetBSD 11.1 (gcc 12), QEMU | autotools, three trees | the same; Meson not run (could not be installed) |
| Windows, MinGW cross build under Wine | `bincue.exe`, three trees | the same; full suite and Meson cross build not run |
| FreeBSD driver code with supplied `ioctl()` answers | first/last 0–2, 5–7, 97–100 | old: a track of another disc answered, and for 5–7 a read outside the driver's table; fix: right lengths or 0 |

The project's own CI (read from its workflow files) runs on pushes and pull requests: Linux gcc and clang with
sanitizers, macOS, Windows MSVC and MSYS2, each with tests; no BSD or Solaris job.

A CD with a chosen table of contents cannot be had from QEMU's emulated drive (its table is fixed at one track
numbered 1; read in QEMU's source, upstream master).

## 8. Has it been reported before? Not found.

Searched the project's issues and pull requests, open and closed (`search.txt`): several changes concern numbering
above 1 in individual drivers (#85, #115, #122, #129, #132) and #34 is the change that introduced the second error;
none covers this function. One search term hit the rate limit once and is partly unchecked.

## Not run

Solaris, AIX, Windows ASPI/ioctl and OS X back ends (read, not run); NetBSD with Meson; a physical disc numbered
above 1; a physical drive on FreeBSD.

## Added the same day: the three commits together

The fix, the candidate test and the candidate overflow change as three commits
(`../patch-r10-three-commits/`), each checked out and tested exactly: `make check` exit 0 and Meson clean on each;
the sanitizer grid on the third (`three-commits-sanitizer-grid.txt`): 0 overflow reports where the fix alone had
314, every return value the same. With one more case (track 1 at sector -1, the next at the largest value) the
`track` test fails without the third commit's change under the flags of the project's clang-ubsan workflow and
passes with it; with gcc and no sanitizer it passes either way. That case is part of the third commit.

## Added after review round 10: the revised commits

`../patch-r11-three-commits/` replaces `../patch-r10-three-commits/` as the branch for the pull request
(`9054b91e`, `11432960`, `e8aa9855` on `643d9b5b`); no library line differs. Changes, runs and results:
`reviews/2026-12-21T1637Z-gvfs-369-libcdio-round10-findings-and-final-texts.md`, sections 3 and 4. Two statements
above are corrected there: the cdrdao case reaches the subtraction only through an overflow in the cdrdao parser
itself (`cdrdao.c:1001` is the `START` addition, not a sum of track lengths; registered as X15), and the new
`track` test now also passes on FreeBSD, NetBSD and under Wine.
