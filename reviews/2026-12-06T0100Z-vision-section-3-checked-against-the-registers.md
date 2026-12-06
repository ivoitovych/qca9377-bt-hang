# Section 3 of the vision document, checked against the registers

Every bullet and every id of section 3 ("The defects, as evidence", lines 93 to 163) of
`reviews/2026-12-05T1718Z-bluetooth-defect-classes-and-test-suite-vision-for-outside-review.md`
was checked against the submission rows and issue rows of `docs/STATUS.md`, the sections of
`docs/issues.md`, the index of `contributions/README.md` with the dossiers named below, and
`BRIEF.md`, as of main commit `96a2f64a`. The vision document itself was not edited.

Verdicts: CORRECT; IMPRECISE (right defect, a detail wrong or overstated); WRONG (the id names a
different defect or the description is false); STATE (description right, but the state of the
fix is missing or wrong); UNDEFINED (none was found: every id of section 3 has a record). "Quoted"
means the record's own words; "inferred" means the record itself marks the point as reading of
source or hypothesis. Section 3 uses no X id. The two lines without ids are rows 116 to 118 (our own
fix: CO-02 v1, patch 3) and 145 to 147 (the library defect: M-3).

| line | id | verdict | correction or confirmation | record |
|---|---|---|---|---|
| 99 | CO-02 | CORRECT | Quoted title: "A new SCO connect reuses the closing link (U7)". Unstated: v1 was withdrawn on the list on 2026-12-05; v2 is a candidate, nothing sent. | `contributions/README.md` index row CO-02; `docs/STATUS.md` submission row "fix SCO connection reuse" |
| 101 | BT-9 | IMPRECISE | Right defect (Inquiry Complete between the scan-off command and its Command Complete). "For ever" is too strong: the record says discovery stays stuck "until a suspend or power-off" (one stuck cycle of 8 h 18 min was cleared by a suspend). Fixed by another author (`96d006ae6445`) and backported by us to 6.12, 6.6, 6.1 (released). | `docs/STATUS.md` issue row `BT-9`; `docs/issues.md` "BT-9" |
| 103 | BT-8 | STATE | Right: quoted "Command Status 0x00 and no parameters" for a Start Discovery pending at power-off (the status is the first byte of a pointer, so Success). Missing: fixed by `86ef0f58bdec`, in v7.3 and every stable line it was queued for. | `docs/issues.md` "BT-8" |
| 103 | BT-7 | IMPRECISE | BT-7 is "`bluetoothd` dereferences NULL twice, at two sites". The line describes site 1 only (a short reply read above its length check, the daemon side of BT-8). Site 2 (`transport_cb()` passes a NULL stream) is a different defect and is not in the line. Fixed, released in BlueZ 5.88. | `docs/issues.md` "BT-7"; `docs/STATUS.md` row `BT-7` |
| 105 | BT-21 | CORRECT | Quoted title: "MGMT reports a command timeout as 'Authentication Failed'". Unstated: the fix (CO-44) is a send candidate, nothing sent. | `docs/issues.md` "BT-21"; `docs/STATUS.md` row `BT-21` |
| 106 | BT-30 | CORRECT | Quoted: "a negative errno is passed where a status byte is expected". Hypothesis presented as fact: the record says "from source, not reproduced"; reachable only for a cancelled entry (inferred by an outside reviewer's reading), reply would carry 0x83. | `docs/issues.md` "BT-30" (no STATUS row) |
| 108 | CO-38 | STATE | Right (quoted: compared with `adv_instance_cnt` instead of `le_num_of_adv_sets`, lone instance 2 not listed). "Fixed upstream" is true as "applied unchanged to bluetooth-next, `1ba14ad45de9`, 2026-11-30"; the records do not say it is in mainline or in a release. | `docs/STATUS.md` submission row "Fix Read Advertising Features hiding instances"; `contributions/README.md` CO-38 |
| 110 | M-2 | STATE | Description and numbers confirmed. Quoted: "a 66 s timeout ends after 463 ms" (measured in the emulator; 66000 modulo 65536 would give 464, the record's 463 is the measurement). Missing: fixed by another author, `d7e77168da` (u32 and a clamp to `U16_MAX`), 2026-11-19; our CO-12 is not to be sent. The neighbouring lines carry "(Fixed upstream.)", this one does not. | `docs/STATUS.md` issue row `M-2`; `contributions/README.md` CO-12 |
| 111 | BT-29 | CORRECT | Quoted title: "a user-supplied BIS number is not range-checked before it becomes an advertising instance". Hypothesis as fact: "from source, not reproduced"; the effect is "unverified" in the record. | `docs/issues.md` "BT-29" |
| 112 | M-1 | STATE | Quoted: "the done path completes the wrong request" (also: the instance keeps advertising; a window starts a packet twice). Missing: the double start is addressed by the maintainer's `1d7a52778858`. | `docs/STATUS.md` issue row `M-1`; `docs/issues.md` register note on M-1, M-2 |
| 112 | CO-04 | STATE | Right: a second queued start reads the entry the first failed start freed. Record marks it "source analysis; no reproducer". Missing: overtaken by `1d7a52778858`, not to be sent. | `contributions/CO-04-mesh-test-14888791/README.md` "The defect"; `docs/STATUS.md` top |
| 113 | CO-05 | STATE | Quoted title: "advertising list changed without `hdev->lock`". Missing: patch 1/2 overtaken by `1d7a52778858`; only its 2/2 (CO-26) remains. | `contributions/CO-05-mesh-adv-list-lock-i12/README.md` |
| 113 | CO-14 | STATE | Right (pending sends leak at controller removal; lock order is M-5). Missing: overtaken by `1d7a52778858`. | `contributions/README.md` index CO-14 |
| 113 | M-4 | STATE | Quoted title: "mesh sends pending at controller removal are leaked, with their socket reference". Missing: "very likely fixed upstream" (`1d7a52778858`), not confirmed with our harness on the tip. | `docs/issues.md` "M-4" |
| 114 | M-5 | STATE | Quoted title: lockdep, `cmd_sync_work_lock` and `unregister_lock` taken in both orders at unregister. Seen 2 of 35 boots on the tip; the record says CO-04 removes it, and CO-04 is overtaken, so whether the tip still has it is not recorded. | `docs/issues.md` "M-5" |
| 115 | CO-26 | IMPRECISE | Right defect, wrong consequence. Record: when `hci_add_adv_instance()` fails, `err` is set but the function goes on to schedule the never-added instance and returns that result, so the caller gets `-ENOENT` instead of `-ENOMEM`: a wrong error, not "told nothing". Still on the tip; its own candidate. | `contributions/CO-05-mesh-adv-list-lock-i12/README.md` banner; `contributions/README.md` CO-26 |
| 116 | our own fix (CO-02 v1, patch 3) | CORRECT | Quoted: "v1 as sent (10-27) hangs 3 of 3 in the lock-cycle debug reproducer"; its patch 3 sleeps; the tip no longer hangs because of `f99caa0d2467`, which is not in 7.3.y, 6.18.y, 6.12.y. Found by us (12-03) before anyone applied it; withdrawn 2026-12-05. No separate id exists; it is a finding recorded under CO-02. | `docs/STATUS.md` submission row CO-02, entry 2026-12-03; `contributions/README.md` CO-02 v2 row |
| 121 | BT-18 | CORRECT | Quoted: "After a successful runtime reset-resume, btusb is never resumed and Bluetooth stays dead". | `docs/issues.md` "BT-18" |
| 121 | BT-19 | CORRECT | Quoted: "`btusb_reset()` blocks the HCI workqueue behind a failing resume". | `docs/issues.md` "BT-19" |
| 121 | BT-20 | CORRECT | Quoted: "`btusb_waker()` swallows a failed resume". | `docs/issues.md` "BT-20" |
| 123 | BT-23 | IMPRECISE | BT-23 is a race: a URB is parked "after the resume that would send it", that is after a successful resume, until the next suspend cycle. The line says leaked or parked "when the resume failed or the device was closed", which is BT-24 and BT-25. | `docs/issues.md` "BT-23" |
| 123 | BT-24 | CORRECT | Quoted: "a URB deferred during a failed resume is parked after the scuttle". | `docs/issues.md` "BT-24" |
| 123 | BT-25 | STATE | Quoted title says "appears to leak"; confirmed by kmemleak on the close and disconnect path, the other three sites from source. Missing: another author's `0aed540213bb` (2026-11-30) frees the skb and setup packet at the same four places; our 1/3 is overtaken. | `docs/issues.md` "BT-25"; `contributions/README.md` "CO-43 BT-24/25" |
| 125 | CO-21 | IMPRECISE | Title is "btusb picks USB alternate setting 0 while a SCO link is up" (one link going down switches the other to alt 0); the line's "the wrong setting stayed selected after one closed" reverses the direction. Not posted. | `contributions/CO-21-btusb-sco-alt-setting/README.md` title; `contributions/README.md` CO-21 |
| 125 | CO-20 | IMPRECISE | Quoted: "functionally harmless; diagnostics". Data after the Disconnection Complete is dropped; btusb logs it as "corrupted SCO packet" and counts it in `err_rx`. The line's "errors at hang-up" reads as real errors. | `contributions/CO-20-sco-unknown-handle-messages/README.md` state of 2026-11-01 |
| 127 | BT-3 | CORRECT | Quoted: "`13d3:3503` was absent from the btusb quirks table"; `dc16388d45ec`, committed 2026-08-07, in every live stable line. "Ran on its ROM firmware" is the established cause (validated by the trials). | `docs/issues.md` "BT-3", "BT-1" |
| 131 | BT-1 | STATE | Right: STATUS says "stops answering HCI after a transparent SCO stream starts". Missing: fixed by `dc16388d45ec` (the BT-3 commit). Inferred: what the ROM firmware does wrong "is not known". | `docs/STATUS.md` issue row `BT-1`; `docs/issues.md` "BT-1" |
| 132 | BT-16 | CORRECT | Quoted: the controller "came up already patched, failed LE commands", no Bluetooth for the whole boot (3 boots). "Wrong state" is read from the missing patch-load line; cause "not established". | `docs/issues.md` "BT-16" |
| 132 | BT-17 | IMPRECISE | Quoted: idle controller ignored its next command, was reset off the bus. "Lost at resume" is the record's hypothesis (H1, H2): the log shows it was runtime-suspended and never resumed; what made it stop answering is "not addressed"; "cause not established", observed once. | `docs/issues.md` "BT-17" |
| 135 | BT-10 | WRONG | Not a backport without a dependency, and not stable-only. Quoted title: "hangs on every released kernel" (7.3 and the stable lines): a socket self-deadlock since `9aa9d9473f15` (v6.3), fixed in mainline by Pauli Virtanen's `32d86e048d8ef` (7.4 merge window), not in any stable line. | `docs/issues.md` "BT-10" |
| 135 | BT-14 | CORRECT | Quoted: 6.12.114 took two getsockopt_iter commits "but not `5bd0dec150f56`". Also: another author's backport was queued for 6.12 (2026-10-23). | `docs/issues.md` "BT-14" |
| 135 | BT-15 | IMPRECISE | Right pattern (SCI feature `2f8784cfe8a9` without its fix `5874f8d03268`), but the stall is on plain v7.3, the mainline release, not only on the stable lines. | `docs/issues.md` "BT-15" |
| 139 | U22 | CORRECT | Quoted: `a2dp_reconfig()` writes `setup->reconfigure` after the close path freed the setup. Not fixed upstream; our fix ready (CO-23). | `docs/STATUS.md` issue row `U22` |
| 140 | U23 | CORRECT | Use after free in `clear_endpoint()` at exit with an endpoint registered. | `docs/STATUS.md` row `U23` |
| 140 | U24 | STATE | Right (use after free at exit, in `device_set_rssi_with_delta`; a freed device, not an endpoint). Missing: fixed upstream by `7e3212fa233e`, in BlueZ 5.88. | `docs/STATUS.md` row `U24` |
| 140 | U25 | IMPRECISE | Quoted: "ASan SEGV ... (NULL `sep`)" while the daemon runs, when an endpoint is removed while another client holds its transport and that client calls `Release`. A NULL dereference with a transport freed under its caller, not an exit and not simply a use after free. Not fixed. | `docs/STATUS.md` row `U25` |
| 140 | U26 | CORRECT | Use after free in `a2dp_remove_sep` (endpoint removed while its transport is held, adapter removed, client leaves the bus). | `docs/STATUS.md` row `U26` |
| 140 | U27 | CORRECT | "5.72 only" use after free in `clear_endpoint()` for an endpoint removed while its transport is held. Not covered by the 5.72 backport. | `docs/STATUS.md` row `U27` |
| 142 | U12 | STATE | Right: quoted "a `Release()` during a pending `Acquire()` becomes an AVDTP Abort". "For good" is "until the headset reconnects". Missing: fixed upstream in BlueZ 5.80, not in Ubuntu 24.04 (our backport is CO-03). | `docs/issues.md` "U12"; `docs/STATUS.md` row `U12` |
| 144 | U16 | CORRECT | Quoted: a client's `StartDiscovery` is refused (`btd_error_busy()`) while its stop is pending, then the stale stop removes it. Not fixed upstream. | `docs/issues.md` "U16" |
| 145 | M-3 (the library defect) | CORRECT | Quoted: "`mgmt_unregister()` from a notification callback leaks the entry, and unregistering the next entry is a use-after-free". Numbers: 228 + 3 + 2 = 233 leaked `mgmt_register()` allocations (mgmt-tester, mesh-tester, userchan-tester), "every tester verdict unchanged". "(Fixed upstream.)" confirmed: BlueZ 5.88. | `docs/issues.md` "M-3" |
| 148 | U29 | STATE | Right in effect: Connect fails as "br-connection-unknown"; the kernel refused the A2DP channel (`ECONNREFUSED`) and 5.72 mapped it to `-EAGAIN`. Missing: fixed upstream in BlueZ 5.78 (`a6ac17f0e393`), tested; Ubuntu backport is CO-40. The row also holds the silent GNOME half (CO-42) and a kept temporary device (CO-39). | `docs/STATUS.md` row `U29` |
| 148 | CO-41 | WRONG | CO-41 is the test emulator ignoring the reason of an IO Capability Negative Reply, so "no test reaches `AuthenticationRejected`". It is a test-infrastructure gap, not the user-visible "unknown error" (that is U29 / CO-40). | `contributions/README.md` index CO-41 |
| 149 | U13 | CORRECT | Quoted: Flags `0x00` is read as no Flags, so the device is known on LE only; each click pairs over LE, is refused, nothing shown. The line's tail ("ends connected with no audio") is U18 and U32, not U13. | `docs/issues.md` "U13" |
| 149 | U18 | IMPRECISE | A sequel of U13, but its mechanism is separate: after LE pairing, `dev_connect()` counts the connected LE services as "a connected service" and returns success with no BR/EDR profile connected. Not the flags reading. | `docs/issues.md` "U18" |
| 149 | U32 | IMPRECISE | Observed: bonded over LE, "Connected", no audio, nothing said. Why no BR/EDR profile followed is "not yet known"; the link to the flags reading is carried over from U13 (inferred, "not re-read tonight"). | `docs/issues.md` "U32" |
| 152 | BT-4 | IMPRECISE | Quoted title: "`btmon` aborts repeatedly while capturing"; cause: `print_packet()` with a negative `max_len` (upstream `fdbfe0018`, `dca0f10fd`), triggered by ordinary traffic on a raw HCI socket and the line width; a further overflow is U28. It is the monitor's decoder, and the input was well formed. Fixed upstream, Ubuntu 5.72 lacks it (CO-11). | `docs/issues.md` "BT-4"; `contributions/CO-11-small-btmon-and-flaky-test/README.md` |
| 155 | U14 | CORRECT | Quoted: forced into Handsfree while a listed application records from any microphone; fixed upstream by the 0.5 rewrite, not in 24.04's 0.4.17. | `docs/issues.md` "U14" |
| 155 | U15 | CORRECT | The "resend after the link is gone" is in the record (entry of 2026-10-31: `+VGS` and `+VGM: 0` 38 ms after close, the 1.5 s resend; dossier CO-36). U15's headline is the "mute on" announcement, which the line does not state. | `docs/issues.md` "U15"; `contributions/README.md` CO-36 |
| 155 | U17 | CORRECT | Quoted: PipeWire retries `ECONNABORTED` twice, "three attempts in 130 µs". | `docs/issues.md` "U17" |
| 155 | U19 | CORRECT | The input meter stays dead; caused by Ubuntu's own WirePlumber patch, not upstream. | `docs/issues.md` "U19" |
| 157 | U12 (as seen by the user) | CORRECT | Quoted: a browser opening the microphone made the headset keep only Handsfree until it reconnected; the line's "music profile" is A2DP. | `docs/issues.md` "U12" |
| 161 | BT-12 | STATE | Quoted: the second of two cases registered as "Set Pkt Type - 2-DH" runs the 3-DH types. Missing: fixed by our patch, `3e5b0da969c2`, released in BlueZ 5.88. | `docs/STATUS.md` row `BT-12`; `docs/issues.md` "BT-12" |
| 161 | the leak (M-3) | CORRECT | The numbers of the M-3 row above (233 allocations, verdicts unchanged). | `docs/issues.md` "M-3" |

## Counts

Rows: 54 (51 distinct ids; U12 and M-3 appear twice because two bullets name them; the id-less
fix-induced defect is one row, mapped to CO-02 v1). CORRECT 25, STATE 15, IMPRECISE 12,
WRONG 2 (BT-10, CO-41), UNDEFINED 0.

## Corrections that change a classification

Section 4 line numbers refer to the vision document.

- **BT-10** is listed in 9.1 (a backport without what it depends on, line 242). It is a
  self-deadlock under a socket lock present in every release; it belongs to TIME, 1.5 (a wait
  under a lock) or 1.6 (re-entrancy), and 9.1 keeps BT-14 and BT-15 only (BT-15 also hits the
  mainline release v7.3).
- **BT-4** is listed in 5.5, malformed files and captures read by tools (line 219). The input was
  well formed; the fault is a negative length limit in the decoder, 4.3 (edge of a range).
- **CO-41** is listed in 3.1, the wrong error reported (line 195). It is a gap in the test
  emulator, 9.4 (tests that cannot fail); the 3.1 member for the "unknown" error is U29, with CO-40
  as its backport.
- **CO-26** is listed in 3.3, failure reported to nobody (line 197). The caller gets a wrong
  error: 3.1 (and 3.6, where it already stands).
- **BT-23 and BT-24** are listed in 2.2, never freed (line 187). They are races on the deferred
  anchor (parked, not leaked): 1.4 and 6.2. Only BT-25 is a leak.
- **CO-20** is listed in 6.3, transport configuration (line 225). It is a misleading log line and
  a counter, functionally harmless; there is no matching leaf (a candidate for 3.1 or a note
  under 6.1).
- **BT-17** is listed in 7.1, firmware defects of the local controller (line 231). The record's
  best-fitting reading is a failed runtime resume on the host side (H1, H2), cause not established;
  6.1 fits it better than 7.1 until a recurrence says otherwise.
- **U25** is a NULL dereference while running (listed under 2.1 with the exit-time use after
  free, line 186); 2.3 or 2.1 with a note.
- **U18 and U32** are not listed in 4.4 (the misread flags, line 207) and should not be: U18 is a
  success returned with no BR/EDR service connected (4.1), and U32's cause is open.
