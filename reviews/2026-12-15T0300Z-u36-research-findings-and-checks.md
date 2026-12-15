# U36, a headset that connects again after Disconnect: six research answers, and what was checked

Asked with `2026-12-15T0015Z-u36-research-request.md`. Six answers came back, numbered 1, 2, 3, 6, 7, 8. Their
texts are kept outside this repository. They are opinions and evidence, weighed here; nothing below was done
because a reviewer said so. Nothing is sent upstream. No experiment on the laptop has been run for this page.

## 1. Where the six agree

- **The reconstruction holds:** the headset pages back, the kernel accepts, bluetoothd authorizes. BlueZ's
  link-loss reconnect policy did not start it.
- **It is a real defect for the user, and not a breach of what `Device1.Disconnect` documents.** The
  documentation promises to close the profiles and the link; a hold on later connections is promised only for
  non-trusted LE devices.
- **If something is changed, it belongs in bluetoothd,** not in each desktop. GNOME Settings, GNOME Shell and
  KDE all call the same `Device1.Disconnect`.
- **Do not stretch `disconn_timer`,** and do not use the `Blocked` property as the hold: `device_block()`
  removes the device's services and stores the flag.
- **2 to 3 seconds is not established.** Nobody knows what the headset does when it is refused. All six ask for
  that measurement before any patch.
- **The route:** a question on the linux-bluetooth list first, with the trace; a patch afterwards.

## 2. Findings checked here

| # | Finding | From | Checked | Result |
|---|---|---|---|---|
| 1 | The request cites BlueZ "upstream at `ab9274479`". No such upstream commit | 6, 7 | `git status`, `git merge-base` in the local tree | **True, our error.** It is a commit of a local test branch. The source read was upstream as of `ae69dcddd` (early October 2026). Upstream master is now `7ee714ce5` (2026-12-09); the functions named are unchanged in what matters, see 3 to 5 |
| 2 | The 2017 change `728d50c20` cannot affect this headset: `device_set_auto_connect()` returns at once unless the device has LE | 1, 6, 7 | `src/device.c` on master: `if (!device \|\| !device->le) return;` | **True.** The commit and the 2020 thread show the maintainer's view of trust; they are not the mechanism. Untrusting the headset would not stop the kernel accepting its page |
| 3 | On current master bluetoothd itself completes such a reconnection: `f3f03d728` (2026-07-16) starts a 2 s timer on any ACL from a bonded BR/EDR device and then connects its profiles | 6, 7 | `plugins/policy.c` on master: `policy_connect_cb()`, `GRACE_TIMEOUT 2`, `policy_grace_timeout()` → `btd_device_connect_services()`; no check of who initiated; registered unconditionally | **True.** Not in 5.72, so not part of what was observed. But a fix that only refuses incoming services cannot work on master |
| 4 | The bearer interface has its own Disconnect and timer, which the 2015 refusal does not cover; and its documentation promises what the code does not do | 1, 6, 7 | `src/bearer.c`: own `disconn_timer`; "Auto-connect is only done over LE". `doc/org.bluez.Bearer.BREDR.rst`: "For non-trusted devices connected calling this method will disable incoming connections until Connect method is called again" | **True.** A plain contradiction between document and code, for BR/EDR, on master |
| 5 | The kernel's reject list can be used without the `Blocked` property: `btd_adapter_block_address()` from bluetoothd's own socket adds the entry; the blocked event is not echoed to the sender; `clear_blocked()` empties the list when the daemon starts | 1, 6; doubted by 3, 7, 8 (a stale entry after a crash; two owners of one list) | `src/adapter.c` on master: `btd_adapter_block_address()`, `device_blocked_callback()` → `device_block(device, TRUE)`, `clear_blocked()` → `btd_adapter_unblock_address(…, BDADDR_ANY, 0)` | **The functions are as described.** The crash objection is answered by the start-up clearing for a restarted daemon; the two-owners objection stands (a temporary entry removed on expiry would also remove a block the user set meanwhile). The event's "not sent to the issuing socket" was not checked in the kernel |
| 6 | Hands-Free Profile forbids what the headset did: after an explicit release of the service connection, both sides wait for an explicit user action | 1, 3; not found by 7, 8 | HFP 1.10 (2025-12-15), the SIG's HTML copy, §4.2.2 "Link Loss Recovery": "…both devices (AG and HF) shall wait for an explicit user action before an attempt is made to re-establish the Service Level Connection"; reconnection is allowed after a link supervision timeout. §4.3: release is initiated "due to an explicit user request"; "The removal of the L2CAP and link layers is optional" | **The sentence exists as quoted.** The laptop's side closed the hands-free channel on the user's request, and the headset opened it again 4.4 s later without one. Whether the headset's firmware counts what it saw as an explicit release is not known |
| 7 | Sennheiser's manual describes this very action and a different result | 2, 3, 7, 8 | A third-party copy of the MOMENTUM 4 manual, p. 18, "Disconnecting the headphones from a Bluetooth device": disconnect via the device's Bluetooth menu; voice prompt "No connection"; standby. P. 16: automatic connection "on switch-on". Sennheiser's own FAQ: after leaving range, "Lost connection", and automatic reconnection on re-entering | **True** (the official PDF could not be read here; the FAQ page is Sennheiser's own) |
| 8 | Who opened the profiles after the reconnection? If the laptop did, BlueZ's policy was a party | 2, 6, 7 | bluetoothd's log of attempt 1: `ext_confirm() incoming connect` (hands-free, 23:38:55.148), `a2dp.c:confirm_cb() AVDTP: incoming connect` (55.858 and 56.429), `avctp_confirm_cb() AVCTP: incoming connect` (55.904). No `policy_connect` line | **The headset opened all of them.** The system bus was not captured, so a `ConnectProfile` from another program cannot be shown absent, only unneeded |
| 9 | `disconnect_all()` clears the timer before it asks for the link to be cut, so the 2015 refusal can also end while the link still exists | 2, 7 | `src/device.c`: `device->disconn_timer = 0;` is the function's first statement | **True.** A second gap in the same guard |
| 10 | gnome-bluetooth does not trust every paired device it finds: it does so when a service authorization arrives | 1, 7 | `authorize_service_callback()`: `if (paired && !trusted) { set_trusted(TRUE); … return; }` | **True, our wording was loose.** Consequence: untrusting a device is no workaround while that agent answers |
| 11 | Not every external profile is authorized: `ext_direct_connect()` | 2, 7 | `src/profile.c` on master: present | True; `adapter_authorize()` is not a gate for everything |
| 12 | Recent upstream changes next to this: `82e9f0dac` (HID reconnects only on link loss), `35f60ce28`, `9d498bc8f`, `1b52ab98e`, `b25019027`, `77afa9ee4` | 6, 7 | `git log` after a fetch | All exist with the subjects given |
| 13 | An Ubuntu report of the same complaint | 6 | Launchpad's API: #1877785, 2020-05-09, "[bluetooth] Audio device reconnects after explicitly turning connection off" (a Logitech audio adapter) | **True.** No trace in it, so the mechanism is not shown |

## 3. Reported and not checked here

- A list thread of June 2020, "avoid speaker (br/edr) reconnect" (6); GNOME Settings issue 2384 (6); an Ask Ubuntu
  question of 2025 with the same GNOME switch and a device that becomes trusted again (7); a workaround that
  refuses remote-initiated profiles through an agent (2); forum reports about the MOMENTUM 4 and multipoint (7, 8).
- **Android:** 1 reads a SettingsLib change that makes Disconnect forbid the audio profiles until the user
  connects; 2 and 7 read current code as disconnecting profiles without forbidding them. They disagree; not read
  here.
- PipeWire 1.0.5 has its own optional profile-reconnect timer, off by default (2, 7, 8); the kernel keeps an
  unused incoming link for about 4 s (7); a legacy ioctl fills the reject list without a blocked event (2, 7);
  Chrome OS carried a revert of the 2017 change for a time (3); AVDTP allows Close from the streaming state (7);
  Microsoft's accessory guidelines ask for retries after a supervision timeout only (8).

## 4. Where they differ

| Question | Views |
|---|---|
| Whose defect first? | 1, 3: the headset breaks HFP §4.2.2, and BlueZ has a gap that lets it. 2, 7, 8: a policy gap; no claim against the headset. With finding 6 checked, the first reading has the text on its side, with the caveat stated there |
| Where to refuse? | 1, 6: the kernel's reject list, set by bluetoothd without the `Blocked` property. 3, 8: first in bluetoothd only, ending the accepted link at once; no hidden kernel state. 2, 7: either, after experiments; possibly an explicit option on Disconnect so that existing callers keep today's meaning |
| How long? | 1: a quiet period restarted by each refused page, capped at about 30 s. 3, 7: 3 s at the link request as a first experiment, counted from the link's end, not from the click. 8: measure, then choose between a bounded hold and "until Connect". None defends 2 to 3 s from the click: a 2 s hold counted from the click would have caught attempt 1's page by 68 ms |
| A simpler cause? | 6: the laptop never ends the link itself; a real host-side HCI Disconnect might be all the headset needs. 7: AVDTP Suspend before Close might be. Both are cheap experiments that could make a hold unnecessary |

## 5. What this changes in our own account

- **The classification.** Not "BlueZ reconnects" and not only "a headset's habit": the headset appears to act
  against HFP §4.2.2 and against its own manual, and BlueZ's refusal of 2015 has two gaps that let it through.
  Both halves can be reported, to different addressees.
- **The owner's proposal** (a short central hold) stands in its two principles: remember the user's disconnect
  past the link's end, and do it in one place. Its number does not stand, and its trigger may need to be the
  refused page, not the clock.
- **A clue from the owner himself.** He remembered the headset saying "connection lost". Its manual gives "No
  connection" for a host-side disconnect and "Lost connection" for leaving range. Which of the two it says in
  the reconnecting case would show how the headset classified the event.
- **Errors of ours:** the upstream revision (finding 1); the loose sentence on trust (10); "BlueZ's own reconnect
  policy plays no part" is right for the link and for 5.72, too broad as a general statement (3).

## 6. Experiments, by what each could settle

None is run. Each touches the laptop's Bluetooth and waits for the owner's word.

| | Experiment | Settles |
|---|---|---|
| A | Listen: which voice prompt after Disconnect, stream started against idle | How the headset classified the disconnect. Costs nothing |
| B | The same disconnect from `bluetoothctl`, with the system bus recorded | Takes GNOME and other programs out of the chain |
| C | Pause until the stream is really suspended (`OPEN`), then disconnect; ten times each way | Whether the stream's state is the trigger |
| D | A host-side HCI Disconnect while the stream is started | Whether a different teardown is enough, without any hold |
| E | Refuse the headset's page (a block set by hand, removed afterwards) and record for two minutes | Whether and how often it retries: the number every design needs |
| F | The Shure, the same way | Whether this is one headset |

A reproducer in BlueZ's emulator (a peer that drops the link when its channels close and pages back) needs no
laptop and is the test any patch will need.
