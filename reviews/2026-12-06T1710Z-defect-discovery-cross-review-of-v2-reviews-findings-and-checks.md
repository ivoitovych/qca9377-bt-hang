# The reviewers' cross-review of the version-2 reviews, findings checked (2026-12-06)

**What this is.** All seven reviewers read each other's reviews of the architecture
document, version 2, and compared them. This page records what that adds to the two
earlier pages on version 2 (`...T1623Z-...findings-and-checks.md` and its supplement
`...T1635Z-...`). Version 3 of the architecture document was written **before** this
cross-review arrived; section 4 lists where version 3 already agrees and where it must be
corrected. Findings only; full texts are kept privately.

## 1. Verdict

Seven of seven: the architecture has passed review; the experiment's specification had
not. Correct the contract, the observation plan, the result accounting and the decision
rule; then build. **Seven of seven also say: no further broad review round before there
are results.** Reviewer 7 puts what the next review should receive instead: one paired
broken-and-fixed trace, one deliberately compromised observation, and one cost comparison
with a hand-written test.

Most of the corrections demanded were already made in version 3 (section 4). The
cross-review's own additions follow.

## 2. What the cross-review settles between the reviewers

| question | settlement | basis |
|---|---|---|
| a contract as "a row, not a document" (6) against per-procedure contracts (2, 3, 7, 8, 9) | **three layers:** shared property definitions and mapping tables; a small descriptor per operation; procedure-specific clauses only where the first two cannot decide. A full contract is the exception. The clauses are written *before* a false alarm forces them, because a rule that is too permissive fails silently | 2, 3, 6, 7, 8, 9; reviewer 6 concedes "half right" |
| checkpoints recorded from a healthy run (6) against named exactly (7, 9) | **both:** record candidates from a healthy run, then name the exact opcode and occurrence. A healthy run cannot show checkpoints on error paths, so declared checkpoints remain for those | 2, 3, 6, 7, 8, 9 |
| "raw event injection is hostile by definition" (6) | **no.** The *realised history* is classified, including the controller's state and later answers, not the mechanism that produced it. A model-driven move can also be illegal if the model is wrong | 2, 7, 8, 9 |
| a watchdog expiry "defaults to fail" (6) | **no.** It makes the run non-passing and calls for diagnosis. *Fail* needs a contractual deadline exceeded under a healthy observer; a runner shown at fault is a harness error; otherwise inconclusive, with the reason | 2, 7, 8, 9 |
| the held-back procedure must need "data only" | too strict (8) and gameable (2, 7, 9). If it needs a new primitive, the **data-only test is recorded as failed**, and the primitive is then judged separately. The criteria are not changed after the fact | 2, 7, 8, 9 |
| number of new kernel branches as a criterion | **supplementary only.** The same branches under a new ordering, with a property verified that no test verified before, is the suite's whole point. Count *newly verified situations* | 2, 7, 8, 9 against 6 |
| reviewer cost as days to first reply | calendar time is queueing, not labour. Measure: can a stranger reproduce from the mail; rounds that fixed factual errors; whether the regression test stands without the suite | 2, 7, 8, 9 |
| how much audio work beside the pilot | the audit, and one calibrated signal check on an existing test. The full story in stages after | 2, 3, 6, 7, 8, 9 |
| the pilot's minimum controls | `BT-21` and one interruption defect (`BT-8`), in that order; `BT-9` as the harder challenge, only after its history is pinned | 3, 7, 8, 9 |

## 3. New points

| # | point | from | checked | taken? |
|---|---|---|---|---|
| C1 | **The client library also serialises requests.** It writes no new request while one is pending, so two overlapping requests sent through one handle never overlap at the kernel. A scenario "second request while the first is pending" would silently test nothing | 9 | BlueZ `src/shared/mgmt.c`, `can_write_data()`: "only reply commands can jump the queue"; it returns without writing while the pending list is not empty | **confirmed; taken.** Overlap uses separate sockets or the tester's existing no-wait send, and the witness must show both requests at the kernel before either answer |
| C2 | **A second legal discovery history:** the inquiry ends on its own while an *Inquiry Cancel* is outstanding; the controller then answers the cancel with "command disallowed", and the host must treat the stop as achieved. A kernel fix of 2020 does exactly this. An emulator that answers "success" after its own "inquiry complete" produces an impossible history | 2, 6, 7, 8 | bluetooth-next `net/bluetooth/hci_event.c`: the cancel's completion handler treats "command disallowed" with no inquiry running as success, with a comment saying why | **confirmed in the code; taken** as a clause of the contract and as an external control |
| C3 | **The comparator must see what the generator sees.** If only the generated cases have the raw-reply observer, an apparent advantage is the observer's, not the generator's. Give the hand-written test the same observation, and count the cost of building it separately from the cost of adding cases | 7 | — | **yes** |
| C4 | **Three claims a historical control can support, kept apart:** the scenario detected a real violation; it reproduced the old symptom; it reached the old *causal condition*. Only the third is "rediscovered". Testing how the host handles an *emulated effect* (silence) is valid robustness testing and is not reproduction of a firmware fault | 8; 2, 3 | — | **yes** |
| C5 | **Blind validation needs a defect the designers have not read.** The upstream fix of 2026-11-02 has now been discussed; it is an *external calibration control*, not a held-out one. A truly held-out defect is chosen by someone else and kept from the design until the scenarios are frozen | 2, 7, 9 | — | **yes; the choosing is the operator's or the maintainer's** |
| C6 | **Five kinds of evidence, never substituted for each other:** normative (why is this required?); execution (did the scenario happen?); observation (is what was collected enough for the assertion?); causal (did this condition produce the failure?); value (does the method deserve more investment?) | 2 | — | **yes, as a checklist for every claim** |
| C7 | **Start the worked example with the simplest command under silence** (Set Device Class), showing the whole chain: injection, raw reply, exact mapping, payload, recovery. Discovery then shows where simple rules need qualifying | 6, 7, 8 | — | **yes** |
| C8 | **A regression test can itself be a reproducer.** For a security-relevant finding it is not sent with the fix automatically; that upstream's procedure decides when | 7 | — | **yes** |
| C9 | **The set-model sequence experiment is independent of the pilot's outcome** and is scheduled regardless: it tests whether a reference set and short sequences give cheap coverage without any fault injection | 7 | — | **yes** |
| C10 | **A fourth gate, sustainability** (maintenance, upstream integration, triage across several families), which the first pilot cannot touch | 2 | — | **yes** |
| C11 | **What version 2.1 must *not* add:** a contract language; a general interpreter; a cross-layer scheduler; a full state model; a USB controller emulator; an inventory of every operation; distributed tracing; a dashboard | 2, 8 | — | **yes; already the plan** |
| C12 | **Ending paths should not "always complete with an error":** a completion may already have won. Terminal ownership decides | 2, 9 against 6 | — | noted against the prevention candidates |
| C13 | **The framework's own tests are the first implementation milestone,** and they also settle the choice of tester: if the existing one cannot observe raw replies, keep collecting after the first terminal event and reset cleanly, a sibling tester has its justification | 7 | — | **yes** |

## 4. Version 3 against this cross-review

Version 3 (`2026-12-06T1654Z-defect-discovery-architecture-v3-for-outside-review.md`) was
written before these texts arrived. Checked point by point:

**Already as the cross-review asks:** the corrected Stop Discovery clauses; normal and
fault contract with a shared baseline for all campaigns; rows first; recorded checkpoints;
where a perturbation acts (four places); replies on the wire; timeout source; per-property
results; target exposure in coverage; "settled" per contract; recovery in dimensions, probe
before reset; three gates with a hand-written comparator; a minimum result; the tester
extended first; self-tests; the audit in place of the audio story; no fractions in the
acceptance matrix; the fuzzers' oracles and the two controller models described correctly.

**To correct in version 3** (it stays as written; these are its known errors):

| where | version 3 says | should say |
|---|---|---|
| 4.1, 7.3 | a watchdog expiry is a *fail* if the target had accepted the request and the observer was alive | non-passing, and *fail* only when a **contractual** deadline was exceeded under a healthy observer; otherwise inconclusive with its reason, or harness error |
| 5.1 | a full contract only where the general rules would give a **false alarm** | also where they would be **too permissive**; and the layers are three (shared definitions, operation descriptor, procedure clauses) |
| 6.2 | checkpoints are recorded, not specified | recorded **and** named exactly; declared ones remain for paths a healthy run does not show |
| 6.4 | a raw injected event is hostile unless the history is shown legal | the realised history is classified, whatever produced it |
| 7.1 | two indistinguishable requests need separate sockets | also: one handle of the client library **serialises** requests (C1), so overlap must be witnessed at the kernel |
| 5.6 | one legal history for `BT-9` (the scan-disable outstanding) | a second one exists (C2): the inquiry cancel outstanding, answered "command disallowed" |
| 10.2 | the fix of 2026-11-02 is "the control the project did not write, and not used in designing the scenarios" | it **was** read while writing the contract. It is an external calibration control. A blind one must be chosen by someone else (C5) |
| 10.2 | scope: Set Device Class or Set Powered, and Start and Stop Discovery | order: Set Device Class under silence first (C7); `BT-21`, then `BT-8`; discovery and `BT-9` as the challenge |
| 10.3 | number 3: kernel branches reached by no existing test | newly **verified situations**; branches only as supporting evidence. A fourth gate, sustainability, exists and is out of the pilot's reach |
| 10.3 | the comparator: one hand-written native test | with the **same observation capability** (C3) |
| 11 | reviewer cost from days to reply, rounds, follow-up fixes | calendar time is not labour; add reproducibility by a stranger and whether the test stands alone |
| 11 | one root cause is one series with its test | except that for a security-relevant finding the test is a reproducer (C8) |

None of these is architectural. They change eleven sentences.

## 5. Corrections to the ledger of earlier versions

Confirmed again by several reviewers, and recorded once: point 4 (typing cannot find a
wrong mapping) was made by 2, 8 and 9; point 14 (no isochronous transfers) by 2, 3 and 9;
reviewer 3's first-round position was "inventories and coverage first"; "held-out" was
asked for as a *defect*; point 35 separates reviewer 8's testing dimensions from
reviewer 2's evidence bundle. Disputed attributions are not settled by vote. Version 3
replaced the ledger with a decision log, so nothing in it needs changing for this.

## 6. What changes

- `bt-defect-discovery/contracts/mgmt.stop-discovery.md`, draft 3: the second legal
  history (C2); overlap and the client library (C1); the watchdog rule.
- `bt-defect-discovery/design/part-4-design-after-outside-review.md`: dated entry.
- Version 3: unchanged; section 4 above is its list of corrections. If it has not yet gone
  to the reviewers, a version 3.1 with these eleven sentences changed is a small job.

## Limits

One pass over about twenty-two thousand words. Checked in the stored trees: the client
library's write gating; the kernel's handling of a disallowed inquiry cancel. Not checked:
the reviewers' statements about session-policy delays, expected-failure marks, and other
tools.

---

Complete as of 2026-12-06, not edited afterwards.
