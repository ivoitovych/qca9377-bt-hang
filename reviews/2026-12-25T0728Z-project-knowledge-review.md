# Project knowledge review, 2026-12-25 07:28 UTC

Written from memory, without opening any file, at the owner's request, to keep the understanding of this working
stretch (2026-12-21 to 12-25). It continues the review of 2026-12-21 (`2026-12-21T0437Z-project-knowledge-review.md`);
what that review says about the older work still stands unless this one says otherwise. Statements are marked where
I am unsure. A clarification addendum (same date-time in its name) checks the doubtful ones against the records;
this page stays as written.

## Part 1. Summary of the project and its present state

**What the project is.** It finds and fixes the Bluetooth defects met in daily use of one laptop (a QCA9377
controller, Ubuntu 24.04), and every other defect met on the way. Each defect is registered with evidence, traced
in source, and answered upstream with a tested patch or a backport request. The owner sends everything upstream
himself; nothing is sent, posted or opened without his own yes.

**The work in hand: the answer to the gvfs maintainer.** The maintainer of gvfs reviewed our merge request !369
(the audio-CD backend refusing invalid track names) a second time on 2026-12-10 and asked for four things; we missed
his notification for eight days. The answer is finished and reviewed, and unsent:

- two gvfs commits (leak fixes; the change itself with `Track 0`, file info and strict parsing);
- three libcdio commits for a pull request (the fix of `cdio_get_track_sec_count()`, a test that protects its new
  guard, and an unsigned subtraction that removes an overflow), because the maintainer asked us to report that bug;
- four replies, a comment with the push, an update of the merge-request description, and the pull-request text.

Review rounds 9 and 10 (thirteen answers in all) found no defect in the code; they corrected sentences of ours and
asked questions that were settled by experiment. Since then both upstream trees moved (libcdio by 37 commits, gvfs
by one); on 2026-12-25 everything was rebased, the libcdio tests were run again with the same results, and a new
self-contained review request for reviewers with no earlier context was written
(`2026-12-25T0529Z-gvfs-369-and-libcdio-answer-to-maintainer-review-fresh-round11-selfcontained.md`). The owner
intends to give it to fresh reviewers. The sending steps after that are his.

**What else waits.** In the order I proposed and the owner has not yet confirmed: the reply to a Qualcomm
engineer's firmware offer of 12-07 (draft and review request written 12-18, never reviewed); the second version of
the SCO fix promised on the list on 12-05 (needs a rebuild and retest on the current kernel tree); the kernel fix
for a timeout reported as "Authentication Failed" (a send candidate since 12-05; needs a pre-send check and the
owner's `Cc: stable` choice); backport requests for an upstream fix (BT-31) once it is in mainline; the headset
that reconnects after a manual disconnect (U36: two candidate fixes, the owner has not chosen). On 12-25 the owner
said plainly that the project had been stuck in housekeeping and must move forward with contributions and reviews.

**Housekeeping done in this stretch, and why it took so long.** The disk was at the floor where the capture tool
starts deleting, and the capture archive had hit its budget. Over four days: older capture archives and all 74 old
work areas were archived, audited for unrecorded knowledge, recorded, exported and removed; the cloud backup was
made to work again (its sign-in had expired weekly because the access client was left in a testing state) and now
holds every archive; raw captures already archived were deleted. Free space went from 15 GB to about 107 GB. An
audit of the scratch folder and of the work areas still in use is finished but not acted on; the unique raw
material it found is already on the cloud drive.

**State of the records.** Public head when this was written: `b9ad3376`. The status record's gvfs row and the
hand-off were brought up on 12-23 and 12-25. The registers of defects gained X14 and X15. An index of all archived
work areas exists (`docs/work-area-archives.md`).

## Part 2. Table of contents

1. Mission, machine, people and the shape of the work
2. The owner's decisions and wishes in this stretch, with their scope
3. gvfs !369: mechanism, commits, tests, state
4. libcdio: the defect, the three commits, the experiments, the state on the new head
5. Review rounds 9, 10 and the request of 12-25: what reviewers found, how each point was settled
6. The texts to post and the owner's sending steps
7. Defects registered on the way
8. The other contributions and the priority list
9. Where everything is kept: repositories, archives, the cloud backup
10. Housekeeping: what was done, what was found, what is planned and not yet done
11. The knowledge assessment of 12-22 and what it changed
12. Mistakes of this stretch, their corrections, and what they teach
13. Open questions for the owner
14. Workstreams: running, finished, suspended, pending
15. Operational knowledge for continuing

## Part 3. Short form

**1. Mission and shape.** As in Part 1. The laptop is shared in a household, so experiments on its Bluetooth, kernel
or modules need the owner's word; our own code is tested in guests and containers. Maintainers get finished work.
Outside reviewers the owner consults give opinions; disputed points are settled by data.

**2. The owner's decisions (12-21 to 12-25).**
- 12-21: put low-probability material on the laptop's second partition; later the cloud drive is the better place.
- 12-22: remove old work areas only after their knowledge is recorded; then "back up them, and if they are already
  backed up, then delete them". I removed all 74 over that day as I judged the condition met; the judgement was
  mine (section 12).
- 12-23: asked me to publish the cloud access client through his browser; signed in himself; "if the checksums are
  matching, then you probably can delete" the second-partition copies (done after a fresh comparison).
- 12-24: yes to deleting the verified raw captures; yes to "audit and clean" the scratch folder and current work
  areas before backing them up; yes to an off-disk copy of session records and assessment artifacts (a change of an
  earlier wish of his).
- 12-25: "we are stuck in housekeeping … we need to move forward"; wants renewed self-contained documents for
  fresh reviewers, item 1 first, then the others.
- Not decided by him: the order of the priority list; how many libcdio commits go into the pull request; the U36
  candidate; a scheduled refresh of the cloud copies; a rule hiding the cloud-drive connector from helpers; a
  separate cloud access for his other project.

**3. gvfs.** The backend passed any number in `Track N.wav` to the library; an 8-bit track type made 257 mean 1 and
out-of-range numbers kept the drive busy for minutes. Commit 1 frees six leaked objects on failure paths (the
error helper copies its argument). Commit 2 parses strictly, opens only audio tracks between the disc's first and
last numbers, keeps `Track 0` (the hidden pregap) with file info but only when the first track is audio, and lists
by the disc's own numbering. Tested on a real 13-track disc (13 of 13 tracks identical to a direct read), with a
harness, and with the real daemon on a virtual drive.

**4. libcdio.** `cdio_get_track_sec_count()` compared a track number with the track count, so discs numbered above
1 got wrong lengths. Commit 1 compares with the first and last numbers and refuses a track outside 1 to 99;
commit 2 tests that refusal with a small driver; commit 3 makes the final subtraction unsigned. On the new head
(`9bec64c9`): rebased without conflict, same results everywhere.

**5. Reviews.** Round 9 (seven answers) and round 10 (six): no code defect. Corrected: what the old code refused;
that the overflow is reachable (FreeBSD); that a documentation error was our own set-up; that master lists some
tracks on a disc numbered 2 to 4; that the cdrdao case overflows in its own parser first; a header comment left
unfixed; wording of four texts. The request of 12-25 is for fresh reviewers.

**6. Texts.** Final texts are in the round-10 findings page and, rebased, in the 12-25 request. The owner opens
the libcdio pull request first (its link goes into a gvfs reply), then pushes gvfs and posts.

**7. Defects registered.** X10 (gvfs leak of track structures, measured), X11 (seek position), X12 (CDDB id),
X13 (`cd-info` lines), X14 (FreeBSD driver compares with the count), X15 (cdrdao parser overflow). One further
finding in the FreeBSD driver is kept in the private register until a fix exists.

**8. Other contributions.** See Part 1 and section 4.8.

**9. Where things are.** Public and private repositories on GitHub; a private export of hand-made files; the
cloud backup folder with captures, journal archive, old work areas, unique raw material and a snapshot of session
records; the laptop keeps the live archives and current work.

**10. Housekeeping.** Done: section 4.10. Planned, not done: cleaning about 14 GB of rebuildable bulk in the
scratch folder and about 13 GB in current work areas, after saving their scripts; pointer lines in a few records.

**11. Knowledge assessment.** A read-only assessment on 12-22 showed strong knowledge of the work in hand, thinner
knowledge of older workstreams, one wrong file name, and a lag in two records. The reviewer of that assessment
asked for the archive doubt to be resolved and the records brought up; both were done.

**12. Mistakes.** Started a review round with closable gaps and narrow wording (12-21); a working note distorted
a reviewer's remark; I wrote "nothing is lost" about the capture archive before checking; 92 commits on side
branches were on no remote; I removed work areas on my own reading of a conditional yes; several helper side
effects; a page generator stripped a meaningful trailing space from patches.

**13. Open questions.** Section 4.13.

**14. Workstreams.** Section 4.14.

**15. Operational.** Section 4.15.
