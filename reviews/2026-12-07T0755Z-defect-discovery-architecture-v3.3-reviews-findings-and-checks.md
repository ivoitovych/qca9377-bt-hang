# Defect discovery: reviews of architecture version 3.3 — findings and checks

2026-12-07. Seven outside reviewers (numbered 1, 2, 3, 6, 7, 8, 9 as before) read version
3.3 with the request to attack it. This page records what they found, what was checked here
and how, and what changes. Findings only; the full texts are kept privately.

Checked against the same revisions as the fact register: BlueZ `1adfe662e`, the kernel's
Bluetooth tree `cf357cfc02`, PipeWire `20128216d`. "Read" means read there today. Commands
and output for each new fact are added to `bt-defect-discovery/FACTS-evidence.txt`.

## 1. The short answer

- **Verdict of all seven:** go on to the first running iterations after targeted
  corrections; no further design round; no version 4.
- **The design's structure stands** (records, properties, contracts with marks, witnesses,
  result per property, streams, seeds).
- **Three things in 3.3 were wrong in a way that would have spoiled the first iterations:**
  where replies can be observed (K1), what the documentation and the kernel say about the
  very command K2 uses, and what the discovery-race defect actually is (contract 5.6, H3,
  K6). All three were found by reviewers reading source, and all three are confirmed here.
- **Two of the new commitments promised more than their mechanism gives:** the isolation
  rule, and the claim that a bound on dependencies keeps complexity linear.
- **Two candidate defects came out of the review itself** and are entered in the
  sub-project's register as its first entries (section 5).

## 2. Facts the reviewers reported, and what the check found

| # | Statement (reviewers) | Check | Result |
|---|---|---|---|
| 1 | The client library can overlap requests: `mgmt_send_nowait()` writes at once, and reply commands jump the queue. The management tester already uses it in four places (6, 7, 8, 9, 2) | read `src/shared/mgmt.c`, `tools/mgmt-tester.c` | **Confirmed.** `mgmt_send_nowait()` calls `send_request()` directly; `can_write_data()` serves `reply_queue` before the pending check. Four call sites in the tester: two in the paths taken by three `force_power_off` cases, two in an add-device/remove-device overlap. **F-004 was too broad and F-006 falls;** open question Q3 is answered "yes" as far as reading goes |
| 2 | A second control socket does not see another socket's replies: a reply is queued to the requesting socket only, and copied to the monitor channel with the requester's socket cookie (all seven) | read `net/bluetooth/mgmt_util.c` | **Confirmed.** `mgmt_cmd_complete()` calls `sock_queue_rcv_skb(sk, …)` for the requester and sends a monitor record built with `hci_sock_get_cookie(sk)` to the monitor channel. **K1's "raw control socket beside the library" was the wrong observation point.** The monitor channel is the independent one, and its cookie makes "which socket" decidable |
| 3 | For Set Device Class the documentation says Command Status on failure; on the path K2 uses the kernel sends Command Complete with the error status and three bytes of class (6, 7, 2) | read `mgmt.c`: `set_dev_class()`, `mgmt_class_complete()` | **Confirmed.** Immediate rejections use `mgmt_cmd_status()`; the completion of the queued operation calls `mgmt_cmd_complete(…, mgmt_status(err), hdev->dev_class, 3)` whatever `err` is. So a shape check from table A fails on the base **and** on the tree with the status fix. A documentation-against-implementation discrepancy; register entry DD-0001 |
| 4 | The discovery-race defect is not a Stop Discovery history: in the project's own upstream test the scan-disable comes from the kernel's scan timeout, and no Stop Discovery is sent. In a Stop, Inquiry Cancel goes out before the scan-disable (6) | read BlueZ `49a70562f` (message and code), `hci_stop_discovery_sync()` | **Confirmed.** The test's comment: "the kernel's LE scan timeout ends the discovery". In `hci_stop_discovery_sync()` the cancel precedes the scan-disable whenever an inquiry runs. So clause F5 of contract 5.6, as written, places an Inquiry Complete after a successful cancel, which is the document's own illegal history. **H3's question ("F5 or F5b") has the answer "neither"**, and it was in a commit message of this project. The message also names the kernel fix (`96d006ae6445`), as the project's resume document does; the commit is not in the clones read here |
| 5 | Two timeout sources: the waiter in `__hci_cmd_sync_sk()` returns a timeout error by default, and `hci_cmd_timeout()` separately cancels the request with the same error; the handler also calls the driver's reset callback (6, 7, 2) | read `hci_sync.c`, `hci_core.c` | **Confirmed.** So the log line witnesses that the timer fired, not which path produced the status; and the reset callback exists for the USB driver and not for the virtual one, so an emulated controller never shows the reset |
| 6 | The two status mappings split by path, not by cause: on the synchronous path a controller status goes through `bt_to_errno()` and then the errno mapping, so the controller's own timeout codes also become Authentication Failed there, and a real authentication failure becomes Failed (6) | read `lib.c` `bt_to_errno()`, `mgmt.c` `mgmt_status()`, `mgmt_errno_status()` | **Confirmed.** 0x08 and 0x10 → `ETIMEDOUT` → Authentication Failed; 0x05 → `EACCES` → no case → Failed. F-022 held for the event path only. The timeout-status defect is wider than silence; the second half is register entry DD-0002 |
| 7 | The existing audio check accepts any block with a nonzero byte (7, 2) | read `test_streaming.py`, `_record_thread()` | **Confirmed**, with the test's own comment: exactness cannot be checked "due to encoding and possibly heavy underruns". So "signal arrived" there means "something nonzero arrived" |
| 8 | The restart test does check something after the restart: clean termination of the sound server and session manager (2) | read `shutdown()` | **Confirmed.** A signal or a nonzero exit raises. **F-081 was wrong as written** ("asserts nothing"); right is: nothing about connectivity or audio. The test also starts no stream before the restart |
| 9 | The LE Audio profile-switch test documents a switch-back that does not complete (2) | read its docstring | **Confirmed:** "Only one switch: switching back to the duplex profile does not complete here, the BAP reconfiguration gets no reply from BlueZ and times out." A lead for stream A, written down by upstream itself |
| 10 | Upstream's runner: the virtual-machine path shares the host's root read-only; a coverage directory is shared writable; the user-mode path mounts the host through hostfs with a read-only boot argument (6, 7, 2) | read `tools/test-runner.c` | **Confirmed** (`readonly=on` for the root share; `readonly=off` for the coverage share; `rootfstype=hostfs`, `hostfs=/`, `ro`). Lead L-10 is closed as read. In the user-mode path the guest is a host process and the read-only mount is the guest's own setting |
| 11 | Bluetooth sockets can be created only in the initial network namespace (6, 2) | read `af_bluetooth.c`, `bt_sock_create()` | **Confirmed.** A fresh network namespace cannot open one; an inherited descriptor still could |
| 12 | BlueZ has a diagnostic table of status meanings (8) | read `doc/btmon-mgmt.rst` | **Confirmed**, in the pairing section: Authentication Failed is "SMP or SSP authentication did not succeed"; Timeout is "Pairing timed out". Corroborates table B's first row; diagnostic text, not a rule for every command |
| 13 | "Ten controller generations" has no row and looks wrong (1) | read `emulator/btdev.h`, `hciemu.h` | Ten device types in the emulator's own list (one of them the withdrawn AMP type), nine in the tester-facing list. "Generations" was loose; the count gets a row |
| 14 | The second "illegal history" of 5.6 is not established by the quoted sentence: it says "should" to the host and prescribes no controller answer to a late cancel (6, 8) | re-read the two sentences already quoted | **Accepted.** The clause is our reading, not the specification's |
| 15 | N2, N3 and N6 of contract 5.6 are marked as documentation and are not in it (1, 7, 8, 9, 2, 3) | re-read the Stop Discovery text | **Accepted.** The document lists the three errors and does not say which condition gives which; and its silence about order is not a statement about order |
| 16 | The first posted version of the 2026-11-02 fix required another outcome; the daemon has the same stuck flag (1) | outside the stored trees | not checked; they stay leads, now reported twice with detail |

Rows 1, 2 and 4 are errors of mine in statements I had graded as read. Row 4 is the same
kind of error as the one this design exists to prevent: a defect described from memory of
its name, where the record said otherwise.

## 3. Contradictions found in 3.3, and what is done with each

| Where | Contradiction | Resolution |
|---|---|---|
| 5.3, 5.5, K2 | table B has no authority (`[read]`), yet K2 was to judge by it | K2 reports "agrees / disagrees with the proposed mapping"; a violation needs an established clause. The table's column is renamed from "admissible" to "proposed" |
| 5.5, 5.6 | table B forbids Success after "command disallowed"; F5b requires it | a procedure clause takes precedence over the general table where the requested effect is in place; said in the contract |
| 5.6, 6.1 | no whole-procedure deadline is established (O5), yet the scenario waits for one, and the discovery race was classed under liveness | until a deadline is established the wait is an observation budget; a stuck state is judged by the recovery probe and by truthful success, not by a deadline |
| 5.6 | F1 and F2a demand "stays stoppable"; O3 lists it as open | the demand is marked as proposed; O3 stays |
| 7.2, 7.4 | a healthy control has nothing to inject, but coverage required "injected" | the stage is "stimulus realised" (normal run; fault injected; legal event; mutation active) |
| 7.5 | all self-tests assigned to the first iteration, some need what later ones build | each self-test is required before the capability it guards is relied on |
| 7.5, 7.3 | "only the difference to the base is a result" would erase a violation present on both trees | the difference identifies a regression; a violation on both trees is still a result |
| 8.3, 8.4 | every component starts from a working seed; several have none | a stream starts from working behaviour; a new component starts with its smallest executable form and a test |
| 8.3 | "at most three dependencies keeps growth linear" | the bound limits declared edges only (section 4) |
| 8.4, 10 | `monitors` is base, first built in stream K, needed by A and T; stream Q has no way to run a command | section 4 |
| 8.5, 2 | "nothing can write to the machine" against a writable output directory and the hardware regime | restated (section 4) |
| 9 | "the sweep before the pilot", transport "later" | leftovers; removed |
| 10.1 | streams "never wait"; K6 waits for H3, bounds for H2 | independence redefined (section 4) |
| 10.1 | an exhausted budget is always "repair" | a fifth ending is added (section 4) |
| 10.2 | K3 holds two questions; A4 has none | K3 is split; A4 is removed until A3 stands |
| 12 | the lost-add defect assigned to "at most one outcome", which allows none | liveness is added to that row |
| 14.2 | "each `ext` row is re-derived by one script" although one is a paper | the sentence is narrowed to rows backed by a repository |

## 4. What changes in the design

### 4.1 Isolation: a tested capability, with a narrower and truer guarantee

Seven of seven: the rule is right and its mechanism was oversold. A read-only overlay is a
file-system device; it is not a boundary around a process.

**The guarantee, restated.** Outside an expressly authorised hardware experiment, running
the suite makes no persistent change to the host's files, services or devices, and reaches
no host resource that was not declared. Mutable state is disposable, except the declared
result directory. Undeclared host resources are **out of reach, not merely read-only**: the
main project's accident included weeks of *reading* the real journal. Where this cannot be
set up, nothing runs.

**Three things that 3.3 ran together:** *protection* (the change cannot happen), which is
required; *detection* (an attempt is reported), which the overlay gives only for writes
that go through it and leave something behind; *attribution* (which case did it), which
nothing gives yet. A file created and removed, a refused write, a request to a host daemon
and a write through an inherited descriptor leave nothing in an overlay.

**Ways through that reviewers named, each now a probe that must be caught:** an inherited
writable descriptor; an inherited connected socket; a host daemon's socket (including
abstract ones, which have no path to hide); a device node; signals to host processes
where there is no process namespace; mount propagation; the runner's writable coverage
share; a network the manifest "declared"; a child that outlives the run; a host-only
marker file that must be unreadable. Verified from outside the testbed, not by its own
report.

**Specific to this suite:** in the user-mode-kernel path the guest is a host process, so
the namespaces are the boundary and not the guest; the transport seed's usbip arrangement
has an endpoint on the host and a wrong bind attaches to the host's USB stack, so stream T
may not start until both ends are inside one guest or one confined network.

**The testbed stays outside the component graph but is versioned and tested like one,**
and each run records which testbed profile it ran in: a change of testbed can change what
a result means without any component changing.

**A new first iteration, X1,** before any stream runs code: one existing small tester run
inside the testbed, with its output arriving and every probe above caught, without
privilege and without loosening the host's security settings. On distributions that
restrict unprivileged namespaces this may fail; the answer is then another boundary (a
virtual machine around the whole run), not an unisolated run. **The seeds (K0, T0, A0, Q0)
are history, not iterations of the suite; none is run by this sub-project before X1.**

### 4.2 Components: the discipline stays, the theorem goes

- **What a bound on dependencies gives:** a linear number of *declared* edges. It does not
  bound how far a change travels (a chain of *n* has *n*−1 edges and about *n*²/2 dependent
  pairs), how many users of a shared part must be re-tested, or coupling that no manifest
  shows. 3.3 claimed linear complexity; that claim is withdrawn.
- **Three is a threshold for a second look, not an invariant.** A fourth dependency needs
  a written reason. No wrapper is created to get under the number.
- **Enforced:** no cycles; no import across streams; use only through the stated
  interface. **Reported, not enforced:** fan-in, fan-out, how many components one interface
  change touched, exceptions.
- **Nothing of the machinery is built first.** No checker, no manifests, no directories
  for twenty-one planned parts. A component is cut out when it has an interface that can
  be tested alone and a second user, or another real reason. The map is a sketch of where
  things would sit.
- **Three tiers, not two:** private to a stream; shared by named streams (an ordinary
  versioned component with its users listed); base (only what every stream needs). "Two
  streams use it" makes a shared component, not a base one.
- **`monitors` is not a base component.** The vocabulary of properties and the form of a
  result are shared; each check lives with the stream that needs it until a second stream
  needs the same check. In stream K the checks live **inside the native tester**, and the
  exported trace is for audit: otherwise each check would be written twice, once for the
  rival and once for the monitor.
- **The observer, the perturber and the rig of stream K start as one piece** inside the
  existing tester, and are separated when a reason appears.
- **`records` is an envelope only:** format version, source, a sequence number local to
  the source, a reference to a payload typed per boundary, and the health of the evidence.
  Socket, controller index and opcode are fields of the management payload, not of the
  envelope.
- **Exact revisions are recorded for every run;** a major version says what is compatible,
  not what ran. Below 1.0, and for every procedure contract, the user pins the exact
  revision. A corrected contract gives a new evaluation of the kept observation; it does
  not rewrite the old result.
- **Stream Q needs a way to issue commands.** It gets a small adapter of its own to the
  upstream tester, declared as such; it does not borrow stream K's.

### 4.3 What is stored: facts first, the verdict derived

One run can hold an established failure of a payload, an open timing clause and a later
loss of the collector. The seven-way verdict cannot say that, and 5.2 and 7.3 already
disagreed about such a run. Stored are the per-property results with their evidence and
the authority of the clause each was judged by; the single verdict is computed from them
for display. A finding need not be forced into one of the twelve properties: "none of
these" and "not evaluable" are legal. P1 is a statement about what a detector reported in
what was exercised, not that the underlying safety held.

A new grade in the fact register: `der`, derived by reasoning from named rows and not
itself in a source. F-006 was such a row and was wrong.

### 4.4 Streams and iterations

- **Independence, defined:** a stream can build, run and check its parts against pinned
  versions without an unfinished part of another stream. Comparing streams, attributing a
  result to a historical defect, and changing a shared interface need coordination, and
  the plan says where (K6 after H3; a claim about bounds after H2).
- **"Works" applies at accepted iteration boundaries.** The previous working revision is
  kept; work in between may be broken.
- **A fifth ending:** *could not be made trustworthy within the declared allowance; no
  conclusion about the target; this approach is suspended or replaced.* An exhausted
  budget is evidence about the practicality of an approach, and repair may not go on for
  ever.
- **Cost comparisons** record shared investigation time once and method time apart; the
  order (hand-written first, row second) is reversed on the next comparable procedure
  before any general claim; one pair is an observation, not a rate.
- **Number 1 of the three numbers is replaced.** "Mutants the rows catch and the rival
  misses" is near zero by construction once the rival has the same observations. Measured
  in its place: situations verified by each for the same declared set, and the marginal
  cost of one more.

**The iterations, as corrected:**

| Iteration | Was | Is |
|---|---|---|
| X1 | — | the testbed capability iteration of 4.1; prerequisite of everything that runs |
| H2 | "most need more than one fault: demote single-fault work, move Q up" | a distribution (operations, faults, actors, scheduling dependence, layers), read for which stream gains, not a majority rule |
| H3 | which history of 5.6 the discovery race is | **closed by reading** (row 4): neither. Its contract is "discovery ending on its own"; the control for 5.6 is the 2026-11-02 fix |
| K1 | a raw control socket beside the library; several questions | **one question:** on Set Device Class under silence, what does a monitor-channel observer establish (emitted; received by the requester; delivered to its callback), with the socket cookie, for one doubled Command Complete? Also recorded: reply form, status, which timeout path. Overlap is taken from the existing no-wait call, and witnessed |
| K2 | a three-way verdict against table B | three results reported apart: the kernel's timeout witnessed; the status agrees or disagrees with the *proposed* mapping; the reply form against the documented one (expected to differ on both trees: DD-0001). Mutant chosen on purpose: Timeout changed to Failed, which the table accepts and an exact-status test rejects |
| K3 | lost against answer-lost on a discovery command, plus delayed answers | **K3a:** the two on the Set Device Class fixture, where the controller's class can be read back; the question is clause F2b, since the hooks' behaviour is known. **K3b:** can an answer be kept and sent later; only if K3a shows the need |
| K4 | hand-written test first, then the row | the rival for an ending already exists as a data field of the tester; a paired cost observation, order to be reversed later |
| K5 | "Command Status and a later event" | a procedure chosen by someone else from a catalogue of the completion forms the management interface really has |
| K6 | no stop condition; the discovery race as control | control: the 2026-11-02 fix; stop if the full contract judges nothing that the shared block and the row do not |
| T1–T3 | value = new defects | value = situations verified beyond the occasional scenarios, at what cost; "nothing new" is not "nothing gained" |
| A1 | muted, and wrong device | also an unrelated nonzero signal and stale content, which the existing check is expected to accept; judged against what that test promises before anything is called a defect of it |
| A2 | add an assertion after the restart | needs a stream running before the restart and a stated rule for which reconnection is allowed |
| A3 | after A2 | independent of A2 |
| A4 | no question | removed until A3 stands |
| Q1 | "more per hour than interruption" | does the set model detect its controls and reduce them to native tests, against hand-written sequence tests of the same domain |
| S1 | one pattern | with a known positive (the reversed-domain defect) and legitimate negatives |

**The blind control** gets a protocol: eligibility written before selection; drawn by
someone else by a stated rule; revealed after the cases are frozen; every change after the
reveal recorded; an unsupported draw recorded, not silently replaced.

## 5. Two candidates for the register

Both were found by outside reviewers reading source and are confirmed in source here.
Neither has been run. Both go into `bt-defect-discovery/REGISTER.md` as candidates.

- **DD-0001.** Set Device Class answers a failure of its queued operation with Command
  Complete (error status, three bytes of class), where the management documentation says
  Command Status on failure. Which of the two is wrong is for the maintainers.
- **DD-0002.** On the synchronous path a controller's status is turned into an error
  number and back, which loses its meaning: an authentication failure is reported as
  Failed. (That the controller's own timeout codes become Authentication Failed on this
  path widens the main project's timeout-status defect; its one-line candidate fix covers
  them, since they pass through the same case.)

## 6. Raised and not taken, or not yet

| Proposal | Why |
|---|---|
| a different launcher or sandboxing product named now | the boundary is specified and tested (X1); which tool makes it is decided there |
| a separate execution rig for every stream from the start | only Q lacked one |
| a status per table-B row of "normative / accepted policy / provisional" | one distinction is enough for now: established or proposed. The maintainers' answer would create the middle one |
| start the outside sample of thirty to fifty defects now | agreed in substance; it has to be drawn by someone else, so it is asked of the operator, not scheduled here |
| inspect the academic fuzzer's artefact before K5 | a bounded look is cheap and is added to stream H; reproduction stays later |
| a version 4 | no reviewer wants one |

## 7. Where the changes are

`bt-defect-discovery/FACTS.md` (corrected and new rows, with commands),
`contracts/mgmt.stop-discovery.md` (draft 5), `PLAN.md`, `COMPONENTS.md`, `REGISTER.md`
(first two entries), and a dated entry in part 4 of the design. Version 3.3 in `reviews/`
is not edited.
