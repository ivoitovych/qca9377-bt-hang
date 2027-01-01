# Project knowledge review, 2027-01-01 13:57 UTC

Written from memory, without opening any file, at the owner's request, to keep the understanding of this working
stretch (2026-12-25 to 2027-01-01). It continues the reviews of 2026-12-21 and 2026-12-25
(`2026-12-21T0437Z-project-knowledge-review.md`, `2026-12-25T0728Z-project-knowledge-review.md`); what they say
about older work stands unless this page says otherwise. Statements are marked where I am unsure. A clarification
addendum (same date-time in its name) checks the doubtful ones; this page stays as written.

## Part 1. Summary of the project and its present state

**What the project is.** It finds and fixes the Bluetooth defects met in daily use of one laptop, and every other
defect met on the way; each is registered with evidence, traced in source, and answered upstream with a tested
change. The owner sends everything himself; nothing is sent, posted, opened or filed without his own yes.

**What this stretch was.** One piece of work took all of it: the answer to the gvfs maintainer's review of
2026-12-10 of merge request !369 (the audio-CD backend), together with the libcdio fix he asked us to report. It
went through seven exchanges with outside reviewers in eight days. None found a defect in the library fix. Several
found real things elsewhere, each by running code, and each was confirmed by a run of ours before it changed
anything:

- a name that does not parse reached the drive's track range before being refused (one condition);
- file info and the listing published a size for a track whose sector range is broken, while open refused it
  (a check of about fifteen lines);
- GLib's strict number parser lets a vertical tab through, so `Track \v1.wav` read track 1, on the real disc too
  (one condition);
- our own libcdio test could not see two kinds of mistake, because its small driver, and the BIN/CUE driver,
  answered in ways that hid them (the driver rewritten to answer for every track number; one more disc).

The code was rebased five times onto moving upstream heads, and the 13-track disc was read three times with the
code of the day.

**Where it stands at this minute.** Nothing has been sent. The maintainer has been waiting since 2026-12-10. The
current code is: gvfs, two commits (`c6c9c758`, `b8609089`) on master `7e915c7b`; libcdio, three commits
(`730ec230`, `ce0553d5`, `69746248`) on main `dac414ae`. The current self-contained page for reviewers is
`reviews/2027-01-01T0531Z-gvfs-369-and-libcdio-answer-to-maintainer-review-selfcontained.md`, with three parts.

On 2027-01-01 the owner said the set has become overweight and asked for it to be cut into independent
contributions, for a follow-up page for the reviewers, and for the issues we could file. The follow-up page
(`reviews/2027-01-01T1323Z-…-follow-up-changes-split-plan-and-issue-texts.md`) proposes the cut; nine reviewers
answered it an hour ago. They agree on most of it and disagree on one point: whether the broken-range check in
file info and the listing leaves !369. I have built a three-commit gvfs branch that serves either answer and
started two runs: one tests its middle commit, one produces reproduction packets for the issue texts, because
libcdio's bug template asks for input, output and environment and our texts had only descriptions. Neither has
reported. The owner has not yet decided the cut.

**Everything else waits**, as it did a week ago: the Qualcomm reply, the second version of the SCO fix, the kernel
fix for a timeout reported as an authentication failure, the backport requests, the headset that reconnects. The
owner's remark of 2026-12-25 that the project was stuck in housekeeping was answered by leaving housekeeping; the
present risk is the opposite one, polishing a single contribution while a maintainer waits.

## Part 2. Table of contents

1. The shape of this stretch, and what it taught about the work
2. The owner's decisions and wishes, with their scope
3. gvfs !369: the code as it is, and how each part got there
4. libcdio: the three commits as they are, and how each part got there
5. What the reviewers found, who was right, and how each point was settled
6. Evidence: what was run, on what, and what it does not show
7. The cut into smaller contributions: the facts, the positions, my recommendation
8. Issue texts: their state and what they still lack
9. Defects registered on the way (X10 to X25) and the private ones
10. The reviewers as an instrument: what works, what does not
11. Mistakes of this stretch and what they teach
12. Open questions and decisions
13. Workstreams
14. Operational knowledge

## Part 3. Short form

**1. Shape.** Seven exchanges, five rebases, three disc reads, one contribution, nothing sent. Each exchange was
justified by a real finding in the one before. The findings came from reviewers who ran code, never from those
who only read; and never in the library fix itself.

**2. Owner.** 12-25: contributions lead. 12-27: factual correctness is the judge, not consensus; do the homework,
leave nothing for the maintainer; the disc is mine to use; "increase the budget 25 %".
12-30: a page for clean reviewers, no reference to our repository, expecting no more significant change.
01-01: the set is overweight; cut it into independent pieces; a follow-up page; the issues. Not decided by him:
the cut itself; another round or send; filing issues; the libcdio policy for a driver's range beyond 1 to 99.

**3. gvfs.** Commit 1: five leaked errors and one string freed. Commit 2: strict name parser whose number must
start with a digit; open only for audio tracks between the disc's first and last number; `Track 0` (the pregap)
only before an audio first track, with file info, unlisted; sectors looked up once; listing and metadata by the
disc's own numbers; and, since 12-27, file info and listing refuse a track with a negative or reversed sector
range. The commit the maintainer reviewed already had the parser, the range helper, the listing by the disc's
numbers and the metadata offset.

**4. libcdio.** Commit 1: `cdio_get_track_sec_count()` compares with the disc's first and last track numbers,
uses the lead-out for the actual last track, refuses a requested track outside 1 to 99; BIN/CUE test. Commit 2: a
small driver in the `track` test that answers for every track number, six discs. Commit 3: unsigned subtraction.

**5. Reviewers.** Section 4.5 has the table of findings and how each was settled.

**6. Evidence.** Real disc (13 tracks, no pregap, numbered from 1); a harness with stand-ins; the real daemon on a
virtual drive whose emulator we changed to keep track numbers; libcdio's suites, mutations, sanitizers, three
other platforms. No pressed disc with a pregap, numbered above 1, or mixed mode.

**7. The cut.** Facts: what he reviewed already holds the numbering work. Proposal: only the broken-range check
leaves !369; libcdio as fix-plus-test and, later, the subtraction; other findings as issues. Reviewers: six for
moving the check out, one strongly against, one for a third commit, one conditional on what the cut tree
publishes (it publishes nonsense sizes). My recommendation: a third commit inside !369.

**8. Issues.** Nine drafts; corrections from the reviewers pending; reproduction packets being produced.

**9. Register.** X10 to X25, and two private leads.

**10. Reviewers as an instrument.** Clean readers who run code find things; rounds of the same readers converge
on wording; a page cut in parts passes filters that stop the whole.

**11. Mistakes.** Section 4.11.

**12. Open.** Section 4.12.

**13. Workstreams.** Section 4.13.

**14. Operational.** Section 4.14.
