# `main` from 2026-11-27 to 2026-12-04: what changed, and considerations (2026-12-05)

> **Copied to `main` on 2026-12-05, with three lines reworded:** in 3.3 and section 4, the
> phrases this page quotes from the 12-03 hand-off are described instead of quoted, as 3.3
> itself asks. The original, unchanged, is on branch
> `research/contributions-upstream-check-20261122` (commit `9abba768e0f1`). The hand-off was
> renamed the same day to `reviews/2026-12-03T0800Z-hand-off-of-2026-12-03-morning.md`. The
> answer to this page is `reviews/2026-12-05T0230Z-main-since-11-27-review-findings-and-checks.md`.

**What this is.** An outside reviewer's read of `main` from `5135be27` (2026-11-27) to
`d33eb6e2` (2026-12-04 23:57): 85 commits, 464 files. Written by appending as each part is
read, so the order is the order of reading, not of importance; a summary is at the end.
Opinions are marked as such. Nothing here is a decision.

## 1. First look (from the commit list and the file list)

- **Where the work went.** Of 464 changed files, 259 are in the gvfs dossier `X1`, 66 in
  `CO-44`, 25 new pages in `reviews/` (17 of them on gvfs !369, 3 on the CO-25
  acknowledgement, 3 on CO-44). Two working periods: 11-27, and 11-30 to 12-04.
- **The previous page of this branch was not seen.**
  `reviews/2026-11-27T0456Z-reaction-to-the-reviews-of-11-22-and-11-23.md` (on this branch
  since 11-27) is not on `main` and nothing on `main` names it. Its four points are
  re-checked in section 3 below.
- **`BRIEF.md` is 1,209 lines against its own budget of 1,200.**

## 2. What happened (from `docs/STATUS.md` and `reviews/2026-12-03T0800Z-hand-off-independent-session.md`)

- **CO-38 was applied unchanged** to bluetooth-next on 2026-11-30 as `1ba14ad45de9`, four
  days after it was sent. Patchwork shows it `accepted`. Its BlueZ test is still `new`. This
  is the project's second kernel fix accepted, and it went in the form the plan had argued
  for: alone, small, with its test.
- **gvfs !369** was revised after the maintainer's review and force-pushed by the operator
  on 12-03, after six review rounds here.
- **CO-25:** the acknowledgement to Qualcomm went through three rounds (11-27).
- **CO-44** is the next send: re-measured on seven trees on 12-03 and again on 12-04, first
  review round answered, second requested. `BT-30` registered from it.
- **CO-43** lost its first patch to upstream's `0aed540213bb` and is now a two-patch series.
- **CO-02:** a v2 send candidate exists, and a new finding: v1, on the list since 10-27 with
  `Cc: stable`, can deadlock on trees without `f99caa0d2467` (3 of 3 with a debug
  reproducer); three stable lines lack that commit.
- **New items:** CO-27 (four BlueZ commits for the LE-only pairing of one headset, `U32`),
  `U33` (a GTK list highlight), `X5` to `X8` (libcdio, libcdio-paranoia and gvfs defects
  found while answering the !369 review).
- **Repository health:** the access-audit workflow is green since 12-03, for the first time
  since 11-16.
- **Evidence storage was reorganised on 12-03 and 12-04** on the operator's word: raw
  captures deleted after verification against their archives, 34 GB moved to another
  partition and then to an online drive, journal exports recompressed.

## 3. Considerations, as they came up

**3.1 One copy, online, of 1,045 capture files (opinion; the decision was the operator's).**
STATUS says of the offloaded captures: "deleted from the Windows partition; it is now only
on the Drive". Three things follow, and STATUS states the first two itself without drawing
the conclusion:
- it is again a single copy, which is the state `BRIEF.md` §7 ("nothing we write exists only
  on this disk", "never lose code, tests or evidence") was written against, only moved;
- access to it depends on a sign-in that "lapses about every 7 days" and needs a browser
  step, so the first time it is needed may be the time it cannot be read;
- the captures are HCI traces. They hold device addresses and, for some profiles, more.
  They are stored "with no encryption by the operator's choice". That is his to choose; it
  should be a recorded decision with its reason, in the same place as the 2026-10-11
  evidence decision, not one clause in a status line.
The verification work itself (hash before delete, decompress and compare) is exemplary.

**3.2 CO-02 v1 on the list is the most urgent item on the page, in this reviewer's
opinion.** A series carrying `Cc: stable` is public, unreviewed, and now known by its
author to deadlock on three stable lines. The hand-off lists "post v2, or a short note on
the v1 thread" as a decision waiting behind CO-44. A two-line note on the thread ("do not
apply; v2 follows; reason") costs nothing, needs no review rounds, and removes the only
case here where the project's own posting could harm someone. It should not wait for v2's
round.

**3.3 The hand-off page describes how the work is done.**
`reviews/2026-12-03T0800Z-hand-off-independent-session.md` is public and, in its title and
five places, names the kind of working period it was, where its scratch files lived, how
the work was divided, and how the checkout's command guard behaves, and it calls one event
an incident under a rule. STATUS describes where a screenshot was shown. This is the class of wording the earlier reviews (P-02, P-03)
asked to keep out of tracked files, and the access-audit's private-wording probe evidently
does not catch it. If the author's concern stands, these phrases want the same treatment
as before, and the probe wants these words.

**3.4 The register is behind the work again, by one to two days** (checked in
`contributions/README.md` on the tip; its last change is of 12-03):
- "What to send", CO-44: names `send-20261123/`; the dossier has `send-20261204/` (commit
  `4e2e8122`, "send candidate of 12-04"). The index row for CO-44 still says "send package
  ready, nothing sent (`send-20261113/`)". STATUS's `BT-21` row also names `send-20261123/`.
- "What to send", CO-02 v2: names `review-fixes-20261115/patches/alt-2of2/`; the dossier has
  `v2-send-candidate-20261203/` and `v2-readiness-20261203/`, and the row says nothing of
  the v1 deadlock finding.
- Index row for CO-27: "investigating"; the hand-off says four BlueZ commits are ready to
  review and a 5.72 package is built.
- Index row for CO-38: says sent, not applied (the "What to send" row and STATUS are right).
None of this is wrong history; each is a current-state cell that the same day's work did
not touch. It is the pattern of every earlier round, and it is why the earlier advice was
"one home per fact": here the fact "which directory is the candidate" lives in the dossier,
the register row, the index row, a STATUS row and the hand-off.

**3.5 The four points of the previous page stand unchanged**, since the page was not seen:
the index's "copied unchanged" for an edited copy; CO-38's "15 checks" source (now moot,
the patch is applied); the `BRIEF.md` CO-02 bullet ("that v2 plan is history" directly
after "the fold of 2 and 3", line 108); plan step 9 still listing the fold as work to do.

**3.6 `BRIEF.md` went back over its budget within a day.** `ae36a25` (12-03) moved a block
to `HISTORY.md` to get under 1,200 lines; the tip has 1,209. The file gains about a
hand-off per working period and loses one only when someone notices. Opinion: the budget
is doing its job as an alarm, but the remedy each time is to move the oldest block; a
hand-off that replaces the previous one in the same commit would keep it level.

**3.7 A correction to this reviewer's own page, which now lives in
`bt-test-suites/design/part-3-measured-inventories.md`.** Part 3 says "the 182 distinct
commands the kernel host stack does send" and lists 19 that the emulated controller lacks.
The count was of opcode names *referenced* in `net/bluetooth`, not of send sites. A spot
check on 12-04: `READ_LINK_POLICY` appears only in the command-complete table and is never
sent; `USER_PASSKEY_REPLY` is sent through a variable. So "sends" should read
"references", and the 19 is an upper bound. The conclusion about the link-policy group
holds (`SNIFF_MODE`, `SWITCH_ROLE` and `WRITE_ENCRYPT_MODE` have real send sites). If the
sub-project's first step (the coverage table) is ever built, it should count send sites.

**3.8 Width (opinion).** In eight days the list of open things grew by CO-27, `U32`, `U33`,
`BT-30`, `X5` to `X8` and a lockdep report "to register", while the send queue (CO-44,
CO-43, CO-02 v2, CO-26, the Ubuntu bundle) moved by re-measurement, not by a send. Each new
item is real and honestly recorded. But the project's own page of 11-27 named "too wide a
front" as what made the work heavy, and `X5` to `X8` are defects in CD libraries found
while answering a review of an off-topic merge request. A written rule for off-topic
finds (register in three lines, file upstream as an issue, do not write the fix unless
asked) would protect the Bluetooth queue.

**3.9 Review cost, again, briefly.** gvfs !369's revision took six rounds and seventeen
pages in `reviews/`; rounds four and five ended "push with zero changes". The rule of 11-27
(rounds until reviewers find nothing) was followed exactly, and one clean round is its
natural end; two clean rounds in a row is one more than the rule asks.

## 4. What was done well

- **CO-38's outcome** confirms the approach: one small patch, its test, every stable tree
  measured, applied unchanged in four days.
- **The reconciliation habit took hold:** STATUS carries an "As of" line and hourly checks;
  the applied state was recorded the day it happened, from the tree, not from patchwork.
- **`evidence/trials/results-corrections.md`:** a lost trial row is recorded as lost, against
  a commit that said otherwise. That is the project's own rule about retractions, applied
  to itself.
- **The access-audit is green** after seventeen days red; the decision lists D1 to D14 now
  carry states.
- **The container run with relaxed security options was disclosed** in the hand-off by
  the party that caused it.
- **Deletions were verified twice** before they were made (3.1 is about what was kept, not
  about how it was done).

## 5. Summary for the maintainer, by urgency

1. Put a short "do not apply, v2 follows" note on the CO-02 v1 thread now (3.2).
2. Decide and record the single-copy, unencrypted, expiring-sign-in state of the offloaded
   captures (3.1); and run the trial snapshot before the next reboot, as the hand-off says.
3. Remove the working-method wording from the 12-03 hand-off page and STATUS, and widen the
   wording probe (3.3).
4. Bring the four register cells up to the dossiers (3.4), and the two older text points
   (3.5).
5. Correct "sends" to "references" in the design copy, or note it beside it (3.7).
6. Consider a rule for off-topic finds (3.8).

## Limits

Read in full: the hand-off page of 12-03 and the added lines of `docs/STATUS.md` (first
sixty). Read by lookup: the register rows named, `README.md`, `BRIEF.md` line counts and
two bullets. Not read: the 25 new review pages themselves, the dossiers' contents (259
files of X1, 66 of CO-44), `HISTORY.md`'s new chapter, the CO-44 patch and its review. No
patch was applied or tested. Upstream state is as recorded on `main` plus one patchwork
lookup on 12-04.

---

Complete as of 2026-12-05, not edited afterwards.
