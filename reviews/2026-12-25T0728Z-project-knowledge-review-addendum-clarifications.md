# Addendum to the project knowledge review of 2026-12-25 07:28 UTC: clarifications

The review (`2026-12-25T0728Z-project-knowledge-review.md`) was written from memory and stays as written. This
page lists what needed checking, then records each check. Marks: **confirmed**, **corrected** (the right statement
is given here; the review is not edited), **new** (learned while checking), **open** (not settled).

**What was changed in the review's text before it was complete** (so that nothing is replaced silently): wording
only, for the rules of this public repository, never a fact. Two quotations of the owner were shortened to
indirect speech; three passages on how the work is divided were shortened, their content kept in the private
notes; one phrase of Part 3 (a rule about the cloud drive) was reworded between the first saved stage
(`3b31e00e`) and the complete one (`907ca452`); one sentence of section 4.2 was reworded when the publish check
refused it. Both stages are in the history of the repository.

## The matters to clarify

| # | Matter | Why it needs a check |
|---|---|---|
| C1 | Both upstream heads at this moment | the whole point of the rebase |
| C2 | The folders in the cloud backup | listed from memory |
| C3 | Free space | quoted as "about 107 GB" |
| C4 | The register entries X10 to X15 | named from memory |
| C5 | The date and folder of the CO-02 v2 candidate | I wrote "12-08" |
| C6 | What the contribution register says about CO-44, CO-43, CO-27, CO-46, CO-25 | the review gives states "from the records of 12-18 to 12-21" |
| C7 | The laptop's audio-CD backend | a change to the machine that must stay known |
| C8 | Local commits without a remote copy | the count must be 0 |
| C9 | "34 record files got a pointer line" | a number taken from a report, not counted by me |
| C10 | The number of review answers in rounds 9 and 10 | "thirteen" |
| C11 | Whether BT-31's upstream fix has reached mainline | named as the next step, never checked in this stretch |
| C12 | The test containers and the guest | their states changed several times |
| C13 | Whether a scheduled refresh of the cloud copies exists | I wrote that none does |
| C14 | The capture archive's budget | the review calls the storage work done |

## The clarifications

### C1. Upstream heads: confirmed

`git ls-remote` at 07:45 UTC: libcdio main is `9bec64c9`, gvfs master is `7d620adb`. Both are the heads our
commits sit on. This holds for that minute only; the day of sending needs the same check.

### C2. The cloud backup folders: confirmed, with one more than the review lists

`archive`, `bt-journal-archive`, `evidence-offload`, `tmp-unique-raw-20261225`, `transcripts`,
`work-areas-20261221` and, **not in the review's list**, `work-areas-20261203`. That older folder holds six work
areas of 2026-12-03 as copied on 12-04. All six are also among the 74 archived whole on 12-21 (six matching
lines in the removal list), so it is a second, older copy and nothing depends on it.

### C3. Free space: confirmed

106 GB free on the laptop's main partition, 80 GB on its second partition.

### C4. X10 to X15: confirmed

All six have entries in `docs/issues.md` (X10 at line 3120 to X15 at line 3166); X10 also has a dated note with
the measured leak.

### C5. CO-02 v2: corrected, and one point open

The dossier holds two folders: `v2-send-candidate-20261203/` and `v2-send-candidate-20261208/`. The contribution
register's row names the first one ("since 2026-12-03", on the Bluetooth development tree `738af1958d2e`, with
the measurements in `v2-readiness-20261203/`). So the review's "a candidate (12-08)" should read: first made
12-03, made again 12-08, issued for review 12-18. **Open:** the register's row does not name the 12-08 folder in
the part I read; which folder a send starts from has to be read in the dossier's log before the rebuild, and the
row brought up if it lags.

### C6. The other register rows: confirmed as far as read

CO-44: the send package of 12-05, after the second focused round. CO-43: a series of 11-23, an earlier part with
review fixes, a pair of 11-14, and two patches marked not to send. CO-46: the stable-update request for Ubuntu's
systemd. CO-25 and CO-27 are listed with their dossiers. Only the beginning of each row was read: the states in
the review's section 4.8 are not contradicted and not confirmed in detail.

### C7. The laptop's backend: confirmed

`/usr/libexec/gvfsd-cdda` has the checksum of our build of 12-18 (`4e2e33c7…0aa630`).

### C8. Commits without a remote copy: confirmed

`git rev-list --count --branches --not --remotes` in the project gives 0.

### C9. Pointer lines: confirmed

34 files under `contributions/`, `results/` and `evidence/` carry the line that points to the archive index.

### C10. Review answers: confirmed

The stored answers are in three files: round 9 with seven reviewers (1, 2, 3, 6, 7, 8, 9); round 10 with five
(1, 2, 3, 8, 9) and, separately, reviewer 6. Thirteen.

### C11. BT-31 in mainline: open

Not checked. It needs a fetch of the mainline and stable trees and a look for the fix by its subject.

### C12. Containers and guest: confirmed, with something the review does not say

All test containers are stopped (the build container since the re-test of 12-25) and no guest is running. The
review's section 4.15 does not say so: whoever tests again must start them first, from the scripts in the work
area. The guest's disk image is kept.

### C13. Scheduled refresh: confirmed that none exists; one statement of mine corrected

No scheduled job copies anything to the cloud folder. The project's own timers on the laptop are four, not two
as I had in mind: the capture archiver (every ten minutes), a journal-files job (every three hours), the daily
journal backup, and a small keeper for the desktop indicator. There is no cron table. The cloud copies of the
live archives are of 12-23 and lag since.

### C14. The capture archive's budget: new

The start-up check of this morning reports the first capture archive at 20.53 GB of its 24 GB budget (86 %),
above the 80 % line at which the owner is to be told. The offload of 12-21 brought it down; four days of captures
brought it back. At this rate the budget is reached again in a few days, and the archiver then refuses new
captures as it did on 12-20. So the review's "storage: done" is true of the disk and not of this budget: either
another offload by the same rule (older than two weeks, named by no file) or a larger budget, which is the
owner's to set. The rule frees little while most files are younger than two weeks. **Open**, and to be told to
the owner today.

## State of this addendum

Fourteen matters. Confirmed: C1, C3, C4, C7, C8, C9, C10, and C2, C6, C12, C13 with additions. Corrected: C5
(the CO-02 v2 candidate was first made 12-03), a detail of C13 (four timers of ours, not two). New: an older
second copy of six work areas on the cloud drive (C2); everything used for testing is stopped (C12); the capture
archive is at 86 % of its budget (C14). Open: BT-31 in mainline (C11); which CO-02 v2 folder is current (C5); the
detailed states of the older contributions (C6); what to do about the capture budget (C14).

## How this page and the review are found again

- The hand-off in `BRIEF.md` names the review and says it has an addendum.
- `reviews/README.md` has a row for each.
- `HISTORY.md` has a chapter for 12-21 to 12-25 that names both.
- The private notes name both first, and hold what cannot be public.
