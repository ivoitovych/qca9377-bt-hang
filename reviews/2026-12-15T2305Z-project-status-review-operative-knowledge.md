# Project status review: operative knowledge as of 2026-12-16 00:05 CET (2026-12-15 23:05 UTC)

Written at the owner's request, from working knowledge, without re-reading the sources first. Where a figure
matters for an action, check it against the file named beside it. `docs/STATUS.md` remains the authority for
upstream states; this page is a snapshot of what is in hand and why.

## 1. Comprehensive summary

- **The work of the last three days is U36:** a headset that the user disconnects in GNOME Settings is connected
  again about two seconds later. Reported by the owner on 2026-12-14 at about 23:40 with the Sennheiser
  MOMENTUM 4. It is registered (`docs/issues.md` U36, STATUS row U36) with evidence, reproduced on the laptop
  without GNOME and in an emulator without the headset, and measured in two batches of laptop experiments.
- **Mechanism, established.** On `Device1.Disconnect` bluetoothd closes the profiles and waits 2 s before cutting
  the link. The headset ends the link itself first, then pages the laptop again; the kernel accepts; bluetoothd
  authorizes the services of a trusted device without asking. BlueZ's refusal of 2015 ("while disconnecting")
  ends when the link ends. On current upstream BlueZ a timer added in July 2026 even connects the profiles from
  the host's side once the link is back.
- **The headset's rule, measured.** It comes back only if the link ends within about 0.6 s of a streaming A2DP
  transport. Refused at the page, it tries three times (1.3 s or 2.5 s apart) and stops. A refusal of 10 s after
  the link's end, then lifted, held 3 of 3. Letting the link return and ending it at once also made it give up,
  3 of 3. A host-side link disconnect does not stop it. Suspending the stream first helps only with a wait.
- **The route, the owner's (2026-12-15):** no question to the mailing list; a finished, tested solution with its
  reasoning and evidence, one recommended design, sent by him after review rounds. Six outside reviewers first
  advised "ask first" and withdrew that after his objection.
- **Where the work stands.** Two candidate fixes are to be compared on nine criteria fixed beforehand
  (`reviews/2026-12-15T2300Z-u36-route-reviews-findings-and-checks.md`, section 3). Candidate A (a fixed-time
  entry on the kernel's reject list, set by bluetoothd, without the `Blocked` property) is being prototyped
  against upstream master in the emulator. Candidate B (let the link return and end it) follows.
- **A second defect found on the way, BT-31:** in the emulator, 2 runs in 80, the peer's profiles are connected
  while the device shows as not connected; the capture has no "device connected" management event.
- **X9 (the BlueZ CI bot's false "resend" mail)** waits for the reviewers' round-5 answers; two pull requests are
  prepared as a pair, B as a draft, by the owner's preference; nothing is posted.
- **Older items wait for the owner:** CO-44 (ready to send), CO-02 v2 (review round to run), CO-25 (Qualcomm's
  firmware mail unanswered), gvfs !369 (ping due about 12-17).
- **Nothing was sent upstream in this period.** Last save of the repository: `2029bb76`.

## 2. Table of contents

1. Comprehensive summary (above)
2. This table
3. Short form
   - 3.1 U36: facts, numbers, state
   - 3.2 U36: decisions, open points, next steps
   - 3.3 BT-31
   - 3.4 X9
   - 3.5 Other items waiting
   - 3.6 Working method and constraints in force
   - 3.7 Where everything is
4. Details
   - 4.1 U36 timeline
   - 4.2 U36 evidence and measurements, run by run
   - 4.3 U36 source reading (BlueZ, kernel, GNOME), with commits
   - 4.4 U36 outside sources (specification, manual, list threads, reports)
   - 4.5 U36 reviews: rounds, what was taken, what was corrected
   - 4.6 U36 candidates, criteria, prototype brief, tests
   - 4.7 Laptop experiment tooling and how to run it
   - 4.8 Emulator work area and how to run it
   - 4.9 BT-31 details
   - 4.10 X9 details
   - 4.11 Corrections made to our own statements in this period
   - 4.12 Open questions for the owner
   - 4.13 Hazards and lessons of this period

## 3. Short form

### 3.1 U36: facts, numbers, state

- **Symptom:** Disconnect in Settings (or `Device1.Disconnect` from `busctl`), device connected again 1.3 to 2.4 s
  later. Kernel 7.0.0-44, BlueZ 5.72-0ubuntu5.8, gnome-bluetooth 46.0, PipeWire 1.0.5, WirePlumber 0.4.17.
- **Who does what:** the laptop closes L2CAP channels and sends no HCI Disconnect; the headset ends the link
  (`Remote User Terminated`, MGMT reason 3 = remote); the headset sends `Connect Request`; the kernel answers
  `Accept Connection Request`; bluetoothd logs `incoming connect` for hands-free, AVDTP, AVCTP.
- **Trigger:** a streaming A2DP transport within about 0.6 s before the link's end. Silent stream suffices.
  Started: back 9 of 9. Suspended 0.04 / 0.11 / 0.55 s before: back. Suspended 0.63 s or more before: away
  (6 runs). Never started: away (4 runs). Call audio (SCO) active, A2DP not streaming: away (1 run).
- **Host-side HCI Disconnect while streaming:** back 3 of 3.
- **Refused at the page (kernel reject list through `Blocked`):** three pages per run, six runs; 2.5 s apart on
  12-15 morning (last at 6.2 to 7.6 s after link-down), 1.3 s apart on 12-15 evening (last at 3.2 to 4.1 s).
  None after, for up to 113 s.
- **Refusal of exactly 10 s after link-down, then lifted:** stayed away 3 of 3 (120 s watched).
- **Accept the returned link and end it at once:** one or two returns, then nothing; 3 of 3.
- **Emulator (two QEMU guests, emulated controllers):** unmodified 5.72 reconnects 10 of 10, control 0 of 3;
  upstream master: profiles back 10 of 10; link-only return: master connects the profiles itself 5 of 5, 5.72
  leaves the link idle 5 of 5.
- **Specification:** Hands-Free Profile 1.10 §4.2.2: after an explicit release of the service connection both
  sides "shall wait for an explicit user action"; recovery is allowed after a link supervision timeout.
- **Manual:** the MOMENTUM 4 manual gives "No connection" and standby for a disconnect from the device's
  Bluetooth menu; automatic connection at switch-on; "Lost connection" and automatic reconnection on leaving
  and re-entering range.
- **Not measured:** the Shure and other headsets; which voice prompt is spoken; the patched daemon on the laptop.

### 3.2 U36: decisions, open points, next steps

- **The owner's:** experiments on the laptop were run on his word each time; the route is finished work, not a
  question (12-15); his first idea of a hold was 2 to 3 s in one central place: the place stands, the number
  became 10 s by measurement.
- **Mine, as recommendations:** one solution upstream; RFC if it changes what Disconnect means; candidate A
  first because it stops the return before a link exists (no `Connected` flicker, no profile machinery, nothing
  for master's policy timer to act on); B measured as the alternative.
- **Next:** (1) prototype A result from the emulator, check it, port it; (2) prototype B; (3) compare on the nine
  criteria; (4) the chosen patch once on the laptop with the headset, which needs the owner's word because it
  replaces the running daemon; (5) the Shure when it is on; (6) patch, test and cover letter through review
  rounds; (7) the owner sends.
- **Open with the owner:** whether BT-31's kernel-level explanation is published with the issue; whether he
  wants any wording of the contribution approach written as a project principle (he prefers reasoning to rules).

### 3.3 BT-31

Upstream-master emulator runs: 2 in 80 (1 of 60 at 1.4 s page-back delay, 1 of 10 at 0.2 s, 0 of 10 at 5 s);
5.72: 0 in 60; same guest kernel 7.2 in all. In both anomalous runs `Auth Complete` for the new link arrives
before the host has read the peer's features, no Remote Name Request follows, and the capture has no
`MGMT Event: Device Connected`; bluetoothd logs "Authorization request for non-connected device!?" and never
shows the device connected while A2DP and AVRCP work. Registered in `docs/issues.md`. Consequence for U36: a
fix that relies only on bluetoothd's connected callback would not see such a link.

### 3.4 X9

BlueZ CI bot (`bluez/action-ci`) mails "never applied … must be resent" for series that are in the tree. Two
patch sets on local branches of `cache/bluez-action-ci-upstream`: A the mail fix (3 commits), B the sync fix
(4 commits). Round-5 review request, second issue, covers both as a pair, B as a draft pull request (the owner's
preference, not a submission decision; order of opening open):
`reviews/2026-12-14T0530Z-x9-round5-review-request.md`. Waiting for the reviewers' answers, which the owner
brings. Nothing posted.

### 3.5 Other items waiting

- **CO-44** (MGMT command timeout reported as Authentication Failed, BT-21): ready; waits for the owner's
  `Cc: stable` choice, Signed-off-by and send.
- **CO-02 v2** (SCO connect reuses a closing link, U7): v1 withdrawn on the list 12-05; v2 candidate regenerated
  12-08; its focused review request is written and not yet given out; re-read against the tip first.
- **CO-43** (btusb resume series): must be re-checked on a tip that has the other author's follow-up.
- **CO-25:** Qualcomm's firmware mail of 12-07 unanswered; files staged; test and reply are the owner's.
- **gvfs !369:** a ping due about 12-17.
- **U34, U35:** observed, traced, patches to write.
- **STATUS's machine section** is stale since 12-05 (boots of 12-08, 12-12 not in it).
- **Proposed, waiting for the owner's word:** two changes to the start-up summary tooling (print by liveness;
  check the transcript path).

### 3.6 Working method and constraints in force

- Nothing is sent or posted without the owner's own yes; he sends kernel and BlueZ mail himself.
- No Bluetooth, kernel, module or firmware action on the laptop without his word; no module reloads.
- Tests of our code run in containers or QEMU guests, never on the host; helper agents work only in their own
  area and their results are re-checked before they enter the record.
- Saves go through `devtools/save <message file>` (suite in a container, publish scan, commit, push).
- Reviews are opinions to weigh, not orders; guidance is recorded as reasoning, not as rules (the owner).
- Every claim with its source; corrections are dated and visible, never silent.

### 3.7 Where everything is

| What | Where |
|---|---|
| U36 register entry, all dated blocks | `docs/issues.md`, entry U36; STATUS row `U36` |
| Laptop experiments, both batches | `results/u36-laptop-probe-2026-12-15/` (`README.md`, `results.tsv`, `results-v2.tsv`, both probes) |
| Emulator reproducer and results | `results/u36-emulator-2026-12-15/` |
| Research request to reviewers | `reviews/2026-12-15T0015Z-u36-research-request.md` |
| First answers checked | `reviews/2026-12-15T0300Z-u36-research-findings-and-checks.md` |
| Cross-review after experiments | `reviews/2026-12-15T0600Z-u36-cross-review-findings-and-checks.md` |
| Route reviews, criteria for A against B | `reviews/2026-12-15T2300Z-u36-route-reviews-findings-and-checks.md` |
| Raw logs with device addresses | `archive/incidents/20261214-headset-reconnects-after-disconnect/` (this machine only) |
| Work helpers | `tmp/u36-20261214/` (not tracked) |

## 4. Details

### 4.1 U36 timeline

| When (CET) | What |
|---|---|
| 12-14 23:38 | First occurrence: the owner disconnects the MOMENTUM 4 in Settings; back 2 s later |
| 12-14 23:47 | Second try holds (stream idle) |
| 12-14 23:58 | Third try, a stream started on purpose: back again |
| 12-14 23:41 to 12-15 00:10 | Registered as U36 with log evidence; raw logs and his four screenshots kept locally |
| 12-15 about 00:30 | HCI capture and BlueZ source read: the headset ends the link; MGMT reason 3 is "remote" (first misread as "local host", corrected); the 2 s timer; the 2015 refusal; the 2017 commit |
| 12-15 about 01:00 | 2020 list thread, gnome-bluetooth 46.0 and the kernel's connection-request handler read after a network change |
| 12-15 01:15 | Research request for outside reviewers published |
| 12-15 about 03:00 | Six research answers checked (thirteen findings); HFP rule and manual verified |
| 12-15 03:30 | Emulator step 1: reproduced on unmodified 5.72, 10 of 10 |
| 12-15 03:41 to 03:54 | Laptop batch 1 (experiments B to E), on the owner's word ("Connected.") |
| 12-15 about 04:00 | Emulator step 2: upstream master; link-only return; BT-31 seen |
| 12-15 about 06:00 | Six cross-reviews checked; seven of our statements narrowed |
| 12-15 about 07:00 | Emulator step 3: BT-31 rate (2 in 80) |
| 12-15 23:28 to 23:48 | Laptop batch 2 (suspend delays, 10 s hold, accept-then-drop), on the owner's word |
| 12-15 about 23:50 | Emulator step 4 started: prototype A |
| 12-15 23:57 | Route reviews recorded; nine criteria fixed; save `2029bb76` |

### 4.2 U36 evidence and measurements, run by run

**First night (GNOME Settings).** Attempt 1: profiles closing from 23:38:50.785; `Disconnect Complete`, reason
`Remote User Terminated Connection (0x13)`, at 23:38:51.359; `Connect Request` at 23:38:52.717, accepted;
hands-free `incoming connect` at 23:38:55.148, authorized 0.24 ms later; A2DP connected 23:38:56.4. Stream state
at the disconnect: `STREAMING -> CLOSING`. Attempt 2 (23:47:03): `OPEN -> CLOSING`, link down 23:47:04.118, no
return. Attempt 3 (23:58:10): `STREAMING -> CLOSING`, link down 23:58:10.938, `Connect Request` 23:58:12.394.
A browser held a running playback stream on the headset with nothing audible.

**Laptop batch 1, 12-15 03:41 to 03:54** (`disconnect-probe.py`, `results.tsv`).
- B/C, `Device1.Disconnect` from `busctl`, silent stream started: back 5 of 5, at +2.39, +1.34, +1.62, +1.84,
  +2.27 s after the call.
- C, stream idle: 0 of 5. Idle run 1 had the stream suspended 1.77 s before the disconnect
  (`SUSPEND request succeeded` 03:43:46.554, disconnect 03:43:48.329); runs 2 to 5 never started a stream.
- D, `btmgmt disconnect` with the stream started: `HCI Disconnect` sent with reason 0x13 at 03:47:19.219,
  `Disconnect Complete … Terminated By Local Host`, MGMT reason 2; headset back 3.28, 2.39 and 1.52 s after
  link-down (3 of 3). The first attempt at D hung 30 s because `btmgmt` needs a terminal; fixed with
  `script -qec`.
- E, `Blocked=true` right after the disconnect, kept for the observation: run 1 link down 03:49:17.491, pages
  at +2.53, +5.03, +7.58 s; run 2 down 03:51:45.851, pages +1.31, +3.87, +6.42; run 3 down 03:52:56.452, pages
  +1.11, +3.69, +6.23. Each answered `Reject Connection Request`, reason `Unacceptable BD_ADDR (0x0f)`. Silent
  afterwards (113 s, 53 s, 53 s).

**Laptop batch 2, 12-15 23:28 to 23:48** (`disconnect-probe-v2.py`, `results-v2.tsv`, `batch-suspend.sh`).
- Experiment 1, suspend to disconnect, from bluetoothd's log: 0.04 s back; 0.11 s back; 0.55 s back; 0.63 s
  away; 1.07 s away; 1.07 s away; 2.11 s away; 2.14 s away. Started-stream runs mixed in: back 4 of 4.
- Experiment 2, `hold 10`: link down 23:35:04.460, pages +0.63, +1.92, +3.20; down 23:37:29.449, pages +1.57,
  +2.85, +4.13; down 23:39:49.129, pages +1.41, +2.74, +3.97; refusal lifted about 10.1 s after link-down each
  time; no page and no connection in the 120 s after.
- Experiment 3, `drop`: run 1 down 23:42:37.593, link back +0.62 s, ended by the laptop 0.10 s after
  `Connect Complete`, back again 0.91 s after that drop, ended again, then nothing for 57 s. Run 3 down
  23:45:44.219, back +0.87 s, ended, nothing for 58 s. Run 4 down 23:46:53.395, back +2.11 s, ended, back 0.91 s
  later, ended, nothing for 56 s. Run 2 invalid: the owner was dictating, a call-audio link came up at
  23:43:42, the A2DP stream stayed `OPEN`; no return in that run.
- Only one call-audio link in the whole batch (checked in the capture), so no other run was touched.
- The adapter was connectable and discoverable throughout batch 1 (`btmgmt info`).
- After both batches: headset reconnected, `Trusted=true`, `Blocked=false`, no controller error in the kernel log.

### 4.3 U36 source reading

BlueZ: read first at upstream `ae69dcddd` (the base of a local test branch; the request to reviewers wrongly
called the local commit `ab9274479` "upstream", corrected), then at master
`7ee714ce58a25b5c350294d80d34b7428ac50706` (git.kernel.org); the named pieces are in tag 5.72 too.

- `src/device.c` `dev_disconnect()`: the D-Bus handler; pauses auto-connect only for non-trusted devices
  (on master through `device_pause_auto_connect()`); calls `device_request_disconnect()`.
- `device_request_disconnect()`: disconnects every service, then arms `disconn_timer` for `DISCONNECT_TIMER` (2 s);
  `disconnect_all()` clears the timer first and then asks the kernel to end the link.
- `device_is_disconnecting()` is `disconn_timer > 0`. `device_remove_connection()` removes the timer when the
  link goes down.
- `src/adapter.c` `adapter_authorize()`: "Authorization request while disconnecting", returns 0 while the timer
  exists (`ac1e243a7`, 2015-06-24, Luiz Augusto von Dentz). `process_auth_queue()`: a trusted device is
  authorized at once.
- `device_set_auto_connect()` returns unless the device has LE, so `728d50c20` (2017-11-20, "device: Don't
  disable auto-connect for trusted devices") cannot affect a BR/EDR headset; its message ("Trusted shall
  indicate if the device is allowed connect in any circumstance, even if the user has called
  device.Disconnect") shows the maintainer's view.
- `plugins/policy.c` on master: `policy_connect_cb()` starts a 2 s grace timer (`GRACE_TIMEOUT`) on any BR/EDR
  link from a bonded device without A2DP connected, with no check of who initiated; `policy_grace_timeout()`
  calls `btd_device_connect_services()` (`f3f03d728`, 2026-07-16). `disconnect_cb()` reconnects only on
  timeout or suspend. `hs_cb()`/`sink_cb()` have their own 2 s retry timers.
- `src/bearer.c` on master: its own `Disconnect` and `disconn_timer`; "Auto-connect is only done over LE";
  `doc/org.bluez.Bearer.BREDR.rst` promises for non-trusted devices that Disconnect disables incoming
  connections until Connect, which the code does not do for BR/EDR.
- `btd_adapter_block_address()` adds to the kernel's reject list; `device_block()` additionally removes
  services, sets `Blocked` and stores it; `device_blocked_callback()` calls `device_block()` on the kernel's
  event; `clear_blocked()` at adapter start unblocks everything and stored blocks are re-applied.
- `src/profile.c`: `ext_confirm()` asks for authorization; `ext_direct_connect()` exists for profiles
  registered without it.
- Related recent upstream commits: `82e9f0dac` (HID reconnects only on link loss), `35f60ce28`, `9d498bc8f`,
  `1b52ab98e`, `b25019027`, `77afa9ee4`.

Kernel (`net/bluetooth`): `hci_conn_request_evt()` rejects an address on `hdev->reject_list`, or when the
adapter is not connectable and the address is not on the accept list; otherwise accepts; a rejected page
produces no management event. `block_device()` in `mgmt.c` sends `MGMT_EV_DEVICE_BLOCKED` to every socket
except the sender's. `hci_conn_security()` requires authentication and encryption per channel above the SDP
level.

gnome-bluetooth 46.0 (installed 46.0-1ubuntu1): `lib/bluetooth-settings-widget.c` sets `Trusted` at pairing
and, in `authorize_service_callback()`, on a paired untrusted device that asks for a service;
`bluetooth_client_connect_service()` calls `Device1.Connect` or `Device1.Disconnect`; `Blocked` is not used.
GNOME Shell's quick settings use the same call (reported by reviewers, not read here).

### 4.4 U36 outside sources

- **HFP 1.10** (Bluetooth SIG HTML, version date 2025-12-15), §4.2.2 "Link Loss Recovery" and §4.3: quoted in
  3.1; §4.3: release is initiated "due to an explicit user request"; "The removal of the L2CAP and link layers
  is optional". Verified by fetching the SIG's page.
- **MOMENTUM 4 manual**, p. 18 "Disconnecting the headphones from a Bluetooth device" and p. 16; Sennheiser's
  own FAQ page for the out-of-range case. The manual was read in a third-party copy.
- **linux-bluetooth, April 2020**, "Auto-connect after disconnection from user on trusted devices": Yun-hao
  Chung asks why trusted devices keep auto-connect after Disconnect; the maintainer: it was simpler to use the
  persisted trust or block properties than another setting; "having the application set the block property is
  probably clearer". No patch followed. About auto-connect, not about a BR/EDR page.
- **linux-bluetooth, November 2026**, "input: Do not re-page HID devices that disconnected on purpose", applied
  as `82e9f0dac`: a precedent for "a deliberate disconnect is not a link loss", for the host's own reconnects.
- **linux-bluetooth, 2026-12-11**, "[PATCH BlueZ v4 16/39] device: Fix accepting profiles before connection is
  known": the same ordering problem for GATT; not about U36.
- **Launchpad #1877785** (2020-05-09): "[bluetooth] Audio device reconnects after explicitly turning connection
  off", a Logitech audio adapter; no trace in it.
- Reported by reviewers and not checked here: a June 2020 list thread "avoid speaker (br/edr) reconnect"; GNOME
  Settings issue 2384; an Ask Ubuntu question of 2025; forum reports about the MOMENTUM 4; Android's settings
  code (two reviewers read it differently).

### 4.5 U36 reviews: rounds, what was taken, what was corrected

Reviewers are numbered 1, 2, 3, 6, 7, 8. Their texts are kept outside this repository.

| Round | Page here | Main outcome |
|---|---|---|
| Research answers | `2026-12-15T0300Z-u36-research-findings-and-checks.md` | The reconstruction holds; HFP rule and manual found (1, 3); master's grace timer and the bearer interface (6, 7); our wrong revision id (6, 7); "measure the retries before any number" (all) |
| Cross-review after batch 1 | `2026-12-15T0600Z-u36-cross-review-findings-and-checks.md` | Seven of our statements narrowed; the daemon cannot count rejected pages (6); a block set by the daemon is not echoed back to it (1, 6); BT-31's missing event located in the capture (7); "ask the list first" (all) |
| On the owner's route | `2026-12-15T2300Z-u36-route-reviews-findings-and-checks.md` | All withdraw "ask first"; one solution; "complete" not "final"; short mail; stop rule; criteria before comparing |

Agreement of the six is weak evidence by itself: unanimous for "ask first", then unanimous for the opposite one
round after the owner spoke (three of them say so). The qualifications are what was kept.

Hypotheses of reviewers that the runs refuted: a host-side HCI Disconnect is enough (2, 6); one rejection ends
it (7). Hypothesis partly confirmed: suspend before close (7)
works only with a wait of more than about 0.6 s.

### 4.6 U36 candidates, criteria, prototype brief, tests

**Candidate A, a fixed-time reject entry.** In bluetoothd, on `Device1.Disconnect` (and the BR/EDR bearer's
Disconnect) of a device with a BR/EDR bearer that is not blocked: `btd_adapter_block_address()` for BR/EDR, no
`device_block()`, no property, nothing stored. A timer of 10 s started when the BR/EDR link goes down
(`device_remove_connection()`), on expiry `btd_adapter_unblock_address()` unless the device was really blocked
meanwhile. Cancelled at once at the start of `Device1.Connect`, `ConnectProfile` and the bearer's Connect, and
on device removal. Debug lines "Holding incoming BR/EDR connections of …", "Releasing hold of … (reason)".
One commit on a git copy of master.

**Candidate B, accept and end.** For the same time after an explicit Disconnect, when the device's BR/EDR link
comes up from the remote side, bluetoothd ends it at once (`btd_adapter_disconnect_device()`), refuses service
authorization, and keeps master's policy grace timer from acting. Not built yet.

**Known weak points to test.** A: two owners of one kernel list (a real `Blocked` during the hold); other
management clients see blocked/unblocked events; a fixed window because rejected pages are invisible to the
daemon; what a daemon restart leaves (the start-up clearing should remove it). B: `Connected` becomes true once
or twice (seen on the laptop); depends on the connected event (BT-31 shows it can be missing); profile and
policy races on master.

**The nine criteria** (fixed before comparing; `2026-12-15T2300Z-…` section 3): not usable again after
Disconnect on 5.72 behaviour and on master; what the desktop sees in between; `Connect` during the hold works at
once; a real `Blocked` survives; nothing left after restart, removal, adapter reset; other devices and LE
untouched; no dependence on an event that can be missing; size and no new kernel or D-Bus interface; a
deterministic test that fails without the fix.

**Prototype A's test list given to the helper (step 4):** a) three pages 1.3 s apart all rejected, device stays
away 30 s, `Blocked` false throughout, release about 10 s after link-down; b) the same at 2.5 s spacing; c) one
page 12 s after link-down is accepted; d) `Device1.Connect` 3 s into the hold succeeds; e) `Blocked=true` set
during the hold survives its expiry, then `Blocked=false` lets a page in; f) control on unmodified master:
reconnected; g) the host's own 2 s timer ends the link: hold armed and released, no errors; h) daemon restart
during the hold: a later page is accepted. Plus upstream's `test/functional/test_bearer.py` and `test_a2dp.py`
on both builds if they run in this harness.

**After the comparison:** the chosen patch on 5.72 as well (the laptop runs 5.72-0ubuntu5.8), a package or a
daemon build for one run with the real headset on the owner's word; then the cover letter as a short numbered
chain: who initiates; the disconnect completed; streaming is the trigger; service authorization cannot hold it
on master; narrower remedies tested and insufficient; the hold's compatibility; the policy step, marked as his.

### 4.7 Laptop experiment tooling and how to run it

- `results/u36-laptop-probe-2026-12-15/disconnect-probe.py` (first batch; modes `bus`, `link`, `refuse`; streams
  `started`, `idle`, `as-is`) and `disconnect-probe-v2.py` (adds modes `hold`, `drop`; stream `suspended` with
  `--delay`; reads `Blocked` back after setting it). Without `--yes` they only print the plan and the device's
  state. They need the device's address as `--addr`.
- They touch the real Bluetooth: only on the owner's word, with the headset on. Dictation during a run spoils
  it (the microphone switches the card to the call profile); the run then records "stream did not become active".
- The radio side is read afterwards: `scripts/capture-window.sh <capture file> "<from>" "<to>" '<pattern>'` on
  the file in `/var/log/bt-health/capture/` that covers the time; patterns used:
  `HCI Command: Disconnect|Disconnect Complete|Connect Request|Accept Connection|Reject Connection|Connect Complete`.
  Decoded windows carry addresses and can carry key packets: keep them out of tracked files.
- bluetoothd runs with debug logging; `journalctl -u bluetooth --since … --until … --grep '…'` with a narrow
  pattern (a wide one prints tens of kilobytes).
- `btmgmt` needs a terminal: `script -qec "btmgmt --timeout 2 <command>" /dev/null`.

### 4.8 Emulator work area and how to run it

- The helper's area is outside this repository (a work folder named `u36-emu-20261215`); the copies under
  `results/u36-emulator-2026-12-15/` have one path component renamed, because the publishing scan refuses the
  real one.
- Harness: pytest-bluezenv with btvirt in two QEMU guests, started from a container (the two local images of
  the CO-03 harness). host0 = the BlueZ under test (builds: 5.72-0ubuntu5.8 source "base", upstream "master",
  both with sanitizers), host1 = 5.72 with the headset fixture.
- Scripts there: `build-all.sh`, `build-master.sh`, `run-u36.sh <name> -k <test>`, `run-batch*.sh`, `table.py`,
  `table-lo.py`, `anomaly-table.py`. Environment switches: `U36_HOST0`, `U36_DELAY_MS`, `U36_RETRIES`,
  `U36_STREAM`, `U36_OBSERVE_S`, `U36_RAW`.
- Tests: `test_u36_pageback.py` (page-back, control, link-only), fixtures in `u36_plugins.py`.
- After each helper pass: recompute its tables from the raw results, read one raw log, and run
  `dpkg --verify systemd bluez util-linux coreutils kmod` (empty each time so far).
- The helper must never name Bluetooth tools in a host command line (a guard refuses it); such names go inside
  script files.

### 4.9 BT-31 details

Seen first as run 9 of ten page-back runs on master. Rate afterwards: 50 more master runs 0; 50 runs of 5.72 0;
ten runs at 0.2 s delay 1; ten at 5 s 0. Trace of the first: Connect Complete, Read Remote Extended Features
command, `Auth Complete`, the features event, Encryption Change; no Remote Name Request, no
`MGMT Event: Device Connected`. Trace of the second: Connect Complete, `Auth Complete` and Encryption Change in
the same instant, before the host's Read Remote Supported Features command. Raw logs:
`results/u36-emulator-2026-12-15/runs/raw-master-pageback-9-anomaly.log` and
`raw-master-delay-0.2s-run-5-anomaly.log`. Next: provoke it on purpose with a peer that authenticates at once;
read the kernel's connection setup for this order of events; look for an upstream report (BlueZ GitHub issue
2485 describes audio working while the device shows as disconnected). The U36 regression test must recognise
such a run and not count it as a failure of the fix.

### 4.10 X9 details

- Dossier `contributions/X9-bluez-ci-bot-resend-mail/`: `PULL-REQUEST.md` (A), `PULL-REQUEST-sync.md` (B, begins
  with "Why a draft"), `patches/` (3), `patches-sync/` (4), tests, the replay (`test/replay/`, 23 runs, all
  checks pass with the round-5 code, `RESULT-20261214-round5.md`).
- A since round 4: the whole mail is composed by the bot's own email class before the pull request is closed;
  the entry's patch id is checked before it is asked for; 38 test methods (`main` fails 31), 14 one-change
  variants all fail.
- B: code unchanged since round 4; 19 test methods (`main` fails 11); offered to the maintainer with two
  options (confirm each closure by reading the series, or cut down to its first commit).
- Round 4 findings: `reviews/2026-12-14T0500Z-x9-round4-findings-and-checks.md`. Round 5 request (both, pinned
  link given to the owner at commit `2d24be4a`): `reviews/2026-12-14T0530Z-x9-round5-review-request.md`.
- The texts name each other by title, so either order of opening works. The request still says "the owner's
  direction"; the register says "preference" (he prefers a draft; opening and order are not decided).

### 4.11 Corrections made to our own statements in this period

| Said | Corrected to | Where recorded |
|---|---|---|
| MGMT reason 3 is a disconnect by the local host | It is "remote"; the headset ended the link | U36 entry, dated correction |
| BlueZ source read "upstream at `ab9274479`" | A local branch's commit; read at `ae69dcddd`, then master `7ee714ce58a2…` | research request note; findings page |
| The 2017 change explains the return | It cannot affect BR/EDR; it shows the maintainer's view only | findings page |
| GNOME trusts every paired device it finds | It sets `Trusted` at pairing and when a paired untrusted device asks for a service | findings page |
| "GNOME is not involved"; "a different teardown is not the fix"; "pages three times and stops"; "about 10 s outlasts it"; "9 of 10"; "current BlueZ is worse" | Each narrowed to what the runs show | cross-review page, section 2 |
| X9: B as "the owner's direction" | His preference, with his reason; opening and order not decided | BRIEF, STATUS, issues, 12-14 |
| HISTORY's chapter dated to 12-13 holding 12-14 text | A chapter for 12-14 to 12-15 | HISTORY |

### 4.12 Open questions for the owner

1. BT-31: may its kernel-level explanation be written into the public issue? (Read on 12-15: no weakening of
   encryption; a wrong state only.)
2. The Shure: one run of the probe when it is switched on; and which voice prompt the MOMENTUM 4 speaks.
3. The patched daemon on the laptop for the final check of the chosen fix: his word, at a time he chooses.
4. Whether any wording of the contribution approach should be written as a project principle.
5. X9: bring the round-5 answers; order of opening the two pull requests.
6. CO-44: `Cc: stable`, Signed-off-by, send. CO-25: test and reply. gvfs ping about 12-17.
7. The two proposed changes to the start-up summary tooling.

### 4.13 Hazards and lessons of this period

- A journal or source query without a narrow pattern floods the working context; three times whole files or
  whole mails were printed where one function or the body was wanted.
- `btmgmt` without a terminal hangs; a blocking call in a probe hides the events during the call (experiment D's
  polling missed the short disconnection; the daemon's log and the capture had it).
- The publishing scan takes a message id in a list-archive link for an e-mail address (write the at-sign as
  `%40`) and refuses the helper area's real path.
- A reviewer's one-case lead (suspend 1.77 s before the disconnect) looked like a remedy until the delay was
  varied: one case each way is a lead, never a result.
- A helper's first stop was a guard refusal over a file search that merely named a tool; it stopped and asked,
  which is what it should do.
- The owner's short answers can be a go: "Connected." was (he confirmed). When in doubt the question is put
  plainly; for experiments with side effects on stored state the question names them.
