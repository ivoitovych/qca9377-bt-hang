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
