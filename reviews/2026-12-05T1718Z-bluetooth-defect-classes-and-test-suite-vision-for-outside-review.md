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
- (`U7` as seen by the user) A browser opening the microphone made the headset lose its
  music profile until reconnection.

**Tests themselves.**
- (`BT-12`) Two test cases under one name. And the leak above: tests that pass while the
  thing under test leaks.

