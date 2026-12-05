# CO-02: a "do not apply" note for the v1 thread — SENT 2026-12-05 07:43:59 +0100

**Sent by the operator** from his own terminal (`send.sh --send`, git send-email's own confirmation answered `y`).
- **Server:** `Result: 250`, with seven `RCPT TO`: the list, Marcel Holtmann, Luiz Augusto von Dentz, Cen Zhang,
  Aldo Ariel Panzardo, Hitalo Souza and Pauli Virtanen.
- **Message-ID:** `<20261205064359.604262-1-yaroslav.voytovych@gmail.com>`, a reply to v1's cover; it is a row in
  `docs/sent-mails.tsv`.
- **On lore** at 06:48:40 UTC (linux-bluetooth archive commit `8f5ba7fce`). Its body is byte-identical to
  `note.txt`: `scripts/mail-body-sha.py` gives 1,272 bytes and SHA-256 `9a101f09…` for both. lore's copy is not
  committed, because its raw headers carry the sender's network address.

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

**Outside review, three rounds and a cross-review (2026-12-05).**
- **The pages:** `reviews/2026-12-05T0400Z-…`, `…T0700Z-…-round2-…` and `…T0800Z-…-round3-final-text-check.md`.
- **Round 3:** R1, R2, R3 and R8 approved the text as is. R6 and R7 asked for one clause, tying the present-tense
  description of `hci_cmd_sync_clear()` to `f99caa0d2467`. R6's form is adopted ("which, without f99caa0d2467,
  hci_cmd_sync_clear() holds"; "da3cc02587c6, which predates f99caa0d2467"), with "a 100-second limit". R1 had
  noticed the same tense and would leave it, but called nothing wrong with it.
- **Record corrections from round 3,** not in the mail:
  - the review pages' "that statement is true" should say "the second statement is true";
  - `f99caa0d2467` changes step 3 of the cycle (the callbacks now run after the mutex is released); step 4's callback
    still takes `hdev->lock`;
  - the hang supports a cycle that is established in the source, rather than proving it alone;
  - round 2's row 2 claimed the note mentions `f99caa0d2467`'s missing `Cc: stable`, which it does not;
  - row 6's sentence was later removed (row 16);
  - stable did receive patches 1 to 3 of that thread, though not the cover.

  R8 withdrew its line-number objection: its viewer dropped blank lines. R1 notes that dropping all blank lines does
  not produce R8's numbers either, so our "blank lines" explanation is unproven. The numbers in the dossier are the
  file's own (`git grep`).
- **The round-3 cross-review settled the last clause.**
  - All six agreed to qualify the description of `hci_cmd_sync_clear()`.
  - R6 objected to the past tense ("held"), because 7.3.y and 6.18.y still hold the mutex today.
  - R1 objected to the earlier form, which could read as if the callback itself stopped taking `hdev->lock`.
  - The final wording, from R2's and R8's form, answers both: "On kernels without f99caa0d2467, hci_cmd_sync_clear()
    holds that mutex … while invoking destroy callbacks such as add_ext_adv_params_complete(), which takes
    hdev->lock."
  - "which predates f99caa0d2467" on the test commit stays (R1, R2, R6; R3 harmless), and "the 100-second limit"
    goes back to "the" (R1).
  - Five reviewers said no further round is needed; R6 is satisfied either way.
- **The line-number dispute, closed:** R1, R6 and R7 counted that removing all blank lines gives 537, 693 and 7319,
  not R8's numbers, so the "blank lines" explanation in the round-3 page is wrong. R8 withdrew the objection; how its
  viewer arrived at its numbers is not known. The dossier's numbers are the file's own.
- **Round 4** (`reviews/2026-12-05T0730Z-co02-v1-note-round4-agreed-text.md`): **all six approve the note as
  is**. None asks for a change to the mail or for another round. The review of the note is closed.
- **Record-only corrections from round 4,** recorded here; the round-4 page stays as the reviewers read it:
  - row 3 should quote the note's "breaks that lock cycle", not "removes" (R1, R3, R6);
  - row 1 should credit R8 as well with finding the fix in mainline (R6);
  - §1: the four mails "were `new` in patchwork when last read on 2026-11-22", not "are still" (R3);
  - "none of v1 is in any tree" should read "none of v1 is known to have been merged into mainline or a stable tree"
    (R2, R3, R7);
  - "would reach 7.3.y and 6.18.y" should read "could be backported to" (R2, R7);
  - §2's lockdep report was "on every kernel in the `da3cc02587c6` comparison" (R7);
  - §2's "no run hit the window" should read "no hang was observed without the debug delays" (R2);
  - the narrow window has two more prerequisites: the connect took its controller reference (`hci_get_route()`)
    before `hci_unregister_dev()` removed the device from `hci_dev_list`, and it passed patch 2's `abort_reason`
    check before the worker's abort became visible (R2);
  - mainline `28a23309c8e4` is 2026-12-05 02:34 UTC (12-04 Pacific). `0a0ed7e313b8` is the Bluetooth merge into
    `net` of 12-01, not the day Linus took it (R7);
  - **§5's "Not yet posted" was imprecise.** The thread holds the cover, patches 1 to 3 and the CI bot's reply. My
    check searched the subject "fix SCO connection reuse", which the patches do not share. No withdrawal was there
    either way (R7, R8, R3).
- **Send:** `send.sh --dry-run` (2026-12-05 07:16 +0100; again at 07:26 with the final text, the same result) gave `Result: OK` with seven `RCPT TO` (the list and the six
  people, no stable), `In-Reply-To` and `References` set to v1's cover, and one message. `send.sh --send` is the
  operator's own step.

**Not claimed:** how likely the deadlock is without the debug delays. It was not measured, and no run hit the window
without them.
