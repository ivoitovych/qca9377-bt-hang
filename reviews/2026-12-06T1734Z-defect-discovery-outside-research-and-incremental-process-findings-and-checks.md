# Defect discovery: outside research on external knowledge and on an incremental process — findings and checks

2026-12-06. Six outside reviewers (numbered 1, 2, 3, 6, 8, 9 as before; reviewer 7
was not asked this round) were given two questions in place of another review: **what is
already known outside** that settles our open questions, and **how to build the suite in
steps**. This page records what they found, what was checked here and how, and what changes.
Findings only; the full texts are kept privately, as for the earlier rounds.

Checked against the stored upstream trees unless said otherwise: BlueZ at `1adfe662e`
(2026-11-18), the Bluetooth kernel tree at `cf357cfc02` (2026-11-20), PipeWire at `20128216d`
(2026-11-22), WirePlumber at `c6a331d2` (2026-11-21). "Read" below means read there, at that
revision, today.

## 1. The short answer

- **Architecture: unchanged.** All six say the same thing in different words: stop refining
  the architecture by argument; what is still open is either a fact that can be read or a
  question only a small experiment answers. Nobody asks for a new component.
- **Version 3.1: three statements corrected** (section 2, rows marked *corrects 3.1*), none
  structural. They are corrected in the contract and in the sub-project's records; the 3.1
  page itself is not edited, as review pages never are.
- **The plan: replaced.** The one-piece pilot of 3.1 section 10 becomes a sequence of small
  steps, each answering one question, each with its prediction and stop condition written
  first, each leaving something that stands alone. The sequence is in
  `bt-defect-discovery/PLAN.md`; the facts it rests on are in `bt-defect-discovery/FACTS.md`.
- **Review: moves from the design to the results.** The next thing worth a reviewer's time
  is a step's record and data, not a version 3.2.

## 2. Facts the reviewers reported, and what the check found

| # | Statement (reviewer) | Check | Result |
|---|---|---|---|
| 1 | The client library can hand a stray reply to a **different** pending request: when no pending request matches the opcode, it takes the first one pending on the same controller index (6) | read `src/shared/mgmt.c`, `request_complete()` | **Confirmed. Corrects 3.1**, which said a second reply "reaches no callback". With one request pending at a time, a second reply is delivered to whichever request was written next. The conclusion stands and is stronger: terminal-outcome and correlation checks read the raw socket |
| 2 | The specification: a cancelled inquiry produces no Inquiry Complete (1) | fetched the Core Specification 7.0, HCI part, section 7.1.2 | **Confirmed, verbatim:** "No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process." Also there: the cancel "should only be issued after … an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs." The contract's F5/F5b split was right; its mark for the hostile case becomes `[spec]` |
| 3 | The emulator has four hook points, and the hook's return value decides delivery (1, 6, 8) | read `emulator/hciemu.h`, `emulator/btdev.c` | **Confirmed.** Before-command false: the command is not executed and not answered. After-command false: executed, the answer not sent. Before-event false: the completion step is skipped. After-event false: the event is not sent. So "command lost" and "answer lost" exist today; "delayed" needs the answer kept and sent later, which no hook does (the one existing delay sleeps in the hook) |
| 4 | Controller truth is readable from the emulator (1) | read `hciemu.h` | **Confirmed, names differ:** `hciemu_get_central_scan_enable`, `hciemu_get_central_le_scan_enable` (the reviewer's "master" names are an older tree's). Truthful success for discovery needs no kernel instrumentation |
| 5 | Command timeout: 2 s; logs "command 0x… tx timeout"; cancels the pending request with a timeout error; sets the credit count back to 1; a separate 4 s timer for a controller granting no credits (6) | read `hci_core.c`, `hci.h` | **Confirmed** (`hci_cmd_timeout`, `hci_ncmd_timeout`, `HCI_CMD_TIMEOUT`, `HCI_NCMD_TIMEOUT`). The log line is the timeout-origin witness. The contract already says credits are not a balance; the reason is now a read fact |
| 6 | The Stop Discovery fix of 2026-11-02 sends a failed stop back to "finding" when the inquiry or active scan still runs; a completion after the timeout still finishes the stop (1) | read the commit `60b10121db` | **Confirmed** for the merged commit. That its first posted version required a different outcome was **not checked** (the list archive was not read). If true it is the best available argument for dated clauses |
| 7 | That fix's reproduction is a tester case "Stop Discovery - Scan Disable Failed 1" (1) | searched BlueZ history and `mgmt-tester.c` | **Not in the tree** at this revision. It may have been posted and not merged. Unconfirmed |
| 8 | The simultaneous-discovery stop tests are in BlueZ and name the kernel fix they fail without (8) | read `49a70562f` (2026-10-12) | **Confirmed.** They are this project's own tests. The consequence is the reviewer's: `BT-9` is a **comparator**, and a generated case that repeats it earns no credit for novelty |
| 9 | A single-advertising-set test separates an instance number from a controller handle (8) | `923d95d0c` (2026-11-16) | **Confirmed present.** An identity defect caught by one parameterised native test, without any perturbation |
| 10 | Simulated time is measured upstream: the management tester's 514 cases take 83.6 s under a virtual machine, 111.6 s under user-mode Linux, 42.6 s with time travel; other testers gain less or lose (2, 8) | read `a7e9a42a7` (2026-10-29) | **Confirmed**, figures as quoted |
| 11 | Functional-test machines are started lazily and reused; there is a marker for known failures (6, 8) | read `doc/test-functional.rst` | **Confirmed.** BlueZ carries fifteen functional test modules. **Corrects 3.1's cost argument** against the functional route: a case does not cost a machine start |
| 12 | The tester's result accounting was itself repaired in September 2026 (9) | `9015ae322`, `86dfa8e3b` (2026-09-21) | **Confirmed:** unexpected statuses and set-up failures had not counted as failures. Evidence that the test system is a test target |
| 13 | The sound server's restart test was introduced as an expected failure (9) | read PipeWire `094cdbfb7` (2026-09-30) and the current file | **Confirmed for the commit message; no marker in the file today.** And read today: six of the seven streaming tests assert a signal at the receiving machine; the restart test asserts **nothing** after the restart |
| 14 | Session-policy timings: switch to the headset profile 500 ms after a capture stream links, back 4 000 ms after the last one unlinks; both settings (1, 8, 9) | read WirePlumber's configuration and script | **Confirmed** as defaults of settings |
| 15 | The academic fuzzer: hostile-controller threat model; detectors are memory, lock, undefined-behaviour, hung-task and stalled-work detection; 18 bugs over two systems; no management interface (1, 3, 9) | read the paper | **Confirmed** (threat model, detectors, 18 bugs and 9 identifiers in total; the management interface is not mentioned). The 14-and-4 split was **not** verified. 3.1's wording already says "diagnostic" rather than "crash only" |
| 16 | Other authors fixed discovery-state defects in June–July 2026 (6); a defect report against the daemon for a stuck "discovering" flag (1); a tester patch of 2026-12-03 that drops a completion (8) | searched the kernel history; the others are outside the stored trees | **Not confirmed.** Leads |
| 17 | Further fixes usable as outside controls: pending state of advertising instances added without controller traffic; pending mesh work on cancel (2) | `5548fb51aa` (2026-10-14), `71af682ba4` (2026-09-16) | **Confirmed present.** The first matters beyond being a control: a state change with **no controller traffic** is invisible to checkpoints recorded from controller traffic |
| 18 | The published results quoted from other fields: recovery testing with 74 short specifications, 16 new and 51 old bugs; bounded crash testing reproducing 24 of 26 and finding 10; 92 % of catastrophic failures from mishandled ordinary errors; 657 scripts and 10 bugs for the packet-script tool; 1 153 dropped error codes; about 70 % of findings fixed at review time against almost none from a list; 45 % of flaky-test fixes about waiting | not re-read | They agree with what is generally reported of those papers. **Not checked here**; none is used as a number about Bluetooth |

Three things in the table deserve saying plainly. Row 1 is a fact I had half-read and stated
wrongly. Row 17 is a limit of a design choice I had adopted without reservation (recorded
checkpoints). Row 13 means the answer to "is delivered audio tested today?" is: yes for six
ordinary cases, and not at all for the one case that is about recovery.

## 3. Methods from elsewhere, and what is taken

Where several reviewers brought the same source it is listed once.

| Source (reviewers) | What it showed there | Taken here | Not taken |
|---|---|---|---|
| Recovery testing by failure injection with short declarative checks (2, 6, 9) | generator and checks kept apart; checks of a few lines; a first failure exposes recovery paths that the healthy run never shows | the shared fault block of the contract stays short and common; **after a single fault, record the run again and take the newly reached points as candidates for a second fault** | its language; its numbers as a forecast |
| Packet scripts for the network stack (1, 2, 3, 8, 9) | one script is one scenario; no loops, conditions or variables; a production trace becomes a script; individual scripts are valuable on their own | the limit on the data: when a procedure needs a condition in its row, it gets a hand-written test (already a rule; now with a precedent) | a script language of our own |
| Conformance testing with observable silence (2, 3, 8, 9) | partial specifications are legitimate; silence is an observation, but a finite wait proves it only under stated assumptions | **never write a clause only so that a generated case has an expected answer**; an absence assertion names boundary, start event, interval, deadline and a healthy observer | the formal toolchain |
| Bounded crash testing of file systems (1, 2, 8) | bounds were **derived from a study of past bugs**, then a pregenerated list, then a measurement of what the list never reached | the order: classify known defects by how many operations, faults and actors each needs, before choosing bounds (step 0c) | the figures |
| Histories checked independently of their generator (3, 8) | harnesses have bugs; a clean run proves little unless the checker is known to see | self-tests of the suite become entry conditions, not preparations | — |
| "Sometimes" assertions and situation coverage (3) | a requirement never reached must be visible, not silently green | coverage counts situations: reached, perturbed, exposed, property evaluated. Already the cell of 3.1; the vocabulary is adopted | — |
| Deterministic simulation in a database; systematic schedulers (3, 8, 9) | simulated time is not schedule control; successful projects pair simulation with real-hardware failure testing | the separate claims of 3.1 stand | a scheduler of our own |
| Covering arrays, sequence covering, swarm testing, lineage-driven injection (2, 3, 9) | cheaper than products of everything; each has a precondition we do not meet yet | named as later options, each to be earned by the step before it | all of them, for now |
| Stateful property testing with shrinking (2, 3, 8, 9) | sequences from a tiny reference model; reduction for free | **a second, competing technique from the start**: advertising add, remove, list against a set model (step 4), so the interruption work is not the only method being measured | — |
| Mutation in practice (2, 3, 6) | useful as a challenge to one oracle; misleading as a score | a short catalogue, each mutant with its expected verdict and witness; a mutant that prevents set-up is a harness self-test, not a kill | a mutation score |
| Static search for variants of a known defect (3); dropped error codes in kernel code (6) | fast, and populous: many hits, many deliberate | a static lane beside the dynamic one, measured by the same question (how many siblings per known defect) | — |
| Delivery at review time (6) | findings are acted on when they arrive while the author holds the context | the native test in upstream's tester is the delivery: it then runs on every later patch without us | a register of findings sent later as the main channel |
| Qualification test material of the standards body (2, 8) | applicability rules and expected outcomes already written | a source to consult for `[spec]` clauses before writing our own; access not checked | — |
| Risk-driven iteration; decision records (2, 3, 6, 8) | resolve the uncertainty that could invalidate most work first; keep superseded decisions | the process of section 4 | — |

## 4. The process they propose

The six proposals differ in naming and agree in substance. What is common to at least five:

1. **One open question per step**, chosen as the one whose answer would change the most.
2. **Prediction, acceptance and stop condition written before the run.** A step may end in
   "advance", "repair the experiment", "narrow the abstraction" or "prefer the simpler
   method". Running out of budget is not a result about the stack.
3. **The smallest experiment that can tell the answers apart**, on a fixture that exists.
4. **A record per step**, and registers that the design is derived from: what is known and
   how well; what is open. The design changes only as a consequence of an entry.
5. **Every step leaves something that stands alone**: a native test, a static rule, an
   emulator hook, a corrected clause, a reproducer, or a documented negative result.
6. **Evidence grades are never promoted by agreement.** Seven readers of one document are
   one source.

The order they give, merged:

| Step | Question | Proposed by |
|---|---|---|
| reading | the facts of section 2 at pinned revisions; the audit of the sound server's tests | 1, 6, 8, 9 |
| observation | can the test system see what the oracles need, and its own blind spots? (raw reply, doubled reply, missing evidence, failed set-up, real overlap, kernel timeout against tester timeout) | 3, 6, 8, 9 |
| one semantic verdict | `BT-21` or Set Device Class under silence: broken and fixed tree, healthy control, one mapping mutant, timeout origin | 2, 3, 6, 8, 9 |
| two perturbation effects | command lost against answer lost, each with a controller-state witness | 1, 8 |
| a different disturbance, with a hand-written rival | `BT-8` or `BT-9`'s kind; the best native test written beside it; hours and mutants compared | 1, 3, 8, 9 |
| transfer | a held-back procedure of a different completion form; new shared lines against new per-procedure lines | all |
| a competing technique | set-model sequences for advertising instances | 2, 3, 8, 9 |
| broader generation | only then: second faults on recovery paths, constrained combinations | 2, 3, 9 |
| audio, beside the others | audit; a signal check that fails when muted; then the ordinary switch; then one disturbance | all |
| concurrency, transport, hardware | each only when a step shows the need | 3, 8, 9 |

**Where they differ.**

- *How much to keep of the worked contract.* Reviewer 1 would rewrite it from two traces and
  keep nothing else; the others keep it and mark grades. Taken: the contract stays, and every
  clause carries its mark; the two histories of reviewer 1's first cycle are exactly its F5
  and F5b.
- *A study of past defects first (2) or code first (1, 6).* Taken: both, because they do not
  compete. The classification of our own forty by depth is hours of reading and belongs to
  the reading step; a sample of thirty to fifty outside defects is a separate, later item,
  and must be drawn by rule by someone other than the author of the suite.
- *Hold-out.* Reviewer 1 notes that a fix studied in the reading step is no longer a
  hold-out. Agreed; this is the distinction 3.1 already makes between an external
  calibration control and a blind control. The 2026-11-02 fix and the 2020 fix are the
  former. The latter is still owed by someone else.
- *Four registers (8), a directory tree (2), or one notebook (1).* Taken: two files and one
  page per step. More than that is the heavy process the incremental one is meant to avoid.

## 5. What changes

| Where | Change |
|---|---|
| `bt-defect-discovery/PLAN.md` (new) | the step sequence, with each step's question, prediction, acceptance, stop condition and what it leaves; the open-question register |
| `bt-defect-discovery/FACTS.md` (new) | the fact register: statement, grade, source and revision, date |
| `contracts/mgmt.stop-discovery.md`, draft 4 | the observation row for Command Complete corrected (row 1); the hostile inquiry-complete case and F5b marked `[spec]` with the sentence (row 2); the hook points given their read semantics (row 3); controller truth named (row 4); the credit note given its source (row 5) |
| part 4 of the design | a dated entry: the pilot of section 8 is replaced by `PLAN.md`; checkpoints recorded from controller traffic have a stated blind spot (row 17); after a single fault the run is recorded again |
| architecture 3.1 | not edited. Its sections 1–9 and 11–13 stand. Its section 10 (the pilot) and section 14 (unverified statements) are superseded by `PLAN.md` and `FACTS.md`. Three statements are corrected: rows 1 and 11 above, and the reuse table's unread entries, which `FACTS.md` now grades one by one |

## 6. What is still not known, and cannot be read

Unchanged by this round, and now the content of the steps: whether the existing tester can
host the cases without a control-flow framework growing inside its data; whether a generated
row costs less than the hand-written test and catches a mutant it misses; whether one
mechanism transfers to a procedure of another completion form; the false-alarm rate of each
oracle; whether an answer can be *delayed* (kept and sent later) without stalling the
emulator's loop. Each has a step. None justifies another design document.
