# Addendum to the project knowledge review of 2027-01-01 13:57 UTC: clarifications

The review (`2027-01-01T1357Z-project-knowledge-review.md`) was written from memory and stays as written. This
page lists what needed checking and records each check. Marks: **confirmed**, **corrected** (the right statement
is given here; the review is not edited), **new**, **open**.

**What was changed in the review's text before it was complete:** wording only, for the rules of this public
repository, never a fact. One phrase of Part 3 was removed between the first saved stage (`3c1c65b4`) and the
complete one; four passages of Part 4 were reworded before they were appended; their content is kept in the
private notes.

## The matters to clarify

| # | Matter | Why |
|---|---|---|
| C1 | Both upstream heads now | the code's bases |
| C2 | The commit ids and trees of the branches named in the review | written from memory |
| C3 | The backend installed on the laptop | a change to the machine |
| C4 | The date of the commit the maintainer reviewed | the review says "authored in November, pushed 2026-12-03" |
| C5 | The positions of the nine reviewers on the cut | counted from one reading |
| C6 | The two runs in progress | state at the time of writing |
| C7 | "In commit 2 alone, lead-out for every track gives 106" | a reviewer's figure, not run |
| C8 | The CDDB id `10000c03` | a reviewer's figure, not checked |
| C9 | The six test discs of libcdio commit 2 | listed from memory |
| C10 | "About eighty upstream commits" | a rounded figure |
| C11 | Whether the project's history file covers this stretch | a continuity mechanism |

## The clarifications

### C1. Upstream heads: confirmed

At 14:20 UTC: libcdio main `dac414ae`, gvfs master `7e915c7b`. Both are the heads our branches sit on.

### C2. Branches: confirmed

- gvfs, two commits: `c6c9c758` (tree `733b8cae`), `b8609089` (tree `24bd15d6`).
- gvfs, three commits: `c6c9c758`, `55acd5cb` (tree `4ab60511`), `3ff0def0` (tree `24bd15d6`). The final tree
  equals the two-commit form's.
- libcdio: `730ec230` (tree `00fec9f9`), `ce0553d5` (`1a74d39c`), `69746248` (`c9a96612`).

### C3. The laptop's backend: confirmed

`/usr/libexec/gvfsd-cdda` has the checksum of the build of 2027-01-01 (`08f3f1af…bd98`), the two-commit form's
code.

### C4. The reviewed commit: confirmed, with its date

`5b722652`, author date 2026-11-06; it was pushed to the merge request on 2026-12-03 (the date is from the
status record, not re-read now).

### C5. Positions on the cut: confirmed by a second reading

Move the broken-range check to a request of its own: six (among them the two who answered in fewest words).
Keep it in !369 as it is, strongly: one. Keep it in !369 as a third commit, accepting either: one. Decide by what
the cut tree publishes for reversed and negative ranges: one. Nine in all.

### C6. The two runs: in progress

Both have written their work directories (the middle-tree run has its kit, images and trees; the packets run has
a directory for each of eight packets). Neither has reported. **Open** until they do; their results are not in
the review.

**Update, 14:50 UTC: the middle-tree run has reported (its raw files not yet read by me).** The middle commit
of the three-commit gvfs branch behaves as the state before the broken-range check plus the digit check, with no
mismatch: the 70 regression blocks, 12 Track 0 cases and 6 image blocks identical to the final tree and to the
earlier state; on the image numbered 5 to 7 it lists the broken track with 114 bytes, answers file info, and
refuses the open; on the simulated drive it publishes a size for every one of nine broken tracks, five of them
negative (shown as numbers near 1.8e19), one of 114 bytes, three plausible ones (7,999,266; 8,001,618;
11,524,914); no accepted name that is not digits among 1,173; no driver call for malformed names; no leak
report; commit 1, commits 1 and 2, and all three build on master with warnings as errors. Against the commit the
maintainer reviewed: 62 added and 29 removed lines for the first two commits, 80 and 31 for all three. So the
data the conditional reviewer asked for exist: the cut tree does publish meaningless sizes. The packets run is
still going.

**Update, 15:20 UTC: the packets run has reported (its raw files not yet read by me).** All eight claims
reproduce on unmodified libcdio `dac414ae` (and GLib 2.80), in a container, each with its input, commands and
output. What it adds or corrects:

- `cddb_discid()`: the ids are `10000c03` (numbered 1 to 3), `08000e03` (2 to 4), `00000e03` (5 to 7); the hand
  calculation gives `10000c03`, so C8 is **confirmed**. The wrong ids were the same in five runs, by chance: a
  memory checker reports reads of uninitialised values for the two wrong cases, and with the locals pre-filled
  both come out as another value. `cd-info --no-cddb` does not print the id at all.
- `cd-info`: numbered 2 to 4 loses the second-session and ISO 9660 lines; numbered 5 to 7 with data first loses
  all ISO lines and calls the disc "CD-Plus/Extra" where the control says "mixed mode CD". The three images do
  not reach the check at line 1249; a disc made to reach it prints a different failure.
- FreeBSD (the driver's code in a harness on Linux): numbered 2 to 4 the driver gives the third track the
  lead-out's start, so the sector counts stay 300, 600, 0 with our fix: the error is the driver's.
- Solaris (harness): as before; the real driver's table is zeroed when allocated, which the model assumed.
- cdrdao: one track cannot overflow; a two-track file with an empty data file is enough, and the quoted operands
  are the second track's, as a reviewer computed.
- `cdio_lsn_to_lba()`: overflow from `INT32_MAX - 149` upward.
- CD-TEXT: libcdio's own `cdtext-raw` example shows the misplaced strings on a disc numbered 2 to 4 (it does
  not print a track the disc does not have, so the stray entry under track 1 is not visible with it); a "same as
  previous" mark on the second track makes the decoder reject the whole text; the one-statement fix corrects
  every case tried.
- GLib: the conversion is called first and the first-character checks after it (read in the 2.80 source); the
  installed library converts with the C library's function, which skips the vertical tab; unsigned `"\v-1"`
  is accepted as 18446744073709551615.

So C6 is closed: both runs have reported.

### C7. The figure 106: open

Not run. It follows from the counts we have (107 with commit 3's case, which contributes one line), but it is a
deduction, not a measurement.

### C8. The id `10000c03`: open

Part of the first reproduction packet, which is to compute it by hand and compare.

### C9. The six discs: confirmed

`check_sec_count(1, 3)`, `(0, 3)`, `(2, 99)`, `(97, 3)`, `(97, 4)`, `(250, 5)`, then the extreme case.

### C10. Upstream's pace: corrected

From our first base to `dac414ae` libcdio's main has 83 commits with merges, 53 without. "About eighty" is the
count with merges.

### C11. The history file: new

`HISTORY.md` had a chapter to 2026-12-30. A chapter for 12-30 to 2027-01-01 is added with this addendum.

## State of this addendum

Eleven matters. Confirmed: C1, C2, C3, C4, C5, C9. Corrected: C10. New: C11. Open at first: C6 (two runs), C7, C8; after the two updates above only C7 remains open.

## How this page and the review are found again

- The hand-off in `BRIEF.md` names the review and says it has an addendum.
- `reviews/README.md` has a row for each.
- `HISTORY.md` has a chapter for the stretch that names both.
- The private notes name both first.
