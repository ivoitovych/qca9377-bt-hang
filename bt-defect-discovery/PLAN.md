# Plan: the suite built in steps

The defect-discovery suite is not built in one piece. It is built in steps, each of which
answers **one** open question with the smallest experiment that can, and each of which leaves
something useful if the work stops there. This page is the sequence. It replaces the
one-piece pilot of the architecture documents; the architecture itself
(`design/part-4-design-after-outside-review.md`) is otherwise unchanged. The self-contained
statement of design and plan together is version 3.2 in `reviews/`
(`2026-12-06T1755Z-defect-discovery-architecture-v3.2-for-outside-review.md`).

Why: `reviews/2026-12-06T1734Z-defect-discovery-outside-research-and-incremental-process-findings-and-checks.md`.

Nothing below has been run. Step 0a is reading and is done; everything else is to do.

**What the design is.** A developed proposal that has been reviewed as text and can be
revised. No part of it is empirically established: the steps below are where that would
begin. "No further structural objection from reviewers" is a statement about review, not
about the stack.

## Rules

1. **One question per step.** The question is the one whose answer would change the most of
   what comes after.
2. **Written before the run:** the prediction, what counts as acceptance, and the condition
   under which something is dropped or narrowed. A record without these, written first, is
   not a step.
3. **Four possible endings:** advance; repair the experiment; narrow the abstraction; prefer
   the simpler method. An exhausted budget, a broken fixture or a dead observer is "repair",
   never a result about the stack and never a result about the design.
4. **Something stands alone at the end:** a native test in upstream's form, a static rule, an
   emulator hook, a corrected contract clause, a reproducer, or a negative result written
   down.
5. **The design changes only through the registers.** A new fact goes to `FACTS.md` at its
   grade; an answered question is closed below with the step that answered it; only then is
   part 4 or a contract edited, and the edit names the entry.
6. **What the code does today is never the judge.** A step may read the code to learn where
   to interrupt; the expected outcome comes from a clause with its mark.
7. **Nothing reusable is built ahead of its second use.** The first case of anything is a
   hand-written test. A shared piece is extracted when a second procedure needs the same
   thing and the extraction is smaller than the copy.
8. **Review follows results.** A finished step's record and data go to two outside
   reviewers. The architecture is not sent round again until a step changes it.

## The record of a step

One page, `steps/NN-short-name.md`:

- **Question**, and which open question below it closes.
- **What is known** (rows of `FACTS.md`).
- **The rival answers.**
- **Experiment:** fixture, revisions, what is injected and where, what is observed and by
  what.
- **Prediction, acceptance, stop condition**: dated, and committed before the run.
- **Result:** the data or where it is kept; which ending; what was left standing; what it
  cost in hours.
- **Limits:** what the result does not show.

## The steps

| Step | Question | Experiment | Leaves | Narrow or stop if |
|---|---|---|---|---|
| **0a** reading | Are the facts the design leans on true at the pinned revisions? | read them | `FACTS.md` (**done 2026-12-06**) | — |
| **0b** depth of known defects | How many operations, faults and actors does each of our forty defects need at the least, and which boundary could have shown it? | classify from the issue register; no code. Reach is stated with its qualification: emulated controller; several machines; transport emulation; the real device only. The founding hang (`BT-1`) is of the last kind: it needs the real controller on its ROM firmware and an isochronous alternate setting | a table; from it, the bounds of later steps and which defects no emulated controller can reach | most need more than one fault or more than two actors: single-fault work is demoted and the sequence and concurrency items move up |
| **0c** `BT-9`'s history | Is the original capture history F5 or F5b of the Stop Discovery contract? | re-read the capture | the contract's control table corrected or confirmed | — |
| **1** observation | Can the tester see what the oracles need, and its own blind spots? | first the **unmodified** tester on the same kernel, its failures recorded as the base (`docs/upstream-practice.md`, T-3 and C-8: only the difference to the base counts; T-6: the tester's output is read, not the runner's exit status). Then, in the existing management tester: a raw control socket beside the library; the emulator sends one Command Complete twice; a command is dropped until the kernel's own timeout; two requests made to overlap at the kernel; a set-up made to fail | five small self-tests, upstreamable where they are tests of the tester; `F-006` raised from inference to observation | the raw socket cannot be read beside the library without changing the tester's structure: the cases move to a small sibling tester before anything else is written |
| **2** one verdict | Can one semantic verdict be trusted without a person reading the log? | Set Device Class with its controller command dropped (`F-061`), on the tree as it is and with the mapping corrected (`BT-21`, `F-022`); one healthy run; one mutant with another wrong status. Checked: reply shape, status against the mapping table, the kernel's timeout line (`F-020`), a following command succeeds | the mapping table (`contracts/mgmt.status-mapping.md`); a native regression test for `BT-21`; the first three-way verdict (violated, passed, not exposed) | the verdict needs a person to tell a target failure from a failed injection: fix the witnesses before any second procedure |
| **3** two effects | Do "command lost" and "answer lost" differ as the contract says, on one command? | scan-disable during Stop Discovery: dropped before execution, then executed with the answer withheld; the controller's scan state read from the emulator (`F-063`) | clauses F2a and F2b of the contract observed or corrected; a statement of whether an answer can be kept and sent later without stalling the emulator (`F-062`) | a delayed answer needs an emulator change: it is proposed upstream as its own small patch, and "late answer" cases wait for it |
| **4** a different disturbance, with a rival | Does the same shape hold for an ending rather than a silence, and what does a row cost against a hand-written test? | power-off with a request pending (`BT-8`'s kind; broken and fixed trees exist). The best hand-written native test is written **first**, by the clock; then the row. The same mutants are run against both | the hand-written test, kept whatever happens; hours for each; mutants caught by each | the row costs more and catches nothing the hand-written test misses: stop extracting; steps 2–4 remain as three ordinary tests |
| **5** transfer | Does anything shared survive a procedure of a different completion form? | a procedure not used so far, answering by Command Status and a later event, chosen by someone other than the author. Counted: new shared lines, new per-procedure lines, new conditions inside data | the count; a decision to extend the tester, to split off a sibling, or to keep hand-written tests | the procedure needs its own control flow, or conditions appear inside its row: the row format is frozen at what steps 2–4 needed, and further procedures get hand-written tests |
| **6** a competing technique | Does a tiny reference model with generated sequences find more per hour than interruption does? | advertising instances: add, remove, list, with sparse identifiers and re-adding, against a set; an existing property-testing tool; the known hidden-instances defect (`CO-38`) and two mutants as controls | reduced sequences exported as native tests | it finds neither the control nor a mutant: recorded, and not repeated for other families without a reason |
| **A1** audio audit | What do the sound server's Bluetooth tests assert today? | read them | `F-080`, `F-081` (**done 2026-12-06**) | — |
| **A2** audio oracle | Does the existing signal check fail when it should? | one streaming test run with the stream muted, and once routed to the wrong device | a negative control beside an existing test | the check passes when muted: that is a finding against the test, reported there first |
| **A3** the unasserted case | Can the restart test assert that audio returns? | add a signal assertion after the daemon restart (`F-081`) | a patch to an existing test | the session manager still crashes there: that is the finding |
| **A4** the ordinary story | Music, then microphone, then music, with nothing injected, with the policy timings pinned (`F-082`) | one new functional test | the test | the receiving side cannot be observed without a new peer: recorded as missing infrastructure; the story waits |

Steps 0b, 0c, 1 and A2 depend on nothing and can start together. Step 6 needs only step 1.
The audio steps never wait for the kernel steps and never take their budget.

## Not started until a step shows the need

Each has a named trigger; none is designed further until it fires.

| Item | Trigger |
|---|---|
| a second fault, placed on the recovery path that a first fault opened (recorded by running the single-fault case again) | step 4 ends in "advance" and at least one single-fault case reached code that the healthy run never did |
| constrained combinations of controller capabilities and quirks | a fixture can show that a combination was really in force. **A device flag is a bundle, not a factor:** the driver flag that cured this project's founding hang sets six behaviours at once (BRIEF section 8, "A flag is not one behaviour"), one of them the quirk that exposes `BT-9`. Combinations are built from the bundles real devices get, and a combination no device flag produces is marked as such |
| a static stream: for each known defect, search for its siblings (first candidates: translations between error domains, dropped error codes) | may start at any time; it competes with step 2 for the same question, "how many siblings has a known defect?" |
| an instrumentation sweep of the tests that exist (leak detector, debug objects, undefined-behaviour and uninitialised-memory checkers, allocation failure, sanitizers on daemon and testers), two days at most | may start at any time; dropped from later rounds if the first shows nothing |
| a sample of thirty to fifty outside defects, drawn by rule | someone other than the author of the suite draws it; the blind control comes from it |
| concurrency on several processors with the race detector | step 0b shows defects that no order of controller events can reach |
| a second machine, simulated time across machines | step A4 stands and a disturbance is to be added to it |
| the transport, real hardware | step 0b, and a defect that needs them |
| a scenario language, a separate runner, a formal model | not planned |

## Evidence from the main project that bears on the plan (read 2026-12-06 and 12-07)

Recorded for the pending review and for the steps. None of it changes the architecture.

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
  and self-tests exist for these; step records should say which of them a result is
  protected against.

## Open questions

Closed only by a step, with its number.

| Id | Question | Step |
|---|---|---|
| Q1 | Can raw replies be observed beside the client library in the existing tester? | 1 |
| Q2 | Can a tester timeout be told from the kernel's without reading the log by hand? | 1, 2 |
| Q3 | Can two requests be made to overlap at the kernel from one tester? | 1 |
| Q4 | Does a generated row catch a mutant that the existing tester and a hand-written test miss? | 4 |
| Q5 | What does a row cost against a hand-written test, in hours, for the same obligations? | 4 |
| Q6 | How much is shared between two procedures of different completion form? | 5 |
| Q7 | Can an answer be delayed without stalling the emulator? | 3 |
| Q8 | What bounds do the known defects imply? | 0b |
| Q9 | Is delivered audio checked in a way that fails when it should? | A2 |
| Q10 | Which technique finds more per hour for identity and set defects? | 6 |
| Q11 | How large do the per-procedure clauses become beyond the shared block? | 2–5, counted |
| Q12 | Do checkpoints recorded from controller traffic miss state changes that matter (`F-026`)? | 6, and the second-fault item |

## What is owed by others

- The maintainer: the check of the forty one-line defect descriptions against the issue
  register (`L-07`).
- Someone other than the author of the suite: the held-back procedure of step 5; the outside
  sample and the blind control.
- Two outside reviewers per finished step.
