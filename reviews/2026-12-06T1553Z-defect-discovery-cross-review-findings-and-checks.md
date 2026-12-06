# The defect-discovery vision: the reviewers' cross-review, findings checked (2026-12-06)

**What this is.** After the first round (six reviews of the vision of 2026-12-05, recorded
in `2026-12-06T0338Z-defect-discovery-vision-outside-reviews-findings-and-checks.md`), each
of reviewers 1, 2, 3, 6, 8 and 9 was given all six reviews and asked to compare them. This
page records what the cross-review adds or changes. Findings only; the full texts are kept
privately. The cross-review is of the *reviews*, not of the architecture page written for
a recheck the same day; where it bears on that page, section 4 says so.

## 1. In one paragraph

The cross-review confirms the first round's reading almost point for point: facets instead
of one tree; contracts at the centre; stronger oracles with liveness and conservation;
witnessed passes; reuse before building; a narrow pilot on a few management procedures.
Four of six had independently proposed the same first experiment. It settles several
splits between reviewers, corrects two reviewers on facts, and adds about ten points the
first round did not have. None of the six changed their verdict: pursue, revised, by a
bounded prototype first.

## 2. Splits that the cross-review settles

| question | outcome | basis |
|---|---|---|
| Does type separation find `BT-21`? | No. It prevents the cross-domain kind (`BT-30`); a wrong but well-typed mapping needs a mapping contract | reviewer 6 withdraws their own position; all who address it agree |
| Are "nothing remains after teardown" and "a plain operation works afterwards" sound as written? | No. Bonds, caches, shared objects and deferred reclamation survive; an absent controller cannot run a probe | reviewer 6 withdraws; 2, 3, 8, 9 agree |
| Does a learned state machine give an oracle? | No. It records behaviour, defects included; only its difference from a specification or a second implementation is a signal | reviewer 6 withdraws; 2, 8, 9 |
| Does USB gadget emulation reach the voice path? | No: no isochronous transfers | 2, 3, 6, 8, 9; checked by us earlier |
| One engine, or several? | **One scenario and evidence representation; execution and reduction specialised per boundary.** Reducing a management sequence, a race reproducer and a hardware suspend failure are different problems | 2, 3, 8, 9 converge; reviewer 3 qualifies their own "one engine" |
| Coverage report first? | A cheap structural inventory at once; behavioural coverage only from real execution, inside each slice; a whole-stack system last | 2, 8, 9 propose levels; 1 and 3 accept a light first step |
| Must the pilot find a new defect? | No. The numerical gate proposed in round one ("one new defect per two procedures") is rejected by 2, 3, 8, 9 as arbitrary: clean code would fail it, and a chance crash would pass it | four of six |
| Crash oracles first, semantic ones later? | No. A semantic oracle belongs in the first slice, since behaviour that is wrong without crashing is the suite's own ground. The instrumentation sweep runs beside it | 2, 8, 9 |
| Is discovery the bottleneck? | Not established either way. A backlog of old reports does not say why each is open. Agreed instead: measure what the suite costs and saves at every stage (diagnosis, repair, verification, review), and use it to test other people's patches | 2, 8, 9 qualify reviewer 6; all keep the cost measurement |
| Capture-recapture estimate of remaining defects | Exploratory at most; its independence assumptions do not hold here | 2, 3, 8, 9 |
| Fix history as "base rates" | Rejected as a term: "observed fix prevalence" | 2, 3, 8, 9 against 1 |

## 3. What the cross-review adds

| # | addition | from | taken? |
|---|---|---|---|
| X1 | **Three models, not one:** a defect model (what is wrong), a scenario model (how it is exposed), a prevention model (how recurrence is stopped). They relate many-to-many | 2; 8 as "three projects" | yes |
| X2 | **Prevention as an output of every confirmed class:** local fix, native regression test, dynamic detector, static rule, and where it exists a change of interface, type or ownership rule that makes the class hard to write. No speculative large refactoring: the suite must first show the pattern recurs | 2, 3, 6, 8, 9 | yes |
| X3 | **Provenance of each contract clause:** normative specification; documented interface; agreed maintainer reading; structural invariant; observation of hardware; existing behaviour (characterisation only, never an oracle) | 2 | yes |
| X4 | **Recovery is graded, not yes or no:** transparent; automatic reconnect; manual reconnect; restart of a service; reboot or power removal. Also what else was disturbed (the "blast radius"): request, connection, profile, device, adapter, daemon, audio system, session | 2; 9 as safety against service quality | yes |
| X5 | **The held-back procedure must differ in kind.** Procedures that share the same underlying machinery show reuse, not generalisation; the held-back one needs a different completion form or ownership pattern | 9, correcting their own pilot | yes |
| X6 | **Replay counts are stability checks, not flake rates.** Thirty clean replays still leave roughly a ten per cent upper bound at 95 % confidence | 9 | yes; wording corrected |
| X7 | **A negative result must be explainable.** No siblings from a first static rule, or no finding from a short campaign, shows nothing until weak reach, weak assertions and a poor sample are ruled out | 9 | yes: the pilot records reached, injected and asserted counts for this reason |
| X8 | **Priority is not defect density alone:** density, times absence of an existing detector, times user impact, times whether a strong oracle can be built | 3 | yes |
| X9 | **The cross-layer story starts early and narrow, beside the pilot,** by auditing and extending the tests that exist, not after all kernel-side work | 2, 3, 6, 8, 9 | yes; this answers a question the architecture page asks |
| X10 | **Assume-and-guarantee per component:** each layer states what it assumes of the layer below and what it then guarantees; a test breaks one assumption and checks that the layer fails safely. Avoids one global model | 2 | yes, as the way contracts across layers are written |
| X11 | **Misbehaviour switches belong in the emulated host** that the existing testers already use | 1 | to try |
| X12 | **A four-arm comparison at equal budget** (existing tests with more instrumentation; hand-written negative tests; generated cases; static analysis) | 2; 6 supports; 9: too much for one week | in part: the cheap finders run beside the pilot and its decision rule compares against them; no balanced study |
| X13 | **Avoid universal novelty claims** ("exists nowhere"); claim only that no maintained, upstream-compatible suite with this combination was found | 8, 9 | yes |
| X14 | **Agreement of six reviews is not six experiments.** The reviewers share sources and habits of reasoning; the design direction is credible, and only the pilot can show that it works | 2, 8, 9 | yes |

## 4. Facts, checked

| claim | checked | result |
|---|---|---|
| The sound server's tree has more than plain streaming tests: a test that restarts the Bluetooth daemon under a running client (9) | PipeWire `20128216d`, `test/bluezenv/test_streaming.py` | **confirmed, and more:** seven tests, among them `test_pipewire_bluez_restart`, `test_pipewire_profile_switch`, `test_pipewire_bap_profile_switch` and `test_pipewire_hfp`. So lifecycle and profile-switch tests exist there |
| Those tests began in the Bluetooth daemon's tree in March 2026 and were moved to the sound server's tree by September (2) | consistent with what we saw: none in BlueZ master of 11-18, present in PipeWire | **plausible; the move itself was not traced** |
| The block layer's status type is a restricted-integer precedent for typed status codes (2, 6) | mainline, `include/linux/blk_types.h`: `typedef u8 __bitwise blk_status_t;` | **confirmed** |
| The 2026 Bluetooth fuzzer's research artifact is public and passed artifact evaluation (2) | not checked | to check when the artifact is tried |
| Counts on the kernel fuzzer's Bluetooth page differ between two reviewers' readings (2, 8) | not checked | such counts carry a date or are not used |

**Consequence for our own pages.** The architecture page for the recheck describes the
sound server's tests as "plain streaming, no generated faults". The first half is wrong:
restart and profile-switch tests exist. The gap is narrower still: *generated* faults,
interruption at chosen checkpoints, and a check that audio actually arrives. The page stays
as sent; this is its known error.

## 5. What changes in the design

Part 4 of the design (`bt-defect-discovery/design/part-4-design-after-outside-review.md`)
is updated today for X1 to X10 and X13, and for the settled splits. In short:

- "one perturbation engine" becomes **one scenario and evidence representation with
  execution adapters per boundary**;
- contracts gain **provenance per clause**; recovery gains a **grade and a blast radius**;
- every confirmed class has a **prevention outcome** recorded beside its fix;
- the pilot's held-back procedure must **differ in completion form**, and its replay
  figure is called a stability check;
- **one narrow cross-layer story runs beside the pilot**, starting with an audit of what
  the existing tests in the sound server's tree already check.

## 6. Not taken, or left open

- A balanced four-arm study in the first week (X12): too much; kept as an informal
  comparison.
- Reviewer 2's fuller evidence bundle and eight-axis model: as before.
- Whether discovery or review capacity is the binding constraint: open; to be measured,
  not argued.
- Formal models and in-kernel monitors: selective and later, as before.

## Limits

One pass over about twenty-two thousand words. Two facts were checked in the stored trees;
the rest of the reviewers' new citations were not. Positions are recorded as the reviewers
stated them in the cross-review, including where a reviewer changed their own.

---

Complete as of 2026-12-06, not edited afterwards.
