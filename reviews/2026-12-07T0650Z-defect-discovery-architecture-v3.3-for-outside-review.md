# The defect-discovery suite for the Linux Bluetooth stack: architecture, version 3.3, for outside review (2026-12-07)

**To the reviewer.** This document is self-contained. You need no repository and no earlier
text, and you are asked not to look for one. It is the architecture of a planned suite
whose purpose is to find, and where possible prevent, whole kinds of defects in the Linux
Bluetooth stack: the kernel's Bluetooth core and drivers, the BlueZ daemon, and the sound
server above it.

**Status.** This is a developed proposal, reviewed as text and open to revision. **Nothing
in it is empirically established:** no generator, runner, oracle or campaign described
here has been implemented or run. What exists is: the defects that motivate it; a handful
of tests and one emulation that the project built for single defects, which run today and
are the starting points named in section 10; a script that counts interfaces in the
upstream sources; one written contract; the tables in section 5; and a register of facts
(section 14), each read from documentation and source with its command.

**History.** A vision (5 December 2026) was reviewed by seven outside reviewers; they then
reviewed each other's reviews; a first architecture and a second were each reviewed in
turn, and the reviews of the second were themselves cross-reviewed. This third version was
**written afresh**, not patched, because patching had left contradictions; 3.1 added what
that last cross-review settled. The reviewers were then asked, in place of another review,
to research what is already known outside and how to build the suite in steps. **Version
3.2 is the result:** the architecture of 3.1 with three statements corrected, its one-piece
pilot replaced by a plan in steps (section 10), and its list of unverified statements
replaced by a register of facts with grades (section 14). **Version 3.3** follows a
self-review of 3.2 against the main project's own records, which found the document
ignorant of work the project had already done, and four requirements of the project's
owner: that everything be built in iterations starting from something that already
works; that the work run as independent parallel streams; that the suite be made of
loosely coupled components, each with its own tests and version, as the packages of a
software distribution are; and that nothing of the suite be able to write to the machine
it runs on. Sections 8.3 to 8.5 and section 10 are new; 13.2 lists what else changed.
Section 13 records what all the rounds settled, so that a reader can see why the design
has its shape without reading them.

**If you have reviewed an earlier version:** the last one any reviewer saw was version 2.
What changed since is listed in section 13, and the research round is 13.1. Please check
that what you said was taken as you meant it, or refused for a reason you accept.

**What we ask this time.** Earlier rounds asked what to add. Every reviewer has since
warned that the design is "over-determined by review and under-determined by experiment".
So this round asks for **attack, not addition**:

1. a statement here that is **false** against a source you can check (documentation,
   kernel or BlueZ source, a specification);
2. two statements here that **contradict each other**;
3. a decision that will be **expensive to reverse** once code exists, and that you would
   make differently;
4. an **iteration of the plan** (section 10) whose question is the wrong one, whose prediction
   cannot fail, whose stop condition would never fire, or which cannot decide what it says
   it decides;
5. a row of the **fact register** (section 14.2) that is false, or graded higher than its
   source allows;
6. the **component model** (8.3, 8.4): where coupling will creep in although the rules
   forbid it; a stream that is not in fact independent; an iteration that does not start
   from something working; a way through the **isolation** of 8.5.

The questions are in section 15. Section 14 says how well each thing we lean on is known.

Labels such as `BT-9` are the project's own names for defects it found; appendix A
explains each one used.

## Contents

1. Background: the evidence, and what exists upstream
2. What is claimed, what is not, and the rules of conduct
3. The records: scenario, observation, finding, defect, prevention
4. The properties (the oracles)
5. Contracts: a row first; normal and fault; three tables read from the sources
6. Scenarios and perturbations
7. Evidence: trace, witnesses, verdicts, coverage, replay
8. Components: roles, loosely coupled packages, the component map, isolation, what is reused
9. Execution regimes
10. The plan: independent streams, each built in iterations from something that works
11. From a finding to prevention and to upstream
12. The known defects against the design (acceptance matrix)
13. What earlier review rounds settled, and what was not taken
14. Risks, and the register of facts with their grades
15. Questions for the reviewer
- Appendix A: the defect labels used
- Appendix B: glossary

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
| the emulated controller | hooks before and after each command and before and after each event. A hook returning false before a command means the command is neither executed nor answered; after a command, that it is executed and its answer not sent; after an event, that the event is not sent. No hook keeps an answer and sends it later. The emulator can be asked for the controller's scan state. Ten controller generations |
| simulated time | with a user-mode kernel, logical time advances without waiting, and protocol timing under the test's control can be reproduced. CPU scheduling inside the kernel is not thereby controlled |
| functional suite (BlueZ tree) | several virtual machines, each with real kernel and daemon, joined by one emulated controller or by real controllers; 49 tests in thirteen modules. Machines are started lazily and reused between tests; a marker exists for known failures |
| whole-stack tests (PipeWire tree, revision of 2026-11-22) | seven tests on that environment: streaming for A2DP, LE Audio and hands-free; a restart of the Bluetooth daemon under a running client; two profile-switch tests. Six of the seven assert a recorded signal at the receiving machine; the restart test asserts nothing after the restart |
| fuzzers | the kernel fuzzer (syzkaller) with Bluetooth descriptions; an academic state- and configuration-guided fuzzer for this host stack (FuzzBT, 2026). Their oracles are diagnostic: memory, lock, undefined-behaviour, hang and stall detectors. The academic fuzzer assumes a hostile controller and does not exercise the management interface. Neither has a semantic, recovery or data-plane oracle |
| instrumentation in the testers' kernel configuration | memory-error detector, lock prover. Not enabled there: leak detector, data-race detector, undefined-behaviour checker, fault injection, coverage |

**Beside upstream: what this project already built, one defect at a time.** A few
hand-written tester cases (among them the upstream tests for the discovery race, and a
case in which the emulated controller never answers one command); an emulation of the USB
controller bound to the real transport driver over the network-USB mechanism (usbip) in a
virtual machine; an isolating instrument for its own test suite (8.5). Each was made for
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

**Rules of conduct.**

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
9. **The suite is components, not a program** (8.3): few dependencies each, no cycles, own
   tests, own version. Streams of work are independent of one another (10.1).
10. **Nothing of the suite can write to the machine it runs on** (8.5). Isolation is built
    in from the first iteration, not added after the first accident.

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
| **property violated** | exactly the list of section 4 | the oracle that sees it |
| **mechanism** (optional, after diagnosis) | missing reference; premature destruction; reuse of a dying object; lost wake-up; missing completion; wrong translation between error domains; domain confusion; stale event applied; partial commit; missed notification; ... | the prevention to look for |
| **trigger** | second request; message lost, late, duplicated, reordered; error from below; ending (close, peer loss, power-off, removal, death of a process, rfkill); suspend and resume; restart of one party; resource exhaustion; edge value; malformed input; configuration; version change | the generation policy |
| **boundary and object** | air to controller; controller to transport; transport to kernel core; core to sockets and management interface; daemon to D-Bus clients; daemon to sound server; sound server to session policy and applications; disk to daemon. Objects: request, connection, channel, advertising set, transport, USB transfer, bond | the adapter, and the owner of a fix |
| **context** | controller capabilities and quirks; transport; kernel configuration; profile; number of clients, devices, adapters; versions | applicability |
| **reach** | who can cause it: a local unprivileged client; a paired peer; an unpaired peer in range; the controller or a USB device; only a privileged synthetic controller. Separately: does it occur in ordinary use | priority and the reporting route |
| **origin** | original; regression; backport without its dependency; fix-induced | the process remedy |

Three kinds of thing do not fit and are recorded as such: policy that works as designed
and still hurts the user; wrong static data (a missing device-table entry); defects in
tests and tools.

**A defect classified, as an example.** `CO-02`: a new voice-link connect was handed a
link object that was being torn down. Property violated: lifetime, correlation, recovery.
Mechanism: reuse of a dying object. Trigger: a second request during an ending. Boundary
and object: kernel core; a connection that is the child of a data link. Reach: ordinary
use, local client. Origin: original.

## 4. The properties

A property is something that must hold of an execution. This list is also the list of
values of the facet "property violated" (section 3); the two are one list.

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
(2 seconds at the inspected revision), not the tester's timer. Otherwise the path under
test was never reached.

### 4.2 What cannot be observed is not asserted

A tester cannot read the kernel's list of pending management commands. So P6 for that list
is claimed only as far as it shows from outside (no further reply; the leak detector
silent; a later command accepted), until a tracepoint or test hook exists.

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
measured (10.4); if it grows, the abstraction is failing even when no code changes.

### 5.2 Normal contract, fault contract, open clauses

A guarantee conditional on an assumption cannot be demanded once the assumption is broken
on purpose. So each contract, row or document, has three parts:

- **normal:** under behaviour of the environment that the specification permits, the
  functional outcome;
- **fault:** under each *declared* deviation, what must still hold. The baseline, common to
  all contracts: P1, at most one terminal outcome of the right shape (P2), no success for
  what did not happen (P3), a bounded ending or a declared failure (P4), P5, P11, bounded
  resources, P9 where independence is promised, and P10 once the environment behaves again;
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
| `[read]` | our reading; **draft until the maintainers confirm it** | none yet |
| `[obs]` | what real hardware was seen to do | describes an environment; creates no duty for the host by itself |
| `[char]` | what the code does today | **none.** Listed so that a gap between the code and a normative clause is visible |

### 5.4 Table A: the rows of four management commands

Read from the management protocol documentation in the BlueZ tree. One general rule from
the same document applies to all: an invalid length or unknown command always yields a
Command Status (Unknown Command or Invalid Parameters), and an invalid controller index a
Command Status with Invalid Index.

| command | parameters, return | answer form `[doc]` | documented errors `[doc]` | Success promises `[read]` |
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
2. **No row lists a status for a failure from below.** None of the four documents Timeout,
   Failed or No Resources. What a client should receive when the controller refuses or is
   silent is therefore undocumented per command. That gap is what table B addresses.

### 5.5 Table B: failure from below, and what the client may be told

This table must be independent of the kernel's own, or the defect `BT-21` (a controller
timeout reported as "Authentication Failed") would be judged by the code it is in. Its
basis is weak and we say so: the documentation defines the status **names** (21 of them:
Success, Unknown Command, Not Connected, Failed, Connect Failed, Authentication Failed,
Not Paired, No Resources, Timeout, Already Connected, Busy, Rejected, Not Supported,
Invalid Parameters, Disconnected, Not Powered, Cancelled, Invalid Index, RFKilled, Already
Paired, Permission Denied) and gives them no definitions. So every row is `[read]`: the
plain meaning of the names.

| what happened below | admissible statuses `[read]` | not admissible |
|---|---|---|
| the controller never answered and the host's command timeout fired | Timeout; Failed | Success; Authentication Failed; any status naming a cause that did not occur |
| the controller refused: command disallowed, or busy | Busy; Rejected; Failed | Success |
| the controller refused: invalid or unsupported parameters or feature | Invalid Parameters; Not Supported; Failed | Success |
| the controller reported a hardware failure or an unspecified error | Failed | Success |
| memory could not be allocated on the host | No Resources; Failed | Success |
| the adapter was powered off while the command was pending | Not Powered; Cancelled; Failed | Success, unless the documented effect is in fact in place |
| rfkill | RFKilled | Success |

For comparison, **what the kernel does today** `[char]`, at the inspected revision. It has
two mappings. One, a table indexed by the controller's error code, maps the controller's
own timeout errors (connection timeout, host timeout, link-manager response timeout) to
*Timeout*. The other, for the kernel's internal error numbers, maps "timed out" to
*Authentication Failed*, and anything unlisted to *Failed*. So the code is inconsistent
with itself on timeouts, which supports the first row without being its source.

**A corrected status is itself a change a client can see.** A program may branch on the
old value, however wrong. Whether a correction of this kind belongs in stable kernel
releases is disputed among the reviewers the project consulted, with an upstream precedent
on one side; the table says what is admissible, not what should be backported.

### 5.6 Table C: one full contract, Stop Discovery

Full because discovery has its own state, can end on its own, and can be restarted while a
stop completes. Read from the management documentation and from the kernel's
`stop_discovery`, its completion handler and the discovery state functions, at the
revision of late November.

**The operation.** The requester owns the *request* (its reply). It does not own the
discovery: the kernel checks the adapter's discovery state and type, not who started it
`[char]`. The Discovering event "can come and go multiple times between a Start Discovery
and a Stop Discovery" `[doc]`, so one "off" is not by itself the end of anything.

**Normal.**

| # | clause | mark |
|---|---|---|
| N1 | with a discovery of the given type running, exactly one Command Complete, carrying the address type | `[doc]` `[inv]` |
| N2 | with none running: Command Complete, Rejected | `[doc]`; code agrees `[char]` |
| N3 | with one of another type running: Command Complete, Invalid Parameters | `[doc]`; code agrees `[char]` |
| N4 | on Success, the inquiry and the scan of this discovery have ended on the controller, and a Discovering "off" for this type has been or is delivered. Not "the controller is not scanning": the kernel re-evaluates passive scanning when a discovery stops `[char]` | `[read]` |
| N5 | after Success, Start Discovery of the same type is accepted | `[read]` |
| N6 | no order is required between the Command Complete and the Discovering event | `[doc]` is silent |

**Fault.** None of these demands that discovery actually stops.

| # | deviation, and where it acts | must hold | mark |
|---|---|---|---|
| F1 | the controller refuses the stop command | one Command Complete; a status table B admits; then discovery is in a named state: running and stoppable, or stopped | `[inv]` `[read]` |
| F2a | the stop command is lost before the controller executes it | the kernel's command timeout fires, witnessed; then as F1 with table B's first row. The controller still scans, so discovery must stay stoppable | `[inv]`; today's mapping is `BT-21` |
| F2b | the controller executes the stop and its answer is lost | the reply as F2a; but the state reported afterwards must not claim a discovery that can never be stopped | `[inv]` `[read]` |
| F3 | the answer arrives after the timeout | no second Command Complete; nothing delivered to another request or socket; the controller state it reports is reconciled, so that discovery is not left "stopping" | `[inv]` `[read]` |
| F4 | the answer is duplicated | as F3 | `[inv]` |
| F5 | "inquiry complete" arrives while the stop is pending. The exact history: inquiry and scan run together (only on controllers for which the driver sets the simultaneous-discovery quirk); the outstanding command is the scan-disable; the inquiry ends *on its own*. Legal `[spec]`, since nothing was cancelled | one Command Complete; a named end state; N5 | `[read]`; this is `BT-9` |
| F5b | a second legal history: the inquiry ends on its own while an **Inquiry Cancel** is outstanding; the controller then answers the cancel with "command disallowed", since nothing is left to cancel | the stop is achieved: one Command Complete, Success; N5. The host must not report the disallowed cancel as a failure | `[read]`; the kernel has done so since a fix of 2020 `[char]` |
| F6 | power-off while the stop is pending | at most one reply, of the documented shape; nothing left pending | `[inv]`; `BT-8`'s kind |
| F7 | the requester closes its socket while the stop is pending | no reply is owed; the request does not stay pending for ever; no other socket receives its reply | `[inv]` |

**Open.** No verdict is drawn from these.

| # | question | what the code does today `[char]` |
|---|---|---|
| O1 | a second Stop Discovery while the first is pending: which answer? | Rejected, because a discovery in the "stopping" state does not count as active |
| O2 | does closing the requester's socket stop the discovery? | no; socket release does not touch it, and a pending stop still runs |
| O3 | after a failed stop, must discovery be reported as running again? | yes if the inquiry or the active scan still runs, else stopped; changed by an upstream fix of 2026-11-02 |
| O4 | which status should a controller timeout give? | Authentication Failed (table B says otherwise) |
| O5 | what bounds the whole procedure, as opposed to one command? | nothing documented; several commands may be sent in turn, each with its own timeout |

**Two histories that would be illegal,** and so belong to the hostile campaign (6.4) with
the fault baseline only: an "inquiry complete" after a *successful* cancel; and, in F5b, a
controller that answers the cancel with "success" after it has itself reported the inquiry
complete. The specification's words (Core 7.0, HCI part, 7.1.2), read by us: the cancel
"should only be issued after … an HCI_Command_Status event has been received for the
Inquiry command, and before the HCI_Inquiry_Complete event occurs", and "No
HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process."

**After a command timeout the kernel itself sets the command credit count back to one**
(read in its timeout handler). So "no credit lost" is not an equality with a baseline: the
check is that command flow resumes, and which path restored it.

## 6. Scenarios and perturbations

### 6.1 A scenario

Generated; stored fully materialised (the action list, not only a seed); and carrying the
versions it was made with: the contract or row, the scenario format, the adapter, the
target revisions and configuration, the reset recipe. The aim is a reliable reconstruction
of the test after the generator or the adapter changes, not bit-identical replay for ever.

```
scenario   mgmt.stop-discovery / F5 / controller generation G / bound L1
targets    P2, P3, P4, P10                      (properties, not yet violated)
actions    1 power on
           2 start discovery (type T); wait until inquiry AND scan are witnessed running
           3 stop discovery
           4 hold the answer to "LE scan disable", occurrence 1   [checkpoint, recorded]
           5 send "inquiry complete"            [perturbation; acts: on delivery to the host]
           6 release the held answer
           7 wait for the terminal outcome or the contractual deadline
           8 observe for the post-terminal interval
           9 recovery probe: start discovery, stop discovery
expects    exactly one Command Complete of the documented shape; N5
```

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
are the candidates for a second fault (10.5). And a recorded checkpoint is
then **named exactly** in the scenario (opcode, occurrence), so that the scenario does not
depend on the recording.

Checkpoints are **labels, not an order**. A required order between two observations is a
separate clause of a contract. They are also **not every step of the implementation**: the
interval between a lookup and taking a reference, or a work item against a timer, is
invisible at these boundaries and belongs to another regime (section 9). **And a recording
sees only what crosses the recorded boundary:** a state change that produces no controller
traffic (an upstream fix of 2026 concerns exactly such a change of an advertising instance)
has no checkpoint there. That is a known blind spot of this choice, and one reason a
second technique is measured beside it (stream Q of 10.2).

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
places above, the existing hooks give "command lost" and "answer lost" as they are; the two
"delayed" ones need an answer kept and sent later, which nothing does today. Whether that
can be had without an emulator change is iteration K3 of 10.2.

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
the discovery race of contract 5.6. Real devices get their quirks in such bundles.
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

### 7.1 The trace

One record per event:

```
event id; per-source sequence number; source (client socket | emulator | kernel log |
detector | daemon); clock domain and time; caused-by (when known)
kind (request, reply, event, command, answer, injected, checkpoint, timeout, report)
identity: socket, controller index, opcode, occurrence      each observed or inferred
raw bytes and length; revision of what produced it; any trace loss noted
```

- **Replies are observed on the wire.** The BlueZ client library writes one request at a
  time, and a reply that matches no pending request by opcode completes the first request
  pending on the same controller index. So a second reply is handed to whichever request
  was written next, or dropped; and two requests submitted through the library do not
  overlap at the kernel. A doubled
  terminal reply (P2) is visible only on the raw control socket or the monitor channel.
- **Identity is what the protocol carries.** A management reply names the controller and
  the opcode and carries no request number. Two indistinguishable requests outstanding on
  one socket cannot be told apart; the scenario uses separate sockets, or the result for
  P5 is *ambiguous*. A test-side label is never treated as an observed identity.
- **Overlap is witnessed at the kernel.** One handle of the BlueZ client library writes no
  new request while one is pending, so two requests sent through it never overlap. A
  "second request while the first is pending" then tests nothing. Overlap is produced with
  separate sockets or a send that does not wait, and the trace must show both requests at
  the kernel before either answer.
- **Absence is a finding only if the observer was alive** through the deadline.
- **Order is causal where known, by sequence number within a source, and never inferred
  from timestamps across sources.**

### 7.2 Witnesses

A case counts as having tested its target only with all that apply:

1. the precondition was reached (for example: inquiry and scan seen running);
2. the stimulus was applied (for a healthy control: no perturbation, and the witness says
   so);
3. the target was **exposed** to it (the held answer was really outstanding when the event
   went in; the timeout that fired was the kernel's);
4. each targeted property was evaluated.

### 7.3 Verdict, and a result per property

The verdict is one of seven; under it, every targeted property has its own result (passed;
failed; not evaluated; not applicable; ambiguous).

| verdict | meaning |
|---|---|
| pass | all witnesses; every mandatory property passed |
| fail | an established clause was violated, at any point of the run |
| inconclusive | observed, but not decidable; **always with a reason**: contract open; observation missing; correlation ambiguous; trace incomplete; timeout source unknown |
| unsupported | the target lacks the feature, or the adapter cannot apply the perturbation (recorded which) |
| invalid scenario | the generator produced something the model excludes |
| not reached | the precondition, checkpoint or exposure never happened, and nothing else failed |
| harness error | the runner, adapter or collector failed |

Rules that follow:

- **A violation seen before the intended checkpoint is a fail,** with no credit for the
  intended perturbation. It is not hidden as "not reached".
- **A watchdog expiry is never a pass.** It is a *fail* only when a contractual deadline
  was exceeded under a healthy observer; a *harness error* only if the runner is shown at
  fault; otherwise *inconclusive*, with its reason. Every expiry is kept for diagnosis.
- **One credible violation stands** even if replays pass. Replay stability is recorded in
  the register, not used to erase evidence.
- Only *pass* is green. The share of *inconclusive* and *not reached*, by reason, is
  reported with every result; a rising share means the suite is failing to produce
  evidence.

### 7.4 Coverage

Coverage and correctness are different measures: a failed case is still coverage. One cell
is row or contract x checkpoint x perturbation x context **x property**, and its state is a
position on this line, with the exits kept:

`discovered, applicable, supported by the adapter, generated, reached, injected, target
exposed, property evaluated`; then separately `passed | failed`. Exits: `excluded` (with
reason), `not yet modelled`, `ambiguous`.

One passed reply-shape check gives no credit to an unobserved conservation property. There
is no single percentage.

### 7.5 The suite tests itself first

Before any case about the stack counts, these must hold of the suite:

- a missing checkpoint never yields pass;
- an injection that was not seen earns no coverage;
- a doubled terminal reply is seen (this decides the observation point);
- a lost trace record invalidates what depends on it;
- a failed reset invalidates the next case;
- a reduced scenario keeps its failure;
- a violation seen before the intended checkpoint survives as a fail, with no credit for
  the intended perturbation;
- two overlapping requests are both seen at the kernel before either answer;
- the verdict is read from the tester's output, never from the runner's exit status
  (upstream's runner can end with status 0 when the tester failed);
- a write outside the declared output directory, an attempt to open a host Bluetooth
  socket and a call to a host daemon are each caught by the isolation (8.5), and a clean
  control is not;
- the unmodified tester is run first on the same kernel and its failures recorded: only
  the difference to that base is a result.

These are iteration K1 of the plan (10.2), and they also settle 8.1: if the existing
tester cannot observe raw replies, keep collecting after the first terminal event, and
reset cleanly, a sibling tester has its justification.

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

The diagram shows **roles and the flow of data**. It is not the unit of construction:
the suite is built as small components (8.3), mapped in 8.4, and each letter above is
realised by one or several of them.

### 8.1 Where the first adapter lives

**D1 is tried first as an extension of BlueZ's existing management tester,** in C, in a
private copy of that tree. That tester already describes each case as data and already
uses the emulator's hooks. The extension that is *expected* is: a perturbation descriptor
(what, where it acts, which recorded checkpoint), witness descriptors, and a postcondition
callback; but it is extracted from hand-written cases when a second procedure needs it,
not written ahead of them (rule 7 of 10.1). A
separate tester program is made only if this proves structurally wrong, and then the
reason is evidence. The scenario generator and the monitors stay outside any upstream
tree.

**Two products, kept apart.** The discovery framework may be heavy and private. What goes
upstream is small and stands alone: a fix; a native regression test that does not need the
generator to exist; where useful to them, an emulator feature or a static rule.

**Emulator changes are put to the upstream list as a short design question before they are
written.** Every new perturbation may need an emulator feature reviewed by the same few
people who review the fixes; the emulator is a bottleneck to plan for. As read today, only
the delayed perturbations of 6.3 may need one (iteration K3 of 10.2).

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
| controller truth for P3 | the emulator's scan-state queries | discovery only, so far | read |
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

### 8.3 Components: small, separately tested, loosely coupled

The diagram above shows roles. It must not be built as one program in which every part
knows every other. In such a system each new part tends to acquire a connection to each
part already there, and the number of connections, which is what has to be understood,
tested and kept consistent, grows with the square of the number of parts. The suite is
built instead as **components in the manner of a software distribution's packages**: each
is small, has a stated interface, carries its own tests, has its own version, and depends
on few others.

**Why this keeps growth linear.** If every component may depend directly on at most *k*
others, *n* components have at most *k·n* dependencies, whatever *n* becomes. A binary tree
(*k* = 2, one user each) is the tidy extreme of this. What matters is not the tree shape
itself but three properties, and they are the rules below: a bound on direct dependencies,
no cycles, and no dependency between siblings. A component that many others use (the
record formats, below) does not break linearity; it concentrates risk, so it must be
small and must change rarely.

**The rules.**

1. **A component is one directory** with: a manifest (name, kind, version, what it
   provides, what it depends on and at which version, what it needs from outside the
   suite, which iteration it is at); a statement of its interface; its own tests; a
   change log.
2. **At most three direct dependencies** on other components of the suite. A fourth is a
   sign that an intermediate component is missing or that the component does two jobs. An
   exception is written into the manifest with its reason.
3. **No cycles.** Dependencies point one way, from cases toward the base.
4. **No dependency across streams** (10.2). Streams meet only in the base. When two
   streams turn out to need the same thing, it moves into the base as a deliberate,
   versioned act, and only once both really use it (rule 7 of 10.1).
5. **A component is used only through its interface.** No component reads another's
   files or internal state.
6. **Each component has its own tests, and they run without any user of the component.**
   A test of a user is not a test of what it uses. Each test has been seen to fail once
   (7.5).
7. **Versions.** `major.minor`. The major number changes when the interface changes in a
   way a user can notice; a user's manifest names the major version it was tested with.
   Below 1.0 the interface may change at every iteration, and each change is logged. What
   is needed from outside (a revision of the upstream tester, a kernel configuration) is
   pinned in the manifest in the same way.
8. **One check enforces rules 2 to 4.** A small script reads the manifests and refuses a
   cycle, a fourth dependency without a stated exception, and an edge between streams. It
   is the first thing built, and it is tested with manifests that break each rule. Without
   it the rules would erode one convenient import at a time.

**Two things are called "contract", and they are kept apart.** A *procedure contract*
(section 5) says what the Bluetooth stack owes its clients. A component's *interface* says
what one part of the suite offers another. Both are written with the first working version
and revised by later ones; both are versioned. A procedure contract is itself a component
(of kind "knowledge"), so that a set of cases names the version of the contract it judges
by, and a revision of the contract is visible as a version change, not as a silent edit.

**Kinds of component.**

| kind | what it is | examples |
|---|---|---|
| base | formats and vocabulary every stream shares | the record formats |
| knowledge | what is known or required, as data | the fact register; a procedure contract; the table of known defects |
| observer | reads one boundary and produces trace records with their health | the raw management socket; the kernel's timeout line; a signal check on received audio |
| perturber | applies named disturbances at one boundary and witnesses them | hooks of the emulated controller; an emulated USB device |
| rig | one observer set and one perturber joined behind a single interface: "run this scenario, return its trace" | the adapter of one boundary (the "D" of the diagram) |
| monitor | judges one property over a trace, given a contract as data | terminal outcome and shape; liveness; correlation |
| model | a small reference to compare against | a mathematical set for advertising instances |
| case set | scenarios for one family of procedures, with their expected verdicts | management commands under silence; discovery; audio stories |
| report | accounting over verdicts | the coverage cells |

**Where coupling hides, although no manifest shows it.** A shared fixture whose state one
case leaves for the next; the one upstream revision everything happens to be run on;
shared time; a format that one component writes "a little differently". The first is why
a failed reset invalidates the next case (7.5); the second and third are pinned per
component (rule 7); the fourth is why the record formats are a component with a validator
and not a convention.

**What this costs, said plainly.** Manifests, versions and a rule check are overhead, and
for the first few components they cost more than they save. They are kept light on
purpose: one short file per directory, no packaging software, no registry. The discipline
is borrowed from distributions; the machinery is not.

### 8.4 The component map

Planned components, their dependencies inside the suite, and the thing each starts from.
"Seed" is something that **already exists and works**, in upstream or in this project;
most seeds were built for one defect at a time and are occasional, not systematic (10.1).
External requirements (the upstream tester, the emulator, a kernel) are not counted as
dependencies here; they are pinned in the manifest.

| component | kind | depends on | seed that exists today | stream |
|---|---|---|---|---|
| `records` | base | none | the definitions of sections 3 and 7 | base |
| `facts` | knowledge | none | the fact register of 14.2 with its evidence script | base |
| `defects` | knowledge | `facts` | the project's issue register; section 12's fifteen rows | base |
| `report` | report | `records` | none | base |
| `monitors` | monitor | `records` | none; the assertions inside existing hand-written tests show what to check | base |
| `obs-d1` | observer | `records` | the kernel monitor channel and log, read by hand today | K |
| `pert-d1` | perturber | `records` | the emulator's four hooks and its scan-state queries, used by a few upstream tests | K |
| `rig-d1` | rig | `obs-d1`, `pert-d1`, `records` | upstream's management tester as it is | K |
| `contract-mgmt-status` | knowledge | `facts` | tables A and B of section 5 | K |
| `contract-mgmt-discovery` | knowledge | `facts`, `contract-mgmt-status` | table C of section 5 | K |
| `cases-selftest-d1` | case set | `rig-d1`, `monitors` | none | K |
| `cases-mgmt-silence` | case set | `rig-d1`, `monitors`, `contract-mgmt-status` | the project's hand-written tester case for a silent controller (the timeout-status defect) | K |
| `cases-mgmt-ending` | case set | `rig-d1`, `monitors`, `contract-mgmt-status` | the fix and reproduction of the power-off defect | K |
| `cases-mgmt-discovery` | case set | `rig-d1`, `monitors`, `contract-mgmt-discovery` | the project's upstream tests for the discovery race | K |
| `rig-usb` | rig | `records` | the project's emulation of 2026-11-13: the real USB transport driver in a virtual machine, bound over usbip to an emulated controller that stops answering on request | T |
| `cases-usb-resume` | case set | `rig-usb`, `monitors` | the scenarios of that emulation | T |
| `obs-audio` | observer | `records` | the recorded-signal check in the sound server's tests | A |
| `cases-audio` | case set | `obs-audio`, `monitors` | the sound server's seven whole-stack tests | A |
| `model-advset` | model | none | none | Q |
| `cases-advset-seq` | case set | `model-advset`, `records` | upstream's single-advertising-set test; the project's test for the hidden-instance defect | Q |
| `static-siblings` | (static rules) | `defects` | the project's searches for missing device ids; a defect found by an outside reviewer reading source | S |

Twenty-one components, 31 dependencies; none has more than three; no edge joins
two streams. `records` is used by eight components directly: it is the one place where a
change is expensive, which is why its first version defines very little (a trace record, a
witness, the verdict words) and why it is validated by its own tests.

```
 cases-mgmt-silence ──┬── rig-d1 ──┬── obs-d1 ──── records
                      │            └── pert-d1 ─── records
                      ├── monitors ─────────────── records
                      └── contract-mgmt-status ─── facts
```

The map is a plan and will be wrong in places. A component is created at the iteration
that first needs it, not before; the map says where it will sit when it is.

### 8.5 Isolation: nothing of the suite can write to the machine it runs on

A suite that drives a kernel, a daemon and devices can damage the machine it runs on, and
can also quietly test that machine in place of its fixture. The main project's own test
suite is the warning. It redirected its tools to fixtures one by one, by opt-in switches;
wherever a switch was missing, a test used the real machine. One run closed a live
two-hour trial and wrote a results row fabricated by stubs; for weeks tests read the real
system journal, and one wrote twenty fake lines into it. On a machine where the real
answers happened to look like empty fixtures, none of this was visible. An isolating
instrument was built afterwards, and has had to be tightened more than once.

The lesson taken: **isolation by construction, not by care.** A component is not trusted
to keep its hands off the host. It is run where the host cannot be reached.

1. **The kernel under test is never the host's kernel.** It is a guest: a virtual machine
   or a user-mode kernel. So no virtual controller, no Bluetooth socket, no radio switch,
   no attached USB device and no daemon of the suite ever exists on the host. (Upstream's
   own runner already boots a guest for its testers; how it shares the host's files with
   that guest is to be read before the first iteration relies on it.)
2. **What runs on the host side** (starting guests, generating cases, judging traces) runs
   without privilege, in fresh namespaces: the host's file system read-only under a
   throwaway overlay; private temporary directories; no host daemon's socket reachable; no
   network unless the manifest declares it. One output directory, named in advance, is
   writable.
3. **Writes are captured, not only forbidden.** Because every real directory sits under a
   throwaway overlay, an attempted write lands in the overlay's upper layer and nowhere
   else. After the run, anything there outside the declared output directory is reported,
   with its path, as a violation. The violation is thereby both harmless and visible.
4. **No root on the host.** A component that needs it is refused, not accommodated.
5. **The isolation is itself under test** (7.5): probes that *do* leak (a write to a
   system path; an attempt to open a host Bluetooth socket; a call to a host daemon) must
   each be caught, and a clean control must not trip.
6. **No fallback.** Where the isolation cannot be built (unprivileged namespaces are
   switched off on some systems), the run reports "nothing was measured" and stops. It
   does not run unisolated.
7. **The testbed is not a component.** As a distribution builds and tests each package in
   a throwaway environment that no package depends on, the testbed stands outside the
   dependency graph of 8.4. A manifest declares which class it needs: *pure* (reads files,
   starts no kernel); *guest* (one guest kernel); *guests* (several); *device* (a real
   machine with real hardware). The last is the hardware regime, runs only on its owner's
   word, and no component of another class may depend on a component of that class.
8. **Light.** Kernel namespaces and an overlay; no container product, no images to build,
   nothing installed on the host. The main project's instrument is the seed; it is adopted
   as a starting point and probed with this suite's own leaks, not trusted because it
   exists.

What this does not cover: a defect in the guest's kernel that escapes the virtual machine
is outside what a test suite can promise; and the hardware regime, by its nature, acts on a
real machine.

## 9. Execution regimes

No single build finds everything, and detectors change timing. The regimes make separate
claims.

| regime | finds | gives up | when |
|---|---|---|---|
| deterministic: emulated controller, simulated time | protocol timing; P2, P3, P4, P10 at the controller boundary | real concurrency | stream K |
| several CPUs, race detector, lock prover | data races, lock order, waits under locks; the windows that boundaries cannot see | determinism | when iteration H2 shows the need, on the same scenarios |
| memory and lifetime: memory-error and leak detectors, debug objects, uninitialised-memory detector where the build supports it | P1, parts of P6 | speed. Each detector configuration is its own compatibility experiment | the sweep before the pilot |
| whole stack: daemon, sound server, session policy, peer | P8, P12, policy conflicts | isolation of the cause | **stream A** (10.2), independent of the others |
| transport and hardware | the real driver, real suspend, firmware | repeatability | one minimal capability experiment, later |
| compatibility: chosen kernel lines and daemon versions, by commit | contracts that hold on one line and not another | breadth per run | with the controls of 10.3 |

## 10. The plan: parallel streams, built in iterations

The suite is not built in one piece, and there is no single pilot. It is built as
**several independent streams**, each a small tree of components (8.4), each advanced by
**iterations**. Every iteration starts from something that already works and ends with
something that works better. This section replaces the one-week pilot of earlier versions
(section 13 says why) and the single sequence of steps of version 3.2.

Nothing in this section has been run by the suite, because no part of the suite exists.
Several *seeds* exist and run today; they are named in each stream.

### 10.1 Rules

**Of an iteration.**

1. **Iteration 0 is a seed that already works.** For most streams it exists today: an
   upstream tester, a hand-written case of this project, an emulation built for one
   defect. A seed is typically *occasional*: built for one purpose, with no stated
   interface, no account of what it did not test, and not re-run on new trees.
2. **Each later iteration adds one strengthening and leaves the component working.** No
   iteration passes through a state in which the thing does not run. If a strengthening
   cannot be had without that, it is split.
3. **What "systematic" adds to a seed, in the order it is usually added:** a stated
   interface and its own tests; witnesses (7.2), so that a pass means something; a
   declared domain that is enumerated within a bound (6.5); an account of what was
   reached, exposed and evaluated (7.4); re-runs on new revisions with the difference to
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
   becomes a component with a version (8.3).
8. **Something stands alone at the end:** a native test in upstream's form, a static rule,
   an emulator hook, a corrected contract clause, a reproducer, or a negative result
   written down.
9. **The design changes only through the registers.** A new fact enters the fact register
   (14.2) at its grade; an answered question is closed in 10.6 with the iteration that
   answered it; only then is the design, a contract or an interface edited, and the edit
   names the entry.
10. **What the code does today is never the judge** (rule 2 of section 2).
11. **Review follows results.** A finished iteration's record and data go to two outside
    reviewers.

**Of streams.**

12. **Streams are independent.** A stream never waits for another, never takes another's
    budget, and has no component that depends on another stream's (8.3, rule 4). Two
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

### 10.2 The streams and their iterations

Identifiers of version 3.2's steps are given in brackets where an iteration continues one.

**Stream H: what is known** (base; no code beyond scripts)

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| H0 | the facts read at pinned revisions (**done**) [0a] | — | — | the fact register, 14.2 | — |
| H1 | H0 | a command and its output for every row (**done** in the working copy; it found one wrong count) | are the facts re-derivable by someone else? | the evidence script | — |
| H2 | the project's issue register | the table of known defects by depth: operations, faults and actors each needs; the boundary that could show it, with its qualification (emulated controller; several machines; transport emulation; the real device only); **how each was actually found** (in use; by an emulation; by reading) [0b] | what bounds do the known defects imply, and which instrument found what? | `defects` 0.1; the bounds of the other streams | most defects need more than one fault or more than two actors: single-fault work is demoted and Q moves up |
| H3 | the original capture of the discovery race | which history of contract 5.6 it is (F5 or F5b) [0c] | — | the control table corrected or confirmed | — |

**Stream K: the management interface on an emulated controller**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| K0 | upstream's management tester, with the project's hand-written cases in it: a controller that never answers a class-of-device write (fails on the base with "Authentication Failed", passes with the one-line fix; the other 526 cases unchanged), and the discovery-race tests. **They run today** | — | — | — | — |
| K1 | K0 | first a run of the **unmodified** tester on the same kernel, its failures recorded as the base (the tester's output is read, not the runner's exit status). Then observation: a raw control socket beside the client library; one Command Complete sent twice; a command dropped until the kernel's own timeout; two requests made to overlap at the kernel; a set-up made to fail [1] | can the tester see what the oracles need, and its own blind spots? | `obs-d1` 0.1, `cases-selftest-d1` 0.1; fact F-006 raised from inference to observation | the raw socket cannot be read beside the library without changing the tester's structure: the cases move to a small sibling tester before anything else is written |
| K2 | K1 and the existing silent-controller case | witnesses and a mapping table around that one case: the kernel's timeout line (F-020), the shape of the reply, the status against table B, a following command succeeds; one healthy run; one mutant with another wrong status. **The existing hand-written case is the rival** [2] | does a witnessed, table-judged verdict say anything the existing hand-written case does not, and can it be trusted without a person reading the log? | `contract-mgmt-status` 0.1, `monitors` 0.1, `cases-mgmt-silence` 0.1; the first three-way verdict (violated, passed, not exposed) | a person is still needed to tell a target failure from a failed injection: the witnesses are repaired before any second procedure |
| K3 | K2 | "command lost" against "answer lost" on one command: the scan-disable during Stop Discovery, with the controller's scan state read from the emulator [3] | do the two differ as 6.3 says? can an answer be kept and sent later without stalling the emulator (F-062)? | `pert-d1` 0.1; clauses F2a and F2b observed or corrected | a delayed answer needs an emulator change: it goes upstream as its own small proposal, and the "delayed" cases wait for it |
| K4 | K3 | an ending in place of a silence: power-off with a request pending (a broken and a fixed tree exist). The best hand-written native test is written **first**, by the clock; then the row. The same mutants run against both [4] | does the same shape hold, and what does a row cost against a hand-written test? | `cases-mgmt-ending` 0.1; `rig-d1` extracted only if K2 to K4 really share it; hours and mutants for each | the row costs more and catches nothing the hand-written test misses: extraction stops; K2 to K4 remain three ordinary tests |
| K5 | K4 | a procedure of another completion form (Command Status and a later event), **chosen by someone other than the author of the suite** [5] | does anything shared survive? Counted: new shared lines, new per-procedure lines, new conditions inside data | the count; `rig-d1` at 1.0 or abandoned | the procedure needs its own control flow, or conditions appear inside its row: the row format is frozen and further procedures get hand-written tests on the shared observers |
| K6 | K5 | discovery, with contract 5.6 and the existing race tests as comparator | does a full contract earn its length? | `contract-mgmt-discovery` 0.1, `cases-mgmt-discovery` 0.1 | — |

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
P6 only as far as 4.2 allows. Not in these iterations: P7, P8, P9, P11, P12.

### 10.3 Controls, the rival, and what a control may claim

| control | used in | why |
|---|---|---|
| `BT-21` (a controller timeout reported as "Authentication Failed") | K2 | table B. A hand-written tester case for it exists in this project and is the rival there. Its fix is the project's own candidate, **not upstream: a weak control alone** |
| `BT-8` (commands pending at power-off answered "success" with an empty payload): broken and fixed revision | K4 | P2 shape, P3. Its fix is the project's own patch, in mainline |
| `BT-9` (discovery left running for ever after a legal "inquiry complete" during the stop) | K6, after H3 | P4, contract 5.6. **Its fix is another author's; the native upstream test for it is the project's.** That test is the *comparator* for any generated discovery case, and a generated case that repeats it earns no credit for novelty |
| an upstream fix by another author (2026-11-02: discovery stuck after a failed Stop Discovery), and the 2020 fix for a disallowed inquiry cancel | K6 | **external calibration controls.** Both were read while contract 5.6 was written, so neither is blind |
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

### 10.4 What is decided, and by what

**Four gates.** They are not passed by one experiment; the iterations reach them in turn,
and each stream reaches them for itself.

| gate | question | reached by |
|---|---|---|
| A, validity | are execution, injection, evidence, monitors, isolation and replay trustworthy? | K1 and K2; T1; A1 |
| B, generalisation | does a shared mechanism carry to a procedure of another kind? | K5. Passing allows **one further family of procedures**, not all |
| C, value | does it give verified reach or prevention at lower human cost than the practical alternative? | K4, Q1, S1 and T3 give numbers toward it, no answer |
| D, sustainability | do maintenance, upstream integration and triage stay acceptable across several families, and does the component discipline of 8.3 hold? | none of these iterations. First touched when a contract or an interface has to be carried across an upstream release |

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
dependencies between them, and every exception to the rules of 8.3.**

A new defect is a bonus, not a criterion. A new crash that cannot be replayed is recorded
as a finding and does not count as success of the mechanism. Thirty replays of a failure
show repeatability in that environment and nothing about other schedules.

### 10.5 Not started until an iteration shows the need

Each has a named trigger; none is designed further until it fires.

| item | trigger |
|---|---|
| a second fault, placed on the recovery path that a first fault opened (found by recording the single-fault case again, 6.2) | K4 ends in "advance", and at least one single-fault case reached code that the healthy run never did |
| constrained combinations of controller capabilities and quirks | a fixture can show that a combination was really in force. **A device flag is a bundle, not a factor** (6.5) |
| an instrumentation sweep of the tests that exist (leak detector, debug objects, undefined-behaviour and uninitialised-memory checkers, allocation failure, sanitizers on daemon and testers), two days at most | may start at any time, as a stream of its own; dropped from later rounds if the first shows nothing |
| a sample of thirty to fifty defects fixed upstream by others, drawn by a written rule over a time window | someone other than the author of the suite draws it; the blind control comes from it |
| several processors with the race detector | H2 shows defects that no order of controller events can reach |
| a second machine; simulated time shared between machines | A3 stands and a disturbance is to be added to it |
| isochronous traffic in the transport rig | T2 stands and a voice-path defect is to be reached |
| real hardware | H2, and a defect that needs it. Only on its owner's word (8.5) |
| a scenario language; a separate runner; a formal model of a procedure; packaging software for the components | not planned |

**What is worked on first, in general,** is weighed by four things and not multiplied into
a number: how likely defects of the kind are; whether an existing detector reaches them
(having one is not the same as it running, reaching and asserting); the effect on a user;
whether a strong oracle can be built. A share of effort is kept for domains nobody yet
knows how to test, or the suite will keep testing what it already tests well.

### 10.6 Open questions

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
| Q15 | can the isolation of 8.5 be built where the work is done, and does it catch every probe? | the first iteration of each stream that runs code |
| Q16 | is `records` small enough to stay stable, or does every stream want its own fields in it? | K2, T2, A1: each time one of them first writes a trace |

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

## 12. The known defects against the design

A first draft of the acceptance matrix (iteration H2 of 10.2), for fifteen of about forty. The one-line descriptions are
the project's own and are still being checked against its issue register; a row may move.
"Reach" asks only whether the adapter could produce the *causal condition*; none of this
has been run.

| defect | policy | property | adapter | causal condition reachable? |
|---|---|---|---|---|
| `BT-8` | ending at a checkpoint | P2 shape, P3 | D1 | yes: a command pending at the emulator when power goes off |
| `BT-21` | command lost | P2 with table B | D1 | yes: the project's hand-written case already produces it; the kernel's own timeout must still be witnessed |
| `BT-9` | interleaving, legal event | P4, contract 5.6 | D1 | yes: an upstream test already does it by hand |
| `BT-30` | refusal | P2; and the type-domain check | static first; D1 | known from source only, not reproduced; by one reading it is reachable only when a queued entry is cancelled |
| `CO-26` | allocation failure, refusal | P2 (a reply owed and not given) | D1 with fault injection | probably; the failing site must be witnessed |
| `CO-38` | fixed sparse case, then sequences against a set model | a relation between runs | D1 | yes |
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

## 13. What earlier review rounds settled

Seven outside reviewers took part over five rounds; the sixth, a research round, is 13.1. This is the decision log, not the
ledger of who said what.

**Settled, unanimously or nearly:**

| decision | where |
|---|---|
| independent facets, not one tree; security and scale are campaigns | 3, 6.4 |
| no promise to find every member of a kind; exhaustive only over a finite listed domain | 2, 6.5 |
| properties beyond "no detector report": liveness, conservation, correlation, recovery; a relation between layers, never equality | 4 |
| a normal and a fault contract; breaking an assumption does not keep the normal guarantee | 5.2 |
| typed status codes catch domain confusion, not a wrong but well-typed mapping; the mapping needs an independent table | 5.5, 8.2 |
| a pass needs witnesses; more verdicts than two; a result per property | 7 |
| one representation, an adapter per boundary; not one engine | 6.6 |
| simulated time is not control of CPU scheduling | 1.2, 9 |
| reuse before building; crash finding by fuzzing is not rebuilt | 8.2 |
| the first adapter in C, tried first inside the existing tester | 8.1 |
| bounded experiments with gates; each may end with "stop" or "incomplete"; none need find a new defect | 10 |
| contracts in three layers; a full contract where general rules would be too permissive as well as where they would alarm falsely | 5.1 |
| checkpoints recorded from a healthy run, then named exactly; declared ones for error paths | 6.2 |
| the realised history is classified, not the way it was produced | 6.4 |
| a watchdog expiry is non-passing, and a fail only with a contractual deadline exceeded | 4.1, 7.3 |
| the comparator is a hand-written test with the same observation capability | 10.3 |
| calibration, transfer and blind validation are three different experiments | 10.3 |
| rediscovering known defects is a floor: add fixed revisions, a defect the project did not fix, a held-back procedure, seeded mutations | 10.3 |
| fix history shows what was found and fixed, not what exists | 10.5 |
| report by root cause in small pieces; prevention recorded per kind | 11 |
| no further architectural redesign; the next evidence should be experimental | this document's request |

**Raised and not taken, with the reason:**

| proposal | why not |
|---|---|
| monitors inside the kernel (its runtime-verification facility) | offline monitors first; in-kernel only once a monitor is stable |
| formal models of the hard procedures | allowed where a contract cannot otherwise be settled; none planned |
| state machines learned from the implementation, as oracles | a learned model contains the defects; a cross-check at most |
| an eight-axis model; a large evidence bundle per finding | too much for a small project to keep filled |
| capture-recapture estimate of defects remaining | its assumptions (equal detectability, a closed population) do not hold |
| a balanced comparison of four methods at equal budget | too much at once; the hand-written rival (K2, K4), the sequence stream (Q) and the static stream (S) stand in |
| a numerical gate ("one new defect per two procedures") | arbitrary; withdrawn by its author |
| crash oracles first, semantic ones later | the semantic ones are the suite's own ground |

### 13.1 The research round

Six of the seven reviewers were asked two questions in place of a review: what is already
known outside that settles our open questions, and how to build the suite in steps. Their
factual statements were checked against the sources; the results are rows of 14.2.

**Taken:**

| what | where |
|---|---|
| the architecture is not refined further by argument; what is open is a fact to read or a question for a small experiment (all six) | 10 |
| one question per step; prediction and stop condition first; four endings; something standing alone after each (all six) | 10.1 |
| registers of what is known, with grades never raised by agreement, and of what is open; the design changes only through them | 10.1, 10.6, 14.2 |
| review moves from the design to each step's results | 10.1 |
| observation before generation: the suite's self-tests come first | 10.2, K1 |
| the client library can hand a stray reply to another request: read on the raw socket | 7.1 |
| bounds derived from a study of the known defects before anything is generated | 10.2, H2 |
| a first fault opens paths that the healthy run never shows: record again | 6.2, 10.5 |
| a competing technique from the start (reference-model sequences), and a static stream, so that interruption is not the only method measured | 10.2, streams Q and S |
| mutation as a challenge to one oracle, never a score | 10.3 |
| never write a clause only so that a generated case has an expected answer | 5.2 |
| the existing native test for `BT-9` is a comparator, not a discovery | 10.3 |
| delivery at review time: the native test is the channel | 8.1 |
| the session policy's own delays belong to the fixture and the deadline | 10.2, A3 |

**Not taken, or not yet:**

| proposal | why |
|---|---|
| drop the worked contract and rewrite it from two traces | the two traces are its histories F5 and F5b; the contract stays and every clause carries its mark |
| four registers and a directory tree of records | two registers and one page per step; more would be the heavy process the steps are meant to avoid |
| sequence covering arrays, swarm campaigns, lineage-driven fault selection | each has a precondition not met yet; named in 10.5, each to be earned by the step before it |
| reproduce the academic fuzzer's published artefact | worthwhile, and not before K5 shows what of ours it might replace |
| a study of thirty to fifty outside defects before any code | kept, but beside the steps and drawn by someone else (10.5); the classification of our own forty comes first because it costs hours |

### 13.2 After a self-review against the main project's records, and four requirements of the owner

Version 3.2 was read against the main project's own records (its resume document, issue
register, contribution files and register of upstream practice), which no earlier version
had been checked against.

**Corrected:**

| what 3.2 said | what the records show | where now |
|---|---|---|
| the first verdict experiment would produce "a native regression test" for the timeout-status defect | a hand-written case exists and runs; the experiment's question becomes what witnesses and a table add to it | 10.2, K0 and K2 |
| the USB driver's deferred-transfer defect "needs the capability experiment" | already reproduced in the project's emulation | 12; 10.2, stream T |
| the transport adapter as something untried, in another arrangement | an arrangement over usbip already found four defects | 8.2, 8.4 |
| "almost all were found by hand, not by a test" | a notable minority by emulation and by reading | 1.1 |
| the founding failure as "the firmware fault" | demonstrated as far as a missing device-table entry; the firmware explanation not isolated | 1.1, 12 |
| a native test "runs on every later patch" | upstream selects testers by changed file; transport-driver changes run none | 8.1 |
| fifteen functional test modules in BlueZ | thirteen | 1.2, F-066 |
| "about forty defects", unsourced | about forty code defects among about sixty-five recorded problems; to be recounted | 1.1 |
| the reversed-domain defect stated as fact | from source only, not reproduced | 12, appendix A |
| quirks as independent switches | device flags set bundles of behaviour | 6.5 |

**Added on the owner's requirements:**

| requirement | where |
|---|---|
| everything in iterations; the first iteration is something that already works | rule 8 of section 2; 10.1; the "it. 0" rows of 10.2 |
| parallel, independent streams | 10.1 rules 12 to 14; 10.2 |
| loosely coupled components with their own tests, interfaces and versions; a bound on dependencies so that complexity grows linearly | 8.3, 8.4 |
| isolation: nothing of the suite writes to the machine it runs on | 8.5; rule 10 of section 2 |

**A point on which this document does not simply follow the earlier one.** The project's
existing instruments were described in the self-review as having "already done" part of
the plan. That overstated them. They were occasional: built for one question, never run as
a suite. What they show is that such instruments find defects here; what they lack is in
10.1, rule 3. They are therefore seeds (iteration 0), and the existing hand-written case
is the rival that a systematic version has to beat.

**Still disputed among reviewers, left to measurement:**

- whether finding or reviewing is the scarcer resource upstream;
- how soon a whole-stack audio scenario should run (now: stream A, independent of the kernel stream);
- whether one user-mode kernel holding daemon, sound server and peer on simulated time is
  better than several machines on real time.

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
  section 12; iteration H2 before any bound is chosen; the regimes of section 9.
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
- **The component discipline becomes bureaucracy, or is quietly abandoned.** Manifests and
  versions for a suite of five files are overhead; and the first deadline will suggest
  one direct import across a boundary. Guard: one short manifest per directory and no
  packaging machinery; the dependency check of 8.3 run on every change; exceptions counted
  and reported (Q14).
- **The base becomes the monolith.** If every stream pushes its needs into `records`, the
  coupling returns through the one component all share. Guard: Q16; a field enters the
  base only when two streams use it.
- **Seeds are mistaken for results.** Starting each stream from something that works makes
  early progress look larger than it is. Guard: an iteration's record says what it added
  to its seed, and reports name the seed's author and purpose.
- **Isolation is believed and not tested.** Guard: the probes of 8.5, in every stream's
  first running iteration; "nothing was measured" where it cannot be built.
- **An iteration's stop condition is quietly moved after the result.** Guard: it is committed,
  dated, before the run.

### 14.2 The register of facts

Each statement the design leans on, with how well it is known. The design may rely on a
row only at its grade. A row is not promoted because several readers agree; it is promoted
when someone does what the next grade names. Identifiers F-nnn are cited in section 10. Each `doc`, `read` and `ext` row is re-derived by one script from clones of the four upstream trees at the revisions below; its commands and their output are kept with the register.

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
| `rec` | in the main project's own records, with that project's evidence. Read by us there; not re-run by us |
| `lead` | reported to us and not yet checked |

These grades say how a *fact* is known. They are not the provenance marks of 5.3, which
say by what authority a *clause* binds; a fact graded `read` can support a clause marked
`[read]` or `[char]` and never one marked `[spec]` or `[doc]`.

Revisions: BlueZ `1adfe662e` (2026-11-18); kernel, Bluetooth tree `cf357cfc02` (2026-11-20);
PipeWire `20128216d` (2026-11-22); WirePlumber `c6a331d2` (2026-11-21); Core Specification 7.0.

**The management interface and its client library**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-001 | Stop Discovery's documented errors are Rejected, Invalid Parameters, Invalid Index; it answers with Command Complete on success or failure | `doc` | `doc/mgmt-protocol.rst` | 12-06 |
| F-002 | The Discovering event may come and go several times between start and stop | `doc` | same | 12-06 |
| F-003 | Set Powered and Set Device Class answer Command Complete on success, Command Status on failure | `doc` | same | 12-06 |
| F-004 | The client library writes no new request while one is pending | `read` | `src/shared/mgmt.c`, `can_write_data()` | 12-06 |
| F-005 | A reply that matches no pending request by opcode completes the first request pending on the same controller index | `read` | `src/shared/mgmt.c`, `request_complete()` | 12-06 |
| F-006 | From F-004 and F-005: two requests submitted through the library do not overlap at the kernel; a doubled reply may be delivered to the next request or dropped. Neither has been run | `read` (inference) | — | 12-06 |
| F-007 | The tester's accounting did not count unexpected statuses and failed set-ups as failures until September 2026 | `ext` | BlueZ `9015ae322`, `86dfa8e3b` | 12-06 |

**The kernel**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-020 | Command timeout is 2 s; on expiry the kernel logs "command 0x%4.4x tx timeout", cancels the pending synchronous request with a timeout error, sets the command credit count to 1 and restarts the command work | `read` | `hci_core.c`, `hci_cmd_timeout()`; `hci.h` | 12-06 |
| F-021 | A separate 4 s timer handles a controller that grants no credits, and ends in a controller reset | `read` | `hci_ncmd_timeout()` | 12-06 |
| F-022 | A timeout error from below is reported to the management client as Authentication Failed, while controller timeout statuses are reported as Timeout (`BT-21`) | `read` | `mgmt.c`, `mgmt_errno_status()`, `mgmt_status_table[]` | 12-06 |
| F-023 | Stop Discovery is rejected unless discovery is finding or resolving; the requester need not be the one who started it; closing a management socket does not stop discovery | `read` | `mgmt.c` | 12-06 |
| F-024 | A failed stop returns discovery to "finding" if the inquiry or the active scan still runs; a completion arriving after the timeout still finishes the stop | `read`, `ext` | `60b10121db` (2026-11-02) | 12-06 |
| F-025 | A cancel answered "command disallowed" with no inquiry running is treated as success | `read` | `hci_event.c`, `hci_cc_inquiry_cancel()` | 12-06 |
| F-026 | A state change of an advertising instance can happen with no controller traffic | `ext` | `5548fb51aa` (2026-10-14) | 12-06 |

**The specification**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-040 | "No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process." | `spec` | Core 7.0, Vol 4 Part E, 7.1.2 | 12-06 |
| F-041 | Inquiry Cancel "should only be issued after … an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs" | `spec` | same | 12-06 |

**The emulator and the testers**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-060 | Four hook points: before a command, after a command, before an event, after an event. The hook returns a truth value | `read` | `emulator/hciemu.h` | 12-06 |
| F-061 | Before-command false: the command is neither executed nor answered. After-command false: executed, its Command Complete not sent. Before-event false: the completion step is skipped. After-event false: the event is not sent | `read` | `emulator/btdev.c`, `run_hooks()` call sites | 12-06 |
| F-062 | No hook keeps an answer and sends it later; the one delay in the management tester sleeps inside the hook | `read` | `tools/mgmt-tester.c` | 12-06 |
| F-063 | The emulator reports the controller's scan state: `hciemu_get_central_scan_enable`, `hciemu_get_central_le_scan_enable` | `read` | `emulator/hciemu.h` | 12-06 |
| F-064 | The management tester is data-driven (`struct generic_data`) and already uses hooks; it has tests for an Inquiry Complete arriving between the scan-disable and its completion | `read` | `tools/mgmt-tester.c`; `49a70562f` | 12-06 |
| F-065 | 514 management-tester cases: 83.6 s in a virtual machine, 111.6 s under user-mode Linux, 42.6 s with time travel. Two other testers are slower with time travel than in a virtual machine | `ext` | `a7e9a42a7` (2026-10-29) | 12-06 |
| F-066 | Functional-test machines start lazily and are reused; thirteen functional test modules (3.2 said fifteen, counting three helper files); a marker for known failures | `read` | `doc/test-functional.rst`, `test/functional/` | 12-06 |
| F-067 | The emulated USB host controller has no isochronous transfers | `read` | `dummy_hcd.c` | 12-06 |

**The sound server and the session policy**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-080 | Seven streaming tests; six assert a recorded signal at the receiving machine | `read` | `test/bluezenv/test_streaming.py` | 12-06 |
| F-081 | The daemon-restart test asserts nothing after the restart; it was introduced as an expected failure because the session manager could crash; no such marker is in the file now | `read`, `ext` | same; `094cdbfb7` (2026-09-30) | 12-06 |
| F-082 | Switch to the headset profile 500 ms after a capture stream links; back 4 000 ms after the last unlinks; both are settings, and the switch can be turned off | `read` | WirePlumber configuration and `autoswitch-bluetooth-profile.lua` | 12-06 |

**Other tools**

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-100 | The academic fuzzer for this host stack assumes a hostile controller; on Linux its detectors are the memory, lock and undefined-behaviour checkers, hung-task and stalled-work detection; 18 bugs over two systems; it does not mention the management interface | `ext` | the paper (WOOT 2026) | 12-06 |

**The main project's own records**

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

**Leads: reported to us and not checked**

| id | statement |
|---|---|
| L-01 | that the first posted version of the 2026-11-02 fix required "stopped" where the merged one requires "finding". If true, it is the best available argument for dated clauses |
| L-02 | that a tester case for a failed scan-disable accompanies that fix. It is not in BlueZ at the revision above |
| L-03 | a report against the daemon: a failed stop leaves its own "discovering" flag set |
| L-04 | discovery-state fixes by other authors in June and July 2026. Not found by a search of commit subjects |
| L-05 | a tester patch of 2026-12-03 that drops a completion to test for a connection event |
| L-06 | whether `BT-9`'s original capture is history F5 or F5b (iteration H3) |
| L-10 | how upstream's test runner shares the host's files with its guest, and whether read-only (8.5) |
| L-11 | whether upstream's kernel CI takes the tester from BlueZ's current tip, so that a new case for an unfixed defect fails other people's patches (unverified in the project's register as well) |
| L-12 | whether the isolation of 8.5 can be built without privilege where the work is done; unprivileged namespaces are restricted by default on some distributions |
| L-07 | the one-line defect descriptions (appendix A, section 12): the project's own; being checked against its issue register |
| L-08 | whether the standards body's qualification test material can be read without membership |
| L-09 | the figures quoted in 8.2 and 8.1 from other fields' publications: not re-read by us |

**Still our reading only**

| statement | status |
|---|---|
| table A | read from the documentation; not compared with the kernel for Set Powered and Set Device Class |
| table B | our reading of status names that the documentation does not define; iteration K2 makes it a versioned component with marks, and the maintainers are to be asked |
| contract 5.6 | read from documentation, specification and source at one revision; not run |
| counts in 1.2 | pattern matching; a few per cent |

## 15. Questions for the reviewer

Please prefer a short answer with a pointer to a source over a long one without.

**Falsify.**
1. Which statement in sections 1, 4 or 5 is false against a source you can check? Tables
   A, B and the contract of 5.6 are the most exposed.
2. Table B: is any "admissible" status wrong, or any "not admissible" one in fact right?
   Is there a normative source for the meaning of the management status codes that we
   missed?
3. Contract 5.6: is any `[doc]` clause not in the documentation, any `[inv]` clause not an
   invariant, any open question in fact settled somewhere?

**Find a contradiction.**
4. Which two statements in this document contradict each other?
5. Does any property of section 4 require an observation that section 7 says cannot be
   made?

**Expensive to reverse.**
6. Of these, which would you decide differently before code exists: rows before contracts
   (5.1); the first adapter inside the existing tester (8.1); a result per property under
   seven verdicts (7.3); the coverage cell including the property (7.4); three campaigns by
   whole history (6.4)?
7. Is the list of twelve properties the right basis for both the oracles and the
   classification of findings, or should those be two lists?
8. What will force a change of the scenario format within a year?

**The plan.**
9. Which iteration of 10.2 asks the wrong question, has a prediction that cannot fail, or
   a stop condition that would never fire? Which cannot decide what it says it decides?
10. Is each stream really independent? Name a dependency between two streams that 10.2
    hides.
11. Is any "iteration 0" not in fact something that works today, or any later iteration
    one that passes through a state where nothing runs?
12. Are the three numbers of 10.4 the right ones, and can number 2 (hours against a
    hand-written test) be gamed?
13. Calibration controls, a procedure chosen by someone else, and one blind control: is
    that enough to answer the objection that the project judges itself by its own fixes?
    Who should choose the blind control, and how?
14. Which trigger in 10.5 is wrong: something that should start now, or should never?
15. Which self-test is missing from 7.5?

**The components and the isolation.**
16. Where will coupling enter although the rules of 8.3 forbid it? Is "at most three
    dependencies" the right bound, too tight to be honest, or too loose to matter?
17. Which component of 8.4 is two components, and which two are one?
18. Is `records` (the shared formats) small enough to stay stable? What will every stream
    want to add to it?
19. Is treating a procedure contract as a versioned component right, or does it hide
    revisions of what is required behind version numbers?
20. Name a way a component could reach the host through the isolation of 8.5.

**The facts.**
21. Which row of 14.2 is false at its stated revision, or graded higher than its source
    allows? Which fact does the design lean on that has no row?

**Open.**
22. What is the strongest reason not to build this at all?
23. If only one iteration could be done, which?

## Appendix A: the defect labels used

| label | one line (the project's own description) |
|---|---|
| `BT-8` | management commands pending at power-off were answered "success" with an empty payload; the daemon then read fields that were not there. Fixed upstream by the project's patch |
| `BT-9` | an "inquiry complete" event arriving between the scan-stop command and its answer left discovery marked as running for ever. Only on controllers with the simultaneous-discovery quirk. Fixed upstream by another author; the upstream test is the project's |
| `BT-21` | a controller command that timed out was reported to userspace as "Authentication Failed" |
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
| component | a small part of the suite in its own directory, with a manifest, a stated interface, its own tests and a version (8.3) |
| interface | what a component offers its users; distinct from a procedure contract, which is what the stack owes its clients |
| seed | something that already exists and works, from which a stream's first iteration starts |
| iteration | one strengthening of a component or stream that begins and ends with something working (10.1) |
| stream | an independent line of work with its own small tree of components (10.2) |
| testbed | the throwaway, isolated environment in which a component's code runs; not itself a component (8.5) |

---

*Version 3.3, complete as of 2026-12-07. Version 3 was written afresh; 3.1 and 3.2
revised it after the reviewers' cross-review and research round; 3.3 corrects 3.2 against
the main project's records and adds the component model, the isolation rule and the plan
by independent streams and iterations. It is not edited afterwards. It replaces versions
1, 2, 3, 3.1 and 3.2. Nothing of the suite has been built or run; section 14 says how well
each thing it leans on is known.*
