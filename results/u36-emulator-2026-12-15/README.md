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
