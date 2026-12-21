# Project knowledge review, 2026-12-21 04:37 UTC

Written from what is in mind at this moment, without re-reading files or logs, at the owner's request, to keep
knowledge, reasoning and state across a break in the working session. Parts 1 to 5 are appended in order and saved
as they are finished. A separate addendum with the same date and time in its name checks this page against the
records; this page is not rewritten afterwards. Where something is uncertain it says so.

Earlier pages of the same kind: `2026-12-15T2305Z-project-status-review-operative-knowledge.md` and its addendum.

## Part 1. Summary of the project and its present state

**What the project is.** It finds and fixes the Linux Bluetooth defects met in daily use on one laptop (a QCA9377
controller, USB ID `13d3:3503`, Ubuntu 24.04, kernel 7.0.0-44, BlueZ 5.72), and every other defect met on the way.
Each one is registered with evidence, traced in source, reproduced where possible in emulation, fixed, tested,
put through outside review, and then sent upstream by the owner himself. The original defect (the controller
stopping to answer during wideband calls, BT-1) is solved at its cause since the autumn; the project lives on the
defects found since.

**The method as it stands in December.** Work for others arrives finished: the reading, the experiments and the
tests are our homework, and a maintainer gets the result with its reasoning. Disagreements and doubts are settled
by data, not by counting reviewers and not by "nobody showed it happens". Review requests are written in neutral
words and never narrow what a reviewer may say. Anything sent, posted or pushed outside is the owner's own act.
Nothing touches the laptop's Bluetooth, kernel or firmware without his word. Upstream is read every day.

**Where things stand on 2026-12-21.**

- **What happened on 12-18:** the owner asked whether we were stuck. A full reading of upstream showed that the
  gvfs maintainer had reviewed our merge request !369 a second time on 12-10, and that his notification had lain
  unread for eight days while our records said "waiting for the maintainer". Since then gvfs has been the work in
  hand, with a libcdio fix that grew out of his third request.
- **gvfs !369** (the audio-CD backend refusing invalid track names): a final revision of two commits exists, was
  run on a real disc on the laptop, and has passed nine outside review rounds without a code defect in the last
  two. **Not pushed.**
- **libcdio** (`cdio_get_track_sec_count()` confuses track numbers with the track count): one commit with a
  regression test, ready as a pull request; a per-track range guard was added after an experiment overturned a
  decision of mine. Round 9 asks for two wording changes in its message and text. **Not opened.**
- **Round 9** was run by the owner although I had marked its request as held (I had judged the work incomplete).
  Seven reviewers answered: no code defect; several findings that need data. Two helpers are running to produce
  that data and to close limits (a virtual CD drive with the real gvfs daemon; libcdio on other systems; an
  integer overflow; a test that protects the new guard).
- **Two other upstream obligations** have review documents written on 12-18 and no reviewer answers yet: the reply
  to Qualcomm's firmware offer of 12-07 (CO-25), and the second version of the SCO fix promised on the list on
  12-05 (CO-02 v2).
- **U36** (a headset disconnected by hand reconnects by itself): measured on the laptop and in an emulator; two
  candidate fixes built and compared; the first candidate is the one I recommend; the owner has not yet said so
  himself. Suspended since 12-18 in favour of the upstream obligations.
- **BT-31** (profiles connected while the device shows as not connected): found in the emulator, then found to be
  fixed upstream by the Bluetooth maintainer; verified by us on two kernels differing only by that fix. Waits for
  the fix to reach mainline.
- **Ready and waiting only for the owner's send:** CO-44 (a kernel fix with its test). Several more packages are
  marked ready without a recent review round.
- **Open questions to the owner** are listed in section 15 of parts 3 and 4.

## Part 2. Table of contents

1. Mission, machine, people, and the shape of the work
2. The owner's decisions and standing wishes, with their scope and reasons
3. gvfs !369: the defect, the maintainer's two reviews, the final revision, its tests
4. libcdio: the sector-count defect, the fix, the guard experiment, neighbouring defects
5. The review rounds 7, 8 and 9 on gvfs and libcdio: what each found and what we did
6. The other two upstream obligations: Qualcomm's firmware offer (CO-25) and the SCO fix v2 (CO-02)
7. U36: the headset that reconnects after Disconnect
8. BT-31: connected profiles on a device shown as not connected
9. X9: the BlueZ CI bot's false "resend" mail
10. Packages ready or nearly ready (CO-44, CO-43, CO-27, CO-46 and others)
11. The Shure incident of 12-17 (U21 with U11) and the desktop audio layer
12. Defects registered in this period
13. Continuity of knowledge: the assessments, the start-up print, what is delivered and what is not
14. Mistakes of this period, their corrections, and what they teach
15. Open questions for the owner
16. Workstreams: running, finished, suspended, pending
17. Operational knowledge: tools, helpers, the save path, traps

## Part 3. Short form

### 3.1 Mission, machine, people, shape of the work
One laptop, one owner, one public repository with private companions. Defects get ids: `BT-n` (Bluetooth defects
of the investigation), `U-n` (what a user meets), `X-n` (other projects), `CO-nn` (contribution dossiers), `S-nnn`
(a private ledger for sensitive findings). The current record is `docs/STATUS.md`; the register is
`docs/issues.md`; `BRIEF.md` is the concentrated state with a hand-off block; `HISTORY.md` tells the story;
`reviews/` holds requests and findings pages; `contributions/` the dossiers; `results/` the experiment folders.
Outside reviewers (numbered 1, 2, 3, 6, 7, 8, 9) answer self-contained documents the owner carries to them.

### 3.2 The owner's decisions and wishes
- Finished work to maintainers, not questions (12-15).
- Reviews are opinions; reasoning over rules (12-13, 12-14).
- Check upstream obligations at least daily, including his mailbox (12-18).
- Do the homework before offering a maintainer a choice; a pull request is the better form for libcdio; run on
  the real disc (12-18).
- Decide by data, not by votes or by absence of evidence (12-19).
- Do not start a review round while we can still close gaps ourselves (12-21, as a question; I agreed).
- Review requests in neutral wording; never tell reviewers what not to say (12-02, again 12-21).
- No code on the main machine without examination (12-08); Bluetooth actions on the laptop only on his word.
- Self-contained review documents: the whole context in one file, nothing pointing into the repository.

### 3.3 gvfs !369
Unchecked track numbers from file names reached the CD library: `Track 99.wav` on a 13-track disc kept the drive
busy for minutes, `Track 257.wav` returned track 1. The fix parses strictly, opens only audio tracks inside the
disc's range, and fails cleanly on a bad sector range. The maintainer asked on 12-10 for four things; the final
revision answers them with two commits (leak fixes; the change), plus two points found in review and proved by
experiment: Track 0 only before an audio first track, and one sector lookup for file info. Run on the real
13-track disc: bad names refused, 13 of 13 tracks identical to a direct read.

### 3.4 libcdio
`cdio_get_track_sec_count()` compares a track number with the number of tracks. On a disc numbered 2 to 4 current
code gives 300, 600, 0 for tracks of 300, 150, 450 sectors; on 5 to 7 it gives zeros. The fix compares with the
first and last track numbers and keeps a per-track guard (1 to 99). A fake-driver experiment (13,824 combinations)
chose that guard over a reviewer's wider one. Two neighbouring defects were observed with `cd-info`: a wrong CDDB
disc id and lost output lines.

### 3.5 Rounds 7, 8, 9
Round 7: push; libcdio report outdated; two minority code points, both later proved real. Round 8: no code defect;
I declined a guard on a vote and on "no driver was shown"; the owner objected; the experiment overturned me.
Round 9: no code defect; wording objections; several findings needing data, now being produced.

### 3.6 CO-25 and CO-02 v2
Qualcomm's engineer offered firmware files on 12-07; today's kernel would never load them under their names on
this laptop (a board suffix), so a test must place them under the plain names; a reply with two questions is
drafted. The SCO fix v2 has a self-contained request since 12-08, re-issued 12-18 with the state of the tree. No
reviewer answers to either yet, as far as I know.

### 3.7 U36
The headset itself ends the link and pages back when the disconnect comes within about 0.6 s of a streaming
transport; refused, it pages three times and stops; BlueZ's refusal ends when the link ends. Candidate A: the
kernel's reject list for 10 s without the `Blocked` property. Candidate B: accept and end the link. A wins on what
the desktop shows; its cost: other programs' own connections fail or are late during the hold. A test in
upstream's own form exists and fails on unmodified BlueZ.

### 3.8 BT-31
A security event arriving before the remote features are read made the kernel mark the link connected and skip the
"device connected" event. Fixed upstream by `029fb4b08860` (not ours). Verified: 37 of 100 before, 0 of 100 after.

### 3.9 X9
Two patch sets for the BlueZ CI bot (the mail; the sync), round-5 request written 12-14; nothing posted; whether
the reviewers ever had it, I do not know.

### 3.10 Ready packages
CO-44 needs only the owner's choices and send. CO-43 needs a re-check on a newer tree. CO-27, CO-46, CO-20, CO-21,
CO-23, CO-37 are marked ready or under review without a recent round. Nothing new was sent since 11-26.

### 3.11 The Shure incident
The Shure came up with its microphone in use and the sound on the laptop's speakers. Three stored choices in the
session's audio manager, made in the Sound panel on 12-14 within half a minute, explain all of it. Not a Bluetooth
failure. The owner has not answered whether I should switch it.

### 3.12 Defects registered
X10, X11 (gvfs), X12, X13 (libcdio), third occurrence of U21 with U11; BT-31 updated.

### 3.13 Continuity
Two assessments (12-14, 12-16) found the same gap three times: what is written down best does not reach the next
working context; only pointers do. A start-up proposal waits for the owner. The start-up print still names a
transcript path that does not exist after a resume.

### 3.14 Mistakes and what they teach
Unread maintainer mail; carrying a helper's table without its limits; a conclusion beyond what a run recorded;
deciding by votes; "no driver was shown"; starting a round with closable gaps; steering reviewers' answers; wide
tool outputs.

### 3.15 Open questions for the owner
A as U36's candidate; the start-up proposal; blank CD-Rs and burning; the Shure; the archive budget; a daily check
without a session; CO-44's send; the form and timing of the pushes.

### 3.16 Workstreams
See the table in part 4.

### 3.17 Operational knowledge
`devtools/save <message file>`; one simple shell command per call; helpers by message; raw logs with real
addresses only in the untracked archive; the publish scan refuses addresses, e-mail-like strings, UUIDs and one
path word.

## Part 4. Detailed form

### 4.1 Mission, machine, people, and the shape of the work

- **The laptop** is in daily use. Its Bluetooth controller once died during wideband calls until power was
  removed (BT-1). The cause: its USB ID was missing from the kernel driver's table, so it ran its ROM firmware;
  the upstream entry (by another author) makes the driver load a firmware patch. Stock kernels since 7.0.0-43
  carry it. Hard-won local facts that still bind: never reload the Bluetooth modules on the running system (it
  killed a healthy controller), a cold power-off is the only demonstrated recovery, and tests of our own code run
  in containers or QEMU guests, never on the host.
- **People.** The owner decides, signs and sends. Outside reviewers are reached only through him: he carries a
  self-contained document to them and pastes their answers back. Upstream: the kernel Bluetooth list and its
  maintainer; BlueZ; GNOME's gvfs (maintainer Ondrej Holy); libcdio (GitHub, `libcdio/libcdio-C`); a Qualcomm
  engineer on the CO-25 thread; Ubuntu for backports.
- **Shape of one item:** observed → registered → traced → reproduced (emulation first) → fix → tests → review
  rounds until nothing is found → the owner sends → applied → released → in the laptop's packages. "Sent" is not
  "accepted"; "passes in emulation" is not "works on the laptop".
- **Records and their roles.** STATUS's submission rows are the authority for upstream state; issue rows and
  BRIEF follow. A findings page never silently changes: corrections are dated and the old wording stays visible.

### 4.2 The owner's decisions and standing wishes

Each with its date, scope and reason as I understand it. Where the application is my reading, it says so.

1. **Finished work to maintainers (12-15).** "We should not be creating work for maintainers." Decided for U36
   when six reviewers advised asking the list first. Reason: research, experiments and tests are our homework; a
   maintainer shown the solution with its path can judge it. My reading, agreed that day: a tested patch (RFC
   where the semantics are the maintainer's), a short mail, the alternatives as results.
2. **Homework before a choice (12-18).** When I offered to put two open gvfs points to the maintainer as a choice,
   he said: fetch what is needed, investigate as deep as we can, then decide. Result: both points were real and
   were fixed.
3. **Data, not votes (12-19).** After I declined a reviewer's guard with "no driver was shown to report such
   values" and settled other points by counting reviewers: "we should base our decision not on the balance of
   votes, but on the data". A removed guard is a behaviour change until an experiment says otherwise.
4. **Daily upstream check (12-18).** After the unread gvfs review: at least once a day and first in a session;
   list archive and his mailbox, including unread GitLab and Launchpad notifications. "Waiting for the maintainer"
   is a claim with a date.
5. **No round while gaps are closable (12-21).** He asked why a round starts if the work is incomplete: reviewers
   will only name the incompleteness. I agreed and marked round 9 as held. He ran it anyway, which is his right;
   its answers are useful, and the gaps are still being closed.
6. **Neutral wording to reviewers (12-02, 12-21).** Never narrow what they may say. On 12-21 I had offered a menu
   ("no objection" or an objection) and called the round the last: "you told them to shut up". The wish for a
   clean go is a goal for the work, not wording for the request.
7. **Reviews are opinions (12-14); reasoning over rules (12-13).** Advice is recorded as reasoning or as a
   recommendation unless he says it is a rule. His own remarks are not to be turned into rules either.
8. **The machine (12-08).** No code on the main machine without examination; controller firmware is probably
   fine with sensible measures. Bluetooth, kernel, module and firmware actions on the laptop only on his word,
   each time. On 12-18 he allowed the real-disc run ("the disc is connected, you can run"), which I took to cover
   installing the rebuilt audio-CD backend; I told him so before and after.
9. **Sends.** He sends kernel and BlueZ mail and opens merge and pull requests himself. A reviewer's "push" or
   "send" is never his yes. He chose a pull request as the form for libcdio (12-18).
10. **Self-contained review documents (12-18, restated).** Everything in one file, nothing pointing into the
    repository, dated name in UTC with the reason and the round; one document per item; a pinned link afterwards.
11. **Sensitive findings** live only in a private ledger; nothing public points at them. **No tool or model
    names** in public files; neutral public wording; he is "you" or "the owner".
12. **Not decisions, although they may look like it:** the first candidate for U36 (my recommendation; a reviewer
    agreed; he has not said it); the draft pull request for the CI bot's second patch set (his stated preference
    with a reason, opening and order undecided); the start-up proposal (mine, waiting).

### 4.3 gvfs !369 in detail

**The defect.** gvfs's `cdda` backend presents `Track N.wav` files. `do_open_for_read()` took the number with
`sscanf("Track %d.wav")` and handed it to libcdio-paranoia unchecked. For a track not on the disc the library
returns a negative error code where a sector is expected; the first read then sends the drive seeking. The
library's track number is 8 bits wide, so 257 wraps to 1.

**History.** Our first merge request (!368, read-ahead limit) was merged on 11-26. !369 had six outside rounds and
was pushed as one commit on 12-03 (`5b722652` on master `926dd3cd`). The maintainer's first review (11-26) had
four points, all answered in that push. His second review (12-10): (1) `has_pregap()` should take the sector
values; (2) file info should answer for the hidden pregap track too; (3) report the libcdio function upstream;
(4) leak fixes as a separate commit.

**"Track 0".** libcdio-paranoia calls the audio before the first track (the initial pregap) track 0. It gives it
a sector range whenever the first track starts above sector 0, without looking at the first track's type. gvfs
opens `Track 0.wav` by name and never lists it.

**The final revision** (in the working clone, branch `r8`; patch files in the dossier's `revision-369-20261218-final`):
- Commit 1, `1dc3993b`, leak fixes only: five error objects never freed (open, three in file info, the busy path
  of unmount, the last found while splitting) and the copy of the name in the parser. gvfs's
  `g_vfs_job_failed_from_error()` copies the error, so the caller must free its own.
- Commit 2, `c1ed15b9`: strict parsing with `g_ascii_string_to_unsigned()` (0 to 99, leading zeros allowed, no
  sign, no trailing text); a shared range check (`get_track_range()`: first and last valid, 1 to 99, in order);
  `is_audio_track()`; `has_pregap()` taking the two sectors and requiring an audio first track; open and file
  info both look the sectors up once and only for Track 0 or a valid audio track; listing from the first to the
  last track number; metadata indexed from the first track, with no entry for Track 0; a clean failure naming
  libcdio when a sector range is bad at open.

**Why the two extra points went in.** Round 7's minority raised them; four reviewers said leave them. The owner
said investigate. On a disc image with a data track after a pregap (INDEX 00), every earlier version returned the
data track's pregap as a WAV stream (it begins with the CD-ROM sync pattern); the one-line condition refuses it
and changes nothing else in any test. The double lookup in file info was the very pattern the maintainer had
flagged in open.

**Tests, and what each shows.**
- A simulated-drive harness (70 output blocks) and BIN/CUE images through the real library: behaviour equal to
  the reviewed revision except where intended. Limit: the harness compiles parts of the backend against stand-in
  job types.
- A leak run with stand-ins that behave like the real error functions: six leaks on master, none on commit 1 or
  the final code. The earlier harness could not have seen them: its stand-in freed the error itself.
- Upstream's current configuration (it now needs GLib 2.91): built on Fedora rawhide, results identical. gvfs
  master (`32c17da9`) is 31 commits past our base, none touching the file; the rebase is clean.
- **A real disc on the laptop** (12-18): Ubuntu's gvfs 1.54.4 source with the merged read-ahead change and the two
  commits, installed in place of the backend; ten bad names refused at once, file info refused for Track 0 and
  14, the listing as on 12-02, the PCM of 13 of 13 tracks identical to a direct `cd-paranoia` read. The disc has
  no pregap and starts at track 1, so it proves no regression, not the new Track 0 behaviour.
- The laptop still runs that backend; the previous one is kept beside it (`gvfsd-cdda.before-20261218`), and an
  older `.prev` too.

**Known limits (being reduced).** No physical disc with hidden audio, numbering above 1, or data first; nothing
through a mounted file system for Track 0; an audio first track does not prove an audio pregap (the CD-i Ready
format, named by reviewers, documented, not seen by us); file info and listing still answer for an ordinary track
with a broken sector range where open refuses (left out on purpose: it changes what is listed).

**Texts ready:** four replies, a push comment, a short description update (its wording was never shown to
reviewers; reviewer 7 noticed). The reply to request 3 needs the libcdio pull request's link, so libcdio goes first.

### 4.4 libcdio in detail

**The function.** `cdio_get_track_sec_count(p_cdio, u_track)` in `lib/driver/track.c`. Releases 2.1.1 and 2.2.0:
`if (u_track >= 1 && u_track <= count) return lba(u_track+1) - lba(u_track); return 0;`. Commit `a790e8c2`
(2025-09-04, made for the last-track case, citing a gvfs issue) added "if `u_track == count` use the lead-out",
which on a disc numbered 2 to 4 makes track 3 run to the lead-out (600 instead of 150) and still refuses track 4.
2.3.0, 2.4.0 and main are identical there.

**Why gvfs showed "0, 0, right" on a disc numbered 5 to 7:** gvfs takes durations from this function for every
track but the last, and computes the last from the lead-out itself.

**Our commit** (in my copy `libcdio-final`, rebased onto main `643d9b5b` of 12-20; patch file in the X5 dossier):
compare with `cdio_get_first_track_num()` and `cdio_get_last_track_num()`; use the lead-out for the actual last
track; keep the existing checks of the two sector numbers; **a per-track guard** `u_track < 1 || u_track > 99`;
a test in `test/driver/bincue.c` with sheets starting at 1, 2, 5 and 97 on a four-sector image (expected 1, 1, 2),
also asking for the numbers just outside. It fails with only the test applied (eight lines) and passes with the
fix, under autotools and Meson.

**The guard experiment (12-19), the reason and the result.** The old code refused track 0 always, and anything
above the count. Our first fix trusted the driver's first and last. A reviewer proposed refusing when the
reported range is odd (first below 1, last above 99, first above last); another saw no need; I declined on a vote
and on "no driver was shown to report such values". The owner objected. A fake driver inside the libcdio tree
reported any first track F and count N; every requested track 0 to 255; two lookup styles (checking, and indexing
a heap array unchecked); AddressSanitizer and UBSan; one process per case; 13,824 cases per build.
  - Old code: 1,075 nonzero answers outside the valid range; 1,372 out-of-bounds reads with the unchecked driver.
  - Our first fix: 603 such answers, of which 598 where the old code refused (track 0 with F = 0: 4; tracks 100
    and above: 594); no out-of-bounds read.
  - The reviewer's range guard: none, but it refuses 503 valid tracks the fix answered (a disc reporting first
    track 0 with three tracks loses tracks 1 and 2).
  - A guard on the requested track: none, and refuses none of the valid ones. Adopted.
  - Reading all back ends: Linux and the image drivers validate numbering; FreeBSD, NetBSD, Solaris, AIX and two
    Windows paths take the drive's numbers unchecked. I read Linux, Solaris and FreeBSD myself.
  - 27 crafted image files: the 15 with bad numbering are refused by the drivers at open; so through images the
    situation is not reachable; through a real drive on the unvalidating systems it is, by reading.
- **What the guard does not do** (reviewers 2 and 7): on a malformed range such as first 99 with three tracks, a
  request for track 99 passes and the function then looks up track 100. The guard is about the requested number.
- **What the test does not do** (reviewers 2, 7, 9): remove the guard line and the BIN/CUE test still passes,
  because that driver never reports odd numbers. A separate small test with a fake driver is being tried.

**Neighbouring defects seen with `cd-info`** on one layout numbered 1 to 3, 2 to 4, 5 to 7: the CDDB disc id is
`10000c03`, `08000e03`, `00000e03` (the first is right by hand; the loop in `cddb_discid()` starts at track 1,
and reviewers add that the wrong values come from a variable never set, so they need not be stable); and with a
data track the "session" and "ISO 9660" lines vanish above 1 (a loop compares a track number with the count).
Registered as X12 and X13. The two loops in `cdinfo-linux.c` are in a program the project does not build.

**Open on libcdio (helpers running):** whether the subtraction of two sector numbers can overflow with numbers a
real back end can deliver (I had written "they come from minute, second and frame fields"; reviewers 2 and 9
point out FreeBSD reads a raw 32-bit number from the drive, so the sentence is too broad); the other in-tree
caller (`_cdio_read_block()` in `cd_types.c`, feeding the disc-type guess) whose behaviour changes on discs
numbered above 1; whether the "documentation-build error" at the end of `make check` is the project's or our
container's (never checked); a count that reviewer 7 could not reconcile (2,127 bad indexes by arithmetic against
1,372 sanitizer reports); 4,851 combinations where first + count − 1 = 255 is indistinguishable from the error
value (reviewer 6; not real discs); builds on FreeBSD and NetBSD; a Windows cross-build; what the project's own
automated checks cover.

**Wording to change after round 9:** the message and the pull-request text say the old comparison refused numbers
above 99 "whatever the driver reports"; it refused only above the count. Reviewer 7's replacement: keep refusing
track 0, and explicitly reject numbers above 99 even when the driver reports a larger range. Also: name the
documentation error or drop that sentence; restructure two sentences that one reviewer read as having unbalanced
parentheses (they are balanced in our file); fix the typo "an the next" in the comment we already edit; perhaps
"on the mixed-mode image I tested" for the lost lines.

### 4.5 The review rounds 7, 8 and 9

Each round is a self-contained request in `reviews/`, the reviewers' full texts kept privately, and a findings
page in `reviews/` (rounds 7 and 8 have one; round 9's is still to write).

- **Round 7 (12-18), six reviewers.** Both commits could be pushed. The libcdio report I had drafted quoted the
  2.2.0 function and was stale; reviewer 6 supplied a rewritten report and a two-line fix, having run it.
  Two reviewers (2 and 8) asked for the double lookup to go; reviewer 2 asked for the audio-first-track condition;
  four advised leaving the code. I first sided with the four. The owner's "do the homework" turned both into
  experiments, and both went in. Also from this round: the commit message must say which revision ran on a real
  disc; two more defects in the same file (X10, X11).
- **Round 8 (12-18), six reviewers.** No code defect. Adopted: comment and message wording, the libcdio test for
  tracks 97 to 99 and track 0, text corrections. Declined on weak grounds: the range guard (see 4.4). A known
  limit entered here on the reviewers' word: CD-i Ready.
- **Round 9 (12-21), seven reviewers.** I had written the request as a final check with a two-way answer and a
  list of eight limits, then marked it held when the owner questioned starting a round with closable gaps. He ran
  it. Outcome: no code defect; reviewer 7 objects to the "above 99" wording in the libcdio message and text;
  reviewer 1 to two parentheses (not reproduced in our file); remarks that are real findings (4.4, "Open on
  libcdio"). Reviewer 6 ran the function over all 256 × 256 × 256 combinations and reports about 1.86 million
  out-of-range answers and about 11 million out-of-range lookups on main against none with the commit. Reviewer 9
  ran 16.7 million combinations against his own model with no failure. Reviewers 2, 3 and 7 recomputed our 503.
  These are their reports; I have not rerun them.
- **What the three rounds teach about reviewers:** they agree easily on verdicts and differ on details; the
  details are where the value is; a minority point is not a weaker point; a unanimous "push" does not mean nothing
  is left to learn (each round after a unanimous push still found something true).

### 4.6 The other two upstream obligations

**CO-25, Qualcomm's firmware offer.** Our report of 10-29 described the hang on ROM firmware; the Qualcomm
engineer first said this chip is not the family the driver table assumes; our reply of 11-24 asked three
questions; on 11-26 he answered the first: the firmware files the kernel loads today are not the intended ones
for this chip, he would try to publish the right ones, and the current ones may be used as a workaround. On 12-07
he sent a link to a commit in a personal repository adding two files with a `_0023` board suffix. What we
established on 12-08, reading only: the commit is unsigned and the repository new, but the mail passed the
vendor's domain checks; the new patch file carries the same version number as the current one at the place the
kernel reads, so the log cannot tell them apart; the configuration file differs in what looks like radio
calibration; and **the kernel would never ask for either file on this laptop**, because the controller reports no
board id and the driver adds the suffix only when it does. A test therefore means placing them under the plain
names in the firmware override folder, with a rule that refuses a changed USB identity on that port, a cold
boot, a comparison by file hash, days of use counted by the trial tooling, and a rollback. Nothing is installed.
The review document of 12-18 proposes a short reply with two questions (are the plain names what he intends; is
the 0x0023 configuration right for a module without a board id) and three options for timing; my reading was to
reply first and test after about three working days even without an answer. No reviewer answers yet. His mail
is two weeks old.

**CO-02 v2, the SCO fix.** v1 (three kernel patches and a test) went to the list on 10-27 and was withdrawn by us
on 12-05 because one of its patches can deadlock on trees lacking a certain commit. v2 refuses a new SCO
connection that would reuse a link being torn down, instead of waiting for it. The central question for
reviewers: does refusing still close the race that v1's third patch closed? We have a measurement, not a proof.
The request written 12-08 was never given out; I re-issued it on 12-18 with a section on what moved: both patches
still applied to the tree of 12-17; nothing was rebuilt or retested there; five newer commits touch the same
ground (one moves the SCO timeout work, one changes connection teardown for LE, one is the upstream fix of BT-31).
Before any send it needs a rebuild and the tests on the tree of that day.

### 4.7 U36 in detail

**Mechanism, as measured on the laptop with the Sennheiser.** On `Device1.Disconnect` BlueZ closes the profiles
and arms a 2 s timer before it would cut the link. The headset ends the link itself first and, if the disconnect
came within about 0.6 s of a streaming audio transport (the interval runs from the stream's suspension to the
first profile going "disconnecting", not to the link's end), pages back 1.3 to 1.5 s later. The kernel accepts;
BlueZ's 2015 refusal of incoming services "while disconnecting" no longer applies because its timer was removed
when the link went down; the device is trusted, so its services are authorised at once. Refused at the kernel,
the headset pages three times (within about 7.6 s) and gives up. Upstream BlueZ has a newer policy timer that
connects audio profiles 2 s after any link to a bonded device appears, so there even a bare returned link ends
connected. The Hands-Free Profile says both sides wait for a user action after an explicit release.

**Two candidates and nine criteria fixed beforehand.** A: on Disconnect, put the device's classic address on the
kernel's reject list for 10 s from the link's end, without the `Blocked` property; the three D-Bus connect calls
release it. B: let the link come back, end it at once, refuse service authorisation, keep the policy timer off.
In the emulator (two guests, virtual controllers, a fixture that ends the link and pages): A rejects every page
and the device never shows connected; B keeps profiles away but the peer returned about six times in 10 s as real
links, `Connected` flickered, and it missed links when BT-31 removed the event it relies on. My reading: A.

**A's cost, corrected twice.** I first wrote that a hold does not hinder the host's own connections, from runs
where only the link came up; a reviewer's remark and the kernel's source showed the opposite: when a link comes up
to a listed address the kernel sets up no channel on it. Measured: a plain client socket to a held device fails
when the policy plugin is off, exactly as for a blocked device, and is about 2.5 s late on upstream as it is
(the policy timer's activity lets the waiting channel go; inferred from the order of lines). The kernel's entry
survives an adapter power cycle; it is cleared at the daemon's start, also after a hard kill; a peer still paging
when the hold ends gets in. Other management clients see the hold as a block and an unblock.

**A test in upstream's own form** (`test_disconnect_return.py`, three tests) fails on unmodified BlueZ and passes
with either candidate. One of thirty runs of its "peer connects later" test failed because of BT-31; with the
upstream kernel fix that goes away, so the cover letter should not lean on BT-31.

**State:** suspended since 12-18. Next, when resumed and when the owner has named the candidate: the patch in
upstream form (naming, message, the D-Bus documentation of Disconnect, the interplay with a real block), a cover
letter stating the measured costs, review rounds, a run with the headset on the laptop on his word (a patched
daemon is a change to the machine), the second headset.

### 4.8 BT-31 in detail

Seen first as 2 in 80 emulator runs on upstream BlueZ: the peer's profiles connect, `Device1.Connected` stays
false, the daemon logs "Authorization request for non-connected device!?". Kernel side: an authentication or
encryption event arrives before the remote features are read; the connection is marked connected early; the later
path that would send the management "device connected" event is skipped. I had kept the kernel explanation in the
private ledger as a candidate (S-002) pending the owner's word. On 12-18, while listing new commits for the SCO
document, I found upstream commit `029fb4b08860` by the Bluetooth maintainer (dated 12-03, citing a BlueZ issue)
describing exactly this and sending the event whenever a link reaches the connected state. So the question of
publishing was overtaken. Verification by the emulator helper: two guest kernels differing only by that commit
(the three files), the reproducer at the worst timing: 37 of 100 anomalous before, 0 of 100 after; the event never
sent twice; no kernel warning. The rate depends on timing and kernel build, so 37 % is not comparable with the
earlier 2 in 80. The fix was only in the Bluetooth development tree when I looked; the commit it names as the
origin is in every stable line from 6.12. Remaining: wait for mainline; then stable and Ubuntu requests, which are
sends and therefore the owner's. Not checked: that the laptop's kernel has the originating commit (very likely).

### 4.9 X9, the CI bot

The BlueZ project's CI bot mails submitters that a series "was never applied" and "must be resent" when it is in
the tree; we received such a mail on 12-12 for our own applied test. Two patch sets on local branches of a clone
of the bot's repository: A (three commits) fixes the mail, B (four commits) fixes the synchronisation behind it.
Round 4 was weighed on 12-14; a round-5 request shows both as a pair, B as a draft pull request (the owner's
preference with his reason; whether and in which order to open is undecided). Nothing posted. I do not know
whether the round-5 link was ever given to reviewers; no answers came. The bot's main branch had not moved when
last looked (12-16). I do not hold the bot's failure mechanism in detail now; it is in the dossier.

### 4.10 Packages ready or nearly ready

From the contributions register as read on 12-18 (states may have aged):
- **CO-44** (kernel: a management command timeout reported as "Authentication Failed", with a BlueZ test): send
  candidate of 12-05 after two rounds. Waits for the owner's `Cc: stable` choice (two opposite recommendations
  exist in the dossier; neither is a decision), his sign-off and the send. The tree moved on 12-17 in the same
  file; a pre-send check is due.
- **CO-43** (btusb resume failures): one patch was overtaken by another author's fix; that author's own follow-up
  confirmed our original choice of free function; the series must be re-checked on a tree that has it.
- **CO-27** (a headset known only from LE advertising cannot be set up): four BlueZ commits ready for review.
- **CO-46** (systemd: `journalctl` slows with the number of journal files; an Ubuntu stable-update request): under
  review, not ready.
- **CO-20, CO-21, CO-23, CO-37** and a few more: marked ready; not re-verified by me in this period.
- **U34, U35, the mesh work:** patches still to write or split.
- The pattern the owner named on 12-18: many things near ready, nothing new sent since 11-26, each new defect
  starting its own long cycle. My recommendation then: nothing new until the three upstream obligations are out.

### 4.11 The Shure incident of 12-17

The owner paired and connected the Shure and found its microphone selected and the sound on the laptop's
speakers. Read-only findings: BlueZ had connected the music profile correctly; no program changed any audio
setting that night; the session's audio manager (WirePlumber 0.4.17) restored three stored facts, all written on
12-14 between 18:28:44 and 18:29:11 by GNOME Settings' Sound panel: the Shure's card profile "Handsfree" (so it
always comes up in call mode, surviving forget and re-pair); an output history of Sennheiser, then speakers, then
Shure (so with the Sennheiser gone the speakers outrank the newly connected headset); and the Shure's microphone
as default input (I did not find when that was stored). The session log shows the protocol commands because its
sound server runs with verbose logging. This is the third occurrence of U21 together with U11 (which upstream
calls by design). I offered to switch the card to the music profile and make it the output; that changes the
live connection, so it waits for his word; he has not answered.

### 4.12 Defects registered in this period

| Id | What | State |
|---|---|---|
| U36 | a headset disconnected by hand reconnects | measured; two prototypes; suspended |
| BT-31 | profiles connected, device shown not connected | fixed upstream by another author; verified here |
| X9 | the CI bot's false "resend" mail | two patch sets; nothing posted |
| X5 | libcdio sector count on discs numbered above 1 | commit ready for a pull request |
| X10 | gvfs: `track_free()` frees a track's strings but not the track | read in source; for its own change |
| X11 | gvfs: a relative or from-end seek reports the requested offset, not the new position | read in source |
| X12 | libcdio: wrong CDDB disc id above 1 | observed with `cd-info` |
| X13 | libcdio: `cd-info` loses session and ISO 9660 lines above 1 | observed |
| U21 with U11 | the Shure in Handsfree, sound on the speakers | third occurrence, traced to three stored choices |

Also noted without an id: file info and listing answer for an ordinary track with a broken sector range (gvfs); the
FreeBSD and Solaris back ends of libcdio have their own count comparisons (reviewer 6), so the function may still
return 0 there for discs numbered above 1; several libcdio back ends write past their tables when a drive
reports more than 99 tracks (the helper's reading, not run).

### 4.13 Continuity of knowledge

- Twice in this period (12-14 and 12-16) the owner had the state of knowledge after a break in the work assessed
  with a fixed protocol of his. Both times the result was the same: the work in hand and the project's foundation
  survive; what the waiting contributions actually change, and corrections made to older items, survive as names
  only. Writing the knowledge down better did not help by itself: a pointer to the record arrives, its content
  does not. That is why this page exists, and why it has to be found again without being looked for.
- A proposal of mine on how the project's records are summarised at the start of a working session waits for the
  owner (short "live work" items at the top of BRIEF's hand-off, shown at start). Its details and the
  measurements behind it are kept with the continuity research, not here.
- Research qualifications a reviewer of that work asked to keep: a measured interval in U36 ends at the first
  profile going "disconnecting", not at the link's end; an old experiment's two exclusions are easily dropped when
  it is restated; a score quoted from the 12-14 assessment was wrong; a count I gave was a count of one text
  pattern, not of the thing counted; recoverability was shown for sampled gaps only.

### 4.14 Mistakes of this period, their corrections, and what they teach

1. **A maintainer's reply unread for eight days.** The hand-off said "a reminder is due about 12-17" and I carried
   it forward without opening the mailbox. Now: a daily check, and a "waiting" claim is re-verified before it is
   repeated.
2. **A helper's table without its limits.** I recorded "a later page is accepted" for a restart test and dropped
   "then lost again in 5 of 5 runs"; I also took the helper's interpretation of who cleared a kernel entry. A
   re-read of the raw results found both. Now: the helper's limits travel with its table, and I recompute from
   the raw files what I am about to publish.
3. **A conclusion beyond the recorded fields.** "The link came up" became "outgoing connections are not hindered";
   the connect had failed, and the kernel's source says no channel is set up to a listed address. A reviewer's
   remark found it. Now: for each "so …" I name the field it rests on.
4. **Deciding by votes; "no driver was shown".** See 4.4. The experiment showed the reviewer partly right, me
   wrong, and a third option better than both.
5. **Wrong claims that looked like facts:** a management disconnect reason read as "local" when it means
   "remote"; a local test commit called "upstream"; "the old code refused numbers above 99" (only above the
   count); "sector numbers come from minute, second and frame fields" (not on every back end); "the project's
   `make check` ends with a documentation error" (never checked whether it is our container).
6. **Starting a round with closable gaps,** and **steering the reviewers' answers.** See 4.2, items 5 and 6.
7. **Counting what a search pattern matched as if it were the thing itself** (the "32 boundaries").
8. **Reading too widely:** a whole register table, a whole source file or a full listing where one narrow search
   would do. A slow search that ran two minutes was stopped.
9. **What worked and should be kept:** turning each disagreement into an experiment; the three-tree test (base,
   fix, test only) that proves a test can fail; fake providers under sanitizers for robustness questions;
   corrections left visible with their date; telling the owner at once when a check finds my own earlier report
   wrong.

### 4.15 Open questions for the owner

1. **U36:** does he take the first candidate forward? (A reviewer agreed; he has not said it.)
2. **The start-up proposal:** three parts, the smaller alternative, or neither.
3. **Blank CD-Rs:** does he have some, and may three test discs be burned on the laptop's drive (hidden audio;
   numbering above 1; data first with a pregap)? If the virtual drive works they are a confirmation only.
4. **The Shure:** switch to the music profile and make it the output, or leave it.
5. **The raw-capture archive budget:** 87 % on 12-18 (rising about 2 % a day then); the budget is his.
6. **A daily upstream check that runs without a session:** a line in the start-up print, a scheduled job with
   access to his mail, or neither. I recommended the first.
7. **CO-44:** `Cc: stable`, sign-off, send.
8. **CO-25:** when to reply to Qualcomm, and the firmware test on the laptop.
9. **libcdio and gvfs:** when to open and push, once the running checks are in and the next round (in neutral
   wording) has been read.
10. **The private ledger's entry on BT-31's mechanism:** close it as public upstream?
11. Older: X9's opening and order; the continuity research's own proposals.

### 4.16 Workstreams

| Workstream | State on 12-21 | Next step | Who |
|---|---|---|---|
| gvfs !369, final revision | finished and tested; limits being reduced | read the virtual-drive result; findings page for round 9; a neutral request; then push | me; push: owner |
| libcdio commit | code finished; wording to change; data pending | apply round-9 wording; fold in what the helper finds (overflow candidate, guard test, the other caller); then open | me; open: owner |
| Virtual CD drive, real gvfs daemon | **running** (helper, started 12-21) | check its report against raw output; record | me |
| libcdio: overflow, other systems, CI coverage, five reviewer questions | **running** (helper) | the same | me |
| Round 9 findings page | not written | write with the data | me |
| CO-25 reply and firmware test | review document out since 12-18 | weigh answers when pasted | owner brings answers |
| CO-02 v2 | review document out since 12-18 | weigh answers; rebuild and retest on the current tree before a send | the same |
| U36 | suspended | upstream-form patch after his word on the candidate | owner, then me |
| BT-31 | verified; waiting for mainline | watch; then backport requests | me; sends: owner |
| X9 | waiting since 12-14 | answers to round 5, if it was given out | owner |
| CO-44 | ready | pre-send check; his decisions | owner |
| CO-43, CO-27, CO-46 and the other ready packages | idle | one at a time after the obligations | — |
| The Shure's audio state | waiting | his word | owner |
| Start-up proposal | waiting | his word | owner |
| Daily upstream check | done 12-21 (nothing new) | every day | me |
| HISTORY, BRIEF hand-off, STATUS's machine section | HISTORY reaches 12-18; BRIEF's hand-off is older than this work; the machine section is stale since 12-05 | bring up | me |
| This review and its addendum | being written | addendum; pointers in memory, BRIEF and the private companion | me |

### 4.17 Operational knowledge

- **Saving.** `devtools/save <message file>` runs the test suite in a container (a trial is open on the laptop, so
  the suite must not run on the host), scans the additions, commits and pushes. The scan refuses: real device
  addresses (even a random one generated inside a test guest), e-mail-like strings (write a mail's message id with
  `%40`), UUIDs outside the Bluetooth base, and the path word of the helpers' work area (ported copies say
  `work-area`). A copied script with a `#!` line must be executable. A save takes one to two minutes; it can run
  in the background.
- **Shell.** One simple command per call; no chains, pipes into shells, inline scripts with an unquoted
  parenthesis, `sleep`, or variable prefixes; helpers live in the project's `tmp/<topic>/` or `scripts/`, are
  executable, and are run by absolute path; Python with `python3 -I`. Text files are written with the file tool
  and appended with `cat part >> file`. A grep with a large bounded repeat (`.{0,300}`) is refused by the grep in
  use; narrow patterns or `-P` with care (it can be slow on the big transcript).
- **Helpers.** Two long-lived helpers hold the emulator set-ups: one for the Bluetooth emulator (two QEMU guests
  with virtual controllers; its area has the builds, the prototypes, the fixture and all run folders), one for
  gvfs and libcdio (containers; the simulated-drive harness; the libcdio trees; the fake driver). A third was
  started on 12-21 for the virtual CD drive. They are resumed by message with one step at a time; every brief
  repeats the shell rules and the work area, says to stop when a command is refused, and asks for each claim to
  be marked observed, inferred or not checked. After every pass: `dpkg --verify` of the system
  packages on the host. Their ids and areas are in the private companion file, not here.
- **Checking a helper's report.** Recompute its tables from the raw result files with its own scripts; read at
  least one raw log; copy its limits paragraph into the record; port into `results/` or the dossier with colour
  codes stripped and the work-area path renamed.
- **Upstream reading.** Fetch the list archive clone with an explicit refspec, then the reply finder against the
  list of mails we sent; the mailbox through the mail connector with narrow queries (GitLab, Launchpad, the vendor
  domains, kernel.org, the subject words; exclude CI run mails). GNOME's GitLab refuses this machine; its
  notifications in the mailbox are the way.
- **The laptop.** The audio-CD backend installed is our build of 12-18; the previous one is beside it. The real
  disc run's script and its earlier results are under `tmp/gvfs-369-port/realdrive-20261202/`. A 13-track disc was
  in the drive on 12-18. Session audio state is read with a small helper that runs the tools as the desktop
  user; nothing is changed without his word.
- **Working clones outside the repository** (in the helpers' work area): the gvfs clone with branches `r7`
  (round 7), `r8` (final), the candidates; my copy of libcdio with the final commit; a worktree of the kernel
  Bluetooth tree with the SCO patches applied for the apply check.
- **Where the texts to post are:** the round-8 findings page, section 3 (gvfs replies and push comment) and
  section 6.4 (libcdio pull-request text, to be reworded after round 9).

## Part 5. Postscript: what the table of contents did not catch

- **The order of the next hours, as I would do it.** (1) Read the two helpers' reports when they arrive, recompute
  from raw, `dpkg --verify`. (2) Apply the round-9 wording to the libcdio commit and text. (3) Decide by the data
  whether the overflow candidate and the fake-driver test belong in the pull request (my leaning before seeing
  data: a fix that makes the subtraction well defined is cheap and removes a doubt; a second test file is more
  for the maintainer to carry, so it would need to be small). (4) Write the round-9 findings page with the old
  wrong sentences visible. (5) Write the next request in neutral wording. (6) The pushes are the owner's.
- **A tension I have not resolved.** The owner wants every question closed before a round, and also wants the
  maintainer answered; the maintainer has waited since 12-10. Each further closure costs days. I have not put this
  trade to him plainly: at some point the remaining limits are the kind a maintainer can judge better than we
  can, and saying them honestly in the push comment is itself finished work. This is his call.
- **The libcdio pull request is a first contact with that project.** Its maintainer merged pull requests within
  days in December. One of them (number 115) fixed numbering above 1 inside the BIN/CUE driver, so the theme is
  familiar to them. Its recent commits carry no sign-off line; ours has none.
- **gvfs and libcdio take different positions on a malformed table of contents, on purpose:** gvfs refuses to
  show anything when the reported range is invalid; libcdio's function still answers individually valid tracks.
  Reviewers found both defensible; it should not be "harmonised" by reflex.
- **The gvfs backend can only mount real devices,** which is why images had to go through a harness and why the
  virtual drive matters. A burned CD-R of the pregap sheet (reviewer 6's idea) would be the one fully real test.
- **Numbers that recur and are easy to garble:** gvfs base `926dd3cd`, pushed `5b722652`, final `1dc3993b` +
  `c1ed15b9`, master `32c17da9`; libcdio first base `b4d38cf1`, then `04eff54b`, then `643d9b5b`; the libcdio
  rewrite `a790e8c2`; the BT-31 fix `029fb4b08860` and its origin `7967dc8f797f`; grid 9 × 6 × 256 = 13,824;
  598 = 4 + 594; 503; 1,372; images 27 = 12 accepted + 15 refused; BT-31 37/100 and 0/100; real disc 13 of 13.
- **The public commit ids of this stretch** run from `1bbebe5c` (12-18, the unread review found) through
  `8811f9e7` (round 8 request), `eb6d6cd9` (round 8 findings), `5ff5274b` (the guard study), `2ead7930` (round 9
  request) to `a1b8fc34` (round 9 held). I may have one or two of these attached to the wrong step.
- **The emulator helper's area** also holds everything for U36 and BT-31 (the two kernels built for the A/B, the
  fake headset fixture, the upstream-form test). It has been idle since 12-18.
- **Something I am unsure I remember rightly:** whether the reviews index row for the round-9 request says "held".
  The page itself does.
- **Why this page exists in this form.** The owner asked for it written from memory first, so that it records what
  is actually carried in mind and not what can be looked up; the addendum then shows how much of that was right.
  That difference is itself useful to know.
