# bt-ui-activity: what the person at the laptop was doing

[`tools/bt-ui-activity`](../tools/bt-ui-activity), run by
[`systemd/bt-ui-activity.service`](../systemd/bt-ui-activity.service), writes the
user's input activity, the screen state and the power state to the journal, so
that after an abrupt stop the last seconds can be read.

**Why (2026-12-05).** The laptop stopped abruptly at 13:04:49, with no shutdown
sequence. The journal showed audio routing and one volume change at 13:04:47,
then nothing. No log could say whether anyone pressed a key, moved the mouse,
held the power button or closed the lid, or whether the screen was dark. The
Bluetooth and desktop behaviour this project debugs is driven by what the user
does, and that stream was in no log.

## The privacy rule

The tool reads every keystroke. It must never become a key logger:

1. It **never** records which letter, digit or symbol key was pressed, nor the
   order of keys. Every key outside the allow-list is only **counted**, per
   device, per second. The code of such a key is never printed, not even in an
   error message. `EV_MSC` events, which carry each key's scan code, are
   discarded unread.
2. Keys are named only from a fixed allow-list of keys that type no text:
   `KEY_POWER`, `KEY_SLEEP`, `KEY_SUSPEND`, `KEY_WAKEUP`, `KEY_ESC`,
   `KEY_SCREENLOCK`, `KEY_MUTE`, `KEY_VOLUMEUP`, `KEY_VOLUMEDOWN`,
   `KEY_BRIGHTNESSUP`, `KEY_BRIGHTNESSDOWN`, `KEY_PLAYPAUSE`, `KEY_PLAY`,
   `KEY_PAUSE`, `KEY_PLAYCD`, `KEY_PAUSECD`, `KEY_STOPCD`, `KEY_NEXTSONG`,
   `KEY_PREVIOUSSONG`; and the lid switch. `KEY_PLAYCD` and `KEY_PAUSECD` are
   what a Bluetooth headset's play and pause buttons arrive as (BlueZ's AVRCP
   key map).
3. Pointers and touchpads: whether they moved or scrolled, and how many clicks
   and touches. Never a coordinate or a distance.
4. It never grabs a device (no `EVIOCGRAB`); the desktop gets every event as
   before. Its only ioctl is `EVIOCGSW`, which reads the lid switch.

Why: the journal is kept for months, archived, copied off the machine, and
parts of it are published as evidence. Keystrokes in it would be passwords and
private text. Counts are enough to answer "was someone using the laptop, and
with what".

The suite proves the rule (section "tools/bt-ui-activity" of
[`tests/run-tests`](../tests/run-tests)): two different texts typed with the same
timing give byte-identical output; of all 768 key codes only the 19 allow-listed
are named; every output line has one of the tool's fixed shapes, in which a key
code, a scan code or a coordinate has nowhere to appear.

## What it writes

Each line carries an sd-daemon priority prefix, which journald turns into the
entry's priority.

| priority | line | when |
|---|---|---|
| info | `activity 13:04:47 keyboard 'AT Translated Set 2 keyboard': 7 keys; pointer 'USB Receiver Mouse': moved, 1 click` | once for each second that had activity; every device that was used, with `N keys`, `keys held`, `moved`, `scrolled`, `N clicks`, `N touches`, `N buttons`, `N switch changes`, `events lost by the kernel (SYN_DROPPED)` |
| info | `key KEY_VOLUMEUP pressed at 13:04:47.100 on keyboard '…'` | an allow-listed key's press, release, and first auto-repeat, at once |
| **crit** | `key KEY_POWER pressed at 13:04:48.000 on power-button 'Power Button'` | `KEY_POWER`, `KEY_SLEEP`, `KEY_SUSPEND`: press and release |
| **crit** | `lid closed at 13:04:48.500 (lid-switch 'Lid Switch')` | the lid closing; its opening is **notice** |
| **crit** | `power: power_supply AC online 1 -> 0` | the AC adapter going offline; coming back is **notice** |
| info | `display: drm card1-eDP-1 dpms On -> Off` | a change of the backlight (`bl_power`, `actual_brightness`), a display connector (`dpms`, `enabled`, `status`), a power supply (`status`, `capacity`); polled every 2 s |
| info | `input device added: event7 other '<headset name> (AVRCP)'` / `removed` | devices are rescanned every 3 s; a headset's AVRCP device comes and goes with its connection |
| **crit** | `previous run's last heartbeat: 2026-12-05T13:04:45+01:00 (no clean stop was recorded: that run ended abruptly; an earlier boot (…))` | at start |
| warning | `input device event9 …: <error>; closed, retried at each rescan` | once per device and error; it never stops the rest |

The times inside the lines are the kernel's event times. The aggregated line
is written about 0.3 s after its second ends, so its journal timestamp is later
than the second it describes; at a power loss the last second's line can be
lost with the process, while the CRIT lines are already on disk.

Device classes come from the capability bitmaps in
`/sys/class/input/eventN/device/capabilities/`: `keyboard` (has KEY_A, KEY_Z,
KEY_SPACE), `touchpad` (absolute X/Y with BTN_TOUCH or BTN_TOOL_FINGER),
`pointer` (relative X/Y, or absolute with BTN_LEFT), `lid-switch` (SW_LID),
`power-button` (only power, sleep or suspend keys), `other` (media-key devices
such as AVRCP, "Video Bus", hotkey drivers).

## Why CRIT, and what survives a power loss

journald writes to disk every `SyncIntervalSec=` (5 minutes by default), and
**at once** after a message of priority CRIT, ALERT or EMERG
(journald.conf(5)). So the events that come before a power loss go out at CRIT:
a power button held for a few seconds cuts the power, and its press must be on
disk before that. A press with no release after it is the signature of a held
button. A sync writes out the whole journal file, so the info lines logged
before a CRIT line are synced with it (inferred from the man page's
description of the sync; not measured here).

The heartbeat file `/var/lib/bt-ui-activity/heartbeat` holds
`<ISO time> boot=<boot id> state=running|stopped`. It is rewritten every 5 s
(temp file, fsync, rename, fsync of the directory). A clean stop (SIGTERM, as at
shutdown) writes `state=stopped`. At the next start the tool logs the file's
content at CRIT: after an abrupt stop the last moment the machine was alive is
known to within 5 s, even when the journal lost its last minutes.

## Reading it after an abrupt stop

```
journalctl -b -1 -u bt-ui-activity -o short-precise     # the stopped boot, last lines
journalctl -b 0 -u bt-ui-activity --grep 'previous run' # the heartbeat it left
```

## Cost

Measured on fixtures (an hour of continuous typing, five keys and a pointer
movement every second, a click every tenth): 3,600 activity lines, 3,608 lines
in all, about 368 kB (367,716 bytes in the suite's run of 2026-12-05; the start
line carries the run's path); the suite prints its own count on every run. One line
per active second is the ceiling for continuous use; idle seconds write
nothing. Allow-listed keys add two lines per press. The heartbeat is 17,280
small synced writes a day.

## Install and remove

Not installed by `install.sh`. The steps are in the unit file's header.
