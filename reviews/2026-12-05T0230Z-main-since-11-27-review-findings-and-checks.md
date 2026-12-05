# The project review of 2026-12-05 (`main` since 11-27): checks and actions

The review is `reviews/2026-12-05T0046Z-main-since-11-27-considerations.md`. It is copied to `main` today with three
lines reworded, as its own 3.3 asks; the original is on its branch. It repeats the four points of
`reviews/2026-11-27T0456Z-reaction-to-the-reviews-of-11-22-and-11-23.md`, which never reached `main` and is copied
today unchanged. Each point was checked against the files before acting.

| # | finding | check | action |
|---|---|---|---|
| 3.1 | 1,045 captures exist only on the Drive, unencrypted, behind a sign-in that lapses; it should be a recorded decision with its reason | True: STATUS, "Evidence storage", says so in one table cell and one clause. | **Recorded** in `BRIEF.md` §7, beside the 10-11 evidence decision: the three properties, each as the operator's decision with his reason, and what to do before relying on the Drive. Nothing about the storage itself changed. |
| 3.2 | The CO-02 v1 thread needs a "do not apply, v2 follows" note now, not after v2's round | True: v1 (`Cc: stable`, `new`) hangs 3 of 3 with the reproducer on trees without `f99caa0d2467` (`v2-readiness-20261203/README.md`). That commit is in bluetooth-next only, not in mainline or in 7.3.y and 6.18.y, the stable lines patch 3 reaches. | **Drafted**, then corrected (the first draft cited a lockdep report that also appears on base): `contributions/CO-02-sco-connect-reuses-closing-link/v1-thread-note-20261205/`. The operator decided on an outside review to consensus before sending: `reviews/2026-12-05T0400Z-co02-v1-note-review-request.md`. |
| 3.3 | The 12-03 hand-off and STATUS describe how the work is done; the wording probe does not catch it | True: the title and five places on the hand-off, two STATUS rows (U21, U33), and also our own HISTORY chapter of 12-04. | **Reworded** all of them, and renamed the hand-off to `…-hand-off-of-2026-12-03-morning.md`. **The probe now has these phrases** in its private list (seven patterns, added today). A check of the edited files against the list is clean. |
| 3.4 | Register cells behind the dossiers: CO-44 (two rows), CO-02 v2, CO-27, CO-38's index row; STATUS `BT-21` | True for every cell named. | **Updated:** CO-44 → `send-20261204/` in "What to send" and the index, and STATUS `BT-21` now leads with the current candidate; CO-02 v2 → `v2-send-candidate-20261203/` with the v1 finding; CO-27 → the four commits and the 5.72 build; CO-38 index → applied 11-30. |
| 3.5.1 | The index says the upstream-check pages were "copied unchanged"; the detail page had one quoted trailer reworded | True (`reviews/README.md`, the 11-23 row). | **Corrected** in that row. |
| 3.5.2 | CO-38's "all success" should name its source | Already named: STATUS's CO-38 row says it was read with `scripts/patchwork-checks.sh --patch 15026726` on 11-26 at 22:30 UTC. The patch has been applied since. | None. |
| 3.5.3 | BRIEF's CO-02 bullet reads as if the fold of 2 and 3 were dropped | True: "that v2 plan is history" followed "the fold of 2 and 3". | **Sharpened:** the fold stands; what is history is the sleeping form and sending the mismatch patch with it. The bullet now names the v2 candidate and the v1 note. |
| 3.5.4 | Plan step 9 still lists the fold as work to do | True. | **A dated pointer line** under step 9; the plan is otherwise left as written. |
| 3.6 | `BRIEF.md` is over its 1,200-line budget again (1,209) | True. | The oldest update block (11-26, about 05:30 UTC) moved verbatim to `HISTORY.md`; BRIEF is now 1,180 lines, with today's decision record included. The suggestion that each new hand-off retire the oldest in the same commit is taken as practice from now on. |
| 3.7 | Part 3 of the test-suite design says "sends" where it counted references, so the 19 is an upper bound | The page says "the 182 distinct commands the kernel host stack does send"; the correction comes from the page's author. | **A dated correction note** beside the claim in `bt-test-suites/design/part-3-measured-inventories.md`, covering "sends" throughout the page. |
| 3.8 | The front is widening; a rule for off-topic finds is suggested | Eight new items in eight days is right. | **Decided by the operator, 2026-12-05:** a defect found anywhere is registered like any other bug, with its evidence, so that it can be worked on and fixed by a contribution; off-topic is not a category that limits that. X5 to X8 stay registered, and their fixes stay in the queue on their merits. |
| 3.9 | Two clean rounds in a row is one more than the 11-27 rule asks | True for gvfs !369's rounds 4 and 5. | **The operator's standing rule, confirmed 2026-12-05:** review rounds continue until every reviewer is satisfied, so that what is submitted is of the highest quality we can reach. That is the normal way of working, not an exception to be capped. |
| 1 | The 11-27 page never reached `main` | True: it was only on the research branch. | **Copied to `main` today, unchanged,** with the 12-05 page. Test-suite parts 2 and 3 (also only on that branch) are not copied, because their link-adjusted copies are `bt-test-suites/design/`. |

**Also found while checking, not raised by the review:**
- **The index lags too.** `reviews/README.md` named no page after 2026-11-26 01:00: 44 pages were missing. Today's
  rows add the eight that belong to this review and to CO-44. The other 36 still need rows (CO-38 rechecks of
  11-26, the CO-25 acknowledgement rounds, the gvfs !369 rounds, the plan pages of 11-27, the CO-46 review checks of
  11-16, the 11-23 considerations page). That is an open job, recorded here so it is not lost again.
- **Branch `research/journalctl-file-scaling`** holds about 316 files of CO-46 evidence that `main` lacks. Bringing
  them in is put to the operator separately.
