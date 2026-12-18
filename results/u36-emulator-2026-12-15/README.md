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
| h | daemon restarted during the hold | 5 of 5: a page 8 s after the link's end is accepted. **Corrected 2026-12-16, see below the table:** the connection was then lost again in 5 of 5, and the kernel's entry was cleared by the new daemon's start-up, not by the old daemon's exit |

**Correction to row h, 2026-12-16** (found on re-reading the raw results the same night; the row first said
"a later page is accepted. The old daemon released the hold as it exited, so the start-up clearing was not tested
alone"):
- The accepted connection did not last. In 5 of 5 runs it was lost again about 2 to 4 s later and the run ends not
  connected; in 3 of 5 a second connection was accepted and lost the same way. The report of the run said so and
  this page left it out. The likely cause is the test's own media endpoint, which is not registered again after
  the restart; that is a reading, not checked. It also happens after a hard kill (step 5, A1).
- The old daemon logs the release and calls its unblock function while shutting down, but the monitor shows no
  Unblock Device command for the device's address (`runs/raw-prototype-a-test-h-0.log`). The only one is the new
  daemon's start-up command for the any-address, 1.2 s later. So the start-up clearing is what removed the entry.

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

## Step 5: three more checks on prototype A; prototype B; the comparison (2026-12-16)

### Prototype A, three checks (3 runs each)

| | Check | Result |
|---|---|---|
| A1 | bluetoothd killed with SIGKILL during a hold, started again; a page 8 s after the link's end | 3 of 3: no release line (the exit path did not run); the new daemon sends Unblock Device for the any-address at start (about 4.1 s); the page is accepted. As in test h the connection is then lost again (the test's endpoint is gone; a reading) |
| A2 | an outgoing connection to a held address. A test-only variant whose `Connect` does not release the hold | 3 of 3: `Create Connection` is followed by `Connect Complete`, status Success, 1 ms later; the link is up while the address is on the reject list. **Only the link:** the whole `Connect` did not succeed in any of the three runs (`org.bluez.Error.Failed` after about 4.2 s, when the peer ended the idle link; AVDTP's connect then reports "Connection reset by peer"). **Corrected 2026-12-16, see below the table:** this row first concluded that outgoing connections are not hindered; the opposite holds |
| A3 | what another management socket sees | 3 of 3: `MGMT Event: Device Blocked` when the hold is armed and `Device Unblocked` when it ends, on a second socket. Other management clients see the hold as a block and an unblock of the device |

**Correction to row A2, 2026-12-16** (after an outside remark that the row mixed up a link that comes up with a
`Connect` that completes). The row first said: "So the kernel's list refuses incoming pages only; the daemon's
own connections are not hindered by a hold." That was wrong.
- What the runs show: `Create Connection` and `Connect Complete` (Success), `Connected` true; then no profile
  connects; the policy timer's own attempt fails ("Device or resource busy"); about 4.2 s later the peer ends the
  link, AVDTP's pending connect fails and `Connect()` returns `org.bluez.Error.Failed`. The same happens on
  the second attempt in the same run (`runs/raw-prototype-a-check-A2-0.log`).
- Why, by reading the kernel (`net/bluetooth/l2cap_core.c`, `l2cap_connect_cfm()`): when a link comes up to an
  address on the reject list ("If device is blocked, do not create channels for it") the function returns
  before the step that lets waiting channels proceed. So the link exists and no channel is ever set up on it,
  whichever side made the link. The reading fits the runs; a run that isolates it (a plain client socket to a
  held address, with a control) is still to make.
- What it means for prototype A: `Device1.Connect`, `ConnectProfile` and the bearer's `Connect` release the hold
  first and work (test d). Any other outgoing connection to the device during the hold gets a link without
  channels and fails: the daemon's own paths that do not pass those three calls, and another program's own
  socket. That is a cost of A that this page first had the wrong way round.

Between a kill and the next start the entry stays in the kernel; in that time there is no daemon to use a link.
An adapter power cycle during a hold was not tested.

In the two ported raw logs that contain a daemon start (`runs/raw-prototype-a-check-A1-1.log`,
`runs/raw-prototype-a-test-h-0.log`) three of BlueZ's experimental-feature UUIDs are replaced by the words
"[experimental-feature UUID]": this repository's publish check refuses UUIDs. Nothing else in them is changed
beyond the colour codes and the work-area path, as in the earlier steps.

### Prototype B: let the link return and end it

One commit on the same upstream master: `prototype-b/0001-device-end-returned-BR-EDR-links-of-a-held-device-af.patch`
(`src/device.c` +88, `src/adapter.c` +5, `plugins/policy.c` 2 lines, `src/bearer.c` +3, `src/device.h` +3). The same
arming and release as A, without any kernel list: a flag on the device; `device_add_connection()` ends a BR/EDR
link not started by us while the flag is set; `adapter_authorize()` refuses while it is set; the policy plugin's
grace timer does not start or act while it is set. Also a prototype for measuring.

host0 = master + the patch, host1 = 5.72 with the same fixtures. Five runs each, j thirty:

| | Test | Result |
|---|---|---|
| a | three pages, 1.3 s apart | 5 of 5: every link accepted and ended (4 of 4 per run); no profile connected; ends not connected |
| b | three pages, 2.5 s apart | 4 runs 5 of 5 ended; **one run 4 of 5** (one link came up without the management event and was not ended); no profile connected |
| c | one page 12 s after the link's end | accepted and kept, 5 of 5 (one of them showed BT-31: profiles up, shown as not connected) |
| d | `Device1.Connect` 3 s into the hold | 5 of 5: released, connected, stays |
| e | `Blocked=true` during the hold | 5 of 5: `Blocked` behaves as today; the hold ends on its own timer |
| g | host0's own 2 s timer ends the link | 5 of 5: hold released 10 s after the link's end |
| i | the peer brings back only the link | 5 of 5: every link ended; the policy timer does not start; no profile connected |
| j | plain page-back, 30 runs | 0 of 30 end connected; 174 of 175 accepted links ended. **Run 14 is BT-31:** no `MGMT Event: Device Connected`, so nothing ended the link; it stayed up for 9.8 s until the peer left; six service requests were refused ("Authorization request while held"), which was the only protection; the hold ran out at 10.0 s with the link still up |

What the runs show beyond the table:
- The peer keeps coming back: about six returns in 10 s in every run of j, each accepted and ended. Each link's
  end restarts the hold, so it ran 17 to 20 s in a and b, not 10 s.
- `Connected` becomes true for 0.5 to 5 ms on some returns (in a, b and i: 11 times in 15 runs, as far as D-Bus showed it).
- Upstream's `test_bearer.py` and `test_a2dp.py`: the same 13 pass and 4 fail as on unmodified master and with A.

### The two candidates on the nine criteria

The criteria are those of `reviews/2026-12-15T2300Z-u36-route-reviews-findings-and-checks.md` section 3, fixed
before either prototype was built.

| | Criterion | A: reject list for a fixed time | B: accept and end |
|---|---|---|---|
| 1 | Not usable again after Disconnect, 5.72 behaviour and master | yes: every page rejected, no link (tests a, b) | yes for profiles in all 45 runs of a, b, i, j; a link exists each time, and in the BT-31 run for 9.8 s |
| 2 | Does `Connected` become true in between | never | yes, for milliseconds, on some returns; on the laptop the same method showed it once or twice per disconnect |
| 3 | `Connect` during the hold works at once | yes, 5 of 5 | yes, 5 of 5 |
| 4 | A real `Blocked` survives | yes, 5 of 5, with code that hands the kernel entry over to the real block | yes, 5 of 5, nothing to hand over |
| 5 | Nothing left behind | restart and hard kill: cleared at the daemon's start (h, A1); removal releases (by reading); adapter power cycle not tested; while no daemon runs the entry stays | nothing is put anywhere |
| 6 | Other devices and LE untouched | only this device's BR/EDR address; but other management clients see Blocked/Unblocked events (A3); **and for the hold's time every outgoing connection to the device that does not first release the hold gets a link without channels and fails (A2, corrected 2026-12-16)** | only this device; nothing visible outside the daemon except the short links |
| 7 | Does not depend on an event that can be missing (BT-31) | does not: the page is refused before a link exists | does: two accepted links of 230 were not ended (b-4, j-14); the service refusal is its fallback, and it ends with the hold |
| 8 | Size; no new kernel or D-Bus interface | 96 lines in 3 files; uses the reject list for something the `Blocked` property does not show | 101 lines in 5 files; one flag read in three more places |
| 9 | A deterministic test that fails without it | "no Accept Connection Request during the hold": 10 of 10 with, 0 of 5 on unmodified master (f) | "no profile connected": 45 of 45; "every returned link ended" is not deterministic (228 of 230) |

**Reading (ours; the choice of what is sent is the owner's):** A is the one to take forward. Criteria 2 and 7
decide it: with A the desktop never shows the device connected and nothing depends on an event that BT-31 can
remove; with B the peer returns again and again, each time as a real link. This agrees with the laptop: refused,
the headset paged three times and stopped; accepted and dropped, it came back once or twice and was shown
connected each time. What A costs is on criteria 5 and 6: an entry in the kernel that the `Blocked` property does
not show, visible to other management clients as a block, and left in place while no daemon runs; and
(corrected 2026-12-16) for those ten seconds the device cannot be reached from this host by any path that
does not release the hold first, because the kernel sets up no channel to a listed address. The reading
stands on criteria 2 and 7, but A's cost is larger than this page first said, and whether the three
releasing calls cover every legitimate way to connect is now a question of its own. That is the
part a maintainer may see differently, and the part to put to him plainly with the patch.

Still open before A can take upstream form: an adapter power cycle during a hold; a device connected only over
LE at the moment of Disconnect; the removal path in a test; the same test written for upstream's own test tools;
one run with the real headset (a patched daemon on the laptop: the owner's word); a second headset.

## Step 6: what a hold does to outgoing connections; three open cases of A (2026-12-16)

### Outgoing connections (3 runs each)

A plain L2CAP client socket on host0 to the peer's SDP channel (PSM 1), opened 3 s after the Disconnect call. In
every run the link itself comes up: `Create Connection`, `Connect Complete` (Success) 1 ms later, and
`MGMT Event: Device Connected` with the initiator flag.

| | host0 | The socket | Its channel request on the wire |
|---|---|---|---|
| K0 | unmodified master | connected in 4 to 8 ms | within 4 ms of the link |
| K1 | prototype A, during the hold | connected, but only after 2.2 to 2.7 s | not at link-up; right after the policy plugin's 2 s timer expired |
| K1b | prototype A, during the hold, policy plugin switched off | **failed** ("connection reset") after 4.2 s, when the peer ended the idle link | none |
| K2 | unmodified master, `Blocked=true` set | failed the same way after 4.2 s | none |
| K3 | prototype A, 12 s after Disconnect (hold over) | connected in 7 to 9 ms | normal |
| K4 | a test-only variant that releases the hold when a locally started link is seen | first socket after 1.8 to 2.5 s; a second one, 2 s later, in 2 to 5 ms | the first again only after the policy timer |
| K5 | prototype A, `ConnectProfile` (A2DP) and `Connect` at 3 s | both release the hold and connect, 3 of 3 each | A2DP's channel at once |

What the runs show, and their limits:
- **The reading of step 5's correction holds, now observed:** on a link to a listed address no channel request is
  sent (K1b), exactly as for a device blocked today (K2).
- **On master the policy plugin changes the picture.** Its 2 s timer starts on any bonded link (in K0 too), and
  when it expires and starts its own profile connection, the waiting socket's request goes out as well. How that
  lets the waiting channel go was read from the order of the lines, not traced in the kernel. K1 therefore ends
  with the device shown connected: on master any link to a bonded device, also one another program opened, leads
  to the audio profiles being connected, hold or no hold.
- **Releasing on a locally started link (K4) does not save the first attempt;** it is as late as in K1. K4 was not
  run with the policy plugin off.
- **So A's cost on outgoing connections is:** none through the three D-Bus connect calls (d, K5); for another
  program's own socket within the hold, about 2.5 s of delay on master with the policy plugin, and a failure
  where that timer does not exist (K1b). A daemon of the 5.72 line has no such timer; A exists only on master, so
  that combination was not run.

### Prototype A, three open cases (3 runs each)

| | Case | Result |
|---|---|---|
| P1 | adapter powered off at 3 s and on at 5 s, during a hold | the kernel's entry survives the power cycle (a page at 8 s rejected, 3 of 3); the daemon sends nothing around it and unblocks at its timeout without an error line |
| P2 | `RemoveDevice` at 3 s, during a hold | released with reason "removed"; an Unblock Device command for the address is on the monitor 3 to 4 ms later (unlike at daemon exit); the device object is gone |
| P3 | the device connected only over LE when Disconnect is called | the hold is armed and the BR/EDR address listed although no BR/EDR link exists; released at its timeout; no error |

Limits and things not explained:
- **P1: a peer that is still paging when the hold ends gets in.** The virtual peer's own daemon kept paging; in two
  runs its page 0.25 s after the hold's end was accepted, in the third its page at 9.8 s was rejected and the
  fixture's at 14 s accepted. All three end connected. The hold outlasts only a peer that gives up within it; the
  real headset had stopped by 7.6 s in six runs, one device.
- **P2:** the page at 8 s after the removal never arrived at host0's controller in any run (no Connect Request).
  Not explained.
- **P3: host0 itself started a BR/EDR connection to the peer 0.23 to 0.32 s after the Disconnect call** (seen in
  the trace: `Create Connection` during the hold). The link came up and was ended by host0's own 2 s timer
  together with the LE link. Which part of the daemon starts it was not found, and the same test was not run on
  unmodified master, so whether this is the prototype's doing or master's is open. **Answered in step 7: it is
  master's own, made at a fixed moment after the pairing; and this case was LE-only for a short window only.**

### What this changes in the comparison

Criterion 6 for A is now measured instead of read: the three D-Bus connect calls are unaffected; another program's
own connection within the ten seconds is delayed or fails, as it would for a blocked device. Criteria 2 and 7 are
untouched, so the reading stands. New open points for A: the control for P3; the behaviour on a daemon without the
policy timer; a peer that pages longer than the hold.

Checked after the run: the tables of K1, K1b, K2, K4, P1 and P2 recomputed from the raw results; the
`Create Connection` of P3 and the audio-channel requests of K0 and K1 read in the raw logs; K0's, K3's and K5's
figures are the run's own report. The host's system packages unchanged. The ported raw logs lose colour codes
and the work-area path, as before.
In `runs/raw-prototype-a-case-P3-0.log` the virtual advertiser's random LE address, generated inside the guest, is
replaced by "[random LE address]": the publish check cannot tell it from a real device's.

## Step 7: the LE-only case explained; the reproducer in upstream's test form (2026-12-16)

### The LE-only case (P3) was not what its name says

- **The control on unmodified master (3 runs):** the same BR/EDR connection is made there as well, 14, 47 and
  110 ms *before* the Disconnect call (the run's report, from its test log; three `Create Connection` commands
  counted in that log here, their times not derived again). With prototype A it fell 264 to 316 ms after the call.
  So it is made at a fixed moment after the test's pairing, whatever Disconnect does: **not the prototype's doing.**
- **What starts it:** most likely bluetoothd's reverse service discovery, a 1 s timer set when a bond completes;
  its log line stands 1.1 to 1.4 s before the connection, and the timer itself logs nothing. A reading from the
  source and the timing, not an observation.
- **So P3 held a truly LE-only device for a few hundred milliseconds only.** On master the Disconnect met a device
  already connected over both. "A device connected only over LE at Disconnect" is tested for that short window and
  no further; step 6's row stands with this limit.
- **On the link host0 made itself during the hold** (prototype A, read in `runs/raw-prototype-a-case-P3-0.log`):
  0.24 s after the link came up the peer's own request for the SDP channel arrives, and host0's waiting request
  goes out 1.7 ms later; an SDP exchange follows; no audio profile connects; host0's 2 s timer ends this link and
  the LE one. So "no channel at link-up to a listed address" (step 6) lasts only until something else happens on
  the link: the policy timer there, the peer's request here. How either releases the waiting channel was not
  traced. And on a link that host0 itself made during a hold, prototype A refuses nothing.

### The reproducer as a test in upstream's own form

`upstream-form/test_disconnect_return.py` (133 lines), written for upstream's `test/functional/` and neutral about
how the defect is fixed. It reuses the A2DP tests' host set-up; the one helper it adds ends the link on the peer's
side, which the framework cannot do by itself. Two tests: after `Device1.Disconnect` the peer ends the link and
connects again 1.4 s later, and 10 s after the call the device must not be connected and must have no transport;
and a `Connect` by the user 3 s after the call must connect within 5 s.

| Build (both hosts) | peer returns | then connect |
|---|---|---|
| unmodified master | **fails 5 of 5** (the device is connected) | passes 5 of 5 |
| master + prototype A | passes 5 of 5 | passes 5 of 5 |
| master + prototype B | passes 5 of 5 | passes 5 of 5 |

Each test's verdict line read in all fifteen logs here. About 17 s per test, guests' start included.

Limits, as the run reported them:
- Upstream's framework runs one build on both hosts, so the peer is the prototype too; it never calls Disconnect,
  so its own hold should never be armed (a reading).
- The check at 10 s is close to the prototypes' own release, 9.85 to 10.7 s after the call; the margin was not
  tested. A test for upstream should not sit on that edge.
- The peer returns once, not three times; and the test is a first draft, not yet read against upstream's style.

## Step 8: the test hardened (2026-12-16)

`upstream-form/test_disconnect_return.py` now has three tests (the step-7 text is kept beside it as
`test_disconnect_return.step7.py`): the peer tries three times (1.4 s after the Disconnect reply, then 2.5 s and
5.0 s after its first try) and the state is checked 8 s after the call; a peer that makes one attempt 15 s after
the call must be connected, with a transport, within 5 s; a `Connect` by the user 3 s after the call.

Ten invocations per build, about 56 s each:

| Build (both hosts) | peer returns | peer connects later | then connect |
|---|---|---|---|
| unmodified master | **fails 10 of 10** | passes 10 of 10 | passes 10 of 10 |
| master + prototype A | passes 10 of 10 | **passes 9 of 10** | passes 10 of 10 |
| master + prototype B | passes 10 of 10 | passes 10 of 10 | passes 10 of 10 |

Counted here in all thirty logs, test by test.

**The one deviation is BT-31, not the prototype** (run 9 on prototype A, the later-return test: `Connected` was
false). Its log shows the hold released by its timer 4.3 s before the peer's attempt, then twice the daemon's own
line "Authorization request for non-connected device!?", the audio profile's service added, and no connected
callback for that link: the peer's profiles came up while the device was never shown as connected. That is the
defect of `docs/issues.md` BT-31, here in upstream's own framework and without any fixture of ours. The framework
records no monitor trace, so the missing management event itself is not seen in this run.

What follows for the test: an assertion on `Device1.Connected` after a peer's connection fails about once in
thirty on master because of BT-31, with or without any fix of U36. A test meant for upstream has to say so or
assert on the transport alone, until BT-31 is fixed.

Limits, as the run reported them: the formatting tool the tree names (Black) was not available in the container,
so the file was formatted by hand; the tree's test documentation lists each test and this one was not added
there; both hosts run the same build; the margin of the 8 s check was not tested separately.

## Step 9: BT-31 against its upstream kernel fix (2026-12-18)

Kernel commit `029fb4b08860` ("Bluetooth: hci_event: Fix not emitting Device Connected event") describes the defect
registered as BT-31. Two guest kernels were built that differ only by it: the commit's parent `1ee9692a4073`
("before") and the commit itself ("after"), version 7.3.0, the same configuration (BlueZ's `doc/tester.config`
with `make olddefconfig`), the three files of the commit the only source difference. host0 runs unmodified BlueZ
master, host1 5.72 with the page-back fixture of step 3.

| | Before the fix | After the fix |
|---|---|---|
| Page-back, peer returns at once, 100 runs | **37 anomalous** (no `MGMT Event: Device Connected` for the link; profiles up, `Connected` false) | **0 anomalous** |
| Upstream-form test "peer connects later", 30 runs | 27 pass, 3 fail (`Connected` false) | 30 pass |
| Upstream-form tests "peer returns" and "then connect", 30 runs | fail 30 (the U36 defect, in the daemon), pass 30 | the same |

- On the fixed kernel 45 of the 100 runs still have `Auth Complete` before the remote features: the order of events
  is unchanged, the missing event is what is fixed. Every run has the event once per management socket, none twice.
- No WARNING, BUG, KASAN, refcount or use-after-free line in the kernel logs of the 100 + 100 runs.
- The rate by the peer's delay on the unfixed kernel (20 runs each): 9, 6 of 19, 4, 4, 4 for 0.0, 0.1, 0.2, 0.5 and
  1.4 s.

Checked here: the two anomaly counts and run counts from the raw results; the differing Bluetooth source files.

Limits, as the run reported them: these guests are 7.3.0 from `tester.config`, not the 7.2.0 kernel of the earlier
steps, and two test streams ran in parallel, so the 37 % is not comparable with the earlier 2 in 80; one of the
part-1 anomalous runs lacks the auth-before-features order and was not looked into; other delays were not run on
the fixed kernel; real hardware was not involved.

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
