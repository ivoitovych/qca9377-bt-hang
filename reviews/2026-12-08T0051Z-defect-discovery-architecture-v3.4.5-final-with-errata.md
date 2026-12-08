# The defect-discovery suite for the Linux Bluetooth stack: architecture, version 3.4.5: final text, with the errata of the recheck (2026-12-08)

**To the reviewer.** This document is self-contained. You need no repository and no earlier
text, and you are asked not to look for one. It is the architecture of a planned suite
whose purpose is to find, and where possible prevent, whole kinds of defects in the Linux
Bluetooth stack: the kernel's Bluetooth core and drivers, the BlueZ daemon, and the sound
server above it.

**Status.** This is a developed proposal, reviewed as text and open to revision. **Nothing
in it is empirically established:** no generator, runner, oracle or campaign described
here has been implemented or run. What exists is: the defects that motivate it; a handful
of tests and one emulation that the main project built for single defects, which run today
and are the starting points named in section 10; one written contract; the tables of
section 5; and a register of facts (section 14), each with evidence that fits its grade: a
command that re-derives it for what was read in a repository; a saved page or paper for
what others published; a pointer into the main project's records for what was only read
there.

**History.** A vision (5 December 2026) was reviewed by seven outside reviewers; then came
three architecture versions, each reviewed and cross-reviewed, and a research round on
what is known outside and how to build in steps. Version 3.3 was read by all seven with the
request to attack it, and the reviews were cross-reviewed. They found errors of fact that
would have spoiled the first experiments (where a reply can be observed; what the
documentation says about the first command to be tested; what one of the historical
defects actually is), and two commitments that promised more than their mechanism gives
(isolation; that a bound on dependencies proves linear complexity). All are corrected
here. The project's owner then restated what the component model is for, and added a
requirement that had not been explicit: that the work be divisible into small tasks which
several implementers can do at once. **Version 3.4 is 3.3 with those corrections, that
requirement, and a ballot in place of questions; 3.4.3 added the reasons beside the
decisions.** All seven reviewers voted on 3.4.3 on 2026-12-08. Two answered go, with
dissents recorded. Five blocked single decisions, each with a counterexample and a small
correction. Nobody asked for a redesign, a new part or another round on the whole text.
**Version 3.4.4 is 3.4.3 with every one of those corrections, and nothing else.** Section
13 records what each round settled.

**The recheck of 3.4.4, and what 3.4.5 is.** Six of the seven reviewers rechecked 3.4.4 on
2026-12-08 (reviewer 9's recheck had not arrived when this was written). Reviewers 1, 2,
6, 7 and 8 answer go with nothing held; all blocks of reviewers 2, 7 and 8 are withdrawn.
Reviewer 3 answers go on four of the eight corrections and holds the other four, each on a
sentence elsewhere in the text that still said what the correction had removed. **Version
3.4.5 is 3.4.4 with those sentences changed (E1 to E4) and with the further seams and
inputs the others listed (E5 to E16).** None of them changes the question of an experiment,
a boundary or a rule of evidence. Two decisions are reworded to say what the rest of the
text already said (D9, D22), and one card is added so that an existing decision stays true
(E10, a card for the transport rig's profile, for D36). The exact old and new wording
of every erratum is on one page beside this text; nobody is asked to read this text whole
again. Reviewer 3 is asked to look at E1 to E4; reviewer 9 at the corrections C1 and C4
below, as before.

| # | From | Where | Change |
|---|---|---|---|
| E1 | 3 (C1) | 10.2, "An implementer's own edits are not a run" | the sentence that forbade running anything outside a qualified profile now excepts the qualification payloads of X1, which necessarily run in a profile not yet qualified |
| E2 | 3 (C2); 2, 6, 7 | 14.1, the risk "a task is reported done by the one who did it" | the guard no longer says every task has a test seen to fail first |
| E3a | 3 (C3); 2, 6, 8 | 10.1, rule 14 | the record envelope is no longer listed among what streams share from the start |
| E3b | 3 (C3) | decision D22 | the envelope becomes stable only through D47 (reviewed, with compatibility tests), not merely after three traces |
| E3c | 3 (C3) | 8.3, "The record envelope is not base to begin with" | the same, in the section on parts |
| E4a | 3 (C7) | the status paragraph at the head | no longer says every fact has a command; says evidence fits the grade |
| E4b | 3 (C7) | decision D9 | the same, in the decision |
| E4c | 3 (C7) | 14.2, "Form, and how a row is re-derived" | the same, in the register's own description |
| E5 | 2, 6, 7 | 10.3, the closing summary of self-tests | a deliberate re-evaluation under another contract revision is allowed, as 7.5 and D13 say |
| E6 | 2 | 6.1, the example scenario | the step that reads the class back is marked as coming with K3a |
| E7 | 2 | 8.4, the probes | "costs nothing" softened to "costs little" |
| E8 | 6 | 4.2 | "no further reply" as outside evidence needs the completeness support of 7.1 |
| E9 | 6 | 10.4, seeded mutations: the mutant of K4 | the check K4's mutant names is the count of replies seen by both observers, one to zero |
| E10 | 6 | 10.2, the first cards: a card added so that D36 holds | a card X1-d qualifies the transport rig's profile beside X1-b and X1-c, so that stream T does not wait behind stream K's profile |
| E11 | 1 (dissent); 2 | 10.2, card K1-b, last column | K1-b is built into the tree only after K1-a has recorded the unmodified base |
| E12 | 2 (dissent on D6) | 7.1, absence and completeness | agreement of two paths that can both lose a reply corroborates what both saw; it does not establish completeness |
| E13 | 6 | 10.3, iteration X1: an input on the open question of mechanism | the disposable environment of the probes is noted as a candidate for the outer confinement |
| E14 | 6 | 10.2, card K1-b: a second input | a second input for K1-b: the client library already logs each received reply (F-015) |
| E15 | 8 | 10.3, iteration Q1: the adapter | the adapter of Q1 is more likely a sibling program on upstream's shared code, since the tester registers its cases inside `main()` |
| E16 | 6, 8 | 14.2, the register | F-015 added; F-014 and F-072 qualified; 47 commands |

**What 3.4.4 asked, kept for the record: a recheck, not a second ballot.** By the rule below ("After
corrections"), only what a BLOCK changed comes back. The table lists each correction, who
blocked, and where the text changed. For each: is the objection met, and did the
correction break anything beside it? Your other answers on 3.4.3 stand and need not be
repeated. A reviewer who did not block a given row is asked only whether its correction
breaks something they approved.

| # | Decisions | Blocked by | What was wrong | Correction | Where |
|---|---|---|---|---|---|
| C1 | D37, with D26, D27, D29 | 2, 3, 7, 9 (6: dissent) | the cards ran an existing tester in the candidate profile before the probes had qualified it, and showed the probes to work "with no testbed", exhaustion of memory and disk included; and the bare runner is already known to expose the host's root | the order is fixed: the probes are shown to work in a disposable environment that shares nothing with the host; the profile is shown to start, with a fixture program; the probes run inside it and are judged from outside; only then a tester. Exhaustion probes run only under limits. The first profile is the runner inside an outer confinement. Each stream starts when its own profile is qualified | 8.4; 10.1 rule 1; 10.2 cards X1-a to X1-c; 10.3 X1 |
| C2 | D33 | 2, 3, 8 | "fails before, passes after" was required of every package, including those that read, measure, reproduce or qualify | red-then-green only for a change of executable behaviour. For the others: criteria fixed beforehand, the procedure followed, the evidence supporting the result, a negative result included. All checked by someone else. An implementer's own edits are not a run | 10.2 |
| C3 | D38, D22, D21, D47 | 2, 3, 8 (1, 6: dissent; 7, 9: in their answers) | cards K1-b, K1-c and K1-d were listed as parallel and each needed another's unfinished output; the envelope had two definitions and was called base | card K1-d is removed. The owner pins one example record; then K1-b; then K1-c. Cards name files, and new code goes into new files. Stream Q's adapter is a file of its own. The envelope has one definition (7.1); it starts private to stream K, is shared by the streams that write traces when a second one does, and is base only if every stream needs it | 7.1; 8.3; 10.2; 10.3 Q1; 14.1 |
| C4 | D6, D38 | 8, 9 | the monitor channel was said to carry a copy of every reply. Its copy is allocated separately and can be missing, and a monitor socket can lose a record without notice (F-013, new) | a captured record is evidence of an emission. "No further reply" is not claimed from the monitor alone: K1 reports how many replies were captured, and uniqueness is *not evaluated* unless completeness has independent support | 6.1; 7.1; 7.5; 8.2; 10.3 K1; the glossary; F-012, F-013 |
| C5 | D39 | 2, 7 | "a mutant must not pass" is met on both trees by the unrelated disagreement of form, so it showed nothing about the status | a mutation counts as detected only by the check it names, when that check's own result changes as predicted with the mutated path witnessed. The expected results of K2's mutant are tabulated | 10.4 |
| C6 | D41 | 7 (2: dissent) | a file with a checksum cannot show which device recorded it, or when | the wrong-device and stale controls are fixture records of receiver and phase. What the sample check distinguishes and what the live fixture established are reported apart | 10.2 card A1-a; 10.3 A1 |
| C7 | D9 | 3, 8 (6, 9: as a correction) | the candidate DD-0001 named "not powered" among the immediate rejections of Set Device Class; the register said one script re-derives every `ext` row; the grade `rec` was missing from the table of grades; background counts stood without rows | DD-0001 corrected (F-027). The register says which rows the script covers (45 commands) and which have evidence of their own. `rec` is defined. The background counts are marked as not relied on | 11.1; 14.2; 1.2 |
| C8 | D23 | 3 (2, 9: as a correction) | 8.1 kept "the monitors" outside any upstream tree, while D23 puts stream K's checks inside the tester | 8.1 corrected | 8.1 |

**Corrected without a block** (stale sentences and slips that reviewers listed; none
changes a decision): the closing stamp, which still named version 3.4; in 1.2, what the
sound server's restart test checks, and that a hook's meaning is read per command; in 4,
that the properties and the requirement a finding names are not one list; in 4.1, the
sentence on where a timeout came from; in 5.2 and 5.6 (F4, F6), an answer "within the
observation budget" is no longer an invariant; in 6.5, the discovery race is not of
contract 5.6; in 7.5, a deliberate re-evaluation under a new contract revision is allowed;
in 10.3, what H3 leaves, and two names left over from the withdrawn map of parts; in 10.8,
where overlap is first witnessed; in 14.1, bounds before H2, and what makes a field base;
the count behind F-066; the reason of D17 (the relations grow with the square, not the
cost); D29 (hardware excepted); and that the emulator has no query for the class of
device it holds, so K3a adds a small accessor (F-071, new).

**The dissents of this ballot are recorded in section 15,** with the ballot's tally and
one new known disagreement (how to split the first cards of K1).

For each decision that comes back, please answer one of:

| answer | meaning | what must come with it |
|---|---|---|
| **GO** | start on this basis | nothing |
| **GO, dissent recorded** | start, although I would decide otherwise | one or two sentences: what, and what observation would prove you right |
| **BLOCK** | starting on this basis would make us run a wrong experiment, believe a wrong result, endanger the machine, or commit to something expensive to undo | a concrete counterexample (a source line, two decisions that contradict each other, or a scenario), and which decision it changes |

- **Which text.** This is version 3.4.5 of 2026-12-08. Answers given on 3.4.3 and in the recheck of
  3.4.4 stand. For the passages in the errata table, only an answer on this text counts.
- **No additions.** A proposal to add a part, a rule or a property counts only as a BLOCK
  with its counterexample, and names the owner's requirement that cannot be met without
  it. A proposal to **remove** something is welcome at any time.
- **What a "go" covers.** The first wave of work (section 15, part G) and the decisions it
  needs. A decision marked *provisional* is a go to try it in the named iteration, not to
  rely on it. Decisions marked *open* are not on the ballot. A go says that the reviewer
  knows of nothing that should stop the work. It starts nothing: the owner starts each
  iteration.
- **A conditional go is one of two things.** "Go, once the text is changed" is a BLOCK
  until it is changed. "Go, and watch for this" is a dissent recorded.
- **When work starts.** Per stream: when no BLOCK stands on the decisions its first
  iterations need. A BLOCK names the iterations it holds; the others start. Dissent holds
  nothing up; it is kept and looked at again when its named observation exists.
- **After corrections.** Only the decisions that a BLOCK changed come back, with one
  question: is the objection met, and did the correction break anything beside it? A
  reviewer's other answers stand.
- **When rounds on the whole design end.** After this one, unless it changes a planned
  experiment, a boundary between parts, a rule of evidence or the isolation guarantee.
  After that, what goes to reviewers is an iteration's record and data.
- **A bare GO is a complete answer.** Nobody is asked to find something. Seven goes are an
  agreement to proceed, not seven independent checks: reviewers can share a source and a
  mistake, which is why a fact here is graded by what was done and not by who agreed.

A statement here that is false against a source you can check is always welcome, ballot or
not; the fact register (14.2) gives the command behind each fact.

## Contents

- Why the design is what it is: the line of thought (read this first)

1. Background: the evidence, and what exists upstream
2. What is claimed, what is not, and the rules of conduct
3. The records: scenario, observation, finding, defect, prevention
4. The properties (the oracles)
5. Contracts: a row first; normal and fault; three tables read from the sources
6. Scenarios and perturbations
7. Evidence: trace, witnesses, verdicts, coverage, replay
8. Components: roles, where the first adapter lives, what is reused, loosely coupled parts, isolation
9. Execution regimes
10. The plan: rules, work packages, independent streams and their iterations
11. From a finding to prevention and to upstream
12. The known defects against the design (acceptance matrix)
13. What the review rounds settled, and what was not taken
14. Risks, and the register of facts with their grades
15. The ballot: the design as numbered decisions
- Appendix A: the defect labels used
- Appendix B: glossary

## Why the design is what it is

The rules in this text are consequences. This section gives the line of thought they
follow from, and every numbered decision carries its own reason in a column beside it. Two
things follow from writing them that way. Where a case arises that no rule covers, it is
decided by the reason. And where a reason no longer holds, the rule is open again: a rule
is not kept for its own sake.

1. **What went wrong, and how it was found.** Four months of ordinary use of one laptop
   with three headsets produced about forty code defects. Most were not crashes. They were
   a wrong status, a missing reply, a state that never ended, silence where audio should
   be, nearly always around an interruption: a second request, a lost answer, a
   power-off, a restart. No detector reports these. They were found by people reading
   logs, and by a few tools built for one defect each and then put aside; one of those,
   an emulation of a controller that stops answering, found four defects in two days.
   **So** the suite looks where no detector looks (D1), and it begins by making those
   occasional tools systematic instead of inventing new ones (D32, D36).
2. **A test system deceives its makers more easily than the code under test does.** The
   main project had to retract claims that rested on a search's own filter, on one boot's
   count, on a deployment that had silently reverted. Its tests once reached the real
   machine and wrote a fabricated result. **So** a pass has to be witnessed (D6), facts
   are graded by what was done to establish them (D9), isolation is a tested capability
   and not an intention (D26, D27), and a task's pass is established by someone other than
   its implementer (D33).
3. **We know what is correct less well than we thought.** In the review rounds, clauses
   written here as documented turned out not to be in the documentation; the place where
   a reply can be observed was wrong on paper; one historical defect stood under the wrong
   procedure. **So** every clause carries the authority it really has, and a result
   against our own reading is a disagreement, never a violation (D4, D5); no deadline is
   asserted that no source gives (D16); and what a run showed is stored fact by fact, not
   as one word (D7, D8).
4. **We do not know whether the general method pays.** A tabulated or generated case may
   cost more than the hand-written test it replaces, and the one full contract
   written so far is at its fifth draft. **So** the work goes in iterations with one question,
   a prediction and a stop condition each (D31); every iteration leaves something useful
   alone (D3); the rival is always the best hand-written test (D23, D35); and nothing
   shared is built before a second use needs it (D20, D32).
5. **It has to stay cheap to change, and many must be able to work on it at once.** A
   program that grows as one piece ends with every fix needing knowledge of the whole, and
   cannot be split afterwards. The work here is to be given out as small, well-scoped
   tasks that can be done with modest effort and still be done well. **So** the suite is
   small parts with stated interfaces and their own tests (D17, D18), a part can be judged
   from what is next to it (D45, D46), interfaces mature before many build against them
   (D47), and the streams do not wait for each other (D30).
6. **What it is all for.** A fix, a test or a rule that reaches upstream and stays there.
   **So** whatever leaves is small and stands alone (D25), and for each kind of defect the
   first question is whether a change of interface would make it hard to write at all.

## 1. Background

### 1.1 The evidence

The work began with one laptop whose Bluetooth controller (a common USB part) stopped
answering during a hands-free call. Following that failure through the stack, over about
four months of ordinary use with three headsets, the project recorded about sixty-five
separate problems of all kinds; about forty of them are code defects in the kernel's
Bluetooth core and USB transport driver, in the BlueZ daemon, in the sound server and its
session policy, and in the desktop. (Both figures are the project's own counts and are to
be recounted in iteration H2 of section 10.) One kernel fix from this work is in mainline
and a second is accepted by the subsystem's maintainers; eleven BlueZ commits are in a
release; three backports of another author's kernel fix are in stable releases.

The failure that started the work is itself instructive. Its demonstrated practical cause
was a missing entry for the device in the USB transport driver's table, so that the
controller ran on its built-in firmware; with the entry (another author's upstream change)
the failure did not recur in 74 voice links. Which of the several things that entry
switches on is the cure was never isolated, and what the built-in firmware does wrong is
unknown.

Two properties of that evidence matter, and so does one limit.

- **Most were found by hand** (a person using the machine, then reading logs and
  captures), not by a test. **Not all:** four were found, and a fifth reproduced, within
  two days by an emulation the project built to explain one failure (the real transport
  driver against an emulated device that stops answering), and at least one by an outside
  reviewer reading source. So instruments of the kind proposed here have already found
  defects in this stack when pointed at one question. **Almost none of the defects is
  specific to the hardware.**
- **Most are not crashes from malformed input.** They are wrong behaviour around an
  interruption: a second request while the first is pending; an event between a command
  and its answer; an answer that never comes; an object used while it is being torn down;
  an error reported wrongly or to nobody; state that never returns to usable.
- **The limit:** forty findings from one increasingly practised investigation are not forty
  random samples. They show that existing verification missed these kinds; they do not
  show how many more exist, and they are biased toward one machine, one transport (USB),
  classic audio, and a cooperative user who sends no malformed packets.

### 1.2 What exists upstream

Inspected: the BlueZ tree and the kernel's Bluetooth tree of late November 2026, and the
sound server's (PipeWire's) tree for its tests. **Statements of absence hold for those
trees only.** Counts are by pattern matching on named files, good to a few per cent.

| what | fact |
|---|---|
| kernel testers (in the BlueZ tree) | about 1,000 hand-written cases in 13 programs, driving the real kernel through an emulated controller. The management-interface tester alone has about 530 cases, described by one data structure per case (operation, parameters, expected status, expected event, expected controller command) |
| the emulated controller | hooks before and after each command and before and after each event. A hook returning false before a command means the command is neither executed nor answered; after a command, that it is executed and its answer not sent; after an event, that the event is not sent. This is read for the default command path; for a command with a completion function of its own it is checked before a case relies on it (F-061). No hook keeps an answer and sends it later. The emulator can be asked for the controller's scan state, and not for the class of device it holds (F-071). Ten controller types in the emulator (one of them a withdrawn type), nine selectable by the testers |
| simulated time | with a user-mode kernel, logical time advances without waiting, and protocol timing under the test's control can be reproduced. CPU scheduling inside the kernel is not thereby controlled |
| functional suite (BlueZ tree) | several virtual machines, each with real kernel and daemon, joined by one emulated controller or by real controllers; 49 tests in thirteen modules. Machines are started lazily and reused between tests; a marker exists for known failures |
| whole-stack tests (PipeWire tree, revision of 2026-11-22) | seven tests on that environment: streaming for A2DP, LE Audio and hands-free; a restart of the Bluetooth daemon under a running client; two profile-switch tests. Six of the seven assert a recorded signal at the receiving machine; the restart test checks that the sound server and the session manager end cleanly, and nothing about connectivity or audio (F-081) |
| fuzzers | the kernel fuzzer (syzkaller) with Bluetooth descriptions; an academic state- and configuration-guided fuzzer for this host stack (FuzzBT, 2026). Their oracles are diagnostic: memory, lock, undefined-behaviour, hang and stall detectors. The academic fuzzer assumes a hostile controller; its paper does not mention the management interface. Neither has a semantic, recovery or data-plane oracle |
| instrumentation in the testers' kernel configuration | memory-error detector, lock prover. Not enabled there: leak detector, data-race detector, undefined-behaviour checker, fault injection, coverage |

The counts in this table that are not rows of the register (about 1,000 cases in 13 programs; about 530; 49 tests) come from an earlier inventory by pattern matching and were not re-derived at the revisions named (lead L-15). They are background; no decision on the ballot rests on them.

**Beside upstream: what this project already built, one defect at a time.** A few
hand-written tester cases (among them the upstream tests for the discovery race, and a
case in which the emulated controller never answers one command); an emulation of the USB
controller bound to the real transport driver over the network-USB mechanism (usbip) in a
virtual machine; an isolating instrument for its own test suite (8.4). Each was made for
the task of the day. None has a stated interface, an account of what it did not test, or a
schedule of re-runs. They are the seeds of section 10, not parts of a suite.

**Not found in those trees:**

- cases generated from a statement of what must hold;
- accounting of which commands, states, endings or failures are tested;
- failure from below: the testers check that bad input from above is refused and almost
  never make the controller refuse, stay silent or answer late. Of 21 management status
  codes, ten are expected by no test;
- endings: suspend appears in two of thirteen testers; death of the owning process and
  rfkill in none; controller removal only as the teardown after each test;
- configurations: of 29 controller-quirk flags the core reads, the virtual driver can set
  4; the USB transport driver is exercised by none of these testers;
- emulation of sniff mode, role switch and link policy (2 of 14 commands of that group).

So the instruments largely exist. Missing is a systematic way to decide what to test, to
generate it, to judge it by something stronger than the absence of a detector report, and
to account for what was not tested.

## 2. What is claimed, what is not, and the rules of conduct

**Claimed.** For *declared* procedures, configurations, perturbations and bounds, the suite
generates adverse histories, checks stated properties on them, and produces replayable
evidence of what was covered and of each violation.

**Not claimed.** That every member of a kind of defect is found. That the stack is covered.
That a clean run shows absence of defects. That nothing like this exists: we did not find,
in the trees named, a maintained suite combining bounded systematic interruption, semantic
and temporal properties, witnessed injection and recovery checks; that is all. "Exhaustive"
is said only of a finite, listed domain.

**Its own ground.** Behaviour that is wrong without a detector noticing: a wrong status, a
lost error, a stale state, no progress, no recovery; failure from the layer below; endings;
stories across layers. Finding crashes from malformed input is the fuzzers' ground and is
not rebuilt.

**Rules of conduct.** Each is one of the decisions of section 15, where its reason stands
beside it.

1. **Prevention before enumeration.** For each kind of defect, ask first whether a change
   of interface, type or ownership rule would make it hard to write.
2. **What the code does today is never the judge.** Existing behaviour may decide *where*
   to interrupt, never *what is correct*.
3. **A pass must be witnessed** (section 7). An injection that was armed and never fired
   proves nothing.
4. **Every iteration leaves something useful if the project stops there:** a native regression
   test, a static rule, an emulator feature, a table.
5. **Cost is measured,** ours and, as far as public data allows, the reviewers'.
6. **When a procedure does not fit the data, it gets a hand-written test.** The data
   language is not extended for special cases.
7. **Five kinds of evidence are never substituted for one another:** *normative* (why is
   this behaviour required?); *execution* (did the intended scenario happen?);
   *observation* (is what was collected enough for the assertion?); *causal* (did this
   condition produce the failure?); *value* (does the method deserve more investment?). A
   test can have perfect execution evidence and a wrong normative expectation.
8. **Everything is built in iterations, and every iteration works.** The first iteration
   of anything is something that already runs; each later one strengthens it (10.1).
9. **The suite is small parts, not a program** (8.3): each with a stated interface, its own
   tests and few dependencies, so that the cost of a change stays local.
10. **The work is divisible** (8.3, 10.2): a part can be understood, changed and verified
    from its own source, interface and tests, so that small tasks can be given to several
    implementers at once.
11. **Outside an authorised hardware experiment, a run changes nothing on the host and
    reaches nothing undeclared** (8.4). Isolation is a tested capability from the first
    iteration, not added after the first accident.
12. **A result against a clause that is only our reading is "agrees" or "disagrees", never
    "violated"** (5.3).

## 3. The records

Five kinds of record are kept apart. They relate many-to-many. Earlier versions blurred
them, and reviewers showed why that fails: a scenario has not broken anything; a finding
is not yet a diagnosed defect.

| record | holds | known when |
|---|---|---|
| **scenario** | the procedure; the property or properties it *targets*; the perturbation and where it acts; the boundary; the context; the bound it belongs to; versions | before it runs |
| **observation** | the trace; the witnesses; a result per property; the verdict | after it runs |
| **finding** | an observed violation of an established clause; its confidence; whether it replays | after a person or a rule has looked |
| **defect** | the diagnosed root cause; the facets below; the introducing and fixing commits where known | after diagnosis |
| **prevention** | what was done so that it does not recur (section 11) | after the fix |

**Facets of a finding or defect.** Independent; each may have one value, several, or
"unknown". No facet is a hierarchy.

| facet | values | it decides |
|---|---|---|
| **requirement violated** | usually one of the properties of section 4; "none of these" and "not evaluable" are legal | what to check for |
| **how it was detected** | a check of the suite; a detector report; a person | how far the finding can be trusted, and what else it may have missed |
| **mechanism** (optional, after diagnosis) | missing reference; premature destruction; reuse of a dying object; lost wake-up; missing completion; wrong translation between error domains; domain confusion; stale event applied; partial commit; missed notification; ... | the prevention to look for |
| **trigger** | second request; message lost, late, duplicated, reordered; error from below; ending (close, peer loss, power-off, removal, death of a process, rfkill); suspend and resume; restart of one party; resource exhaustion; edge value; malformed input; configuration; version change | the generation policy |
| **boundary and object** | air to controller; controller to transport; transport to kernel core; core to sockets and management interface; daemon to D-Bus clients; daemon to sound server; sound server to session policy and applications; disk to daemon. Objects: request, connection, channel, advertising set, transport, USB transfer, bond | the adapter, and the owner of a fix |
| **context** | controller capabilities and quirks; transport; kernel configuration; profile; number of clients, devices, adapters; versions | applicability |
| **reach** | who can cause it: a local unprivileged client; a paired peer; an unpaired peer in range; the controller or a USB device; only a privileged synthetic controller. Separately: does it occur in ordinary use | priority and the reporting route |
| **origin** | original; regression; backport without its dependency; fix-induced | the process remedy |

The properties of section 4 are what the suite checks; they are not a list every defect
must fit. Three kinds of thing are recorded apart: policy that works as designed and still
hurts the user (a gap in requirements, not a defect of code); wrong static data, such as
a missing device-table entry (classified by the facets like anything else, and found by
reading, not by running); defects in tests and tools (the suite's own quality).

**A defect classified, as an example.** `CO-02`: a new voice-link connect was handed a
link object that was being torn down. Property violated: lifetime, correlation, recovery.
Mechanism: reuse of a dying object. Trigger: a second request during an ending. Boundary
and object: kernel core; a connection that is the child of a data link. Reach: ordinary
use, local client. Origin: original.

## 4. The properties

A property is something that must hold of an execution. The list is what the suite
checks. A finding names the requirement it violates, which may be one of these or none of
them (section 3; D10): the founding defect, a missing table entry, is none.

| # | property | statement | what must be observable to check it |
|---|---|---|---|
| P1 | safety reports | no unexplained report from an enabled detector, and no kernel warning; the enabled detectors are recorded; expected messages of an injected failure are named narrowly | the detector was really active in this build and reached the code |
| P2 | terminal outcome | every accepted request reaches **at most one** terminal outcome; it is one the contract permits; its **shape** is right (event form, opcode, controller index, status, parameter length and content). A reply is *owed* only while the requester exists | the raw replies on the wire, not a client library's callback (7.1) |
| P3 | truthful success | each success indication's own promise holds. Acceptance and completion are different promises | the controller's real state (the emulator knows it), restricted to what *this* operation controls |
| P4 | liveness | every accepted finite procedure reaches a terminal outcome within its **contractual** deadline, under stated assumptions about the environment | a live observer through the deadline; the source of every timeout (4.1) |
| P5 | correlation | a completion affects only the request, requester and incarnation it belongs to | an identity that is really on the wire, or a scenario built so that no confusion is possible; otherwise "ambiguous" |
| P6 | conservation | what a scope acquired is released or handed to a named owner, after the allowed clean-up interval: pending requests, references, queued work, descriptors | a direct observation of the resource. Where there is none, only what shows from outside is claimed (4.2) |
| P7 | rollback | after a partial failure the state is one of: rolled back; committed; a *declared* degraded state | the states before and after, at the boundary |
| P8 | consistency relation | the states that two layers report satisfy a stated relation within a bound. Never plain equality: a data link up, a profile not yet connected and an audio node absent can all be right together | both reports, and the relation written down |
| P9 | containment | a failure of one client, device or adapter does not damage another, where the contract promises independence | a second, independent object under observation |
| P10 | recovery | once the prerequisites are restored, the procedure's probe succeeds within a bound, and again after repeated failure | the probe, run **before** any reset (4.3) |
| P11 | authorisation and confidentiality | a protected effect needs the right authority; protected data is not disclosed. Holds in every campaign, hostile input included | the actor's authority and what crossed the boundary |
| P12 | data plane | where a service is promised, a distinct known signal sent is that signal received at the far end, within a tolerance fit for the codec | an observation point at the far end, not a local buffer |

Detectors give evidence for P1 and parts of P6. They do not define correct.

**Relations between runs** (add then remove equals nothing; power off and on equals a
fresh start; an unrelated adapter changes nothing; a delay that crosses no deadline, timer
or ownership change alters no outcome) are not properties. They are a *way to get a
verdict* where no expected value is documented, and each needs its conditions of validity
stated.

### 4.1 Deadlines are of three kinds

| kind | meaning | exceeding it |
|---|---|---|
| contractual | a limit supported by a specification, the interface documentation or an agreed reading | is a liveness violation |
| observation budget | how long the experiment waits | calls for investigation, proves nothing |
| harness watchdog | wall-clock limit on the whole case; needed because a deadlocked simulation does not advance its own clock | makes the run non-passing and calls for diagnosis. *Fail* only if a contractual deadline was exceeded under a healthy observer; *harness error* only if the runner is shown at fault; otherwise *inconclusive*, with its reason |

For a timeout the trace must show **where it came from**: the kernel's own command timeout
(2 seconds at the inspected revision), not the tester's timer and not the client library's
(F-011). Otherwise that timeout path has not been established, and the result says so.
Which of the kernel's two sources produced the status is recorded only where an
observation tells them apart (F-028).

### 4.2 What cannot be observed is not asserted

A tester cannot read the kernel's list of pending management commands. So P6 for that list
is claimed only as far as it shows from outside (no further reply captured, which is evidence of
absence only with the completeness support of 7.1; the leak detector silent; a later
command accepted), until a tracepoint or test hook exists.

**Command credits are not a balance.** The controller announces in its answers how many
commands the host may send. A silent controller legitimately holds one. They are compared
with the emulator's own ledger, or not claimed.

### 4.3 Settled, reset and recovery

- **Settled** is defined per contract, not for the system: the terminal outcome was seen or
  is not owed; nothing of this request is outstanding at the adapter; and an observation
  interval after the outcome has passed, which catches a second reply or late damage.
  P4 is checked *while* waiting, not after.
- **Recovery is recorded in separate dimensions,** not as one grade: the least action
  shown to work (none; retry; reconnect; restart of a service; adapter reset; re-pairing;
  reboot or power removal); who started it; time to restored service; what else was
  disturbed (request, connection, profile, device, adapter, daemon, audio system, session);
  whether a person had to act. An automatic adapter reset can be worse than a manual
  reconnect of one device.
- **Reset is not recovery.** The probe runs first; the reset between cases comes last, and a
  failed reset invalidates the *next* case, not this one.

## 5. Contracts

### 5.1 Three layers: a row first, a document only by exception

| layer | holds | written |
|---|---|---|
| 1. shared definitions | the properties of section 4; the mapping table of failures from below (table B); the fault baseline (5.2) | once |
| 2. operation descriptor (a **row**) | the documented reply and statuses; one line saying what Success promises about the controller's real state; the recovery probe (table A) | per command |
| 3. procedure clauses (a **full contract**) | only what the first two cannot decide: state of the procedure's own, ownership, permitted orderings, legal histories (table C) | by exception |

Most commands need layers 1 and 2 only. A full contract is written where the general rules
would be wrong for a procedure **in either direction**: where they would raise a false
alarm, and where they would be too permissive and pass a defect in silence. The second is
the dangerous one, so the clauses are written before a run, not after an alarm. Ninety-three
long contracts, one per management command, would be the second implementation of the
stack that every reviewer warned against. How much layer 3 each new procedure needs is
measured (10.5); if it grows, the abstraction is failing even when no code changes.

### 5.2 Normal contract, fault contract, open clauses

A guarantee conditional on an assumption cannot be demanded once the assumption is broken
on purpose. So each contract, row or document, has three parts:

- **normal:** under behaviour of the environment that the specification permits, the
  functional outcome;
- **fault:** under each *declared* deviation, what must still hold. The baseline, common to
  all contracts: P1, at most one terminal outcome of the right shape (P2), no success for
  what did not happen (P3), an ending within a bound where a bound is established, or a
  declared failure (P4; without an established bound a wait is an observation budget), P5, P11, bounded
  resources, P9 where independence is promised, and P10 once the environment behaves again.
  Each applies where it is applicable and observable for the procedure, and an iteration
  says which of them it evaluates;
- **open:** clauses not established. They generate no correctness verdict; a scenario that
  depends on one ends *inconclusive* with that clause named.

**A clause is never written only so that a generated case has an expected answer.** A
contract may be partial; established theory of conformance testing allows a partial
specification, and so do we. Where no source settles what must hold, the clause is open.

### 5.3 Provenance, with authority

| mark | source | authority |
|---|---|---|
| `[spec]` | the Bluetooth specification | normative for the controller and the peer |
| `[doc]` | the documented interface (the management protocol, the D-Bus interface documents) | normative for the host |
| `[inv]` | a structural invariant: a count that must balance, a reply that must have one recipient | holds without a document |
| `[prop]` | our proposed reading; **draft until the maintainers confirm it**. (Written `[read]` until version 3.4. Renamed because the fact register grades a statement read in source as `read`, which is a different thing: a grade says how a fact is known, a mark says what authority a clause has) | none yet. A result against it is "agrees" or "disagrees with the proposed clause" |
| `[obs]` | what real hardware was seen to do | describes an environment; creates no duty for the host by itself |
| `[char]` | what the code does today | **none.** Listed so that a gap between the code and a normative clause is visible |

### 5.4 Table A: the rows of four management commands

Read from the management protocol documentation in the BlueZ tree. One general rule from
the same document applies to all: an invalid length or unknown command always yields a
Command Status (Unknown Command or Invalid Parameters), and an invalid controller index a
Command Status with Invalid Index.

| command | parameters, return | answer form `[doc]` | documented errors `[doc]` | Success promises `[prop]` |
|---|---|---|---|---|
| Set Powered `0x0005` | Powered (1), returns Current Settings (4) | Command Complete on success, **Command Status on failure** | Busy; Invalid Parameters; Invalid Index | the adapter is in the requested power state |
| Set Device Class `0x000E` | Major, Minor (2), returns Class of Device (3) | Command Complete on success, **Command Status on failure** | Busy; Not Supported; Invalid Parameters; Invalid Index | the controller holds the new class; if powered off, the reply carries zero and the value is programmed at power-on `[doc]` |
| Start Discovery `0x0023` | Address Type (1), returns Address Type (1) | Command Complete on success **or failure** | Busy; Not Supported; Invalid Parameters; Not Powered; Invalid Index | a discovery of that type is running |
| Stop Discovery `0x0024` | Address Type (1), returns Address Type (1) | Command Complete on success **or failure** | Rejected; Invalid Parameters; Invalid Index | the inquiry and scan *of this discovery* have ended |

Two things can be read off, and we would like both checked.

1. **The answer form on failure differs** between the first two and the last two. A general
   property "a failed command is answered by a Command Complete with the documented
   parameter length" would be wrong for Set Powered and Set Device Class. The row is
   needed.
   **And one row is already known to disagree with the code** (F-027): for Set Device
   Class the kernel answers a failure of its queued operation with a Command Complete
   (the error status and three bytes of class); only immediate rejections use Command
   Status. The row records what the documentation says. The disagreement is a result
   (candidate DD-0001, section 11), not a reason to change the row.
2. **No row lists a status for a failure from below.** None of the four documents Timeout,
   Failed or No Resources. What a client should receive when the controller refuses or is
   silent is therefore undocumented per command. That gap is what table B addresses.

### 5.5 Table B: failure from below, and what the client may be told (a proposal)

This table must be independent of the kernel's own, or the defect `BT-21` (a timeout
reported as "Authentication Failed") would be judged by the code it is in. **It is our
reading, and has no authority until the maintainers agree to a row.** A status that differs
from it is reported as "disagrees with the proposed mapping", never as a violation (5.3).

Its basis: the protocol documentation defines 21 status **names** and no definitions; a
separate BlueZ guide to reading traces gives diagnostic meanings (F-010): Failed, "Generic
failure; check HCI events for root cause"; Authentication Failed, "Pairing or
authentication procedure failed"; Timeout, "Operation timed out". That is diagnostic text,
not a rule for which status a command must return; it supports the first row and does not
make it binding.

| what happened below | proposed status | generic fallback, provisionally tolerated | clearly at odds with the cause |
|---|---|---|---|
| the controller never answered and a kernel timeout ended the wait | Timeout | Failed | Success; Authentication Failed; any status naming a cause that did not occur |
| the controller refused: command disallowed, or busy | Busy; Rejected | Failed | Success, **unless the requested effect is in fact in place** (precedence, below) |
| the controller refused: invalid or unsupported parameters or feature | Invalid Parameters; Not Supported | Failed | Success |
| the controller reported a hardware failure or an unspecified error | Failed | — | Success |
| memory could not be allocated on the host | No Resources | Failed | Success |
| the adapter was powered off while the command was pending | Not Powered; Cancelled | Failed | Success, unless the documented effect is in fact in place |
| rfkill | RFKilled | — | Success, unless the request was to switch off what is already off |

**"Failed" is not a universal escape.** Where a precise status exists and the cause is
known, tolerating the generic one makes the table a weaker judge than an exact-status
test. Whether Failed is acceptable in the first row is exactly a question for the
maintainers; the table records it as tolerated *provisionally*.

**Precedence.** A clause of a procedure's own contract holds over this table. A lower-layer
refusal is not a higher-layer failure when what was asked for is already the case (clause
F5b of 5.6 is the example).

**What the kernel does today** `[char]`. It has two mappings, and they split **by path, not
by cause** (F-022, F-029). On the event path a controller status is looked up in a table,
and the controller's timeout statuses become Timeout. On the synchronous path a controller
status is first turned into an error number and then mapped again: there the controller's
own timeout statuses (0x08, 0x10) become Authentication Failed, as does the kernel's own
timeout; and a real authentication failure (0x05) becomes Failed. A timed-out command has
two possible sources of its error (the waiter's own timeout and the command timer's
cancellation, F-028); a client cannot tell them apart.

**A corrected status is itself a change a client can see.** A program may branch on the
old value, however wrong. Whether such a correction belongs in stable kernel releases is
disputed among the reviewers the main project consulted, with an upstream precedent on one
side.

### 5.6 Table C: one full contract, Stop Discovery

Full because discovery has its own state, can end on its own, and can be restarted while a
stop completes. Read from the management documentation, the specification and the
kernel's `stop_discovery`, its completion handler and the discovery state functions, at
the revisions of section 14.2. **Not run.**

**The operation.** The requester owns the *request* (its reply). It does not own the
discovery: the kernel checks the adapter's discovery state and type, not who started it
`[char]`. The Discovering event "can come and go multiple times between a Start Discovery
and a Stop Discovery" `[doc]`, so one "off" is not by itself the end of anything.

**Normal.**

| # | clause | mark |
|---|---|---|
| N1 | with a discovery of the given type running, the requester alive and the adapter present throughout: exactly one Command Complete, carrying the address type | `[doc]` `[inv]` |
| N2 | with none running: Command Complete, Rejected | that Rejected is a documented error: `[doc]`. That this condition gives this error is not in the document: `[char]`, and `[prop]` as a requirement |
| N3 | with one of another type running: Command Complete, Invalid Parameters | as N2 |
| N4 | on Success, the inquiry and the scan of this discovery have ended on the controller, and a Discovering "off" for this type has been or is delivered. Not "the controller is not scanning": the kernel re-evaluates passive scanning when a discovery stops `[char]` | `[prop]` |
| N5 | after Success, with the adapter still powered, no other discovery started meanwhile and no radio switch or removal: Start Discovery of the same type is accepted | `[prop]` |
| — | (not a clause) the document says nothing about the order of the Command Complete and the Discovering event. Silence is not permission: no order is asserted and none is required; see O6 | none |

**Fault.** None of these demands that discovery actually stops.

| # | deviation, and where it acts | must hold | mark |
|---|---|---|---|
| F1 | the controller refuses the stop command | exactly one Command Complete; a status that agrees with table B; not Success unless the requested effect is in place. Proposed, and open as O3: afterwards discovery is in a named state, running and stoppable, or stopped | `[inv]` for the single reply; `[prop]` for the rest |
| F2a | the stop command is lost before the controller executes it | a kernel timeout is witnessed (which of its two paths produced the status is recorded only where an observation tells them apart); then as F1 with table B's first row. Unless something else ended it, the controller still scans, so discovery should stay stoppable (proposed, O3) | `[inv]`; `[prop]`; today's status is `BT-21` |
| F2b | the controller executes the stop and its answer is lost | the reply as F2a; the state reported afterwards must not claim a discovery that can never be stopped | `[inv]` `[prop]` |
| F3 | the answer arrives after the timeout | no second Command Complete; nothing delivered to another request or socket; discovery is not left "stopping" for ever | `[inv]` `[prop]` |
| F4 | the answer is duplicated | as F3: no second Command Complete and no delivery elsewhere are invariants; what F3 expects of the state afterwards is proposed | `[inv]` `[prop]` |
| F5 | (**hostile**) an "inquiry complete" arrives while the stop's scan-disable is outstanding. In a Stop the Inquiry Cancel is sent before the scan-disable whenever an inquiry runs (F-030), so this event follows a successful cancel, which the specification excludes (F-040) | the fault baseline only: no detector report; at most one Command Complete; the recovery probe afterwards | `[spec]` for the illegality; `[inv]` |
| F5b | the inquiry ends on its own while an Inquiry Cancel is outstanding, and the controller answers the cancel with "command disallowed" | the host must not report the disallowed cancel as a failure of the Stop; whether the whole Stop succeeds still depends on the scan-disable that follows | a real controller did this and the kernel has accepted it since 2020 `[char]`; that a controller *must* answer so is `[prop]`: the specification tells the host when to send a cancel and prescribes no answer to a late one |
| F6 | power-off while the stop is pending | requester alive: at most one Command Complete, of the documented shape `[inv]`. That one arrives is a liveness obligation without an established bound: a budget that runs out leaves the result inconclusive and is not a violation (proposed). Requester gone: no reply owed. Nothing left pending, as far as that shows from outside | `[inv]`, `[prop]`; `BT-8`'s kind |
| F7 | the requester closes its socket while the stop is pending | no reply is owed; no other socket receives its reply `[inv]`. That the request does not stay pending for ever is a liveness obligation without an established bound: proposed | `[inv]`, `[prop]` |

**Open.** No verdict is drawn from these.

| # | question | what the code does today `[char]` |
|---|---|---|
| O1 | a second Stop Discovery while the first is pending: which answer? | Rejected, because a discovery in the "stopping" state does not count as active |
| O2 | does closing the requester's socket stop the discovery? | no; socket release does not touch it, and a pending stop still runs |
| O3 | after a failed stop, must discovery be reported as running again? | yes if the inquiry or the active scan still runs, else stopped. **The upstream fix of 2026-11-02 that does this required the opposite when first posted** ("stopped" also after a failed stop) and changed during review (F-032): the reason this clause carries a date and stays open |
| O4 | which status should a timeout give? | Authentication Failed (table B proposes otherwise) |
| O5 | what bounds the whole procedure, as opposed to one command? | nothing documented; several commands may be sent in turn, each with its own timeout |
| O6 | is any order required between the Command Complete and the Discovering event? | state is changed before the reply is sent |
| O7 | must a controller answer "command disallowed" to a cancel that arrives after its inquiry ended, or may it answer "success"? | the kernel accepts the first as success when no inquiry is flagged; the second needs nothing special |

**What this contract is not about: the discovery race (`BT-9`).** Earlier versions made
that defect a clause here. It is not a Stop Discovery history. In the project's own
upstream test for it no Stop Discovery is sent: the kernel's scan timeout ends the
discovery, and an Inquiry Complete arrives between the scan-disable that the timeout sends
and its answer (F-068). It belongs to a contract for *a discovery that ends on its own*,
to be written when the management stream reaches discovery. The control for the present
contract is the fix of 2026-11-02 (F-024).

**The specification's words** (Core 7.0, HCI part, 7.1.2; F-040, F-041): the cancel
"should only be issued after … an HCI_Command_Status event has been received for the
Inquiry command, and before the HCI_Inquiry_Complete event occurs", and "No
HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process."

**After a command timeout the kernel itself sets the command credit count back to one**
(F-020). So "no credit lost" is not an equality with a baseline: the check is that command
flow resumes.

## 6. Scenarios and perturbations

### 6.1 A scenario

Stored fully materialised (the action list, not only a seed), and carrying the exact
revisions it was made with: the contract or row, the scenario format, the adapter, the
target revisions and configuration, the testbed profile, the reset recipe. The aim is a
reliable reconstruction of the test after anything changes, not bit-identical replay for
ever. The example is the first one the plan runs (iterations K1 and K2 of section 10; its step 6, reading the class back, comes with K3a, which adds the accessor).

```
scenario   mgmt.set-device-class / command lost / emulated controller / bound L1
targets    terminal outcome and its shape; truthful success; recovery
           (properties targeted, not yet violated)
actions    1 power on; open the monitor channel; note the requesting socket's cookie
           2 set device class (major, minor)
           3 drop "Write Class of Device" before the controller executes it
                [perturbation; acts: before execution; the hook's meaning read for this
                 command]
           4 wait: the observation budget is one kernel command timeout plus a margin
                [no deadline for the whole command is documented]
           5 observe for the post-terminal interval
           6 read the controller's class back from the emulator
                [needs a small accessor in the private copy: the emulator has no query
                 for it, F-071]
           7 recovery probe: set device class again, with the controller answering
reports    separately, each with its evidence and the authority of its clause:
           a  a kernel timeout was witnessed (its log line; which of the two paths, only
              if an observation tells them apart)
           b  the reply's status against table B        -> agrees | disagrees (proposed)
           c  the reply's form against table A          -> matches | differs  [doc]
           d  how many replies for this socket were captured on the monitor channel
              (one is expected). Each is evidence of an emission; that there was no
              other is not claimed from the monitor alone (F-013)
           e  the controller's class is unchanged; the probe succeeds
```

Expected from reading the source, and not yet observed: on the kernel as it is, (b)
disagrees (Authentication Failed) and (c) differs (a Command Complete where the document
says Command Status); with the one-line status fix, (b) agrees and (c) still differs.

### 6.2 Checkpoints are recorded, then named exactly

A checkpoint is a place where the adapter can observe and hold: a command arriving at the
emulated controller, an answer or event leaving it, a management request or reply, later a
D-Bus call or reply. The healthy case is run once on the revision under test; the commands
that reach the controller are recorded with opcode and occurrence; each recorded point
becomes a place to interrupt. This uses existing behaviour to decide where to cut, never
what is correct.

A healthy run shows only the healthy path. Checkpoints on error, retry and cancellation
paths do not appear in it. They are **declared** in a contract, or found by **recording
again after a single fault**: the points first reached on the path that the fault opened
are the candidates for a second fault (10.6). And a recorded checkpoint is
then **named exactly** in the scenario (opcode, occurrence), so that the scenario does not
depend on the recording.

Checkpoints are **labels, not an order**. A required order between two observations is a
separate clause of a contract. They are also **not every step of the implementation**: the
interval between a lookup and taking a reference, or a work item against a timer, is
invisible at these boundaries and belongs to another regime (section 9). **And a recording
sees only what crosses the recorded boundary:** a state change that produces no controller
traffic (an upstream fix of 2026 concerns exactly such a change of an advertising instance)
has no checkpoint there. That is a known blind spot of this choice, and one reason a
second technique is measured beside it (stream Q of section 10).

### 6.3 Perturbations

**A perturbation says where it acts.** For a command sent to the controller there are four
places, and they are different faults:

| acts | name | controller state | what the host sees |
|---|---|---|---|
| before the controller executes the command | command lost | unchanged | silence |
| before execution, released later | command delayed | changes late | a late answer |
| after execution, before the answer is sent | answer lost | **changed** | silence |
| after execution, answer released later | answer delayed | **changed** | a late answer |

"Command lost" and "answer lost" give the same host trace and opposite controller states,
and so different duties of rollback and different truthful outcomes.

**Timing and content are separate axes.** An answer has a content (success; a refusal with
a status the command may carry; a status it may not) and a time (at once; before the
deadline; after it; after cancellation). "Just before the deadline" does not mean
"success", and which side of the deadline won is witnessed at the target, not assumed from
when the adapter released the packet.

**The vocabulary,** extensible, grouped by generation policy:

| policy | perturbations |
|---|---|
| failure | refusal with a chosen status; command lost; answer lost; transport error; allocation failure at a witnessed site |
| timing | command or answer delayed to before or after a deadline, or to after cancellation |
| ending | close; peer loss; power-off; controller removal; death of a process; rfkill |
| interleaving | a second operation, or a spontaneous legal event, at a checkpoint |
| duplication and disorder | an answer or event twice; out of order; for an unknown object |
| restart | of the daemon, the sound server, the controller |
| configuration | a quirk; a controller generation; a kernel line |

**Holds are queued and released, never slept.** A hook that blocks can manufacture the
hang it is meant to find. (The existing tester's one delay hook does sleep.) Of the four
places above, the existing hooks give "command lost" and "answer lost" for commands on the
emulator's default path (F-061); **what a hook means is read per command before a case
relies on it**, since a command with a completion step of its own behaves differently. The
two "delayed" places need an answer kept and sent later, which nothing does today; whether
that can be had without an emulator change is iteration K3b of section 10.

### 6.4 Campaigns classify whole histories

| campaign | the history is | functional outcome demanded |
|---|---|---|
| valid | one the specification permits: every perturbation is a legal move of the controller or peer, which then answers consistently with it | the normal contract, or the fault contract for a legal failure |
| known deviation | one a real device was seen to produce `[obs]` | the fault contract; a tolerated deviation only if recorded as such |
| hostile | not permitted by the specification | none |

All three share the fault baseline of 5.2, including authorisation and containment: a
malformed message does not suspend them, and must not cause an endless wait, unbounded
growth or a retry storm. What is classified is the **realised history**, including the
controller's state and its later answers, not the way it was produced: an injected event
can reproduce a legal history, and a move made through a controller model can be illegal
if the model is wrong. Specification legality, real-world observation and the actor's authority are
separate facts about a history and are recorded separately.

Security and scale are campaigns over the same scenarios (an attacker model chooses the
perturbations; a long run repeats them), not parts of the model.

### 6.5 Bounds have finite domains

Every result names its bound, and a bound lists its domains: which statuses, which delays
(for example "one tick before and after each recorded deadline"), which occurrences of a
checkpoint, which configurations.

- **L1:** every single applicable perturbation at every recorded checkpoint of a procedure.
- **L2:** pairs of perturbations around one shared resource, chosen from the dependency
  between objects (the same connection; one adapter's command queue; one USB alternate
  setting), not from all pairs of operations.
- **beyond:** random, with the seed and the materialised actions kept.

**A configuration switch is not always one factor.** The driver flag that cured this
project's founding failure sets six behaviours at once, one of them the quirk that exposes
the discovery race (`BT-9`). That race arises when a discovery ends on its own, and is not a
history of contract 5.6 (F-068). Real devices get their quirks in such bundles.
Configurations are therefore enumerated as the bundles that device entries really set,
plus single quirks where the virtual driver can set one alone; a combination that no
device entry produces is marked as artificial in the result.

### 6.6 One representation, an adapter per boundary

There is one representation of scenario, trace and verdict. There is not one engine. Each
boundary has an adapter that reaches a checkpoint and applies a perturbation in its own
way, and **declares what it can do**:

| boundary | adapter | example of "answer lost" |
|---|---|---|
| controller to kernel | hooks of the emulated controller, simulated time | the event is swallowed after the command ran |
| inside the kernel | fault injection; test-only checkpoints; several CPUs | not expressible; a different vocabulary applies |
| daemon and its clients | D-Bus calls and process signals | a reply is withheld |
| USB transport | an emulated USB device | a transfer completes on the device and its completion is dropped |
| hardware | power and radio control of a real device | the device is switched off after acting |

A scenario states an **intent** ("interrupt the stop while it is pending"); the adapter
reports how it **realised** it, or returns *unsupported by the adapter*. A scenario is
portable along one boundary only. Across boundaries what is shared is the evidence format
and the verdict vocabulary. Reduction of a failing case is also per adapter: shortening a
management sequence, a race reproducer and a hardware suspend failure are different
problems.

## 7. Evidence

### 7.1 The record

One record per event. The shared part is an **envelope** only; everything specific to a
boundary is in a payload whose form belongs to that boundary (8.3):

```
envelope   format version; source; sequence number local to the source; clock domain and
           time (may be absent); reference to the payload; health of the evidence as far
           as the collector can know it (complete | lossy | observer dead)
payload    for the management interface, for example: kind (request, reply, event,
           command, answer, injected, timeout, report); socket cookie; controller index;
           opcode; occurrence; raw bytes and length          each observed or inferred
```

- **A management reply has four different moments, and no observer shows all of them**
  (F-009, F-012, F-005, F-011): the kernel builds it; a copy is emitted on the monitor
  channel, carrying the requesting socket's cookie, whether or not delivery succeeds (and
  is missing if its own allocation failed, F-013); the
  requesting socket receives it; the client library hands it to a callback. A second
  control socket sees none of this. So a statement about a reply says which moment it is
  about. The monitor channel shows emission and the intended socket; the requesting
  socket's own receive shows receipt; the callback is the weakest, since the library can
  hand a stray reply to another pending request and can produce a Timeout by itself with
  no reply from the kernel.
- **Identity is what the protocol carries.** A reply names the controller and the opcode,
  and the monitor's cookie names the socket; nothing names the request. Two like requests
  outstanding on one socket cannot be told apart; a scenario uses separate sockets, or the
  result for correlation is *ambiguous*. A test-side label is never treated as an observed
  identity. A socket cannot ask for its cookie: it is read from the monitor's record of
  the socket's opening, which is replayed to a monitor when it opens (F-014).
- **Overlap is witnessed at the kernel.** An ordinary send on one handle of the client
  library waits while a request is pending; its no-wait send does not, and upstream's
  tester already overlaps requests with it (F-004, F-008). Whichever is used, the record
  must show both requests at the kernel before either answer, and, where the case is about
  two obligations outstanding at once, that both were accepted and not merely queued.
- **Absence is a finding only where completeness is supported.** That the observer was
  alive through the interval is necessary and not enough. The kernel allocates the
  monitor copy of a reply separately and without waiting: if that fails, the reply is
  still queued to its socket and no monitor record exists; and a monitor socket that
  cannot take a record loses it without notice (F-013). The observer's own sequence
  numbers cannot show a record it never received. So a captured record is evidence of an
  emission, and "no further reply" is reported as "no further record captured" unless
  there is evidence that the boundary at which the claim is made cannot lose the event
  silently under the conditions tested. Agreement between the monitor and the requesting
  socket's own receive corroborates the replies both saw; it does not show that there was
  no other, since both paths can lose the same reply. Otherwise the uniqueness of a reply
  is *not evaluated*.
- **Order is causal where known, by sequence number within a source, and never inferred
  from timestamps across sources.**

### 7.2 Witnesses

A case counts as having tested its target only with all that apply:

1. the precondition was reached;
2. the stimulus was realised: a normal run (the healthy control), an injected fault, a
   legal event, or an active mutation, and the witness says which;
3. the target was **exposed** to it (the held answer was really outstanding when the event
   went in; a kernel timeout really fired);
4. each targeted property was evaluated.

### 7.3 What is stored, and the verdict derived from it

**Stored for each run** are the results per property (agrees or passed; disagrees or
failed; not evaluated; not applicable; ambiguous), each with its evidence and with the
authority of the clause it was judged by, together with the witnesses and the health of
the evidence. One run can hold an established failure of a reply's form, a disagreement
with a merely proposed status, and a collector that died afterwards; all three are kept.

**A single verdict is computed from them for display** and is never the primary record:

| verdict | computed when |
|---|---|
| pass | all witnesses; every mandatory property passed against an established clause |
| fail | an **established** clause was violated, at any point of the run |
| inconclusive | observed, but not decidable; always with a reason: the clause is only proposed or open; observation missing; correlation ambiguous; record incomplete; the timeout's source unknown where it matters |
| unsupported | the target lacks the feature, or the adapter cannot apply the perturbation |
| invalid scenario | the generator produced something the model excludes |
| not reached | the precondition, checkpoint or exposure never happened, and nothing else failed |
| harness error | the runner, adapter or collector failed |

Rules that follow:

- **A violation seen before the intended checkpoint is a fail,** with no credit for the
  intended perturbation.
- **Evidence that fails later does not erase what was established before it;** it
  invalidates only what depended on it.
- **A violation present on the base and on the changed tree is still a result.** The
  difference between the two says what a change did; it does not erase what both show.
- **A watchdog expiry is never a pass.** It is a *fail* only when an established deadline
  was exceeded under a healthy observer; otherwise *inconclusive* or *harness error*.
- **One credible violation stands** even if replays pass.
- Only *pass* is green. The share of *inconclusive* and *not reached*, by reason, is
  reported with every result.

### 7.4 Coverage

Coverage and correctness are different measures: a failed case is still coverage. One cell
is row or contract x checkpoint x perturbation x context **x property**, and its state is a
position on this line, with the exits kept:

`discovered, applicable, supported by the adapter, generated, reached, stimulus realised,
target exposed, property evaluated`; then separately the result. Exits: `excluded` (with
reason), `not yet modelled`, `ambiguous`.

One passed check of a reply's form gives no credit to an unobserved conservation property.
There is no single percentage.

### 7.5 The suite tests itself

Each of these is required **before the capability it guards is relied on**, not all at
once:

- a missing checkpoint never yields pass;
- a stimulus that was not seen earns no coverage;
- a doubled management reply fed in at the observer's input is noticed (this tests the
  observer and claims nothing about the kernel; a controller answer sent twice is not a
  doubled management reply);
- a reply attributed to the wrong socket is noticed;
- a lost record, a truncated capture or an overflow invalidates what depends on it, and is
  never taken for a complete record. A record the kernel never put on the monitor (F-013)
  cannot be noticed by the observer at all, which is why absence is claimed only with
  independent support (7.1);
- a run is never silently judged against another revision of its contract; a deliberate
  re-evaluation under a new revision is allowed, and is recorded as a new evaluation of
  the kept observation (D13);
- a detector that was not active earns no claim;
- a failed reset invalidates the next case; a result from the wrong fixture that looks
  plausible is rejected (the fixture marks its records);
- a reduced scenario keeps its failure;
- a violation seen before the intended checkpoint survives as a fail;
- two overlapping requests are both seen at the kernel before either answer;
- the verdict is read from the tester's output, never from the runner's exit status
  (upstream's runner can end with status 0 when the tester failed);
- the time at which a held answer was released is not taken for the time at which the
  target decided;
- the isolation's probes are each caught, and a clean control is not (8.4);
- the unmodified tester is run first on the same kernel and its failures recorded as the
  base.

## 8. Components

```
   hand-written, reviewed                       extracted by script
 +--------------------------+               +--------------------------+
 | B  ROWS AND CONTRACTS    |               | A  INVENTORIES           |
 |    (section 5)           |               |    commands, events,     |
 +------------+-------------+               |    codes, quirks         |
              |                             +------------+-------------+
              +----------------+-------------------------+
                               v
                 +---------------------------+
                 | C  SCENARIO GENERATOR     |  policy, bound, recorded checkpoints
                 +-------------+-------------+
                               v  materialised scenarios, versioned
        +----------------------+----------------------+
        |  D  ADAPTERS (one per boundary; each declares its capabilities)
        |     D1 controller boundary: existing management tester + emulated controller
        |     D2 daemon and sound server: the multi-machine environment
        |     D3 USB transport: an emulated USB device
        |     D4 hardware
        +----------------------+----------------------+
                               v  E  TRACE, with witnesses
                 +---------------------------+
                 | F  PROPERTY MONITORS      |  one small monitor per property
                 +-------------+-------------+
                               v  verdict + result per property
     +-------------------+-----+-----------------+--------------------+
     v                   v                       v                    v
 G REPLAY, REDUCE   H COVERAGE CELLS       I REGISTER            J PREVENTION RECORD
 (per adapter)                             of findings           fix, test, rule, interface
     |                                                                |
     +------> native regression test, in the upstream project's form <+
                               ^
                               |  every confirmed kind of defect also feeds back into
                               +--B (a new clause), C (a new policy), F (a new monitor)

 K  STATIC SIDE, independent of the rest: sibling search; a type-domain checker experiment.
```

The diagram shows **roles and the flow of data**. It is not the unit of construction and
not a list of things to build: the suite is built as small parts cut out when needed
(8.3), and several of the letters above begin as one piece inside an existing tester.

### 8.1 Where the first adapter lives

**D1 is tried first as an extension of BlueZ's existing management tester,** in C, in a
private copy of that tree. That tester already describes each case as data and already
uses the emulator's hooks. The extension that is *expected* is: a perturbation descriptor
(what, where it acts, which recorded checkpoint), witness descriptors, and a postcondition
callback; but it is extracted from hand-written cases when a second procedure needs it,
not written ahead of them (rule 7 of 10.1). A
separate tester program is made only if this proves structurally wrong, and then the
reason is evidence. A scenario generator, if one is ever built, stays outside any upstream
tree. The checks of stream K live inside the tester, in the private copy (8.3; D23); what
leaves for upstream is the small native test.

**Two products, kept apart.** The discovery framework may be heavy and private. What goes
upstream is small and stands alone: a fix; a native regression test that does not need the
generator to exist; where useful to them, an emulator feature or a static rule.

**Emulator changes are put to the upstream list as a short design question before they are
written.** Every new perturbation may need an emulator feature reviewed by the same few
people who review the fixes; the emulator is a bottleneck to plan for. As read today, two
may be needed: the delayed perturbations of 6.3 (iteration K3b), and a query for the class
of device the emulator holds, which K3a needs and the emulator lacks (F-071). The second is
a few lines in the private copy, and is put to upstream only if a test that needs it goes
there.

**Delivery is the native test.** Upstream's own automation chooses testers by the files a
patch changes: a change to the management-interface sources runs the management tester
(and the mesh tester); a change to core files runs all testers; **a change to the
transport drivers runs none.** So a regression test in the management tester is run on
later patches to that code without any service of ours, which is delivery at review time;
for the transport driver no such channel exists today. Studies of static analysis
elsewhere report that findings shown at review time are acted on and findings handed over
later as a list mostly are not; we have not measured this for Bluetooth, and take it only
as a reason to prefer the small native test to a register of findings.

### 8.2 What is reused

Each is to be tried on one concrete need before the design depends on it. None has yet
been validated for the role proposed here. The last column says how each is known:
*read* (in its source or documentation, by us), *published* (its authors' statement, read
by us), *reported* (a reviewer's statement, not checked).

| need | existing thing | known limit | known how |
|---|---|---|---|
| D1 | BlueZ's management tester and emulated controller; simulated time (upstream reports 514 management cases in 83.6 s in a virtual machine, 42.6 s under a user-mode kernel with time travel; two other testers are *slower* that way) | protocol boundaries only | read; the timing published |
| command lost, answer lost | the emulator's four hook points | no kept-and-released answer | read |
| controller truth for P3 | the emulator's own state (its scan-state queries; the class it holds, for which it has no query yet, F-071) | per command | read |
| an independent view of management replies | the kernel's monitor channel, which carries a copy of a reply with the requesting socket's cookie, unless the copy could not be made or queued (F-013) | shows emission; not receipt, and not that nothing else was emitted | read |
| isolation of host-side tools | an established sandboxing tool or a rootless container; for the kernel under test, the virtual machine upstream's runner already starts | what each exposes depends on its configuration; to be qualified by the probes of 8.4 | reported |
| misbehaviour of a peer inside D1 | the emulated host the testers already use | to try | read |
| D2 | BlueZ's multi-machine functional environment (machines reused between tests); PipeWire's seven whole-stack tests on it | hand-written; no chosen interruption points | read |
| time shared between machines | BlueZ's documented arrangement in which the emulator keeps one calendar for user-mode guests and controller events | not tried with the sound server | reported |
| scripted peer; a peer that records received audio | Bumble, a Python Bluetooth host and virtual controller | each profile behaviour to be checked; the recorder is for the music profile only | reported |
| second controller model | RootCanal: classic and LE channels, abstracts link-layer negotiation | not radio fidelity | reported |
| controller on a simulated radio | Zephyr's controller with BabbleSim | depends on the protocol under test | reported |
| D3, as already used in this project | an emulated USB controller bound to the real transport driver over usbip, in a virtual machine, with the leak and memory-error detectors | built for one failure; what it can emulate beyond "stops answering at a chosen moment" is not written down; isochronous traffic not shown | in the project's records |
| D3, another arrangement | the kernel's Raw Gadget interface with its dummy host controller | **no isochronous transfers**, so not the voice path; a host controller's own power behaviour is not emulated | read |
| allocation failure | the kernel's per-task fault injection ("fail-nth") | misses work done in another task; the failure site must be witnessed | reported |
| timer or queued work inside freed memory | the kernel's debug-objects options | only for object types that are instrumented | reported |
| dynamic probes for an internal witness | the kernel's probe-event tracing | a probe can miss an inlined function and disturbs timing; each must be validated | reported |
| diagnostic finding from malformed input | syzkaller; FuzzBT | diagnostic oracles, not the properties of section 4 | read; published |
| sibling search | Coccinelle (shapes), Smatch (value flow), Sparse (types) | long data flow; every hit is a candidate until reviewed | reported |
| typed status codes | the block layer's restricted-integer status type, as precedent | catches domain confusion, not a wrong mapping | read |
| sequence generation and reduction | a property-testing library with rule-based state machines | needs a reliable reset; not yet shown to drive an asynchronous fixture | reported |
| quirk combinations; event orders | constrained covering arrays; sequence covering arrays | impossible combinations must be excluded; pairwise is not completeness; device flags are bundles (6.5) | reported |
| clauses already written by the standards body | its qualification test material | Linux-specific recovery is not in it; access not checked | reported |
| a second implementation for differential runs | Bumble, Zephyr, Android's stack | later; a disagreement is a thing to investigate, not a verdict | reported |
| result export | the kernel's test-result protocol | richer verdicts must be mapped down | reported |
| in-kernel mapping test | the Bluetooth subsystem's own self-test file (today: cryptographic vectors only) | to try, for table B; it cannot see a timeout or an event | read |

**Precedents, for method and not for numbers.** Four published projects are the nearest
relatives, and each gave one rule used here. *Recovery testing by failure injection with
short declarative checks* (cloud storage systems): generator and checks apart, checks of a
few lines, and a first failure exposing paths the healthy run never shows. *Packet scripts
for the network stack:* one script is one scenario, with no loops, conditions or variables,
and each script is valuable alone. *Conformance testing with observable silence:* a
specification may be partial, and silence is an observation only under a stated deadline
and a healthy observer. *Bounded crash testing of file systems:* bounds derived from a
study of past bugs before anything was generated. Their reported results are their
authors'; none is used here as a forecast for Bluetooth.

### 8.3 Parts: small, separately tested, loosely coupled

**The intention** (the project owner's, restated on 2026-12-07 after the reviews). What is
to be prevented is the way a monolithic system grows: every part tends to acquire a
dependency on every other, the number of relations grows with the square of the number of
parts, and a change or a fix anywhere becomes expensive because nothing can be touched
without touching the rest. Such a system can reach the point where every fix costs weeks,
and where a later attempt to split it fails because the parts can no longer be told apart.
The model to follow is the opposite one, a distribution's packages: each has its own
development cycle, its own tests, a few direct dependencies and a few direct users, and
lives in that small neighbourhood without knowing the rest.

A tree in which each part uses two others and has one user is the ideal form of this, and
it is an ideal: it gives strictly linear growth and is not reachable in practice. It is
kept as the direction. A design in which every part relies on a *limited* number of others
is already a great deal better than one in which that number grows with the system.

So the suite is small parts, each with a stated interface, its own tests and its own
version, each depending on few others. The isolation is the plainest example: a part with
one job, used by every stream, and with tests of its own that show the isolation holds.

**A second requirement, stated by the owner on 2026-12-07: development locality.** The
suite is to be built by several implementers at once, each given a small, well-defined
task. So an implementer must be able to understand, change and verify a part from its own
source, its interface, its tests and the interfaces of what it declares it uses, without
knowing the rest of the suite. A task that turns out to need knowledge of unrelated parts
is evidence of a fault in the decomposition or in the task. Low coupling is therefore not
only a maintenance property: it sets how much of the work can go on in parallel.

**What the small tasks are for.** Each task is to be small, well shaped and well scoped,
so that it can be done with modest effort and little context and still be done well. The
quality is to come from the card (pinned inputs, the files it may touch, an acceptance
test that exists beforehand and is run by someone else) and not from the implementer
knowing the whole suite. What counts is the cost of an accepted task, with failed
attempts, checking and integration included, not the cost of writing it.

**What makes packages independent, on a closer look.** Not that they have few dependencies
(a distribution's base library is used by nearly everything) but three things: a stable,
versioned interface; tests at the package's own boundary; and a build in a clean
environment, where a dependency that was not declared is simply not there and the build
fails. A split of a monolith fails where the dependencies are implicit, because there is
no interface to cut along. The third of these is what the rules below take over (rule 5a),
and it is the same mechanism as the isolation: one testbed serves both.

**What that buys, and what it does not.** If each part may depend directly on at most *k*
others, there are at most *k·n* declared dependencies. That is a bound on **declared
edges**, and nothing more. It does not bound how far a change travels (a chain of *n* parts
has *n*−1 edges and about *n*²/2 pairs in which one depends on the other), how many users
of a shared part must be re-tested after a change, or coupling that no declaration shows.
So the rules below limit coupling and aim at linear growth; they do not prove it. Whether
the aim is being met is measured, not assumed: at every iteration it is reported who uses
each shared part and how many users one change touched (rule 8). The reviewers' objection
was to a sentence of version 3.3 that claimed a proof, and to building the
machinery before the parts; it was not to the aim.

**Rules that are enforced.**

1. **No cycles.**
2. **No import across streams.** A stream's parts are used by that stream only, unless a
   part has been made shared (rule 6).
3. **A part is used only through its stated interface.**
4. **Each part has its own tests, which run without any user of the part,** and each test
   has been seen to fail once.
5. **Exact revisions are recorded for every run:** of each part, of everything pinned from
   outside (the upstream tester, a kernel), of the testbed, and of the contract a run was
   judged by. A version number says what is meant to be compatible; it does not say what
   ran. Below 1.0, and for every procedure contract, a user pins the exact revision. A
   corrected contract produces a new evaluation of the kept observation; the old result
   is not rewritten.

5a. **A part is built and tested seeing only what it declares.** Its tests run in the
   testbed with its declared inputs present and nothing else of the suite. An undeclared
   dependency then fails at once, instead of being found by a reviewer. (Required from the
   first part that is cut out; until then there is one piece per stream and nothing to
   hide from it.)

**Three levels of checking, not one.** A part's own tests; the tests of its direct users
when its interface changes; and, at intervals, runs across parts for what no part can show
alone (two parts can each pass their own tests and disagree about cancellation, order or
clocks). A part's own tests never stand in for the other two.

**Rules that are thresholds for a second look.**

6. **Three tiers.** *Private* to a stream. *Shared* by named streams: an ordinary versioned
   part with its users listed. *Base*: only what every stream needs. That two streams use
   something makes it shared, not base.
7. **A fourth direct dependency needs a written reason.** No wrapper is created to get
   under the number: a part with four clear dependencies is simpler than one with three
   and a facade.
8. **Reported at every iteration:** for each shared part, who uses it and how many users
   one change of its interface touched; every exception to rules 6 and 7.

**How stable an interface must be before many build against it.** Work is cheap to give
out in parallel, and a dozen implementations against a changing interface are a dozen
incompatible ones. So: an interface is *provisional* while its first user defines it, and
at most two parts build against it; it is a *candidate* once two different users have
exercised it; it is *stable*, and may be built against by many at once, when it has been
reviewed and has compatibility tests of its own. Parallel work inside a stream follows
this order; across streams the first wave shares almost nothing and needs no such gate.

**A part named in the design is not yet a part in the tree.** The design names
responsibilities and boundaries; a separately versioned, separately tested part exists
only once it has earned being cut out.

**When a part is cut out.** When it has an interface that can be tested alone, and a second
user or another real reason. Not before: no directory is made for a planned part, and no
manifest or checking script is written until there are parts to check (10.1, rule 7).
A stream's first working code is one piece.

**Two things are called "contract".** A *procedure contract* (section 5) says what the
Bluetooth stack owes its clients. A part's *interface* says what one part of the suite
offers another. Both are written with the first working version and revised later. A
procedure contract is identified by its exact revision, because a change to it can change
whether an unchanged trace counts as correct.

**What is expected to be base, and how little.**

| part | content | note |
|---|---|---|
| the vocabulary of properties and the form of a result | the names of the properties; per property: evaluated or not, agrees or not, by which clause and with what authority | checks themselves are not base |
| the fact register, the table of known defects | the fact register (14.2); the table of iteration H2 | data |

**The record envelope is not base to begin with.** Its fields are those of the record
(format version; source; a sequence number local to the source; clock domain and time,
which may be absent; a reference to a payload whose form belongs to the boundary; the
health of the evidence as far as the collector can know it) and no others. Socket,
controller index and opcode are fields of the management payload. The envelope starts
private to stream K, as the record its first reader writes. When a second stream writes a
trace it becomes a shared part of the streams that write traces, with those users listed.
It is base only if every stream comes to need it, which streams H and S do not today
(rule 6). It may be made stable (frozen) after three different streams have each written a trace,
and only through the gate every interface passes: reviewed, with compatibility tests of
its own (D47).

**What is deliberately not base.**

- **Checks ("monitors").** A check of a management reply's form, a check of a USB transfer
  and a check of an audio signal share a result form and nothing else. Each lives with the
  stream that needs it until a second stream needs the same check. In stream K the checks
  are written **inside the native tester**, and the exported trace is for audit; otherwise
  every check would exist twice, once in the hand-written rival and once outside it.
- **The observer, the perturber and the rig of one boundary.** In stream K they begin as
  one piece inside the existing tester, sharing its event loop, and are separated when
  there is a reason.
- **A way to run commands.** Each stream that needs one has its own small adapter to the
  upstream tool it drives (stream Q included); it does not borrow another stream's.

**A sketch of where parts would sit** (not a list of things to create):

| stream | begins as one piece containing | may later give up, as shared or base |
|---|---|---|
| K, management interface | a monitor-channel observer, hooks at the emulated controller, the checks, the cases; a status table and contracts as data | the observer's record payload; a check, when T or A needs the same one |
| T, USB transport | the emulation with both ends confined, its scenarios, its checks | — |
| A, audio | a signal check with its negative controls; the cases | — |
| Q, sequences | a set model, an adapter to the tester, the cases | — |
| S, static | rules and their hits | — |

**Where coupling hides although nothing declares it.** A fixture whose state one case
leaves for the next; the one upstream revision everything happens to run on; shared time;
a format one part writes "a little differently"; and above all **the testbed**, which every
stream runs in.

### 8.4 Isolation: a run changes nothing on the host and reaches nothing undeclared

**Why.** A suite that drives a kernel, a daemon and devices can damage the machine it runs
on, and can quietly test that machine in place of its fixture. The main project's own test
suite did both where an opt-in redirection was missing: one run closed a live trial and
wrote a fabricated results row; tests read the real system journal for weeks, and one
wrote twenty lines into it (F-117).

**The guarantee.** Outside an expressly authorised hardware experiment, running the suite

- makes no persistent change to the host's files, services or devices, except in one
  result directory named in advance;
- reaches no host resource that was not declared. Undeclared resources are **out of
  reach, not merely read-only**: reading the real journal invalidates an experiment as
  surely as writing to it;
- and where this cannot be set up, nothing runs. There is no unisolated fallback.

For a hardware experiment the device, the machine and the permitted actions are named in
its authorisation; "the owner agreed" is not a description of what may happen.

**Three different things.** *Protection:* the change cannot happen. Required. *Detection:*
an attempt is reported. Wanted; an overlay gives it only for writes that pass through it
and leave something behind. *Attribution:* which case did it. Nobody has it yet. A file
created and removed, a refused write, a request to a host daemon and a write through an
inherited descriptor leave nothing in an overlay's upper layer. The page no longer says
that writes are "captured".

**What the boundary has to hold against.** Each line is a probe that must be caught in
iteration X1, checked from outside the testbed. Every probe aims at a **disposable
stand-in** made for it (a marker file, a mock journal, a mock service, a mock device
node). No probe is pointed at a real file, service or device of the host, so a probe that
does leak costs little. The probes that exhaust memory, disk or processes need more care:
they run only under limits, also while they are being shown to work without
the candidate boundary. "Without the candidate" never means "on the bare host":

| route | protection needed |
|---|---|
| a write to a system path | host file systems out of reach or read-only under a disposable layer |
| an inherited writable descriptor; an inherited connected socket | every descriptor not declared is closed before anything of the suite starts |
| a host daemon's socket, by path or abstract | private run-time directories and a private network namespace; no system bus |
| a device node (the radio switch, a real controller, a virtual-controller node) | a minimal private device directory |
| a signal to a host process | a process namespace |
| mount changes that spread | private mount propagation |
| upstream's runner sharing a build directory writable with its guest when coverage is on (F-069) | that share points at disposable storage |
| a network the manifest declared | a fixture-only network; no route to host services |
| the transport seed's link. As recorded (F-118), both ends are already inside its guest: the emulated controller hands a socket pair to the guest's own virtual host controller, and there is no server and no host end. What would reach a host is the emulator started outside a guest | it stays inside; the emulator does not attach where the fixture's marker (last row) is absent |
| a child that outlives the run | the process tree is ended and checked from outside |
| a host-only marker file | unreadable from inside |
| exhausting memory, disk or processes | limits |
| the wrong fixture: a run that reaches something other than its intended fixture and still produces plausible output | the fixture identifies itself in the record (a per-run marker), and a result without it is rejected |

**Facts that help.** A Bluetooth socket can be created only in the initial network
namespace (F-031), so a fresh one cannot open the host's. That also makes the matching
probe a weak one: it passes in any fresh namespace and says nothing about a socket
inherited already open, which the descriptor probe covers. Upstream's virtual-machine
runner shares the host's root read-only (F-069).

**Two different things need a boundary.** The kernel under test, with the daemon and the
emulated controller, runs in a guest: a container would not do there, because containers
share the host's kernel. The host-side tools (starting guests, generating cases, judging
records, and the implementers' own work) need a sandbox of their own. For that, a proven
tool is preferred to a home-grown arrangement of namespaces, which has the least track
record and, in the main project, needed tightening more than once. What this suite
owns in either case is the probe suite: a small part with its own tests. There may be
several profiles (file-only work; one guest; several guests; an authorised device), each
qualified by the same probes. Nothing of the suite runs with the host's administrative
privilege; a set-up step that needs it is a separate, named action of the owner's and not
part of a run.

**The first profile** to be qualified is that virtual-machine runner with coverage off. It
protects against writes at the guest boundary; the guest can still read the host's files,
because its root is the host's root (F-069). The bare runner therefore fails the marker
probe by construction, and the profile to qualify is the runner inside an outer
confinement. Which confinement is the open question of mechanism, which is thereby on the
path of the first kernel iteration.

**Facts that do not.** In the user-mode-kernel path the guest is a host process and its
read-only root is its own setting (F-069): there the namespaces are the boundary, not the
guest. Unprivileged namespaces are restricted by default on some distributions; whether
the boundary can be built without privilege and without loosening the host's security
settings is what X1 finds out. If it cannot, the boundary is a virtual machine around the
whole run.

**The testbed is outside the dependency graph and inside the discipline.** It has a
version, its own tests (the probes above, and a clean control that must not trip) and a
stated list of what it protects, what it detects and what it does neither for. Every run
records the testbed profile it ran in: a change of testbed can change what a result means
without any part changing. A qualification belongs to one profile as launched. A change to
its launcher, mounts, privileges, guest configuration, network or fixtures withdraws it
until the probes have run again, and passing for one kind of work (file-only) says nothing
for another (a guest; the transport rig).

**What isolation does not cover.** A defect of a hypervisor or of the host kernel that lets
a guest out; and the hardware regime, which acts on a real machine by design.

## 9. Execution regimes

No single build finds everything, and detectors change timing. The regimes make separate
claims.

| regime | finds | gives up | when |
|---|---|---|---|
| deterministic: emulated controller, simulated time | protocol timing; P2, P3, P4, P10 at the controller boundary | real concurrency | stream K |
| several CPUs, race detector, lock prover | data races, lock order, waits under locks; the windows that boundaries cannot see | determinism | when iteration H2 shows the need |
| memory and lifetime: memory-error and leak detectors, debug objects, uninitialised-memory detector where the build supports it | P1, parts of P6 | speed. Each detector configuration is its own compatibility experiment | a sweep that may start at any time (10.6) |
| whole stack: daemon, sound server, session policy, peer | P8, P12, policy conflicts | isolation of the cause | **stream A** (section 10), independent of the others |
| transport and hardware | the real driver, real suspend, firmware | repeatability | stream T for the transport; hardware only when a defect needs it |
| compatibility: chosen kernel lines and daemon versions, by commit | contracts that hold on one line and not another | breadth per run | with the controls of 10.4 |

## 10. The plan

The suite is not built in one piece. It is built as **several independent streams**, each
advanced by **iterations** that start from something that already works, and each iteration
is cut into **work packages** small enough to give out in parallel.

Nothing in this section has been run by the suite, because no part of the suite exists. The
seeds named in each stream exist and run today; the two iterations marked done are reading.

### 10.1 Rules

**Of an iteration.**

1. **A stream starts from working behaviour.** For most streams a seed exists today: an
   upstream tester, a hand-written case of this project, an emulation built for one
   defect. A seed is typically *occasional*: built for one purpose, with no stated
   interface, no account of what it did not test, and not re-run on new trees. **Seeds are
   history, not iterations of the suite:** nothing is run for this suite before
   the profile it runs in has passed the probes of iteration X1. (X1's own probes run
   earlier, against stand-ins, in a disposable environment that shares nothing with the
   host: see the cards below.)
2. **Each iteration adds one strengthening and ends with something that works.** "Works"
   is required at the accepted end of an iteration, with the previous working revision
   kept; work in between may be broken. A new component starts with its smallest
   executable form and one test.
3. **What "systematic" adds to a seed, in the order it is usually added:** a stated
   interface and its own tests; witnesses, so that a pass means something; a declared
   domain that is enumerated within a bound; an account of what was reached, exposed and
   evaluated; re-runs on new revisions. A seed with none of these can still find a defect,
   and several did. It cannot say what it did not look at.
4. **One open question per iteration:** the one whose answer would change the most of what
   follows in that stream. An iteration found to hold two is split.
5. **Written and dated before the run:** the prediction, what counts as acceptance, and the
   condition under which something is dropped or narrowed. A prediction that cannot fail
   is not one.
6. **Five possible endings:** advance; repair the experiment; narrow the abstraction; prefer
   the simpler method; or *could not be made trustworthy within the declared allowance: no
   conclusion about the target, and this approach is suspended or replaced.* A broken
   fixture or a dead observer is "repair"; repair that outruns its allowance is the fifth
   ending, and counts as evidence about the practicality of the approach.
7. **No general machinery ahead of its second use; the minimum interface for independent
   work when it is needed.** The first case of anything is hand-written inside its own
   stream. What two pieces of work need to agree on in order to proceed apart is agreed
   first and kept as small as it can be; general implementation behind it is extracted
   when repeated use justifies it. That includes the component machinery itself
   (8.3): no checker, manifest or directory is made before something needs it.
8. **Something stands alone at the end:** a native test in upstream's form, a static rule,
   an emulator hook, a corrected contract clause, a reproducer, or a negative result
   written down.
9. **The design changes only through the registers.** A new fact enters the fact register (14.2) at its
   grade; an answered question is closed under "Open questions" with the iteration that
   answered it; only then is the design, a contract or an interface edited, and the edit
   names the entry.
10. **What the code does today is never the judge.** And a table that is only our reading
    is not one either: a result against it is "agrees" or "disagrees with the proposed
    mapping", not "passed" or "violated".
11. **A violation present on the base and on the changed tree is still a result.** The
    difference between them identifies a regression or a fix; it does not erase what both
    show.
12. **Review follows results.** A finished iteration's record and data go to two outside
    reviewers.

**Of streams.**

13. **Streams are independent in this sense:** each can build, run and check its parts
    against pinned versions without an unfinished part of another stream. Two things do
    need coordination and say so where they occur: a conclusion that compares streams or
    attributes a result to a historical defect, and a change to something shared.
14. **Streams share little, and say what.** The vocabulary of properties, the fact register
    and the table of known defects. The record envelope is not among them to begin with:
    it is private to stream K, and becomes shared when a second stream writes a trace. Checks ("monitors") are
    *not* shared until a second stream needs the same check (8.3).
15. **A stream may stop** without breaking another stream's working parts. It may leave a
    comparative question unanswered.
16. **Every run names the testbed it ran in** and the exact revisions of everything it
    used, including the contract it was judged by.

**Cost comparisons** record shared investigation time once and each method's time apart.
Whichever of two methods is written second has learned from the first, so the order is
reversed on the next comparable procedure before any general claim; one pair is an
observation.

**The record of an iteration** is one page: the question, and which open question it
closes; what is known (rows of the fact register); the rival answers; the experiment
(component versions, fixture, revisions, what is injected and where, what is observed and
by what); prediction, acceptance and stop condition; then the result (data, which ending,
what was left standing, hours), and what the result does not show.

### 10.2 Work packages: how an iteration is split so that several can work at once

An iteration answers one question. The work in it is cut into **work packages**, each small
enough to hand to one implementer and to check without discussion. This is what makes the
streams, and the work inside a stream, parallel in practice.

**One package is one card:**

| field | content |
|---|---|
| id, iteration | for example K1-b |
| goal | one sentence, naming the one thing that exists afterwards |
| inputs | exact revisions of everything it builds on; the facts it may rely on, by id |
| may touch | the files it may change, **by name**; everything else is read-only to it, and a change found outside it fails the package. New code goes into new files with a small call from the existing one. "Inside the tester" is not a file list: upstream's management tester is one source file of 16,801 lines (F-072), and every card that names it whole overlaps every other |
| interface | what it must offer, or which existing interface it must meet |
| acceptance | criteria that **exist before the work starts** and are **checked by someone other than the implementer, outside the implementer's reach**: a pass reported by the one who did the work is not a pass. *For a package that creates or changes executable behaviour:* a test that fails before and passes after, runs inside the testbed and is read whole. *For a package that reads, measures, reproduces or qualifies* (K1-a, H2, X1-c, T1): that the stated procedure was followed and the evidence supports the conclusion, whatever the conclusion is. "It cannot be qualified" and "it does not reproduce" are acceptable results, and nobody is to manufacture a failure in order to turn it green |
| out of scope | what it must not do, however convenient |
| stop | the condition under which it returns the question instead of an answer |
| size | about a day; a card that grows past that is split |

**What is never handed out as a package:** what a clause requires, with what authority, and
how a result is judged. Those are the suite's judgements; they are decided by its owner
with outside review, and a package receives them as inputs. A package builds an observer;
it does not decide what the observation means.

**An implementer's own edits are not a run.** The isolation guarantee is about what a run
of the suite may reach. An implementer changes source in a workspace given for the task,
sees only what the card declares (D46), and hands the change over. Outside the
qualification payloads of X1 (its probes and a fixture program, against stand-ins),
nothing an implementer starts runs outside a qualified profile.

**Two packages may run at once** when neither's "may touch" overlaps the other's and neither
needs the other's unfinished output. Where two packages would each have to invent the same
interface, that interface gets one decision and one owner first: the minimum needed for
them to work apart, no more (8.3). The
first wave is parallel across streams, where almost nothing is shared: X1, then K1, T1,
A1, H2, S1 and Q1 side by side. Work that only reads (H2, the pattern of S1, the cards
marked "any") does not wait for X1; nothing that runs starts before the profile it runs in
has passed. A package that needs something not yet built takes it as a pinned stub, with
the stub's limits written on the card.

**No card for the record envelope.** In the sketch as first written a card K1-d defined the
envelope beside K1-b, and each needed the other's unfinished output; K1-c was listed beside
K1-b although it feeds K1-b's input. Now K1-b defines the smallest record it needs from one
pinned example, K1-c follows it, and an envelope is cut out when a second stream writes a
trace. Stream Q's adapter is a file or program of its own, so that K1 and Q1 do not meet in
the tester's source.

**The first cards, as a sketch** (none is started; each needs the owner's word):

| card | goal | acceptance | may run beside |
|---|---|---|---|
| X1-a | the probes as programs, one per route of the isolation table, each trying a real leak against a disposable stand-in. One convention for all of them, fixed on this card: exit status and one line of result. The probes that exhaust memory, disk or processes are written to run only under limits | each probe is shown to report "leaked" where the candidate boundary is absent, **in a disposable environment that shares nothing with the host** (for example a virtual machine with its own disk image and no shared directory), never on the host itself | X1-b |
| X1-b | a launch profile: upstream's virtual-machine runner with coverage off, **inside an outer confinement**, started without privilege. The bare runner shares the host's root with its guest (F-069), so it is known in advance to fail the marker probe; which outer confinement is the open question of mechanism (D28) | the profile starts, runs a fixture program that does nothing but write to the declared result directory, and that directory is written. No Bluetooth tester runs yet | X1-a |
| X1-c | the probes run inside the profile and judged from outside. Only after every probe is caught: one existing tester case in it, as the functional control | every probe caught; a clean control does not trip; then the tester case passes. "This candidate cannot be qualified" and "nothing was measured" are acceptable results of the card | after X1-a, X1-b |
| X1-d | the transport rig's launch profile (its guest, with the emulator inside it, F-118), qualified by the probes of X1-a in the same order as X1-b and X1-c. A card of its own, so that stream T does not wait behind the profile of streams K and Q (D36) | as X1-b and X1-c, for this profile | X1-b, X1-c; after X1-a |
| K1-a | the unmodified management tester run in the profile on the pinned kernel; its failures recorded as the base | the tester's own output is kept whole; the list of failing cases is reproducible on a second run | A1-a, and the first cards of the other streams |
| K1-b | a reader of the monitor channel, in a new file with a small call from the tester, recording each management reply with its socket cookie in a record of its own. Before it starts, the owner pins **one example record** (the envelope fields and the management payload this iteration needs), which is the whole interface. An input for this card: a socket cannot ask for its cookie; it is read from the monitor's record of the socket's opening, which is replayed to a monitor when it opens (F-014). A second input: the client library's debug output already logs each reply it receives, with its form and status, before matching it to a request (F-015), which gives a count of receipts at the requesting socket with no new code | on the existing silent-controller case the record shows the reply's form, status and cookie; with the reader's capture cut short, no result claims a complete record | after K1-a has recorded the base on the unmodified tree. Its code may be written meanwhile, in its own file; it is not built into the tree that gives the base |
| K1-c | the observer's sensitivity to a doubled reply: one labelled duplicate record fed in at the observer's input, with the point of insertion recorded. This shows that the observer notices a duplicate at that input and claims nothing about the kernel. A kernel that really emits two (a test hook or a mutant) is built only by an iteration that claims to detect that; a doubled controller answer is not one | the record shows two replies for one request, marked as inserted | **after K1-b:** it feeds the reader's input, which does not exist before |
| T1-a | **done by reading, 2026-12-07 (F-118):** both ends of the transport emulation's link run inside its guest, and there is no host end. What remains is the guard of the isolation table: the emulator does not attach where the fixture's marker is absent | — | — |
| A1-a | the inputs for the audio check. Muted, and unrelated nonzero content: files with their checksums. Wrong device, and stale content, cannot be shown by a file (two copies of one recording have one checksum, whatever their labels say): each is a **fixture record** that holds which receiver recorded it, established apart from the label, and an expected signal specific to the run or phase, together with the recorded samples | for the two files: each is what it says, by a check that does not use the audio stack. For the two fixture records: receiver and phase are shown by evidence that is not the label | the files: any. The fixture records need a qualified audio profile |

### 10.3 The streams and their iterations

Identifiers of the earlier step plan are given in brackets where an iteration continues one.

**Iteration X1: the testbed** (before any stream runs code; see section 8.4)

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| X1 | the main project's isolating instrument, and upstream's runner as read (F-069: root shared read-only, a coverage directory shared writable, the user-mode guest a host process) | a set of probes that *do* leak, each aimed at a disposable stand-in, each of which must be caught, checked from outside the testbed: a write to a system path; a file created and removed; an inherited writable descriptor; an inherited connected socket; a host daemon's socket, by path and abstract; a device node; a signal to a host process; the runner's writable share; a declared network; a child that outlives the run; a host-only marker that must be unreadable. Only after every probe is caught: one existing small tester run inside the profile | can an existing test run correctly while undeclared host resources stay out of reach, without privilege and without loosening the host's security settings? | a versioned testbed profile with its own tests; the list of what it protects, what it detects and what it does neither for | it cannot be built on the machine at hand (unprivileged namespaces are restricted on some distributions): the boundary becomes a virtual machine around the whole run. Never an unisolated run |

X1 does not build a general sandbox. It qualifies **the launch profile the next running
iteration will use**, and each further profile when a stream first needs it. The first
profile is upstream's virtual-machine runner with coverage off: there the guest boundary
already protects the host's files against writes (F-069). It does not stop the guest
*reading* the host's files: the guest's root is the host's root. So the bare runner is
known in advance to fail the host-only marker probe, and the first profile to qualify is
that runner inside an outer confinement; the open question of mechanism (D28) is therefore
on K1's path. (The disposable environment in which the probes are first shown to work is
itself a candidate for that confinement.) **The order inside X1:** the probes are shown to work in a disposable
environment that shares nothing with the host; the profile is shown to start, with a
fixture program; the probes run inside the profile and are judged from outside; only then
does a Bluetooth tester run in it. The qualification never runs a workload in a profile
that has not passed. The user-mode runner is not used until it
is confined from outside, because there the guest is a host process.

**No stream has priority over another.** Most discussion has been about stream K, because
its questions are the subtle ones. Stream T is the only one whose seed has already found
defects, so it is where "what does systematic use add to occasional use?" can be asked
most directly; it is not to wait behind K.

**Stream H: what is known** (base; no code beyond scripts)

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| H0 | the facts read at pinned revisions (**done**) [0a] | — | — | the fact register (14.2) | — |
| H1 | H0 | a command and its output for every row (**done** in the working copy; it found one wrong count) | are the facts re-derivable by someone else? | the evidence script | — |
| H2 | the project's issue register | the table of known defects: for each, the fewest operations, injected faults and actors it needs, whether it depends on scheduling, which layers; the boundary that could show it, with its qualification (emulated controller; several machines; transport emulation; the real device only); **how it was actually found** (in use; by an emulation; by reading) [0b] | what do the known defects imply for each stream's bound, and which instrument found what? | the defect table; provisional bounds, to be checked against defects found by others | read as a distribution, not by majority: a third of the defects needing one interruption is a reason to do single interruptions; many needing scheduling is a reason for the several-processor work, not for stream Q |
| H3 | — | **closed by reading, 2026-12-07** (F-068): the discovery race is not a history of the Stop Discovery contract; it arises when a discovery ends on its own through the kernel's scan timeout. Its contract ("a discovery that ends on its own") is to be written when stream K reaches discovery [0c] | — | the corrected classification of `BT-9` (F-068); `BT-9` removed from the contract of 5.6; a contract for a discovery that ends on its own, to be written when stream K reaches discovery | — |
| H4 | the academic fuzzer's published artefact | a bounded look, hours not days: what it can already do at the management interface, if anything | would any planned part duplicate it? | a row or two in the fact register (14.2) | — |

**Stream K: the management interface on an emulated controller**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| K0 | (history) upstream's management tester, with the project's hand-written cases in it: a controller that never answers a class-of-device write (fails on the base with "Authentication Failed", passes with the one-line fix; the other 526 cases unchanged), and the discovery-race tests | — | — | — | — |
| K1 | X1; K0's silent-controller case | first the **unmodified** tester on the same kernel in the testbed, its failures recorded as the base (the tester's output is read, not the runner's exit status). Then an observer on the **monitor channel** (F-009) around that one case, and the observer shown one **management** reply twice [1]: a labelled duplicate fed in at its input, which tests the observer and claims nothing about the kernel. (A controller answer sent twice is not a doubled management reply. A kernel that really emits two, by a test hook or a mutant, is built only when an iteration claims to detect that) | for one request, which of these does the observer establish, and for which socket (the cookie): *emitted by the kernel*; *received by the requesting socket*; *delivered to its callback*? Recorded on the way, not as further questions: the reply's form and its status; how many matching replies were captured, which is evidence of each emission and not of there having been no other (F-013); that the monitor's copy does not show receipt (F-012) and that a Timeout seen only in a callback may be the library's own (F-011); which of the two kernel timeout paths ran, **only where an observation tells them apart** (F-028), and otherwise just "the kernel reported this status while the controller was silent" | the observer, inside the existing tester; the fact register (14.2) rows raised from read to observed; the first record in the envelope format | the monitor channel cannot be read in the guest beside the tester: the observer moves to the requesting socket's receive, and "emitted" is no longer claimed |
| K2 | K1 | around the same case, **three results reported apart**: (a) a kernel timeout is witnessed; (b) the status *agrees or disagrees with the proposed mapping* (the table is ours until the maintainers agree to a row; section 5.5); (c) the reply's form against the documented one, which is expected to differ on the base **and** on the tree with the status fix (F-027, candidate DD-0001, section 11). One healthy run. One mutant chosen on purpose: Timeout changed to Failed, which the table accepts and the existing exact-status case rejects [2] | does reporting the three apart say anything the existing hand-written case does not, and can each be trusted without a person reading the log? | the status table as a file with its marks; the three checks, inside the tester | a person is still needed to tell a target failure from a failed injection: the witnesses are repaired before any second procedure |
| K3a | K2 | "command lost" against "answer lost" on the same fixture: the class-of-device write dropped before execution, then executed with its answer withheld; the controller's class read back from the emulator, through a small accessor added in the private copy, since the emulator has no query for it (F-071) [3] | the hooks' behaviour is known (F-061), so the question is the host's: after an answer is lost and the controller *has* changed, does what the host reports stay true? | the clause for "answer lost" observed or corrected, on the simplest command that has one | — |
| K3b | K3a, and only if a later case needs it | an answer kept and sent later | can that be done without stalling the emulator (F-062)? | a small proposal to upstream's emulator, or the finding that none is needed | it needs an emulator change: proposed upstream on its own; nothing else waits for it |
| K4 | K3a | an ending in place of a silence: power-off with a request pending (a broken and a fixed tree exist). The rival exists already as a data field of the tester (`force_power_off`, F-008), so this is a row against a row plus what K1 and K2 added [4] | does the shape of K2 hold for an ending, and what does each further situation cost? | the checks reused or not; a paired cost observation | the richer case verifies nothing the existing data field does not, at higher cost: extraction stops; K2 to K4 remain ordinary tests |
| K5 | K4 | a procedure of another completion form, **chosen by someone other than the author of the suite** from a written catalogue of the completion forms the management interface really has (not a form borrowed from the controller's protocol) [5] | does anything shared survive? Counted: new shared lines, new per-procedure lines, new *control flow* inside data (a declarative condition such as "only if powered" is not control flow; a callback, a loop or a branch on hidden state is) | the count, recorded first for the unchanged mechanism and then after any adaptation | the procedure needs its own control flow in the data: the row format is frozen and further procedures get hand-written tests on the shared observer |
| K6 | K5 | Stop Discovery with its contract; control: another author's fix of 2026-11-02 (F-024). The discovery race is **not** a control here (H3) | does the full contract judge anything that the shared checks and the row do not? | the contract at a pinned revision; cases | it judges nothing more: the full contract is kept as documentation and no further full contract is written without a case that needs one |

**Stream T: the USB transport**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| T0 | (history) the project's emulation of 2026-11-13: the real transport driver in a virtual machine, bound over usbip to an emulated controller that stops answering at a chosen resume. In two days it found four defects (three in the transport driver, one in the management interface) and reproduced a fifth with a deliberately widened window. It was built to explain one failure of one laptop, and was not run again as a suite | — | — | — | — |
| T1 | X1; T0 | the same scenarios made re-runnable on a current tree, **with both ends of the usbip link inside the testbed** (F-118: as recorded they already are, inside the guest; the guard is that the emulator does not attach outside its fixture), a base run, and a statement of what the emulated device can and cannot do | does it still reproduce what it reproduced, on which trees, without touching the host's USB stack? | the rig at its first version, with its own tests | both ends cannot be confined: the stream waits; it does not run with an end on the host. It cannot be made to run unattended: a reproducible assisted run is kept as it is |
| T2 | T1 | witnesses of exposure (the transfer really was pending; the resume really failed) and the named perturbations it supports | which of the transport defects were reached at their causal condition, and which only at their symptom? | the transport cases with their witnesses | — |
| T3 | T2 | enumeration within a bound: each perturbation at each recorded transfer of suspend and resume | what does systematic enumeration verify that the occasional scenarios did not, and at what cost? | situations verified, by kind; any violation | nothing further is *verified* (not: nothing new is *found*) at a cost above the hand-written scenarios: the bound and the result are published as they are |

**Stream A: audio through the whole stack**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| A0 | (history, read not run) the sound server's seven tests in its streaming test file: six assert that something nonzero was recorded at the receiving machine (F-083); the daemon-restart test checks that the sound server and session manager end cleanly and nothing about audio (F-081); the LE Audio switch test makes one switch because the switch back "does not complete" (F-084) [A1] | — | — | — | — |
| A1 | X1; A0 | one existing streaming test run four ways: muted; routed to the wrong device; with an unrelated nonzero signal at the receiver; with stale content. The last two are expected to pass the existing check (F-083). A healthy run with the expected signal is the positive control. What the sample check distinguishes (which files can show) and what the live fixture established (which receiver; which phase) are reported apart [A2] | what does the existing check establish, and can a check that knows its signal tell the four apart? | a signal check with its negative controls | the existing check passes where it should not: first judged against what that test claims to check; reported to its project only if it claims more than it does |
| A2 | A1 | a stream running *before* the daemon restart, and a stated rule for what may be done to reconnect; then a signal check after it [A3] | does audio return after a daemon restart, under that rule? | a change to an existing test, or a new one beside it | whether return is owed at all is not documented: the result is recorded against the stated rule, as an observation |
| A3 | A1 (not A2) | the ordinary story with nothing injected: music; an application opens the microphone and the headset changes to its voice profile; the application closes it; music must return. Automatic switching left **on** (the existing switch test turns it off). The policy's switch and restore delays pinned (F-082) and counted in the budget; a different tone per phase [A4] | does the story pass undisturbed? | one new functional test | the receiving side cannot be observed without a new peer: recorded as missing infrastructure; the story waits |
| — | A3 | (a first disturbance of the story is designed only when A3 stands) | — | — | — |

**Stream Q: sequences against a reference model**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| Q0 | (history) upstream's single-advertising-set test and the project's test for the hidden-instance defect: two fixed sequences, hand-written | — | — | — | — |
| Q1 | X1; Q0 | a mathematical set as the model; generated sequences of add, remove and list with sparse identifiers and re-adding; an existing property-testing tool; **a small adapter of this stream's own, in a file or program of its own** (it does not edit the tester's source, where stream K works). The tester registers its cases inside its own `main()` (F-072), so the adapter is more likely a sibling program built on upstream's shared tester and emulator code than a driver of the existing executable; which form works is part of Q1; the known defect and two mutants as controls [6] | does the model detect its controls and reduce them to sequences short enough to keep as native tests, compared with hand-written sequence tests of the same commands? | the model; reduced sequences exported as native tests | it detects neither the control nor a mutant: recorded, and not repeated for other families without a reason |

**Stream S: static search for siblings**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| S0 | two occasional finds: the project's search for device ids missing from the transport driver's table (the kind of omission behind the founding hang), and an outside reviewer's reading that found a negative error number passed as a status byte | — | — | — | — |
| S1 | S0 | one written pattern, run over the whole management source: an internal error number reaching a place that expects a protocol status. Its positive control is the known reversed-domain defect; legitimate uses are named beforehand as negatives | how many siblings has one known defect, and how many of the hits are deliberate? | the rule, the hits, each read | the rule misses its own positive control: the rule is wrong, not the code clean |

A stream that runs code starts when the profile it runs in is qualified. X1 qualifies the first one (one guest, for streams K and Q); the transport rig and the audio environment each have theirs qualified when first used. None needs an unfinished part of another. H2 informs
the bounds of K, T and Q; a stream may run against a provisional bound, and needs H2 only
to claim that its bound fits the known defects. Perturbations within K2 to K6 are finite:
none (the healthy control); refusal with each status the command may carry; command lost;
answer lost; power-off at each recorded checkpoint; one spontaneous legal event at each
recorded checkpoint. Properties checked there: safety reports; terminal outcome including
shape; truthful success against the emulator; liveness only where a deadline is
established, otherwise an observation budget and the recovery probe; correlation with two
sockets, by cookie; recovery with its probe. Not in these iterations: rollback, the
consistency relation, containment, authorisation, the data plane; a finding that belongs
to none of the checked properties is recorded as such, not forced into one.

**Each self-test of the suite is required before the capability it guards is relied on,**
not all of them in K1. Added to the list by the reviewers of version 3.3: a reply attributed
to the wrong socket is noticed; a truncated or overflowed capture is not taken for a
complete one; a record lost without notice does not yield a claim of absence; a run is
never silently judged against another revision of its contract (a deliberate
re-evaluation is allowed, and recorded as a new one); a detector that was not active earns
no claim; a result from the wrong fixture that looks plausible is rejected; the time at
which a held answer was released is not taken for the time at which the target decided.

### 10.4 Controls, the rival, and what a control may claim

| control | used in | why |
|---|---|---|
| `BT-21` (a kernel timeout error reported as "Authentication Failed"; on the synchronous path the controller's own timeout statuses too, F-029) | K1, K2 | the status table, which is *proposed*: a control for the observer and for telling results apart, not yet for a verdict of "violated". A hand-written tester case exists and is the rival. Its fix is the project's own candidate, not upstream |
| `BT-8` (commands pending at power-off answered "success" with an empty payload): broken and fixed revision | K4 | P2 shape, P3. Its fix is the project's own patch, in mainline |
| `BT-9` (a discovery that ends on its own stays marked as running when an "inquiry complete" arrives between the scan-disable of the kernel's scan timeout and its answer; F-068) | not in K6; with the contract for a discovery that ends on its own, when written | truthful state and the recovery probe; no deadline is established, so not liveness. **Its fix is another author's; the native upstream test for it is the project's**, and is the comparator for any generated case of that kind |
| an upstream fix by another author (2026-11-02: discovery stuck after a failed Stop Discovery), and the 2020 fix for a disallowed inquiry cancel | K6 | **external calibration controls**, the first being the main control of the Stop Discovery contract. Both were read while the contract was written, so neither is blind |
| two further upstream fixes by other authors (2026: pending state of advertising instances added without controller traffic; pending mesh work on cancel) | Q1 and later | candidates, noted and **not studied**, so that they can still serve |
| the transport defects found by the project's emulation, on trees before and after their fix candidates | T1 to T3 | the project's own; calibration only |
| **a blind control:** an upstream fix in these procedures | before any claim of sensitivity | **required for any claim beyond calibration.** Protocol: eligibility is written down before selection (the boundary, broken and fixed revisions obtainable, enough public information to run it, not used in designing a contract or case); someone other than the author of the suite draws by a stated rule; it is revealed after the cases are frozen; every change after the reveal is recorded; a draw that cannot be supported is recorded, not silently replaced. One such control shows transfer for one example, not a rate. Not yet chosen |
| a healthy case and, where the iteration is about ordering, a permitted awkward one | every iteration that judges a procedure | the checks under test come out as predicted for a healthy run. This is a control of the checks, not a verdict of conformance on the stack |
| seeded mutations, each naming the one check it should change, the predicted result of that check, and what proves the mutated path ran. K2: Timeout changed to Failed (table below). K4: a dropped terminal reply; the check it names is the count of replies seen by both observers (the monitor and the requesting socket), predicted to go from one to zero. That count is an observation that changes, whatever verdict a missing reply gets while no deadline is established. With later iterations: a doubled terminal reply emitted by the kernel; success while this discovery's scan still runs (K6) | K2, K4, K6 | a mutation counts as detected only by **the check it names**, when that check's own result changes as predicted with the mutated path witnessed. A failure of another check, an inconclusive result or a failed set-up does not count. A mutation that prevents the set-up rightly gives *not reached*: that is a passed self-test of the harness, not a caught mutant. No mutation score is computed |

**What K2's mutant is expected to show** (predicted from reading the source; not observed):

| check | tree with the status fix | the same with Timeout changed to Failed |
|---|---|---|
| status as observed | Timeout | Failed |
| the existing exact-status case | passes | **fails** |
| the proposed table B | agrees | agrees |
| the reply's form against the documentation | differs | differs |

The displayed verdict of the run is *fail* on both trees, because of the form. That says
nothing about the mutant. Only the exact-status check changes, and only that counts as
detecting it; a run in which the status was not observed leaves the comparison
inconclusive. What the comparison is for is to show where the hand-written case is
stronger than the proposed table.

**The rival** is a native test written by hand, not a detector sweep: a sweep cannot catch
a wrong status or a missing event. In K2 and in K4 the rival already exists. It is given the **same observation capability** (replies as emitted, the timeout's
source), or an apparent advantage of the row would be the observer's. The cost of building
that capability is counted apart from the cost of adding cases.

**What a control may claim.** Three claims are kept apart: the scenario detected a real
violation; it reproduced the old symptom; it reached the old **causal condition**. Only the
third is "rediscovered". Testing how the host handles an emulated effect (silence) is valid
robustness testing and is not a reproduction of a fault in a real controller.

### 10.5 What is decided, and by what

**Four gates.** They are not passed by one experiment; the iterations reach them in turn,
and each stream reaches them for itself.

| gate | question | reached by |
|---|---|---|
| A, validity | are execution, injection, evidence, monitors, isolation and replay trustworthy? | K1 and K2; T1; A1 |
| B, generalisation | does a shared mechanism carry to a procedure of another kind? | K5. Passing allows **one further family of procedures**, not all |
| C, value | does it give verified reach or prevention at lower human cost than the practical alternative? | K4, Q1, S1 and T3 give numbers toward it, no answer |
| D, sustainability | do maintenance, upstream integration and triage stay acceptable across several families, and does the component discipline of section 8.3 hold? | none of these iterations. First touched when a contract or an interface has to be carried across an upstream release |

**Three numbers, fixed before K4:**
1. for the same declared set of situations, how many each method verifies (the existing
   tester; the hand-written rival; the rows), and the marginal cost of one more. (Until
   2026-12-07 this was "mutants the rows catch and the rival misses", which is near zero by
   construction once the rival has the same observations.)
2. hours to add the procedure of K5, against hours to hand-write its asserted cases, with
   shared investigation time recorded apart and the order reversed on a later procedure;
3. **situations newly verified:** a property checked under an ordering or failure that no
   existing test checks. Kernel branches reached by no existing test are recorded as
   support only.

**A finding keeps three things apart:** the requirement that was violated, the mechanism
once diagnosed, and how it was detected. The twelve properties name what the suite checks;
they are not a list every defect must fit.

**Stored for each run** are the results per property with their evidence and the authority
of the clause each was judged by; a single verdict is computed from them for display and
is never the primary record.

**Also recorded at every iteration:** new shared code against code special to one
procedure; the size and nesting of the data per procedure (the sign of a hidden
programming language); cases generated, reached, stimulus realised (a normal run, an injected fault, a legal event, an active mutation), exposed, evaluated;
inconclusive and not-reached shares by reason; hours per true finding and per dismissed
alarm, with the denominator; emulator lines changed; **for anything shared: who uses it,
and how many users one change of its interface touched.**

A new defect is a bonus, not a criterion. A new crash that cannot be replayed is recorded
as a finding and does not count as success of the mechanism. Thirty replays of a failure
show repeatability in that environment and nothing about other schedules.

### 10.6 Not started until an iteration shows the need

Each has a named trigger; none is designed further until it fires.

| item | trigger |
|---|---|
| a second fault, placed on the recovery path that a first fault opened (found by recording the single-fault case again) | K4 ends in "advance", and at least one single-fault case reached code that the healthy run never did |
| constrained combinations of controller capabilities and quirks | a fixture can show that a combination was really in force. **A device flag is a bundle, not a factor** (6.5) |
| an instrumentation sweep of the tests that exist (leak detector, debug objects, undefined-behaviour and uninitialised-memory checkers, allocation failure, sanitizers on daemon and testers), two days at most | may start at any time, as a stream of its own; dropped from later rounds if the first shows nothing |
| a sample of thirty to fifty defects fixed upstream by others, drawn by a written rule over a time window | someone other than the author of the suite draws it; the blind control comes from it |
| several processors with the race detector | H2 shows defects that no order of controller events can reach |
| simulated time shared between the machines of the audio environment | A3 stands and a disturbance is to be added to it |
| isochronous traffic in the transport rig | T2 stands and a voice-path defect is to be reached |
| real hardware | H2, and a defect that needs it. Only on its owner's word (8.4) |
| a scenario language; a separate runner; a formal model of a procedure; packaging software for the components | not planned |

**What is worked on first, in general,** is weighed by four things and not multiplied into
a number: how likely defects of the kind are; whether an existing detector reaches them
(having one is not the same as it running, reaching and asserting); the effect on a user;
whether a strong oracle can be built. A share of effort is kept for domains nobody yet
knows how to test, or the suite will keep testing what it already tests well.

### 10.7 Evidence from the main project that bears on the plan

Recorded for the pending review and for the iterations. None of it changes the architecture.

- **The founding defect, and what is and is not shown about it** (the main project's resume document). Demonstrated: with the device's id missing from the USB transport
  driver's table, the first command after a wideband voice stream started got no answer,
  twelve times; with the upstream table entry in place, 74 links (50 wideband) had no
  timeout. So the missing entry is the demonstrated practical defect. The leading
  explanation, that the vendor firmware the entry loads is what cures it, was **not
  isolated** from the other things the same driver flag sets; what the ROM firmware does
  wrong is unknown. A suite on emulated controllers does not reach this defect, and a
  claim that it "covers the hang" would be false.
- **A recovery observed in use** (the main project's list of retracted claims, last row; the main project's status page, `BT-9`): the
  discovery stuck since 2026-10-04 on the laptop was ended by a power cycle of the adapter
  on 2026-10-10; the next Start Discovery succeeded 24 ms later. One event, one machine,
  one kernel. It is a data point for the recovery dimensions (which action restored
  function), not a rule.
- **The transport driver has been exercised here already** by an emulated USB device bound
  to the real driver over usbip (the main project's register of upstream practice, T-5). The design names
  another arrangement for D3; when D3 is reached, this one is the first to look at.
- **Retractions as a catalogue of how a test system deceives** (the main project's list of retracted claims): a
  deployment that silently reverted the baseline read as a treatment effect; a search's own
  filter read as silence; one boot's count read as "never". The suite's witnesses, base run
  and self-tests exist for these; iteration records should say which of them a result is
  protected against.

### 10.8 Open questions

Closed only by an iteration, with its identifier.

| id | question | iteration |
|---|---|---|
| Q1 | what does a monitor-channel observer establish about a reply: emitted, received by the requester, delivered to its callback? (Reworded 2026-12-07: a second control socket does not see another socket's replies, F-009) | K1 |
| Q2 | can a tester timeout be told from the kernel's without a person reading the log? | K1, K2 |
| Q3 | can two requests be made to overlap at the kernel from one tester? **Answered by reading, 2026-12-07: yes, with the no-wait send, which the tester already uses (F-008).** To be witnessed by the first iteration that puts two requests in flight; K1 as narrowed has one | K4 or later |
| Q4 | for the same declared situations, how many does each method verify, and at what marginal cost? (Reworded 2026-12-07) | K4 |
| Q5 | what does a row cost against a hand-written test, in hours, for the same obligations? | K4 |
| Q6 | how much is shared between two procedures of different completion form? | K5 |
| Q7 | can an answer be delayed without stalling the emulator? | K3b |
| Q8 | what bounds do the known defects imply, and which instrument found which defect? | H2 |
| Q9 | is delivered audio checked in a way that fails when it should? | A1 |
| Q10 | for identity and set defects, does a reference model with generated sequences verify more than hand-written sequence tests of the same commands, at what cost? (Reworded 2026-12-07: it was a comparison with interruption, which has no common measure) | Q1 |
| Q11 | how large do the per-procedure clauses become beyond the shared block? | K2 to K5, counted |
| Q12 | do checkpoints recorded from controller traffic miss state changes that matter (F-026)? | Q1, and the second-fault item |
| Q13 | does systematic enumeration on the transport rig find anything its occasional use did not? | T3 |
| Q14 | once real components exist: how far does one change of a shared interface travel, and do exceptions accumulate? | counted at every iteration; judged after K5 and T2 |
| Q15 | can the isolation be built where the work is done, and does it catch every probe? | X1 |
| Q16 | is the record envelope small enough to stay stable, or does every stream want its own fields in it? | K2, T2, A1: each time one of them first writes a trace |

| Q17 | which of the two timeout paths produces the status a client sees (F-028), and does it matter to a client? | K1 |
| Q18 | is the Command Complete that Set Device Class sends on a failed operation a defect of the code or of the documentation (DD-0001)? | the maintainers; K2 records it on both trees |

### 10.9 What is owed by others

- The maintainer: the check of the forty one-line defect descriptions against the issue
  register (`L-07`).
- Someone other than the author of the suite: the procedure of iteration K5; the outside
  sample and the blind control.
- Two outside reviewers per finished iteration.
- The project's owner: whether a sample of thirty to fifty defects fixed upstream by others is to be
  drawn now, and by whom. Reviewers ask that it start beside the first iterations, not after.

## 11. From a finding to prevention and to upstream

**States of a finding:** candidate; reproduced; violation of an established clause
confirmed; root cause found; fix validated; sent; accepted. A confirmed violation does not
wait for its root cause. Findings are grouped by likely cause by a rule, and the grouping
is confirmed by a person; a hundred failing cases of one cause are one entry.

**Every confirmed kind of defect gets a prevention record,** stating exactly what is and
is not prevented:

| outcome | effect |
|---|---|
| the local fix | removes one occurrence |
| a native regression test | detects that occurrence again |
| a row, clause, policy or monitor added to the suite | detects new occurrences within a bound |
| a static rule | flags candidates before they run |
| a change of interface, type or ownership rule | makes the kind hard to write |
| "no practical general prevention; dynamic check kept" | a valid outcome |

These are not ranked: a noisy static rule can be worth less than a precise test. A broad
refactoring is not proposed on speculation; a small, plainly beneficial change need not
wait for a second occurrence.

**Prevention candidates for the kinds in section 12** (from reviewers; none examined):
check reply length against a per-opcode table at the one place management replies are
sent; one completion path for pending commands at endings, always with an error status; a
typed terminal-result interface for one command family (restricted-integer status types,
explicit conversions); a lookup that returns a live, owned connection or an error, checked
under the lock that protects acquisition.

**Outward.** One root cause is one small reviewable series with its test (but for a
security-relevant finding the test is itself a reproducer, and that upstream's procedure
decides when it may be published); the kind is
context in the cover letter. Batches stay small. Each upstream project's current procedure
for security reports is re-read before such a report. Reach is established before severity
is claimed: a failure that needs a privileged synthetic controller is not a remote
vulnerability. Once a monitor is trusted, running the suite on other people's patches is a
goal in itself.

**Cost.** Ours: hours per confirmed root cause and per dismissed alarm. The reviewers'
burden cannot be observed directly, and calendar time is queueing, not labour. Proxies:
can a stranger reproduce from the mail alone; how many rounds corrected a factual error of
ours; does the regression test explain the defect without the suite; follow-up fixes. Days
to first reply and to applied are recorded as latency only. Maintenance: hours to bring rows, adapters and evidence across an
upstream release.

**The register of candidates.** What the suite finds is kept as candidates in a register of
its own (an identifier, the method and exact case that found it, the trees it was seen on,
a reproducer, the evidence, a status from *candidate* through *confirmed* and *triaged* to
*promoted*, *reported*, *parked*, *duplicate* or *rejected*). An entry enters the main
project's records only when its owner decides to work on it. Rejected entries are kept: a
false alarm says something about a rule.

### 11.1 Two candidates that came out of the reviews

| id | DD-0001 |
|---|---|
| class | not assigned yet |
| component | kernel core, management interface |
| found by | reading: outside reviewers 6, 7 and 2, in their reviews of the design's version 3.3 (their row 3 of that round); checked here in source |
| what | **Set Device Class answers a failure of its queued operation with Command Complete** (the mapped error status and three bytes of class), where the management documentation says the command "generates a Command Complete event on success or a Command Status event on failure". Only its immediate rejections (not supported, busy, invalid parameters) use Command Status. A powered-off adapter is not rejected: it gets Command Complete with success, as the documentation says. (Corrected 2026-12-08: this entry named "not powered" among the rejections, which three reviewers found wrong; F-027) |
| trees | seen in source at the kernel's Bluetooth tree `cf357cfc02` (2026-11-20) against BlueZ documentation `1adfe662e` (2026-11-18). Not looked for elsewhere |
| reproducer | none yet. Expected from the main project's existing silent-controller tester case: its reply is a Command Complete. Not run for this suite |
| evidence | the fact register (14.2) F-003 and F-027, with their commands in its kept output |
| status | **candidate**, 2026-12-07. Which side is wrong (the code or the document) is not ours to say; a client that follows the document and waits for Command Status would not see the failure |
| upstream | not checked |
| promoted to | — |

| id | DD-0002 |
|---|---|
| class | not assigned yet |
| component | kernel core, management interface |
| found by | reading: outside reviewer 6, same review (row 6); checked here in source |
| what | **On the synchronous path a controller's status loses its meaning on the way to the client.** It is turned into an error number and then into a management status by a second table. An authentication failure from the controller (0x05) becomes an error number that table has no case for, and is reported as Failed. (The controller's own timeout statuses 0x08 and 0x10 become Authentication Failed on the same path; that part is the main project's timeout-status defect `BT-21`, which is thereby wider than "the controller is silent", and whose one-line candidate fix covers it) |
| trees | seen in source at `cf357cfc02`. Not looked for elsewhere |
| reproducer | none yet |
| evidence | the fact register (14.2) F-022 and F-029, with their commands |
| status | **candidate**, 2026-12-07. Low on its own: Failed is imprecise, not false. Entered because it is the same loss of meaning as `BT-21` by another route, and a pattern for the static stream |
| upstream | not checked |
| promoted to | — |

The widening of `BT-21` is the main project's to record, since that defect and its send
candidate are there; it has been reported to the main project and is not tracked here.


## 12. The known defects against the design

A first draft of the acceptance matrix (iteration H2 of section 10), for fifteen of about forty. The one-line descriptions are
the project's own and are still being checked against its issue register; a row may move.
"Reach" asks only whether the adapter could produce the *causal condition*; none of this
has been run.

| defect | policy | property | adapter | causal condition reachable? |
|---|---|---|---|---|
| `BT-8` | ending at a checkpoint | P2 shape, P3 | D1 | yes: a command pending at the emulator when power goes off |
| `BT-21` | command lost; and, by reading, any controller timeout status on the synchronous path | the status against table B (proposed) | D1 | yes: the project's hand-written case already produces it; the kernel's own timeout must still be witnessed |
| `BT-9` | interleaving, legal event, in a discovery that ends on its own (not a Stop Discovery) | truthful state; recovery. Not liveness: no deadline is established | D1 | yes: the project's upstream test already does it by hand, and is the comparator |
| `BT-30` | refusal | P2; and the type-domain check | static first; D1 | known from source only, not reproduced; by one reading it is reachable only when a queued entry is cancelled |
| `CO-26` | allocation failure, refusal | a reply owed and not given: liveness as well as terminal outcome, since "at most one" allows none | D1 with fault injection | probably; the failing site must be witnessed |
| `CO-38` | fixed sparse case, then sequences against a set model | a listing compared with a reference set, within one run | D1 | yes |
| `CO-02` | interleaving: a second request during an ending | lifetime (P1), P5, P10 | D1 for the ordering; several CPUs for the window | **in part:** the lookup-against-teardown window is not a protocol checkpoint |
| mesh send path (use after free, wrong request completed, leak at removal) | interleaving and ending, several CPUs | P1, P5, P6 | several CPUs | in part |
| daemon: reconfigure while a stream close is pending writes freed memory | interleaving at a D-Bus checkpoint | P1 (daemon sanitizer) | D2 | not by D1 |
| daemon: release during a pending acquire aborts the audio profile for good | interleaving | P4, P10 | D2 | not by D1 |
| USB driver: deferred transfers leaked or parked when resume fails | ending and failure at the transport | P6, P10 | the transport rig (stream T) | reproduced by the project's emulation, one of them only with a deliberately widened window; without widening: not shown |
| USB driver: wrong alternate setting with two voice links | sequence | P8 against the device | D3 with isochronous transfers, or D4 | not with the dummy host controller |
| controller stops answering during wideband voice (the founding failure) | none: the condition is a real controller on its built-in firmware, with voice on an isochronous alternate setting | the host's P4, P9, P10 **after** injected silence can be judged; the missing device-table entry is a static matter (stream S) | the real device only, for the failure; D1 for the host's reaction to silence | **not reachable by emulation.** A statement that the suite "covers the hang" would be false |
| headset treated as LE-only; pairing over the wrong bearer; "connected", no audio | known-deviation peer | P12, P10 (re-pairing needed) | D2 with a scripted peer | not by D1 |
| three regressions present only in stable kernel lines | none new | any, per line | compatibility regime | yes |

**No fractions are given.** Earlier versions said "about a third" are within reach of D1;
that cannot be checked from fifteen rows and is withdrawn until iteration H2 is done.
What the fifteen do show: stream K exercises the part of the design furthest from
the audio failures that started the work, which is why stream A exists and never
wait for them. The full matrix for all forty is iteration H2.

## 13. What the review rounds settled

Seven outside reviewers took part over eight rounds. What they settled is now the list of
decisions in section 15, and is not repeated here. This section keeps what a returning
reviewer needs in order to check that a point of theirs was taken as meant or refused for
a reason: what was raised and **not** taken, and what the last rounds changed.

### 13.1 Raised in earlier rounds and not taken

| proposal | why not |
|---|---|
| monitors inside the kernel (its runtime-verification facility) | checks outside first; in-kernel only once a check is stable |
| formal models of the hard procedures | allowed where a contract cannot otherwise be settled; none planned |
| state machines learned from the implementation, as oracles | a learned model contains the defects; a cross-check at most |
| an eight-axis model; a large evidence bundle per finding | too much for a small project to keep filled |
| a capture-recapture estimate of defects remaining | its assumptions (equal detectability, a closed population) do not hold |
| a balanced comparison of four methods at equal budget | too much at once; the hand-written rival, the sequence stream and the static stream stand in |
| a numerical gate ("one new defect per two procedures") | arbitrary; withdrawn by its author |
| crash oracles first, semantic ones later | the semantic ones are the suite's own ground |
| four registers and a directory tree of records | two registers and one page per iteration |
| sequence covering arrays, swarm campaigns, lineage-driven fault selection | each has a precondition not met yet; named in 10.6, each to be earned by the iteration before it |
| a study of thirty to fifty outside defects before any code | kept, but beside the iterations and drawn by someone else (10.6, 10.9) |
| reproducing the academic fuzzer's published artefact | a bounded look first (iteration H4) |

Earlier corrections against the main project's own records (made in version 3.3) stand:
the first verdict experiment starts from a hand-written case that already exists; the
transport driver's defects were already reproduced by the project's emulation; not all
defects were found by hand; the founding failure is shown as far as a missing device-table
entry and no further; upstream's automation runs no tester on transport-driver changes.
The project's existing instruments are *seeds*: they show that such instruments find
defects here, and they lack what 10.1, rule 3, lists.

### 13.2 The reviews of version 3.3, their cross-review, and the owner's restatement

Seven reviewers attacked version 3.3; six of them then read each other's reviews; all
seven were asked whether review rounds should go on, and answered the owner's restatement
of what the component model is for.

**Corrected against source** (each is a row of 14.2 with its command):

| what 3.3 said | what the source shows | where now |
|---|---|---|
| a second control socket beside the client library observes replies | a reply goes to the requesting socket only, and a copy to the monitor channel with that socket's cookie, whether or not delivery succeeded | 7.1; K1 |
| the client library never overlaps requests | its no-wait send and its reply queue do; upstream's tester already overlaps requests | 7.1 |
| a row of table A as the judge for Set Device Class | the documentation says Command Status on failure; the kernel answers a failed queued operation with Command Complete | 5.4; candidate DD-0001 |
| the discovery race as a clause and a control of the Stop Discovery contract | no Stop Discovery is sent in it: the kernel's scan timeout ends the discovery | 5.6; 12; appendix A |
| a timeout's log line shows where the status came from | two paths can produce the same error | 5.5; 6.1 |
| the two status mappings differ by cause | they differ by path | 5.5; candidate DD-0002 |
| three clauses of the Stop Discovery contract marked as documentation | the document lists errors and assigns no conditions; its silence on order is not permission | 5.6 |
| the restart test of the sound server "asserts nothing" | it checks that two processes end cleanly; nothing about audio | 14.2, F-081 |
| a "signal" check in the sound server's tests | any nonzero byte passes | 14.2, F-083; A1 |

**Withdrawn:** that a bound on dependencies proves linear complexity; that an overlay
"captures" writes; that a table which is only our reading can yield "violated"; that
"only the difference to the base is a result"; that every stream "never waits".

**Changed:**

| what | where |
|---|---|
| isolation is a tested capability with a narrower guarantee (no persistent change, nothing undeclared reached, reads included); a first iteration X1 qualifies the launch profile in use; the mechanism is left open | 8.4; 10.3 |
| parts are cut out when they have earned it; no machinery first; three tiers; checks are not shared until a second stream needs one; the record format is an envelope | 8.3; 7.1 |
| a part is built and tested seeing only what it declares; three levels of checking; an interface is provisional, candidate, then stable before many build against it | 8.3 |
| results per property are stored; the single verdict is derived | 7.3 |
| streams are independent in a defined sense; "works" applies at accepted iteration ends; a fifth ending ("approach suspended") | 10.1 |
| the iterations themselves, one by one | 10.3 |
| cost comparisons: shared investigation apart; order reversed next time; the first of the three numbers replaced | 10.1; 10.5 |

**Added on the owner's restatement:** the aim of the component model in the owner's words (the
monolith to be avoided; a distribution's packages as the model; a tree as the ideal that
gives the direction); **development locality** as a requirement; work packages for several
implementers at once (10.2).

**On the rounds themselves.** Five reviewers hold that rounds should go on while they find
consequential errors cheaply; two hold that further rounds on the whole document mostly
review what the last revision added. All seven agree on three things, and the ballot of
section 15 is built on them: review single decisions, not the whole; reviewers lean toward
adding, so additions need a counterexample; and what only an experiment can answer should
not wait for review. One reviewer notes that several changed their advice directly after
hearing the owner's view, and that this is weak evidence either way.

**Raised and not taken:**

| proposal | why not |
|---|---|
| errata instead of this version | the owner asked for one self-contained corrected document for the sign-off; recorded as a dissent (section 15) |
| a sandboxing tool or container product named now | the property is fixed; the mechanism is chosen by iteration X1 on the machine at hand |
| a status per row of table B of "normative, accepted policy, provisional" | one distinction is enough until the maintainers answer: established or proposed |
| a separate execution rig for every stream | only the sequence stream lacked a way to issue commands; it gets a small adapter of its own |
| different authors for the two halves of every cost comparison | where it can be had; otherwise the order is reversed on the next procedure |

**Still disputed among reviewers, left to measurement:**

- whether finding or reviewing is the scarcer resource upstream;
- how soon a whole-stack audio scenario should run (now: stream A, independent of the kernel stream);
- whether one user-mode kernel holding daemon, sound server and peer on simulated time is
  better than several machines on real time.

### 13.3 The ballot on version 3.4.3

All seven reviewers voted on 2026-12-08; the tally is in section 15 and the corrections
are listed at the head of this text. Two answered go with dissents recorded, five blocked
single decisions, and every block is taken. What the ballot found was mostly of one kind,
as reviewer 3 put it: seams left when corrected decisions were consolidated into one text,
a stale sentence standing beside a decision that had moved on. Two findings were of
another kind. The cards of X1 would have run a workload in a profile before that profile
had been qualified. And the monitor channel, on which the first kernel iteration rests,
does not carry a copy of every reply: the source shows that the copy can be missing
(F-013), so a monitor record is evidence of an emission and not of there having been no
other.

## 14. Risks, and the register of facts

### 14.1 Risks

**Risks we accept knowingly.**

- **The data becomes a programming language.** Each procedure needs one more condition,
  callback or exception until the "general" interpreter is a second test language. Guard:
  rule 6 of section 2; the size of the data is measured; the outcome "library of
  primitives" exists.
- **Rows and contracts drift** from the specification and from the code across releases.
  Guard: provenance; versions on every scenario; maintenance hours measured.
- **The iterations test the wrong disturbances.** A well-factored, repeatable suite can explore
  interruptions the real defects do not depend on. Guard: the causal-condition column of
  section 12; iteration H2, against which the provisional bounds are checked (a stream may start on a provisional bound before H2 reports); the regimes of section 9.
- **The emulator is a bottleneck and a single source of truth.** Kernel and emulator can
  share a misreading of the specification. Guard: a design question upstream first; a
  second controller model or hardware for cases that matter.
- **A private copy of an upstream tree drifts.** Guard: generated cases regenerate from
  data on each upstream release; upstream artefacts stand alone.
- **Two adapters in two languages** by the time D2 exists.
- **The design has been reviewed more than it has been tested.** After this round, what is
  sent for review is an iteration's record and data.
- **The iterations become a ritual.** Records, registers and gates can grow until they
  cost more than the experiments. Guard: two registers and one page per iteration, and no
  more.
- **The component discipline becomes bureaucracy, or is quietly abandoned.** Guard: no
  machinery before there are parts to check; from the first part cut out, it is built and
  tested seeing only what it declares, so an undeclared dependency fails by itself; how
  far one change travelled is reported at every iteration (Q14).
- **Work is given out against an interface that is still moving,** and a dozen
  implementations come back incompatible. Guard: the stability order of 8.3 (provisional,
  candidate, stable); the first wave is parallel across streams, where almost nothing is
  shared.
- **A task is reported done by the one who did it.** Guard: the acceptance criteria exist
  beforehand and are checked outside the implementer's reach. For a change of executable
  behaviour that is a test seen to fail first; for reading, measuring, reproducing or
  qualifying it is that the procedure was followed and the evidence supports the result
  (10.2).
- **Review itself inflates the design:** each round adds commitments for the next to take
  apart. Guard: the ballot of section 15 (no additions; removals welcome); the stop rule
  for rounds on the whole design.
- **The base becomes the monolith.** If every stream pushes its needs into the record
  envelope, the coupling returns through the one part all share. Guard: Q16; two users
  make a field a candidate for a shared part, and only what every stream needs is base
  (rule 6 of 8.3).
- **Seeds are mistaken for results.** Starting each stream from something that works makes
  early progress look larger than it is. Guard: an iteration's record says what it added
  to its seed, and reports name the seed's author and purpose.
- **Isolation is believed and not tested.** Guard: the probes of 8.4, in every stream's
  first running iteration; "nothing was measured" where it cannot be built.
- **An iteration's stop condition is quietly moved after the result.** Guard: it is committed,
  dated, before the run.

### 14.2 The register of facts

Each statement the design leans on, with how well it is known. The design may rely on a
row only at its grade. A row is not promoted because several readers agree; it is promoted
when someone does what the next grade names.

**New or changed since version 3.3.** Reviewer 6 observed that each fresh version has
supplied the next round's findings, and asked for the list of what is new in fact, so that
a round can attack that list and the cards of section 10.2 in place of the whole text.

| row | what it says, in short | since 3.3 |
|---|---|---|
| F-004 | ordinary requests on one handle are serialised, with two exceptions | changed: the exceptions |
| F-006 | "two requests through the library do not overlap" | withdrawn |
| F-008 | upstream's tester already overlaps requests | new |
| F-009 | a reply goes to the requesting socket only; the monitor channel gets a copy with that socket's cookie | new |
| F-010 | the trace guide gives diagnostic meanings of statuses, not a mapping | new |
| F-011 | the client library has a Timeout of its own | new |
| F-012 | the monitor copy is sent whether or not the reply could be queued to the socket | new |
| F-020 | the command timer: the log line with the opcode only if a request is outstanding; the driver's reset only if it has one | changed |
| F-021 | the no-credit timer returns without a reset during initialisation | changed |
| F-022 | the direct status table applies on the event path only | changed |
| F-027 | Set Device Class answers a failed queued operation with Command Complete, against the documentation | new |
| F-028 | a timeout error has two sources; the log line does not say which gave the status | new |
| F-029 | on the synchronous path a controller status passes through an error number; timeouts become Authentication Failed, an authentication failure becomes Failed | new |
| F-030 | a stop sends Inquiry Cancel before it disables the scan | new |
| F-031 | a Bluetooth socket can be created only in the initial network namespace | new |
| F-032, F-033 | the fix of 2026-11-02 changed its required outcome during review; its author's tester case was offered and not sent | new |
| F-061 | what a hook withholds depends on the command's path | changed |
| F-066 | thirteen functional modules, not fifteen | changed |
| F-068 | the discovery-race tests send no Stop Discovery | new |
| F-069 | what upstream's runner shares with its guest | new |
| F-070 | ten emulator controller types, nine offered to testers | new |
| F-080, F-081 | six of seven audio tests assert a signal; the restart test asserts clean termination and nothing about audio | changed |
| F-083 to F-085 | the audio check accepts any nonzero byte; the switch back does not complete; the broadcast test's own note that it is flaky | new |
| F-110 to F-117 | the main project's records | in 3.3; dropped from 3.4 by mistake; restored |
| F-118 | the transport emulation runs wholly inside its guest | new since 3.4 |
| F-013 | the monitor copy of a reply can be missing, and a monitor socket can lose a record without notice | new in 3.4.4 |
| F-014 | a socket's cookie is read from monitor records; no socket option offers it | new in 3.4.4 |
| F-071, F-072 | the emulator has no query for the class it holds; the management tester is one file of 16,801 lines | new in 3.4.4 |
| F-015 | the client library logs each reply it receives, before matching it | new in 3.4.5 |
| F-012, F-027, F-066 | notes added: a reply can be queued with no monitor copy; which rejections of Set Device Class are immediate; how the thirteen were counted | changed in 3.4.4 |

**Form, and how a row is re-derived**

The form follows the main project's register of upstream practice:
one fact per row, with its evidence (for a row read in a repository, the command and the
decisive output; for the other grades, as said below), where and when
it was checked, and when to look again. The main project's standing rules ask the same of every claim: its
extraction command and verbatim output.

- **Rows graded `doc` or `read`, and rows graded `ext` that rest on a commit:** one
  script re-derives each from clones of the four upstream trees, at the revisions below.
  It prints, per fact id, the command, the output and the exit status. Its unedited
  output of 2026-12-08 is kept (47 commands, all exit 0). No output was redacted.
- **Rows graded `ext` that rest on something else** have their own evidence under their
  table and are not covered by that script: F-032 and F-033 (saved pages of a public mail
  archive) and F-100 (a paper). The command shown for F-100 ends in a count of zero, for
  which `grep -c` exits 1: that is the expected result there, not a failed check.
- **Rows graded `spec`:** the command is given under the table.
- **F-006** was an inference and is withdrawn; rows graded `der` have no command of their
  own and name the rows they rest on.
- **F-100** (a paper): the command is given under its table.
- **Checked:** the date column. **Look again:** a `read` or `doc` row when its file changes
  upstream; any row before it is quoted elsewhere; all of them when the
  revisions below are moved. The kernel revision `cf357cfc02` is a tip of the Bluetooth
  maintainers' tree, which is rebased (the main project's register of upstream practice, P-3): it may not exist
  later under that id. The three fix commits cited by id (`60b10121db`, `5548fb51aa`,
  `71af682ba4`) are ancestors of mainline `4843f6873f` (2026-11-21;
  `git merge-base --is-ancestor <id> 4843f6873f`, exit 0 for each), so those ids are stable.

Writing the commands found one error in an earlier version of this register (a count of
fifteen functional modules that is thirteen).

**Grades**

| Grade | Meaning |
|---|---|
| `spec` | read in the Bluetooth specification, version and section given |
| `doc` | read in the interface documentation of the component, at a revision |
| `read` | read in source at a revision. Says what the code does, never that it is right |
| `obs` | observed once in a run we made |
| `repro` | reproduced: same result on repeated runs, record kept |
| `meas` | measured, with the method and the numbers kept |
| `ext` | published by others (a commit message, a paper). Not checked by us beyond reading it |
| `der` | derived by reasoning from the rows named, not itself in a source. To be observed before anything rests on it |
| `rec` | read in the main project's own records. Not re-run by this sub-project; no better than the record it comes from |
| `lead` | reported to us and not yet checked |

Revisions: BlueZ `1adfe662e` (2026-11-18); kernel, Bluetooth tree `cf357cfc02` (2026-11-20);
PipeWire `20128216d` (2026-11-22); WirePlumber `c6a331d2` (2026-11-21); Core Specification 7.0.

**The management interface and its client library**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-001 | Stop Discovery's documented errors are Rejected, Invalid Parameters, Invalid Index; it answers with Command Complete on success or failure | `doc` | `doc/mgmt-protocol.rst` | 12-06 |
| F-002 | The Discovering event may come and go several times between start and stop | `doc` | same | 12-06 |
| F-003 | Set Powered and Set Device Class answer Command Complete on success, Command Status on failure | `doc` | same | 12-06 |
| F-004 | An ordinary request sent with `mgmt_send()` on one handle is not written while another is pending. **Two exceptions** (added 2026-12-07; until then this row said "writes no new request while one is pending", which was too broad): reply commands jump the queue, and `mgmt_send_nowait()` writes at once (F-008) | `read` | `src/shared/mgmt.c`, `can_write_data()`, `mgmt_send_nowait()` | 12-07 |
| F-005 | A reply that matches no pending request by opcode completes the first request pending on the same controller index | `read` | `src/shared/mgmt.c`, `request_complete()` | 12-06 |
| F-006 | **Withdrawn 2026-12-07.** It said that two requests submitted through the library do not overlap at the kernel. It was derived from F-004 as then worded and is false: see F-008. What remains from F-005: a doubled reply may be handed to the next pending request or dropped | `der`, withdrawn | — | 12-07 |
| F-007 | The tester's accounting did not count unexpected statuses and failed set-ups as failures until September 2026 | `ext` | BlueZ `9015ae322`, `86dfa8e3b` | 12-06 |
| F-008 | The management tester already overlaps requests with `mgmt_send_nowait()`: in the two paths taken by the three cases that set `force_power_off`, and in an add-device/remove-device case | `read` | `tools/mgmt-tester.c` | 12-07 |
| F-009 | The kernel queues a Command Complete or Command Status to the requesting socket only, and sends a copy to the monitor channel that carries that socket's cookie. Another control socket does not receive it | `read` | `net/bluetooth/mgmt_util.c`, `mgmt_cmd_complete()`, `mgmt_cmd_status()` | 12-07 |
| F-010 | BlueZ's guide to reading traces has tables of diagnostic meanings for statuses. Its general one: Failed, "Generic failure; check HCI events for root cause"; Authentication Failed, "Pairing or authentication procedure failed"; Timeout, "Operation timed out". (A second table, in its pairing section, reads them for pairing.) Diagnostic text, not a rule for which status a command must return | `doc` | `doc/btmon-mgmt.rst` | 12-07 |

**The kernel**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-011 | The client library has a timeout of its own: when it expires, the request's callback is called with status Timeout and an empty payload, without any reply from the kernel. A Timeout seen in a callback is therefore not evidence of what the kernel sent | `read` | `src/shared/mgmt.c`, the request timeout handler | 12-07 |
| F-012 | The copy of a reply to the monitor channel is sent whether or not queueing it to the requesting socket succeeded. A monitor record shows that the kernel built and emitted a reply and for which socket; it does not show that the client received it. The reverse does not hold either: a reply can be queued with no monitor copy (F-013, added 2026-12-08). The cookie names a socket, not a request: two like requests on one socket stay indistinguishable | `read` | `net/bluetooth/mgmt_util.c`, `mgmt_cmd_complete()` | 12-07 |
| F-013 | The monitor copy of a reply is not guaranteed. It is allocated separately from the reply, without waiting; if that allocation fails, the reply is still queued to its socket and no monitor record is made. And a monitor socket that cannot take a record (the copy for it cannot be made, or its receive queue refuses it) loses that record without notice. So a monitor record shows an emission; the absence of one does not show that nothing was emitted | `read` | `net/bluetooth/mgmt_util.c`, `create_monitor_ctrl_event()`, `mgmt_cmd_complete()`; `net/bluetooth/hci_sock.c`, `__hci_send_to_channel()` | 12-08 |
| F-014 | A socket's cookie is not offered to the socket by any socket option; it is written into monitor records, among them the record of the socket's opening, and those opening records are replayed to a monitor when it opens. An opening record is itself a monitor record and can be missing (F-013) | `read` | `net/bluetooth/hci_sock.c`, `send_monitor_control_replay()`, the `getsockopt` handlers | 12-08 |
| F-015 | The client library logs each reply it receives, with its form (complete or status), opcode and status, before it matches the reply to a request. The log goes to a debug callback the client sets | `read` | `src/shared/mgmt.c`, `can_read_data()` | 12-08 |
| F-020 | Command timeout is 2 s; on expiry, **if a request is outstanding**, the kernel logs "command 0x%4.4x tx timeout" and cancels the pending synchronous request with a timeout error (otherwise it logs a line without the opcode); it then calls the driver's reset callback **if the driver has one**, sets the command credit count to 1 and restarts the command work | `read` | `hci_core.c`, `hci_cmd_timeout()`; `hci.h` | 12-07 |
| F-021 | A separate 4 s timer handles a controller that grants no credits, and ends in a controller reset; during controller initialisation it returns without doing so | `read` | `hci_ncmd_timeout()` | 12-07 |
| F-022 | A timeout error number is reported to the management client as Authentication Failed. **On the event path** controller timeout statuses are reported as Timeout through the status table; on the synchronous path they are not (F-029). This is the timeout-status defect (`BT-21`) | `read` | `mgmt.c`, `mgmt_errno_status()`, `mgmt_status_table[]` | 12-07 |
| F-023 | Stop Discovery is rejected unless discovery is finding or resolving; the requester need not be the one who started it; closing a management socket does not stop discovery | `read` | `mgmt.c` | 12-06 |
| F-024 | A failed stop returns discovery to "finding" if the inquiry or the active scan still runs; a completion arriving after the timeout still finishes the stop | `read`, `ext` | `60b10121db` (2026-11-02) | 12-06 |
| F-025 | A cancel answered "command disallowed" with no inquiry running is treated as success | `read` | `hci_event.c`, `hci_cc_inquiry_cancel()` | 12-06 |
| F-026 | A state change of an advertising instance can happen with no controller traffic | `ext` | `5548fb51aa` (2026-10-14) | 12-06 |
| F-032 | The fix of 2026-11-02 changed its own required outcome during review. As first posted (2026-10-27) it moved a failed stop to "stopped" ("Move the discovery to DISCOVERY_STOPPED also when stopping it failed"); from its third version on it goes back to "finding" while the inquiry or active scan still runs, and the fourth narrows when. A contract fixed on the first posting would have called the merged fix a defect | `ext` | the kernel mailing-list archive, postings of 2026-10-27 and 2026-10-30; commands under this table | 12-07 |
| F-033 | That fix was reproduced by its author with a new management-tester case ("Stop Discovery - Scan Disable Failed 1": the emulator answers the scan-disable with an error) which he offered to send to BlueZ; "only tested with the emulator, not with real controllers". The case is not in BlueZ at the revision above | `ext` | same postings | 12-07 |
| F-027 | Set Device Class answers a failure of its queued operation with **Command Complete** carrying the mapped status and three bytes of class; only its immediate rejections use Command Status: Not Supported, Busy and Invalid Parameters. A powered-off adapter is not rejected; it gets Command Complete with success (added 2026-12-08). The documentation (F-003) says Command Status on failure | `read` | `mgmt.c`, `mgmt_class_complete()`, `set_dev_class()` | 12-07 |
| F-028 | A timed-out command has two sources of its timeout error: the waiter in `__hci_cmd_sync_sk()` returns it when its own wait ends, and `hci_cmd_timeout()` cancels the request with the same error. The log line of F-020 shows that the timer fired, not which of the two produced the status | `read` | `hci_sync.c`; `hci_core.c` | 12-07 |
| F-029 | On the synchronous path a controller status is turned into an error number (`bt_to_errno()`) and then into a management status (`mgmt_errno_status()`). So the controller's timeout statuses 0x08 and 0x10 become Authentication Failed there, and its authentication failure 0x05 becomes Failed (its error number has no case) | `read` | `lib.c`; `mgmt.c`, `mgmt_status()` | 12-07 |
| F-030 | When a discovery is stopped, Inquiry Cancel is sent before the scan is disabled, whenever an inquiry is running | `read` | `hci_sync.c`, `hci_stop_discovery_sync()` | 12-07 |
| F-031 | A Bluetooth socket can be created only in the initial network namespace | `read` | `af_bluetooth.c`, `bt_sock_create()` | 12-07 |

Evidence for F-032 and F-033 (2026-12-07; a public archive of the kernel mailing list; the
pages were saved and the commands run on the saved copies):

```
$ for m in 2610.3/07224 2610.3/13743; do curl -sL -A 'curl/8' https://lkml.iu.edu/$m.html | sed 's/<[^>]*>//g' | grep -E '^Date:|Move the discovery|Changes in v[34]:|Go back to DISCOVERY_FINDING instead|Scan Disable Failed 1|Only tested with|send the mgmt-tester case'; done
Date:  Tue Oct 27 2026 - 12:57:24 EST
Move the discovery to DISCOVERY_STOPPED also when stopping it failed,
Scan Disable Failed 1&quot;, in which the emulator answers LE Set Scan Enable
before. Only tested with the emulator, not with real controllers. I can
send the mgmt-tester case to BlueZ if you want it.
Date:  Fri Oct 30 2026 - 00:30:12 EST
Move the discovery back to DISCOVERY_FINDING when stopping it failed
Changes in v4:
Changes in v3:
- Go back to DISCOVERY_FINDING instead of DISCOVERY_STOPPED when
Scan Disable Failed 1&quot;, in which the emulator answers the first LE Set
Only tested with the emulator, not with real controllers. I can send
exit 0
```

(`&quot;` in the output is the page's own encoding of a quotation mark, left as fetched.)

**The specification**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-040 | "No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process." | `spec` | Core 7.0, Vol 4 Part E, 7.1.2 | 12-06 |
| F-041 | Inquiry Cancel "should only be issued after … an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs" | `spec` | same | 12-06 |

Evidence for F-040 and F-041 (2026-12-06; the page is the standards body's public HTML of
the Core Specification 7.0, HCI functional specification; 5,656,661 bytes as fetched):

```
$ curl -sL -A 'curl/8' 'https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v7.0/out/en/host-controller-interface/host-controller-interface--hci--functional-specification.html' \
  | sed 's/<[^>]*>/ /g' | tr -s ' \n' ' ' \
  | grep -o -E 'No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process|should only be issued after the HCI_Inquiry command has been issued, an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs' \
  | sort | uniq -c
      3 No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process
      1 should only be issued after the HCI_Inquiry command has been issued, an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs
exit 0
```

The first sentence occurs three times: under Inquiry Cancel (7.1.2), Periodic Inquiry Mode
(7.1.3) and Exit Periodic Inquiry Mode (7.1.4). The output above was produced from the
saved copy of that fetch, not from a second fetch.

**The emulator and the testers**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-060 | Four hook points: before a command, after a command, before an event, after an event. The hook returns a truth value | `read` | `emulator/hciemu.h` | 12-06 |
| F-061 | Before-command false: the command is neither executed nor answered. After-command false: executed, its Command Complete not sent. Before-event false: the command's completion function is not run. After-event false: the event is not sent. **Read for the default command path; a command with a completion function of its own is to be checked before a case relies on these meanings** | `read` | `emulator/btdev.c`, `run_hooks()` call sites | 12-07 |
| F-062 | No hook keeps an answer and sends it later; the one delay in the management tester sleeps inside the hook | `read` | `tools/mgmt-tester.c` | 12-06 |
| F-063 | The emulator reports the controller's scan state: `hciemu_get_central_scan_enable`, `hciemu_get_central_le_scan_enable` | `read` | `emulator/hciemu.h` | 12-06 |
| F-064 | The management tester is data-driven (`struct generic_data`) and already uses hooks; it has tests for an Inquiry Complete arriving between the scan-disable and its completion | `read` | `tools/mgmt-tester.c`; `49a70562f` | 12-06 |
| F-065 | 514 management-tester cases: 83.6 s in a virtual machine, 111.6 s under user-mode Linux, 42.6 s with time travel. Two other testers are slower with time travel than in a virtual machine | `ext` | `a7e9a42a7` (2026-10-29) | 12-06 |
| F-066 | Functional-test machines start lazily and are reused; thirteen functional test modules (corrected 2026-12-07 from fifteen, a miscount; the directory holds sixteen Python files, thirteen named `test_*.py` and three helpers); a marker for known failures | `read` | `doc/test-functional.rst`, `test/functional/` | 12-06 |
| F-067 | The emulated USB host controller has no isochronous transfers | `read` | `dummy_hcd.c` | 12-06 |
| F-068 | The project's upstream tests for the discovery race do **not** send Stop Discovery: "the kernel's LE scan timeout ends the discovery", and the Inquiry Complete is injected between the scan-disable that the timeout sends and its Command Complete. Their commit message names the kernel fix `96d006ae6445` (not in the clones read here) | `read`, `ext` | `tools/mgmt-tester.c`; BlueZ `49a70562f` | 12-07 |
| F-069 | Upstream's test runner: in the virtual-machine path the host's root is shared read-only and, when coverage is on, one build directory is shared writable; in the user-mode path the host is mounted through hostfs with a read-only boot argument, which is the guest's own setting | `read` | `tools/test-runner.c` | 12-07 |
| F-070 | The emulator defines ten controller types (one of them the withdrawn AMP type); the tester-facing list has nine | `read` | `emulator/btdev.h`, `emulator/hciemu.h` | 12-07 |
| F-071 | The emulator offers queries for its address, features, supported commands, scan state and advertising address, and none for the class of device it holds | `read` | `emulator/hciemu.h`, `emulator/btdev.h` | 12-08 |
| F-072 | Upstream's management tester is one source file of 16,801 lines, and registers its cases inside its own `main()`. (Counted again 2026-12-08 at the full revision id, 568,325 bytes, after one reviewer retrieved 15,584 lines; two other reviewers found 16,801) | `read` | `tools/mgmt-tester.c` | 12-08 |

**The sound server and the session policy**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-080 | Seven tests in the streaming test file; six assert a recorded signal at the receiving machine (F-083 says what "signal" means there) | `read` | `test/bluezenv/test_streaming.py` | 12-07 |
| F-081 | The daemon-restart test checks, after the restart, that the sound server and the session manager end cleanly (a signal or a nonzero exit raises). It checks nothing about connectivity or audio, and starts no stream before the restart. **Until 2026-12-07 this row said "asserts nothing after the restart"; that was wrong.** It was introduced as an expected failure because the session manager could crash; no such marker is in the file now | `read`, `ext` | same; `094cdbfb7` (2026-09-30) | 12-07 |
| F-082 | Switch to the headset profile 500 ms after a capture stream links; back 4 000 ms after the last unlinks; both are settings, and the switch can be turned off | `read` | WirePlumber configuration and `autoswitch-bluetooth-profile.lua` | 12-06 |
| F-083 | The signal check of those tests accepts any recorded block that contains a nonzero byte; the test's own comment says exactness cannot be checked because of encoding and underruns | `read` | `test_streaming.py`, `_record_thread()` | 12-07 |
| F-085 | The broadcast test carries its own note that it "is sometimes flaky" for a reason in BlueZ, with a workaround in the test | `read` | `test_streaming.py`, comment above the broadcast test | 12-07 |
| F-084 | The LE Audio profile-switch test makes one switch only: "switching back to the duplex profile does not complete here, the BAP reconfiguration gets no reply from BlueZ and times out" | `read` | `test_streaming.py`, docstring of `test_pipewire_bap_profile_switch` | 12-07 |

**Other tools**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-100 | The academic fuzzer for this host stack assumes a hostile controller; on Linux its detectors are the memory, lock and undefined-behaviour checkers, hung-task and stalled-work detection; 18 bugs over two systems; it does not mention the management interface | `ext` | the paper (WOOT 2026) | 12-06 |

Evidence for F-100 (2026-12-06; the paper's PDF from the conference's site, converted with
`pdftotext -layout`):

```
$ grep -n -E 'compromised HCI controller|We enabled KASAN|tion, and work queue stalls' paper.txt; grep -c -i 'mgmt' paper.txt
268:Bluetooth host stack by compromised HCI controller. Thus, […]
461:[…] We enabled KASAN, lockdep, UBSAN, hung task detec-
462:[…] tion, and work queue stalls in the Linux kernel, and ASAN in
0
```

(`[…]` marks the other column of the two-column page, cut here; `grep -c` exits 1 on a
count of 0, which is the result.) The "18 bugs over two systems" is from the paper's
abstract page.

**The main project's own records**

Read from the main project's records and not re-run by this sub-project (grade `rec`). Rows F-110 to F-117 stood in version 3.3 of the review document only; they were left out when the register was rebuilt for version 3.4, which still cited F-117. Restored here 2026-12-07, with F-118 added.

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-110 | A hand-written management-tester case exists in which the emulated controller never answers the class-of-device write; it fails on the base with status 0x05 (Authentication Failed) and passes with a one-line change of the mapping; the tester's other 526 cases are unchanged | `rec` | the issue register, entry for the timeout-status defect (2026-11-13) | 12-07 |
| F-111 | An emulation built 2026-11-13 (the real transport driver in a virtual machine, bound over usbip to an emulated controller that stops answering at a chosen resume) found three transport-driver defects and the timeout-status defect, and reproduced a fifth defect with a debug-only delay widening its window (3 of 3) | `rec` | the issue register (2026-11-13, 11-14) | 12-07 |
| F-112 | The founding failure: twelve occurrences, all on wideband voice links; with the upstream device-table entry, 74 links (50 wideband) without a timeout; the entry sets six things in the driver and the experiments removed one of them, so the firmware explanation is "the best reading, not isolated" | `rec` | the project's resume document, foundation | 12-07 |
| F-113 | The reversed-domain defect (a negative error number passed as a status byte in one management completion) is known from source, found by an outside reviewer, not reproduced | `rec` | the issue register (2026-12-04) | 12-07 |
| F-114 | Upstream's kernel CI selects testers by changed file: management sources run the management and mesh testers; transport drivers run none; unmatched files run all | `rec` | the project's register of upstream practice (checked there 2026-11-23 against the CI's configuration) | 12-07 |
| F-115 | Current testers fail many cases on older kernels on base and patched alike; a tester run can end with exit status 0 when the tester failed | `rec` | the same register (checked there 2026-11-23) | 12-07 |
| F-116 | The discovery race depends on the simultaneous-discovery quirk, which the device-table entry of F-112 sets; its upstream fix is another author's; a discovery stuck by it on the laptop was ended by a power cycle of the adapter (one event) | `rec` | the resume document; the status page | 12-07 |
| F-117 | The main project's own test suite reached the real machine wherever a redirection was missing: one run closed a live trial and wrote a fabricated results row; tests read the real system journal for weeks and one wrote twenty lines into it. An isolating instrument with a self-test was built afterwards | `rec` | the resume document, rules of the test suite; the instrument's header | 12-07 |
| F-118 | The transport emulation of F-111 runs wholly inside its guest. The emulated controller is a program started in the guest; it makes a socket pair and hands one end to the guest's own usbip virtual host controller through that controller's `attach` file. There is no usbip server, no network link and no process on the host side of the link. (Inference from this: what would reach a host is the same program started outside a guest, with privilege, on a machine where that virtual host controller is loaded) | `rec` (read in the project's record and script; not run by us) | `results/bt17-emulation-2026-11-13/README.md`; `harness/bt17-emu.py`, `attach()` | 12-07 |

Evidence for F-118 (2026-12-07, in the main repository):

```
$ grep -n -e 'inside the guest' -e 'socketpair' -e '/attach' results/bt17-emulation-2026-11-13/README.md results/bt17-emulation-2026-11-13/harness/bt17-emu.py
results/bt17-emulation-2026-11-13/README.md:13:  inside the guest. It speaks usbip to `vhci_hcd`, so the kernel sees a USB device:
results/bt17-emulation-2026-11-13/harness/bt17-emu.py:120:        kfd, self.sock = socket.socketpair()
results/bt17-emulation-2026-11-13/harness/bt17-emu.py:121:        with open(base + "/attach", "w") as f:
```

**Related entries in the main project's register of upstream practice**

That register holds facts about how the upstreams behave, checked by the main work. They
are not copied here. The ones this design leans on, and where:

| Entry there | Bears on |
|---|---|
| T-1, C-1: upstream's kernel CI runs the management tester (and the mesh tester) on any change to the management files | delivery: a native test in that tester runs on later patches without us (section 10, what a step leaves) |
| T-3, C-8: current testers fail many cases on older kernels and some checks fail on the base; "judge only the difference between base and patched" | iteration K1 begins with a run of the unmodified tester |
| T-5: the BlueZ testers never load the USB transport driver; the project's own evidence for that driver is an emulated USB device bound to the real driver over usbip, with the leak detector and the memory-error detector | the transport adapter (D3): an arrangement already used here, beside the one the design names |
| T-6: a tester run can end with exit status 0 when the tester failed; read its output | the verdict path of every step; with F-007 |
| B-1 to B-7: how a BlueZ test that accompanies a kernel fix is posted and named | the form of what a step leaves |
| P-3: the Bluetooth maintainers' tree is rebased; quote the mainline id | the ids in this register (see "Form", above) |
| X-2 (contested): whether a fix to a management status with a client-visible change belongs in stable | `BT-21` and the status-mapping table: a corrected status is itself a visible change |
| D-1: the sound server's project rules for what is filed there | iterations A1 and A2: what leaves for that project is the owner's to write and post |
| "Reported, unverified": that the kernel CI runs the management tester from BlueZ master, so a new case that needs an unapplied fix fails other people's CI | any native test for an unfixed defect (`BT-21`); unverified there, so a lead here |

**Where the two registers do not say the same thing** (left as they are):
- the management tester's case count: 531 there (T-3, runs of 2026-11-23), 514 in F-065
  (upstream's commit of 2026-10-29), "about 530" in the design. Different revisions and
  different ways of counting; none is wrong for its own date.
- T-6 and F-007 are different defects of the tester's accounting (the runner's exit
  status; unexpected statuses and failed set-ups), not one fact told twice.

**Leads (reported, not checked)**

| Id | Statement | From |
|---|---|---|
| L-01 | **Closed 2026-12-07 (F-032)** | — |
| L-02 | **Closed 2026-12-07 (F-033)** | — |
| L-03 | A report against the daemon: a failed stop leaves its "discovering" flag set. Two reviewers describe the report's state differently (open since 2024 with a fix referenced in October 2026; closed in July 2025 and cited again in October 2026). Not read by us | reviewers 1, 7 |
| L-04 | Discovery-state fixes by other authors, June–July 2026. Not found by a search of commit subjects | reviewer 6 |
| L-05 | A tester patch of 2026-12-03 drops a completion to test for a connection event | reviewer 8 |
| L-06 | **Closed 2026-12-07 (F-068):** the discovery race is neither history F5 nor F5b of the Stop Discovery contract; it happens when a discovery ends on its own | ours |
| L-07 | The one-line descriptions of the forty defects in the architecture documents, against the issue register | ours; the maintainer's check |
| L-08 | The standards body's qualification test material as a source of clauses; whether it can be read without membership | reviewers 2, 8 |
| L-10 | **Closed 2026-12-07 (F-069)** | — |
| L-15 | **No decision rests on these counts; the background says so since 2026-12-08.** The counts in the design's background (about 1,000 tester cases in 13 programs; ten status codes expected by no test; 29 quirks of which the virtual driver sets 4; 2 of 14 link-policy commands emulated): from a counting script on trees of 2026-11-23, by pattern matching; not re-run at the revisions of this page and without rows here | ours; reviewer 1 |
| L-13 | **Closed 2026-12-07 (F-118)** | — |
| L-16 | Two details given by reviewers and not checked, because the trees stored here hold neither that history nor that driver: that the handling of F-025 dates from a commit of 2020 (`adf1d6926444`); that the virtual controller driver sets no reset callback (F-020). That the USB transport driver sets one on the path the project's device takes is in the project's record (the emulation's description, F-118) | reviewers 1, 2 |
| L-14 | That file descriptors, daemon sockets and device nodes pass through an overlay to the real object | reviewers 6, 9; general knowledge, not checked here |
| L-09 | An emulated peer that can record received audio to a file | reviewer 9 |

## 15. The ballot: the design as numbered decisions

How to answer is at the top of this document. The column "because" gives the experience
or the fact a decision rests on; a dissent is most useful when it says which of these
reasons is wrong or no longer holds. Each decision is *settled* (on the ballot as
it stands), *provisional* (a go means: try it in the named iteration) or *open* (not on
the ballot). "Needed by" names the first iterations that depend on it.

### A. What the suite is for

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D1 | Its own ground is behaviour that is wrong without any detector noticing (a wrong status, a missing event, a stuck state, silent audio). Finding crashes from malformed input is left to existing fuzzers | Most of the roughly forty code defects that started this work were wrong behaviour around an interruption, and no crash detector reports a wrong status or a stuck state. Fuzzers already look for crashes; doing that again would add nothing | settled | all |
| D2 | No claim that every defect of a kind is found. "Exhaustive" is said only of a finite, listed set of situations | A bounded search says nothing outside its bound. The main project has had to retract claims of "never" that rested on one boot's count; the suite is built so that it cannot make that kind of claim | settled | all |
| D3 | Every iteration leaves something that is useful alone: a native test in upstream's form, a static rule, an emulator hook, a corrected clause, a reproducer, a written negative result | The general method may turn out to cost more than hand-written tests. If each step has left a test, a rule or a corrected clause, the work was worth doing either way; and small things that stand alone are what upstream accepts | settled | all |

### B. Rules of evidence

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D4 | What the code does today is never the judge of what is correct. It may decide where to interrupt | A contract learned from the code contains the code's defects. Two examples are already on record: the kernel answers a failed Set Device Class in a form the documentation does not give (F-027), and reports a silent controller as an authentication failure (F-029) | settled | all |
| D5 | Every clause carries a mark of its authority (specification; documentation; structural invariant; our reading; what the code does). A result against a clause that is only our reading is "agrees" or "disagrees with the proposed clause", never "violated" | More than once in these review rounds, clauses of ours were found marked as documentation that the documentation does not contain. A table that is only our reading, used as a judge, would send upstream a "violation" of a rule nobody but us wrote, and one such report costs more trust than many good ones earn | settled | K2 |
| D6 | A pass must be witnessed: the stimulus was realised, the target was exposed to it, the observer was alive. An armed injection that never fired proves nothing. A claim that something did *not* happen needs more than a live observer: support for the completeness of what was captured (F-013) | A test whose injection never fires passes every time. The main project's retracted claims include a deployment that had silently reverted and was read as an effect of the treatment | settled | all that run |
| D7 | Stored per run: results per property, with evidence and the authority of the clause. A single verdict is computed from them for display and is never the primary record | One run can hold a real disagreement of form, a clause whose authority is open, and a collector that failed later. One word for the whole run erases two of the three | settled | K1 |
| D8 | A violation seen on the base and on the changed tree is still a result; the difference between them only says what changed | The reply form of Set Device Class differs from the documentation on the broken tree and on the fixed one (F-027). "Only the difference counts" would hide exactly the result nobody had | settled | K2 |
| D9 | Facts the design leans on are in a register with grades, each with evidence that fits its grade (a re-runnable command for what was read in a repository; a saved source for what others published; a pointer for what is only in the main project's records); a grade is raised by doing, never by agreement; the design is changed only through the registers | The review rounds kept finding errors of fact that several readers had agreed with. Agreement did not catch them; re-deriving did (writing the commands found a wrong count, F-066). A fact is worth what was done to establish it | settled | all |
| D10 | A finding keeps apart the requirement violated, the mechanism once diagnosed, and how it was detected. The twelve properties are what the suite checks, not a list every defect must fit | The founding defect was a missing table entry, which no dynamic property detects, and one mechanism is often seen by several detectors. Filing by detector would misplace the first and split the second | settled | — |

### C. Contracts and scenarios

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D11 | Contracts in three layers: shared definitions and a status table; one row per command; a full contract only where a procedure has state of its own | The one full contract written so far is at its fifth draft, with errors found by reviewers in earlier ones, while most commands need only a form, a list of statuses and a probe. A document per command would cost more than the tests it serves | provisional: K2 writes the first row, K6 asks whether a full contract judges anything more | K2, K6 |
| D12 | A clause of a full contract takes precedence over the general status table where the requested effect is in place | The general table would call "success after the controller refused" wrong. But when an inquiry has ended by itself and the cancel is refused, success is the truthful answer, and the kernel gives it (F-025) | settled | K6 |
| D13 | A contract is identified by its exact revision; a corrected contract gives a new evaluation of the kept observation and does not rewrite the old result | A change of wording changes what an old result means. An upstream fix changed its own required outcome between its first and third posting (F-032); a contract of ours will do the same | settled | K2 |
| D14 | A perturbation says where it acts (command lost; answer lost; and the two delayed forms); its meaning is read per command before a case relies on it | A command that is lost and an answer that is lost leave the controller in different states, and the host owes different things after each. What a hook withholds also differs from command to command (F-061) | settled | K3a |
| D15 | A run is classed by the history that really happened (valid; a known deviation; hostile), not by how it was produced | A fault put in through a controller model can produce a history no real controller may produce, and then the normal guarantees do not apply. The discovery race stood under the wrong history until the reviewers of version 3.3 found it (F-068) | settled | K6 |
| D16 | No deadline is asserted that no source establishes. Until one is, a wait is an observation budget, and a stuck state is judged by the recovery probe and by truthful state | Two seconds is a timer of the kernel's, not a promise of the interface (F-020). A deadline we invent turns correct code into failing tests, and failing tests on correct code teach everyone to ignore the suite | settled | K2, K6 |

### D. Construction

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D17 | The suite is small parts in the manner of a distribution's packages, each with a stated interface, its own tests, its own development cycle and few dependencies. The aim is that the cost of a change stays local and the whole does not grow toward "everything depends on everything". Bounded dependencies are a means to that, not a proof of it | The owner's experience of how a program grown as one piece ends: every part comes to depend on every other, so the relations to keep in mind can grow with the square of the number of parts; each fix then needs knowledge of the whole, and a later split fails because the dependencies were never explicit. A suite meant to live for years starts where that is still cheap to avoid | settled as an aim; how well it holds is measured (D19) | all |
| D18 | Enforced: no cycles; no import across streams; use only through the stated interface; own tests that run without a user; exact revisions recorded | A rule that nothing checks decays. These are the ones that keep a later cut possible; without them the parts are parts in name only | settled | from the first shared part |
| D19 | Thresholds, not laws: a fourth direct dependency needs a written reason; reported at every iteration is who uses each shared part and how many users one change touched | A hard cap is met by a wrapper that hides the coupling instead of removing it, and a base part is properly used by many. What matters is how far one change travels, so that is what is counted | settled | — |
| D20 | A part is cut out when it has an interface testable alone and a second user or an inherent reason (the testbed, which every stream runs in). No machinery (manifests, checker) before there are parts to check | An interface drawn before anything uses it is a guess, and a wrong guess is itself coupling. The map of parts in earlier versions was withdrawn as a list of things to build for this reason | settled | — |
| D21 | Three tiers: private to a stream; shared by named streams; base, only what every stream needs | What two kernel streams share is not thereby something the audio stream needs. Without tiers, everything shared drifts into the base, and the base becomes the monolith | settled | — |
| D22 | The record format is an envelope only (format version; source; local sequence number; clock domain and time; payload reference; evidence health), with payloads that belong to their boundary. It starts private to stream K, becomes a shared part of the streams that write traces when a second one does, and is base only if every stream needs it. After three different streams have each written a trace it may be made stable, and only through D47: reviewed, with compatibility tests of its own | A socket cookie, a USB transfer and an audio sample have nothing in common except order, source and whether the capture was complete. A common format that knows more than that ties every stream to every other | provisional: K1, T1, A1 | K1 |
| D23 | Checks live with the stream that needs them; in stream K inside the native tester, with the raw evidence kept. A check becomes shared when a second stream needs the same one | The rival of every tabulated check is a hand-written case in upstream's tester. If the check lived elsewhere, each would exist twice, and the comparison of cost would be unfair to both | provisional: K2, K4 | K2 |
| D24 | The first adapter is tried inside upstream's existing management tester; a sibling tester only if that proves structurally wrong, and then the reason is evidence | Upstream's tester already has the event loop, the emulated controller and over five hundred cases, and it runs in upstream's own automation. A new runner would have to earn all of that again before it tested anything | provisional: K1 | K1 |
| D45 | **Development locality** is a requirement: a part can be understood, changed and verified from its own source, interface and tests and the interfaces of what it declares, so that work can be given out in small, well-scoped tasks to several implementers at once, each doable with modest effort and little context, the quality secured by the card and its acceptance test. Measured by how many parts an ordinary change touches | The work is to be done by several implementers at once, each with a narrow task and little context. That is possible only if a part can be judged from what is next to it | settled | all |
| D46 | A part is built and tested seeing only what it declares, in the testbed; an undeclared dependency fails | A list of declared dependencies is believed, not tested. In a clean environment an undeclared one is simply absent and the build fails; this is what makes a distribution's packages independent in fact and not only on paper | settled; applies from the first part cut out | — |
| D47 | An interface is provisional (first user defines it; at most two build against it), then candidate (two different users have exercised it), then stable (reviewed, with compatibility tests); only a stable interface is built against by many at once | Work is cheap to give out in parallel, and a dozen implementations against an interface that is still moving are a dozen incompatible ones | settled | K4 on |
| D48 | Three levels of checking: a part's own tests; its direct users' tests when its interface changes; runs across parts at intervals | A part's own tests cannot see a shared clock, a reset or a lifecycle that crosses parts, and running everything on every change would undo the locality. Three levels put each check where its cost belongs | settled | — |
| D25 | What reaches upstream is small and stands alone: a fix, a native test, where wanted an emulator feature. Nothing upstream depends on this suite existing | Maintainers review small things that stand alone, and nothing of theirs may come to depend on a private suite. The main project's kernel fix and its eleven BlueZ commits reached upstream in that form | settled | all |

### E. Isolation

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D26 | The guarantee: outside an expressly authorised hardware experiment, a run makes no persistent change to the host's files, services or devices except in one declared result directory, and reaches no undeclared host resource, for reading either. Where this cannot be set up, nothing runs | The main project's own tests once closed a live trial, wrote a fabricated row of results and read the real system journal for weeks (F-117). A suite that drives a kernel can damage its machine, and can quietly test that machine in place of its fixture | settled | all that run |
| D27 | Isolation is a tested capability: a versioned testbed profile with probes that do leak and must each be caught, checked from outside; every run records its profile | Those accidents happened because redirection was opt-in and nobody tested the boundary, and the instrument built afterwards needed tightening more than once. A boundary that is not probed is only assumed | settled | X1 |
| D28 | Which mechanism makes the boundary (a virtual machine around the whole run; a container; unprivileged namespaces) is decided by X1 on the machine at hand. Preference, not yet decision: the heavier, proven boundary unless the lighter one passes every probe | Whether unprivileged namespaces can be used differs between distributions, a container shares the host's kernel, and a virtual machine can be handed the host's root (F-069). Reviewers differ on the choice, and only the probes on the machine at hand can settle it | **open** | X1 |
| D29 | Outside an expressly authorised hardware experiment, the kernel under test is a guest's. The first profile is upstream's virtual-machine runner with coverage off, inside an outer confinement: the bare runner shares the host's root with its guest (F-069) | A defect in the kernel under test must not be a defect in the machine that runs the suite. Upstream's runner already provides a guest; with coverage on it shares one directory writable (F-069), hence coverage off | provisional: X1 | X1, K1 |

### F. Process

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D30 | Work runs as independent streams (what is known; management interface; USB transport; audio; sequences against a model; static search). Independent means: each builds, runs and checks against pinned versions without an unfinished part of another | One stream's delay or failure must not stop the others, and several implementers must be able to work at once. Streams that need each other's unfinished parts are one stream | settled | all |
| D31 | Iterations: one question each; prediction, acceptance and stop condition written first; each ends with something that works; five possible endings, one of them "could not be made trustworthy within its allowance: approach suspended" | An experiment that can only succeed teaches nothing, and one without an allowance is repaired for ever. Writing the prediction and the stop condition first is what makes a negative result a result | settled | all |
| D32 | Each stream starts from something that already works (a seed), which is history and not yet part of the suite; nothing shared is built ahead of its second use | The tools the main project built for single defects work (one emulation found four defects in two days, F-111), but they were occasional: no stated bound, no account of what they missed, never run again. Starting from them keeps something running at every step. Building shared machinery ahead of its use is how a framework that tests nothing gets built | settled | all |
| D33 | An iteration is split into work packages small enough to be given out in parallel (section 10): one goal, pinned inputs, the files it may touch, acceptance criteria that exist beforehand and are checked outside the implementer's reach (for a change of executable behaviour, a test seen to fail first; for reading, measuring, reproducing or qualifying, that the procedure was followed and the evidence supports the result, a negative result included), what is out of scope. Judgements about what is correct (clauses, authority, verdict rules) are not given out | A pass reported by whoever did the work is not a pass: the main project has a fabricated result in its history. And the costliest errors of these review rounds were in judgements of what is correct, which is why those are not given out | settled | all |
| D34 | Controls: the project's own fixed defects calibrate; a claim beyond calibration needs a control chosen by someone else under a written protocol | The project's own fixed defects shaped the checks. Passing them shows that the suite recognises what it was built around, and nothing about defects it has not seen | settled | K4 on |
| D35 | Cost comparisons record shared investigation apart, reverse the order of writing on the next procedure, and treat one pair as an observation | Of two things written one after the other, the second is always cheaper, because the investigation was done for the first. Unless the order is reversed, the comparison measures the order | settled | K4, K5 |
| D36 | No stream has priority; the transport stream, whose seed has already found defects, does not wait behind the management stream | The transport emulation is the only seed that has already found defects. Making it wait behind the stream with the subtler questions would delay the most direct test of what systematic use adds | settled | T1 |

### G. The first iterations

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D37 | X1: qualify the launch profile the next run will use, with the probes of 8.4, in this order: the probes shown to work in a disposable environment that shares nothing with the host; the profile shown to start, with a fixture program; the probes run inside it and judged from outside; only then a Bluetooth tester in it | Nothing may run before it is shown to run isolated (D26), and the cheapest moment to learn that the boundary cannot be built as hoped is before anything depends on it | settled | — |
| D38 | K1: on the existing silent-controller case for Set Device Class, a monitor-channel observer; one question (what does it establish: emitted, received, delivered, and for which socket); a base run of the unmodified tester first. A captured reply is evidence of an emission; that there was exactly one is not claimed from the monitor alone (F-013) | On paper, the place where a reply can be observed was wrong until the reviewers of version 3.3 found it. So the first step only observes, and asks what the observation establishes, before anything is judged by it | settled | — |
| D39 | K2: three results reported apart on that case: a kernel timeout witnessed; the status against the proposed table; the reply's form against the documentation, expected to differ on both trees. The chosen mutant (Timeout changed to Failed) counts as detected only by the check whose own result changes, which here is the existing exact-status case | The existing hand-written case asserts one status. The same run holds three separate results, one of them not known to us before these reviews (F-027). Reporting them apart is the first test of whether the method says more than its rival | settled | — |
| D40 | T1: the project's transport emulation made re-runnable with both ends of its link inside the testbed | The instrument that has found the most is the one to make repeatable first; there the question "what does systematic use add to occasional use?" can be asked most directly | settled | — |
| D41 | A1: one existing audio test run four ways (muted; wrong device; unrelated nonzero signal; stale content) to find what its check establishes. Wrong device and stale content are judged from a fixture record of receiver and phase, not from a labelled file; what the sample check distinguishes and what the live fixture established are reported apart | The existing audio check passes on any nonzero byte (F-083). If it cannot tell the right signal from a stale or a foreign one, every later audio result is in doubt, so that is found out before anything is built on it | settled | — |
| D42 | Q1: a set model with generated sequences for advertising instances, against hand-written sequence tests of the same commands | One known defect confused a count with an identifier (the hidden advertising instance). Errors of that kind live in sequences of add, remove and list, which a small model generates and hand-written cases rarely cover | settled | — |
| D43 | S1: one written pattern over the management source (an internal error number where a protocol status is expected), with a known positive and named negatives | One defect of this kind was found by a reviewer reading the source. A written pattern can look for its siblings in an afternoon, with no testbed at all | settled | — |
| D44 | H2: the table of known defects by what each needs and how it was found; bounds from it are provisional until checked against defects found by others | The bounds of every stream (how many faults, how many actors) should come from what the known defects needed, not from taste; and which instrument found what shows where effort pays | settled | — |

### Open, on purpose (not on the ballot)

| # | Question | Decided by |
|---|---|---|
| O1 | Which isolation mechanism (D28) | X1 |
| O2 | Whether anything shared survives a second procedure of another form, and so whether there is a "row format" at all | K4, K5 |
| O3 | Whether a generated or tabulated case ever costs less than a hand-written one for the same obligations | K4, K5 |
| O4 | What the record envelope must hold | K1, T1, A1 |
| O5 | Which rows of the status table the maintainers accept | asked upstream; K2 supplies the observation |
| O6 | Whether the Set Device Class reply form is a defect of the code or of the documentation (candidate DD-0001, section 11) | the maintainers |
| O7 | How faults are combined beyond single ones | after K4, from H2 |
| O8 | Whether an answer can be delayed without an emulator change | K3b |

### The ballot on version 3.4.3

All seven voted on version 3.4.3 on 2026-12-08. No reviewer asked for a redesign, a new part, a new property or another round on the whole text. Every block came with a counterexample and a small correction, and every one is taken; none is rejected. **Decisions whose text or application changed, and which come back for recheck:** D6 (as applied in K1), D9, D21, D22, D23, D26 and D27 (as applied in X1), D29, D33, D37, D38, D39, D41. Votes on all other decisions stand.

| reviewer | answer on 3.4.3 | decisions blocked | dissents recorded |
|---|---|---|---|
| 1 | go, dissent recorded | none | the first cards: K1-b with K1-c; K1 with Q1 in one tester |
| 2 | go on the foundation and the component model; four blocks | D33, D37, D38, D39 | D12, D15, D22, D23, D34, D41 |
| 3 | go on all else; six blocks | D26 with D27 and D37; D33; D21 with D22; the cards K1-b and K1-d; D23; D9 | none |
| 6 | go on every decision | none | D29, D38; D22 and D23 as before |
| 7 | go on all else; three blocks | D37, D39, D41 | the earlier reservation on D22 and D23 withdrawn as met by D47 |
| 8 | go on all else; four blocks | D6 with D38; D9; D22; D33 | D13 with D23 |
| 9 | go on all else; two blocks | D27 with D37; D38 | none |

### The recheck of version 3.4.4

Six of the seven rechecked version 3.4.4 on 2026-12-08. Five answer go with no row held. Reviewer 3 holds four rows, each on a sentence elsewhere in the text that still said what the correction had removed; those sentences are changed (errata E1 to E4). Reviewers 2, 6, 7 and 8 listed further seams and inputs without holding anything; they are taken too (E5 to E16). No reviewer asks for another round on the whole text; several ask that the next thing they see be an iteration's record.

| reviewer | answer on 3.4.4 | rows held | dissents |
|---|---|---|---|
| 1 | go, dissent recorded | none | card K1-b beside the unmodified base |
| 2 | go; all four blocks withdrawn | none | D6 (new). D12, D15, D23, D34 kept. D22, D41 withdrawn |
| 3 | go on C4, C5, C6, C8 | C1, C2, C3, C7, each on one or two sentences that had not caught up with the correction | none |
| 6 | go on all eight | none | D29, D38, and D22 with D23, all withdrawn |
| 7 | go; three blocks withdrawn | none | none |
| 8 | go; four blocks withdrawn | none | D13 with D23 kept, for K2 to settle |
| 9 | not received when this was written | | |

### What reviewers agree on

As summarised by reviewers 1, 2, 3 and 6 before the ballot, each speaking of all seven. The ballot on version 3.4.3 bore it out: no reviewer blocked any of these nine as such. The blocks that fall under a row (the order of X1 under row 5, the acceptance rule under row 7) concern how it was applied, and are corrected.

| # | Agreed | Decisions |
|---|---|---|
| 1 | The owner's aims stand, and nobody blocks them: change that stays local; parts with their own tests and versions; work divisible into narrow tasks for several implementers; an isolated testbed; iterations that start from something working | D17, D45, D33, D26, D31, D32 |
| 2 | Three direct dependencies is a threshold that asks for a written reason, not a cap. The bound on edges is arithmetic; the cost of maintenance is measured, not claimed | D19 |
| 3 | Three things are kept apart: a role named in the design; a part cut out when it has earned it; a task given to one implementer. Twelve implementers do not require twelve parts | D20, D33 |
| 4 | Streams are independent in building and running against pinned versions. A fact found in one may correct another, and a conclusion that compares two may wait for both | D30 |
| 5 | Isolation is a property with tested profiles. The kernel under test is a guest's. The mechanism for host-side work is chosen by probes, the same for every candidate | D26 to D29 |
| 6 | Nothing shared is built before its second use. The first wave builds no generator, no shared monitor, no checker of parts and no frozen record format | D20, D32 |
| 7 | A task's pass is established by someone other than its implementer | D33 |
| 8 | The corrections of fact from the 3.3 round, as listed in the register (where a reply can be observed; overlapping requests; the reply form of Set Device Class; the discovery race; two timeout sources; the status table as a proposal; what the audio check accepts) | D9 |
| 9 | The answer to this text is one of three: go; go with a dissent recorded; block, with a concrete failure and the smallest correction. A preference for another way is not a block | — |

### Known disagreements, each with its control

Differences between reviewers that are known, are not blocks, and are not resolved by this text. Each has what was decided here and what would reopen it.

| # | Topic | Positions | Decided here | What keeps it under control |
|---|---|---|---|---|
| 1 | A further full text, or errata and a start | 1: errata and four tasks at once. 6: one more round, provided it adds nothing. 2, 3, 7, 8, 9: a self-contained text and a ballot | the owner asked for a self-contained text and a go from each reviewer | the stop rule (no further round on the whole design unless this one changes an experiment, a boundary, a rule of evidence or the isolation guarantee) and the rule against additions |
| 2 | The number of direct dependencies | from a firm cap to "only that undeclared use must fail" | D19: a fourth needs a written reason; no wrapper is built to keep a count | measured each iteration: parts edited, as against only retested, after an interface change |
| 3 | When an interface is fixed | 1, 6: an interface drawn early becomes the coupling. 2, 9: a minimum must exist before implementers diverge | D47: provisional, candidate, stable | a card that forces two implementers to invent one interface counts against the split (question 1 below) |
| 4 | A shared record format | 1: none yet. 2, 3, 8: a small envelope with payloads per boundary | D22: an envelope only, provisional, written by K1 for what K1 needs | made stable only after three different streams have each written a trace, and through the gate of D47 |
| 5 | Where a check runs | 6: inside the native tester. 2, 3, 8: so that it can also be re-evaluated later | D23: inside the tester, with the raw evidence kept | a second stream that needs the same check |
| 6 | The isolation mechanism | 6: a proven tool for host-side work, the virtual machine first. 2, 8: the user-mode path too, once confined from outside. 8: a container is made of the same namespaces and is not stronger for its name | D28 open; D29 | the probes of X1, the same for every candidate |
| 7 | How wide the first wave is | 1: four tasks. 7: five. 8: eight. 2: nine. Here: X1, then the first iteration of each of six streams | each first iteration is on the ballot by itself (part G). Two of reviewer 1's four are already done by reading (H3; F-080 to F-085) | a go is per stream; the owner starts each iteration; a BLOCK holds only what it names |
| 8 | When defects fixed by others are sampled | 1: not in the first wave. 2, 8: a small draw early | D34: before any claim beyond calibration, drawn by someone else | it gates no first iteration |
| 9 | The words of the third answer | 2, 8: "go with conditions". 3, 6, 7: "go, reservation recorded" | a condition that needs the text changed first is a BLOCK; any other is a dissent recorded | — |
| 10 | Whether upstream is shorter of findings or of review | open between reviewers | not decided | nothing in the first wave depends on it |
| 11 | How to split the first cards of K1 | 2: pin a minimal interface and run the cards in parallel. 3: drop the envelope card. 6: decide the envelope's minimum, then K1-b, then K1-c. 8: one implementer, or pinned interfaces | one example record pinned first, then K1-b, then K1-c; no envelope card | the first merge of K1's work. If the two cards prove separable, they are split at the next occasion |
| 12 | Whether the last edits need another text | 3: local edits, and only the changed passages back. 2, 6, 7, 8: errata without another ballot | the errata are applied in version 3.4.5 and listed on one page that holds only the changed passages; nobody is asked to read the text whole again | — |

### Recorded dissent

One row per dissent: the decision, the reviewer, the dissent in a sentence, the observation
that would settle it, and the iteration that could supply it. Three were given before the
ballot; the others are from the ballot on version 3.4.3 (2026-12-08). "Taken into the
correction" means the text was changed to meet the dissent; the row stays, with the
observation that would show whether the change was enough:

| Decision | Reviewer | Dissent or reservation | Settled by |
|---|---|---|---|
| D22, D23 | 7 | **withdrawn by reviewer 7 on 2026-12-08 as met by D47.** It was: go, with a reservation on the boundary shared by observation and judging: approve a narrow experimental interface now, and require evidence from a second user before several implementers build against it as stable | D47 states this; K1 and K2 supply the first user, T1 or A1 the second |
| D22, D23 | 6 | **withdrawn by reviewer 6 on 2026-12-08: stated by D47 and by D22 as reworded.** It was: the interface between observing and judging stays provisional until a second user has exercised it | D47 states this; K1 and K2 supply the first user, T1 or A1 the second |
| the cards of K1; K1 and Q1 | 1 | the sketch let K1-c run beside K1-b, whose input it feeds; and Q1 and K1 both go through upstream's tester and could meet in one file | taken into the correction (K1-c after K1-b; Q1's adapter in a file of its own). The observation stays: a start of the first wave in which two implementers edit one file, or stop to agree an interface no card stated |
| D12 | 2 | that the requested controller effect is in place is not always enough for success at the higher layer; other obligations of the procedure may remain | K6 meets a history in which the controller's state is right and the operation still rightly fails |
| D15 | 2 | some histories have a legality the specification leaves unsettled; they should be neither "valid" nor "hostile" by default | a scenario whose legality cannot be established from the specification |
| D22 | 2 | **withdrawn by reviewer 2 on 2026-12-08: met by D22 as reworded, with D47.** It was: three streams writing traces is a good minimum before the envelope is frozen, and not sufficient by itself | the traces read side by side, with compatibility tests (D47). Taken into D22's wording |
| D23, D13 | 2, 8 | keeping the raw evidence does not by itself make a later re-evaluation practical, and D13 promises one | K2: whether its kept observations are enough to judge status, form and socket again after a contract revision. If not, the record is corrected before it is treated as stable |
| D34 | 2 | a withheld control is needed for claims of generality or sensitivity, not to confirm one newly found defect | a new violation reproduced and diagnosed without such a control |
| D41 | 2 | **withdrawn by reviewer 2 on 2026-12-08: met by the correction of card A1-a.** It was: files can show what the signal comparison does; they cannot show routing or freshness in a live stream | A1's live controls. Taken into the correction of card A1-a |
| D29 | 6 | **withdrawn by reviewer 6 on 2026-12-08: met.** It was: the bare runner cannot pass the marker probe, because its guest's root is the host's; so the first profile is the runner inside an outer confinement, and the open question of mechanism is on K1's path | taken into the correction. The marker probe on the bare runner would confirm it |
| D38 | 6 | **withdrawn by reviewer 6 on 2026-12-08: met.** It was: K1-b, K1-c and K1-d cannot run side by side; and "inside the tester" is one file of 16,801 lines | taken into the correction. The first merge of two of these cards |
| D6 | 2 | agreement between two observation paths that can each lose a reply does not establish completeness: both can lose the same one | evidence that the boundary at which absence is claimed cannot lose the event silently under the conditions tested. Taken into the wording; it matters only when an iteration claims absence or uniqueness |
| the card of K1-b | 1 | K1-b was allowed beside K1-a, which records the unmodified base; run together on one tree, the base is not unmodified | taken into the correction (K1-b is built into the tree only after the base is recorded). A base log that already contains the observer's call would show the correction was not enough |
| the round itself | 1 | a further version of the whole document invites new commitments for the next round to take apart; the agreed corrections should have been issued as errata and the first tasks started | the test this row set was whether the sign-off round would change an experiment, a boundary, a rule of evidence or the isolation guarantee. It did (the order of X1, the cards of K1, what a monitor record shows), and reviewer 1 answered it with a go. From here only the changed decisions are rechecked; no further round on the whole text is held |

### Two questions to every reviewer, beside the ballot

1. Name any two pieces of work that the plan calls independent and that would, in
   practice, force their implementers to agree an unsettled interface or to edit the same
   part.
2. Does the design let many narrowly scoped, separately testable tasks be given to
   separate implementers without frequent coordinated changes across unrelated parts? If
   not, what is the smallest correction?

## Appendix A: the defect labels used

| label | one line (the project's own description) |
|---|---|
| `BT-8` | management commands pending at power-off were answered "success" with an empty payload; the daemon then read fields that were not there. Fixed upstream by the project's patch |
| `BT-9` | when a discovery ends on its own (the kernel's scan timeout disables the scan; no Stop Discovery is sent) and an "inquiry complete" arrives between that scan-disable and its answer, discovery stays marked as running and every later Start Discovery is refused. Only on controllers with the simultaneous-discovery quirk. Fixed upstream by another author; the upstream test is the project's |
| `BT-21` | a command that timed out is reported to userspace as "Authentication Failed"; by reading, so are the controller's own timeout statuses on the kernel's synchronous path |
| `BT-30` | a negative kernel error number is passed where a one-byte protocol status is expected, in one management completion. From source; not reproduced |
| `CO-02` | a new voice-link connect was handed a link object that was being torn down |
| `CO-26` | a failed "add" in the mesh path was reported to nobody |
| `CO-38` | a listing of advertising instances compared an instance number with a count, so a lone instance 2 was not listed. Fixed upstream by the project's patch |

## Appendix B: glossary

| term | meaning here |
|---|---|
| management interface | the kernel's control socket protocol through which the daemon configures adapters |
| emulated controller | a software Bluetooth controller in the BlueZ tree that the kernel talks to as if it were hardware |
| row | the short per-command contract of 5.1 |
| checkpoint | an observable, holdable point at a boundary, recorded from a healthy run |
| perturbation | a named disturbance applied at a checkpoint, with the place where it acts |
| adapter | the code that applies perturbations and observes at one boundary |
| witness | evidence in the trace that a step of the scenario really happened |
| bound | the finite set of perturbations, checkpoints and configurations a result covers |
| campaign | a class of histories: valid, known deviation, hostile |
| regime | a kind of build and execution with its own detectors and its own claims (section 9; earlier versions used another word for it) |
| part (component) | a small piece of the suite with a stated interface, its own tests and a version, cut out when it has earned it (8.3) |
| work package | one small task with pinned inputs, the files it may touch and an acceptance test, given to one implementer (10.2) |
| monitor channel | the kernel's read-only channel on which a copy of a management message is emitted, with the socket it belongs to. The copy is made separately and can be missing (F-013): the channel shows what was emitted, not that nothing else was |
| interface | what a component offers its users; distinct from a procedure contract, which is what the stack owes its clients |
| seed | something that already exists and works, from which a stream's first iteration starts |
| iteration | one strengthening of a component or stream that begins and ends with something working (10.1) |
| stream | an independent line of work, able to build, run and check against pinned versions without an unfinished part of another (10.1, 10.3) |
| testbed | the isolated environment in which the suite's code runs, in a named, versioned profile qualified by probes (8.4) |

---

*Version 3.4.5, complete as of 2026-12-08. It is version 3.3 corrected after seven reviews and
their cross-review, with the owner's requirement of divisible work, a reason beside each
decision, the corrections of the ballot on version 3.4.3 and the errata of the recheck of
3.4.4. It is not edited afterwards. It replaces all earlier versions. Nothing of the suite
has been built or run; section 14 says how well each thing it leans on is known.*
