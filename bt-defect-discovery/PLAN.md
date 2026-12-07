# Plan: independent streams, built in iterations

The defect-discovery suite is not built in one piece. It is built as several independent
streams, each a small tree of components (`COMPONENTS.md`), each advanced by iterations
that start from something that already works. This page is the plan. It replaces the
one-piece pilot of the architecture documents and, since 2026-12-07, the single sequence
of steps this page held before; the architecture itself
(`design/part-4-design-after-outside-review.md`) is otherwise unchanged. The self-contained
statement of design and plan together is version 3.3 in `reviews/`
(`2026-12-07T0650Z-defect-discovery-architecture-v3.3-for-outside-review.md`).

Why: `reviews/2026-12-06T1734Z-defect-discovery-outside-research-and-incremental-process-findings-and-checks.md`.

Nothing below has been run by the suite, because no part of the suite exists. The seeds named in each stream exist and run today; iterations H0 and H1 (reading, and the evidence script) are done.

**What the design is.** A developed proposal that has been reviewed as text and can be
revised. No part of it is empirically established: the iterations below are where that would
begin. "No further structural objection from reviewers" is a statement about review, not
about the stack.

## Rules

**Of an iteration.**

1. **Iteration 0 is a seed that already works.** For most streams it exists today: an
   upstream tester, a hand-written case of this project, an emulation built for one
   defect. A seed is typically *occasional*: built for one purpose, with no stated
   interface, no account of what it did not test, and not re-run on new trees.
2. **Each later iteration adds one strengthening and leaves the component working.** No
   iteration passes through a state in which the thing does not run. If a strengthening
   cannot be had without that, it is split.
3. **What "systematic" adds to a seed, in the order it is usually added:** a stated
   interface and its own tests; witnesses (part 4, section 6), so that a pass means something; a
   declared domain that is enumerated within a bound (part 4, section 4); an account of what was
   reached, exposed and evaluated (part 4, section 7); re-runs on new revisions with the difference to
   the base reported. A seed with none of these can still find a defect, and several did.
   It cannot say what it did not look at.
4. **One open question per iteration:** the one whose answer would change the most of what
   follows in that stream.
5. **Written and dated before the run:** the prediction, what counts as acceptance, and the
   condition under which something is dropped or narrowed.
6. **Four possible endings:** advance; repair the experiment; narrow the abstraction; prefer
   the simpler method. An exhausted budget, a broken fixture or a dead observer is "repair":
   never a result about the stack, and never a result about the design.
7. **Nothing shared is built ahead of its second use.** The first case of anything is
   hand-written inside its own component. A shared piece is extracted when a second
   component needs the same thing and the extraction is smaller than the copy; it then
   becomes a component with a version (`COMPONENTS.md`).
8. **Something stands alone at the end:** a native test in upstream's form, a static rule,
   an emulator hook, a corrected contract clause, a reproducer, or a negative result
   written down.
9. **The design changes only through the registers.** A new fact enters the fact register
   (`FACTS.md`) at its grade; an answered question is closed under "Open questions" with the iteration that
   answered it; only then is the design, a contract or an interface edited, and the edit
   names the entry.
10. **What the code does today is never the judge** (the design's rule).
11. **Review follows results.** A finished iteration's record and data go to two outside
    reviewers.

**Of streams.**

12. **Streams are independent.** A stream never waits for another, never takes another's
    budget, and has no component that depends on another stream's (`COMPONENTS.md`, rule 4). Two
    people, or the same person at different times, can advance two streams without talking.
13. **Streams share only the base** (`records`, `facts`, `defects`, `monitors`, `report`).
    A change to a base component's interface is the one event that touches several streams;
    it is versioned, and each stream moves to the new version in its own iteration.
14. **A stream may stop** without consequence for the others. What it left stands.

**The record of an iteration** is one page: the question, and which open question it
closes; what is known (rows of the fact register); the rival answers; the experiment
(component versions, fixture, revisions, what is injected and where, what is observed and
by what); prediction, acceptance and stop condition; then the result (data, which ending,
what was left standing, hours), and what the result does not show.

## The streams and their iterations

Identifiers of the earlier step plan are given in brackets where an iteration continues one.

**Stream H: what is known** (base; no code beyond scripts)

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| H0 | the facts read at pinned revisions (**done**) [0a] | — | — | `FACTS.md` | — |
| H1 | H0 | a command and its output for every row (**done** in the working copy; it found one wrong count) | are the facts re-derivable by someone else? | the evidence script | — |
| H2 | the project's issue register | the table of known defects by depth: operations, faults and actors each needs; the boundary that could show it, with its qualification (emulated controller; several machines; transport emulation; the real device only); **how each was actually found** (in use; by an emulation; by reading) [0b] | what bounds do the known defects imply, and which instrument found what? | `defects` 0.1; the bounds of the other streams | most defects need more than one fault or more than two actors: single-fault work is demoted and Q moves up |
| H3 | the original capture of the discovery race | which history of the Stop Discovery contract it is (F5 or F5b) [0c] | — | the control table corrected or confirmed | — |

**Stream K: the management interface on an emulated controller**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| K0 | upstream's management tester, with the project's hand-written cases in it: a controller that never answers a class-of-device write (fails on the base with "Authentication Failed", passes with the one-line fix; the other 526 cases unchanged), and the discovery-race tests. **They run today** | — | — | — | — |
| K1 | K0 | first a run of the **unmodified** tester on the same kernel, its failures recorded as the base (the tester's output is read, not the runner's exit status). Then observation: a raw control socket beside the client library; one Command Complete sent twice; a command dropped until the kernel's own timeout; two requests made to overlap at the kernel; a set-up made to fail [1] | can the tester see what the oracles need, and its own blind spots? | `obs-d1` 0.1, `cases-selftest-d1` 0.1; fact F-006 raised from inference to observation | the raw socket cannot be read beside the library without changing the tester's structure: the cases move to a small sibling tester before anything else is written |
| K2 | K1 and the existing silent-controller case | witnesses and a mapping table around that one case: the kernel's timeout line (F-020), the shape of the reply, the status against the status-mapping table, a following command succeeds; one healthy run; one mutant with another wrong status. **The existing hand-written case is the rival** [2] | does a witnessed, table-judged verdict say anything the existing hand-written case does not, and can it be trusted without a person reading the log? | `contract-mgmt-status` 0.1, `monitors` 0.1, `cases-mgmt-silence` 0.1; the first three-way verdict (violated, passed, not exposed) | a person is still needed to tell a target failure from a failed injection: the witnesses are repaired before any second procedure |
| K3 | K2 | "command lost" against "answer lost" on one command: the scan-disable during Stop Discovery, with the controller's scan state read from the emulator [3] | do the two differ as the design says? can an answer be kept and sent later without stalling the emulator (F-062)? | `pert-d1` 0.1; clauses F2a and F2b observed or corrected | a delayed answer needs an emulator change: it goes upstream as its own small proposal, and the "delayed" cases wait for it |
| K4 | K3 | an ending in place of a silence: power-off with a request pending (a broken and a fixed tree exist). The best hand-written native test is written **first**, by the clock; then the row. The same mutants run against both [4] | does the same shape hold, and what does a row cost against a hand-written test? | `cases-mgmt-ending` 0.1; `rig-d1` extracted only if K2 to K4 really share it; hours and mutants for each | the row costs more and catches nothing the hand-written test misses: extraction stops; K2 to K4 remain three ordinary tests |
| K5 | K4 | a procedure of another completion form (Command Status and a later event), **chosen by someone other than the author of the suite** [5] | does anything shared survive? Counted: new shared lines, new per-procedure lines, new conditions inside data | the count; `rig-d1` at 1.0 or abandoned | the procedure needs its own control flow, or conditions appear inside its row: the row format is frozen and further procedures get hand-written tests on the shared observers |
| K6 | K5 | discovery, with the Stop Discovery contract and the existing race tests as comparator | does a full contract earn its length? | `contract-mgmt-discovery` 0.1, `cases-mgmt-discovery` 0.1 | — |

**Stream T: the USB transport**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| T0 | the project's emulation of 2026-11-13: the real transport driver in a virtual machine, bound over usbip to an emulated controller that stops answering at a chosen resume. In two days it found four defects (three in the transport driver, one in the management interface) and reproduced a fifth with a deliberately widened window. **It was built to explain one failure of one laptop, and was not run again as a suite** | — | — | — | — |
| T1 | T0 | the same scenarios made re-runnable on a current tree by one command, with a base run and a statement of what the emulated device can and cannot do (no isochronous traffic is assumed until shown) | does it still reproduce what it reproduced, and on which trees? | `rig-usb` 0.1 with its own tests | it cannot be made to run unattended: recorded; the stream waits for a person |
| T2 | T1 | witnesses of exposure (the transfer really was pending; the resume really failed) and the named perturbations it supports | which of the transport defects were reached at their causal condition, and which only at their symptom? | `cases-usb-resume` 0.1 | — |
| T3 | T2 | enumeration within a bound: each perturbation at each recorded transfer of suspend and resume | does systematic enumeration find anything the occasional scenarios did not? | the first result of this stream that the seed could not have given | nothing new within the bound: the bound and the result are published as they are |

**Stream A: audio through the whole stack**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| A0 | the sound server's seven whole-stack tests; six assert a recorded signal at the receiving machine, the daemon-restart test asserts nothing after the restart (**read**) [A1] | — | — | — | — |
| A1 | A0 | one existing streaming test run with the stream muted, and once routed to the wrong device [A2] | does the existing signal check fail when it should? | `obs-audio` 0.1: a negative control beside an existing test | the check passes when muted: a finding against the test, reported to its project first |
| A2 | A1 | a signal assertion after the daemon restart [A3] | can the restart test assert that audio returns? | a change to an existing test | the session manager still crashes there: that is the finding |
| A3 | A2 | the ordinary story with nothing injected: music; an application opens the microphone and the headset changes to its voice profile; the application closes it; music must return. The policy's switch and restore delays pinned (F-082) and counted in the deadline; a different tone per phase so that stale audio is not taken for fresh [A4] | does the story pass undisturbed? | `cases-audio` 0.1 | the receiving side cannot be observed without a new peer: recorded as missing infrastructure; the story waits |
| A4 | A3 | one disturbance: a bounded disappearance of the peer with an explicit return | — | — | — |

**Stream Q: sequences against a reference model**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| Q0 | upstream's single-advertising-set test and the project's test for the hidden-instance defect: two fixed sequences, hand-written | — | — | — | — |
| Q1 | Q0 | a mathematical set as the model; generated sequences of add, remove and list with sparse identifiers and re-adding; an existing property-testing tool; the known defect and two mutants as controls [6] | does a tiny model with generated sequences find more per hour than interruption does, for identity and set defects? | `model-advset` 0.1, `cases-advset-seq` 0.1; reduced sequences exported as native tests | it finds neither the control nor a mutant: recorded, and not repeated for other families without a reason |

**Stream S: static search for siblings**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| S0 | two occasional finds: the project's search for device ids missing from the transport driver's table (the kind of omission behind the founding hang), and an outside reviewer's reading that found a negative error number passed as a status byte | — | — | — | — |
| S1 | S0 | one written pattern, run over the whole management source: an internal error number reaching a place that expects a protocol status | how many siblings has one known defect, and how many of the hits are deliberate? | `static-siblings` 0.1: the rule, the hits, each read | every hit is deliberate or already fixed: recorded; the next pattern is chosen from H2 |

Every stream can start now, and none needs another. H2 informs the bounds of K, T and Q
but does not block their first iterations. Perturbations within K2 to K6 are finite: none
(the healthy control); refusal with each status the command may carry; command lost;
answer lost; power-off at each recorded checkpoint; one spontaneous legal event at each
recorded checkpoint. Properties checked there: P1; P2 including shape; P3 against the
emulator; P4 with the timeout's source witnessed; P5 with two sockets; P10 with its probe;
P6 only as far as it can be observed. Not in these iterations: P7, P8, P9, P11, P12.

## Controls, the rival, and what a control may claim

| control | used in | why |
|---|---|---|
| `BT-21` (a controller timeout reported as "Authentication Failed") | K2 | the status-mapping table. A hand-written tester case for it exists in this project and is the rival there. Its fix is the project's own candidate, **not upstream: a weak control alone** |
| `BT-8` (commands pending at power-off answered "success" with an empty payload): broken and fixed revision | K4 | P2 shape, P3. Its fix is the project's own patch, in mainline |
| `BT-9` (discovery left running for ever after a legal "inquiry complete" during the stop) | K6, after H3 | P4, the Stop Discovery contract. **Its fix is another author's; the native upstream test for it is the project's.** That test is the *comparator* for any generated discovery case, and a generated case that repeats it earns no credit for novelty |
| an upstream fix by another author (2026-11-02: discovery stuck after a failed Stop Discovery), and the 2020 fix for a disallowed inquiry cancel | K6 | **external calibration controls.** Both were read while the Stop Discovery contract was written, so neither is blind |
| two further upstream fixes by other authors (2026: pending state of advertising instances added without controller traffic; pending mesh work on cancel) | Q1 and later | candidates, noted and **not studied**, so that they can still serve |
| the transport defects found by the project's emulation, on trees before and after their fix candidates | T1 to T3 | the project's own; calibration only |
| **a blind control:** an upstream fix in these procedures, chosen by someone other than the author of the contracts and withheld until the cases are frozen | before any claim of sensitivity | **required for any claim beyond calibration.** Not yet chosen. If none can be arranged, the iterations claim calibration only, and say so |
| a healthy case, and a permitted awkward ordering | every iteration | must pass |
| seeded mutations: a wrong status mapping; a dropped terminal reply; a doubled terminal reply; success while this discovery's scan still runs. Each names the property it should break, the expected verdict, and what proves the mutated path ran | K2 and K4 | must not pass. A mutation that prevents the set-up rightly gives *not reached*: that is a passed self-test of the harness, not a caught mutant. No mutation score is computed |

**The rival** is a native test written by hand, not a detector sweep: a sweep cannot catch
a wrong status or a missing event. In K2 the rival already exists; in K4 it is written
first. It is given the **same observation capability** (raw replies, the timeout's
source), or an apparent advantage of the row would be the observer's. The cost of building
that capability is counted apart from the cost of adding cases.

**What a control may claim.** Three claims are kept apart: the scenario detected a real
violation; it reproduced the old symptom; it reached the old **causal condition**. Only the
third is "rediscovered". Testing how the host handles an emulated effect (silence) is valid
robustness testing and is not a reproduction of a fault in a real controller.

## What is decided, and by what

**Four gates.** They are not passed by one experiment; the iterations reach them in turn,
and each stream reaches them for itself.

| gate | question | reached by |
|---|---|---|
| A, validity | are execution, injection, evidence, monitors, isolation and replay trustworthy? | K1 and K2; T1; A1 |
| B, generalisation | does a shared mechanism carry to a procedure of another kind? | K5. Passing allows **one further family of procedures**, not all |
| C, value | does it give verified reach or prevention at lower human cost than the practical alternative? | K4, Q1, S1 and T3 give numbers toward it, no answer |
| D, sustainability | do maintenance, upstream integration and triage stay acceptable across several families, and does the component discipline of `COMPONENTS.md` hold? | none of these iterations. First touched when a contract or an interface has to be carried across an upstream release |

**Three numbers, fixed before K4:**
1. seeded mutants that the generated cases catch and that both the existing tester and the
   hand-written rival miss;
2. hours to add the procedure of K5, against hours to hand-write its asserted cases;
3. **situations newly verified:** a property checked under an ordering or failure that no
   existing test checks. Kernel branches reached by no existing test are recorded as
   support only.

**Also recorded at every iteration:** new shared code against code special to one
procedure; the size and nesting of the data per procedure (the sign of a hidden
programming language); cases generated, reached, injected, exposed, evaluated;
inconclusive and not-reached shares by reason; hours per true finding and per dismissed
alarm, with the denominator; emulator lines changed; **the number of components and of
dependencies between them, and every exception to the rules of `COMPONENTS.md`.**

A new defect is a bonus, not a criterion. A new crash that cannot be replayed is recorded
as a finding and does not count as success of the mechanism. Thirty replays of a failure
show repeatability in that environment and nothing about other schedules.

## Not started until an iteration shows the need

Each has a named trigger; none is designed further until it fires.

| item | trigger |
|---|---|
| a second fault, placed on the recovery path that a first fault opened (found by recording the single-fault case again) | K4 ends in "advance", and at least one single-fault case reached code that the healthy run never did |
| constrained combinations of controller capabilities and quirks | a fixture can show that a combination was really in force. **A device flag is a bundle, not a factor** (part 4, section 4) |
| an instrumentation sweep of the tests that exist (leak detector, debug objects, undefined-behaviour and uninitialised-memory checkers, allocation failure, sanitizers on daemon and testers), two days at most | may start at any time, as a stream of its own; dropped from later rounds if the first shows nothing |
| a sample of thirty to fifty defects fixed upstream by others, drawn by a written rule over a time window | someone other than the author of the suite draws it; the blind control comes from it |
| several processors with the race detector | H2 shows defects that no order of controller events can reach |
| a second machine; simulated time shared between machines | A3 stands and a disturbance is to be added to it |
| isochronous traffic in the transport rig | T2 stands and a voice-path defect is to be reached |
| real hardware | H2, and a defect that needs it. Only on its owner's word (`COMPONENTS.md`, isolation) |
| a scenario language; a separate runner; a formal model of a procedure; packaging software for the components | not planned |

**What is worked on first, in general,** is weighed by four things and not multiplied into
a number: how likely defects of the kind are; whether an existing detector reaches them
(having one is not the same as it running, reaching and asserting); the effect on a user;
whether a strong oracle can be built. A share of effort is kept for domains nobody yet
knows how to test, or the suite will keep testing what it already tests well.

## Evidence from the main project that bears on the plan (read 2026-12-06 and 12-07)

Recorded for the pending review and for the iterations. None of it changes the architecture.

- **The founding defect, and what is and is not shown about it** (BRIEF, foundation and
  sections 3 and 4). Demonstrated: with the device's id missing from the USB transport
  driver's table, the first command after a wideband voice stream started got no answer,
  twelve times; with the upstream table entry in place, 74 links (50 wideband) had no
  timeout. So the missing entry is the demonstrated practical defect. The leading
  explanation, that the vendor firmware the entry loads is what cures it, was **not
  isolated** from the other things the same driver flag sets; what the ROM firmware does
  wrong is unknown. A suite on emulated controllers does not reach this defect, and a
  claim that it "covers the hang" would be false.
- **A recovery observed in use** (BRIEF section 5, last row; `docs/STATUS.md`, `BT-9`): the
  discovery stuck since 2026-10-04 on the laptop was ended by a power cycle of the adapter
  on 2026-10-10; the next Start Discovery succeeded 24 ms later. One event, one machine,
  one kernel. It is a data point for the recovery dimensions (which action restored
  function), not a rule.
- **The transport driver has been exercised here already** by an emulated USB device bound
  to the real driver over usbip (`docs/upstream-practice.md`, T-5). The design names
  another arrangement for D3; when D3 is reached, this one is the first to look at.
- **Retractions as a catalogue of how a test system deceives** (BRIEF section 5): a
  deployment that silently reverted the baseline read as a treatment effect; a search's own
  filter read as silence; one boot's count read as "never". The suite's witnesses, base run
  and self-tests exist for these; iteration records should say which of them a result is
  protected against.

## Open questions

Closed only by an iteration, with its identifier.

| id | question | iteration |
|---|---|---|
| Q1 | can raw replies be observed beside the client library in the existing tester? | K1 |
| Q2 | can a tester timeout be told from the kernel's without a person reading the log? | K1, K2 |
| Q3 | can two requests be made to overlap at the kernel from one tester? | K1 |
| Q4 | does a generated row catch a mutant that the existing tester and a hand-written test miss? | K4 |
| Q5 | what does a row cost against a hand-written test, in hours, for the same obligations? | K4 |
| Q6 | how much is shared between two procedures of different completion form? | K5 |
| Q7 | can an answer be delayed without stalling the emulator? | K3 |
| Q8 | what bounds do the known defects imply, and which instrument found which defect? | H2 |
| Q9 | is delivered audio checked in a way that fails when it should? | A1 |
| Q10 | which technique finds more per hour for identity and set defects? | Q1 |
| Q11 | how large do the per-procedure clauses become beyond the shared block? | K2 to K5, counted |
| Q12 | do checkpoints recorded from controller traffic miss state changes that matter (F-026)? | Q1, and the second-fault item |
| Q13 | does systematic enumeration on the transport rig find anything its occasional use did not? | T3 |
| Q14 | does the bound of three dependencies hold once real components exist, or do exceptions accumulate? | counted at every iteration; judged after K5 and T2 |
| Q15 | can the isolation described under "Isolation" be built where the work is done, and does it catch every probe? | the first iteration of each stream that runs code |
| Q16 | is `records` small enough to stay stable, or does every stream want its own fields in it? | K2, T2, A1: each time one of them first writes a trace |

## What is owed by others

- The maintainer: the check of the forty one-line defect descriptions against the issue
  register (`L-07`).
- Someone other than the author of the suite: the procedure of iteration K5; the outside
  sample and the blind control.
- Two outside reviewers per finished iteration.
