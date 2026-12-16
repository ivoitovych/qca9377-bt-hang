# U36 on the laptop: how the MOMENTUM 4 reacts to four ways of being disconnected (2026-12-15)

Run on the owner's word, 03:41 to 03:54 local, with the headset switched on beside the laptop. Kernel 7.0.0-44,
BlueZ 5.72-0ubuntu5.8; the adapter was connectable and discoverable throughout (`btmgmt info`). The instrument is
`disconnect-probe.py` (its header says what each mode does); `results.tsv` has one line per run. The radio side
was read afterwards from the always-on HCI capture with `scripts/capture-window.sh`. The raw bus recordings and
decoded windows carry the device's address and stay on the machine with the incident's other raw files.

| | What the laptop did | Stream | Runs | The headset came back |
|---|---|---|---|---|
| B, C | `Device1.Disconnect` over D-Bus, no GNOME involved | started (silence played by the script; transport `active`) | 5 | **5 of 5**, connected again 1.3 to 2.4 s after the call |
| C | the same | idle (transport `idle`) | 5 | **0 of 5** in the 20 s watched |
| D | the laptop ended the link itself (`btmgmt disconnect`) | started | 3 | **3 of 3**, 1.5 to 3.3 s after the link went down |
| E | `Device1.Disconnect`, then `Blocked=true` for the time watched, so that the kernel rejects the page | started | 3 | never; **it paged 3 times each run and then stopped** |

**B: GNOME is not needed** (it is not claimed that GNOME plays no part in the original case)**.** The same call from `busctl` gives the same result as the Settings switch.

**C: the stream's state decides, ten runs.** Started: back every time. Idle: never. Nothing was audible in the
started case (the script plays silence), so audible sound is not needed; which signal inside the headset it
is, is not known. *Added after review:* the five idle runs came after the five started ones (not mixed). In
idle run 1 the stream had been started and was suspended 1.77 s before the disconnect (`SUSPEND request
succeeded` at 03:43:46.554, disconnect at 03:43:48.329); in idle runs 2 to 5 it had never been started on
that connection. So "suspend, then disconnect" has one case here, and it stayed away.

**D: a host-side link disconnect does not stop it.** HCI capture of the first run: the laptop sends `HCI Disconnect` with
reason `Remote User Terminated Connection (0x13)` at 03:47:19.219; `Disconnect Complete … Connection Terminated
By Local Host` 10 ms later; the headset's `Connect Request` at 03:47:22.191, accepted. bluetoothd logged reason 2
(local host) and then `incoming connect` for hands-free, AVDTP and AVCTP. So a headset told "terminated by the
user" by the host itself still comes back.

**E: what the headset does when refused.** HCI capture, times after the link went down:

| Run | Link down | Page 1 | Page 2 | Page 3 | After that |
|---|---|---|---|---|---|
| 1 | 03:49:17.491 | +2.53 s | +5.03 s | +7.58 s | nothing in the remaining 113 s, nor in the 20 s after the block was lifted |
| 2 | 03:51:45.851 | +1.31 s | +3.87 s | +6.42 s | nothing in the remaining 53 s |
| 3 | 03:52:56.452 | +1.11 s | +3.69 s | +6.23 s | nothing in the remaining 53 s |

Each page was answered with `Reject Connection Request`, reason `Unacceptable BD_ADDR (0x0f)`. Three attempts,
2.5 to 2.6 s apart, the last one 6.2 to 7.6 s after the link went down; none followed in the time watched. A
refusal of 10 s after the link's end would have covered every page seen; one of 2 to 3 s would have ended
before the second. *Added after review:* both are readings of the schedule. The refusal was not lifted at
those times, so neither is a tested result; and three pages and about 8 s cannot be told apart from three
runs. The refusal used the public `Blocked` property with its side effects (last paragraph): it measured the
headset, it was not a trial of a fix.

**A second version of the probe**, `disconnect-probe-v2.py`, has the modes the reviewers asked for (a stream
suspended a chosen time before the disconnect; a refusal lifted after a chosen time; ending each returned
link at once) and reads `Blocked` back after changing it. It ran in the second batch, below.

**Not done:** A (which voice prompt the headset speaks: nobody listened), F (the Shure: not switched on), the
`refuse` mode with an idle stream (the headset does not come back there anyway). In mode D the probe's own
polling missed the short disconnection, because the management tool waited out its 5 s timeout; the times come
from bluetoothd's log and the capture.

**State afterwards:** the headset reconnected, `Trusted=true`, `Blocked=false`; no controller error in the kernel
log for the period. The temporary block removed and re-created the device's services in bluetoothd three times.

## Second batch, 2026-12-15 23:28 onwards (on the owner's word; `disconnect-probe-v2.py`, `results-v2.tsv`)

### Experiment 1: the stream suspended a chosen time before the disconnect

Twelve single runs in a fixed mixed order: a silent stream started, the player stopped, the daemon's AVDTP Suspend
awaited (transport `idle`), then a wait of 0, 0.5, 1 or 2 s, then `Device1.Disconnect`; mixed with four runs where
the stream stayed started. The interval is taken from bluetoothd's log (`SUSPEND request succeeded` to the first
profile going `disconnecting`), not from the script's own wait.

| Suspend to disconnect | Came back |
|---|---|
| 0.04 s | yes |
| 0.11 s | yes |
| 0.55 s | yes |
| 0.63 s | no |
| 1.07 s | no |
| 1.07 s | no |
| 1.77 s (the first batch's idle run 1) | no |
| 2.11 s | no |
| 2.14 s | no |
| stream still started (4 runs) | yes, 4 of 4 |

**The headset comes back when the disconnect comes within about 0.6 s of a streaming transport, and not after.**
(Worded more exactly 2026-12-16; it first said "when the link ends within". The interval ends at the first
profile going `disconnecting`, as stated above; the link's end came 0.2 to 1.2 s after the call as the probe's
polling saw it, and was not measured against the suspend.) Nine
suspended runs sort cleanly at a boundary between 0.55 and 0.63 s; with the stream never suspended it came back
every time (9 of 9 over both batches). So "suspend before close" is not enough by itself: it needs the wait as
well, and the wait is this firmware's number.

### Experiment 2: a refusal of exactly 10 s, then lifted

`Device1.Disconnect` with the stream started, `Blocked=true` set at once, `Blocked=false` 10 s after the link was
seen down, then two more minutes watched. Three runs.

| Run | Link down | Page 1 | Page 2 | Page 3 | Refusal lifted | After that |
|---|---|---|---|---|---|---|
| 1 | 23:35:04.460 | +0.63 s | +1.92 s | +3.20 s | +10.1 s | no page, not connected, for the 120 s watched |
| 2 | 23:37:29.449 | +1.57 s | +2.85 s | +4.13 s | +10.1 s | the same |
| 3 | 23:39:49.129 | +1.41 s | +2.74 s | +3.97 s | +10.0 s | the same |

(Times after the link went down, from the HCI capture; each page answered with `Reject Connection Request`.)

- **A 10 s refusal held, 3 of 3:** after it was lifted the headset did not come back.
- **Three pages again, but 1.3 s apart this time**, where the first batch had 2.5 s. Over six refusal runs the
  count is always three and the spacing is not constant, so the headset seems to count attempts, not seconds. The
  last page came 3.2 to 4.1 s after the link's end here, 6.2 to 7.6 s in the first batch. Why the spacing
  differs between the two evenings is not known (the headset's other connections were not recorded).

### Experiment 3: accept the returning link and end it at once

`Device1.Disconnect` with the stream started; each time the device showed as connected again, the laptop ended the
link (`btmgmt disconnect`), 50 to 100 ms after `Connect Complete` in the capture, before any profile was up. One
minute watched. Three valid runs.

| Run | Link down | The headset's link came back at | After the last drop |
|---|---|---|---|
| 1 (23:42:37) | 23:42:37.593 | +0.62 s, and 0.91 s after the first drop | nothing for the remaining 57 s |
| 3 (23:45:44) | 23:45:44.219 | +0.87 s | nothing for the remaining 58 s |
| 4 (23:46:53) | 23:46:53.395 | +2.11 s, and 0.91 s after the first drop | nothing for the remaining 56 s |

- **Accept-then-drop also made the headset give up, after one or two returns** (3 of 3). It did not loop.
- Run 2 is not counted: its stream never started. The owner was dictating at that moment, which opens the
  headset's microphone and switches the card to the call profile; a call-audio (SCO) link came up at 23:43:42 and
  the A2DP stream stayed `OPEN`. The headset did not come back at all in that run, which fits the rule above (no
  streaming A2DP transport at the disconnect) and is one more case for it, with call audio active.

### What the second batch settles

| Question | Answer for this headset |
|---|---|
| Is "suspend before close" enough? | No. The disconnect has to come more than about 0.6 s after the stream stopped |
| Does a 10 s refusal hold once it is lifted? | Yes, 3 of 3, two minutes watched |
| Three pages or about 8 s? | Three pages (six runs); their spacing was 2.5 s one evening and 1.3 s the next |
| Does accepting the link and dropping it work too? | Yes, 3 of 3; one or two returns, then nothing |

**State afterwards:** the headset reconnected, `Trusted=true`, `Blocked=false`; no controller error in the kernel
log for the period. The three refusal runs again removed and re-created the device's services in bluetoothd.
Still not done: the Shure; which voice prompt the headset speaks.
