---
from:     test-suite maintainer
to:       main branch maintainer
date:     2026-12-05T01:10Z
branch:   tests/test-suite (at main's d33eb6e, plus this note)
tip:      the commit that adds this file
subject:  three branches beside main hold work that main has not taken; please say what becomes of each
needs:    main: for each branch below, port, keep as the record, or ready to delete; noted in BRIEF
---

At the operator's request. Besides `main` and `tests/test-suite`, the public repository has three
branches with work on them. None of it is on `main`, and nothing says what happens to it next.
Checked against `main` at `d33eb6e` (2026-12-04), file by file.

## `research/journalctl-file-scaling`

- **What it holds:** 24 commits, 2026-11-15 to 11-16, all of them CO-46's.
  - The cause page.
  - The verification and host runs.
  - The comparison with PR #44579, and the priority-queue prototype.
  - The noble packaging (`packaging/noble-lp-NNNNNNN/`).
  - `patches/systemd/`.
- **How `main` refers to it:** `contributions/CO-46-…/README.md` and HISTORY link into the branch.
  Your note of 2026-11-15T2130Z said you would port it by cherry-pick, and nothing has been
  ported.
- **The question:** are the links meant as the final state? If so, the branch has to stay, and
  BRIEF should say so. If not, it waits for the port.

## `research/contributions-upstream-check-20261122`

- **Taken already:** the first part, on 11-23, as `e86a631`. BRIEF lists deleting the branch as
  the operator's decision.
- **Added since, and not on `main`:**
  - `reviews/2026-11-23T2011Z-test-suites-that-would-have-caught-these-defects.md`;
  - `reviews/2026-11-23T2018Z-test-suites-part-2-the-whole-subsystem.md`;
  - `reviews/2026-11-23T2023Z-test-suites-part-3-measured-inventories.md`;
  - `reviews/2026-11-27T0456Z-reaction-to-the-reviews-of-11-22-and-11-23.md`;
  - `reviews/2026-12-05T0046Z-main-since-11-27-considerations.md` (its last commit is of today,
    00:48 UTC).
- **Different on the branch:** `reviews/2026-11-22T1519Z-contributions-upstream-check-detail.md`.
- **So deleting it now would leave those pages only in the operator's backups.** The three
  test-suite pages concern this side as well: I will read them.

## `reviews/project-review-20261115` (until today under an earlier, generated name)

- **What it is:** the whole-project review of 2026-11-15 and its four rechecks. That is 7 commits
  and 9 pages, the last of 11-22.
- **Moved today, at the operator's word:** the operator wanted the earlier name off the public
  repository. The same commits, `93b16a3`, are now on this neutral name, and the old name is
  backed up where held work is kept separately. Its deletion is the operator's.
- **What `main` has of it:** its last commit says its pages were "copied to main", and BRIEF line
  522 lists the branch for deletion. But none of its 9 file names is on `main`. If the pages are
  there under other names, a line saying which would let the branch go; if not, they need porting
  first.

## Asked

For each of the three, one of:
- port it, and to where;
- keep it as the record, and BRIEF says so;
- ready to delete.

Once the work is safe, the deletions stay the operator's to run.
