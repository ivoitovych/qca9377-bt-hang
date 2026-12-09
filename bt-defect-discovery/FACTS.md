# Fact register

What the design of the defect-discovery suite rests on, one statement per row, each with how
well it is known. The design (`DECISIONS.md`, `PLAN.md`, `COMPONENTS.md`), the contracts and the plan (`PLAN.md`) may
rely on a row only at its grade. A row is never promoted because several readers agree; it is
promoted when someone does the thing the next grade names.

## Form, and how a row is re-derived

The form follows the project's register of upstream practice (`docs/upstream-practice.md`):
one fact per row, with its evidence (for a row read in a repository, the command and the
decisive output; for the other grades, as said below), where and when
it was checked, and when to look again. BRIEF section 7 asks the same of every claim: its
extraction command and verbatim output.

- **Rows graded `doc` or `read`, and rows graded `ext` that rest on a commit:**
  `tools/facts-evidence.sh` re-derives each from clones of the four upstream trees, at the
  revisions below. It prints, per fact id, the command, the output and the exit status.
  Its unedited output of 2026-12-08 is `FACTS-evidence.txt` (49 commands, all exit 0). No
  output was redacted.
- **Rows graded `ext` that rest on something else** have their own evidence under their
  table and are not covered by that script: F-032 and F-033 (saved pages of a public mail
  archive) and F-100 (a paper). The command shown for F-100 ends in a count of zero, for
  which `grep -c` exits 1: that is the expected result there, not a failed check.
- **Rows graded `rec`** are read from the main project's records; F-118 has its command
  under its table.
- **Rows graded `spec`:** the command is given under the table.
- **F-006** was an inference and is withdrawn; rows graded `der` have no command of their
  own and name the rows they rest on.
- **F-100** (a paper): the command is given under its table.
- **Checked:** the date column. **Look again:** a `read` or `doc` row when its file changes
  upstream; any row before it is quoted outside this sub-project; all of them when the
  revisions below are moved. The kernel revision `cf357cfc02` is a tip of the Bluetooth
  maintainers' tree, which is rebased (`docs/upstream-practice.md`, P-3): it may not exist
  later under that id. The three fix commits cited by id (`60b10121db`, `5548fb51aa`,
  `71af682ba4`) are ancestors of mainline `4843f6873f` (2026-11-21;
  `git merge-base --is-ancestor <id> 4843f6873f`, exit 0 for each), so those ids are stable.

Until 2026-12-07 this page gave file, function and revision and no command. Writing the
commands found one error: F-066 said fifteen functional modules; the count is thirteen.

## Grades

| Grade | Meaning |
|---|---|
| `spec` | read in the Bluetooth specification, version and section given |
| `doc` | read in the interface documentation of the component, at a revision |
| `read` | read in source at a revision. Says what the code does, never that it is right |
| `obs` | observed once in a run we made |
| `repro` | reproduced: same result on repeated runs, record kept |
| `meas` | measured, with the method and the numbers kept. A measurement is of one environment on one day |
| `ext` | published by others (a commit message, a paper). Not checked by us beyond reading it |
| `der` | derived by reasoning from the rows named, not itself in a source. To be observed before anything rests on it |
| `rec` | read in the main project's own records. Not re-run by this sub-project; no better than the record it comes from |
| `lead` | reported to us and not yet checked |

Revisions: BlueZ `1adfe662e` (2026-11-18); kernel, Bluetooth tree `cf357cfc02` (2026-11-20);
PipeWire `20128216d` (2026-11-22); WirePlumber `c6a331d2` (2026-11-21); Core Specification 7.0.

## The management interface and its client library

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-001 | Stop Discovery's documented errors are Rejected, Invalid Parameters, Invalid Index; it answers with Command Complete on success or failure | `doc` | `doc/mgmt-protocol.rst` | 12-06 |
| F-002 | The Discovering event may come and go several times between start and stop | `doc` | same | 12-06 |
| F-003 | Set Powered and Set Device Class answer Command Complete on success, Command Status on failure | `doc` | same | 12-06 |
| F-004 | An ordinary request sent with `mgmt_send()` on one handle is not written while another is pending. **Two exceptions** (added 2026-12-07; until then this row said "writes no new request while one is pending", which was too broad): reply commands jump the queue, and `mgmt_send_nowait()` writes at once (F-008) | `read` | `src/shared/mgmt.c`, `can_write_data()`, `mgmt_send_nowait()` | 12-07 |
| F-005 | A reply that matches no pending request by opcode completes the first request pending on the same controller index | `read` | `src/shared/mgmt.c`, `request_complete()` | 12-06 |
| F-006 | **Withdrawn 2026-12-07.** It said that two requests submitted through the library do not overlap at the kernel. It was derived from F-004 as then worded and is false: see F-008. What remains from F-005: a doubled reply may be handed to the next pending request or dropped | `der`, withdrawn | — | 12-07 |
| F-007 | The tester's accounting did not count unexpected statuses and failed set-ups as failures until September 2026 | `ext` | BlueZ `9015ae322`, `86dfa8e3b` | 12-06 |
| F-008 | The management tester already overlaps requests with `mgmt_send_nowait()`: in the two paths taken by the three cases that set `force_power_off`, and in an add-device/remove-device case | `read` | `tools/mgmt-tester.c` | 12-07 |
| F-009 | The kernel queues a Command Complete or Command Status to the requesting socket only, and sends a copy to the monitor channel that carries that socket's cookie. Another control socket does not receive it. The copy is not guaranteed: F-013 | `read` | `net/bluetooth/mgmt_util.c`, `mgmt_cmd_complete()`, `mgmt_cmd_status()` | 12-07 |
| F-010 | BlueZ's guide to reading traces has tables of diagnostic meanings for statuses. Its general one: Failed, "Generic failure; check HCI events for root cause"; Authentication Failed, "Pairing or authentication procedure failed"; Timeout, "Operation timed out". (A second table, in its pairing section, reads them for pairing.) Diagnostic text, not a rule for which status a command must return | `doc` | `doc/btmon-mgmt.rst` | 12-07 |

## The kernel

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-011 | The client library has a timeout of its own: when it expires, the request's callback is called with status Timeout and an empty payload, without any reply from the kernel. A Timeout seen in a callback is therefore not evidence of what the kernel sent | `read` | `src/shared/mgmt.c`, the request timeout handler | 12-07 |
| F-012 | The copy of a reply to the monitor channel is sent whether or not queueing it to the requesting socket succeeded. A monitor record shows that the kernel built and emitted a reply and for which socket; it does not show that the client received it. The reverse does not hold either: a reply can be queued with no monitor copy (F-013, added 2026-12-08). The cookie names a socket, not a request: two like requests on one socket stay indistinguishable | `read` | `net/bluetooth/mgmt_util.c`, `mgmt_cmd_complete()` | 12-07 |
| F-013 | The monitor copy of a reply is not guaranteed. It is allocated separately from the reply, without waiting; if that allocation fails, the reply is still queued to its socket and no monitor record is made. And a monitor socket that cannot take a record (the copy for it cannot be made, or its receive queue refuses it) loses that record without notice. So a monitor record shows an emission; the absence of one does not show that nothing was emitted | `read` | `net/bluetooth/mgmt_util.c`, `create_monitor_ctrl_event()`, `mgmt_cmd_complete()`; `net/bluetooth/hci_sock.c`, `__hci_send_to_channel()` | 12-08 |
| F-014 | A socket's cookie is not offered to the socket by any socket option; it is written into monitor records, among them the record of the socket's opening, and those opening records are replayed to a monitor when it opens. An opening record is itself a monitor record and can be missing (F-013) | `read` | `net/bluetooth/hci_sock.c`, `send_monitor_control_replay()`, the `getsockopt` handlers | 12-08 |
| F-015 | The client library logs each reply it receives, with its form (complete or status), opcode and status, before it matches the reply to a request. The log goes to a debug callback the client sets; upstream's management tester sets it only when run in its debug mode | `read` | `src/shared/mgmt.c`, `can_read_data()` | 12-08 |
| F-020 | Command timeout is 2 s; on expiry, **if a request is outstanding**, the kernel logs "command 0x%4.4x tx timeout" and cancels the pending synchronous request with a timeout error (otherwise it logs a line without the opcode); it then calls the driver's reset callback **if the driver has one**, sets the command credit count to 1 and restarts the command work | `read` | `hci_core.c`, `hci_cmd_timeout()`; `hci.h` | 12-07 |
| F-021 | A separate 4 s timer handles a controller that grants no credits, and ends in a controller reset; during controller initialisation it returns without doing so | `read` | `hci_ncmd_timeout()` | 12-07 |
| F-022 | A timeout error number is reported to the management client as Authentication Failed. **On the event path** controller timeout statuses are reported as Timeout through the status table; on the synchronous path they are not (F-029). This is the timeout-status defect (`BT-21`) | `read` | `mgmt.c`, `mgmt_errno_status()`, `mgmt_status_table[]` | 12-07 |
| F-023 | Stop Discovery is rejected unless discovery is finding or resolving; the requester need not be the one who started it; closing a management socket does not stop discovery | `read` | `mgmt.c` | 12-06 |
| F-024 | A failed stop returns discovery to "finding" if the inquiry or the active scan still runs; a completion arriving after the timeout still finishes the stop | `read`, `ext` | `60b10121db` (2026-11-02) | 12-06 |
| F-025 | A cancel answered "command disallowed" with no inquiry running is treated as success | `read` | `hci_event.c`, `hci_cc_inquiry_cancel()` | 12-06 |
| F-026 | A state change of an advertising instance can happen with no controller traffic | `ext` | `5548fb51aa` (2026-10-14) | 12-06 |
| F-032 | The fix of 2026-11-02 changed its own required outcome during review. As first posted (2026-10-27) it moved a failed stop to "stopped" ("Move the discovery to DISCOVERY_STOPPED also when stopping it failed"); from its third version on it goes back to "finding" while the inquiry or active scan still runs, and the fourth narrows when. A contract fixed on the first posting would have called the merged fix a defect | `ext` | the kernel mailing-list archive, postings of 2026-10-27 and 2026-10-30; commands under this table | 12-07 |
| F-033 | That fix was reproduced by its author with a new management-tester case ("Stop Discovery - Scan Disable Failed 1": the emulator answers the scan-disable with an error) which he offered to send to BlueZ; "only tested with the emulator, not with real controllers". The case is not in BlueZ at the revision above | `ext` | same postings | 12-07 |
| F-027 | Set Device Class answers a failure of its queued operation with **Command Complete** carrying the mapped status and three bytes of class; only its immediate rejections use Command Status: Not Supported, Busy and Invalid Parameters. A powered-off adapter is not rejected; it gets Command Complete with success (added 2026-12-08). The documentation (F-003) says Command Status on failure | `read` | `mgmt.c`, `mgmt_class_complete()`, `set_dev_class()` | 12-07 |
| F-028 | A timed-out command has two sources of its timeout error: the waiter in `__hci_cmd_sync_sk()` returns it when its own wait ends, and `hci_cmd_timeout()` cancels the request with the same error. The log line of F-020 shows that the timer fired, not which of the two produced the status | `read` | `hci_sync.c`; `hci_core.c` | 12-07 |
| F-029 | On the synchronous path a controller status is turned into an error number (`bt_to_errno()`) and then into a management status (`mgmt_errno_status()`). So the controller's timeout statuses 0x08 and 0x10 become Authentication Failed there, and its authentication failure 0x05 becomes Failed (its error number has no case) | `read` | `lib.c`; `mgmt.c`, `mgmt_status()` | 12-07 |
| F-030 | When a discovery is stopped, Inquiry Cancel is sent before the scan is disabled, whenever an inquiry is running | `read` | `hci_sync.c`, `hci_stop_discovery_sync()` | 12-07 |
| F-031 | A Bluetooth socket can be created only in the initial network namespace | `read` | `af_bluetooth.c`, `bt_sock_create()` | 12-07 |

Evidence for F-032 and F-033 (2026-12-07; a public archive of the kernel mailing list; the
pages were saved and the commands run on the saved copies):

```
$ for m in 2610.3/07224 2610.3/13743; do curl -sL -A 'curl/8' https://lkml.iu.edu/$m.html | sed 's/<[^>]*>//g' | grep -E '^Date:|Move the discovery|Changes in v[34]:|Go back to DISCOVERY_FINDING instead|Scan Disable Failed 1|Only tested with|send the mgmt-tester case'; done
Date:  Tue Oct 27 2026 - 12:57:24 EST
Move the discovery to DISCOVERY_STOPPED also when stopping it failed,
Scan Disable Failed 1&quot;, in which the emulator answers LE Set Scan Enable
before. Only tested with the emulator, not with real controllers. I can
send the mgmt-tester case to BlueZ if you want it.
Date:  Fri Oct 30 2026 - 00:30:12 EST
Move the discovery back to DISCOVERY_FINDING when stopping it failed
Changes in v4:
Changes in v3:
- Go back to DISCOVERY_FINDING instead of DISCOVERY_STOPPED when
Scan Disable Failed 1&quot;, in which the emulator answers the first LE Set
Only tested with the emulator, not with real controllers. I can send
exit 0
```

(`&quot;` in the output is the page's own encoding of a quotation mark, left as fetched.)

## The specification

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-040 | "No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process." | `spec` | Core 7.0, Vol 4 Part E, 7.1.2 | 12-06 |
| F-041 | Inquiry Cancel "should only be issued after … an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs" | `spec` | same | 12-06 |

Evidence for F-040 and F-041 (2026-12-06; the page is the standards body's public HTML of
the Core Specification 7.0, HCI functional specification; 5,656,661 bytes as fetched):

```
$ curl -sL -A 'curl/8' 'https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v7.0/out/en/host-controller-interface/host-controller-interface--hci--functional-specification.html' \
  | sed 's/<[^>]*>/ /g' | tr -s ' \n' ' ' \
  | grep -o -E 'No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process|should only be issued after the HCI_Inquiry command has been issued, an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs' \
  | sort | uniq -c
      3 No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process
      1 should only be issued after the HCI_Inquiry command has been issued, an HCI_Command_Status event has been received for the Inquiry command, and before the HCI_Inquiry_Complete event occurs
exit 0
```

The first sentence occurs three times: under Inquiry Cancel (7.1.2), Periodic Inquiry Mode
(7.1.3) and Exit Periodic Inquiry Mode (7.1.4). The output above was produced from the
saved copy of that fetch, not from a second fetch.

## The emulator and the testers

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-060 | Four hook points: before a command, after a command, before an event, after an event. The hook returns a truth value | `read` | `emulator/hciemu.h` | 12-06 |
| F-061 | Before-command false: the command is neither executed nor answered. After-command false: executed, its Command Complete not sent. Before-event false: the command's completion function is not run. After-event false: the event is not sent. **Read for the default command path; a command with a completion function of its own is to be checked before a case relies on these meanings** | `read` | `emulator/btdev.c`, `run_hooks()` call sites | 12-07 |
| F-062 | No hook keeps an answer and sends it later; the one delay in the management tester sleeps inside the hook | `read` | `tools/mgmt-tester.c` | 12-06 |
| F-063 | The emulator reports the controller's scan state: `hciemu_get_central_scan_enable`, `hciemu_get_central_le_scan_enable` | `read` | `emulator/hciemu.h` | 12-06 |
| F-064 | The management tester is data-driven (`struct generic_data`) and already uses hooks; it has tests for an Inquiry Complete arriving between the scan-disable and its completion | `read` | `tools/mgmt-tester.c`; `49a70562f` | 12-06 |
| F-065 | 514 management-tester cases: 83.6 s in a virtual machine, 111.6 s under user-mode Linux, 42.6 s with time travel. Two other testers are slower with time travel than in a virtual machine | `ext` | `a7e9a42a7` (2026-10-29) | 12-06 |
| F-066 | Functional-test machines start lazily and are reused; thirteen functional test modules (corrected 2026-12-07 from fifteen, a miscount; the directory holds sixteen Python files, thirteen named `test_*.py` and three helpers); a marker for known failures | `read` | `doc/test-functional.rst`, `test/functional/` | 12-06 |
| F-067 | The emulated USB host controller has no isochronous transfers | `read` | `dummy_hcd.c` | 12-06 |
| F-068 | The project's upstream tests for the discovery race do **not** send Stop Discovery: "the kernel's LE scan timeout ends the discovery", and the Inquiry Complete is injected between the scan-disable that the timeout sends and its Command Complete. Their commit message names the kernel fix `96d006ae6445` (not in the clones read here) | `read`, `ext` | `tools/mgmt-tester.c`; BlueZ `49a70562f` | 12-07 |
| F-069 | Upstream's test runner: in the virtual-machine path the host's root is shared read-only and, when coverage is on, one build directory is shared writable; in the user-mode path the host is mounted through hostfs with a read-only boot argument, which is the guest's own setting | `read` | `tools/test-runner.c` | 12-07 |
| F-070 | The emulator defines ten controller types (one of them the withdrawn AMP type); the tester-facing list has nine | `read` | `emulator/btdev.h`, `emulator/hciemu.h` | 12-07 |
| F-071 | The emulator offers queries for its address, features, supported commands, scan state and advertising address, and none for the class of device it holds | `read` | `emulator/hciemu.h`, `emulator/btdev.h` | 12-08 |
| F-072 | Upstream's management tester is one source file of 16,801 lines, and registers its cases inside its own `main()`. (Counted again 2026-12-08 at the full revision id, 568,325 bytes, after one reviewer retrieved 15,584 lines; two other reviewers found 16,801) | `read` | `tools/mgmt-tester.c` | 12-08 |
| F-073 | Upstream declares the management tester's source list and the tester programs in one build file | `read` | `Makefile.tools` | 12-08 |

## The sound server and the session policy

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-080 | Seven tests in the streaming test file; six assert a recorded signal at the receiving machine (F-083 says what "signal" means there) | `read` | `test/bluezenv/test_streaming.py` | 12-07 |
| F-081 | The daemon-restart test checks, after the restart, that the sound server and the session manager end cleanly (a signal or a nonzero exit raises). It checks nothing about connectivity or audio, and starts no stream before the restart. **Until 2026-12-07 this row said "asserts nothing after the restart"; that was wrong.** It was introduced as an expected failure because the session manager could crash; no such marker is in the file now | `read`, `ext` | same; `094cdbfb7` (2026-09-30) | 12-07 |
| F-082 | Switch to the headset profile 500 ms after a capture stream links; back 4 000 ms after the last unlinks; both are settings, and the switch can be turned off | `read` | WirePlumber configuration and `autoswitch-bluetooth-profile.lua` | 12-06 |
| F-083 | The signal check of those tests accepts any recorded block that contains a nonzero byte; the test's own comment says exactness cannot be checked because of encoding and underruns | `read` | `test_streaming.py`, `_record_thread()` | 12-07 |
| F-085 | The broadcast test carries its own note that it "is sometimes flaky" for a reason in BlueZ, with a workaround in the test | `read` | `test_streaming.py`, comment above the broadcast test | 12-07 |
| F-084 | The LE Audio profile-switch test makes one switch only: "switching back to the duplex profile does not complete here, the BAP reconfiguration gets no reply from BlueZ and times out" | `read` | `test_streaming.py`, docstring of `test_pipewire_bap_profile_switch` | 12-07 |

## Other tools

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-100 | The academic fuzzer for this host stack assumes a hostile controller; on Linux its detectors are the memory, lock and undefined-behaviour checkers, hung-task and stalled-work detection; 18 bugs over two systems; it does not mention the management interface | `ext` | the paper (WOOT 2026) | 12-06 |

Evidence for F-100 (2026-12-06; the paper's PDF from the conference's site, converted with
`pdftotext -layout`):

```
$ grep -n -E 'compromised HCI controller|We enabled KASAN|tion, and work queue stalls' paper.txt; grep -c -i 'mgmt' paper.txt
268:Bluetooth host stack by compromised HCI controller. Thus, […]
461:[…] We enabled KASAN, lockdep, UBSAN, hung task detec-
462:[…] tion, and work queue stalls in the Linux kernel, and ASAN in
0
```

(`[…]` marks the other column of the two-column page, cut here; `grep -c` exits 1 on a
count of 0, which is the result.) The "18 bugs over two systems" is from the paper's
abstract page.

## The main project's own records

Read from the main project's records and not re-run by this sub-project (grade `rec`). Rows F-110 to F-117 stood in version 3.3 of the review document only; they were left out when the register was rebuilt for version 3.4, which still cited F-117. Restored here 2026-12-07, with F-118 added.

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
| F-118 | The transport emulation of F-111 runs wholly inside its guest. The emulated controller is a program started in the guest; it makes a socket pair and hands one end to the guest's own usbip virtual host controller through that controller's `attach` file. There is no usbip server, no network link and no process on the host side of the link. (Inference from this: what would reach a host is the same program started outside a guest, with privilege, on a machine where that virtual host controller is loaded) | `rec` (read in the project's record and script; not run by us) | `results/bt17-emulation-2026-11-13/README.md`; `harness/bt17-emu.py`, `attach()` | 12-07 |

Evidence for F-118 (2026-12-07, in the main repository):

```
$ grep -n -e 'inside the guest' -e 'socketpair' -e '/attach' results/bt17-emulation-2026-11-13/README.md results/bt17-emulation-2026-11-13/harness/bt17-emu.py
results/bt17-emulation-2026-11-13/README.md:13:  inside the guest. It speaks usbip to `vhci_hcd`, so the kernel sees a USB device:
results/bt17-emulation-2026-11-13/harness/bt17-emu.py:120:        kfd, self.sock = socket.socketpair()
results/bt17-emulation-2026-11-13/harness/bt17-emu.py:121:        with open(base + "/attach", "w") as f:
```

## Measured by this sub-project

| Id | Statement | Grade | Where | Date |
|---|---|---|---|---|
| F-120 | Without hardware virtualisation, in the cloud environment where this sub-project is written, QEMU's software emulation boots the pinned kernel and runs upstream's whole management tester: 529 of 529 cases pass, in 85 s on a kernel without detectors and in about 224 s on upstream's tester configuration (memory-error detector and lock prover on) | `meas` | `records/2026-12-08-emulation-in-the-cloud-environment.md` | 12-08 |
| F-121 | A fresh guest costs 3.8 s to boot, run a trivial command and stop (13 s with the detectors); a job given to a guest that is kept up costs 0.6 s of overhead (2.5 s with the detectors). One tester case on a kept guest takes about 0.7 to 1 s | `meas` | the same | 12-08 |
| F-123 | The project's case "Set Device Class - Timeout 1" applies to the pinned BlueZ revision and, on the pinned kernel in a fresh emulated guest, fails with "got Authentication Failed (0x05) expected Timeout (0x08)" after 2.06 s. Seen once, not in a qualified profile; it agrees with F-110 | `obs` | the same, "Two later checks" | 12-08 |
| F-124 | In its ordinary launch upstream's runner starts its guest's kernel with ACPI and the interrupt controller off, and the guest then has one processor whatever number the emulator is given (seen). The runner leaves those two parameters out when a PCIe device is passed to the guest (read in `tools/test-runner.c`; not tried) | `obs`, `read` | the same | 12-08 |
| F-122 | The time of a tester case is set by the timers it waits for, not by computation: median 0.03 s, nine in ten under 0.15 s, and the slowest are the two simultaneous-discovery cases at 12.3 s each | `meas` | the same | 12-08 |

## Related entries in `docs/upstream-practice.md`

That register holds facts about how the upstreams behave, checked by the main work. They
are not copied here. The ones this sub-project leans on, and where:

| Entry there | Bears on |
|---|---|
| T-1, C-1: upstream's kernel CI runs the management tester (and the mesh tester) on any change to the management files | delivery: a native test in that tester runs on later patches without us (`PLAN.md`, what a step leaves) |
| T-3, C-8: current testers fail many cases on older kernels and some checks fail on the base; "judge only the difference between base and patched" | iteration K1 begins with a run of the unmodified tester |
| T-5: the BlueZ testers never load the USB transport driver; the project's own evidence for that driver is an emulated USB device bound to the real driver over usbip, with the leak detector and the memory-error detector | the transport adapter (BD3): an arrangement already used here, beside the one the design names |
| T-6: a tester run can end with exit status 0 when the tester failed; read its output | the verdict path of every step; with F-007 |
| B-1 to B-7: how a BlueZ test that accompanies a kernel fix is posted and named | the form of what a step leaves |
| P-3: the Bluetooth maintainers' tree is rebased; quote the mainline id | the ids in this page (see "Form", above) |
| X-2 (contested): whether a fix to a management status with a client-visible change belongs in stable | `BT-21` and the status-mapping table: a corrected status is itself a visible change |
| D-1: the sound server's project rules for what is filed there | steps A2 and A3: what leaves for that project is the operator's to write and post |
| "Reported, unverified": that the kernel CI runs the management tester from BlueZ master, so a new case that needs an unapplied fix fails other people's CI | any native test for an unfixed defect (`BT-21`); unverified there, so a lead here |

**Where the two registers do not say the same thing** (left as they are):
- the management tester's case count: 531 there (T-3, runs of 2026-11-23), 514 in F-065
  (upstream's commit of 2026-10-29), "about 530" in the design. Different revisions and
  different ways of counting; none is wrong for its own date.
- T-6 and F-007 are different defects of the tester's accounting (the runner's exit
  status; unexpected statuses and failed set-ups), not one fact told twice.

## Leads (reported, not checked)

| Id | Statement | From |
|---|---|---|
| L-01 | **Closed 2026-12-07 (F-032)** | — |
| L-02 | **Closed 2026-12-07 (F-033)** | — |
| L-03 | A report against the daemon: a failed stop leaves its "discovering" flag set. Two reviewers describe the report's state differently (open since 2024 with a fix referenced in October 2026; closed in July 2025 and cited again in October 2026). Not read by us | reviewers 1, 7 |
| L-04 | Discovery-state fixes by other authors, June–July 2026. Not found by a search of commit subjects | reviewer 6 |
| L-05 | A tester patch of 2026-12-03 drops a completion to test for a connection event | reviewer 8 |
| L-06 | **Closed 2026-12-07 (F-068):** the discovery race is neither history F5 nor F5b of the Stop Discovery contract; it happens when a discovery ends on its own | ours |
| L-07 | The one-line descriptions of the forty defects in the architecture documents, against the issue register | ours; the maintainer's check |
| L-08 | The standards body's qualification test material as a source of clauses; whether it can be read without membership | reviewers 2, 8 |
| L-10 | **Closed 2026-12-07 (F-069)** | — |
| L-15 | **No decision rests on these counts; the background says so since 2026-12-08.** The counts in the design's background (about 1,000 tester cases in 13 programs; ten status codes expected by no test; 29 quirks of which the virtual driver sets 4; 2 of 14 link-policy commands emulated): from `tools/inventory-counts.py` on trees of 2026-11-23, by pattern matching; not re-run at the revisions of this page and without rows here | ours; reviewer 1 |
| L-13 | **Closed 2026-12-07 (F-118)** | — |
| L-16 | Two details given by reviewers and not checked, because the trees stored here hold neither that history nor that driver: that the handling of F-025 dates from a commit of 2020 (`adf1d6926444`); that the virtual controller driver sets no reset callback (F-020). That the USB transport driver sets one on the path the project's device takes is in the project's record (the emulation's description, F-118) | reviewers 1, 2 |
| L-14 | That file descriptors, daemon sockets and device nodes pass through an overlay to the real object | reviewers 6, 9; general knowledge, not checked here |
| L-09 | An emulated peer that can record received audio to a file | reviewer 9 |
