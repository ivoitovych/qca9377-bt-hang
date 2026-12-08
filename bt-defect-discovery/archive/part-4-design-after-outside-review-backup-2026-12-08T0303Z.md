# Part 4: the design after outside review (2026-12-06; the current design)

**Status.** This page is the current design of the defect-discovery suite. Parts 1 to 3
and the vision of 2026-12-05 are kept as the record of how it was reached; where they
differ from this page, this page holds. It takes in six outside reviews
([findings and checks](../../reviews/2026-12-06T0338Z-defect-discovery-vision-outside-reviews-findings-and-checks.md)).
Nothing here has been built or run. Unlike the pages in `reviews/`, this one is edited as
the design changes; changes are dated at the end.

## Contents

1. What is claimed, and what is not
2. The fault model: six facets, with the old tree as tags
3. The unit of work: a procedure contract and a scenario
4. One perturbation engine
5. Oracles
6. Verdicts and witnesses
7. Execution regimes, coverage, and what is reused
8. Order of work, and the pilot that decides
9. What is done with findings
10. Open questions

## 1. What is claimed, and what is not

**Claimed:** for *declared* procedures, configurations, perturbations and bounds, the suite
generates adverse histories, checks stated contracts on them, and produces replayable
evidence both of what was covered and of each violation.

**Not claimed:** that every member of a defect class is found; that the stack is covered;
that a clean run means absence of defects. "Exhaustive" is only ever said of a named
bound, for example "every single perturbation at every checkpoint of Stop Discovery".

**Its own ground**, where existing tools are blind: behaviour that is wrong without
crashing (wrong status, lost error, stale state, no progress); failure from the layer
below; endings and recovery; stories that cross layers. Crash finding from malformed input
belongs to the existing fuzzers and is fed, not rebuilt.

**Two goals rank above the count of findings:** prevention (a change that makes a class
impossible is worth more than a list of its members) and not costing upstream reviewers
more time than is given back.

## 2. The fault model

Three models are kept apart, related many-to-many: the **defect model** (what is wrong:
the facets below), the **scenario model** (how it is exposed: section 3) and the
**prevention model** (how recurrence is stopped: section 9).

A **finding** is described by independent facets. No facet is a tree; a finding has one
value, or several, or "unknown", in each. A generated **scenario** carries only what is
known before it runs: the property it targets, the trigger it applies, the boundary and
the context. It has not broken anything yet; "contract broken" and "origin" are filled in
only after a violation is seen and diagnosed.

| facet | values | it decides |
|---|---|---|
| **Contract broken** | lifetime; ownership; correlation (right request, owner, incarnation); balance (credits, references, counts); progress (liveness); failure reporting; agreement between layers; input handling; authorisation | the oracle |
| **Trigger** | second request; message lost, late, duplicated, reordered, spurious; error from below; ending (close, peer loss, power-off, removal, owner death, rfkill); suspend and resume; restart of one party; resource exhaustion; edge value; malformed input; configuration; version change | the generator |
| **Boundary and object** | air to controller; controller to transport; transport to core; core to sockets and management; daemon to D-Bus clients; daemon to sound server; disk to daemon. Object: request, connection, channel, advertising set, transport, transfer request, bond | the harness, and who owns the fix |
| **Context** | controller capabilities and quirks; transport; kernel configuration; profile; number of clients, devices, adapters; kernel and daemon versions | applicability |
| **Reach** | ordinary use; local unprivileged client; paired peer; unpaired peer in radio range; the controller or a USB device; privileged synthetic controller only | priority, and the reporting route |
| **Origin** | original; regression; backport without its dependency; fix-induced | the process remedy |

Consequence (wrong result, service lost, memory corrupted, leak, disclosure, silence) is
recorded too, as a plain field.

**The old tree survives as tags.** The numbered leaves of the vision (1.1 to 11.3) remain
as stable labels, so that earlier pages and the reviews stay readable. They are no longer
exclusive, and counts per leaf are not shares. Corrections: `BT-21` is tagged failure
reporting (wrong mapping), not late answer; `CO-38` is a set/count confusion, not
identifier reuse; `BT-17`'s attribution to firmware is provisional; allocation failure and
edge values are triggers; suspend is not an ending (some objects must survive it).

**Classes added by the reviews**, each a contract-and-trigger pair to be probed on purpose:

| class | example |
|---|---|
| stale completion against a new incarnation | an old reply arrives after reconnecting the same peer or reusing a handle |
| partial commit and rollback | step three of five fails after steps one and two were visible |
| progress and fairness | a lost wake-up; a command credit never returned; one stalled device blocking another |
| balance | credits, references, autosuspend counts, pending counts not back at baseline |
| parent and child objects | the voice link against its data link; two voice links against one USB setting |
| restart and resynchronisation | the daemon or sound server restarts while the other side keeps state |
| controller messages out of state | a duplicated completion; an event for an unknown handle |
| duplication and omission | an event twice; half of a logical pair never sent |
| uninitialised bytes to userspace or to the air | the mirror image of an empty reply |
| cross-object and multi-client interference | two clients on one device; two devices on one adapter |
| persistence | bond or cache state after a crash, an upgrade, a one-sided removal |
| negotiation and fallback | both sides support a mode and choose incompatibly; the fallback is never tried |
| data plane | connected and acquired, and no sound |
| human recovery | any scenario whose only exit is "remove the device and pair again" |

## 3. The unit of work

**A procedure contract** is the reviewed, hand-written part. One per procedure, at the
boundary only (what a client or peer can observe), never the implementation's private
flags:

- identifier, the specification or documentation it comes from, the revisions it holds for;
- preconditions (capabilities, state), actors, what owns what;
- checkpoints that can be observed, and how each is witnessed;
- the perturbations that apply, and how each is witnessed;
- the permitted immediate answers, terminal outcomes and side effects, per perturbation;
- deadlines in simulated time, the allowance for deferred clean-up, a wall-clock escape;
- the recovery probe; the reset recipe;
- the known historical defects it must catch, and the seeded mutations that test it;
- **the provenance of each clause:** normative specification; documented interface; an
  agreed maintainer reading; a structural invariant (a count that must balance);
  observation of hardware; or existing behaviour. The last is characterisation only and is
  never used as an oracle.

**Two contracts per procedure, not one.** A guarantee that is conditional on an assumption
cannot be demanded once the assumption is broken on purpose. So each contract has:

- a **normal contract**: under permitted behaviour of the environment, the functional
  outcome;
- a **fault contract**: under each *declared* deviation, what must still hold: memory
  safety, authorisation, the right owner of every reply, a bounded ending or a declared
  failure, bounded resources, containment, and recovery once the prerequisites return.

Clauses that are not established are listed as **open** and generate no correctness test.
Across layers the contracts chain: what one layer guarantees is what the next may assume.

**Every assertion names its observation.** If a tester cannot see a thing (the kernel's
pending-command list, its command credits), the contract says so and claims only what
shows from outside, until a tracepoint or test hook exists.

**Checkpoints are labels, not an order.** A required order between two observations is a
separate, stated clause. **Timing and answer content are separate axes.**

The first real contract is `../contracts/mgmt.stop-discovery.md`.

**A row first, a document only by exception.** Most commands need no contract of their own.
General properties (section 5) carry most of the weight, and per command a row suffices:
the documented reply size and statuses, a one-line postcondition over the controller's
real state, a recovery probe. A full contract is written only where a general rule would
give a false alarm. Ninety-three long contracts would be the second implementation the
reviewers warn of. **Checkpoints are recorded from a healthy run, not specified:** existing
behaviour decides where to cut, never what is correct. **When a procedure does not fit the
data, it gets a hand-written native test;** the interpreter is not extended for it.

Where the documentation does not say what should happen, the finding is first a **contract
ambiguity**: the first observed behaviour is neither a bug nor the expected result.

**A scenario** is generated: contract, checkpoint, perturbation, configuration, seed. It is
stored fully materialised (the action list, not only the seed), so that it replays after
the generator changes.

**Inventories** (commands, events, options, quirks, error codes) are still extracted from
the sources by script and kept apart from the contracts, so that a new upstream value
appears as an unclassified row and cannot silently change an oracle.

## 4. One scenario representation, several execution adapters

Not five walkers, and not one universal engine either. **One representation** of a
scenario, of the trace and of the verdict; **execution and reduction are specialised per
boundary** (emulated controller hooks; kernel fault injection; checkpoints on several
CPUs; D-Bus and process control; USB device emulation; hardware). Delaying an answer from
the controller and delaying a work item in the kernel mean the same thing and are done in
quite different ways; shortening a failing management sequence, a race reproducer and a
hardware suspend failure are three different problems. The "walkers" of the earlier parts
are generation policies:

| policy | perturbations |
|---|---|
| failure | answer with a chosen status; transport error; allocation failure at the nth call |
| timing | silence; answer just before the deadline; just after it; after cancellation |
| ending | close, peer loss, power-off, controller removal, owner death, rfkill, at a checkpoint |
| interleaving | a second operation or a spontaneous event at a checkpoint |
| duplication | a completion or event twice; out of order; for an unknown object |
| configuration | a quirk, a controller generation, a kernel line |

**A perturbation says where it acts:** before the controller executes the command; after
execution and before the answer; or on delivery. "Command lost" and "answer lost" look
alike to the host and leave the controller in opposite states. **A campaign classifies the
whole history:** in the valid campaign a perturbation is a legal move of the controller
model, which then answers consistently; a raw injected event is hostile unless the history
is shown legal. **Holds are queued, never slept.** **A scenario is portable along one
boundary only;** across boundaries what is shared is the evidence format and the verdict
vocabulary.

**Bounds are stated.** First every single perturbation at every checkpoint of a procedure;
then pairs around a shared resource; beyond that, random with a recorded seed.

**Three campaigns are kept apart, with different oracles:** valid but awkward behaviour
(the specification allows it); known deviations of real devices; hostile or impossible
behaviour. They differ in the functional outcome they may demand; all three share the
fault contract's baseline. A malformed message does not suspend authorisation or isolation,
and must not cause an endless wait, unbounded growth or a retry storm.

**Per command, an applicability table** replaces "every command times every code": its
completion form (status then event, or complete), the statuses it may carry, what a
success and a failure payload hold, where its timeout comes from, its effect on command
credits.

## 5. Oracles

The seven invariants of the vision are replaced by these.

| property | statement |
|---|---|
| **Safety reports** | no unexplained detector report, with the enabled detectors recorded and expected failures named narrowly |
| **Terminal outcome** | every accepted request reaches at most one terminal outcome, and that outcome is one the contract permits; whether it must be *delivered* depends on the caller still existing |
| **Truthful success** | each success indication's own postcondition holds (acceptance and completion are different promises), checked against the emulated controller as ground truth |
| **Liveness** | every accepted finite procedure resolves within its declared budget of simulated time, under stated assumptions; a wall-clock watchdog stands behind it, because a deadlocked simulation does not advance its own clock |
| **Correlation** | a completion affects only the request, owner and incarnation it belongs to |
| **Conservation** | credits, references, pending counts, descriptors and queued work return to the baseline the contract names, after the allowed clean-up delay |
| **Rollback** | after a partial failure the state is one of: rolled back, committed, or a declared degraded state |
| **Consistency relation** | the states of the layers satisfy a stated relation within a bound; never plain equality (a data link up, a profile not yet connected and an audio node absent can all be right at once) |
| **Containment** | a failed client, device or adapter does not break an independent one, where the contract promises independence |
| **Recovery** | once the prerequisites are restored, the procedure-specific probe succeeds within a bound, and again after repeated failure. The probe runs before any reset. Recorded as **separate dimensions**, not one ordered grade: the action taken; who started it; time to restored service; what else was disturbed (request, connection, profile, device, adapter, daemon, audio system, session); whether a person had to act. An automatic adapter reset can be worse than a manual reconnect of one device |
| **Data plane** | where the contract promises a service, a known signal sent is a signal received |
| **Metamorphic relations** | add then remove equals nothing; power off and on equals a fresh start; an unrelated adapter changes nothing; a harmless delay changes no outcome. Each with its conditions of validity |

The list of properties is also the list of values of the "contract broken" facet; the two
must not drift apart. Authorisation and confidentiality are properties even though the
pilot does not test them. **Deadlines are of three kinds:** contractual; the experiment's
observation budget; the harness watchdog. Only the first shows a liveness violation.
**Replies are observed on the wire,** not at a client library's callback, which hides a
second reply. **Command credits** are compared with the emulator's ledger, not treated as
a balance.

Detectors (memory, leak, lock, race, uninitialised memory, debug objects) are instruments
that give evidence for some of these; they are not the definition of correct.

Trace monitors are small and separate; the suite does not grow a second Bluetooth
implementation. Each oracle's false-positive rate is measured before it is trusted, and
semantic oracles are added one procedure at a time.

## 6. Verdicts and witnesses

A case counts only with four witnesses: the precondition was reached; the perturbation was
injected; the target met it; the assertion was evaluated.

| verdict | meaning |
|---|---|
| pass | all four witnesses, every applicable property held |
| fail | a stated property was violated, with a replayable trace |
| inconclusive | observed, but the contract does not decide |
| unsupported | the target lacks the feature |
| invalid scenario | the generator produced something the model excludes |
| not reached | the checkpoint or the injection never happened |
| harness error | the runner, emulator or instrumentation failed |

Only *pass* is green. *Not reached* is never counted as covered.

Under the verdict, each mandatory property has its own result: passed, failed, not
evaluated, not applicable, or ambiguous. A pass needs every mandatory property observed
and passed. *Inconclusive* always carries its reason (contract open, observation missing,
correlation ambiguous, trace incomplete). A healthy control has no injection, and its
witness says so. For a timeout, the trace must show **where the timeout came from**: the
kernel's own command timeout, not the tester's watchdog.

**Settled is defined per contract,** not for the system: no obligation, one-shot work or
deferred transition relevant to this contract's objects remains, and an observation
interval after the terminal outcome has passed (it catches a second reply or late damage).
Liveness is checked while waiting, not after.

## 7. Regimes, coverage, reuse

**Regimes**, because no single build finds everything and detectors change timing:

| regime | finds | gives up |
|---|---|---|
| deterministic emulator on simulated time | protocol timing, status and payload contracts, cancellation, bounded sequences | real concurrency |
| several CPUs under the race detector and lock prover | data races, lock order | determinism |
| memory and lifetime (memory-error detector, leak detector, debug objects, uninitialised-memory detector where supported) | lifetime and leak classes | speed |
| cross-layer (daemon, sound server, session policy, scripted peer, client workload) | policy conflicts, data plane, user stories | isolation of the cause |
| transport and hardware | the real driver, real suspend, firmware | repeatability |
| compatibility | selected kernel lines and daemon versions, by commit, parent against fix | breadth per run |

**Coverage** is a progression per cell, never one percentage:
`discovered, applicable, supported by the backend, generated, reached, injected, target
exposed, asserted, passed or failed`, plus
excluded (with reason) and not yet modelled. It is reported per view: contract, transition,
interruption, ownership, configuration, and sensitivity (seeded mutations and historical
defects caught).

**Reuse before building.** Each to be tried on one concrete need first; none was run by us.

| need | candidate that exists | known limit |
|---|---|---|
| scripted, misbehaving peer | Bumble (a Python host and virtual controller) | profile behaviour needed must be checked per profile |
| second controller model | RootCanal (classic and LE channels; abstracts link-layer negotiation) | not physical-radio fidelity; not checked by us |
| controller on a simulated radio | Zephyr's controller with BabbleSim | depends on the protocol under test; not checked by us |
| a second host implementation for differential runs | Bumble, Zephyr, Android's stack | later; a disagreement is a thing to investigate, not a verdict on Linux |
| real USB driver without hardware | Raw Gadget with the dummy host controller | **no isochronous transfers** (confirmed), so not the voice path |
| allocation failure, systematically | the kernel's per-task `fail-nth` | misses work done in another task |
| timer or work inside freed memory | the kernel's debug-objects options | build cost |
| in-kernel trace monitors | the Runtime Verification subsystem | no Bluetooth monitors exist |
| sibling search | Coccinelle (shapes), Smatch (value flow), Sparse (types) | long data flow exceeds the first; all need review of hits |
| sequence generation and reduction | a property-testing library with state machines | needs a good reset to reduce reliably |
| configuration sampling | constrained covering arrays (NIST's tooling) | constraints must exclude impossible quirk sets |
| state- and configuration-guided fuzzing | the existing kernel fuzzer; FuzzBT | diagnostic oracles (memory, lock, hang detectors), not the semantic contracts aimed at here |
| specification-derived cases | the qualification test lists and their automation | conformance, not recovery; tooling not Linux-native |
| whole-stack tests with a sound server | PipeWire's own tests on the BlueZ test environment: streaming for A2DP, LE Audio and hands-free, a daemon-restart test, profile-switch tests (seven tests, checked 2026-12-06) | hand-written; no generated faults or chosen interruption points; to be audited for what they assert about audio actually arriving |
| misbehaviour switches for a peer | the emulated host (`bthost`) the existing testers already use | to try |

## 8. Order of work, and the pilot that decides

**Before anything is built** (days, no infrastructure):
1. **Acceptance matrix on paper:** each known defect against the policy and oracle that
   should catch it, and whether emulation can reach it. Needs the maintainer's check of the
   defect descriptions first.
2. **Instrumentation sweep** of the tests that exist: leak detector, debug objects,
   uninitialised-memory and undefined-behaviour checkers, `fail-nth`, sanitizers on the
   daemon and the testers.
3. **Variant analysis** of the known defects, and the data-flow query "a possibly negative
   value stored into a one-byte status".
4. **Fix-history tables** read by a person: age of the commit each fix repairs; who found
   each class (fuzzer, sanitizer, static tool, user).

**The pilot (one week), which decides whether the engine is built at all.**

*Question:* can one small generic perturbation mechanism, with a handful of contracts,
catch known defects without code written for each, pass their fixed trees, and reach
anything new, at an acceptable cost in triage?

*Scope:* the existing kernel tester and emulated controller only. **First attempt: extend
the existing management tester** (it already has a data structure per case and uses the
emulator's hooks) with a perturbation descriptor, checkpoint and witness descriptors and a
postcondition callback. A separate tester only if that proves structurally wrong. Two or three management
procedures with different completion forms (candidates: Set Device Class, Start and Stop
Discovery, power-off with a command pending), plus one held back and used only at the end.
The held-back procedure must differ in kind (another completion form or ownership pattern):
procedures that share their underlying machinery show reuse, not generalisation.

*Perturbations:* success; a refusal; command lost; answer lost; an answer just before the
deadline; just after it; a spontaneous legal event while a command is outstanding;
power-off while pending.

*The first cases test the suite itself:* a missing checkpoint never passes; an unseen
injection earns no coverage; a doubled reply is seen on the raw socket; a lost trace
record invalidates what depends on it; a failed reset invalidates the next case.

*Checked:* terminal outcome and payload, the caller that receives it, clean-up, the
recovery probe, the detectors.

*Controls:* a known broken revision and its fixed revision under the same build (`BT-8`,
`BT-21`, then `BT-9` as the harder one); a healthy case and a permitted awkward ordering
that must pass; seeded mutations (a wrong status mapping, a dropped completion, a doubled
completion) that must fail.

*Fixed in advance:*
- every counted case has its four witnesses;
- each chosen known defect fails on its broken revision and passes on its fixed one;
- the held-back procedure runs on the unchanged engine with data only, no new control code;
- thirty replays of each failure give the same diagnosis (repeatability in that
  environment; it says nothing about other schedules or machines);
- each seeded mutation names the property it should violate and what proves the mutated
  path ran;
- counts of generated, reached, injected and asserted cases are kept, so that a result
  with no findings can be told apart from one that never reached its target;
- the hours spent on the engine and on each true and false finding are recorded.

*Minimum result* (anything beyond it is a stretch goal; "one week" is a target, not part
of the design): two procedures; one broken-and-fixed control under matched toolchain,
configuration and harness; a held-back third procedure; refusal, silence and late answer;
one witnessed semantic oracle.

*Three gates, not one decision:*

| gate | question | this pilot |
|---|---|---|
| A, validity | are execution, injection, evidence, oracles and replay trustworthy? | answers it |
| B, generalisation | does the unchanged abstraction carry to a procedure of another kind with modest adapter work? | begins to: passing allows **one further procedure family**, not "all procedures" |
| C, value | does it give verified reach, prevention or lower human cost beyond the most practical alternative? | cannot answer it |

*Outcomes:* controls work and transfer is cheap: expand to one more family. Semantics sound
but observation or synchronisation missing: add one justified capability, or narrow. Every
procedure needs special control logic, or the data grows into a hidden programming
language: prefer a library of primitives to a generator. A simpler method gives the same
verified scope at lower cost: prefer it and keep the useful parts. Results ambiguous
because contracts or observations are weak: repair the experiment; conclude nothing about
the code. A new defect is a bonus; a new crash that cannot be replayed is not a success.

*The rival is the hand-written test,* not the sweep (a sweep cannot catch a wrong status).
One native test is hand-written for the hardest control, and three numbers are fixed
before the pilot: seeded mutants the generated cases catch that the existing testers miss;
hours to add the held-back procedure against hours to hand-write its cases; kernel
branches reached by generated cases and by no existing test. The held-back procedure and
the allowed data language are frozen before the start. A control whose "fixed" revision
is the project's own patch is weak; one upstream fix by another author is required.

*Also measured:* new general primitives against code special to one procedure; the size
and complexity of the data per procedure; for each known defect, the evidence that the
scenario reaches its **causal condition**, not merely that an injection happened.

**Beside the pilot: an audit, and one assertion.** The whole-stack story (music,
microphone, music again) crosses three daemons' policies and is the hardest scenario in
the stack; it follows the pilot. Beside the pilot, in its own time box: read and run the
seven existing whole-stack tests in the sound server's tree, record what each asserts (they
already wait for a recorded signal), and add to one streaming test a check that a
*distinct* signal arrives at the far end.

**Straight after a passed pilot:** one small sequence experiment against a set model (add,
remove and list advertising instances), so that sequence generation does not slide to the
end again.

**What is worked on first** is chosen by: how many defects of the kind are likely, times
the absence of an existing detector, times the effect on a user, times whether a strong
oracle can be built. Density alone points at ground the fuzzers already hold.

**After the pilot,** in this order unless the pilot says otherwise: the engine across the
management and connection procedures; random sequences against a small model, with
reduction; one whole-stack audio story with a signal check; one minimal USB slice (a
supported descriptor set, one pending transfer, one interruption, one recovery) before any
budget for transport emulation; the whole-stack coverage report when it arrives with tests
that fill its rows.

## 9. What is done with findings

- Candidates go to the register (`../REGISTER.md`) and are grouped by likely cause before a
  person looks; a hundred failing cases from one cause are one entry. A reproduced violation
  of an established clause is a confirmed finding before its root cause is known.
- Every confirmed class is also asked what it teaches the suite: a new property, a new
  perturbation, a new oracle, a configuration it depends on.
- **Every confirmed class gets a prevention outcome,** recorded beside its fix: the local
  repair; a native regression test; a dynamic detector; a static rule; and, where one
  exists, a change of interface, type or ownership rule that makes the class hard to
  write. No large refactoring on speculation: the suite first shows that the pattern
  recurs, then tests the change.
- What the suite costs and saves is measured at each stage (diagnosis, repair,
  verification, review), and running it on other people's patches is a goal in its own
  right.
- Outward: one root cause, one small reviewable series, with the test or detector that
  finds it. The class is context in the cover letter, never a pile of unreviewed matches.
- Small batches.
- **Emulator changes are put upstream as a short design question first,** not kept as
  private patches. Every new perturbation needs an emulator feature reviewed by the same
  maintainer, so the emulator is a bottleneck to plan for.
- Reviewer cost is read from public data (days to first reply and to applied, rounds,
  follow-up fixes), compared with other people's fixes of similar size.
- Each upstream's current procedure for security reports is re-read before each such
  report; the procedures differ between projects.
- Reach is assessed before severity is claimed: a failure that needs a privileged synthetic
  controller is not a remote vulnerability.

## 10. Open questions

1. Is the engine worth building, or do the sweep and variant analysis capture most of the
   value? (The pilot.)
2. How few contracts carry how many defects? (The acceptance matrix.)
3. Which outside tool survives a trial on a real need?
4. Does most repair work fix recent commits? If so, testing patches before they merge
   beats searching old code. (The fix-history table.)
5. Where should whole-stack tests live, given that three projects own the stack and one of
   them already has streaming tests?

---

*Written 2026-12-06. Changes after this date are listed here.*

- **2026-12-08, signed off** (`reviews/2026-12-08T0219Z-defect-discovery-architecture-v3.4.5-signed-off-by-all-seven-reviewers.md`): all seven reviewers answer go on version 3.4.5; no
  block stands; rounds on the whole design are over. Five dissents remain on record, none
  holding anything, each with the iteration that can settle it (`../DECISIONS.md`). Three
  sentences of 3.4.5 with older wording are corrected in the living pages and the text is
  not reissued. Nothing is started: each iteration starts on the operator's word.
- **2026-12-08, version 3.4.5, with the errata of the recheck** (`reviews/2026-12-08T0051Z-defect-discovery-architecture-v3.4.5-final-with-errata.md`; findings and the
  errata with their old and new wording: `reviews/2026-12-08T0051Z-defect-discovery-recheck-of-v3.4.4-findings-and-errata.md`): six of seven rechecked 3.4.4; five
  go with nothing held, reviewer 3 holds four corrections on sentences that had not caught
  up. Sixteen errata, none changing a decision; one card added (the transport rig's
  profile) so that no stream waits behind another's. **3.4.5 is the final text.**
- **2026-12-08, version 3.4.4, corrected after the ballot** (`reviews/2026-12-08T0030Z-defect-discovery-architecture-v3.4.4-for-recheck.md`; findings:
  `reviews/2026-12-08T0030Z-defect-discovery-ballot-on-v3.4.3-findings-and-corrections.md`): all seven reviewers voted on 3.4.3. Two go with dissents, five with blocks
  on single decisions; every block is taken. X1's order (probes first, in a disposable
  environment; a tester only in a profile that has passed; the runner inside an outer
  confinement); acceptance by kind of package; K1's cards in sequence and no envelope card;
  the envelope private to K first; a monitor record shows an emission and not that there
  was no other (F-013); a mutant is detected only by the check it names; audio controls
  that need a fixture record; DD-0001 and the register's own description corrected. Stale
  sentences removed. Dissents and one new known disagreement recorded in `../DECISIONS.md`.
  **3.4.4 is the text for the recheck of the changed decisions.**
- **2026-12-08, version 3.4.3, for sign-off** (`reviews/2026-12-08T0006Z-defect-discovery-architecture-v3.4.3-for-sign-off.md`): 3.4.2 with the reasons written in, at
  the operator's request: a short section on the line of thought the rules follow from
  (what went wrong and how it was found; how a test system deceives its makers; how little
  is known of what is correct; whether the method pays; cheap change and parallel work;
  what leaves for upstream), and a "because" beside each of the 48 decisions
  (`../DECISIONS.md`). No decision changed. A case no rule covers is decided by the
  reason; a rule whose reason no longer holds is open again. **3.4.3 replaces 3.4.2 and is
  the text for the sign-off round.**
- **2026-12-08, version 3.4.2, for sign-off** (`reviews/2026-12-08T0001Z-defect-discovery-architecture-v3.4.2-for-sign-off.md`): 3.4.1 with one paragraph added at
  the operator's request: what the small tasks are for (each small, well shaped and well
  scoped, so that it can be done with modest effort and little context and still be done
  well; the quality comes from the card and its acceptance test). In `../COMPONENTS.md`
  and decision D45. **3.4.2 replaces 3.4.1 and is the text for the sign-off round.**
- **2026-12-07, version 3.4.1, for sign-off** (`reviews/2026-12-07T2359Z-defect-discovery-architecture-v3.4.1-for-sign-off.md`): 3.4 polished after a second
  cross-review that arrived before 3.4 had gone out (findings:
  `reviews/2026-12-07T2359Z-defect-discovery-second-cross-review-findings-and-polish.md`). No decision added. K1 made smaller (a labelled duplicate at
  the observer's input in place of a kernel that emits a reply twice); card T1-a closed by
  reading (F-118: the transport emulation runs wholly inside its guest); four sentences on
  isolation (probes aim at stand-ins; a qualification lapses with its profile; a weak
  probe named; no administrative privilege); the clause mark `[read]` renamed `[prop]`;
  register rows F-110 to F-117 restored; the ballot's rules of validity; tables of what
  reviewers agree on and where they are known to differ. **3.4.1 replaces 3.4.**
- **2026-12-07, version 3.4, for sign-off** (`reviews/2026-12-07T2336Z-defect-discovery-architecture-v3.4-for-sign-off.md`): version 3.3 with the
  corrections of the entry below, the cross-review's additions (a part is built and tested
  seeing only what it declares; three levels of checking; an interface is provisional,
  candidate, then stable; the acceptance test of a task is run by someone else), the
  operator's restated aim for the component model, development locality as a requirement,
  work packages, and the design as numbered decisions with a ballot (`../DECISIONS.md`).
  It is the fullest statement and replaces 3.3. Sections above that differ from it are
  superseded.
- **2026-12-07, after seven reviews of version 3.3**
  (`reviews/2026-12-07T0755Z-defect-discovery-architecture-v3.3-reviews-findings-and-checks.md`): all seven say go on to the first running iterations after targeted
  corrections, and no further design round. **Corrected against source** (each a row of
  `../FACTS.md` with its command): a reply is observable on the monitor channel, not on a
  second control socket (F-009; sections 3 and 6 above, and iteration K1); the client
  library can overlap requests and the tester already does (F-008; F-006 withdrawn); Set
  Device Class answers a failed operation with Command Complete where the documentation
  says Command Status (F-027; `../REGISTER.md` DD-0001); the discovery race is not a Stop
  Discovery history (F-068; the contract's draft 5); a timeout status has two possible
  sources, and the two status mappings split by path (F-028, F-029). **Withdrawn:** that a
  bound on dependencies keeps complexity linear; that an overlay captures writes; that a
  proposed table can yield "violated". **Changed:** isolation as a tested capability with a
  narrower guarantee, and an iteration X1 before anything runs; components cut out only
  when needed, checks not shared until a second stream needs one, the record format an
  envelope only (`../COMPONENTS.md`, rewritten); stream independence and "works" defined;
  a fifth ending; results per property stored, the single verdict derived (section 6
  above describes the verdict as the result: that is superseded); a fact grade for derived
  statements. `../PLAN.md` carries the corrected iterations. Where sections above differ,
  this entry and those pages hold. Version 3.3 in `reviews/` is not edited.
- **2026-12-07, version 3.3 of the review document** (`reviews/2026-12-07T0650Z-defect-discovery-architecture-v3.3-for-outside-review.md`),
  after a self-review of 3.2 against the main project's records and four requirements of
  the operator. Corrected there (its section 13.2 lists each): the first verdict experiment
  starts from a hand-written case that already exists; the transport driver's defects were
  already reproduced by the project's emulation; not all defects were found by hand; the
  founding failure is shown as far as a missing device-table entry; upstream's automation
  runs no tester on transport-driver changes; thirteen functional modules. **Added:**
  the suite as loosely coupled components with their own tests, interfaces and versions,
  at most three dependencies each, no cycles, none across streams (`../COMPONENTS.md`;
  section 7 above, the component diagram, shows roles and is no longer the unit of
  construction); isolation by construction (`../COMPONENTS.md`); the plan as independent
  streams built in iterations that each start from something working (`../PLAN.md`,
  replacing the step sequence of 2026-12-06). The design remains a proposal; nothing is
  empirically established. Version 3.3 is the fullest statement and replaces 3.2.
- **2026-12-07, after reading the main project's foundations again** (`BRIEF.md` sections 0,
  5, 7, 8, 8a; `docs/upstream-practice.md`): no change to the design. This design is a
  proposal, reviewed as text; nothing in it is empirically established. Recorded in
  `../PLAN.md` for the review and the steps: a device flag is a bundle of behaviours, not
  one factor (section 2's context facet; section 4's combinations); the founding hang is
  reachable only on the real device, and its cause is shown as far as the missing table
  entry, not as far as the firmware (section 8's acceptance matrix); a base run of the
  unmodified tester precedes the self-tests; the transport driver has already been
  exercised here over usbip (section 7's reuse table names another arrangement).
  `../FACTS.md` now carries a command and its output for each row, after the form of
  `docs/upstream-practice.md`, and one count is corrected by it: thirteen functional test
  modules in BlueZ, not fifteen. **That wrong count is also in version 3.2 of the review
  document (section 1.2 and fact F-066 there), which is not edited; reviewers are to be
  told.**
- **2026-12-06, after the reviewers' research on outside knowledge and on an incremental
  process**
  (`reviews/2026-12-06T1734Z-defect-discovery-outside-research-and-incremental-process-findings-and-checks.md`):
  no new component. **Section 8's pilot is replaced by `../PLAN.md`**: steps of one question
  each, prediction and stop condition first, something standing alone after each, review of
  results in place of review of the design. **Section 10's open questions move to
  `../PLAN.md`; the unverified statements to `../FACTS.md`**, each at a grade. Corrected:
  the client library may hand a stray reply to another pending request (F-005; sections 3
  and 6 said a second reply reaches no callback); a functional-test case does not cost a
  machine start (F-066; section 7). Added to section 4: recorded checkpoints see only what
  crosses the recorded boundary, and a state change with no controller traffic (F-026) is
  outside them; after a single fault the run is recorded again, and the points first
  reached then are the candidates for a second fault. Added to section 7: a reference-model
  sequence test and a static search for siblings are competing techniques measured beside
  interruption, not later stages of it. Where the sections above still describe the older
  plan, this entry and `../PLAN.md` hold. **Version 3.2 of the review document**
  (`reviews/2026-12-06T1755Z-defect-discovery-architecture-v3.2-for-outside-review.md`) is the fullest statement:
  version 3.1 with these corrections, the plan as its section 10 and the fact register as
  its section 14.
- **2026-12-06, after the reviewers' cross-review of the version-2 reviews**
  (`reviews/2026-12-06T1710Z-defect-discovery-cross-review-of-v2-reviews-findings-and-checks.md`).
  Seven of seven: the architecture has passed; no further broad review before results.
  Settled or added, and binding on this page wherever it says otherwise:
  - contracts in **three layers** (shared definitions and mapping tables; an operation
    descriptor; procedure clauses only where those cannot decide), written where a general
    rule would be too permissive as well as where it would raise a false alarm;
  - checkpoints **recorded and then named exactly**; declared ones for error paths;
  - the **realised history** is classified, not the way it was produced;
  - a watchdog expiry is non-passing, and a *fail* only with a contractual deadline
    exceeded under a healthy observer;
  - the client library **serialises requests** on one handle: overlap is witnessed at the
    kernel;
  - the hand-written comparator gets the **same observation capability**;
  - three claims of a historical control kept apart: violation detected, symptom
    reproduced, **causal condition reached**;
  - a **blind** control is chosen by someone else; the fix of 2026-11-02 is an external
    calibration control only;
  - pilot order: the simplest command under silence first; `BT-21`, then `BT-8`; discovery
    and `BT-9` as the challenge; the set-model sequence experiment is scheduled regardless
    of the pilot's outcome; a fourth gate, sustainability, lies beyond the pilot;
  - newly **verified situations** are counted, branches only as support;
  - for a security-relevant finding the regression test is itself a reproducer and is not
    sent with the fix automatically;
  - every claim is checked against five kinds of evidence: normative, execution,
    observation, causal, value.
- **2026-12-06, version 3 of the review document**
  (`reviews/2026-12-06T1654Z-defect-discovery-architecture-v3-for-outside-review.md`) was
  written afresh from this page and the review records. Until this page is rewritten to
  match, **version 3 is the fullest and most orderly statement of the design**; where the
  two differ in arrangement, version 3 is the one to read, and this page's dated entries
  say what changed when.
- **2026-12-06, after reviewers 2, 6 and 7 on version 2**
  (`reviews/2026-12-06T1635Z-defect-discovery-architecture-v2-reviews-supplement-reviewers-2-6-7.md`):
  a row first, a contract by exception; recorded checkpoints; hand-written test when the
  data does not fit (section 3); where a perturbation acts, whole-history campaigns,
  non-blocking holds, portability along one boundary (section 4); facet and property list
  unified, three deadlines, replies on the wire, credits (section 5); "target exposed" in
  coverage (section 7); self-tests first, the hand-written rival and three numbers, an
  independent control, the audit in place of the story, a dated sequence experiment
  (section 8); emulator changes as a design question, reviewer cost from public data
  (section 9). Seven of seven reviewers: no further review round before the pilot's
  preparations produce numbers.
- **2026-12-06, after four reviews of the architecture document, version 2**
  (`reviews/2026-12-06T1623Z-defect-discovery-architecture-v2-reviews-findings-and-checks.md`):
  scenarios target, findings classify (section 2); normal and fault contract, open clauses,
  observation per assertion, the first real contract (section 3); a shared baseline for
  the three campaigns (section 4); recovery as dimensions (section 5); per-property
  results, timeout source, "settled" per contract (section 6); reuse table corrected
  (section 7); extend the existing tester first, a minimum result, three gates, mechanism
  fidelity (section 8); confirmation before root cause, and what a class teaches
  (section 9).
- **2026-12-06, after the reviewers' cross-review**
  (`reviews/2026-12-06T1553Z-defect-discovery-cross-review-findings-and-checks.md`): three
  models named (section 2); provenance of contract clauses and assume-and-guarantee
  (section 3); "one engine" restated as one representation with execution adapters
  (section 4); recovery graded, with blast radius (section 5); the sound server's existing
  tests described correctly, and the emulated host added (section 7); the held-back
  procedure, the replay wording, the cross-layer story beside the pilot and the priority
  rule (section 8); prevention outcomes and cost measurement (section 9).
