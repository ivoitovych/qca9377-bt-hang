# CO-02: a "do not apply" note for the v1 thread (draft, 2026-12-05), nothing sent

**Why:**
- v1 (sent 2026-10-27, `Cc: stable` on all three patches, still `new` on patchwork) can deadlock. Patch 3/3 waits for
  a running `hci_conn_timeout()` with `cancel_delayed_work_sync()` while holding `hdev->lock`, and its message says that
  wait is safe. The 2026-11-15 analysis shows it is not (`../review-fixes-20261115/analysis/lock-cycle-analysis.txt`,
  every edge by file:line).
- Measured on 2026-12-03 (`../v2-readiness-20261203/run-table.txt`, the `old-…-dbg` rows): with debug-only delays, v1
  hung 3 of 3 (`exit=124`) on bluetooth-next `da3cc02587c6`; the base kernel with the same delays completed 3 of 3.
- Where it matters:
  - `f99caa0d2467` removes the cycle, but it is only in bluetooth-next, not in mainline v7.4-rc5.
  - Patch 3's `Fixes: e6720779ae61` is in 6.13 and later, so of the stable lines only 7.3.y and 6.18.y would take it.
    Neither has `f99caa0d2467`.
- The project reviewer's page of 2026-12-05 (3.2) asks for the note now. The operator wants it reviewed by outside
  reviewers to consensus first: `reviews/2026-12-05T0400Z-co02-v1-note-review-request.md`.

**The note:** `note.txt`, a reply to v1's cover letter (`<20261027165009.2401154-1-…>`, `docs/sent-mails.tsv` row 22).
Recipients are one of the review questions.

**Corrected before review:** the first draft (earlier the same night) cited a lockdep report as evidence. That report
appears on the base kernel too, so it shows nothing about v1. The hang is the evidence, and the draft now says only
that.

**Restructured the same day on the operator's review:** the first draft opened with the lock cycle and read as hard
work for a busy maintainer. The note now leads with the request and the outcome, then one paragraph on what happened
and where it matters, and only then the details. The review request carries this version.

**Not claimed:** how likely the deadlock is without the debug delays. It was not measured, and no run hit the window
without them.
