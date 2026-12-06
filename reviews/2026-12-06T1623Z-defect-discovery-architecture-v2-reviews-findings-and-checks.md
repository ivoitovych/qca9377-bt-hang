# The architecture, version 2: four outside reviews, findings checked (2026-12-06)

**What was reviewed.** `2026-12-06T1602Z-defect-discovery-architecture-v2-for-outside-review.md`.
Reviewers 1, 3, 8 and 9 answered in full; reviewers 2, 6 and 7 gave no review this round.
Findings only; the full texts are kept privately. Factual corrections were checked in the
BlueZ and kernel trees of late November before being accepted.

## 1. Verdict

All four: the architecture is coherent and needs no further redesign; build the pilot.
Three of the four (3, 8, 9) add: **not from the worked contract and the decision rule as
written.** Their corrections are concrete and largely the same. Reviewer 9's summary is
the right one: the design no longer needs a wider taxonomy or tool list; it needs its
first contract to survive contact with the real interface.

Reviewer 1 accepts version 2 as the design to implement, with no fundamental contradiction
found between versions.

## 2. The worked Stop Discovery contract was wrong in several places (3, 8, 9)

Each row was checked: the management protocol documentation in BlueZ `1adfe662e`
(`doc/mgmt-protocol.rst`) and `stop_discovery()` / `stop_discovery_complete()` in
bluetooth-next `cf357cfc02` (`net/bluetooth/mgmt.c`).

| clause in version 2 | what the sources say | result |
|---|---|---|
| refusal with a status from "Rejected, Busy, Not Powered, ..." | the documentation lists exactly **Rejected, Invalid Parameters, Invalid Index** for Stop Discovery; Busy and Not Powered belong to Start Discovery. The kernel returns Rejected when no discovery is active and Invalid Parameters when the type differs from the running discovery's | **confirmed wrong.** A status list must be per operation; a failure injected from below is a different thing and needs its own mapping contract |
| "discovery ... started by this client"; "owner closes its socket: discovery stops" | the kernel checks the adapter's discovery state and type, not who started it; nothing in the Stop path ties discovery to the requesting socket | **confirmed unfounded.** The socket owns the *request*, not the discovery. What must hold after the socket closes is about the request (no reply owed, nothing left pending for a dead client); whether discovery stops is unresolved |
| "a late answer changes nothing" | the completion handler reconciles state on purpose: after a failed stop it returns to "finding" if the inquiry or the active scan is still running, otherwise to "stopped"; an upstream fix of 2026-11-02 (`60b10121db`, another author, "Fix discovery stuck after a failed Stop Discovery") is about exactly this | **confirmed too strong.** A late completion must not complete an expired request, touch a newer one, or be delivered to the wrong owner; the controller state it reports must still be reconciled |
| reply, then "Discovering: off", as checkpoints c4 then c5 | the documentation gives no order; it says the discovering state "can come and go multiple times" between Start and Stop. The kernel changes state before replying and says why in a comment | **order removed.** Checkpoints are labels; a required order is a separate, stated edge |
| "two Stop Discovery: one succeeds, one is refused" | not documented; depends on state and order | **marked unresolved** |
| "silence: failed within the command timeout, never success" | does not separate a command that never ran from one that ran with its answer lost | **split** into the two cases |
| the scenario waits for "request accepted" of Start Discovery, while the contract needs discovery *running* | — | **our inconsistency; fixed:** wait for the real precondition, or name "stop while starting" as its own scenario |
| "assumes the controller answers at most once", while scenarios inject a second answer | — | **see section 3** |

The corrected contract is written out, with the provenance of each clause and its
unresolved points, in `bt-defect-discovery/contracts/mgmt.stop-discovery.md`. It is the
first contract of the sub-project and deliberately says less than the version-2 example.

## 3. Assume and guarantee needs two contracts, not one (3, 8, 9)

If a guarantee is conditional on an assumption, breaking the assumption on purpose removes
the ground for demanding the guarantee. Taken:

- **the normal contract:** under permitted behaviour of the environment, the functional
  outcome;
- **the fault contract:** under each *declared* deviation, what must still hold: memory
  safety, authorisation, the right owner, a bounded ending or a declared failure, bounded
  resources, containment, and recovery once the prerequisites return.

The three campaigns keep their different functional expectations but share these baseline
obligations. "Only: no corruption, and recovery or a declared failure" for the hostile
campaign was too weak: a malformed message does not suspend authorisation or isolation,
and it must not cause an endless wait, unbounded growth or a retry storm.

## 4. The pilot's decision rule proved too much (8, 9; 3 on size)

"Extend the engine to all procedures if the known defects are caught and the held-back
procedure needs no new code" does not follow from that evidence. Taken, as three gates:

| gate | question | the first pilot can |
|---|---|---|
| A, validity | are execution, injection, evidence, oracles and replay trustworthy? | answer |
| B, generalisation | does the unchanged abstraction carry over to procedures of a different kind, with modest adapter work? | begin to answer: passing allows **one further procedure family**, not all |
| C, value | does it give verified reach, prevention or lower human cost beyond the most practical alternative? | not answer |

Also taken:
- **a minimum result** is fixed (two procedures, one broken-and-fixed control, one held-back
  third, refusal, silence and late answer, a witnessed semantic oracle); the rest are
  stretch goals. "One week" is a target, not part of the design;
- **the held-back procedure** may need one new *general* primitive; what counts against the
  design is code special to one procedure, and also growth of the data itself into a hidden
  programming language (reviewer 9's strongest objection). Both are measured;
- **"under one build"** becomes "matched toolchain, configuration and harness, separate
  target builds";
- **thirty replays** show repeatability in that environment only; the percentage is dropped;
- **seeded mutations** each name the property they should violate and what proves the
  mutated path ran; "swallow an event, which must fail" is not universal, since a retry may
  legitimately cover it;
- **the independent fix of 2026-11-02** on a failed Stop Discovery is a candidate for a
  held-out historical control.

## 5. Where the first backend lives (3, 8, 9)

Version 2 chose a new tester program in C. All three say: C and the native tester library,
yes; a *new executable*, not yet. The existing management tester already has a data
structure per case (operation, parameters, expected status, expected event, expected
command) and already uses the emulator's hooks to delay answers. **Checked:** that
structure exists with these fields, and five Stop Discovery cases are registered.

Taken: the pilot first tries to **extend the existing tester** with a perturbation
descriptor, checkpoint and witness descriptors and a postcondition callback. A separate
tester is made only if that proves structurally wrong, and then with the evidence why.
Reviewer 9 also corrects us: the multi-machine environment does not start a machine per
case; it can group tests.

## 6. Smaller corrections taken

| # | correction | from |
|---|---|---|
| 1 | **Observation before assertion.** The pilot promised pending-request and command-credit counts that a tester cannot read. Each assertion now names its source of observation, and what is claimed if there is none; internal conservation waits for a tracepoint or test hook | 3, 9 |
| 2 | **A timeout must be witnessed at its source.** For "silence", the trace must show that the kernel's command timeout fired, not the tester's own watchdog; otherwise `BT-21`'s path was never reached | 3 |
| 3 | **Mechanism fidelity.** Four witnesses show that an injection happened, not that it reaches the causal condition of a known defect. The acceptance matrix gains a column for the evidence that it does | 8 |
| 4 | **"Quiet" is per contract,** not global: no obligation, one-shot work or deferred transition *relevant to this contract's objects* remains, and its allowance has passed. Liveness is checked while waiting, and a post-terminal observation interval catches a duplicate reply or late damage | 3, 8, 9 |
| 5 | **Verdicts:** a result per mandatory property (passed, failed, not evaluated, not applicable, ambiguous) under the seven verdicts; "inconclusive" must carry a reason; a healthy control has no injection and its witness says so | 8, 9 |
| 6 | **A scenario targets a property; it has not broken one.** The six facets describe a finding. A generated scenario carries only what is known before it runs | 8, 9 |
| 7 | **Recovery is recorded as dimensions,** not one ordered grade: action taken, who started it, time to service, what was affected, user intervention. An automatic adapter reset can be worse than a manual reconnect of one device | 3, 8, 9 |
| 8 | **Differential testing** against another implementation had dropped out of the ledger: accepted as a later cross-check; a disagreement is a thing to investigate, not a verdict on Linux | 3 |
| 9 | **A confirmed violation need not wait for its root cause.** States: candidate, reproduced, violation confirmed, root cause found, fix validated | 8 |
| 10 | **Prevention outcomes are not strictly ranked,** and "no practical static prevention; dynamic contract kept" is a valid outcome. Every confirmed class is also asked whether it yields a new property, perturbation or oracle | 8, 9 |
| 11 | **Timing and answer content are two axes,** not one ("just before the deadline" does not mean "success") | 3 |
| 12 | **Bounds need finite domains:** which statuses, delays, occurrences of a checkpoint and configurations were enumerated | 9 |
| 13 | **The audio story must pin its policy:** the session policy's own switch and restore delays are part of the deadline; first an unperturbed pass, then one interruption; fresh content, not merely non-zero samples; the observation point must be the far end | 8, 9 |
| 14 | "Missing follow-up commit" and "recent introducing commit" give **candidates**, not conclusions | 8, 9 |
| 15 | "Three models" beside "no formal model yet" reads as a contradiction: the three are records; the other is an executable state model | 3 |
| 16 | The "roughly a third" of forty defects cannot be checked from fifteen rows: the whole matrix is to be shown, or no fractions given | 3, 8 |

**Facts in version 2 corrected by the reviewers:**

- "Crash oracles only" for the fuzzers is too narrow: the 2026 fuzzer's evaluation enabled
  memory, lock, undefined-behaviour, hung-task and stalled-work detection. The distinction
  that matters is diagnostic oracles against semantic ones. (Not checked by us.)
- RootCanal and the simulated-radio controller are different things and were lumped
  together as "LE-centred"; the first has classic and LE channels. (Not checked by us.)
- Simulated time: "timeouts cost nothing and runs repeat" overstates; logical time advances
  without waiting, and CPU scheduling still need not repeat.
- "Nothing described here has been built or run" sits beside "an inventory script exists";
  the precise statement is that no generator, runner, oracle or campaign exists.
- The lanes table puts the cross-layer story after the pilot while 10.5 puts it beside:
  our editing slip.

**One reviewer statement we could not confirm:** that the sound server's daemon-restart
test is marked as an expected failure. In PipeWire `20128216d` we found no such mark. We
did find that those tests already wait for a recorded signal (`pw_record_wait_signal`),
so "a check that audio arrives" exists there in some form; what it proves about the far
end is for the audit.

## 7. Points not taken, or kept open

- Renaming "contract broken" to two fields everywhere and splitting verdict from execution
  status in the public vocabulary: taken as result fields, not as new verdict names.
- Reserving a fixed share of effort for domains nobody knows how to test yet (8): a good
  rule, left to the operator.
- A small formal model *before* the pilot to settle the contract's open points (9): allowed,
  not planned.

## 8. What changes

- `bt-defect-discovery/contracts/mgmt.stop-discovery.md`: the first real contract.
- `bt-defect-discovery/design/part-4-design-after-outside-review.md`: updated today for
  sections 3 to 6 above, with a dated entry.
- The version-2 document stays as sent; its known errors are this page.

## Limits

One pass over about fourteen thousand words. Checked in the stored trees: the documented
errors of Stop Discovery, the kernel's two functions, the tester's data structure, the
presence of the 2026-11-02 fix, the sound server's test file. Not checked: the reviewers'
statements about other tools and about the session policy's default delays.

---

Complete as of 2026-12-06, not edited afterwards.
