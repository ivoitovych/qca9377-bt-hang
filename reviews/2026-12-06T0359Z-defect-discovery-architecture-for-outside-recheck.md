# The defect-discovery suite for the Linux Bluetooth stack: architecture after your reviews, for a recheck (2026-12-06)

**To the reviewer.** On 5 December you received a vision document, "Finding whole classes
of defects in the Linux Bluetooth stack", and six of you answered (referred to below as
reviewers 1, 2, 3, 6, 8 and 9). This document is the architecture that results. It is
self-contained: you need neither the vision nor any repository to read it.

We ask three things:
1. **Did we take your points correctly?** Section 2 lists each point, who made it, and what
   we did with it, including the ones we did not take and why.
2. **Does the architecture conflict with itself or with something you know?** Sections 4
   to 9.
3. **Is the pilot a fair test of the idea?** Section 10.

The specific questions are in section 13. Nothing described here has been built or run.
Labels such as `BT-9` are the project's own names for defects it found; each is explained
where it is used.

## Contents

1. What changed since the vision, in one page
2. Your points and what we did with them
3. What is claimed and what is not
4. The fault model
5. The architecture: components and what each reuses
6. The data: contract, scenario, trace, verdict, coverage cell (with a worked example)
7. The perturbation engine: checkpoints, perturbations, bounds, campaigns
8. Oracles
9. Execution lanes
10. The pilot, and the rule that decides what follows
11. What is deliberately left out for now
12. Where you disagreed with each other, and risks we accept
13. Questions for the recheck

## 1. What changed since the vision, in one page

| the vision said | this architecture says |
|---|---|
| a classification **tree** by "which assumption failed" | a **fault model in six independent facets**; the tree's leaves survive only as labels |
| "find **every member** of each class" | **exhaustive only within a declared bound** (for example every single perturbation at every checkpoint of one named procedure); no general promise |
| five separate "walkers" | **one perturbation engine**; the walkers are policies over it |
| seven common invariants | **twelve properties**, among them liveness, conservation and correlation; plain equality between layers is gone |
| pass or fail | **seven verdicts**, and a pass counts only with four witnesses |
| build order starting with a whole-stack coverage report and ending with random sequences | **cheap finders first** (instrumentation sweep, variant analysis), then **a one-week pilot** that decides whether the engine is built at all |
| a new USB device emulator, a new scripted peer, new allocation-failure machinery | **existing tools tried first**, each on one concrete need |
| static typing "finds `BT-21` and `BT-30`" | **wrong for `BT-21`**: a timeout mapped to "authentication failed" is a valid value of the right type. Typing is kept for the `BT-30` kind only; mappings need a contract |
| "no sound server in any test" | **wrong as written**: the sound server's own tree runs streaming tests on the Bluetooth daemon's test environment. The gap is generated faults and stronger oracles there |
| "about seventy-five fixes a month" as a base rate | **patch throughput only**; history gives the distribution of defects found and fixed, not of defects present |
| the suite as a finder of defects | two goals rank above the count: **prevention** (a change that deletes a class) and **not costing reviewers more time than is given back** |

## 2. Your points and what we did with them

"Taken" means it is in this architecture; the section is given. "In part" and "not taken"
carry the reason. Where a point was a factual correction, we checked it in the sources.

### 2.1 Points made by most of you

| # | point | made by | status | where |
|---|---|---|---|---|
| 1 | The tree mixes mechanism, trigger, place, consequence and origin; use independent facets (Orthogonal Defect Classification as precedent, CWE as cross-reference) | all six | taken | 4 |
| 2 | Security and scale are properties or campaigns, not branches | all six | taken | 4, 7.4 |
| 3 | The seven invariants are unsound as written; add liveness and conservation; replace "all layers equal" by a stated relation | all six | taken | 8 |
| 4 | Type separation cannot find a wrong but well-typed mapping | 2, 3, 8, 9 | taken; checked in the kernel source | 1, 8 |
| 5 | Reuse what exists: scriptable peer, second controller model, kernel USB gadget emulation, per-task allocation failure, the kernel's static tools | all six | taken, each as a trial first | 5.3 |
| 6 | A 2026 state-guided fuzzer already covers crash finding in this host stack; do not rebuild it | 1, 2, 3, 6, 8 | taken | 3, 5.3 |
| 7 | Variant analysis of the known defects first | all six | taken | 10.1 |
| 8 | Reorder: coverage report not first, sequence generation not last, one thin vertical slice | 2, 3, 6, 8, 9 | taken | 10 |
| 9 | Rediscovering known defects is a floor; add fixed-tree controls, held-out cases, seeded mutations, false-positive rate | 2, 3, 6, 8, 9 | taken | 10.3 |
| 10 | Fix history is observed-and-fixed, not prevalence; one record per root cause, read by a person | all six | taken | 10.1 |
| 11 | A pass must be witnessed; more verdicts than two | 2, 3, 9 | taken | 6.4 |
| 12 | Simulated time is not schedule control; data races need a separate multi-CPU lane | 2, 3, 6, 8, 9 | taken | 9 |
| 13 | Report by root cause in small pieces, with the detector or test | all six | taken | 5.2 (register), 11 |
| 14 | The dummy USB host controller has no isochronous transfers, so the voice path cannot be reached that way | 3, 6, 8, 9 | taken; checked in the kernel source | 5.3, 11 |

### 2.2 Points made by one or two of you

| # | point | made by | status | where, or why not |
|---|---|---|---|---|
| 15 | One engine, one trace format, one reducer | 3, 6 | taken | 5, 7 |
| 16 | Prevention first: ask whether an API or type change deletes the class | 6 | taken as a rule of triage | 3 |
| 17 | Review time is the constraint; small batches; test other people's patches | 6 | taken as a goal; the second half is for after the pilot | 3, 11 |
| 18 | Metamorphic relations where no expected value exists | 2, 3, 6, 8, 9 | taken | 8 |
| 19 | Field replay: a capture of a real failure becomes an emulator script | 2, 6 | taken, after the pilot | 11 |
| 20 | Data plane: a known signal sent must arrive | 2, 8, 9 | taken as a property; first use after the pilot | 8, 11 |
| 21 | Correlation and generations: an old completion must not touch a new incarnation | 2, 9 | taken | 4, 8 |
| 22 | Debug-objects options turn a timer-against-free race into a deterministic report | 6 | taken | 9, 10.1 |
| 23 | A git query for backports whose follow-up fix is missing | 6 | taken | 10.1 |
| 24 | Runtime-verification monitors in the kernel | 3, 6, 9 | in part | offline trace monitors first; in-kernel monitors only if an oracle proves stable |
| 25 | Small formal models (connection reuse, cancellation against completion) | 2, 6, 8, 9 | in part | one model, after the pilot, for the procedure the pilot finds hardest |
| 26 | Learn state machines from the implementation instead of writing them | 6 | in part | as a cross-check only: a learned model contains the bugs |
| 27 | An acceptance matrix on paper before anything is built | 6 | taken | 10.1; a first draft is in 10.4 |
| 28 | Executable behavioural contracts as the central abstraction | 2, 8 | taken, narrowed | 6.1: per procedure, at the boundary only, few |
| 29 | Do not build a second Bluetooth implementation | 3, 8, 9 | taken | 6.1, 8 |
| 30 | Three campaigns with different oracles: valid-but-awkward, known deviations, hostile | 9 | taken | 7.4 |
| 31 | A per-command applicability table instead of "every command times every code" | 3, 8, 9 | taken | 7.2 |
| 32 | Store the materialised action list, not only the seed | 2 | taken | 6.2 |
| 33 | Separate research framework from small native upstream tests | 2, 9 | taken | 5.1 |
| 34 | Cross-fidelity runs: the same scenario on emulated HCI, emulated USB, hardware | 2 | taken in the data model, not built | 6.2, 11 |
| 35 | An eight-axis defect model; a dozen-file evidence bundle per finding | 2, 8 | **not taken** | too much for a small project to keep filled; six facets, and a bundle of what a replay needs |
| 36 | Capture-recapture to estimate how many defects remain | 6 | **not taken yet** | interesting; needs an independent finder to compare with |
| 37 | Mutation of the peer (swallow the event a test depends on) to find tests that cannot fail | 6 | taken | 10.3 |
| 38 | Constrained covering arrays for quirk combinations | 2, 3, 8, 9 | taken, after the pilot | 11 |
| 39 | Suspend is not an ending; allocation failure and edge values are triggers | 9, 6 | taken | 4 |
| 40 | Negative claims must be scoped to the trees inspected | 9 | taken | 3 |

If a point of yours is missing from these tables, we missed it; please say so.

## 3. What is claimed and what is not

**Claimed.** For declared procedures, configurations, perturbations and bounds, the suite
generates adverse histories, checks stated contracts on them, and produces replayable
evidence of what was covered and of each violation.

**Not claimed.** That every member of a class is found; that the stack is covered; that a
clean run shows absence of defects.

**Its own ground.** Behaviour that is wrong without a crash (wrong status, lost error,
stale state, no progress); failure from the layer below; endings and recovery; stories
across layers. Crash finding from malformed input is the existing fuzzers' ground.

**Two rules of conduct.** For each class, ask first whether a change of interface or type
would make it impossible. And measure what the suite costs reviewers: confirmed findings,
false alarms, hours of triage per finding.

**Scope of our statements about what exists.** We inspected the Bluetooth daemon's tree and
the kernel's Bluetooth tree of late November 2026, and the sound server's tree for one
question. Statements of absence hold for those trees only.

## 4. The fault model

Every defect, and every generated case, has a value (or several) in each of six
independent facets. No facet is a hierarchy.

| facet | values | it decides |
|---|---|---|
| **contract broken** | lifetime; ownership; correlation; balance; progress; failure reporting; agreement between layers; input handling; authorisation | the oracle |
| **trigger** | second request; message lost, late, duplicated, reordered, spurious; error from below; ending (close, peer loss, power-off, removal, owner death, rfkill); suspend and resume; restart of one party; resource exhaustion; edge value; malformed input; configuration; version change | the generator policy |
| **boundary and object** | air to controller; controller to transport; transport to kernel core; core to sockets and management interface; daemon to D-Bus clients; daemon to sound server; disk to daemon. Objects: request, connection, channel, advertising set, transport, USB transfer, bond | the harness, and the owner of a fix |
| **context** | controller capabilities and quirks; transport; kernel configuration; profile; number of clients, devices, adapters; versions | applicability |
| **reach** | ordinary use; local unprivileged client; paired peer; unpaired peer in range; the controller or a USB device; privileged synthetic controller only | priority and reporting route |
| **origin** | original; regression; backport without its dependency; fix-induced | the process remedy |

Consequence (wrong result, service lost, memory corrupted, leak, disclosure, silence) is a
plain field beside them.

**Three of our defects, classified, to show the model at work:**

| defect | contract broken | trigger | boundary, object | reach | origin |
|---|---|---|---|---|---|
| `CO-02`: a new voice-link connect was handed a link object being torn down | lifetime; ownership; correlation | second request during an ending | core; connection (child of a data link) | ordinary use | original |
| `BT-21`: a command timeout reported to userspace as "authentication failed" | failure reporting (wrong mapping) | silence from below | core to management; request | ordinary use, given a slow controller | original |
| `BT-9`: an "inquiry complete" event between the scan-stop command and its answer left discovery marked running for ever | progress; agreement between layers | spurious event at a checkpoint | controller to core; discovery state | ordinary use | original |

**Classes added from your reviews** (each a contract-and-trigger pair to probe on purpose):
stale completion against a new incarnation; partial commit and rollback; progress and
fairness; balance; parent-and-child objects; restart and resynchronisation; controller
messages out of state; duplication and omission; uninitialised bytes to userspace or to the
air; cross-object and multi-client interference; persistence; negotiation and fallback;
data plane; and "human recovery" (any scenario whose only exit is removing the device and
pairing again).

## 5. The architecture

### 5.1 Components

```
        hand-written, reviewed                     extracted by script
      +------------------------+               +------------------------+
      |  B. PROCEDURE          |               |  A. INVENTORIES        |
      |     CONTRACTS          |               |  commands, events,     |
      |  (few, at boundaries)  |               |  options, codes, quirks|
      +-----------+------------+               +-----------+------------+
                  |                                        |
                  +-------------------+--------------------+
                                      v
                        +---------------------------+
                        |  C. SCENARIO GENERATOR    |   policy x checkpoint x
                        |  (policies, bounds, seed) |   perturbation x context
                        +-------------+-------------+
                                      v   scenario files (materialised)
        +-----------------------------+------------------------------+
        |                    D. RUNNER                               |
        |  backends:  D1 kernel tester + emulated controller  (pilot)|
        |             D2 several machines: kernel, daemon, peer      |
        |             D3 real USB driver on an emulated USB device   |
        |             D4 hardware                                    |
        |  E. emulator extensions: scripted answers, held events     |
        +-----------------------------+------------------------------+
                                      v   one normalised event trace + witnesses
                        +---------------------------+
                        |  F. TRACE   ->  G. ORACLES|   properties of section 8,
                        |                           |   detectors as instruments
                        +-------------+-------------+
                                      v   verdict (one of seven)
              +-----------------------+-----------------------+
              v                       v                       v
   +-------------------+   +---------------------+   +--------------------+
   | H. REPLAY, REDUCE |   | I. COVERAGE CELLS   |   | J. REGISTER        |
   | a failing case to |   | per contract, per   |   | candidate ->       |
   | a short one       |   | perturbation, state |   | confirmed -> ...   |
   +---------+---------+   +---------------------+   +---------+----------+
             v                                                 v
   native regression test in the upstream project's own form, with the fix

   K. STATIC SIDE (independent of all the above): sibling search by semantic
      patches and value-flow rules; a type-domain checker experiment.
```

### 5.2 What each component is

| | component | what it does | form |
|---|---|---|---|
| A | inventories | tables extracted from sources by script; a new upstream value appears as an unclassified row and cannot change an oracle | script and generated tables; exists for a first set of counts |
| B | contracts | per procedure, what a client or peer may observe: checkpoints, permitted outcomes per perturbation, deadlines, recovery probe | declarative files, reviewed by a person |
| C | generator | turns contract and policy into scenarios within a stated bound; first all single perturbations, then pairs around a shared resource, then random with a seed | a small program outside any upstream tree |
| D | runner | executes a scenario on a backend and records witnesses | D1 first; see 5.4 |
| E | emulator extensions | lets a scenario say: answer this command with this status; do not answer; answer at simulated time T; send this event now; send it twice | small additions to the existing emulated controller, to be proposed upstream on their own merit |
| F | trace | one record format for events from every source, with request and object identity where it can be observed, and an explicit mark where it is inferred | a line-per-event file |
| G | oracles | small separate monitors, one per property; each with a measured false-alarm rate before it is trusted | programs over the trace |
| H | replay and reduction | reruns the materialised scenario; shortens it while the same property still fails | reuse of an existing property-testing library where possible |
| I | coverage | cells with a progression of states, never one percentage | generated report |
| J | register | candidate findings grouped by root cause before a person looks; promotion into the main project only by decision | a table with fixed fields and states |
| K | static side | finds siblings of known defects without running anything | rules for existing kernel tools |

**Two products, kept apart** (reviewers 2 and 9): the discovery framework lives outside any
upstream tree and may be heavy; what goes upstream is small: a fix, a native regression
test in that project's own tester format, and where it is useful to them an emulator
feature or a static rule.

### 5.3 What is reused, and its known limit

Each is to be tried on one concrete need before the design depends on it. We have run
none of them.

| need | existing thing | known limit |
|---|---|---|
| execution substrate for D1 | the Bluetooth daemon's kernel testers and emulated controller, with hooks before and after each command and event, and simulated time under a user-mode kernel | hooks see protocol boundaries only |
| D2 | the daemon's functional test environment (several virtual machines, real kernel and daemon); the sound server's streaming tests on the same environment | plain streaming, no generated faults; simulated time is slower with several machines |
| scripted misbehaving peer | a Python Bluetooth host and virtual controller published by a large vendor | each profile behaviour must be checked before use |
| second controller model | another vendor's virtual controller; an embedded system's controller on a simulated radio | host-visible behaviour only; LE-centred |
| D3 | the kernel's raw USB gadget interface with its dummy host controller | no isochronous transfers, so not the voice path |
| allocation failure | the kernel's per-task "fail the nth allocation" control | misses allocations made in another task |
| timer or queued work inside freed memory | the kernel's debug-objects options | build cost |
| crash finding from malformed input | the kernel fuzzer; a 2026 state-guided Bluetooth fuzzer | crash oracles only |
| sibling search | the kernel's semantic-patch tool, its value-flow checker, its annotation checker | long data flow; every hit needs review |
| sequence generation and reduction | a property-testing library with rule-based state machines | reduction needs a reliable reset |
| quirk combinations | constrained covering-array tooling | impossible combinations must be excluded by constraints |
| specification-derived cases | the qualification test lists and their automation | conformance, not recovery |

### 5.4 Where the runner lives: the one structural choice we want checked

**Chosen for the pilot:** backend D1 is a new tester program in the style of the daemon's
existing kernel testers, in C, in a private copy of that tree. Reason: the emulated
controller and the tester library are C and in-process, the hooks are C callbacks, and a
finding then already has the shape of a native regression test. The scenario is data: a
table generated from the contract, so that a new procedure adds rows, not control code.

**Alternative we did not choose:** drive everything from Python through the
several-machines environment. It reaches the daemon and the sound server at once, but each
case costs a machine start, simulated time is slower there, and the hooks are a process
away.

**Consequence we accept:** two backends in two languages by the time D2 exists, sharing
only the scenario, trace and verdict formats.

## 6. The data

### 6.1 A procedure contract (worked example, illustrative)

Stop Discovery on a dual-mode controller, written as a contract. The commands and events
are as we understand the kernel's behaviour; the exact sequence will be confirmed against
the source when the contract is written for real.

```
contract: mgmt.stop-discovery
source:   management interface documentation, "Stop Discovery"; kernel revisions X..Y
needs:    adapter powered; discovery of type T running, started by this client
actors:   client (owner of the request); controller; no peer

checkpoints (each witnessed in the trace):
  c1  request accepted by the kernel
  c2  controller received "inquiry cancel" and/or "LE scan disable"
  c3  controller answered the last of them
  c4  client received the command reply
  c5  client received "Discovering: off"

terminal outcomes permitted:
  success        reply Success  AND eventually Discovering: off
  refused        reply with a status from {Rejected, Busy, Not Powered, ...}
                 AND discovery state unchanged
  failed-below   reply Failed or the mapped status of the controller's refusal
                 AND within B: Discovering: off OR discovery still running and
                 stoppable by a second Stop Discovery

perturbations that apply, and what is permitted after each:
  controller refuses at c2 (each status the command may carry)  -> failed-below
  controller silent at c2                                       -> failed-below within the
                                                                   command timeout; never success
  answer just before / just after the timeout                   -> success / failed-below;
                                                                   the late answer changes nothing
  spontaneous "inquiry complete" at c2..c3                      -> success      (the BT-9 case)
  power-off at c1..c3                                           -> one reply, a permitted
                                                                   status, Discovering: off
  second Stop Discovery at c1..c3                               -> one of the two succeeds,
                                                                   the other gets a defined refusal
  owner closes its socket at c1..c3                             -> discovery stops; nothing
                                                                   remains owned by the client

properties: terminal outcome; truthful success (the emulated controller is not scanning);
            liveness within B = command timeout + 1 s of simulated time; conservation
            (no pending request, no command credit lost); recovery probe.
recovery probe: Start Discovery then Stop Discovery succeed.
reset:    power cycle of the emulated adapter; new tester instance.
must catch: BT-9 on a tree before its fix.
seeded mutations that must be caught: reply sent twice; reply never sent;
            "Discovering: off" omitted; success returned while the controller still scans.
```

Where the documentation does not say what should happen (for example which status a
second Stop Discovery gets), the cell is recorded as a **contract ambiguity**. The first
observed behaviour is neither a bug nor the expected result until someone decides.

### 6.2 A scenario

Generated; stored fully materialised so that it replays after the generator changes.

```
scenario:  mgmt.stop-discovery / inquiry-complete at c2 / controller generation G / seed S
backend:   D1                      (the same scenario may name D2, D3, D4)
actions:   1 power on; 2 start discovery (type T); 3 wait c1 of start;
           4 stop discovery; 5 hold at c2; 6 inject event "inquiry complete";
           7 release; 8 wait terminal or B; 9 recovery probe
expect:    outcome in {success}; properties as in the contract
```

### 6.3 A trace record

```
time (simulated, and wall)   source (client | kernel log | emulator | detector | daemon)
kind (request, reply, event, command, answer, injected, checkpoint, detector report)
request id, object id, incarnation     each marked observed or inferred
payload summary; revision of the thing that produced it
```

### 6.4 A verdict

| verdict | meaning |
|---|---|
| pass | the four witnesses are present and every applicable property held |
| fail | a stated property was violated; a replayable trace is attached |
| inconclusive | observed, but the contract does not decide (an ambiguity) |
| unsupported | the target lacks the feature |
| invalid scenario | the generator produced something the model excludes |
| not reached | the checkpoint or the injection never happened |
| harness error | runner, emulator or instrumentation failed |

**The four witnesses:** the precondition was reached; the perturbation was injected; the
target met it (for example the held answer was really outstanding when the event went in);
the assertion was evaluated. Only *pass* is green; *not reached* never counts as covered.

### 6.5 A coverage cell

One cell is contract x checkpoint x perturbation x context. Its state is one of:
`discovered, applicable, generated, reached, injected, asserted, passed | failed`,
or `excluded` (with the reason) or `not yet modelled`. Reports are per view (contract,
interruption, configuration, sensitivity to seeded mutations and to historical defects),
never one number.

## 7. The perturbation engine

**7.1 Checkpoints** are places a test can observe and hold: a command arriving at the
emulated controller, an answer or event leaving it, a management request or reply, later a
D-Bus call or reply. They are *not* every step of the implementation: the interval between
a lookup and taking a reference, or a work item against a timer, is invisible here and
belongs to the multi-CPU lane (section 9).

**7.2 Perturbations**, as one fixed set:

| policy | perturbations |
|---|---|
| failure | answer with a chosen status; transport error; allocation failure at the nth call |
| timing | silence; answer just before the deadline; just after it; after cancellation |
| ending | close; peer loss; power-off; controller removal; owner death; rfkill |
| interleaving | a second operation, or a spontaneous event, at a checkpoint |
| duplication | a completion or event twice; out of order; for an unknown object |
| configuration | a quirk; a controller generation; a kernel line |

Which apply to a command comes from a **per-command applicability table**: its completion
form (status first and an event later, or one completion), the statuses it may carry, what
success and failure payloads hold, where its timeout comes from, its effect on command
credits.

**7.3 Bounds, stated with every result.** Level 1: every single applicable perturbation at
every checkpoint of a procedure. Level 2: pairs of perturbations around a shared resource
(the same connection, the same adapter's command queue). Beyond: random, with the seed and
the materialised actions kept.

**7.4 Three campaigns, never mixed, with different oracles:**

| campaign | the environment behaves | the oracle may demand |
|---|---|---|
| valid but awkward | as the specification allows: slow, refusing, reordered where order is free | the contract's specific outcomes |
| known deviations | as real devices we have seen do | the contract's outcomes, or a recorded tolerated deviation |
| hostile or impossible | against the specification | only: no corruption, and recovery or a declared failure |

Security and scale are campaigns over the same engine (an attacker model chooses the
perturbations; a long run repeats them), not parts of the fault model.

## 8. Oracles

These twelve replace the vision's seven invariants. The last column says how the pilot
would implement each, or that it would not.

| property | statement | in the pilot |
|---|---|---|
| safety reports | no unexplained detector report; the enabled detectors are recorded; expected failures are named narrowly | memory-error detector, leak detector, lock prover, kernel warnings |
| terminal outcome | every accepted request reaches at most one terminal outcome, and it is one the contract permits; delivery is owed only while the caller exists | count and match replies per request on the management socket |
| truthful success | each success indication's own postcondition holds; acceptance and completion are different promises | compare with the emulated controller's actual state |
| liveness | every accepted finite procedure resolves within its declared budget of simulated time; a wall-clock watchdog stands behind it, since a deadlocked simulation stops its own clock | deadline per contract; watchdog in the runner |
| correlation | a completion affects only the request, owner and incarnation it belongs to | two clients; a late answer after a new request, where the protocol makes it interpretable |
| conservation | credits, references, pending counts and queued work return to the contract's baseline after the allowed clean-up delay | pending-request and command-credit counts before and after; leak detector |
| rollback | after a partial failure the state is rolled back, committed, or a declared degraded state | for the two-step procedures among those chosen |
| consistency relation | the layers' states satisfy a stated relation within a bound; never plain equality | kernel against emulated controller only |
| containment | a failed client, device or adapter does not break an independent one, where independence is promised | not in the pilot |
| recovery | once prerequisites are restored, the procedure's probe succeeds within a bound, and again after repeated failure | probe after every case; three repeats |
| data plane | where a service is promised, a known signal sent is a signal received | not in the pilot |
| metamorphic relations | add then remove equals nothing; power off and on equals a fresh start; a harmless delay changes no outcome; each with its conditions of validity | "a delay within the deadline changes no outcome" |

Detectors are instruments that give evidence for some properties; they do not define
correct. An oracle is added per procedure and its false-alarm rate is measured before its
failures are believed. "Quiet", for the consistency relation, means: no outstanding
request, no one-shot timer pending, simulated time advanced past the longest one-shot
timeout of the contract.

## 9. Execution lanes

No single build finds everything, and detectors change timing. The lanes make separate
claims.

| lane | finds | gives up | when |
|---|---|---|---|
| deterministic: emulated controller, simulated time | protocol timing, status and payload contracts, cancellation, bounded sequences | real concurrency | the pilot |
| several CPUs under the race detector and lock prover | data races, lock order, waits under locks | determinism | after the pilot, on the same scenarios |
| memory and lifetime: memory-error and leak detectors, debug objects, uninitialised-memory detector where supported | lifetime and leak classes, timers and work inside freed memory | speed | the sweep before the pilot, then with each lane |
| cross-layer: daemon, sound server, session policy, scripted peer, client workload | policy conflicts, data plane, user stories | isolation of the cause | one story after the pilot |
| transport and hardware | the real driver, real suspend and resume, firmware | repeatability | one minimal slice, later |
| compatibility: chosen kernel lines and daemon versions, compared by commit, parent against fix | missing dependencies of backports | breadth per run | with the pilot's controls |

## 10. The pilot, and the rule that decides what follows

### 10.1 Before the pilot (days, nothing built)

1. **Acceptance matrix on paper** (a first draft is in 10.4): each known defect against
   the policy and property that should catch it, and whether emulation can reach it.
2. **Instrumentation sweep** of the tests that already exist: leak detector, debug
   objects, uninitialised-memory and undefined-behaviour checkers, nth-allocation failure,
   sanitizers on the daemon and on the testers themselves.
3. **Variant analysis** of the known defects, and one value-flow query: a possibly negative
   value stored into a one-byte status.
4. **Two tables from the fix history, read by a person:** the age of the commit each fix
   repairs (if most are recent, testing patches before merge beats searching old code);
   and who found each class (fuzzer, sanitizer, static tool, user).
5. **One git query:** per maintained kernel line, commits present whose mainline follow-up
   fix is absent.

### 10.2 The pilot (one week)

**Question.** Can one small generic perturbation mechanism with a handful of contracts
catch known defects without code written for each, pass their fixed trees, and reach
anything new, at an acceptable cost in triage?

**Scope.** Backend D1 only. Two or three management procedures with different completion
forms (candidates: Set Device Class; Start and Stop Discovery; power-off with a command
pending), and one more held back and used only on the last day.

**Perturbations.** Success; a refusal with a status the command may carry; silence; an
answer just before the deadline; just after it; power-off or cancellation while pending.

**Checked.** Terminal outcome and payload; which client receives it; conservation;
liveness; truthful success against the emulated controller; the recovery probe; the
detectors.

**Controls.**
- a known broken revision and its fixed revision under one build, for three defects:
  `BT-8` (commands pending at power-off answered "success" with an empty payload),
  `BT-21` (timeout reported as "authentication failed"), then `BT-9` as the harder one;
- a healthy case and a permitted awkward ordering, which must pass;
- seeded mutations in the kernel (a wrong status mapping, a dropped completion, a doubled
  completion) and in the emulated controller (swallow the event a case depends on), which
  must fail.

### 10.3 Fixed in advance

- Every counted case has its four witnesses.
- Each chosen known defect fails on its broken revision, for the intended reason, and
  passes on its fixed one.
- The held-back procedure runs on the unchanged engine with new data only.
- Thirty replays of each failure give the same diagnosis.
- Recorded: hours on the engine; hours per true finding and per false alarm; cases
  generated, reached, injected, asserted.

**The decision rule.**
- *Extend the engine to all procedures* if the known defects are caught and the held-back
  procedure needed no new control code.
- *Narrow the abstraction first* if each procedure needed its own synchronisation, or most
  injections never reached their point.
- *Stop building the engine* and put the effort into the sweep, the static side and
  hand-written tests if the cheap finders of 10.1 already catch what the pilot catches.
- A new defect is a bonus, not the criterion. A new crash that cannot be replayed is not a
  success.

### 10.4 Acceptance matrix, first draft

Drawn from the project's own one-line descriptions, which are still being checked against
its issue register; a row may move.

| defect (one line) | policy | property | reachable by D1? |
|---|---|---|---|
| `BT-8`: commands pending at power-off answered "success", empty payload | ending at a checkpoint | truthful success; terminal outcome (payload) | yes; pilot control |
| `BT-21`: timeout reported as "authentication failed" | timing: silence | failure reporting (mapping contract) | yes; pilot control |
| `BT-9`: spontaneous "inquiry complete" during scan stop; discovery never ends | interleaving: spontaneous event | liveness; consistency with the controller | yes; pilot control |
| `BT-30`: negative error number passed where a status byte is expected | failure: refusal | failure reporting; also the static type check | probably |
| `CO-26`: a failed "add" in the mesh path reported to nobody | failure: allocation, refusal | terminal outcome | probably |
| `CO-38`: a lone advertising instance 2 missing from a listing | random sequence against a set model | metamorphic (listing equals the model) | yes, with the sequence generator |
| `CO-02`: new voice-link connect handed a dying link | interleaving: second request during an ending | lifetime; correlation; recovery | yes, with a voice-link contract; not in the pilot |
| mesh send path: use after free, wrong request completed, leak at removal | interleaving and ending, several CPUs | safety reports; correlation; conservation | partly; needs the multi-CPU lane |
| daemon: reconfigure while a stream close is pending writes freed memory | interleaving at a D-Bus checkpoint | safety reports (daemon sanitizer) | no; needs D2 |
| daemon: release during a pending acquire aborts the audio profile for good | interleaving | recovery; liveness | no; needs D2 |
| USB driver: deferred transfers leaked or parked when resume fails | ending and failure at the transport | conservation; recovery | no; needs D3 |
| USB driver: wrong alternate setting with two voice links | sequence | consistency with the device | no; needs isochronous transfers, so hardware |
| controller stops answering during wideband voice | none | none | no; firmware, hardware lane only |
| headset treated as LE-only; pairing over the wrong bearer; "connected", no audio | known-deviation peer | data plane; human recovery | no; needs D2 and a scripted peer |
| three regressions present only in stable kernel lines | none new | any, per line | yes, by the compatibility lane |

Of about forty defects, this first pass puts roughly a third within reach of D1, a third
behind D2 (daemon and sound server), and the rest behind the transport lane or hardware.
That proportion is itself a finding we would like checked: the pilot tests the part of the
design furthest from where the original pain was.

## 11. What is deliberately left out for now

- **No USB emulation** until one minimal slice has shown the real driver bound to an
  emulated device (one supported descriptor set, one pending transfer, one interruption,
  one recovery). The voice path is outside it in any case.
- **No whole-stack coverage report** until it can arrive with tests that fill its rows; a
  small coverage record per contract from the start.
- **No broad type-annotation patch.** A checker experiment on a few interfaces and the
  value-flow query first; a proposal only if they find real members of the class.
- **No formal model yet.** One, after the pilot, for the procedure that proved hardest.
- **No second controller or peer implementation** until a scenario needs it.
- **Field replay, data-plane checks, quirk covering arrays, testing other people's
  patches:** accepted, scheduled after the pilot's decision.
- **Reporting:** candidates are grouped by root cause; outward, one root cause is one small
  series with its test; small batches, the next after the previous is applied; each
  upstream's procedure for security reports is re-read before such a report; reach is
  assessed before severity is claimed.

## 12. Where you disagreed with each other, and risks we accept

| question | positions | what we did |
|---|---|---|
| coverage report first? | reviewer 1: yes; reviewers 2, 6, 8, 9: no, it finds nothing by itself | per-contract cells from the start; the whole-stack report later |
| how much to model? | 2 and 8: contracts as the centre; 3 and 9: beware a second implementation; 6: learn the state machines | few contracts, at boundaries; learned or mined state only as a cross-check |
| are the walkers the core? | 6: yes, they exist nowhere; 1: a narrower investment may capture most of the value | the pilot's decision rule includes "stop building the engine" |
| type separation | 6: the strongest item, it deletes a class; 2, 8, 9: experiment first | experiment first |
| simulated time for everything? | 6: one user-mode kernel with daemon, sound server and peer inside; 8: several machines on simulated time are slower | D1 on simulated time; D2's clock left open (question 6 below) |

**Risks we accept knowingly.**
- The pilot covers the third of the known defects nearest the kernel's management
  interface, not the audio failures that started the work.
- Contracts are written by people who know the known defects; held-back cases and seeded
  mutations reduce that bias and do not remove it.
- Two runner backends in two languages.
- A private copy of an upstream tree drifts; generated cases must regenerate from data on
  each upstream release.

## 13. Questions for the recheck

**On whether we took your review correctly.**
1. Is any point of yours missing from section 2, or recorded with a meaning you did not
   intend?
2. For the points marked "in part" or "not taken" (24, 25, 26, 35, 36): is the reason
   sound, or did we drop something that the rest depends on?

**On the architecture.**
3. Does anything in sections 4 to 9 contradict something else in them?
4. Section 5.4: is a C tester beside the existing ones the right home for the first
   backend, or would you start from the several-machines environment despite its cost?
5. Section 6.1: is this the right grain for a contract? What would you add or remove so
   that it stays a boundary contract and does not grow into a second implementation?
6. The clock for the cross-layer backend: one user-mode kernel holding everything on
   simulated time, or several machines on real time? What have you seen work?
7. Section 6.4: are four witnesses and seven verdicts the right set? Is any verdict going
   to be abused as a dustbin?
8. Section 8: which of the twelve properties will raise false alarms as stated? Is the
   definition of "quiet" usable?
9. Section 7.4: is the split into three campaigns clean, or will real cases fall between
   "known deviation" and "hostile"?

**On the pilot.**
10. Are the three control defects and the candidate procedures a fair test, or too easy?
11. Is the decision rule of 10.3 one you would accept if the result went against the
    engine?
12. Section 10.4: a third of the known defects are reachable by the pilot's backend. Should
    the first cross-layer story run beside the pilot instead of after it?
13. What would you measure that we do not?

**Open.**
14. What in this architecture will we regret in a year?

---

*Complete as of 2026-12-06. Written in three pieces and not edited afterwards. Nothing in
it has been built or run; the worked contract and the acceptance matrix are illustrative
and are marked so.*
