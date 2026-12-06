# The defect-discovery suite for the Linux Bluetooth stack: architecture, version 3, for outside review (2026-12-06)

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
turn. This third version was **written afresh**, not patched, because patching had left
contradictions. Section 13 records what the earlier rounds settled, so that a reader can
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
| harness watchdog | wall-clock limit on the whole case; needed because a deadlocked simulation does not advance its own clock | default verdict *fail* if the target was shown to have accepted the request and the observer was alive; otherwise *harness error* |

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

### 5.1 A row first, a document only by exception

Most commands need no contract of their own. The properties of section 4 are general, and
what a command adds is one row: its documented reply, one line saying what Success
promises about the controller's real state, and a recovery probe. A full contract is
written only where the general rules would give a false alarm because the procedure has
state of its own. Ninety-three long contracts, one per management command, would be the
second implementation of the stack that every reviewer warned against.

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

**An "inquiry complete" after a *successful* cancel** would be an illegal history and
belongs to the hostile campaign (6.4), with the fault baseline only.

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

### 6.2 Checkpoints are recorded, not specified

A checkpoint is a place where the adapter can observe and hold: a command arriving at the
emulated controller, an answer or event leaving it, a management request or reply, later a
D-Bus call or reply. The healthy case is run once on the revision under test; the commands
that reach the controller are recorded with opcode and occurrence; each recorded point
becomes a place to interrupt. This uses existing behaviour to decide where to cut, never
what is correct.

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
growth or a retry storm. A raw injected event is hostile unless the whole history is shown
legal. Specification legality, real-world observation and the actor's authority are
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
- **A watchdog expiry is a fail** if the target had accepted the request and the observer
  was alive; a harness error only if the harness itself is shown at fault.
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
- a reduced scenario keeps its failure.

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

