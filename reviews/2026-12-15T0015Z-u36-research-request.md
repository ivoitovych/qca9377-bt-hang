# U36: a headset disconnected by hand connects again two seconds later. Research request

*Corrected 2026-12-15, after the answers (`2026-12-15T0300Z-u36-research-findings-and-checks.md`): the BlueZ
revision named in section 4, `ab9274479`, is not an upstream commit; it belongs to a local test branch. The
source read was upstream as of `ae69dcddd`. In section 4, gnome-bluetooth trusts a paired device when a
service authorization arrives, not whenever it finds one. The text below is left as it was sent.*

**Self-contained.** What was seen, the evidence, what was read in the source and on the list, the owner's
proposal, and what is not known are all on this page. Nothing has been sent upstream and no patch exists.

**What is asked of you.** Not a verdict on a patch: independent research. Please get the source code yourself,
read the paths named in section 4 and find what we missed; search the outside world for the same problem
(section 7); and tell us what you would change, where, and why. Disagree with anything here, including the
claim that this is a defect at all. Say what you checked and what you only inferred.

## 1. What happened

Ubuntu 24.04, kernel 7.0.0-44, BlueZ 5.72 (`5.72-0ubuntu5.8`), gnome-bluetooth 46.0, GNOME Settings 46.7,
PipeWire 1.0.5 with WirePlumber 0.4.17. A QCA9377 USB controller. The headset is a Sennheiser MOMENTUM 4
(BR/EDR: A2DP, AVRCP, hands-free), paired through GNOME Settings.

On 2026-12-14 the owner wanted to switch to another headset. In Settings' Bluetooth panel he opened the
MOMENTUM 4 and switched its "Connection" off. It was connected again at once. He tried twice more:

| Attempt | Local time | Audio stream at that moment | Result |
|---|---|---|---|
| 1 | 23:38:50 | started (a browser held a playback stream; nothing audible that he noticed) | connected again about 2 s later |
| 2 | 23:47:03 | open, idle | stayed disconnected |
| 3 | 23:58:10 | started (the same) | connected again about 2 s later |

His expectation: a disconnect the user asked for holds. He cannot switch headsets this way.

## 2. The evidence

Three independent records agree: bluetoothd's debug log, the kernel's log, and the HCI capture.

**Attempt 1, from the HCI capture** (decoded with `btmon`; the headset's address replaced):

```
< ACL Data TX: L2CAP: Disconnection Request   23:38:50.785   (the first of the headset's channels)
  ... the other channels closed, responses received, last one 23:38:51.107
> HCI Event: Disconnect Complete              23:38:51.359
        Reason: Remote User Terminated Connection (0x13)
> HCI Event: Connect Request                  23:38:52.717   Address: <headset>  Link type: ACL
< HCI Command: Accept Connection Request      23:38:52.717   Role: Central
> HCI Event: Connect Complete                 23:38:53.016   Status: Success
```

- **The laptop sends no `HCI Disconnect` in any of the three attempts.** It closes the L2CAP channels; the
  headset then ends the link itself (`Remote User Terminated`, all three times).
- With the stream started, the headset pages back: `Connect Request` 1.36 s (attempt 1) and 1.46 s (attempt 3)
  after the link went down. With the stream idle (attempt 2) no request came in the 16 s read.

**From bluetoothd's debug log, attempt 1:**

```
23:38:50.785  profile avrcp-controller state changed: connected -> disconnecting
23:38:50.808  profile a2dp-sink ... connected -> disconnecting; Hands-Free Voice gateway ... -> disconnecting
23:38:50.895  avdtp: stream state changed: STREAMING -> CLOSING
23:38:51.359  dev_disconnected() Device <headset> disconnected, reason 3        (MGMT_DEV_DISCONN_REMOTE)
23:38:51.359  plugins/policy.c:disconnect_cb() reason 3                          (no reconnect by BlueZ)
23:38:53.461  connected_callback() hci0 device <headset> connected
23:38:55.148567  ext_confirm() Hands-Free Voice gateway authorizing connection from <headset>
23:38:55.148807  ext_auth() <headset> authorized to connect to Hands-Free Voice gateway
23:38:56.4    a2dp-sink connected
```

**Timings measured from the user's action** (the first profile going to "disconnecting"):

| | Attempt 1 | Attempt 3 |
|---|---|---|
| Link down (ended by the headset) | 0.57 s | 0.29 s |
| The headset's link request | 1.93 s | 1.75 s |
| The headset's first service connection | 4.36 s | 2.25 s |

Attempt 2 for comparison: `stream state changed: OPEN -> CLOSING`, link down with the same reason, nothing after.

## 3. What is established, and what is not

- **Established:** the headset initiates the reconnection; the laptop accepts the link and authorizes the
  services without asking anyone; BlueZ's own reconnect policy plays no part (`plugins/policy.c`
  `disconnect_cb()` acts only on a timeout or a suspend).
- **A lead, three cases:** the headset comes back when a stream was started at the disconnect and not when it
  was idle. Whether sound was audible is not known.
- **Not known:** whether other headsets do this; whether the MOMENTUM 4 retries after a refusal and for how
  long; what other operating systems do with the same headset after a host-side disconnect.

## 4. What we read in the source

BlueZ upstream at `ab9274479` (2026-10-05); the pieces named are in the tag `5.72` as well.

**The disconnect path** (`src/device.c`):
- `dev_disconnect()` is the D-Bus `Device1.Disconnect` handler. It disables automatic connection only
  `if (device->auto_connect && !device->trusted)`, then calls `device_request_disconnect()`.
- `device_request_disconnect()` disconnects every service, then starts a timer:
  `device->disconn_timer = timeout_add_seconds(DISCONNECT_TIMER, disconnect_all, device, NULL);` with
  `#define DISCONNECT_TIMER 2`. Only `disconnect_all()` asks the kernel to end the link. This is why the capture
  shows no `HCI Disconnect`: the headset ended the link before the 2 s were over.
- `device_is_disconnecting()` returns `device->disconn_timer > 0`.
- `device_remove_connection()` runs when the link goes down and removes that timer.

**The refusal that exists** (`src/adapter.c`, `adapter_authorize()`):

```c
	if (device_is_disconnecting(device)) {
		DBG("Authorization request while disconnecting");
		return 0;
	}
```

From `ac1e243a7` (Luiz Augusto von Dentz, 2015-06-24), "core: Fix accepting connections while disconnecting":
"If the device is being disconnected locally any profile connection shall be rejected since the ACL link will
be dropped." So the refusal lasts while the timer runs, and ends with the link.

**Authorization of an incoming service** (`src/adapter.c`, `process_auth_queue()`): a trusted device is
authorized at once (`btd_device_is_trusted(device) == TRUE`); otherwise the agent is asked. In our log the
hands-free connection is authorized 0.24 ms after it is announced.

**The 2017 change** `728d50c20` (Luiz Augusto von Dentz, 2017-11-20), "device: Don't disable auto-connect for
trusted devices": "Trusted shall indicate if the device is allowed connect in any circumstance, even if the
user has called device.Disconnect." Two lines of code in `dev_disconnect()` and the documentation's sentence:
"For non-trusted devices connected over LE bearer calling this method will disable incoming connections until
Connect method is called again." Its history: `83400b100` (Johan Hedberg, 2013, "core: Allow
Device1.Connect/Disconnect to control auto connection", about LE auto connections), `d9ccc2223` (2014). None
of the three messages names a device.

**The desktop** (gnome-bluetooth, tag `46.0`): `lib/bluetooth-settings-widget.c` sets `Trusted` at pairing and
on any paired device found untrusted (`bluetooth_client_set_trusted(…, TRUE)`, four call sites). The Connection
switch calls `bluetooth_client_connect_service()` (`lib/bluetooth-client.c`), which calls `Device1.Connect` or
`Device1.Disconnect`. Neither file uses `Blocked`.

**The kernel** (`net/bluetooth/hci_event.c`, `hci_conn_request_evt()`): a request is rejected when the address
is on `hdev->reject_list` (what BlueZ's `Blocked` fills), or when the adapter is not connectable and the
address is not on the accept list; otherwise it is accepted.

**Not read:** the hands-free side in PipeWire/WirePlumber (the profile is external to bluetoothd here);
`src/profile.c` beyond the log lines; anything in BlueZ after `ab9274479`; GNOME Shell's quick settings.

## 5. The earlier discussion we found

linux-bluetooth, "Auto-connect after disconnection from user on trusted devices", three mails:
`https://lore.kernel.org/all/CAPHZWUdaXVtde+i4jN16bHE1mznSX1gvyDXQwrspWcRMaSniug%40mail.gmail.com/T/`

- Yun-hao Chung (Google), 2020-04-21: because of the 2017 change "users can't disconnect from peripherals
  unless they untrust the device"; why was it needed, and how should a trusted device be disconnected?
- Luiz Augusto von Dentz, the same day: as he recalled, the daemon could not really tell when auto-connect had
  been disabled and did not keep it across a restart; "it was simpler to just use the trust, or block,
  properties", which are persisted; "maybe we can make disconnect auto block the device and then connect to
  unblock automatically but I think that having the application set the block property is probably clearer".
- No patch followed in the thread. It concerns auto-connect; nobody mentions a BR/EDR device paging back.

We made one web search besides. That is not a survey, which is why section 7 asks you for one.

## 6. The owner's proposal, to test and to criticise

- A device may take a disconnect for an accident and try to come back. So a user's own Disconnect should be
  followed by a short time in which that device's reconnection is refused. His first estimate: 2 to 3 s.
- The same logic in every application that controls connections is duplicated code. It belongs in one
  central place.

Our reading of it against the above:
- The central place exists: bluetoothd, where the 2015 refusal lives. It would have to outlast the link's end.
- A hold of seconds needs nothing persisted, which was the stated reason for the 2017 change.
- `Blocked` is more than the user asked for: it is persistent, so the headset would also stay away when it is
  next switched on.
- The length is open. BlueZ refuses at service authorization, and the headset's first service came 4.4 s after
  the user's action in attempt 1. A refused headset may retry.
- A refusal of services alone leaves the link the kernel has already accepted; something must end it.
- A `Device1.Connect` by the user during the hold should end the hold.

## 7. What we ask you to do

1. **Get the source and read it yourself.** BlueZ (`git.kernel.org/pub/scm/bluetooth/bluez.git`, tag `5.72` and
   the current master), the kernel's `net/bluetooth/`, gnome-bluetooth (`46.0` and current), and whatever else
   you find relevant (GNOME Shell, PipeWire's and WirePlumber's Bluetooth code, other desktops' Bluetooth
   front ends). Check section 4: is anything there wrong, or changed on current master?
2. **Name the exact candidates for a change,** with file, function and what you would do there. Among them, at
   least: keeping a "disconnected by the user" state past `device_remove_connection()`; where an incoming link
   or service from such a device should be refused, and how the already accepted link is ended; whether the
   kernel can refuse the link without a persistent block (a temporary reject-list entry, the accept list, the
   connectable setting); what the desktop could do with today's API, and at what cost to the user.
3. **Find what this breaks.** Devices or uses that rely on reconnecting right after a host-side disconnect;
   multipoint headsets; LE devices; a user who disconnects on the computer and connects from the headset on
   purpose; qualification requirements, if any speak about this.
4. **Search outside.** Mailing lists (linux-bluetooth and others), BlueZ's GitHub issues, distribution bug
   trackers, GNOME's and KDE's trackers, PipeWire's, forums, the Bluetooth specifications and profile
   documents (does A2DP, AVDTP, HFP or the Core specification say what a device should do when the other side
   closes its channels?), vendor documentation for the MOMENTUM 4 or similar headsets, and what Android,
   Windows, macOS and ChromeOS do after a user's disconnect. For each source: a link, what it says, and how
   sure you are that it concerns this case and not automatic reconnection in general.
5. **The length of a hold.** Evidence for a number, or for a different trigger than time.
6. **The route.** Given the maintainer's 2017 statement and 2020 answer, how would you put this to the BlueZ
   maintainers: a question first, an RFC patch, an issue? What evidence would they want?
7. **Anything else** you think we should know, including that we are wrong.

Please mark each statement as read in source, measured, found in a named document, or your inference.
