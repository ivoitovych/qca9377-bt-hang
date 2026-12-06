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

