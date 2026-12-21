# Addendum to the project knowledge review of 2026-12-21 04:37 UTC: clarifications

The review (`2026-12-21T0437Z-project-knowledge-review.md`) was written from memory and is left as written. This
page lists what in it needed checking, then records each check. Marks: **confirmed** (the review is right),
**corrected** (the review is wrong; the right statement is given), **new** (learned while checking), **open** (not
settled).

## The matters to clarify

| # | Matter | Why it needs a check |
|---|---|---|
| C1 | The public commit ids named in the postscript, and which step each belongs to | I said I might have one or two attached to the wrong step |
| C2 | The final gvfs commits and the state of the working clone | ids quoted from memory |
| C3 | The libcdio commit's base, and libcdio's head today | upstream moved twice in three days |
| C4 | gvfs master's head today | the rebase claim depends on it |
| C5 | Whether the reviews index says that the round-9 request was held | I was unsure |
| C6 | The numbers of the guard experiment (13,824; 1,075; 603; 598 = 4 + 594; 503; 1,372; 27 = 12 + 15) | quoted from memory |
| C7 | BT-31's numbers and where its fix is | quoted from memory; the tree may have moved |
| C8 | U36's figures (about 0.6 s; three pages; the last by about 7.6 s) | quoted from memory |
| C9 | The dates of the three upstream obligations | quoted from memory |
| C10 | The state of the two running helpers | they may have finished |
| C11 | Whether BRIEF's hand-off and HISTORY carry this work and point here | the review says they lag |
| C12 | The raw-capture archive's fill today | last read on 12-18 |
| C13 | "Nothing new was sent since 11-26" | a sweeping sentence |
| C14 | The audio-CD backend installed on the laptop | a change to the machine that must stay known |
| C15 | Which packages the register calls ready | read once on 12-18, quoted loosely |
| C16 | The times of the three choices behind the Shure incident | quoted from memory |
| C17 | Whether a findings page for round 9 exists, and where the texts to post are | the review says "to write" |

## The clarifications

### C1. The public commit ids: corrected in one place

Checked with `git log` (times local, CET). The postscript named `1bbebe5c`, `8811f9e7`, `eb6d6cd9`, `5ff5274b`,
`2ead7930` and `a1b8fc34` with the right steps. **Confirmed.** The full chain of this stretch, for reference:

| Commit | When | Step |
|---|---|---|
| `3cfbb132` | 12-17 03:43 | the Shure incident recorded (U21 with U11) |
| `1bbebe5c` | 12-18 04:48 | upstream read again; the unanswered gvfs review found |
| `717216e4` | 12-18 05:49 | review requests for the Qualcomm reply and the SCO fix v2; BT-31's upstream fix noted |
| `ab92c7cd` | 12-18 05:57 | gvfs revision and its round-7 request |
| `f5b69caf` | 12-18 07:54 | BT-31's fix verified in the emulator |
| `1c59603b` | 12-18 10:03 | round 7 findings; X10, X11 |
| `b0249fc4` | 12-18 10:53 | the libcdio defect verified; a commit prepared (X5 dossier) |
| `a4cea34d` | 12-18 11:14 | the final gvfs revision, run on the real disc |
| `8811f9e7` | 12-18 12:04 | round 8 request |
| `eb6d6cd9` | 12-18 17:32 | round 8 findings and texts |
| `5ff5274b` | 12-19 01:28 | the guard experiment; X12, X13 |
| `2ead7930` | 12-21 04:50 | round 9 request |
| `a1b8fc34` | 12-21 05:03 | round 9 marked held |
| `156ac59c`, `c35c3c22` | 12-21 05:40, 05:43 | the knowledge review, in two stages |

**Corrected:** the review's times are in UTC in its title and in local time nowhere; the commit times above are
local (UTC + 1). The review's date line "12-21 04:37 UTC" is 05:37 local.

### C2. The final gvfs commits: confirmed

Branch `r8` in the working clone is `1dc3993b` (leak fixes) and `c1ed15b9` (the change) on `926dd3cd`.

### C3. libcdio: confirmed, with one id the review did not give

The commit in my copy is `f6856051`, on `643d9b5b`. libcdio's main is still `643d9b5b` now (read from the
project's repository at 05:50 local). **New:** the commit's id will change once more when the round-9 wording is
applied to its message.

### C4. gvfs master: confirmed

Still `32c17da9` (read now).

### C5. The reviews index and the held mark: corrected

The index row of the round-9 request did **not** say that it was held; only the page itself did. Fixed with this
addendum: the row now says it was marked held the same day, then run by the owner, with seven answers received
and the findings page still to write.

### C6. The guard experiment's numbers: confirmed, one of them sharpened

From the stored comparison (`contributions/X5-libcdio-track-sec-count-first-track/guard-study/grid-old-new-guard.txt`):
598 = 4 + 594; 503; 1,372 out-of-bounds reports on the old code with the unchecked driver, none with the fix.
**Sharpened:** the old code's answers that the fix refuses number 1,070 with the checking driver and 1,110 with
the unchecked one (1,087 for counts above 99 and 23 for a track below the first, where the old code returned
garbage). The totals 1,075 and 603, and "27 = 12 + 15", are as the helper reported them; I did not find them in
that file and did not recompute them now. **Open:** reviewer 7's arithmetic (2,127 bad indexes against 1,372
reports) is with the helper.

### C7. BT-31: confirmed as of 12-18; not re-read today

37 of 100 before and 0 of 100 after are in the emulator results page (step 9). Where the fix is (only the
Bluetooth development tree) was read on 12-18 and **not re-read today: open.**

### C8. U36's figures: confirmed

The status row says: the headset returns only if the disconnect comes within about 0.6 s of a streaming transport
(the interval ending at the first profile going "disconnecting"); refused, three pages, the last 6.2 to 7.6 s
after the link's end.

### C9. The dates of the three obligations: confirmed

The gvfs maintainer's second review: 2026-12-10 09:59 UTC (his notification). The Qualcomm engineer's mail with
the firmware link: 2026-12-07 12:25 UTC. The withdrawal of the SCO series v1 on the list: 2026-12-05.

### C10. The two running helpers: still running

Read from outside only (folder names and times, 05:50 local). The libcdio helper has new folders for a QEMU set-up
and two further stages, the newest written at 05:43; the virtual-drive helper has a guest, downloads, logs and
scripts, the newest written at 05:25. Neither has reported. **Nothing of their results is known or used here.**

### C11. BRIEF and HISTORY: two gaps closed

- BRIEF's hand-off still named U36 as the work in hand and pointed to the status review of 12-15. **Corrected:**
  it now says that the work in hand since 12-18 is gvfs !369 with a libcdio fix, and points to the knowledge review
  and this addendum. No line was added (BRIEF stays at its 1,200 lines).
- HISTORY ended on 12-18. **Corrected:** its chapter now runs to 12-21, with three paragraphs: answering the gvfs
  maintainer; the guard decided by experiment; the two lessons about asking reviewers.
- STATUS's section on the laptop is still as of 12-05. **Open,** as before.

### C12. The raw-capture archive: new, and it needs the owner

**24,675 MiB now, which is 24.1 GiB against a budget of 24: the budget is reached.** It was 80 % on 12-16 and 87 %
on 12-18. The archiving never deletes, so nothing is lost by this; what happens to new captures when the budget
is passed I have not checked. The budget is the owner's decision.

### C13. "Nothing new was sent since 11-26": corrected

Too sweeping. The last new submission was the kernel fix of 11-26 with its companion test. After it there were:
a short acknowledgement to Qualcomm (11-27), the push of the gvfs revision with its replies (12-03), and the
withdrawal of the SCO series v1 on the list (12-05). The sentence should read: no new contribution has been
submitted since 11-26.

### C14. The backend on the laptop: confirmed

`/usr/libexec/gvfsd-cdda` is our build of 12-18 (SHA-256 `4e2e33c7…0aa630`); beside it
`gvfsd-cdda.before-20261218` (the build of 12-02, `2ffffbc7…`) and the older `gvfsd-cdda.prev` (`e7ad5681…`).
It was built before the comment-only change of round 8; the code is the same.

### C15. Which packages the register calls ready: corrected and one inconsistency found

As read on 12-18 in the register's "what to send" table: CO-44 ready; CO-43's parts ready except two held; CO-21
and CO-20 ready (re-run 12-03); CO-23, CO-37, CO-39 and CO-41 ready; CO-22 held; CO-30 an RFC; CO-46 under review;
CO-02 v2 a candidate, not reviewed; CO-27 four commits ready for review. **New:** the register's main table
describes CO-39 as "patch written, validation in progress" and CO-41 as "idea, confirmed in source", which does
not fit "ready" in the other table. **Open:** which is right; not looked into.

### C16. The Shure's three choices: confirmed

GNOME Settings sent the profile change to Handsfree and "output = the Shure" at 18:28:44, "output = speakers" at
18:28:50 and "output = the Sennheiser" at 18:29:11, all on 2026-12-14 (the session log, read on 12-17).

### C17. Round 9's findings page and the texts to post: confirmed

No findings page for round 9 exists yet. The texts to post are in the round-8 findings page
(`2026-12-18T1400Z-gvfs-369-libcdio-round8-findings-and-final-texts.md`): the gvfs replies and push comment in its
section 3, the libcdio pull-request text in its section 6.4; the round-9 request repeats them in its section 8.
The libcdio text and commit message still carry the wording reviewer 7 objects to.

## State of this addendum

Seventeen matters. Confirmed: C2, C4, C8, C9, C14, C16, C17, and C1, C3, C6 with additions. Corrected in the review's
statements: C5 (the index did not say "held"), C13 (what was sent after 11-26), C15 (the list of ready packages).
Gaps closed in other files: C11 (BRIEF's hand-off, HISTORY), C5 (the index). New: C12 (the archive has reached its
budget), C15 (an inconsistency in the register). Open: the helpers' results (C10), where BT-31's fix is today (C7),
reviewer 7's count (C6), STATUS's section on the laptop (C11), the register's inconsistency (C15).

## How this page and the review are found again

- BRIEF's hand-off names both (C11).
- The reviews index has a row for each.
- The private companion of the working session names both first, with what cannot be public.

## Added later on 2026-12-21: C10, the virtual-drive helper has reported

**New.** The real gvfs daemon was run against a virtual CD drive in a test machine
(`contributions/X1-gvfs-cdda-readahead/revision-369-20261218-final/e2e-virtual-drive/README.md`). On every layout the
final revision behaves as intended through the mounted file system: file info then read of Track 0 works (size equal
to the bytes read, audio equal to the pregap); a disc numbered 5 to 7 is listed and read (upstream master lists
nothing there); the data track's pregap is refused where master and our pushed commit hang. The leak fixes hold in
the real daemon; one leak remains on every build and is the defect already registered as X10, now measured.
This reduces three limits named in the review's section 4.3: unusual layouts and the mounted file system are now
tested with the real daemon, on a virtual drive and not on pressed discs. The libcdio helper has not reported.
The helper's test machine could not be shut down by it or by me (the project's process tool refuses a process it did
not start); it is still running and idle.

## Added later on 2026-12-21: C12 corrected (the capture archive)

**Corrected.** C12 said that nothing is lost and that I had not checked what happens to new captures. Checked now:

- The archiver has refused new captures since 2026-12-20 17:29 local (its log: "BUDGET REACHED (24.09 GB of 24 GB)");
  three closed captures are not archived (those of 12-20 from 17:18 on), and every new one will join them.
- Nothing has been lost so far. The capture tool deletes its own oldest files when it holds more than 400 or when
  the disk has less than 15 GB free; it holds about 150 now, and its oldest are of 12-11 and are archived. So the
  unarchived ones, being the newest, are the last it would delete.
- **The disk has 15 GB free of 432 (97 % used), which is exactly that floor.** Below it the capture tool starts
  deleting its oldest files (archived ones first). The helpers' work areas of this stretch hold about 28 GB.
- So "nothing is lost by this" holds today and does not hold for long. Both the budget and what to remove from the
  disk are the owner's decisions.
