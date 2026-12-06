# The defect-discovery suite for the Linux Bluetooth stack: architecture, version 3.1, for outside review (2026-12-06)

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
**written afresh**, not patched, because patching had left contradictions; 3.1 adds what
that last cross-review settled. Section 13 records what the earlier rounds settled, so that a reader can
see why the design has its shape without reading them.

**What we ask this time.** Earlier rounds asked what to add. Every reviewer has since
warned that the design is "over-determined by review and under-determined by experiment".
So this round asks for **attack, not addition**:

1. a statement here that is **false** against a source you can check (documentation,
   kernel or BlueZ source, a specification);
2. two statements here that **contradict each other**;
3. a decision that will be **expensive to reverse** once code exists, and that you would
   make differently;
4. something the pilot **cannot decide** although section 10 says it can.

The questions are in section 15. Section 14 lists what we ourselves know to be unverified.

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
10. The plan: preparations, the pilot, what runs beside and after it
11. From a finding to prevention and to upstream
12. The known defects against the design (acceptance matrix)
13. What earlier review rounds settled, and what was not taken
14. Risks, and what we know to be unverified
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
| the emulated controller | hooks before and after each command and before and after each event; a hook can let the packet through or swallow it. Ten controller generations |
| simulated time | with a user-mode kernel, logical time advances without waiting, and protocol timing under the test's control can be reproduced. CPU scheduling inside the kernel is not thereby controlled |
| functional suite (BlueZ tree) | several virtual machines, each with real kernel and daemon, joined by one emulated controller or by real controllers; 49 tests |
| whole-stack tests (PipeWire tree, revision of 2026-11-22) | seven tests on that environment: streaming for A2DP, LE Audio and hands-free; a restart of the Bluetooth daemon under a running client; two profile-switch tests. They wait for a recorded signal |
| fuzzers | the kernel fuzzer (syzkaller) with Bluetooth descriptions; an academic state- and configuration-guided fuzzer for this host stack (FuzzBT, 2026). Their oracles are diagnostic: memory, lock, hang and stall detectors |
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
measured (10.3); if it grows, the abstraction is failing even when no code changes.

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
complete.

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
paths do not appear in it and are **declared** in a contract. And a recorded checkpoint is
then **named exactly** in the scenario (opcode, occurrence), so that the scenario does not
depend on the recording.

Checkpoints are **labels, not an order**. A required order between two observations is a
separate clause of a contract. They are also **not every step of the implementation**: the
interval between a lookup and taking a reference, or a work item against a timer, is
invisible at these boundaries and belongs to another lane (section 9).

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
hang it is meant to find. (The existing tester's one delay hook does sleep.)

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

- **Replies are observed on the wire.** The BlueZ client library removes a request from its
  pending list at the first reply, so a second reply reaches no callback. A doubled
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

These are the first implementation milestone, and they also settle 8.1: if the existing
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
uses the emulator's hooks. The extension is: a perturbation descriptor (what, where it
acts, which recorded checkpoint), witness descriptors, and a postcondition callback. A
separate tester program is made only if this proves structurally wrong, and then the
reason is evidence. The scenario generator and the monitors stay outside any upstream
tree.

**Two products, kept apart.** The discovery framework may be heavy and private. What goes
upstream is small and stands alone: a fix; a native regression test that does not need the
generator to exist; where useful to them, an emulator feature or a static rule.

**Emulator changes are put to the upstream list as a short design question before they are
written.** Every new perturbation may need an emulator feature reviewed by the same few
people who review the fixes; the emulator is a bottleneck to plan for. Which of the
perturbations of 6.3 need any emulator change at all, given the existing hooks, is one of
the preparations (10.1).

### 8.2 What is reused

Each is to be tried on one concrete need before the design depends on it. None has yet
been validated for the role proposed here; entries marked * rest on the reviewers'
statements, not on our reading.

| need | existing thing | known limit |
|---|---|---|
| D1 | BlueZ's management tester and emulated controller; simulated time | protocol boundaries only |
| misbehaviour of a peer inside D1 | the emulated host the testers already use | to try |
| D2 | BlueZ's multi-machine functional environment; PipeWire's seven whole-stack tests on it | hand-written; no chosen interruption points |
| scripted peer | Bumble, a Python Bluetooth host and virtual controller * | each profile behaviour to be checked |
| second controller model | RootCanal: classic and LE channels, abstracts link-layer negotiation * | not radio fidelity |
| controller on a simulated radio | Zephyr's controller with BabbleSim * | depends on the protocol under test |
| D3 | the kernel's Raw Gadget interface with its dummy host controller | **no isochronous transfers** (confirmed in its source), so not the voice path; a host controller's own power behaviour is not emulated |
| allocation failure | the kernel's per-task fault injection ("fail-nth") | misses work done in another task; the failure site must be witnessed |
| timer or queued work inside freed memory | the kernel's debug-objects options * | only for object types that are instrumented |
| diagnostic finding from malformed input | syzkaller; FuzzBT | diagnostic oracles, not the properties of section 4 |
| sibling search | Coccinelle (shapes), Smatch (value flow), Sparse (types) | long data flow; every hit is a candidate until reviewed |
| typed status codes | the block layer's restricted-integer status type, as precedent (confirmed in its header) | catches domain confusion, not a wrong mapping |
| sequence generation and reduction | a property-testing library with rule-based state machines * | needs a reliable reset |
| quirk combinations | constrained covering arrays * | impossible combinations must be excluded |
| a second implementation for differential runs | Bumble, Zephyr, Android's stack * | later; a disagreement is a thing to investigate, not a verdict |
| result export | the kernel's test-result protocol * | richer verdicts must be mapped down |
| in-kernel mapping test | the Bluetooth subsystem's own self-test file (today: cryptographic vectors only) | to try, for table B |

## 9. Execution lanes

No single build finds everything, and detectors change timing. The lanes make separate
claims.

| lane | finds | gives up | when |
|---|---|---|---|
| deterministic: emulated controller, simulated time | protocol timing; P2, P3, P4, P10 at the controller boundary | real concurrency | the pilot |
| several CPUs, race detector, lock prover | data races, lock order, waits under locks; the windows that boundaries cannot see | determinism | after the pilot, same scenarios |
| memory and lifetime: memory-error and leak detectors, debug objects, uninitialised-memory detector where the build supports it | P1, parts of P6 | speed. Each detector configuration is its own compatibility experiment | the sweep before the pilot |
| whole stack: daemon, sound server, session policy, peer | P8, P12, policy conflicts | isolation of the cause | **beside the pilot: an audit and one assertion only** (10.4) |
| transport and hardware | the real driver, real suspend, firmware | repeatability | one minimal capability experiment, later |
| compatibility: chosen kernel lines and daemon versions, by commit | contracts that hold on one line and not another | breadth per run | with the pilot's controls |

## 10. The plan

### 10.1 Preparations (no code of the suite; each in its own time box)

| # | preparation | gives |
|---|---|---|
| 1 | **Acceptance matrix for all forty defects** (section 12 shows fifteen): the policy and property that should catch each, the adapter that can reach it, and the evidence that a scenario reaches its *causal condition* | which adapters carry the weight; honest fractions |
| 2 | **Rows** (table A) for the pilot's procedures, and table B confirmed or corrected by the maintainers | the oracles of the pilot |
| 3 | **Recorded healthy runs** of those procedures on the revisions under test | the checkpoints |
| 4 | **Which perturbations need an emulator change at all,** given the existing hooks; a short design question to the upstream list for those that do | no private emulator fork |
| 5 | **Controls located:** for each known defect, a broken and a fixed revision that build under one toolchain, configuration and harness | the pilot can be judged |
| 5b | **A blind control chosen** by someone other than the author of the contracts: an upstream fix in the pilot's procedures, withheld until the scenarios are frozen | the only evidence of sensitivity that is not calibration |
| 6 | **Instrumentation sweep** of the tests that exist: leak detector, debug objects, undefined-behaviour and uninitialised-memory checkers, allocation failure, sanitizers on the daemon and on the testers. Per configuration recorded: builds; detector active; target reached; report seen | findings of its own; a baseline |
| 7 | **Sibling search** for three known patterns, and one value-flow query (a possibly negative value stored into a one-byte status) | candidates; a measure of the static side |
| 8 | **Two history tables, read by a person,** one record per root cause: the age of the commit each fix repairs; who found each kind (fuzzer, sanitizer, static tool, user). And one query for backports whose follow-up fix is absent | where a suite pays; candidates only, each to be validated |

### 10.2 The pilot

**Question.** Can a small general mechanism, with rows and few contracts, catch known
defects without code written for each, pass their fixed revisions, and do so more cheaply
than writing the same tests by hand?

**Scope and order.** Adapter D1 only.

1. **Set Device Class with the command lost** (the simplest case; Command Status on
   failure): it shows the whole chain once: injection, the kernel's own timeout witnessed,
   the raw reply, the status against table B, the reply's shape, the recovery probe. This
   is `BT-21`'s ground.
2. **Power-off with a command pending:** `BT-8`'s ground (shape of the reply, truthful
   success).
3. **Start and Stop Discovery,** with state of its own and the contract of 5.6: the harder
   challenge, and `BT-9` only after its history is re-derived from the original capture
   (which command was outstanding; whether the inquiry ended on its own; what the
   controller answered).

One further procedure is **held back**, frozen before the start, of a different kind
(another completion form or ownership pattern), together with the **data language**
allowed to describe it.

**Perturbations (finite):** none (the healthy control); refusal with each status the
command may carry; command lost; answer lost; answer one tick before and one tick after
the recorded command deadline; one spontaneous legal event at each recorded checkpoint;
power-off at each recorded checkpoint.

**Properties checked:** P1; P2 including shape; P3 against the emulator; P4 with the
timeout's source witnessed; P5 with two sockets; P10 with its probe. P6 only as far as
4.2 allows. Not in the pilot: P7, P8, P9, P11, P12.

**Controls.**

| control | why |
|---|---|
| `BT-8` (commands pending at power-off answered "success" with an empty payload): broken and fixed revision | P2 shape, P3. Its fix is the project's own patch, accepted upstream |
| `BT-21` (controller timeout reported as "Authentication Failed") | table B. Its fix is the project's own patch, **not yet upstream: a weak control alone** |
| `BT-9` (discovery left running for ever after a legal "inquiry complete" during the stop) | P4, the contract of 5.6 |
| an upstream fix by another author (2026-11-02: discovery stuck after a failed Stop Discovery), and the 2020 fix for a disallowed inquiry cancel | **external calibration controls.** Both were read while the contract of 5.6 was written, so neither is blind |
| **a blind control:** an upstream fix in these procedures, chosen by someone other than the author of the contracts and withheld until the scenarios are frozen | **required for any claim of sensitivity beyond calibration.** Not yet chosen; if none can be arranged, the pilot says so and claims calibration only |
| a healthy case, and a permitted awkward ordering | must pass |
| seeded mutations: a wrong status mapping; a dropped terminal reply; a doubled terminal reply; success while this discovery's scan still runs. Each names the property it should break and what proves the mutated path ran | must not pass; the expected verdict is stated per mutation (a mutation of the harness may rightly give *not reached*) |

**The first cases are the self-tests of 7.5.**

**The comparator.** One native test is written by hand for the hardest control. A detector
sweep cannot catch a wrong status or a missing event, so it is not the rival; the
hand-written test is. It is given the **same observation capability** (raw replies, the
timeout's source), or an apparent advantage of the generated cases would be the
observer's and not the generator's. The cost of building that capability is counted
separately from the cost of adding cases.

**What a control may claim.** Three claims are kept apart: the scenario detected a real
violation; it reproduced the old symptom; it reached the old **causal condition**. Only
the third is "rediscovered". Testing how the host handles an emulated effect (silence) is
valid robustness testing and is not a reproduction of a firmware fault.

### 10.3 What is decided, and by what

**A minimum result is fixed in advance** (everything else is a stretch goal, and "one
week" is a target, not part of the design): steps 1 and 2 of 10.2 with
their controls (`BT-21`, `BT-8`), each on a broken and a fixed revision; a healthy case;
one seeded mutation caught for the intended reason; the self-tests of 7.5; the hand-written
comparator; an attempt on the held-back procedure; costs recorded. A pilot that reaches its
time limit without trustworthy observations is *incomplete*: neither a success nor
evidence against the design.

**Four gates, of which the pilot can pass at most the first and begin the second.**

| gate | question | this pilot |
|---|---|---|
| A, validity | are execution, injection, evidence, monitors and replay trustworthy? | answers it |
| B, generalisation | does the unchanged mechanism carry to a procedure of another kind? | begins to. Passing allows **one further family of procedures**, not all |
| C, value | does it give verified reach or prevention at lower human cost than the practical alternative? | gives three numbers toward it, no answer |
| D, sustainability | do maintenance, upstream integration and triage stay acceptable across several families? | cannot touch it |

**Three numbers, fixed before the start:**
1. seeded mutants that the generated cases catch and the existing testers miss;
2. hours to add the held-back procedure, against hours to hand-write its asserted cases;
3. **situations newly verified:** a property checked under an ordering or failure that no
   existing test checks. Kernel branches reached by no existing test are recorded as
   support only: the same branches under a new ordering can be the whole gain.

**Also recorded:** new general primitives against code special to one procedure; the size
and nesting of the data per procedure (the sign of a hidden programming language); cases
generated, reached, injected, exposed, evaluated; inconclusive and not-reached shares by
reason; hours per true finding and per dismissed alarm, with the denominator; emulator
lines changed.

**Outcomes.**

| what is seen | decision |
|---|---|
| a control misclassified, an exposure unwitnessed, or a mutation escaping unexplained | repair the experiment; conclude nothing about the design |
| controls right, the held-back procedure added with data alone, number 2 in the mechanism's favour | extend to one further family |
| as above, but the held-back procedure needed a new primitive | the **data-only test is recorded as failed**; the primitive is then judged on whether it is general. The criteria are not changed after the fact |
| the time box ends before these can be answered | an incomplete experiment, with what blocked it |
| the held-back procedure needs its own sequencing, or the data has grown conditions and callbacks | narrow: a library of primitives for hand-written tests, no generator |
| the hand-written test gives the same verified scope at lower cost | stop generalising; keep the hooks, monitors and tests that proved useful |
| results ambiguous because rows or observations are weak | repair those; conclude nothing about the code |

A new defect is a bonus, not a criterion. A new crash that cannot be replayed is recorded
as a finding and does not count as success of the mechanism. Thirty replays of a failure
show repeatability in that environment and nothing about other schedules.

### 10.4 Beside the pilot, in its own time box: an audit and one assertion

The whole-stack story that began this work (music; an application opens the microphone and
the headset changes to its voice profile; the application closes it; music must return)
crosses three daemons' policies and is the hardest scenario in the stack. It follows the
pilot. Beside the pilot:

1. read and run PipeWire's seven whole-stack tests; record for each what it asserts, at
   which end, and whether it is enforced or an expected failure;
2. add to **one** existing streaming test a check that a *distinct* signal (a different
   tone per phase and channel, judged by spectral peak and gap length) arrives at the far
   end. Calibrate the detector on a healthy path, then mute or misroute on purpose and
   require it to fail.

When the story is later built, its fixture pins the session policy (the policy's own
switch and restore delays are part of the deadline), it first passes unperturbed, and its
first perturbation is a bounded disappearance of the peer with an explicit return.

### 10.5 After the pilot

**Whatever the pilot's outcome:** one small sequence experiment against a set model (add, remove and list advertising
instances; a fixed sparse-identifier case first, random sequences after), so that sequence
generation has a date. It needs no fault injection, so its value does not depend on the
pilot's mechanism succeeding. Then, in an order the measurements choose: the several-CPU lane on
the pilot's scenarios; one further family at D1; the story of 10.4; one capability
experiment for D3 (a supported descriptor set, the real driver binds, one transfer
pending, one interruption, one recovery).

**What is worked on first, in general,** is weighed by four things and not multiplied into
a number: how likely defects of the kind are; whether an existing detector reaches them
(having one is not the same as it running, reaching and asserting); the effect on a user;
whether a strong oracle can be built. A share of effort is kept for domains nobody yet
knows how to test, or the suite will keep testing what it already tests well.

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

A first draft of preparation 1, for fifteen of about forty. The one-line descriptions are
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
that cannot be checked from fifteen rows and is withdrawn until preparation 1 is done.
What the fifteen do show: the pilot exercises the part of the design furthest from the
audio failures that started the work, which is why 10.4 exists.

## 13. What earlier review rounds settled

Seven outside reviewers took part over four rounds. This is the decision log, not the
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
| a bounded pilot with gates; it may end with "stop" or "incomplete"; it need not find a new defect | 10 |
| contracts in three layers; a full contract where general rules would be too permissive as well as where they would alarm falsely | 5.1 |
| checkpoints recorded from a healthy run, then named exactly; declared ones for error paths | 6.2 |
| the realised history is classified, not the way it was produced | 6.4 |
| a watchdog expiry is non-passing, and a fail only with a contractual deadline exceeded | 4.1, 7.3 |
| the comparator is a hand-written test with the same observation capability | 10.2 |
| calibration, transfer and blind validation are three different experiments | 10.2 |
| rediscovering known defects is a floor: add fixed revisions, a defect the project did not fix, a held-back procedure, seeded mutations | 10.2 |
| fix history shows what was found and fixed, not what exists | 10.1 |
| report by root cause in small pieces; prevention recorded per kind | 11 |
| no further architectural redesign; the next evidence should be experimental | this document's request |

**Raised and not taken, with the reason:**

| proposal | why not |
|---|---|
| monitors inside the kernel (its runtime-verification facility) | offline monitors first; in-kernel only once a monitor is stable |
| formal models of the hard procedures | allowed where a contract cannot otherwise be settled; none planned before the pilot |
| state machines learned from the implementation, as oracles | a learned model contains the defects; a cross-check at most |
| an eight-axis model; a large evidence bundle per finding | too much for a small project to keep filled |
| capture-recapture estimate of defects remaining | its assumptions (equal detectability, a closed population) do not hold |
| a balanced comparison of four methods at equal budget in the pilot | too much for the pilot; the hand-written comparator and three numbers stand in |
| a numerical gate ("one new defect per two procedures") | arbitrary; withdrawn by its author |
| crash oracles first, semantic ones later | the semantic ones are the suite's own ground |

**Still disputed among reviewers, left to measurement:**

- whether finding or reviewing is the scarcer resource upstream;
- how soon a whole-stack audio scenario should run (beside the pilot: only the audit);
- whether one user-mode kernel holding daemon, sound server and peer on simulated time is
  better than several machines on real time.

## 14. Risks, and what we know to be unverified

**Risks we accept knowingly.**

- **The data becomes a programming language.** Each procedure needs one more condition,
  callback or exception until the "general" interpreter is a second test language. Guard:
  rule 6 of section 2; the size of the data is measured; the outcome "library of
  primitives" exists.
- **Rows and contracts drift** from the specification and from the code across releases.
  Guard: provenance; versions on every scenario; maintenance hours measured.
- **The pilot tests the wrong disturbances.** A well-factored, repeatable suite can explore
  interruptions the real defects do not depend on. Guard: the causal-condition column of
  section 12; the lanes of section 9.
- **The emulator is a bottleneck and a single source of truth.** Kernel and emulator can
  share a misreading of the specification. Guard: a design question upstream first; a
  second controller model or hardware for cases that matter.
- **A private copy of an upstream tree drifts.** Guard: generated cases regenerate from
  data on each upstream release; upstream artefacts stand alone.
- **Two adapters in two languages** by the time D2 exists.
- **The design has been reviewed more than it has been tested.** This is the last round we
  intend before the preparations of 10.1 produce numbers.

**Unverified in this document.**

| statement | status |
|---|---|
| the one-line defect descriptions (appendix A, section 12) | the project's own; being checked against its issue register |
| table A | read from the documentation; not compared with the kernel for Set Powered and Set Device Class |
| table B | our reading of status names that the documentation does not define |
| contract 5.6 | read from documentation and source at one revision; not run |
| that the history of F5 is legal | from two reviewers' reading of the specification; not read by us |
| F5b | read from the kernel's handler for a disallowed inquiry cancel; the controller behaviour is as reviewers report it, not read by us in the specification |
| that `BT-9` is the history of F5 and not of F5b | from the description of the existing upstream test; to be re-derived from the original capture before `BT-9` is a control |
| that the existing hooks suffice for the perturbations of 6.3 | believed from the hook interface; preparation 4 |
| capabilities of every tool marked * in 8.2 | the reviewers' statements |
| what PipeWire's tests prove about the far end | preparation 10.4 |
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

**The pilot.**
9. What can the pilot of section 10 *not* decide, although it claims to?
10. Are the three numbers of 10.3 the right ones, and can number 2 (hours against a
    hand-written test) be gamed?
11. Calibration controls, a held-back procedure and one blind control: is that enough to
    answer the objection that the project judges itself by its own fixes? Who should choose
    the blind control, and how?
12. Which self-test is missing from 7.5?

**Open.**
13. What is the strongest reason not to build this at all?
14. If only one preparation of 10.1 could be done, which?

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

*Version 3.1, complete as of 2026-12-06. Version 3 was written afresh in four pieces; 3.1
changes about twenty passages of it after the reviewers' cross-review of the version-2
reviews, and is not edited afterwards. It replaces versions 1, 2 and 3. Nothing of the suite has been built or run;
section 14 lists what in this document is unverified.*
