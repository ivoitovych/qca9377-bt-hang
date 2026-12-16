# U36 in the emulator: a peer that drops the link and pages back (2026-12-15)

The defect of `docs/issues.md` U36, reproduced without real hardware: two QEMU guests with emulated controllers
(pytest-bluezenv, btvirt), host0 running the BlueZ under test, host1 a fixture that behaves as the headset did.

**Result on unmodified Ubuntu 24.04 BlueZ 5.72-0ubuntu5.8 (an ASan build of the package's source tree):**

| | runs | the device is connected again 15 s after `Device1.Disconnect` |
|---|---|---|
| the peer ends the link itself and pages back 1.4 s later | 10 | **10 of 10** |
| control: the peer ends the link and stays away | 3 | 0 of 3 |

In every run host0 saw the link go down with reason 3 (remote) about 30 ms after the call, an HCI `Connect
Request` about 1.41 s after that, answered with `Accept Connection Request`, and the A2DP profile connected
again 10 ms later, with no agent asked. `Authorization request while disconnecting` was logged 0 times: the 2015
refusal was already over. The per-run figures are in `runs/pageback-results.jsonl` and
`runs/control-results.jsonl`; `runs/raw-pageback-3.log` is one whole run (bluetoothd's debug lines, the D-Bus
property changes and the HCI trace of host0, on one clock).

## Step 2: current upstream BlueZ (master `7ee714ce5`), and a peer that brings back only the link

host0 = an ASan build of upstream master (`7ee714ce58a25b5c350294d80d34b7428ac50706`, the tip of `master` at
`git.kernel.org/pub/scm/bluetooth/bluez.git` when fetched on 2026-12-15), host1 = 5.72 as before.

| Test | host0 | runs | result |
|---|---|---|---|
| the peer pages back and reconnects its profiles | master | 10 | **the profiles came back 10 of 10**; `Device1.Connected` came back 9 of 10 (the tenth is the anomaly below) |
| control, the peer stays away | master | 3 | 0 of 3 |
| **link only:** the peer brings back the link (a raw L2CAP connection to SDP) and asks for no profile | 5.72 | 5 | the link is up and stays up; no profile is connected by anyone |
| link only | master | 5 | **bluetoothd connects the profiles itself, 5 of 5**: "Starting 2 second grace period" when the link is back, "Grace period expired" 1.85 to 2.6 s later, then A2DP and AVRCP connected from host0's side, with no incoming connection at all |

So on current upstream it is enough for a bonded device to bring the link back: `plugins/policy.c`'s timer
(`f3f03d728`, 2026-07-16) completes the reconnection from the host's side. A refusal of incoming services alone
cannot hold a disconnected device off there. (The timer repairs a real problem, devices that bring back the
link and not their profiles; the point is the interaction, not a fault in that change.) (`runs/master-linkonly-results.jsonl`,
`runs/base-linkonly-results.jsonl`, `runs/raw-master-linkonly-0.log`.)

**An anomaly on master, seen once in ten, not investigated.** In run 9 the peer's profiles came up on host0 (A2DP
connected at +1447.5 ms) while host0 logged no `connected_callback()` for the new link; "Authorization request for
non-connected device!?" was logged, and `Device1.Connected` stayed false for the 15 s watched, with A2DP
connected. Not seen in any 5.72 run. (`runs/raw-master-pageback-9-anomaly.log`.)

## Step 3: how often the anomaly (BT-31) happens, and what its runs have in common

The page-back test unchanged, with per-run fields read from host0's HCI trace (`scripts/anomaly-table.py`).

| host0 | page-back delay | runs | anomalies (a profile connected, `Device1.Connected` false) |
|---|---|---|---|
| master | 1.4 s | 60 (10 of step 2, 50 new) | 1 |
| master | 0.2 s | 10 | 1 |
| master | 5 s | 10 | 0 |
| 5.72 | 1.4 s | 60 (10 of step 1, 50 new) | 0 |

Two anomalies in 80 master runs, none in 60 runs of 5.72: too few to say that the builds differ (the guest kernel
is the same for both), or that the delay matters.

**What the two anomalous runs share, in host0's HCI trace:** `Auth Complete` for the new link arrives before the
host has the peer's features (in one run between the Read Remote Extended Features command and its event, in the
other in the same millisecond as Connect Complete, before any features request); no Remote Name Request follows,
and no `MGMT Event: Device Connected` appears in the capture at all. bluetoothd then logs "Authorization request
for non-connected device!?" and never shows the device as connected, while its profiles work. In the 119 normal
runs with the new fields the event is present. (`runs/raw-master-pageback-9-anomaly.log`,
`runs/raw-master-delay-0.2s-run-5-anomaly.log`.)

## Step 4: prototype A, a fixed-time entry on the kernel's reject list (2026-12-16)

One commit on upstream master `7ee714ce5`: `prototype-a/0001-device-hold-off-incoming-BR-EDR-connections-after-Di.patch`
(`src/device.c` +92, `src/bearer.c` +3, `src/device.h` +2). On `Device1.Disconnect` (and the BR/EDR bearer's
Disconnect) bluetoothd calls `btd_adapter_block_address()` for the device's BR/EDR address, without
`device_block()` and without the `Blocked` property; a 10 s timer starts when the BR/EDR link goes down and
unblocks; `Device1.Connect`, `ConnectProfile` and the bearer's Connect release the hold first; a real
`Blocked=true` takes the entry over; device removal releases it. A prototype for measuring, not a patch for
sending: its commit message, its naming and its tests are not in upstream form.

host0 = master + the patch, host1 = 5.72 with a fixture that ends the link and then pages. Five runs each
(`runs/prototype-a-test-*-results.jsonl`, `scripts/hold-table.py`):

| | Test | Result |
|---|---|---|
| a | three pages, 1.3 s apart | 5 of 5: every page rejected, no `Accept`, `Connected` false and `Blocked` false for the 30 s watched; hold released by its timer 10.1 to 10.6 s after the call |
| b | three pages, 2.5 s apart | 5 of 5: the same |
| c | one page 12 s after the link's end | 5 of 5 accepted: after the hold, today's behaviour |
| d | `Device1.Connect` 3 s into the hold | 5 of 5: hold released with reason "connect", the connection made within a few milliseconds |
| e | `Blocked=true` set during the hold | 5 of 5: the block survives the time the hold would have ended (pages at 14 s and later rejected, `Blocked` true); after `Blocked=false` a page is accepted |
| f | control, unmodified master, as a | 5 of 5 connected again at the first page |
| g | the peer does not end the link; host0's own 2 s timer does | 5 of 5: hold armed, released 10.0 s after the link's end, no new error lines |
| h | daemon restarted during the hold | 5 of 5: a later page is accepted. The old daemon released the hold as it exited, so the start-up clearing was not tested alone; a hard kill was not tested |

In a and b more pages were rejected than the fixture made (host1's own daemon retried); all were rejected.
The release time scatters by about 0.7 s because the daemon's timer counts whole seconds.

**Upstream's own functional tests** `test/functional/test_bearer.py` and `test_a2dp.py` (17 tests): 13 pass and
the same 4 fail on unmodified master and with the patch (two LE connection-parameter tests time out; two
HID-over-GATT tests fail to pair). So the patch changes none of their verdicts; why the four fail in this
harness was not looked at.

**Found while building it, and still open:**
- A second Block Device for an address already on the list fails in the kernel (read, not tested), so the patch
  lets a real block take over the hold's entry.
- Master's policy timer connects profiles through `btd_device_connect_services()`, not through
  `Device1.Connect`; whether an outgoing connection to an address on the reject list is refused by the kernel was
  not checked. With the page rejected there is no returned link for that timer to act on, which is the point of
  this design.
- Other management clients would see the kernel's blocked and unblocked events for the hold.
- Checked after the run: tables recomputed from the raw results for test a; test e's raw log read
  (`runs/raw-prototype-a-test-e-1.log`); the host's system packages unchanged.

**What differs from the real case.**
- The fixture ends the link with its own management command when its audio transport disappears, about 10 ms
  after the call; the real headset took a quarter to half a second, and what triggers it is not known.
- The fixture connects back through its own bluetoothd (`Device1.Connect`); the profiles are A2DP and AVRCP. There
  is no hands-free profile in this harness, so the external-profile path (`src/profile.c`) is not exercised.
- Emulated controllers; guest kernel 7.2; no stream was playing (the fixture has a switch for it, not yet used).
- The delay (1.4 s) and the number of retries are parameters; only the default was run.

**Files.** `tests/u36/u36_plugins.py` (the headset fixture, the recorder), `tests/u36/test_u36_pageback.py` (the
test and its control), `tests/u36/co03_plugins.py` and `conftest.py` (from the CO-03 harness), `scripts/`
(`build-all.sh`, `run-u36.sh <name> -k pages_back`, `run-batch.sh <tag>`, `table.py <results.jsonl>`).
The scripts name their work area (`/root/exp/work-area/u36-emu-20261215`; one path component is renamed in these copies) and the two local container images of
the CO-03 harness (`contributions/CO-03-bluez-u12-backport/backport/docker/`); they are kept here as the record
of how the runs were made, and run from that area.

**Checked after the runs:** the table recomputed from the raw results; one raw log read for the HCI sequence;
`dpkg --verify` of the host's system packages empty. Nothing ran on the host's own Bluetooth.
