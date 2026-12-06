# Fact register

What the design of the defect-discovery suite rests on, one statement per row, each with how
well it is known. The design (`design/part-4-…`), the contracts and the plan (`PLAN.md`) may
rely on a row only at its grade. A row is never promoted because several readers agree; it is
promoted when someone does the thing the next grade names.

## Grades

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

Revisions: BlueZ `1adfe662e` (2026-11-18); kernel, Bluetooth tree `cf357cfc02` (2026-11-20);
PipeWire `20128216d` (2026-11-22); WirePlumber `c6a331d2` (2026-11-21); Core Specification 7.0.

## The management interface and its client library

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-001 | Stop Discovery's documented errors are Rejected, Invalid Parameters, Invalid Index; it answers with Command Complete on success or failure | `doc` | `doc/mgmt-protocol.rst` | 12-06 |
| F-002 | The Discovering event may come and go several times between start and stop | `doc` | same | 12-06 |
| F-003 | Set Powered and Set Device Class answer Command Complete on success, Command Status on failure | `doc` | same | 12-06 |
| F-004 | The client library writes no new request while one is pending | `read` | `src/shared/mgmt.c`, `can_write_data()` | 12-06 |
| F-005 | A reply that matches no pending request by opcode completes the first request pending on the same controller index | `read` | `src/shared/mgmt.c`, `request_complete()` | 12-06 |
| F-006 | From F-004 and F-005: two requests submitted through the library do not overlap at the kernel; a doubled reply may be delivered to the next request or dropped. Neither has been run | `read` (inference) | — | 12-06 |
| F-007 | The tester's accounting did not count unexpected statuses and failed set-ups as failures until September 2026 | `ext` | BlueZ `9015ae322`, `86dfa8e3b` | 12-06 |

## The kernel

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-020 | Command timeout is 2 s; on expiry the kernel logs "command 0x%4.4x tx timeout", cancels the pending synchronous request with a timeout error, sets the command credit count to 1 and restarts the command work | `read` | `hci_core.c`, `hci_cmd_timeout()`; `hci.h` | 12-06 |
| F-021 | A separate 4 s timer handles a controller that grants no credits, and ends in a controller reset | `read` | `hci_ncmd_timeout()` | 12-06 |
| F-022 | A timeout error from below is reported to the management client as Authentication Failed, while controller timeout statuses are reported as Timeout (`BT-21`) | `read` | `mgmt.c`, `mgmt_errno_status()`, `mgmt_status_table[]` | 12-06 |
| F-023 | Stop Discovery is rejected unless discovery is finding or resolving; the requester need not be the one who started it; closing a management socket does not stop discovery | `read` | `mgmt.c` | 12-06 |
| F-024 | A failed stop returns discovery to "finding" if the inquiry or the active scan still runs; a completion arriving after the timeout still finishes the stop | `read`, `ext` | `60b10121db` (2026-11-02) | 12-06 |
| F-025 | A cancel answered "command disallowed" with no inquiry running is treated as success | `read` | `hci_event.c`, `hci_cc_inquiry_cancel()` | 12-06 |
| F-026 | A state change of an advertising instance can happen with no controller traffic | `ext` | `5548fb51aa` (2026-10-14) | 12-06 |

## The specification

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-040 | "No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process." | `spec` | Core 7.0, Vol 4 Part E, 7.1.2 | 12-06 |
| F-041 | Inquiry Cancel "should only be issued after … an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs" | `spec` | same | 12-06 |

## The emulator and the testers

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

## The sound server and the session policy

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-080 | Seven streaming tests; six assert a recorded signal at the receiving machine | `read` | `test/bluezenv/test_streaming.py` | 12-06 |
| F-081 | The daemon-restart test asserts nothing after the restart; it was introduced as an expected failure because the session manager could crash; no such marker is in the file now | `read`, `ext` | same; `094cdbfb7` (2026-09-30) | 12-06 |
| F-082 | Switch to the headset profile 500 ms after a capture stream links; back 4 000 ms after the last unlinks; both are settings, and the switch can be turned off | `read` | WirePlumber configuration and `autoswitch-bluetooth-profile.lua` | 12-06 |

## Other tools

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-100 | The academic fuzzer for this host stack assumes a hostile controller; on Linux its detectors are the memory, lock and undefined-behaviour checkers, hung-task and stalled-work detection; 18 bugs over two systems; it does not mention the management interface | `ext` | the paper (WOOT 2026) | 12-06 |

## Leads (reported, not checked)

| Id | Statement | From |
|---|---|---|
| L-01 | The first posted version of the 2026-11-02 fix required "stopped" where the merged one requires "finding" | reviewer 1 |
| L-02 | A tester case "Stop Discovery - Scan Disable Failed 1" accompanies that fix. Not in BlueZ at the revision above | reviewer 1 |
| L-03 | A report against the daemon: a failed stop leaves its "discovering" flag set | reviewer 1 |
| L-04 | Discovery-state fixes by other authors, June–July 2026. Not found by a search of commit subjects | reviewer 6 |
| L-05 | A tester patch of 2026-12-03 drops a completion to test for a connection event | reviewer 8 |
| L-06 | Whether `BT-9`'s original capture is history F5 or F5b of the Stop Discovery contract | ours |
| L-07 | The one-line descriptions of the forty defects in the architecture documents, against the issue register | ours; the maintainer's check |
| L-08 | The standards body's qualification test material as a source of clauses; whether it can be read without membership | reviewers 2, 8 |
| L-09 | An emulated peer that can record received audio to a file | reviewer 9 |
