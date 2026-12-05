# Finding whole classes of defects in the Linux Bluetooth stack: a classification and a test-suite vision, for independent review (2026-12-05)

**To the reviewer.** This document is self-contained. You do not need any repository or
earlier text to read it, and you are asked not to spend time looking for one. It describes
defects that one small project found in the Linux Bluetooth stack, proposes a way to
classify such defects as a tree, and proposes ways to find every member of each class
systematically instead of one at a time. It is a vision at the planning stage: nothing in
sections 5 to 8 has been built. We ask for your independent judgement, your own research
and your own ideas. The specific questions are in section 10; disagreement is as welcome as
agreement, and "this already exists, it is called X" is the most useful answer of all.

Labels such as `BT-9` or `U22` are the project's own and mean nothing outside it; they are
kept only so that your comments can be mapped back.

## Contents

1. Background: where the defects came from
2. What exists upstream today, and what it does not do
3. The defects, as evidence (about forty, in short)
4. The classification tree
5. A second and a third derivation of the tree, to find the classes we have not met
6. How to find every member of a class: the methods, class by class
7. The suite as a system: inventories, generators, verdicts, coverage
8. What would be done with what is found
9. Limits and risks we already see
10. Questions for the reviewer

## 1. Background: where the defects came from

The work began with one laptop whose Bluetooth controller (a common Qualcomm USB part)
stopped answering during a hands-free call. Following that failure through the stack, over
about four months of ordinary daily use with three headsets, turned up about forty separate
code defects: in the kernel's Bluetooth core and USB transport driver, in the BlueZ daemon,
in the sound server and its session policy, and in the desktop. Two kernel fixes and eleven
BlueZ commits from this work have been accepted upstream; others are sent or waiting.

Two facts about how they were found motivate everything below.

- **Almost all were found by hand**, by a person using the machine and then reading logs
  and captures, not by any test.
- **Almost none is specific to the hardware.** They are in shared code that every Linux
  Bluetooth user runs.

If one user on one machine meets forty defects in four months, the stack contains many more
of the same kinds, and the existing tests are not built to find those kinds. The aim is
therefore not to fix the forty but to **find the rest of their classes**, and to learn which
classes we have not met at all.

## 2. What exists upstream today, and what it does not do

So that you do not have to check, this is what we found in the upstream sources in late
November 2026 (counts are by pattern matching and good to a few per cent).

**Exists:**
- **Kernel testers** in the BlueZ tree: about 1,000 cases in 13 programs, driving the real
  kernel through an emulated controller (management interface 529 cases, isochronous 213,
  L2CAP 144, SCO 30, and under 30 each for security, RFCOMM, BNEP and others). The list's
  CI runs them on every patch.
- **An emulated controller** with hooks before and after each command and event (a test can
  hold or swallow a packet), ten controller generations, and since October 2026 a
  **simulated clock**: with a user-mode kernel, time advances only when every party waits,
  so timeouts are instant and runs repeat exactly.
- **A functional suite** since September 2026: several virtual machines, each with a real
  kernel and the real daemon, joined by one emulated controller or by real controllers
  passed through; 49 tests, mostly LE Audio, A2DP, pairing.
- **About 1,700 unit-test registrations** in the daemon's tree, many of them transcriptions
  of qualification test cases for protocol parsers.
- **The kernel fuzzer (syzkaller)** with descriptions of the Bluetooth socket calls and of
  events injected through the virtual controller.
- **Kernel instrumentation** in the test configuration: memory-error detector and lock
  prover. Not enabled there: leak detector, data-race detector, undefined-behaviour
  checker, fault injection, coverage collection.

**Does not exist, as far as we could find:**
- any *generation* of cases: every test is a hand-written point;
- any *accounting*: no table says which commands, states, endings or failures are tested.
  The one coverage document in the tree is years out of date;
- tests of **failure from below**: the testers check that bad input from above is refused,
  and almost never make the controller refuse, stay silent or answer late. Of 21
  management status codes, ten are expected by no test;
- tests of **endings**: suspend is tested in two of thirteen testers; controller removal
  only as the teardown after each test; death of the owning process and rfkill nowhere;
- tests of **most configurations**: of 29 controller-quirk flags the core reads, the virtual
  driver can set 4; the USB transport driver (392 device-table entries in 29 distinct flag
  combinations) is exercised by no automated test at all;
- emulation of about a tenth of the commands the kernel core refers to, concentrated in
  one group: sniff mode, role switch and link policy (2 of 14 commands emulated);
- a sound server in any test; a scripted peer that misbehaves in named ways.

So the instruments are largely there. What is missing is a **systematic way to decide what
to test**, which is what a classification tree is for.

## 3. The defects, as evidence

Short descriptions, grouped by where they were first noticed. The grouping here is
historical; the classification is section 4.

**Kernel core.**
- (`CO-02`) A new voice-link connect was handed a link object that was being torn down;
  the connect then failed or used a dying link.
- (`BT-9`) An "inquiry complete" event arriving between the command that stops scanning and
  its answer left discovery marked as running for ever.
- (`BT-8`, `BT-7`) Management commands pending at power-off were answered "success" with an
  empty payload; the daemon then read fields that were not there.
- (`BT-21`) A command that timed out was reported to userspace as "authentication failed".
- (`BT-30`) A negative kernel error number was passed where a one-byte protocol status was
  expected.
- (`CO-38`) A listing of advertising instances compared an instance number with a count, so
  a lone instance number 2 was not listed. (Fixed upstream.)
- (`M-2`) A duration field overflowed: a 66-second timeout ended after 463 ms.
- (`BT-29`) A user-supplied number was not range-checked before use as an instance index.
- (`M-1`, `CO-04`, `CO-05`, `CO-14`, `M-4`, `M-5`) In the mesh send path: the wrong request
  completed; a raw pointer used after the object was freed; a list changed without its
  lock; sends pending at controller removal leaked; a lock cycle at unregistration.
- (`CO-26`) A failed "add" was lost: the caller was told nothing.
- (our own) A fix we posted for `CO-02` waits for a disconnect to finish, and on trees
  lacking one unrelated commit that wait deadlocks. A fix-induced defect, found by us
  before anyone applied it.

**USB transport driver.**
- (`BT-18`, `BT-19`, `BT-20`) After a resume that needs a device reset the driver never
  resumed; a reset blocked a work queue; a failed resume was reported to nobody.
- (`BT-23`, `BT-24`, `BT-25`) Transfer requests deferred during suspend were leaked or left
  parked when the resume failed or the device was closed.
- (`CO-21`, `CO-20`) With two voice links, the wrong USB alternate setting stayed selected
  after one closed; errors at hang-up.
- (`BT-3`) The laptop's controller was missing from the driver's device table, so it ran
  on its ROM firmware. (Fixed upstream.)

**Firmware and hardware.**
- (`BT-1`) The controller stops answering during wideband voice on its ROM firmware.
- (`BT-16`, `BT-17`) Controller in a wrong state at start-up; controller lost at resume.

**Stable kernel lines.**
- (`BT-10`, `BT-14`, `BT-15`) A hang and two regressions present only in stable lines,
  where a change had arrived without something it depended on.

**The daemon (BlueZ).**
- (`U22`) Reconfiguring a stream while its close was pending wrote to freed memory.
- (`U23` to `U27`) Use-after-free at daemon exit and when an endpoint disappears while its
  transport is held.
- (`U12`) Releasing a transport while its acquisition was pending aborted the audio
  profile for good.
- (`U16`) A new device search was refused while the stop of the previous one was queued.
- (a library defect) Unregistering a notification from inside its own callback leaked the
  entry and made unregistering the next one a use-after-free; 233 leaked allocations
  across the testers, with every test verdict unchanged. (Fixed upstream.)
- (`U29`, `CO-41`) A peer's refusal reported to the user as "unknown error".
- (`U13`, `U18`, `U32`) A headset that advertises over LE with an all-zero flags field is
  treated as LE-only; pairing goes over the wrong bearer and ends "connected" with no audio
  profile, with no message to the user.
- (`BT-4`) The capture tool overflowed a buffer on a long line.

**Sound server, session policy, desktop.**
- (`U14`, `U15`, `U17`, `U19`) The policy forces a profile; a volume command is resent after
  the link is gone; a refused connect is retried at once; a level meter stays dead.
- (`U12` as seen by the user) A browser opening the microphone made the headset lose its
  music profile until reconnection.

**Tests themselves.**
- (`BT-12`) Two test cases under one name. And the leak above: tests that pass while the
  thing under test leaks.

## 4. The classification tree

**The principle of division.** Every defect above is a place where the code relied on an
assumption that the world did not keep. The tree divides by *what kind of assumption*:
about time, about existence, about failure, about agreement, about input, about the
transport, about the device, about the other layers, and about change. A class is useful
if (a) one can say in a sentence what was assumed, (b) one method finds its members, and
(c) one oracle says pass or fail. Leaves marked **(met)** have at least one defect from
section 3; leaves marked **(not met)** are there because the division demands them or
because other evidence shows them (section 5).

```
1. TIME: "this happens alone, in this order, in time"
   1.1 A second request arrives while the first is pending on the same object   (met: CO-02, U12, U16, U22)
   1.2 An event arrives between a command and its answer                        (met: BT-9)
   1.3 An answer arrives after the waiter gave up or was cancelled              (met in part: BT-21's path)
   1.4 Two CPUs touch the same data; a lock is missing                          (met: CO-05, M-1)
   1.5 Two locks are taken in two orders; a wait is made under a lock           (met: M-5, our own fix)
   1.6 A callback changes the structure that is calling it (re-entrancy)        (met: the notify leak)
   1.7 A timer or deferred work runs at an unforeseen moment                    (not met as such)

2. EXISTENCE: "this object is still there, and is the one I think"
   2.1 Used after it was freed, at an ending                                    (met: CO-04, U22, U23-U27)
   2.2 Never freed: work, requests, buffers pending at an ending                (met: M-4, CO-14, BT-23-25)
   2.3 A dying object is found and reused by a lookup                           (met: CO-02)
   2.4 An identifier (handle, index, instance number) is reused or confused     (met: CO-38; BT-29)
   2.5 The owner process died; its resources and requests remain                (not met; never tested)
   Endings that cut across 2.x: close by user, by peer, link loss, power-off,
   controller removal, suspend, rfkill, daemon exit, client leaving the bus.

3. FAILURE: "this succeeds; or if it fails, the caller learns the truth"
   3.1 The wrong error is reported (mapping between error spaces)               (met: BT-21, BT-30, U29, CO-41)
   3.2 Success is reported for something that did not happen                    (met: BT-8)
   3.3 The failure is reported to nobody                                        (met: CO-26, BT-20)
   3.4 The reply is malformed (length, missing fields)                          (met: BT-7, BT-8)
   3.5 The failure is handled by a wrong policy: retried at once, retried for
       ever, command resent to a dead link, state left half-changed             (met: U15, U17, U12)
   3.6 An allocation fails                                                      (met: CO-26)

4. AGREEMENT: "both sides hold the same picture"
   4.1 Two layers disagree about a state after a sequence                       (met: BT-9, U13/U32)
   4.2 A listing or a count does not match what was added and removed           (met: CO-38)
   4.3 A value at the edge of its range (zero, largest, one more, wrap)         (met: M-2, BT-29)
   4.4 A capability or feature is misread from what the peer or controller says (met: U13, the zero flags)
   4.5 Units, byte order, field layout between layers or word sizes             (not met)
   4.6 Stored state disagrees with live state (bond database, cache) after
       a crash, an upgrade or a downgrade                                       (not met)

5. INPUT: "what arrives is well-formed and allowed in this state"
   5.1 Malformed data from a remote device (packet parsers at every layer)      (not met by us)
   5.2 Well-formed data from a remote device that is not allowed in the
       current state (responses to requests never made, mode changes on a
       connected channel)                                                       (not met by us)
   5.3 Malformed or hostile data from the controller                            (not met)
   5.4 Malformed requests from local userspace (sockets, ioctls, management)    (met weakly: BT-29)
   5.5 Malformed files and captures read by tools                               (met: BT-4)
   5.6 Resource exhaustion by a remote device (flooding, never completing)      (not met)

6. TRANSPORT AND POWER: "the path to the controller works and comes back"
   6.1 Suspend and resume that fail, or need a reset                            (met: BT-18, BT-19, BT-20)
   6.2 Requests in flight at suspend, close or unplug                           (met: BT-23-25)
   6.3 Transport configuration per traffic (alternate settings, packet sizes)   (met: CO-21, CO-20)
   6.4 Firmware download and vendor set-up that fail or half-finish             (met in part: BT-16)
   6.5 Hot unplug and re-plug, a second adapter, rfkill                         (not met)
   6.6 The same for UART, SDIO and PCIe transports                              (not met: we had USB only)

7. THE DEVICE: "the hardware does what the specification says"
   7.1 Firmware defects of the local controller                                 (met: BT-1, BT-17)
   7.2 Device-table and quirk errors: missing entry, wrong quirk                (met: BT-3)
   7.3 Peer devices that deviate from the specification in common ways          (met: U13, U15)

8. THE OTHER LAYERS: "the layer above or below wants what I assume"
   8.1 Policy conflicts between daemon, sound server, session policy, desktop   (met: U14, U17)
   8.2 An error that crosses layers and loses its meaning for the user          (met: U29, U32)
   8.3 Several clients of one daemon acting at once (two agents, two players)   (not met)
   8.4 Version skew between kernel, daemon and sound server                     (not met)

9. CHANGE: "the code I depend on is the code I tested with"
   9.1 A backport without what it depends on                                    (met: BT-10, BT-14, BT-15)
   9.2 A fix that is wrong on a tree lacking another commit                     (met: our own fix)
   9.3 A regression from a refactoring upstream                                 (met in part)
   9.4 Tests that cannot fail: duplicate names, verdicts blind to leaks         (met: BT-12, the notify leak)

10. SECURITY AND PRIVACY as properties (cuts across 1 to 5)
   10.1 Pairing and key handling: downgrade, key size, keys used before set     (not met)
   10.2 Authorisation: who may do what over sockets, D-Bus, management          (not met)
   10.3 Privacy: address resolution, what is advertised or logged               (not met)

11. LONG RUNNING AND SCALE (cuts across)
   11.1 Counters that wrap, identifiers that run out, slow leaks                (not met)
   11.2 Many devices, many channels, many advertising sets at once              (not met)
   11.3 Throughput, latency and flow control under load                         (not met)
```

**Observations on our own sample.**
- Branches 1, 2 and 3 hold about three quarters of what we found. They are also the
  branches for which section 2 shows no systematic test upstream.
- Branch 5 is nearly empty for us. That is a property of how we looked (a cooperative user
  with ordinary headsets sends no malformed packets), not of the stack.
- Branches 10 and 11 are empty for us for the same reason.

## 5. A second and a third derivation, to find the classes we have not met

A tree grown from our own defects describes our own blind spots as empty space. Two
independent derivations are proposed, and one has been tried in a small way.

**5.1 From the upstream fix history (tried once, roughly).** Every accepted fix is a defect
somebody found. In mainline between v7.2 (2026-08-16) and 2026-11-21, 380 non-merge commits
touched the Bluetooth core, drivers and headers; **229 carry a `Fixes:` tag**, 76 are marked
for stable, 18 name the kernel fuzzer. Sorted by keyword in subject and message (a commit
may match several; 60 matched none):

| keyword group | commits | tree branch |
|---|---|---|
| use-after-free, double free, reference count | 54 | 2 |
| bounds, overflow, uninitialised, validation | 42 | 4.3, 5 |
| device id, quirk, firmware | 36 | 7.2 |
| race, concurrency | 32 | 1 |
| timeout, stuck, hang | 29 | 1.3, 3 |
| suspend, resume, power | 29 | 6 |
| leak | 25 | 2.2 |
| error handling, wrong return or status | 22 | 3 |
| deadlock, lock order, sleeping in atomic context | 15 | 1.5 |
| null dereference | 11 | 2, 3 |

Two things follow. First, the stack receives **about seventy-five fixes a month**, and the
largest groups are the same branches (lifetime, timing, failure) that our sample points to:
the classes are real and populous, not an artefact of one laptop. Second, the 60 unmatched
commits are where the missing classes showed: reading their subjects gave leaves 5.2
("reject responses in invalid states", "only accept responses to outstanding requests"),
10.1 ("hold incoming data until the encryption key size is known", "initialise the link key
before publication") and 2.4 ("remove an advertising set by its handle"). A proper version
of this exercise, over several years and read by a person rather than by keywords, would be
the cheapest way to complete the tree, and it also gives each class a **base rate**.

**5.2 From the structure of the system (top-down).** Independently of any history: list
what the stack is made of (every command and event at each boundary; every object and its
states; every ending; every configuration; every kind of peer; every failure a lower layer
may return) and ask of each cell of their product what could go wrong there. A class of
defect is then a *kind of perturbation applied to a kind of cell*. This derivation cannot
miss a class for lack of an example, but it can drown in cells; the sizes we measured are
in section 7.

**5.3 From outside sources (not tried).** Published vulnerability lists for Bluetooth host
stacks of any system; the kernel fuzzer's public reports; academic work on over-the-air
fuzzing of controllers and hosts; the Bluetooth specification's errata; distribution bug
trackers. Each is a list of defects found by a method we did not use.

## 6. How to find every member of a class

The claim to test is this: **for most classes there is a method that finds members
mechanically, and the methods are few.** "Oracle" means what says pass or fail.

| class | method that enumerates its members | oracle | cost |
|---|---|---|---|
| 1.1, 1.2 second event, event between command and answer | **interleaving walker**: take every multi-step procedure, stop it at every step (the emulator's hooks do this), inject every other operation or event on the same object, release | invariants (below) | about 150 waiting steps in the kernel's command sequencer; thousands of cases, sub-second each on simulated time |
| 1.3 late answer | same walker with the answer delayed to just before and just after each timeout; simulated time makes it exact | invariants | small |
| 1.4 missing lock | the same cases on several CPUs under the kernel's data-race detector; lock assertions on every list helper | detector report | machine time |
| 1.5 lock order, wait under lock | lock prover on every case above; **static search** for waits and flushes made while holding the core locks | prover report; reviewer | small |
| 1.6 re-entrancy | for every callback registration API: a test that unregisters, re-registers and destroys from inside the callback | memory checker | small, per API |
| 2.1, 2.2, 2.3 lifetime at endings | **ending walker**: the same step list, with each of the nine endings injected at each step, on instrumented kernel and daemon | absence of memory-error, leak and lock reports; a later plain operation still works | steps × 9 |
| 2.4 identifier confusion | property test: random add/remove/list sequences per identifier space, compared with a trivial model | model disagreement | small |
| 3.1 to 3.4 failure reporting | **failure walker**: every command the stack sends, answered with every status code, with silence and with lateness; what reaches the caller is compared with a table. Plus a **static type check**: "kernel error number" and "protocol status byte" as distinct types, so that passing one for the other does not compile (this alone finds `BT-21` and `BT-30` and all their siblings) | the documented status; where none is documented, the first run is the finding | about 180 commands × 19 codes; the static check is one-off |
| 3.6 allocation failure | the kernel's fault injection on each of about 140 allocation sites while the plain testers run | no crash, no leak, an error returned | machine time |
| 4.1 layers disagree | after every case of every walker, ask each layer for its state and compare | equality once quiet | free, once the walkers exist |
| 4.3 edges | generated boundary values for every numeric field of every command structure | no overflow report; documented refusal | small |
| 5.1 to 5.4 input | coverage-guided fuzzing: already running for the kernel; for the daemon's parsers, harnesses per protocol | sanitizers | medium |
| 5.2 not allowed in this state | **conformance walker**: every message of every protocol sent by a scripted peer in every state of the receiving state machine | documented rejection | needs the state tables written down: the real intellectual work |
| 6.x transport | the real driver bound to an **emulated USB device** that can stall, vanish, need a reset, refuse a resume; all 29 flag combinations of the device table | both sides: what the kernel reports and what the device saw | the largest single piece to build |
| 7.2 device table | static comparison of the driver's table with vendor id lists | mismatch list | small |
| 7.1, 7.3 firmware, real peers | a shelf of real controllers and a fixed script; every deviating peer once seen becomes a switch of a scripted peer | no timeout, no transport error | hardware; does not generalise |
| 8.x other layers | the functional suite's machines with a sound server added and a scripted headset; stories taken from field incidents | assertions at three levels: on the air, in each daemon, as seen by a client | largest agreement cost: three projects |
| 9.1, 9.2 change | every suite above run on every maintained kernel line and release candidate, compared case by case with the previous release | a case that changed | machine time |
| 9.4 tests that cannot fail | mutation: break the code on purpose and count the tests that notice | surviving mutants | medium |

**Variant analysis: the cheapest method of all.** Each defect already found is a pattern.
For each, write the pattern as a mechanical search (a semantic patch or a static-analysis
rule) and run it over the whole stack: "a wait made under this lock", "a status byte
assigned from an error number", "a lookup that returns an object without checking that it
is closing", "a completion that replies success with no payload". This needs no test
infrastructure and finds the siblings of what we have in days, not months. We have not
done it systematically.

**The invariants** that serve as the common oracle for the walkers:
1. no memory-error, leak, lock-order or data-race report, and no kernel warning;
2. every request receives exactly one reply, of the documented length;
3. no reply says success for something that did not happen;
4. once the system is quiet, every layer reports the same state, and it is a named state;
5. nothing remains after teardown: no reference, work item, timer, socket or request;
6. a plain operation afterwards still works;
7. a second identical run gives the same result.

## 7. The suite as a system

**Six inventories** describe the stack, each extractable from the sources by a script and
kept beside the tests, so that when upstream adds a command or a state the coverage report
shows a new uncovered row the same day. Sizes as measured (textual counts):

| inventory | size |
|---|---|
| commands and events at each boundary | 328 HCI commands defined, about 180 referred to by the kernel core; 111 events; 93 management commands and 50 events; 16 Bluetooth-level socket options; 35 ioctls; about 174 D-Bus methods and 241 properties in 55 interfaces |
| objects and their states | 9 shared socket/connection states; but adapter, connection and channel state is really flag sets (112, 35 and 33 flags), so the state tables must be written as named combinations |
| endings | 9 (section 4, branch 2) |
| configurations | 29 quirk flags read by the core; 29 distinct flag combinations in the USB driver's table; 10 emulated controller generations; 5 maintained kernel lines |
| peers | roles by profile, and per profile the list of legal but awkward behaviours (slow, reordered, refusing, disconnecting mid-procedure) |
| failures | 19 controller error codes, silence, lateness; about 140 allocation sites; 21 management status codes |

**Five generators** walk the product: the conformance walker (command × state), the
interleaving walker (procedure step × second event), the ending and failure walkers
(procedure step × ending or failure), a configuration sampler (every quirk alone, every
pair, every real combination from the device tables), and a model-based random sequence
generator on the whole stack whose failures are shrunk to a shortest sequence and stored as
fixed regression cases.

**One verdict:** the invariants of section 6, with instrumented builds as the default.

**One coverage report**, per inventory and by name: of the commands, how many were sent in
each state; of the procedure steps, how many were ended in each way; of the commands, how
many were failed with each code; of the quirks, how many were exercised. Line coverage of
the sources is a cross-check: a line never executed while every table is full means an
inventory lacks a row.

**Order of construction we would propose**, smallest and most independently useful first:
1. the coverage report over the tests that exist (no new test; shows the gaps in upstream's
   own terms);
2. variant analysis of the defects already found;
3. the static type separation of error numbers and status bytes;
4. a scripted answer in the emulated controller (chosen code, silence, lateness), then the
   failure walker;
5. the interleaving and ending walkers on simulated time;
6. a switch on the virtual driver to set any quirk, and all testers run per quirk;
7. emulation of the missing command group (sniff mode, role switch, link policy);
8. a sound server and a scripted headset in the functional machines;
9. the emulated USB device for the transport driver;
10. the random sequence generator.

**Acceptance test of the design:** run on a tree from before the fixes, each generator must
rediscover the defects of section 3 that lie in its class. A generator that does not is not
finished.

## 8. What would be done with what is found

"Find them all, then decide" needs the deciding to be designed too. Our current thinking,
for your criticism:

- **Triage by class, not by item.** One report per class with its members, the pattern, and
  one fix as the example, rather than dozens of unrelated patches.
- **Results before requests.** The first things offered upstream would be ones that ask
  nothing of the maintainers: a coverage table, tests in the form upstream already uses.
- **Memory-safety findings reachable from a remote device** would go through the projects'
  private security channels first, not the public list.
- **Volume.** The maintainers already absorb about seventy-five fixes a month. A tool that
  produces findings faster than they can be reviewed is a burden. Fixes with tests, in
  small independent pieces, each measured on every maintained kernel line, is the form
  that has been accepted from us so far.
- **Infrastructure changes** (emulator features, a new tester, a driver switch) would be
  proposed as a design on the mailing list before being written.

## 9. Limits and risks we already see

- **Coverage of a table is not correctness.** Every cell can be exercised under a weak
  invariant and prove little. The invariants are the part to review hardest.
- **The state tables could inherit the code's errors** if written by reading the code. Where
  the Bluetooth specification defines the states, they should come from there.
- **Combinatorial size.** The full product is beyond any budget. The design relies on
  walking per object and sampling configurations; cross-object cases are left to the random
  generator, which gives probability, not a guarantee.
- **Emulation fidelity.** An emulated controller is as correct as its author's reading of
  the specification. Real firmware, radio timing and real headsets stay outside.
- **Our sample is biased**: one machine, one transport (USB), classic audio and a little
  LE; no LE Audio in the field, no mesh in the field, no hostile peer.
- **False positives** from invariants that are too strict (for example "every layer reports
  the same state" during a transition) could discredit the suite early.
- **Ownership.** No single upstream owns the whole stack; branch 8 needs three projects to
  agree on a shared test.
- **The numbers in this document are textual counts**, not measurements of behaviour, and
  nothing in sections 5 to 8 has been built or run.

## 10. Questions for the reviewer

Please answer whichever you can; a short answer with a pointer is as useful as a long one.

**On the classification (section 4).**
1. Is "which assumption failed" the right principle of division? Is there an established
   taxonomy (for protocol stacks, for kernels, for concurrent systems) that we should adopt
   or map onto instead of inventing one?
2. Which classes are missing? Which leaves are really the same class, or are two?
3. Branches 10 and 11 cut across the others. Should the tree have a second axis
   (consequence or attacker model) instead of forcing them into one hierarchy?
4. For the leaves marked "not met": which would you expect to be the most populous in this
   stack, and why?

**On completeness (section 5).**
5. Is classifying the upstream fix history a sound way to complete the tree and obtain base
   rates? What would you do differently from keywords (sampling, manual reading, using the
   `Fixes:` graph, time between introduction and fix)?
6. Which outside corpora are worth the effort, and which are not?

**On the methods (section 6).**
7. For each class, is the proposed method the strongest known, or is there a better one
   (model checking of the state machines, deterministic simulation, symbolic execution,
   static analysis of a specific kind)?
8. Are the seven invariants sufficient and sound as a common oracle? Which would produce
   false positives? What is missing (for example a liveness property: "every procedure
   ends")?
9. Is variant analysis by semantic patches realistic at this scale, and which tools would
   you use?
10. Is the static separation of error numbers from status bytes practical in kernel C
    (annotations, a checker plug-in), or does it already exist?

**On prior art (section 2).**
11. What have we missed that already does part of this? We know of the kernel fuzzer, the
    emulated controller and the functional suite described above, and by name only of other
    Bluetooth simulators and scriptable host stacks used by other systems, and of academic
    over-the-air fuzzers. Which of them could serve as the scripted misbehaving peer, or as
    a second implementation for differential testing?
12. Is there precedent in another kernel subsystem (networking, USB, storage, a filesystem)
    for a generated, inventory-driven suite with a coverage report of this kind? What did
    it cost, and was it kept alive?

**On feasibility and order (section 7).**
13. Is the order of construction right? What would you build first to learn the most for
    the least?
14. Where would this design fail in practice: flakiness, run time, maintenance of the state
    tables, drift from upstream?
15. Is the acceptance test (rediscover the known defects on an old tree) a fair gate?

**On what to do with findings (section 8).**
16. How should a small outside project report a large number of findings of one class
    without burdening the maintainers or being ignored?
17. Which findings should not be published before a fix exists?

**Open.**
18. What is the strongest argument that this whole approach is the wrong one?
19. If you had one week, what experiment would you run to prove or disprove its value?

---

*Complete as of 2026-12-05. Written in three pieces and not edited afterwards. Counts are
from the upstream sources of late November 2026 and are approximate; the keyword table of
section 5.1 is rough by design.*
