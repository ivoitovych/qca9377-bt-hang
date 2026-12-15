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
link at once) and reads `Blocked` back after changing it. It has not been run.

**Not done:** A (which voice prompt the headset speaks: nobody listened), F (the Shure: not switched on), the
`refuse` mode with an idle stream (the headset does not come back there anyway). In mode D the probe's own
polling missed the short disconnection, because the management tool waited out its 5 s timeout; the times come
from bluetoothd's log and the capture.

**State afterwards:** the headset reconnected, `Trusted=true`, `Blocked=false`; no controller error in the kernel
log for the period. The temporary block removed and re-created the device's services in bluetoothd three times.
