# Defect discovery: outside research on external knowledge and on an incremental process — findings and checks

2026-12-06. Five outside reviewers (numbered 1, 2, 3, 6, 8, 9 as before; six texts, reviewer 7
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
