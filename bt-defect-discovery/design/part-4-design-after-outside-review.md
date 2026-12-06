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
7. Execution lanes, coverage, and what is reused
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

A defect, and every generated case, is described by independent facets. No facet is a
tree; a defect has one value, or several, in each.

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
- the known historical defects it must catch, and the seeded mutations that test it.

Where the documentation does not say what should happen, the finding is first a **contract
ambiguity**: the first observed behaviour is neither a bug nor the expected result.

**A scenario** is generated: contract, checkpoint, perturbation, configuration, seed. It is
stored fully materialised (the action list, not only the seed), so that it replays after
the generator changes.

**Inventories** (commands, events, options, quirks, error codes) are still extracted from
the sources by script and kept apart from the contracts, so that a new upstream value
appears as an unclassified row and cannot silently change an oracle.

## 4. One perturbation engine

Not five walkers. One engine with one trace format and one way of reducing a failing
scenario; the "walkers" of the earlier parts are policies over it:

| policy | perturbations |
|---|---|
| failure | answer with a chosen status; transport error; allocation failure at the nth call |
| timing | silence; answer just before the deadline; just after it; after cancellation |
| ending | close, peer loss, power-off, controller removal, owner death, rfkill, at a checkpoint |
| interleaving | a second operation or a spontaneous event at a checkpoint |
| duplication | a completion or event twice; out of order; for an unknown object |
| configuration | a quirk, a controller generation, a kernel line |

**Bounds are stated.** First every single perturbation at every checkpoint of a procedure;
then pairs around a shared resource; beyond that, random with a recorded seed.

**Three campaigns are kept apart, with different oracles:** valid but awkward behaviour
(the specification allows it); known deviations of real devices; hostile or impossible
behaviour (there the contract is only "no corruption, and recovery or a declared failure").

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
| **Recovery** | once the prerequisites are restored, the procedure-specific probe succeeds within a bound, and again after repeated failure |
| **Data plane** | where the contract promises a service, a known signal sent is a signal received |
| **Metamorphic relations** | add then remove equals nothing; power off and on equals a fresh start; an unrelated adapter changes nothing; a harmless delay changes no outcome. Each with its conditions of validity |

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

## 7. Lanes, coverage, reuse

**Lanes**, because no single build finds everything and detectors change timing:

| lane | finds | gives up |
|---|---|---|
| deterministic emulator on simulated time | protocol timing, status and payload contracts, cancellation, bounded sequences | real concurrency |
| several CPUs under the race detector and lock prover | data races, lock order | determinism |
| memory and lifetime (memory-error detector, leak detector, debug objects, uninitialised-memory detector where supported) | lifetime and leak classes | speed |
| cross-layer (daemon, sound server, session policy, scripted peer, client workload) | policy conflicts, data plane, user stories | isolation of the cause |
| transport and hardware | the real driver, real suspend, firmware | repeatability |
| compatibility | selected kernel lines and daemon versions, by commit, parent against fix | breadth per run |

**Coverage** is a progression per cell, never one percentage:
`discovered, applicable, generated, reached, injected, asserted, passed or failed`, plus
excluded (with reason) and not yet modelled. It is reported per view: contract, transition,
interruption, ownership, configuration, and sensitivity (seeded mutations and historical
defects caught).

**Reuse before building.** Each to be tried on one concrete need first; none was run by us.

| need | candidate that exists | known limit |
|---|---|---|
| scripted, misbehaving peer | Bumble (a Python host and virtual controller) | profile behaviour needed must be checked per profile |
| second controller model | RootCanal; Zephyr's controller with a simulated radio | host-visible behaviour only; LE-centred |
| real USB driver without hardware | Raw Gadget with the dummy host controller | **no isochronous transfers** (confirmed), so not the voice path |
| allocation failure, systematically | the kernel's per-task `fail-nth` | misses work done in another task |
| timer or work inside freed memory | the kernel's debug-objects options | build cost |
| in-kernel trace monitors | the Runtime Verification subsystem | no Bluetooth monitors exist |
| sibling search | Coccinelle (shapes), Smatch (value flow), Sparse (types) | long data flow exceeds the first; all need review of hits |
| sequence generation and reduction | a property-testing library with state machines | needs a good reset to reduce reliably |
| configuration sampling | constrained covering arrays (NIST's tooling) | constraints must exclude impossible quirk sets |
| state- and configuration-guided fuzzing | the existing kernel fuzzer; FuzzBT | crash oracles only |
| specification-derived cases | the qualification test lists and their automation | conformance, not recovery; tooling not Linux-native |
| streaming tests with a sound server | PipeWire's own tests on the BlueZ test environment | plain streaming, no generated faults |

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

*Scope:* the existing kernel tester and emulated controller only. Two or three management
procedures with different completion forms (candidates: Set Device Class, Start and Stop
Discovery, power-off with a command pending), plus one held back and used only at the end.

*Perturbations:* success; a refusal; silence; an answer just before the deadline; just
after it; cancellation or power-off while pending.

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
- thirty replays of each failure give the same diagnosis;
- the hours spent on the engine and on each true and false finding are recorded.

*Decision rule:* if the known defects are caught and the held-back procedure needs no new
code, the engine is extended to all procedures. If every procedure needs its own
synchronisation, or most injections never reach their point, the abstraction is narrowed
first. A new defect is a bonus, not the criterion; one new crash with no replay is not a
success.

**After the pilot,** in this order unless the pilot says otherwise: the engine across the
management and connection procedures; random sequences against a small model, with
reduction; one whole-stack audio story with a signal check; one minimal USB slice (a
supported descriptor set, one pending transfer, one interruption, one recovery) before any
budget for transport emulation; the whole-stack coverage report when it arrives with tests
that fill its rows.

## 9. What is done with findings

- Candidates go to the register (`../REGISTER.md`) and are grouped by root cause before a
  person looks; a hundred failing cases from one cause are one entry.
- Outward: one root cause, one small reviewable series, with the test or detector that
  finds it. The class is context in the cover letter, never a pile of unreviewed matches.
- Small batches; the next after the previous is applied.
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
