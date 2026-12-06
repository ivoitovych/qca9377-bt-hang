# The architecture, version 2: reviewers 2, 6 and 7, findings checked (supplement, 2026-12-06)

**What this is.** A supplement to
`2026-12-06T1623Z-defect-discovery-architecture-v2-reviews-findings-and-checks.md`, which
recorded reviewers 1, 3, 8 and 9. Reviewers 2, 6 and 7 answered afterwards. Reviewer 7 read
version 2 as a new reader, without the earlier rounds. Findings only; full texts are kept
privately. Only what is new, or what changes an earlier decision, is recorded.

## 1. Verdict

All three: build the bounded pilot after correcting the worked contract and the decision
rule; no further redesign and **no third round of review before there are numbers**
(reviewer 6: "over-determined by review and under-determined by experiment"; reviewer 2:
"the most valuable reviewer will be the behaviour of the actual system under test").
With the four earlier reviews this makes seven of seven.

They independently repeat the corrections already taken: the Stop Discovery contract,
normal against fault contract, per-property results, "settled" per contract, recovery as
dimensions, three gates in place of one rule, extend the existing tester first. Those are
not repeated here.

## 2. New points, and what was done

| # | point | from | checked | taken? |
|---|---|---|---|---|
| S1 | **The contract should be a row, not a document.** The three pilot controls fall to properties that need no per-procedure contract: reply shape and truthful success (`BT-8`), liveness (`BT-9`), one table of perturbation class against admissible status class (`BT-21`). Per command: a reply size, a one-line postcondition over the controller's real state, a recovery probe. A full contract only where the general rule gives a false alarm. Ninety-three forty-line contracts *are* the second implementation | 6 | — | **yes.** This is the cheapest defence against the risk every reviewer names. The Stop Discovery contract stays as the worked exception, since its state handling is the reason general rules are not enough there |
| S2 | **Record checkpoints, do not specify them.** Run the healthy case once, record the command sequence, interrupt at each recorded point. Existing behaviour then decides *where to cut*, never *what is correct* | 6; 7 asks for the exact opcode and occurrence | — | **yes** |
| S3 | **Observe replies on the wire, not at the callback.** The client library matches a reply to a pending request and removes it; a second terminal reply then reaches no callback, so the doubled-reply defect would be invisible | 2, 7 | BlueZ `src/shared/mgmt.c`: `request_complete()` removes the request from the pending list on the first reply | **confirmed; taken.** The pilot observes raw management events. Its first self-test produces a doubled reply on purpose and must see both |
| S4 | **A perturbation says where it acts:** before the controller executes the command, after execution but before the answer, or on delivery. "Command lost" and "answer lost" give the same host trace and opposite controller states, and different rollback duties | 2, 7 | the emulator's hooks before and after a command, and before an event, map onto these | **yes** |
| S5 | **A hold must not block the event loop.** A blocking callback can manufacture the very hang the suite then reports | 7 | the existing tester's delay hook does block (it sleeps a quarter of a second) | **confirmed; taken:** holds are queued and released, never slept |
| S6 | **A campaign classifies the whole history,** not one message. In the "valid" campaign a perturbation must be a legal transition of the controller model, which then answers consistently; raw event injection is "hostile" unless the history is shown legal. A cancelled inquiry does not send "inquiry complete"; real controllers answer a late cancel with "command disallowed" | 6, 7 | the existing `BT-9` test: the emulator's own event is suppressed and one is sent between the scan-disable command and its answer, in a discovery where inquiry and scan run together. The inquiry ends on its own; nothing was cancelled | **taken.** For `BT-9` the history is legal as far as we can read it; the contract now says which command is outstanding |
| S7 | **Held-out *defects*, not only a held-back *procedure*.** If the "fixed revision" of a control is the project's own patch, the control is not independent | 6; 2 | of the three controls: the fix for `BT-8`'s kind is the project's patch, accepted upstream (`86ef0f58bd`); the fix for `BT-21` is the project's patch, not yet upstream; `BT-9`'s fix was not located in the tree we hold | **confirmed in part; taken.** The upstream fix by another author (`60b10121db`) becomes a required fourth control, not an optional one |
| S8 | **The "stop" branch of the decision rule could not fire:** a sweep cannot catch a wrong status or a missing event, so "the cheap finders catch the same" is never true. The real rival is the hand-written test | 6, 7 | — | **yes.** One hand-written native test for the hardest control is the comparator. Three numbers are fixed in advance: seeded mutants the engine kills that the existing testers miss; hours to add the held-back procedure against hours to hand-write its cases; kernel branches reached by generated cases and by no existing test |
| S9 | **Stop extending the interpreter when a procedure does not fit:** accept a hand-written native test instead. Generality is earned by repeated patterns, not by an escape hatch per special case. Freeze the held-back procedure and the allowed data language before the pilot starts | 2, 7 | — | **yes** |
| S10 | **The audio story is too wide to run beside the pilot;** the audit is not. Beside the pilot: the audit, and signal arrival added to one existing streaming test. The story and its perturbation follow | 6; 2 and 7 ask for a separate time box | the existing tests already wait for a recorded signal | **yes, narrowed again** |
| S11 | **Facets and properties must map.** "The contract facet decides the oracle", yet authorisation has no property, and rollback, containment, recovery and data plane have no facet value | 6; 2 | true | **yes:** one list serves both |
| S12 | **The mapping of a failure from below must come from an independent table,** not from the kernel's own; otherwise `BT-21` is judged by characterisation | 6 | true of our draft clause F1/F2 | **yes:** the table is its own small contract, with provenance |
| S13 | **Three kinds of deadline:** a contractual one; an observation budget of the experiment; the harness watchdog. Only the first can show a liveness violation. "Command timeout plus one second" fails for procedures that send several commands | 2, 6, 7 | — | **yes** |
| S14 | **Command credits are not a simple balance.** The controller announces how many commands the host may send; a silent controller legitimately holds one. Compare with the emulator's ledger, or claim only renewed progress | 6, 7 | — | **yes** |
| S15 | **Absence must be observable:** "no reply" is a finding only if the observer was alive through the deadline; keep raw lengths and bytes, per-source sequence numbers, the clock used, and any trace loss | 2, 7 | — | **yes** |
| S16 | **Versions:** contract, scenario format, adapter and target revisions are recorded with every scenario; a materialised action list alone does not replay after the adapter changes | 2 | — | **yes** |
| S17 | **The suite tests itself:** a missing checkpoint never passes; an unseen injection gets no coverage; a doubled reply is seen; a lost trace record invalidates what depends on it; a failed reset invalidates the next case | 2 | — | **yes; these are the pilot's first cases** |
| S18 | **Scenario portability holds along one boundary only.** A scenario held at a controller checkpoint cannot run on the D-Bus adapter; what is shared is evidence format and verdict vocabulary | 6; 2 distinguishes intent from realisation | — | **yes** |
| S19 | **Emulator changes go upstream as a short design question first,** not as private patches; and every perturbation needs an emulator feature reviewed by the same maintainer, so the emulator is a bottleneck to plan for | 6 | — | **yes; the operator's to send** |
| S20 | **Coverage progression lacks "target exposed"** between injected and asserted, although the witnesses require it; correctness and coverage are different measures (a failed case is still coverage) | 2, 7 | true | **yes** |
| S21 | **A small sequence experiment gets a date:** immediately after a passed pilot, one set-model test (add, remove, list of advertising instances), so that it does not slide to the end again | 2 | — | **yes** |
| S22 | Prevention candidates: a reply-length check against a per-opcode table at the one place replies are sent; one completion path for pending commands at endings; a typed terminal-result interface for one command family | 6, 7 | not checked | recorded as candidates for section 11 of the design |
| S23 | Precedents: packetdrill for the scenario form; the kernel's test-result protocol as an export format; input/output conformance testing for "permitted outputs and observable silence" | 2, 7 | not checked | noted |
| S24 | Measures added: share of "not reached" and "inconclusive" with reasons; emulator lines needed; hours to onboard a procedure; reviewer cost from public data (days to first reply and to applied, rounds, follow-up fixes), compared with other people's fixes of similar size | 2, 6, 7 | — | **yes** |

## 3. Corrections to the record in version 2

Reviewer 6 checked the attribution of points against the first-round texts:

- point 14 (no isochronous transfers) was made in round one by 2, 3 and 9, not by 6 or 8;
- point 4 (typing cannot find a wrong mapping) by 2, 8 and 9, not 3;
- point 8 and section 12: reviewer 3 put inventories and coverage first, with reviewer 1;
- point 15: reviewer 6's "one engine" read "one per boundary", which is what was settled.

Reviewer 8 had already corrected point 35. These are errors of the ledger, not of the
design; version 2 stays as sent.

**Points we had lost:** the emulator as a bottleneck (S19); the kernel's own records of
fixed vulnerabilities as a mechanical source for the "age of the repaired commit" table;
a definite date for sequence generation (S21); causal links and sequence numbers in the
trace (S15); versioned contracts (S16).

## 4. One fact about the code, found while checking

Stopping a discovery makes the kernel re-evaluate passive scanning
(`hci_discovery_set_state()` calls the passive-scan update on "stopped"). So "the
controller is not scanning" is not what Success promises; only the scan *belonging to this
discovery* has ended. The contract's clause N4 already says so and now gives the reason.

## 5. What changes

- `bt-defect-discovery/contracts/mgmt.stop-discovery.md` becomes draft 2 (S2, S3, S4, S6,
  S7, S12, S13, S14).
- `bt-defect-discovery/design/part-4-design-after-outside-review.md`: updated, dated entry.
- No version 3 of the review document is planned: seven reviewers say the next evidence
  should come from the pilot's preparations, not from another round.

## Limits

One pass over about fifteen thousand words. Checked in the stored trees: the client
library's reply matching, the authorship of two fixes, the passive-scan call, the existing
`BT-9` test's description, the blocking delay hook. Not checked: statements about other
tools, about real controllers' answers to a late cancel, and about the kernel self-test's
suitability.

---

Complete as of 2026-12-06, not edited afterwards.
