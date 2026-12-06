# The defect-discovery suite for the Linux Bluetooth stack: architecture, version 3.2, for outside review (2026-12-06)

**To the reviewer.** This document is self-contained. You need no repository and no earlier
text, and you are asked not to look for one. It is the architecture of a planned suite
whose purpose is to find, and where possible prevent, whole kinds of defects in the Linux
Bluetooth stack: the kernel's Bluetooth core and drivers, the BlueZ daemon, and the sound
server above it.

**Status.** No generator, runner, oracle or campaign described here has been implemented or
run. What exists is: the defects that motivate it (found by other means), a script that
counts interfaces in the upstream sources, one written contract, and the tables in
section 5, all read from documentation and source.

**History.** A vision (5 December 2026) was reviewed by seven outside reviewers; they then
reviewed each other's reviews; a first architecture and a second were each reviewed in
turn, and the reviews of the second were themselves cross-reviewed. This third version was
**written afresh**, not patched, because patching had left contradictions; 3.1 added what
that last cross-review settled. The reviewers were then asked, in place of another review,
to research what is already known outside and how to build the suite in steps. **Version
3.2 is the result:** the architecture of 3.1 with three statements corrected, its one-piece
pilot replaced by a plan in steps (section 10), and its list of unverified statements
replaced by a register of facts with grades (section 14). Section 13 records what all the
rounds settled, so that a reader can see why the design has its shape without reading them.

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
4. a **step of the plan** (section 10) whose question is the wrong one, whose prediction
   cannot fail, whose stop condition would never fire, or which cannot decide what it says
   it decides;
5. a row of the **fact register** (section 14.2) that is false, or graded higher than its
   source allows.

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
8. Components, where they live, and what is reused
9. Execution lanes
10. The plan: built in steps, one open question each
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
four months of ordinary use with three headsets, turned up about forty separate code
defects: in the kernel's Bluetooth core and USB transport driver, in the BlueZ daemon, in
the sound server and its session policy, and in the desktop. Two kernel fixes and eleven
BlueZ commits from this work have been accepted upstream.

Two properties of that evidence matter, and so does one limit.

- **Almost all were found by hand** (a person using the machine, then reading logs and
  captures), not by a test. **Almost none is specific to the hardware.**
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
| functional suite (BlueZ tree) | several virtual machines, each with real kernel and daemon, joined by one emulated controller or by real controllers; 49 tests in fifteen modules. Machines are started lazily and reused between tests; a marker exists for known failures |
| whole-stack tests (PipeWire tree, revision of 2026-11-22) | seven tests on that environment: streaming for A2DP, LE Audio and hands-free; a restart of the Bluetooth daemon under a running client; two profile-switch tests. Six of the seven assert a recorded signal at the receiving machine; the restart test asserts nothing after the restart |
| fuzzers | the kernel fuzzer (syzkaller) with Bluetooth descriptions; an academic state- and configuration-guided fuzzer for this host stack (FuzzBT, 2026). Their oracles are diagnostic: memory, lock, undefined-behaviour, hang and stall detectors. The academic fuzzer assumes a hostile controller and does not exercise the management interface. Neither has a semantic, recovery or data-plane oracle |
| instrumentation in the testers' kernel configuration | memory-error detector, lock prover. Not enabled there: leak detector, data-race detector, undefined-behaviour checker, fault injection, coverage |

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
4. **Every step leaves something useful if the project stops there:** a native regression
   test, a static rule, an emulator feature, a table.
5. **Cost is measured,** ours and, as far as public data allows, the reviewers'.
6. **When a procedure does not fit the data, it gets a hand-written test.** The data
   language is not extended for special cases.
7. **Five kinds of evidence are never substituted for one another:** *normative* (why is
   this behaviour required?); *execution* (did the intended scenario happen?);
   *observation* (is what was collected enough for the assertion?); *causal* (did this
   condition produce the failure?); *value* (does the method deserve more investment?). A
   test can have perfect execution evidence and a wrong normative expectation.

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
| F5 | "inquiry complete" arrives while the stop is pending. The exact history: inquiry and scan run together; the outstanding command is the scan-disable; the inquiry ends *on its own*. Legal `[spec]`, since nothing was cancelled | one Command Complete; a named end state; N5 | `[read]`; this is `BT-9` |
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
invisible at these boundaries and belongs to another lane (section 9). **And a recording
sees only what crosses the recorded boundary:** a state change that produces no controller
traffic (an upstream fix of 2026 concerns exactly such a change of an advertising instance)
has no checkpoint there. That is a known blind spot of this choice, and one reason a
second technique is measured beside it (step 6 of 10.2).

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
can be had without an emulator change is step 3 of 10.2.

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
- two overlapping requests are both seen at the kernel before either answer.

These are step 1 of the plan (10.2), and they also settle 8.1: if the existing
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
the delayed perturbations of 6.3 may need one (step 3 of 10.2).

**Delivery is the native test.** A regression test in upstream's own tester runs on every
later patch through upstream's own automation, which is delivery at review time without
any service of ours. Studies of static analysis elsewhere report that findings shown at
review time are acted on and findings handed over later as a list mostly are not; we have
not measured this for Bluetooth, and take it only as a reason to prefer the small native
test to a register of findings.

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
| D3 | the kernel's Raw Gadget interface with its dummy host controller | **no isochronous transfers**, so not the voice path; a host controller's own power behaviour is not emulated | read |
| allocation failure | the kernel's per-task fault injection ("fail-nth") | misses work done in another task; the failure site must be witnessed | reported |
| timer or queued work inside freed memory | the kernel's debug-objects options | only for object types that are instrumented | reported |
| dynamic probes for an internal witness | the kernel's probe-event tracing | a probe can miss an inlined function and disturbs timing; each must be validated | reported |
| diagnostic finding from malformed input | syzkaller; FuzzBT | diagnostic oracles, not the properties of section 4 | read; published |
| sibling search | Coccinelle (shapes), Smatch (value flow), Sparse (types) | long data flow; every hit is a candidate until reviewed | reported |
| typed status codes | the block layer's restricted-integer status type, as precedent | catches domain confusion, not a wrong mapping | read |
| sequence generation and reduction | a property-testing library with rule-based state machines | needs a reliable reset; not yet shown to drive an asynchronous fixture | reported |
| quirk combinations; event orders | constrained covering arrays; sequence covering arrays | impossible combinations must be excluded; pairwise is not completeness | reported |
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

## 9. Execution lanes

No single build finds everything, and detectors change timing. The lanes make separate
claims.

| lane | finds | gives up | when |
|---|---|---|---|
| deterministic: emulated controller, simulated time | protocol timing; P2, P3, P4, P10 at the controller boundary | real concurrency | steps 1 to 5 |
| several CPUs, race detector, lock prover | data races, lock order, waits under locks; the windows that boundaries cannot see | determinism | when step 0b shows the need, on the same scenarios |
| memory and lifetime: memory-error and leak detectors, debug objects, uninitialised-memory detector where the build supports it | P1, parts of P6 | speed. Each detector configuration is its own compatibility experiment | the sweep before the pilot |
| whole stack: daemon, sound server, session policy, peer | P8, P12, policy conflicts | isolation of the cause | **beside the kernel steps: steps A1 to A4** (10.2) |
| transport and hardware | the real driver, real suspend, firmware | repeatability | one minimal capability experiment, later |
| compatibility: chosen kernel lines and daemon versions, by commit | contracts that hold on one line and not another | breadth per run | with the controls of 10.3 |

## 10. The plan: built in steps

The suite is not built in one piece, and there is no single pilot. It is built in steps.
Each step answers **one** open question with the smallest experiment that can, and each
leaves something useful if the work stops there. This section replaces the one-week pilot
of earlier versions; the reason is in section 13 (the research round).

Nothing in this section has been run, except the two steps marked done, which are reading.

### 10.1 Rules of a step

1. **One question per step:** the one whose answer would change the most of what follows.
2. **Written and dated before the run:** the prediction, what counts as acceptance, and the
   condition under which something is dropped or narrowed.
3. **Four possible endings:** advance; repair the experiment; narrow the abstraction; prefer
   the simpler method. An exhausted budget, a broken fixture or a dead observer is "repair":
   never a result about the stack, and never a result about the design.
4. **Something stands alone at the end:** a native test in upstream's form, a static rule,
   an emulator hook, a corrected contract clause, a reproducer, or a negative result
   written down.
5. **The design changes only through the registers.** A new fact enters the fact register
   (14.2) at its grade; an answered question is closed in 10.6 with the step that answered
   it; only then is the design or a contract edited, and the edit names the entry.
6. **What the code does today is never the judge** (rule 2 of section 2). A step may read
   the code to learn where to interrupt.
7. **Nothing reusable is built ahead of its second use.** The first case of anything is a
   hand-written test. A shared piece is extracted when a second procedure needs the same
   thing and the extraction is smaller than the copy. So the "extension" of 8.1
   (perturbation descriptor, witness descriptors, postcondition callback) is not written
   first and then filled; it is what steps 2 to 5 are allowed to arrive at.
8. **Review follows results.** A finished step's record and data go to two outside
   reviewers.

**The record of a step** is one page: the question, and which open question it closes; what
is known (rows of the fact register); the rival answers; the experiment (fixture, revisions,
what is injected and where, what is observed and by what); prediction, acceptance and stop
condition; then the result (data, which ending, what was left standing, hours), and what
the result does not show.

### 10.2 The steps

| step | question | experiment | leaves | narrow or stop if |
|---|---|---|---|---|
| **0a** reading | are the facts the design leans on true at the pinned revisions? | read them | the fact register, 14.2 (**done**) | — |
| **0b** depth of the known defects | how many operations, faults and actors does each of the forty need at the least, and which boundary could have shown it? | classify from the project's records; no code. This is also the full acceptance matrix, of which section 12 shows fifteen rows | the bounds of later steps; which defects no emulated controller can reach | most need more than one fault or more than two actors: single-fault work is demoted, and the sequence and concurrency items of 10.5 move up |
| **0c** the history of `BT-9` | is the original capture history F5 or F5b of contract 5.6? | re-read the capture | the control table corrected or confirmed | — |
| **1** observation | can the tester see what the oracles need, and its own blind spots? | in the existing management tester: a raw control socket beside the client library; the emulator sends one Command Complete twice; a command is dropped until the kernel's own timeout; two requests made to overlap at the kernel; a set-up made to fail. These are the self-tests of 7.5 | five small self-tests; fact F-006 raised from inference to observation | the raw socket cannot be read beside the library without changing the tester's structure: the cases move to a small sibling tester before anything else is written (this settles 8.1) |
| **2** one verdict | can one semantic verdict be trusted without a person reading the log? | Set Device Class with its controller command dropped (F-061), on the tree as it is and with the status mapping corrected (`BT-21`, F-022); one healthy run; one mutant with another wrong status. Checked: shape of the reply, status against table B, the kernel's timeout line (F-020), a following command succeeds | table B as a file with its marks; a native regression test for `BT-21`; the first three-way verdict (violated, passed, not exposed) | a person is needed to tell a target failure from a failed injection: the witnesses are repaired before any second procedure |
| **3** two effects | do "command lost" and "answer lost" differ as 6.3 says, on one command? | the scan-disable during Stop Discovery: dropped before execution, then executed with the answer withheld; the controller's scan state read from the emulator (F-063) | clauses F2a and F2b of 5.6 observed or corrected; a statement of whether an answer can be kept and sent later without stalling the emulator (F-062) | a delayed answer needs an emulator change: it is put upstream as its own small proposal (8.1), and the "delayed" cases of 6.3 wait for it |
| **4** a different disturbance, with a rival | does the same shape hold for an ending and not only for a silence, and what does a row cost against a hand-written test? | power-off with a request pending (`BT-8`'s ground; a broken and a fixed tree exist). The best hand-written native test is written **first**, by the clock; then the row. The same mutants run against both | the hand-written test, kept whatever happens; hours for each; mutants caught by each | the row costs more and catches nothing the hand-written test misses: extraction stops; steps 2 to 4 remain as three ordinary tests |
| **5** transfer | does anything shared survive a procedure of another completion form? | a procedure not used so far, answering with Command Status and a later event, **chosen by someone other than the author of the suite**. Counted: new shared lines, new per-procedure lines, new conditions inside data | the count; a decision to extend the tester, to split off a sibling, or to stay with hand-written tests | the procedure needs its own control flow, or conditions appear inside its row: the row format is frozen at what steps 2 to 4 needed, and further procedures get hand-written tests on the shared primitives |
| **6** a competing technique | does a tiny reference model with generated sequences find more per hour than interruption does, for identity and set defects? | advertising instances: add, remove, list, with sparse identifiers and re-adding, against a mathematical set; an existing property-testing tool; the known hidden-instances defect (`CO-38`) and two mutants as controls | reduced sequences exported as native tests | it finds neither the control nor a mutant: recorded, and not repeated for other families without a reason |
| **A1** audio audit | what do the sound server's Bluetooth tests assert today? | read them | facts F-080, F-081 (**done**) | — |
| **A2** audio oracle | does the existing signal check fail when it should? | one existing streaming test run with the stream muted, and once routed to the wrong device | a negative control beside an existing test | the check passes when muted: a finding against the test, reported to its project first |
| **A3** the unasserted case | can the daemon-restart test assert that audio returns? | add a signal assertion after the restart (F-081) | a change to an existing test | the session manager still crashes there: that is the finding |
| **A4** the ordinary story | music; an application opens the microphone and the headset changes to its voice profile; the application closes it; music must return. Nothing injected; the policy's switch and restore delays pinned (F-082) and counted in the deadline | one new functional test, with a different tone per phase so that stale audio is not mistaken for fresh | the test | the receiving side cannot be observed without a new peer: recorded as missing infrastructure, and the story waits |

Steps 0b, 0c, 1 and A2 depend on nothing and can start together. Step 6 needs only step 1.
The audio steps never wait for the kernel steps and never take their budget.

**Perturbations within steps 2 to 5 are finite:** none (the healthy control); refusal with
each status the command may carry; command lost; answer lost; power-off at each recorded
checkpoint; one spontaneous legal event at each recorded checkpoint. Answers one tick
before and after the command deadline join only if step 3 shows that an answer can be
delayed.

**Properties checked in steps 2 to 5:** P1; P2 including shape; P3 against the emulator;
P4 with the timeout's source witnessed; P5 with two sockets; P10 with its probe. P6 only as
far as 4.2 allows. Not in these steps: P7, P8, P9, P11, P12.

### 10.3 Controls, the rival, and what a control may claim

| control | used in | why |
|---|---|---|
| `BT-21` (a controller timeout reported as "Authentication Failed") | step 2 | table B. Its fix is the project's own patch, **not yet upstream: a weak control alone** |
| `BT-8` (commands pending at power-off answered "success" with an empty payload): broken and fixed revision | step 4 | P2 shape, P3. Its fix is the project's own patch, accepted upstream |
| `BT-9` (discovery left running for ever after a legal "inquiry complete" during the stop) | after step 0c | P4, contract 5.6. **A native upstream test for it already exists** (the project's own): it is the *comparator* for any generated discovery case, and a generated case that repeats it earns no credit for novelty |
| an upstream fix by another author (2026-11-02: discovery stuck after a failed Stop Discovery), and the 2020 fix for a disallowed inquiry cancel | after step 3 | **external calibration controls.** Both were read while contract 5.6 was written, so neither is blind |
| two further upstream fixes by other authors (2026: pending state of advertising instances added without controller traffic; pending mesh work on cancel) | step 6 and later | candidates, noted and **not studied**, so that they can still serve |
| **a blind control:** an upstream fix in these procedures, chosen by someone other than the author of the contracts and withheld until the cases are frozen | before any claim of sensitivity | **required for any claim beyond calibration.** Not yet chosen. If none can be arranged, the steps claim calibration only, and say so |
| a healthy case, and a permitted awkward ordering | every step | must pass |
| seeded mutations: a wrong status mapping; a dropped terminal reply; a doubled terminal reply; success while this discovery's scan still runs. Each names the property it should break, the expected verdict, and what proves the mutated path ran | steps 2 and 4 | must not pass. A mutation that prevents the set-up rightly gives *not reached*: that is a passed self-test of the harness, not a caught mutant. No mutation score is computed |

**The rival** is a native test written by hand (step 4), not a detector sweep: a sweep
cannot catch a wrong status or a missing event. It is given the **same observation
capability** (raw replies, the timeout's source), or an apparent advantage of the row would
be the observer's. The cost of building that capability is counted apart from the cost of
adding cases.

**What a control may claim.** Three claims are kept apart: the scenario detected a real
violation; it reproduced the old symptom; it reached the old **causal condition**. Only the
third is "rediscovered". Testing how the host handles an emulated effect (silence) is valid
robustness testing and is not a reproduction of a firmware fault.

### 10.4 What is decided, and by what

**Four gates.** They are not passed by one experiment; the steps reach them in turn.

| gate | question | reached by |
|---|---|---|
| A, validity | are execution, injection, evidence, monitors and replay trustworthy? | steps 1 and 2 |
| B, generalisation | does a shared mechanism carry to a procedure of another kind? | step 5. Passing allows **one further family of procedures**, not all |
| C, value | does it give verified reach or prevention at lower human cost than the practical alternative? | steps 4 and 6 give numbers toward it, no answer |
| D, sustainability | do maintenance, upstream integration and triage stay acceptable across several families? | none of these steps. First touched when a contract has to be carried across an upstream release |

**Three numbers, fixed before step 4:**
1. seeded mutants that the generated cases catch and that both the existing tester and the
   hand-written rival miss;
2. hours to add the procedure of step 5, against hours to hand-write its asserted cases;
3. **situations newly verified:** a property checked under an ordering or failure that no
   existing test checks. Kernel branches reached by no existing test are recorded as
   support only.

**Also recorded at every step:** new shared code against code special to one procedure; the
size and nesting of the data per procedure (the sign of a hidden programming language);
cases generated, reached, injected, exposed, evaluated; inconclusive and not-reached shares
by reason; hours per true finding and per dismissed alarm, with the denominator; emulator
lines changed.

A new defect is a bonus, not a criterion. A new crash that cannot be replayed is recorded
as a finding and does not count as success of the mechanism. Thirty replays of a failure
show repeatability in that environment and nothing about other schedules.

### 10.5 Not started until a step shows the need

Each has a named trigger; none is designed further until it fires.

| item | trigger |
|---|---|
| a second fault, placed on the recovery path that a first fault opened (found by recording the single-fault case again, 6.2) | step 4 ends in "advance", and at least one single-fault case reached code that the healthy run never did |
| constrained combinations of controller capabilities and quirks | a fixture can show that a combination was really in force |
| a static lane: for each known defect, a search for its siblings (first: translations between error domains; error codes dropped on the way up) | may start at any time; it competes with step 2 on the same question, "how many siblings has a known defect?" Many hits will be deliberate, and each is a candidate until read |
| an instrumentation sweep of the tests that exist (leak detector, debug objects, undefined-behaviour and uninitialised-memory checkers, allocation failure, sanitizers on daemon and testers), two days at most | may start at any time; dropped from later rounds if the first shows nothing |
| a sample of thirty to fifty defects fixed upstream by others, drawn by a written rule over a time window | someone other than the author of the suite draws it; the blind control comes from it |
| several processors with the race detector | step 0b shows defects that no order of controller events can reach |
| a second machine; simulated time shared between machines | step A4 stands and a disturbance is to be added to it. The first disturbance is a bounded disappearance of the peer with an explicit return |
| the transport (D3); real hardware (D4) | step 0b, and a defect that needs them. D3 begins with one capability experiment: a supported descriptor set, the real driver binds, one transfer pending, one interruption, one recovery |
| a scenario language; a separate runner; a formal model of a procedure | not planned |

**What is worked on first, in general,** is weighed by four things and not multiplied into
a number: how likely defects of the kind are; whether an existing detector reaches them
(having one is not the same as it running, reaching and asserting); the effect on a user;
whether a strong oracle can be built. A share of effort is kept for domains nobody yet
knows how to test, or the suite will keep testing what it already tests well.

### 10.6 Open questions

Closed only by a step, with its number.

| id | question | step |
|---|---|---|
| Q1 | can raw replies be observed beside the client library in the existing tester? | 1 |
| Q2 | can a tester timeout be told from the kernel's without a person reading the log? | 1, 2 |
| Q3 | can two requests be made to overlap at the kernel from one tester? | 1 |
| Q4 | does a generated row catch a mutant that the existing tester and a hand-written test miss? | 4 |
| Q5 | what does a row cost against a hand-written test, in hours, for the same obligations? | 4 |
| Q6 | how much is shared between two procedures of different completion form? | 5 |
| Q7 | can an answer be delayed without stalling the emulator? | 3 |
| Q8 | what bounds do the known defects imply? | 0b |
| Q9 | is delivered audio checked in a way that fails when it should? | A2 |
| Q10 | which technique finds more per hour for identity and set defects? | 6 |
| Q11 | how large do the per-procedure clauses become beyond the shared block? | 2 to 5, counted |
| Q12 | do checkpoints recorded from controller traffic miss state changes that matter (F-026)? | 6, and the second-fault item |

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

A first draft of the acceptance matrix (step 0b of 10.2), for fifteen of about forty. The one-line descriptions are
the project's own and are still being checked against its issue register; a row may move.
"Reach" asks only whether the adapter could produce the *causal condition*; none of this
has been run.

| defect | policy | property | adapter | causal condition reachable? |
|---|---|---|---|---|
| `BT-8` | ending at a checkpoint | P2 shape, P3 | D1 | yes: a command pending at the emulator when power goes off |
| `BT-21` | command lost | P2 with table B | D1 | yes, if the kernel's own timeout is witnessed |
| `BT-9` | interleaving, legal event | P4, contract 5.6 | D1 | yes: an upstream test already does it by hand |
| `BT-30` | refusal | P2; and the type-domain check | D1, static | probably |
| `CO-26` | allocation failure, refusal | P2 (a reply owed and not given) | D1 with fault injection | probably; the failing site must be witnessed |
| `CO-38` | fixed sparse case, then sequences against a set model | a relation between runs | D1 | yes |
| `CO-02` | interleaving: a second request during an ending | lifetime (P1), P5, P10 | D1 for the ordering; several CPUs for the window | **in part:** the lookup-against-teardown window is not a protocol checkpoint |
| mesh send path (use after free, wrong request completed, leak at removal) | interleaving and ending, several CPUs | P1, P5, P6 | several CPUs | in part |
| daemon: reconfigure while a stream close is pending writes freed memory | interleaving at a D-Bus checkpoint | P1 (daemon sanitizer) | D2 | not by D1 |
| daemon: release during a pending acquire aborts the audio profile for good | interleaving | P4, P10 | D2 | not by D1 |
| USB driver: deferred transfers leaked or parked when resume fails | ending and failure at the transport | P6, P10 | D3 | needs the capability experiment |
| USB driver: wrong alternate setting with two voice links | sequence | P8 against the device | D3 with isochronous transfers, or D4 | not with the dummy host controller |
| controller stops answering during wideband voice | (the firmware fault cannot be produced) | the host's P4, P9, P10 **after** injected silence can | D1 for the host side; D4 for the fault | host side: yes; cause: hardware only |
| headset treated as LE-only; pairing over the wrong bearer; "connected", no audio | known-deviation peer | P12, P10 (re-pairing needed) | D2 with a scripted peer | not by D1 |
| three regressions present only in stable kernel lines | none new | any, per line | compatibility lane | yes |

**No fractions are given.** Earlier versions said "about a third" are within reach of D1;
that cannot be checked from fifteen rows and is withdrawn until step 0b is done.
What the fifteen do show: the kernel steps exercise the part of the design furthest from
the audio failures that started the work, which is why the audio steps exist and never
wait for them. The full matrix for all forty is step 0b.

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
| a balanced comparison of four methods at equal budget | too much at once; the hand-written rival (step 4), the sequence experiment (step 6) and the static lane stand in |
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
| observation before generation: the suite's self-tests are the first step | 10.2, step 1 |
| the client library can hand a stray reply to another request: read on the raw socket | 7.1 |
| bounds derived from a study of the known defects before anything is generated | 10.2, step 0b |
| a first fault opens paths that the healthy run never shows: record again | 6.2, 10.5 |
| a competing technique from the start (reference-model sequences), and a static lane, so that interruption is not the only method measured | 10.2 step 6, 10.5 |
| mutation as a challenge to one oracle, never a score | 10.3 |
| never write a clause only so that a generated case has an expected answer | 5.2 |
| the existing native test for `BT-9` is a comparator, not a discovery | 10.3 |
| delivery at review time: the native test is the channel | 8.1 |
| the session policy's own delays belong to the fixture and the deadline | 10.2, step A4 |

**Not taken, or not yet:**

| proposal | why |
|---|---|
| drop the worked contract and rewrite it from two traces | the two traces are its histories F5 and F5b; the contract stays and every clause carries its mark |
| four registers and a directory tree of records | two registers and one page per step; more would be the heavy process the steps are meant to avoid |
| sequence covering arrays, swarm campaigns, lineage-driven fault selection | each has a precondition not met yet; named in 10.5, each to be earned by the step before it |
| reproduce the academic fuzzer's published artefact | worthwhile, and not before step 5 shows what of ours it might replace |
| a study of thirty to fifty outside defects before any code | kept, but beside the steps and drawn by someone else (10.5); the classification of our own forty comes first because it costs hours |

**Still disputed among reviewers, left to measurement:**

- whether finding or reviewing is the scarcer resource upstream;
- how soon a whole-stack audio scenario should run (now: steps A1 to A4, beside the kernel steps);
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
- **The steps test the wrong disturbances.** A well-factored, repeatable suite can explore
  interruptions the real defects do not depend on. Guard: the causal-condition column of
  section 12; step 0b before any bound is chosen; the lanes of section 9.
- **The emulator is a bottleneck and a single source of truth.** Kernel and emulator can
  share a misreading of the specification. Guard: a design question upstream first; a
  second controller model or hardware for cases that matter.
- **A private copy of an upstream tree drifts.** Guard: generated cases regenerate from
  data on each upstream release; upstream artefacts stand alone.
- **Two adapters in two languages** by the time D2 exists.
- **The design has been reviewed more than it has been tested.** After this round, what is
  sent for review is a step's record and data.
- **The steps become a ritual.** Records, registers and gates can grow until they cost more
  than the experiments. Guard: two registers and one page per step, and no more.
- **A step's stop condition is quietly moved after the result.** Guard: it is committed,
  dated, before the run.

### 14.2 The register of facts

Each statement the design leans on, with how well it is known. The design may rely on a
row only at its grade. A row is not promoted because several readers agree; it is promoted
when someone does what the next grade names. Identifiers F-nnn are cited in section 10.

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
| F-066 | Functional-test machines start lazily and are reused; fifteen functional modules; a marker for known failures | `read` | `doc/test-functional.rst`, `test/functional/` | 12-06 |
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

**Leads: reported to us and not checked**

| id | statement |
|---|---|
| L-01 | that the first posted version of the 2026-11-02 fix required "stopped" where the merged one requires "finding". If true, it is the best available argument for dated clauses |
| L-02 | that a tester case for a failed scan-disable accompanies that fix. It is not in BlueZ at the revision above |
| L-03 | a report against the daemon: a failed stop leaves its own "discovering" flag set |
| L-04 | discovery-state fixes by other authors in June and July 2026. Not found by a search of commit subjects |
| L-05 | a tester patch of 2026-12-03 that drops a completion to test for a connection event |
| L-06 | whether `BT-9`'s original capture is history F5 or F5b (step 0c) |
| L-07 | the one-line defect descriptions (appendix A, section 12): the project's own; being checked against its issue register |
| L-08 | whether the standards body's qualification test material can be read without membership |
| L-09 | the figures quoted in 8.2 and 8.1 from other fields' publications: not re-read by us |

**Still our reading only**

| statement | status |
|---|---|
| table A | read from the documentation; not compared with the kernel for Set Powered and Set Device Class |
| table B | our reading of status names that the documentation does not define; step 2 makes it a file with marks, and the maintainers are to be asked |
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
9. Which step of 10.2 asks the wrong question, has a prediction that cannot fail, or a
   stop condition that would never fire? Which step cannot decide what it says it decides?
10. Is the order right? In particular: observation (1) before any verdict (2); the
    hand-written rival written *before* the row (4); the competing technique (6) allowed
    to start after step 1.
11. Are the three numbers of 10.4 the right ones, and can number 2 (hours against a
    hand-written test) be gamed?
12. Calibration controls, a procedure chosen by someone else, and one blind control: is
    that enough to answer the objection that the project judges itself by its own fixes?
    Who should choose the blind control, and how?
13. Which trigger in 10.5 is wrong: something that should start now, or should never?
14. Which self-test is missing from 7.5?

**The facts.**
15. Which row of 14.2 is false at its stated revision, or graded higher than its source
    allows? Which fact does the design lean on that has no row?

**Open.**
16. What is the strongest reason not to build this at all?
17. If only one step could be done, which?

## Appendix A: the defect labels used

| label | one line (the project's own description) |
|---|---|
| `BT-8` | management commands pending at power-off were answered "success" with an empty payload; the daemon then read fields that were not there. Fixed upstream by the project's patch |
| `BT-9` | an "inquiry complete" event arriving between the scan-stop command and its answer left discovery marked as running for ever |
| `BT-21` | a controller command that timed out was reported to userspace as "Authentication Failed" |
| `BT-30` | a negative kernel error number was passed where a one-byte protocol status was expected |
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
| lane | a kind of build and execution with its own detectors and its own claims |

---

*Version 3.2, complete as of 2026-12-06. Version 3 was written afresh; 3.1 changed about
twenty passages of it after the reviewers' cross-review of the version-2 reviews; 3.2
corrects three statements, replaces the pilot by the plan in steps and the list of
unverified statements by the fact register, after the reviewers' research round. It is not
edited afterwards. It replaces versions 1, 2, 3 and 3.1. Nothing of the suite has been
built or run; section 14 says how well each thing it leans on is known.*
