# Development history

**Milestones** (added 2026-10-03; the current state is `docs/STATUS.md`): the first real hang,
Phase 9 (2026-08-10) · the SCO path found, Phase 19 · the two `bluetoothd` crashes resolved
from the stripped binary, Phase 30 · the alternate-setting-1 signature, Phases 32–34 · the
BlueZ patches made ready in Phase 36, sent (09-19) and applied (09-21) in Phase 37 · the kernel MGMT fix sent (09-24) and applied
(09-29), Phase 37 and the chapter after it · E1 (QCA setup only, 58 links, 0 timeouts) and E3
(the exact upstream entry, 16 links, 0 timeouts), the stable backport request sent 10-02, the
mesh series through four phases — "The week the fixes left the machine" · the backport queued
for seven stable lines, CI repaired, the front page rewritten, the mesh work split into separate
contributions after a research review, the desktop instrumented — "The days the work learned to
say 'not yet'" · the hand-off blocks BRIEF carried from 2026-10-03 to 2026-11-12, verbatim,
at the end · the eleven BlueZ commits released in BlueZ 5.88 (2026-11-05), and the first
contribution outside Bluetooth, two gvfs merge requests for audio-CD playback (2026-11-07) — "A
count is not a number, two merge requests, and a release nobody announced here" · the laptop's
last full day on the self-built btusb, a headset that forgot the laptop, and a second dead boot
(11-07 to 11-12) · an emulated controller, twelve kernel items made ready and five investigations at once
(11-13 to 11-14) · a whole-project review, a deadlock in our own patch and journalctl measured
(11-15 to 11-16) · a headset re-paired in the wrong mode and a backport request built to stand
alone (11-16). *(The last four entries were added 2026-11-16; the current state is
`docs/STATUS.md`.)*

Chronological record of how this project came about, in the order things were actually
learned — including the wrong turns, because several of them changed the conclusions.

All times are CEST on **2026-08-10** unless stated otherwise. The machine had been up
since 2026-08-08 08:59, with the Bluetooth controller already hard-hung when work began.

---

## Phase 1 — Diagnosis (02:32 – 02:55)

**Starting symptom:** the GNOME Bluetooth panel spins forever. Reported as an everyday
routine: after some connect/disconnect cycles the controller stops working, and a reboot
— sometimes a full power-off — is needed.

**02:32 · The controller is alive but answers nothing.**

```
$ hciconfig -a
Can't read local name on hci0: Connection timed out (110)
hci0:   UP RUNNING PSCAN
        RX bytes:12490523 acl:2838 sco:11 events:1743003 errors:0
```

`errors:0` in both directions was the first real clue: the USB transport is perfectly
healthy, the chip simply stops producing events. That localises the fault above USB and
inside the firmware.

**02:35 · Hardware identified.** USB `13d3:3503`, HCI manufacturer `0x001D` (Qualcomm),
HCI version `0x07` (Bluetooth 4.2), companion Wi-Fi `ath10k_pci: qca9377` — the two
halves of one QCA9377 combo chip. `btmtk`/`btrtl`/`btbcm` in `lsmod` were a red herring;
`btusb` pulls all vendor helpers in regardless.

**02:38 · The trigger found in the logs.** The ordering is mechanistic:

```
20:19:59  bluetoothd: avdtp.c: Suspend: Connection timed out (110)
20:20:11  bluetoothd: avdtp.c: Abort:   Connection timed out (110)
20:20:43  kernel:     hci0: command 0x0406 tx timeout      <-- wedged
```

An A2DP stream torn down **mid-playback** — headphones powered off or walking out of
range while music plays. ~30 s later the host issues `HCI_Disconnect` (0x0406); it never
completes.

**02:40 · Ruled out, by measurement rather than assumption:** rfkill (not blocked),
suspend/resume (**zero** suspend events that entire boot — a very common theory,
definitively excluded), stuck connections (`hcitool con` empty), a dead service
(`bluetooth.service` healthy for 1 d 11 h), TLP (inactive), BlueZ misconfiguration
(stock `main.conf`).

**02:46 – 02:51 · Every recovery attempt failed.** In escalating order: driver
unbind/rebind, the kernel's own retry loop, and an xHCI port power cycle. The chip
stopped answering even `GET_DESCRIPTOR` on endpoint 0 and vanished from the bus.

The control that made this conclusive: the FocalTech fingerprint reader on the *same*
xHCI controller stayed healthy throughout. The bus was fine; the silicon was not.

> **This established the two-stage failure model that everything else rests on:**
> stage 1 (HCI dead, USB healthy — recoverable by a USB reset) decaying into
> stage 2 (USB core dead, off the bus — cold power-off only). Stage 1 had lasted
> **~6 hours** before decaying. A warm reboot does not drop the M.2 power rail, which
> is why a reboot sometimes wasn't enough.
>
> *(Superseded, kept as written: the "~6 hours" conflation is corrected in
> Phase 9, "decaying into stage 2" is reclassified as censored-by-us in
> Phases 24–26, and the M.2-rail claim is demoted to an untested inference —
> EX-017/EX-019, `docs/issues.md` BT-1.)*

**02:54 · Config backed up** before any change.

---

## Phase 2 — Root cause (02:55 – 03:05)

The user suggested this might be a kernel bug, having seen the same behaviour on
multiple laptops. Testing that hypothesis with the 24 kernels installed:

| Kernel | Hangs? |
|---|---|
| 6.17.0-29 | yes |
| 6.17.0-35 | yes |
| 6.17.0-40 | yes |
| 7.0.0-28 | yes |

**Not a regression.** Rolling back would not help — but the instinct was right, and
more specific than expected.

**The finding.** `btusb_qca_cmd_timeout()` USB-resets a controller after 5 consecutive
HCI command timeouts, and is installed only when `driver_info` carries `BTUSB_QCA_ROME`.
*(That mechanism description is wrong and is corrected in Phase 16: v7.0 installs
`hdev->reset`, fired on the FIRST timeout with no threshold. Kept as written because
this is the model the next thirteen phases were reasoned under.)*
The logs say it never ran:

```
"tx timeout" events across 34 boots : 287
automatic reset attempts            :   0
```

No QCA firmware ever loaded either. Both code paths *are* compiled into the shipped
`btusb.ko` (verified with `strings`), so their absence reflects device matching, not
kernel configuration.

> **A missing one-line device ID converts a self-healing 3-second glitch into a
> power-cycle-requiring hard hang.** There was a ~6 hour window in which a USB reset
> would very likely have recovered the chip. Nothing triggered one.

**⚠️ Correction made at the time.** The first evidence offered was `modinfo btusb`
showing no `13d3` aliases. That was *insufficient*: `modinfo` exposes only
`btusb_table`, while the vendor quirks live in a separate non-exported `quirks_table`
matched via `usb_match_id()`. The conclusion survived on the behavioural evidence, but
the reasoning had to be corrected — see 06:32 for how it was finally settled.

---

## Phase 3 — Mitigation (03:07 – 03:11)

Since recovery after stage 2 is impossible, only **prevention** and **early
intervention** remain.

- **03:07 · `bt-hang-watchdog`** — reimplements the missing kernel handler in userspace:
  tails the kernel log, and after 3 timeouts in 60 s issues `USBDEVFS_RESET`, the same
  ioctl `usb_queue_reset_device()` performs. Threshold 3 rather than the kernel's 5,
  deliberately. *(Both claims superseded: `USBDEVFS_RESET` is a proxy, not the same
  path — Phase 16 — and the kernel has no 5-timeout threshold — Phases 16–17.)*
- **03:07 · USB autosuspend disabled** for the radio (`enable_autosuspend=0` plus a udev
  rule pinning `power/control=on`).
- **03:11 · Metrics collector** — 15-minute snapshots surviving reboots.

Detection was verified end-to-end by injecting synthetic `tx timeout` lines into
`/dev/kmsg`. **Those three fabricated lines are the only non-genuine entries in this
boot's journal** and are noted wherever counts are quoted.

*Deliberately not done:* disabling LE (`ControllerMode = bredr`) would have removed a
6250-event/boot log storm, but silently breaks BLE peripherals and the user had not
confirmed they use none.

---

## Phase 4 — Publication (03:26 – 03:44)

Repo built from the working directory, restructured, and **sanitised**.

The audit before publishing found the working directory contained the Wi-Fi **access
point BSSID** — indexed by public geolocation databases, so publishing it can reveal
where the machine physically is. Also the WLAN and controller MACs, three paired-device
MACs, and the root filesystem UUID.

`tools/sanitize-logs.sh` was written to scrub these deterministically. **It shipped with
an infinite loop on its first version** — the MAC replacement matched its own output and
the scanner rediscovered it forever. Rewritten to build output incrementally.

**03:43 · Published** as `ivoitovych/qca9377-bt-hang`.

Two decisions worth recording: the repo is public because the user wanted the work to
survive a machine that might not come back; and no tool attribution appears anywhere, at
the user's explicit request.

---

## Phase 5 — Review (05:00 – 05:32)

A code review of the whole project returned **14 findings**, all fixed in `4c4047d`
*(a hash from the pre-publication working repository; it does not exist in this
repository's rewritten history — verified 2026-08-15)*. The two that mattered:

- **The sanitiser destroyed a log used in place** (`in.log == out.log`) — `awk … > out`
  truncates before awk opens the input — *while printing "verified: no MACs remain"*.
- **Dash-separated MACs passed straight through with a false all-clear**, because
  verification grepped only the colon form it substituted. A tool whose entire purpose
  is preventing a BSSID leak was confidently green-lighting one.

Also: the documented multi-device override never worked (the unit hardcoded
`BT_VID`/`BT_PID`, overriding the script); `install.sh` printed `=== INSTALLED ===` even
when everything failed; and the before/after report used `journalctl -n1`, which returns
a boot's **last** entry rather than its first.

**05:32 · Restoration guide** (`docs/restore-original-state.md`) plus
`tools/verify-restored.sh`, after establishing that `uninstall.sh` did not cover
everything that had changed.

---

## Phase 6 — The cold power-off (06:22)

The machine was powered off and on. **The controller came back**, answering HCI commands
with `errors:0`. Two code paths that had *never executed* ran for the first time:

- the **udev rule** fired on device `add` — `power/control = on`
- the **watchdog** resolved `device present at 3-3 (hci0)` via the device's own sysfs
  path

Two bugs surfaced immediately on real hardware:

- **06:27 · The watchdog was suffocating.** `MemoryMax=64M` was a guess made without
  measuring; `journalctl -kf` mmaps the journal and sits near 45 MB. The cgroup hit its
  ceiling **21 times in three minutes** (`memory.events: max 21`), forcing reclaim and
  swap. A watchdog that gets OOM-killed under memory pressure fails exactly when needed.
  Raised to 256 MB.
- **06:29 · The before/after split was corrupting itself.** `CHANGE_EPOCH` came from the
  watchdog unit's mtime, so editing the unit at 06:26 relabelled the 06:22 boot as
  "before". Same failure shape as the `-n1` bug from review: a timestamp that does not
  mean what the comparison needs. Now anchored to a write-once install stamp.

**06:32 · The root cause was finally settled at source level**, removing the caveat
carried since Phase 2:

- `0x3503` appears **nowhere** in upstream `btusb.c` (v7.0) — which carries 78 other
  `0x13d3` entries
- the shipped `btusb.ko` contains no `d3 13 03 35` byte pair, while `d3 13 62 33`
  (13d3:3362, a known entry) *is* found, validating the scan
- 78 `13d3` entries in the binary, 78 upstream — no distro patch adds it

---

## Phase 7 — Observability (06:46 – 07:00)

Before testing could begin, an audit asked whether the logs would let a reproduction be
reconstructed. **They would not.** Five blind spots:

1. The watchdog logs only at startup and when it intervenes. "No timeouts", "two
   timeouts but never reached three", "threshold reached but suppressed by cooldown" and
   "gave up" all looked identical — silence — and the near-misses are the most
   informative states.
2. No HCI capture. dmesg says a command timed out; it cannot say what preceded it.
3. Manual test steps recorded nowhere.
4. Metrics sampled every 15 minutes against a ~30-second failure.
5. Four streams with nothing correlating them.

Added: `bt-trace` (rotating btsnoop via `btmon`), `BT_VERBOSE=1`, `bt-mark`,
`bt-timeline`, and event-driven snapshots on topology change.

Trace budget later raised to 128 MB × 30 ≈ 3.8 GB with a hard floor — capture prunes,
then stops, rather than let free space fall below 10 GB. It writes continuously on a
working machine and must never be able to fill `/`.

**Two bugs found while testing the tools**, and one of them twice:

- `bt-mark` wrote a stray `0` into the journal. `grep -c` prints `0` *and* exits 1 when
  it matches nothing, so `|| echo 0` appended a second zero.
- **The identical mistake was then reintroduced in `bt-evidence`'s manifest** and caught
  only because the output was inspected. Both now use a shared `count()` helper.
- `bt-trace` `chmod`'d captures after launching `btmon`, racing file creation and leaving
  a window at `0644`. Uses `umask 077`.

**07:00 · `bt-evidence`** — session-based collector writing sanitised transcripts,
before/after state, filtered logs and a manifest into `evidence/sessions/`.

---

## Phase 8 — Reusable tooling, and a bigger evidence base (07:00 – 07:40)

Recurring one-liners were extracted into parameterised scripts so they could be approved
once instead of retyped as novel commands each time — the practice that had already
produced two copies of the same `grep -c … || echo 0` bug.

The genuinely portable ones moved **into** the repo, since anyone hitting this bug needs
them: `bt-state`, `bt-boots`, and a new `bt-diagnose` that auto-detects any USB Bluetooth
controller and returns a verdict. Git-workflow helpers (`repo-scan`, `repo-validate`,
`repo-save`) stayed outside — useful to contributors, not to users.

**Building `bt-diagnose` exposed a latent bug and, through it, much stronger evidence.**

`journalctl --list-boots --no-legend` prints *nothing* on this systemd — the entire
listing is the legend. Three scripts had their own copy of that idiom and silently fell
back to a hardcoded range. `bt-diagnose` examined **1 boot**, found no timeouts, and
reported "signature NOT present" on a machine whose evidence lived in the previous boot.
A failure mode that produces a confident wrong answer.

Fixed by extracting `tools/bt-boot-list`, which tries JSON, then `-q`, then header-stripped
plain output, and *says so* rather than guessing if none work. With correct enumeration:

| | Before | After |
|---|---|---|
| Boots examined | 12 | **34** (back to 2026-05-31) |
| Command timeouts | 102 | **287** |
| Boots that hung | 6 of 12 | **13 of 34 (38%)** |
| Kernel versions | 3 | **4** (6.17.0-29 also affected) |
| Automatic resets | 0 | **0** |

Ten weeks, four kernel versions, 287 timeouts, not one reset attempt. Substantially
better grounds for the bug report than the original window.

---

## Current state — as of the end of Phase 8, 2026-08-10 07:40 — ⚠️ SUPERSEDED

> **The current state lives in [`BRIEF.md`](BRIEF.md)** — by definition, since 2026-09-13.
> This heading is the only "current state" in this file and had not said so (`R2-17`).

> ⚠️ This table is a snapshot from the morning of 2026-08-10, kept in
> chronological place. Nearly every row was overturned by later phases:
> the "root cause" was demoted to an established driver difference with an
> unestablished benefit (Phases 9, 16), five hangs followed the power-off,
> and the mechanism description was corrected twice (Phases 16–17). For
> current claims use `docs/issues.md`. A section titled "current state"
> is exactly what a searcher lands on, which is why this banner exists
> (review 2026-08-15T1752Z §1.2).

| | |
|---|---|
| Root cause identified | ✅ confirmed behaviourally (34 boots), in upstream source, and in the shipped binary |
| Workaround installed | ✅ watchdog + autosuspend, live and armed |
| Workaround **proven** | ❌ nothing has hung since the power-off |
| Kernel patch | ❌ written, never built or tested |

**The next milestone is the one fact the patch rests on and nobody has yet observed:
that a USB reset during stage 1 recovers the controller.** That is precisely what the
watchdog does, so proving the watchdog works *is* the evidence for the kernel fix.

A methodological tension to keep in view: the autosuspend fix *prevents* the stall, and
the watchdog can only be tested if a stall *happens*. If prevention succeeds completely,
the result is a working laptop and zero evidence for the patch — reproduction may
require temporarily re-enabling autosuspend.

---

## Phase 9 — The first real hang, and the claim it broke (07:24 – 07:30)

The user reproduced the failure by hand, manipulating a headset. It was the first hang
with the watchdog armed, verbose logging on, and an HCI trace running — and it tested the
single proposition everything else rested on.

**The watchdog worked.** Detected at 3 timeouts in 20 seconds; intervened 33 seconds
before the first USB-level failure. Not too slow.

**The USB reset failed.** The controller did not recover and left the bus 123 seconds
after the first timeout.

```
07:24:45  first HCI command timeout
07:25:05  watchdog intervened                 (+20 s)
07:25:23  usb 3-3: reset ... device number 2  (+38 s)
07:25:38  device descriptor read/64, -110     (+53 s)   <- stage 2 begins
07:26:48  USB disconnect                      (+123 s)
```

`btusb_qca_cmd_timeout()` calls `usb_queue_reset_device()` — the same operation, via the
same kernel path, that had just failed. **So the proposed patch would most likely not
have prevented this hang.** The finding that the device is unmatched by btusb's quirks
table still stands, verified three ways; what collapsed was the claimed *benefit* of
fixing it. Corrected in README, the bug report and the fix proposal, which now
distinguish "no handler is installed" (established) from "installing one would help"
(not established, and contradicted once).

Two further assumptions fell in the same session:

- **Stage 1 lasted 53 seconds, not ~6 hours.** The earlier figure measured how long an
  *untouched* controller stayed enumerated while idle — not how long it stays
  recoverable. Conflating those was a mistake, and it made the failure look far more
  leisurely than it is.
- **The trigger is not A2DP-specific.** The capture — which began one second after the
  first timeout — shows hundreds of `SCO Data TX` packets (HFP voice), then
  `Start Discovery` returning `Authentication Failed (0x05)`, a `Disconnect`, and
  `Set Powered: Disabled`. The common factor is an audio stream torn down while active.
  That `Authentication Failed` status also appears in the original logs, and now reads as
  a symptom of the stalling controller rather than a real authentication problem.

Every piece of instrumentation built in Phase 7 earned its place here: the verbose
watchdog showed `1/3 → 2/3 → 3/3` then the intervention; cooldown suppression logging
distinguished "ignored the next 14 timeouts" from "rate-limited"; and only the HCI
capture revealed the SCO detail. `bt-incident` and `bt-postmortem` were written during
this phase, after collecting the incident by hand made it obvious they should exist.

---

## Phase 10 — The early reset works (2026-08-10 18:56 → 08-11 00:21)

`BT_EARLY=1` was armed after the previous phase, watching bluetoothd for audio-teardown
failures instead of waiting for the kernel's `tx timeout`. Several reboots later —
including time spent in Windows — a 5 h 21 m boot with 145 audio/profile events produced
the result:

```
EARLY intervention: 2 audio-teardown failure(s) in 90s — resetting BEFORE any HCI timeout.
  EARLY recovery SUCCEEDED
```

**Zero `tx timeout` events for the entire boot.** The reset did not merely recover the
controller after a stall — it stopped the stall reaching the state `cmd_timeout` watches
for. That hook would never have fired.

Together with Phase 9 this gives a controlled pair on the same hardware, same trigger,
same operation (`USBDEVFS_RESET`), differing only in *when*:

| Reset issued | Result |
|---|---|
| 20 s after the first HCI timeout — where `cmd_timeout` acts | ❌ chip left the bus, cold power-off |
| before any HCI timeout, on the bluetoothd signal | ✅ recovered |

**So the headline finding changed.** It is no longer "a device ID is missing from
btusb". It is: *there is a window in which this controller is recoverable, it closes
before the first HCI command times out, and no kernel hook fires inside it.* The signal
that opens it lives at the bluetoothd/AVDTP layer, which may be exactly why.

The missing device ID is still real and still worth fixing — it is just **correct but
insufficient**, and presenting it as the fix would have misled maintainers. The bug
report was rewritten around the timing boundary, with the device ID demoted to finding 1
of 2.

Discipline note: this is stated as a hypothesis with evidence, not a result. **n = 1 in
each direction**, the two hangs may not have been equally severe, and the cooldown
suppressed three further early interventions whose necessity is unknown.

Two tooling bugs surfaced while writing this up, both of the same shape — counters that
matched only the old code path:

- `bt-incident` reported `wd_interventions=0` beside `wd_recovered=1`, because it counted
  the string `intervening` (late mode) and missed `EARLY intervention`.
- `bt-postmortem` had the same blind spot, and would have printed the late-mode verdict
  for an early-mode recovery.

`bt-status` was written this phase, after a third "check what we have by now" request was
answered with yet another ad-hoc command block. It reports **usage alongside failures**,
because "no hang" is meaningless if Bluetooth was never exercised — the trap that boots
-3, -2 and -1 would otherwise have set.

---

## Phase 11 — A second failure path, with no early warning (2026-08-11 06:06)

Provoked deliberately, this time by **repeated connect/disconnect cycles and mode
changes** rather than a mid-stream audio teardown. The result contradicted part of
Phase 10:

```
06:06:25  first HCI command timeout       <- the failure starts here
06:06:36  watchdog intervened     (+11 s)
06:07:09  first USB-level failure (+45 s)
06:08:19  device left the bus    (+115 s)
06:08:38  first EARLY signal     (+133 s) <- arrives two minutes too late
```

`BT_EARLY` could not have helped: bluetoothd gave no warning until long after the
controller was gone. **There are at least two distinct failure paths**, and watching
bluetoothd only covers the teardown-triggered one.

What the incident *strengthened* is the core claim. The reset here was issued **+11 s**
after the first timeout — about as fast as a log-driven watchdog can react — and still
failed. Every reset after the first HCI timeout has now failed, three for three, while
the only reset issued before one succeeded. The recoverable window closes at or before
the moment `hdev->cmd_timeout` becomes eligible to fire.

### The tooling reported the opposite of reality

Both diagnostic tools said the controller was fine while it was off the bus:

- **`bt-postmortem` mixed two incidents.** `grep -m1` over an 11-hour boot picked up the
  previous evening's *successful* recovery and printed `RECOVERED VIA EARLY INTERVENTION`
  with a delta of **−40065 s**. It now clusters timeouts into incidents (gap > 600 s),
  analyses only the most recent, and scopes every timestamp and count to that window.
- **`bt-status` had the same masking flaw** — cumulative per-boot counters meant one
  early success made the whole boot look healthy.

Both now check live state — is there an `hci` node, is the device on the bus — *before*
interpreting any counter. A tool that confidently reports success during a failure is
worse than no tool, and this is the second time in the project that aggregate counting
produced a confidently wrong answer.

---

## Phase 12 — The window can be 7 seconds wide (2026-08-11 19:39)

Reproduced after a cold power-off, with "a few manipulations". This time the
early-warning window **existed** — and the watchdog still missed it, for a reason that
was purely a tuning choice:

```
19:39:48  early signal: avdtp.c:cancel_request() Abort
          early window: 1/2 in last 90s     <- threshold was 2; never reached
19:39:55  first HCI command timeout          (+7 s)
19:40:28  watchdog intervened (LATE)        (+33 s)  -> reset failed
19:42:11  device left the bus              (+136 s)
```

Exactly one usable signal, seven seconds ahead, against a threshold of two.

Lead times measured so far: **−52 s**, enough-for-two, **none at all (+133 s)**, **−7 s**.
A threshold of 2 is unusable against a 7-second window carrying one signal.

`BT_EARLY_THRESHOLD` default lowered from 2 to **1**. The precision data supports it —
`cancel_request() Abort` 4/4, `Suspend` 2/2, `avdtp_connect_cb` 5/5 occurrences fell in
boots that hung — but the cost is real and was accepted deliberately: a false positive
now resets a working controller and drops live connections. The alternative is a
guaranteed power-off, which is worse.

The core claim is unchanged and slightly stronger: **four for four**, every reset after
the first HCI timeout has failed (+11 s, +20 s, +33 s, and the original). What this adds
is a bound on the window — as little as **7 seconds** — which constrains how slow *any*
recovery mechanism can be, a kernel hook included.

---

## Phase 13 — Threshold 1 armed, and no signal arrived (2026-08-11 19:51)

The first test of `BT_EARLY_THRESHOLD=1` never happened: the controller hung **two
minutes into a freshly power-cycled boot**, with light use and **zero** early signals.
bluetoothd logged nothing but routine startup before the stall.

```
19:49     cold boot; healthy and verified responding at 19:50
19:51:20  first HCI command timeout      <- no precursor of any kind
19:51:36  watchdog intervened  (+16 s)   -> reset failed
19:53:19  device left the bus (+119 s)
```

That makes **two of five** instrumented hangs with no usable early warning. `BT_EARLY`
is not a general mitigation — it covers roughly the audio-teardown subset.

What the incident does do is push the central result close to unambiguous:

> **Five for five**, a reset issued after the first HCI timeout has failed — at +11 s,
> +16 s, +20 s, +20 s and +33 s. A factor of three in latency, no difference in outcome,
> and every one of those resets landed inside the 45–66 s window in which the device
> still answered USB.

Stage 1 has now been measured at 45, 49, 53 and 66 seconds. The reset is never late in
wall-clock terms. It is late in *state* terms: whatever the controller loses, it has
already lost by the time it misses its first command.

### Honest status of the workaround

- the early trigger recovered the controller **once**
- it could not act in two of five incidents
- the late trigger has **never** succeeded

For a user, the hang still happens and still needs a power-off. The project's value has
shifted decisively from the workaround to the characterisation.

---

## Phase 14 — A methodological correction (2026-08-11)

The operator disclosed that the reproductions were **not a controlled procedure**:
Bluetooth actions were ad-hoc and essentially arbitrary — connecting, disconnecting,
toggling modes, starting and interrupting audio — with no fixed sequence and no record
of the exact steps.

This matters, because several claims had been written as though the inputs were known.

**Corrected in README, bug report, fix proposal and evidence/README:**

- Trigger attributions ("provoked by a mid-stream teardown", "by connect/disconnect and
  mode changes") are **inferences read backwards out of bluetoothd's logs**, not
  descriptions of a script that was followed.
- The "two distinct failure paths" framing was overstated. What was actually observed is
  **two distinct log signatures**. Whether they are different mechanisms — or the same
  mechanism reached by different unrecorded inputs — is not established.
- The incidents are **not matched pairs**, so differences between them cannot carry the
  weight of a controlled comparison.
- The bug report's `Reproducer` section became "What provokes it (approximate)", since
  no deterministic reproducer exists.

**What survives untouched**, because none of it depends on knowing the trigger — all of
it describes the controller's *response*:

- the device is matched by no entry in btusb's quirks table (source and binary)
- 287 command timeouts across 34 boots, zero reset attempts
- **five for five, every reset after the first HCI timeout failed** (+11 s … +33 s)
- stage 1 measured at 45–66 s in every instrumented case

That distinction — between what the operator did (unknown) and how the controller
responded (measured) — is what keeps the central finding intact. It was worth stating
before a maintainer inferred a rigour that was not there.

---

## Phase 15 — "It works on Windows", and a non-sequitur exposed (2026-08-11)

The operator pushed back on the suggestion that the QCA9377 is simply a weak part to be
replaced, with an argument that settles it: **the same silicon in the same laptop never
faults under Windows**, and the same behaviour has recurred across several laptops over
years. If the chip can run indefinitely under one OS, the hardware is not the
explanation.

That forced a re-reading of our own evidence, and exposed a bad inference.

`BTUSB_QCA_ROME` installs **two** things: the `cmd_timeout` reset handler, *and*
`btusb_setup_qca()`, which downloads `rampatch_usb_*.bin` and `nvm_usb_*.bin` to the
controller. Phases 9–13 disproved the value of the first — five for five, a reset after
the first HCI timeout fails. **The project then concluded the patch would not help. That
does not follow.** The second was never tested. One is recovery; the other is prevention.

"No QCA firmware ever loaded" had been sitting in the evidence since the second hour,
recorded as *corroboration that the device is unmatched*. Nobody asked the next question:
**what is the controller running instead?** Its factory ROM firmware — on every Linux
boot, for the life of the machine. Windows loads Qualcomm's patch, which is most of what
the vendor driver package is.

So the two operating systems are not running the same firmware on the same silicon, and
the stall may be a ROM-firmware defect the rampatch fixes. Written up in
`docs/firmware-hypothesis.md`; the bug report now carries a do-not-submit banner until
this resolves.

Also newly reported, and the most useful reproduction data so far: **failure rate is
device-dependent.** A Sennheiser headset provokes the hang almost immediately; a Lenovo
one runs for hours or days. That is the first controlled variable this investigation has
had, after fifteen phases of arbitrary activity.

The methodological decision, at the operator's insistence and correctly: **collect data
before changing code.** Read the firmware identifiers under both OSes, enable driver
dynamic debug, compare the two headsets — all zero-risk — and only then consider building
a patched module.

---

## Phase 16 — External review: the kernel mechanism was documented wrong (2026-08-11)

A reviewer reading the repository against current upstream source found that the whole
project had been describing the wrong mechanism, and that the error had propagated into
its central conclusion.

**What the repository claimed:** `BTUSB_QCA_ROME` installs
`hdev->cmd_timeout = btusb_qca_cmd_timeout`, which waits for **five consecutive** command
timeouts before resetting.

**What v7.0 actually does** — verified verbatim from `net/bluetooth/hci_core.c`:

```c
static void hci_cmd_timeout(struct work_struct *work)
{
	...
	bt_dev_err(hdev, "command 0x%4.4x tx timeout", opcode);
	hci_cmd_sync_cancel_sync(hdev, ETIMEDOUT);
	...
	if (hdev->reset)
		hdev->reset(hdev);
	...
}
```

No counter, no threshold. And `btusb` installs `hdev->reset = btusb_qca_reset`, not a
`cmd_timeout` handler. Confirmed independently against the shipped binary by a new tool,
`tools/bt-verify-kernel-mechanism`:

```
btusb_qca_cmd_timeout  absent
btusb_qca_reset        PRESENT
```

### Why this mattered so much

Every recovery experiment fired a userspace reset **+11 s to +33 s** after the first
timeout. Under the real mechanism a patched kernel resets at **+0 s**, in the same call
frame that emits the log line the watchdog reacts to.

> **The five failed late resets never tested the patch.** They tested a reset eleven or
> more seconds late. Given the window closes sharply, that difference may be decisive.

So the conclusion "adding the device ID would not have helped" was wrong — and the ID is
interesting again for **two independent reasons**: firmware initialisation (prevention)
and immediate reset (recovery).

The irony is worth recording: Phase 15 corrected one reasoning error while carrying
another one forward inside the correction.

### Other corrections from the same review

- `USBDEVFS_RESET` and `usb_queue_reset_device()` were described as "the same operation
  through the same kernel path". Too strong — the former goes via `proc_resetdevice()` →
  `usb_reset_device()`, the latter queues a reset on the interface. Same machinery,
  different timing and context; a useful proxy, not an equivalent.
- The cross-vendor claim ("not specific to this chip or vendor", "the underlying fault
  has been open since 2019 across vendors") overstated causation from a shared symptom.
  `command tx timeout` is an endpoint symptom, like "disk I/O timeout". Reworded to
  *same failure phenotype, useful prior art*.
- Investigation-plan A1 was called "decisive". Differing HCI/LMP version fields would be
  strong evidence of differing firmware state, but would not establish causation, and
  equal fields would not prove identical binary firmware. Downgraded, with a note that
  `btusb_setup_qca()`'s own ROM-version query is the more direct probe.

### And a better experiment

The reviewer proposed splitting the build in two, which is sharper than what was planned:

- **A: reset only** — install `hdev->reset`, no firmware setup
- **B: full `BTUSB_QCA_ROME`** — reset callback *and* `btusb_setup_qca()`

A fixing it means immediate recovery was the missing piece; A hanging but B fixing it
means firmware initialisation is the cause; both hanging points before the first timeout.
And B refusing to probe is itself informative, since the QCA setup path queries the
controller's ROM version before deciding to load firmware.

Adopted in `fix-proposal.md` §5a. Also noted: `qca_read_soc_version` and the ROM-version
strings are **absent** from the shipped `btusb.ko`, which is worth understanding before
assuming the firmware path would engage.

### Verification discipline

The reviewer explicitly asked not to be treated as the sole source of truth, and was
taken at their word: every claim was checked against upstream source and against this
machine's own binary before the repository was changed.

---

## Phase 17 — Second review pass: the A/B experiment could not have isolated anything

The same reviewer re-read the repository against current upstream source
after the Phase-16 corrections landed, and found one substantive design flaw plus several
factual errors. All verified locally before acting.

### The design flaw: `BTUSB_QCA_ROME` is six behaviours, not two

The A/B pair adopted in Phase 16 assumed the flag means "reset callback + firmware setup".
It does not. `btusb_probe()` installs:

```c
data->setup_on_usb  = btusb_setup_qca;
hdev->shutdown      = btusb_shutdown_qca;
hdev->set_bdaddr    = btusb_set_bdaddr_ath3012;
hdev->reset         = btusb_qca_reset;
HCI_QUIRK_SIMULTANEOUS_DISCOVERY;
btusb_check_needs_reset_resume(intf);
```

So the planned inference — *"A hangs, B fixes it → firmware is the cause"* — was invalid.
It would only have licensed *"something in the QCA ROME path fixes it"*. A cure, not a
cause.

Replaced with a four-step ladder (`fix-proposal.md` §5a): **A** reset only, **B** reset +
`setup_on_usb`, **C** full `BTUSB_QCA_ROME`, **D** production candidate adding
`BTUSB_WIDEBAND_SPEECH`. WBS is deliberately held back to D, because it changes advertised
HFP wideband capability and the reproducer is built on audio profile and mode transitions —
introducing it earlier would confound the thing being measured.

### My `qca_read_soc_version` concern was a red herring

Phase 16 flagged that symbol as absent from `btusb.ko` and suggested it was "worth
understanding before assuming the firmware path would engage". It lives in `btqca.c`,
built as a **separate `btqca.ko`** under `CONFIG_BT_QCA` — verified: the module is right
there in `/lib/modules/.../bluetooth/`. `btusb_setup_qca()` has its own independent USB
mechanism (`QCA_GET_TARGET_VERSION` → `qca_devices_table` → `QCA_CHECK_STATUS`). The
concern was groundless and has been removed.

Related: `strings btusb.ko` was also used to look for "ROM version" labels. Those are C
comments; they never survive compilation. Both checks are gone from
`tools/bt-verify-kernel-mechanism`.

### `13d3:3563` is MediaTek, not a QCA comparator

The "neighbouring IDs" evidence listed `3491`, `3496`, `3501` and `3563` together.
Verified against upstream v7.0: the first three are
`BTUSB_QCA_ROME | BTUSB_WIDEBAND_SPEECH`; **`3563` is `BTUSB_MEDIATEK`**. It has been
removed from the argument and is now cited for the opposite point — `13d3` is IMC
Networks, an ODM shipping modules around several vendors' silicon, so numerical proximity
alone proves nothing about a device's family.

### "Refuses to probe" was the wrong description

`setup_on_usb` is not run during USB probe. `btusb_open()` calls it when the HCI device is
opened, before HCI URBs start. If `btusb_setup_qca()` finds an unsupported ROM version and
returns `-ENODEV`, the USB device stays bound to `btusb` and it is *HCI open/setup* that
fails. Reworded — the distinction matters when reading logs that clearly show a successful
probe.

### Stale mechanism text still contradicting the correction

Phase 16 did not purge everything. `fix-proposal.md` still described
`hdev->cmd_timeout = btusb_qca_cmd_timeout` and "5 consecutive timeouts", still expected
`Multiple cmd timeouts seen. Resetting usb device.` in its validation section, and the
README still said "threshold is 3 rather than the kernel's 5". A maintainer would have
met the corrected mechanism at the top and the disproven one five minutes later. Purged.

### Two more over-claims softened

- *"the controller runs factory ROM firmware on every boot"* → what is established is
  that **no rampatch/NVM download happens through that path**. What state the firmware is
  actually in is exactly what build B's version queries would reveal.
- *"`errors:0` means USB is perfectly healthy"* → **no errors in those HCI counters**.
  USB health is established separately, from USB-level evidence.

### One useful instrumentation note

`btusb_qca_reset()` has two paths: toggle a `bt_en` GPIO if present, else fall back to
`btusb_reset()` → `usb_queue_reset_device()`. Build A must record **which** ran —
`Reset qca device via bt_en gpio` or `Resetting usb device.` — because that determines
whether it is even comparable to the earlier `USBDEVFS_RESET` attempts.

### Standing lesson

Two review passes have now found errors that invalidated conclusions, both times in the
mechanism rather than the measurements. The measurements have held up throughout; the
model built on top of them has not. Read the source, then reason.

---

## Recurring lessons

- **Measure before capping.** `MemoryMax=64M` and the 15-minute metrics interval were
  both guesses that turned out wrong on contact with reality.
- **A verifier must check every form it claims to cover.** The sanitiser's false
  all-clear was more dangerous than having no verifier at all.
- **`grep -c` prints 0 and exits 1.** Cost two separate bugs in one session.
- **Timestamps must mean what the comparison needs.** Twice a plausible-looking
  timestamp (`-n1`, unit mtime) silently corrupted the before/after split.
- **The premise deserves the same scrutiny as the conclusion.** The root cause was right,
  but the first evidence offered for it (`modinfo`) could not support it.
- **A confident diagnosis is not a validated fix.** The missing device ID was real and
  verified three ways. The inference that adding it would help was neither — and the
  first direct test contradicted it.
- **Check what a number actually measures.** "Stage 1 lasts 6 hours" was true of an idle,
  untouched controller and false of a recoverable window. The same figure, two different
  quantities.
- **A failed experiment is a direction, not a dead end.** The late reset failing was the
  most useful result of the project: it reframed the question from *"which device ID is
  missing?"* to *"when does the recoverable window close?"* — and that question had a
  better answer.
- **Report usage next to failures.** Three consecutive clean boots meant nothing, because
  Bluetooth had barely been used. A metric that cannot distinguish "it worked" from "it
  was never tried" invites exactly the wrong conclusion.
- **Scope an analysis to one incident.** Aggregating a whole boot let an evening success
  mask a morning failure, twice, in two different tools. Always check live state before
  interpreting a counter.
- **One reproduction is one failure path.** The early-warning window looked general after
  a single success; a differently-provoked hang had no such window at all. Vary the
  trigger before generalising.
- **Kernel work is hostile to reasoning from names.** `cmd_timeout`,
  `qca_read_soc_version`, "ROME quirk", "USB reset" — each is descriptive enough that a
  plausible mental model forms automatically, and ten lines of real source then destroy
  it. The rule that would have prevented both review findings, applied mechanically:
  > whenever an inference depends on *"function X probably does Y"* — **read X**;
  > whenever it depends on *"flag X probably enables Y"* — **enumerate every branch
  > that tests X**.
- **A flag is not its headline behaviour.** `BTUSB_QCA_ROME` reads like "QCA quirks" but
  installs six separate things. An experiment that toggles it isolates nothing; it takes
  one build per behaviour to attribute a cause.
- **Absence in a binary proves nothing until you know where the symbol lives.**
  `qca_read_soc_version` is in a different module; C comments never survive compilation.
  Two "findings" evaporated on that basis.
- **Read the mechanism from source before reasoning about it.** Fifteen phases were built
  on a remembered API (`hdev->cmd_timeout`, five-timeout threshold) that v7.0 does not
  use. One `grep` of the shipped module would have caught it on day one, and the error
  silently invalidated the project's headline conclusion.
- **A correction can carry a second error forward.** Phase 15 fixed the recovery/
  prevention conflation while still assuming the wrong timeout mechanism — so the
  "corrected" conclusion was also wrong.
- **Distinguish phenotype from cause.** `command tx timeout` is an endpoint symptom;
  shared symptoms across vendors are prior art, not evidence of a shared root cause.
- **Disproving one mechanism does not disprove the change that carries it.** Adding the
  device ID does two things; five phases were spent refuting one of them, and the
  conclusion "the patch would not help" was drawn without testing the other.
- **"It works on the other OS" is decisive evidence about the hardware.** It was
  mentioned early and under-weighted for fifteen phases, during which the investigation
  drifted toward blaming the chip.
- **Know whether the input was controlled before comparing outputs.** Five incidents were
  written up as though their triggers were known, when they were reconstructed from logs
  of unrecorded, arbitrary activity. Claims about the *controller's response* survived;
  claims about *which trigger causes which behaviour* did not.

---

## Phase 18 — reconstruct the session from logs, not from memory

The operator returned from a Windows session, re-paired the headset there, and came back
to Linux to find the device would not connect. The recovery attempt — forget the device,
re-pair, power-cycle the headset — ended with the headset appearing as *hands-free /
mono* rather than as a stereo audio device, and the controller died shortly after.

The account was necessarily approximate: nobody types a log while debugging. The
operator's suggestion was to stop relying on recollection and **reconstruct the sequence
from the logs themselves** — the factual record, with timestamps. That produced
`tools/bt-actions`.

**What the reconstruction found immediately.** Opening the GNOME Bluetooth settings panel
is followed, within 0.06–10 s, by an HCI command-pipeline desync
(`unexpected event for opcode 0x2005`, `HCI_LE_Set_Random_Address`), which then repeats at
an **exact 16.0 s cadence** for as long as the panel stays open — runs of 228, 487 and
2480 repeats were recorded. This holds on every boot examined. After months of
"it hangs eventually", this is the project's first *deterministic, seconds-to-reproduce*
misbehaviour, and it explains the original reported symptom — "the ring is not rolling in
the Bluetooth settings" — as the scanning cycle that drives it.

**And what kept it honest.** The obvious next step was to call it the cause. Instead
`tools/bt-boot-stats` cross-tabulated the signature against the hang over all 34 boots:

|  | hung | did not hang |
|---|---|---|
| desync present | 16 | **8** |
| desync absent | **2** | 8 |

Eight boots carried the signature and never hung — one with 6250 occurrences across 45
hours. Two hung with none. Both false positives and false negatives: a **companion
symptom, not a cause**, and it must be offered upstream as exactly that.

**The measurement that reshaped the fix.** This incident contained the first EARLY reset
ever captured — the watchdog fired 134 s *before* any HCI timeout. It worked, in the
narrow sense: the device re-enumerated and the HCI stack re-registered 315 ms later. Then
the same desync recurred **107 ms after that**, and the controller hung completely 132 s
later and left the bus.

*[Note, 2026-11-16: "the first EARLY reset ever captured" conflicts with Phase 10 above, titled
"The early reset works" (2026-08-10 18:56 to 08-11 00:21). The exhibit for this incident, `EX-004`,
is a window of 2026-08-12 00:09:20 to 00:14:30, after Phase 10's, so "the first EARLY reset ever
captured" is wrong for it; it is the first early reset followed by a recurrence and a hang, if
Phase 10's did not recur (not checked here).]*

**⚠️ This paragraph originally overreached and has been corrected.** What it first said was
that "a reset callback alone would not have prevented this hang", and that firmware reload
was therefore "the one remaining untested variable". Both claims are withdrawn. The
corrected reading follows; the reasoning error is dissected below because it is the third
instance of one species.

What the early reset licenses, exactly:

> A USB reset at 00:09:37 did not permanently prevent a *different* failure from
> developing 133 s later.

What it does **not** license:

> A USB reset at 00:11:50 — the first HCI command timeout — would have failed to recover
> the controller.

Those are different experiments, and Build A is the second one. `hdev->reset` is reached
from the command-timeout path; it fires at **+0 s**, synchronously with the log line. The
watchdog's reset landed 133 s *earlier*, at a moment when no timeout had occurred and
`hdev->reset` would not have been called at all. **Build A remains untested and stays in
the ladder.**

**A wrong aside, corrected.** While making the above correction, the claim was made that
v6.12's `btusb_reset()` — which opens `if (hdev->reset) { hdev->reset(hdev); return; }` —
"would recurse for a QCA device". It would not. v6.12 has QCA ROME table entries but
installs `hdev->cmd_timeout = btusb_qca_cmd_timeout`, and **nothing in v6.12's `btusb.c`
assigns `hdev->reset` at all** — the only occurrences are that read. So the delegation
never fired for any btusb device and there was no QCA recursion path. The accurate
statement is: *v6.12's `btusb_reset()` contained a delegation that would be recursive if a
reset callback re-entered it; QCA ROME did not use such a callback there. v7.0 removes the
delegation and adds the QCA reset callback.*

This is the fourth instance of the same species, made **while correcting the third** — a
code path inferred from a structure without checking whether the assignment that would
activate it exists. Reading the function was not enough; the rule needs the second half:
whenever an inference depends on *"this callback would be X"* — **grep for the assignment**.

The mechanism verification does hold, and is worth keeping. Read from v7.0 source:
`hci_cmd_timeout()` calls `hdev->reset(hdev)`; for a `BTUSB_QCA_ROME` device that is
`btusb_qca_reset()`, which with no `bt_en` GPIO falls through to `btusb_reset()` and
`usb_queue_reset_device(data->intf)`. `btusb_driver` defines no `.pre_reset` or
`.post_reset`, so USB core unbinds and rebinds the interface around the reset — which is
precisely the stack disappearance and re-registration the log shows. So the watchdog's
`USBDEVFS_RESET` is a sound proxy for the **kind** of reset Build A requests. It is not a
proxy for **when** Build A requests it, and this project has already demonstrated that
timing is decisive: five late resets failed and one early one succeeded.

Corrected conclusion: *the successful early reset shows that a USB reset does not
permanently eliminate the controller's tendency to fail — after recovering, it entered the
fatal failure again. That raises the QCA initialisation/firmware hypothesis from a
footnote to a strong prevention candidate. It does not eliminate first-timeout recovery,
because that point remains unoccupied by any experiment.*

**How the error was made.** The chain was: reset → desync returns 107 ms later → eventual
hang → therefore reset-only cannot work. That chain runs entirely through the desync — and
this same phase had just established, with 8 false positives and 2 false negatives, that
the desync is neither necessary nor sufficient for the hang. The argument quietly promoted
the desync back to a causal marker in the paragraph immediately after demoting it. Worse,
the resulting claim contradicted `docs/fix-proposal.md`, which had it right and was left
untouched — so the repository asserted both readings at once for one commit.

**Evidence discipline.** At the operator's suggestion, factual material for the bug report
is now captured as numbered **exhibits** (`evidence/exhibits/`, `tools/bt-exhibit`), each
carrying its claim, the exact extraction command, that command's verbatim output, and the
relevance. The tool runs the command and writes both in one pass — a maintainer cannot
verify a summary, but can re-run a command, and that only means something if the command
shown provably produced the output shown. Hand-pasting the two separately lets them drift.

### Lessons added

- **Reconstruct the session from logs before writing down what happened.** The operator's
  account had the *shape* right and the *order* wrong; the logs had both. Anything
  destined for a bug report should be derived from the record, not from recall.
- **A signature that is dramatic in a failing run may be present in every passing one.**
  Cross-tabulate against non-failures before believing any correlation. The desync looked
  like the answer for about ten minutes.
- **A deterministic minor bug beats a random major one, for reporting purposes.** A
  maintainer can reproduce the panel-triggered desync in seconds; nobody can reproduce
  "it hangs after several hours".
- **An intervention at time T tells you nothing about the same intervention at time T+133s
  — least of all in a bug you have already shown to be timing-sensitive.** The early reset
  was read as a test of Build A. It is not; Build A fires at the first HCI timeout, which
  had not happened yet. A proxy for the *kind* of operation is not a proxy for its
  *position in time*.
- **A demoted marker cannot be used in the very next argument.** Having proved the desync
  is neither necessary nor sufficient for the hang, the next paragraph used "the desync
  came back" as evidence that the hang was inevitable. If a signal is not causal, it
  cannot carry a causal inference three sentences later.
- **Check a new conclusion against the documents that already disagree with it.**
  `docs/fix-proposal.md` stated the correct position throughout and was never consulted
  while `HISTORY.md` was being written to contradict it. A contradiction inside one
  repository is cheaper to find than one found by a maintainer.
- **A document is not corrected until its residues are.** `fix-proposal.md` still carried
  text from at least three superseded models of the bug — `13d3:3563` cited as a QCA
  neighbour, "carries factory ROM firmware forever", `BTUSB_WIDEBAND_SPEECH` listed as one
  of the things `BTUSB_QCA_ROME` installs, `btusb_setup_qca()` failing "during probe", and
  a claim that dropping WBS "isolates the recovery behaviour". Each had been corrected
  *somewhere else* in the repository, which is what made them invisible: the correction
  felt done. Corrections must be applied by grepping the whole tree for the wrong claim,
  not by writing the right one in the nearest paragraph.
- **A statistic from uncontrolled use is not a baseline.** The decision tree opened with
  "stock fails (established: 13 of 34 boots)" while A4 simultaneously said no quantified
  reproducer exists. Both were in the same document. An observational incidence rate and a
  controlled failure rate under a fixed protocol are different numbers and only one can be
  a denominator.
- **Scope discipline is part of the evidence.** §7 proposed a default `hdev->reset` for all
  unmatched Bluetooth devices as "cheap and carries little risk" — an assertion about every
  controller Linux supports, drawn from one device. It is now explicitly excluded from the
  first submission. A three-line device-ID fix with strong evidence should not be carried
  into review alongside a core-behaviour change with none.
- **The interval between a successful recovery and the next failure is the most
  informative window available, and it has never been instrumented.** 00:09:38 to 00:11:50:
  the controller was demonstrably *not* poisoned at the start of it and demonstrably dead
  at the end. With `usbmon`, `bluetoothd -d` and 214 dynamic-debug sites now live, the next
  reproduction can show what crosses that gap — which is more informative than watching the
  death again.
- **Timestamps must carry their date.** Sorting a merged timeline on time-of-day silently
  reordered a session that straddled midnight, hiding the first hour. This is the third
  distinct timestamp bug in the project.
- **Check the units of a fraction.** `journalctl` prints microseconds; treating them as
  milliseconds inflated every computed cadence by 1000× and briefly produced "every 340
  seconds" for events 0.34 s apart.

### Phase 18a — the logging upgrade that destroyed evidence

Acting on the operator's question about whether enough logging was enabled, four sources
were added: kernel dynamic debug on `btusb`/`hci_core`/`hci_sync`/`hci_conn` (214 sites,
deliberately excluding the 364 per-packet sites in `hci_event.c` and `l2cap_core.c`, which
would flood the log *and* perturb the timing being measured), `bluetoothd -d`, a `usbmon`
pcap capture of the USB transport, and a raised journal size cap.

The journal drop-in also set `MaxRetentionSec=1month`, intended as a generous bound. It is
not a bound. journald applied it on restart and permanently deleted every boot before
2026-07-12 — **34 boots of hang history reduced to 18**, in a change whose sole purpose was
to retain more. The files are gone; there is no recovery.

The dataset survived only because `EX-003` had been generated nine minutes earlier and
contains the full 34-boot table inline. The exhibit has been annotated to say it is no
longer re-runnable, since it now makes a claim the machine can no longer reproduce.

- **A size cap and an age cap are opposite instructions.** `SystemMaxUse` discards
  oldest-first *only when the cap is reached*. `MaxRetentionSec` discards *immediately and
  unconditionally* on the next restart. Reaching for both because each sounds like a limit
  is how a retention increase becomes a deletion.
- **Verify what a config change did, not just that it applied.** The journal shrinking from
  770 MB to 416 MB was visible in the very next command; it was noticed only because the
  disk-usage figure happened to be printed. A change intended to grow storage should have
  been checked by counting boots before and after.
- **Evidence captured is evidence kept; evidence regenerable is evidence at risk.** The
  exhibit convention was adopted an hour before it saved this dataset. Anything that
  matters should be captured now, not left as a command to re-run later — the machine
  it runs against is the thing under investigation, and it changes.

---

## Phase 19 — the SCO path, and three hypotheses killed in one night

Dynamic debug from boot made it possible, for the first time, to name the command in
flight when the controller stopped answering. Two failures were captured, and they say
different things.

**Failure 1 (05:00:16).** `HCI_Setup_Synchronous_Connection` (0x0428, the SCO/eSCO link
setup for HFP) was submitted 36 ms after the A2DP transport went idle, was never answered,
and timed out 2.169 s later. It was the only 0x0428 in that entire boot. Recorded as
`EX-006`, `EX-007`.

**Failure 2 (06:26:25).** The same command was answered **within 2 ms**. The link reached
`handle 0x0003`, btusb switched the USB alternate setting (`Looking for Alt no :6 / :3`),
and the link came up cleanly. What went unanswered was the **Disconnect (0x0406)** tearing
it down seven seconds later. Recorded as `EX-009`.

So the constant across both is **not an opcode**. Setup went unanswered once, teardown the
other time. What they share is SCO link handling and the USB alternate-setting switch btusb
performs to obtain isochronous bandwidth — the same path that produces the
`setting interface failed (110)` line recurring since the earliest logs. The target moved
from "a specific HCI command" to **the SCO/isochronous path in btusb**.

**And a third measurement that constrains the mechanism.** At the moment HCI stopped
answering, every URB was completing with status 0; the first non-zero URB status came
**31.4 s later** and descriptor-read failures later still (`EX-008`). The onset is not a
transport wedge. The device keeps servicing USB while refusing to answer HCI, and the USB
collapse is downstream. Stated narrowly — and the narrow form is the defensible one — this
rules out **USB transport failure as the immediate cause of the first HCI timeout**. It does
not exonerate the USB side entirely: an alternate-setting transition is a configuration
action rather than ordinary traffic, and could still leave the controller in the state that
later stops answering.

### Three hypotheses killed

Each looked compelling, and each died to the same test — *how often does the antecedent
occur without the consequent?*

| Hypothesis | Killed by |
|---|---|
| The 16.0 s desync causes the hang | 8 boots had it and never hung; 2 hung without it |
| Playback stopping triggers the hang | Transport reached IDLE ≥5 times in one boot, no SCO setup followed |
| GNOME Settings being the active client triggers it | 15 client entries and two panel opens in that same boot, still nothing |

### Lessons added

- **The same reasoning error four times means the rule was never mechanised.** Every one
  was a temporal adjacency promoted to a causal claim. Noticing the pattern did not stop
  it; only building the 2×2 into `bt-trial` did, so the question is asked automatically
  rather than remembered.
- **A trial must record the stimulus, not only the outcome.** A 20-minute survival that
  never provoked SCO setup was indistinguishable in the results file from a survival that
  did. Those are different rows of the table and the difference is the whole experiment.
- **Check what a count measures before narrating it.** "Audio flowed for 7 seconds" was
  written from the gap between setup and teardown; the packet count says 11 packets in
  30 ms, then silence. SCO at 8 kHz carries hundreds per second. The seven seconds were
  seven seconds of *nothing* — a different fact, and possibly a more interesting one.
- **A verifier derived by hand will drift; derive it from the thing it verifies.**
  `bt-verify-install` reported "running system matches the checkout" over a hand-written
  list that had gone six tools stale — a false all-clear, worse than no check. Both its
  artefact list and its unit list are now parsed from `install.sh`. On the first run of the
  fixed version it immediately found a genuinely drifted binary.
- **Log verbosity has a cost that must itself be measured.** Enabling per-packet debug
  produced 1.56 M kernel lines in 16 minutes — 5.8 GB/h, enough to exhaust the journal cap
  in under three hours and rotate away the evidence it existed to preserve. "File" was the
  wrong granularity: volume tracks a call site's position in the data path, not which file
  it lives in.

---

## Phase 20 — the instrumentation fails, three ways

A session with the Lenovo earbuds produced the most informative result so far and then
demonstrated that the apparatus could not record it.

**The result.** Three synchronous-link setups were issued and the controller survived all
three. That fills the cell of the 2×2 that had been empty and **refutes the simplest
reading of the two failures**: SCO setup alone does not hang this controller.

| | hung | survived |
|---|---|---|
| SCO setup requested | 2 | **3** |
| no SCO setup | 0 | several |

Whatever distinguishes the fatal cases must therefore be in the *parameters* of the
request — voice setting, packet type, maximum latency, retransmission effort — which exist
only in the btsnoop capture and never in the kernel log.

**Failure 1: the captures were gone.** `btmon` had aborted **67 times** in that boot
(`BT-4`), and the retained files covering the relevant window had been rotated away. BT-4
stopped being a nuisance the moment it destroyed the only copy of the data the
investigation now depends on.

**Failure 2: a retention fix that never took effect.** `bin/bt-trace`'s `KEEP` default had
been raised 30 → 400 days earlier, and `changes-applied.md` recorded it as done. But
`bt-trace.service` sets `BT_TRACE_KEEP=30` explicitly, silently overriding the default. The
service kept 30 files the entire time while the documentation claimed 400. **Changing a
default is worthless when the caller sets the variable**, and the documentation asserted a
state that was never true.

**Failure 3: no trial was ever open.** The structured SCO fields added to `bt-trial` — which
exist precisely to record whether the stimulus was applied — captured nothing on all three
occasions a hang occurred, because opening a trial required the operator to type a command.
The operator pointed out why that could never work: Bluetooth starts with the system and
begins scanning before anyone can reach a terminal, and the environment holds discoverable
devices that cannot be switched off. A manually opened trial had already missed the window.

### What was built in response

- `bin/bt-capture` — a decode-free HCI capture. The crash is in btmon's *decoder*, so this
  reads raw frames from the kernel monitor socket and writes btsnoop without parsing any of
  them. Verified readable by `btmon -r`. Runs alongside btmon rather than replacing it.
- `tools/bt-sco` — pairs each setup request with its completion and prints decoded
  parameters, the comparison that now matters.
- `tools/bt-logvolume` — answers "what is filling the log" as a tool rather than a
  retyped pipeline.
- `bt-trial-auto.service` — **every boot is a trial**, opened before `bluetooth.service`,
  closed by the watchdog on a hang or by systemd at shutdown.

### Lessons added

- **A fix to a default is not a fix if the caller overrides it.** Verify the value in
  effect, not the value in the source. The same evidence was lost twice, and the second
  loss happened under a documented "fix".
- **Instrumentation that requires a human to arm it will be unarmed when it matters.**
  Three hangs, three times no trial open. The apparatus must default to recording.
- **A diagnostic tool's own bugs are load-bearing.** `BT-4` was filed as a low-priority
  annoyance in a tool nobody was investigating; it then became the sole reason a finding
  could not be pursued. Bugs in the measuring instrument outrank bugs of equal size
  elsewhere.
- **Record what the experiment measures, not what it was hoped to measure.** Auto-opened
  trials record `survived`, never `ok`, because they say only that the machine did not
  hang — not that any protocol was carried out. The denominator they build is
  observational and is labelled that way in the code, the README and the register.

---

## What actually changed, in method rather than findings

Two shifts did more for this investigation than any single measurement.

### Negative evidence became first-class data

For most of this project, observations that failed to reproduce the bug were treated as
wasted runs. They are the opposite: they are the only thing that kills a hypothesis.

| Observation | Formerly | Now |
|---|---|---|
| 3 synchronous setups survived | an unhelpful session | the control group — proves setup is not sufficient |
| 8 boots with the desync, no hang | noise | destroys the desync-causes-it hypothesis |
| 5 IDLE transitions, no SCO | nothing happened | refutes the playback-stop trigger |
| GNOME Settings active, no SCO | nothing happened | refutes the settings-panel trigger |

Every hypothesis this project has killed died to a *non-event*. The 2×2 in `bt-trial` and
the cross-tab in `bt-boot-stats` exist because counting non-events had to stop depending on
anyone remembering to.

### The instrumentation stopped requiring a human

While trials had to be armed by hand, the probability of observing a failure was entangled
with whether anyone had armed the instrumentation — and rare failures are precisely the ones
that arrive when nobody is watching. Three hangs occurred with no trial open. That is
selection bias by construction, not bad luck.

Auto-trials remove the human from the arming path, so ordinary use generates observations.

<!-- REVIEWED-KEEP 2026-08-15T1752Z §1.2: the lesson->invariant loop described
     below (2x2 into bt-trial, awk -f grep into run-tests, provenance from unit
     names) is the repository's most transferable practice. Future lessons
     should keep landing as machinery, not only as prose in this file. -->
### And corrections belong in the machinery, not in the notes

The repeated failure of this project was converting temporal adjacency into cause. Writing
that down as a lesson did not stop it happening a fourth time. What stopped it was building
the check into the tools: `bt-trial` now asks "was the stimulus applied?" automatically, and
`bt-sco --window` shows the surrounding path rather than the isolated fields, because

> **Compare paths, not fields.**

With synchronous audio the variables are structurally entangled — mSBC implies eSCO implies
a packet type implies an alternate setting implies a teardown path — so a five-row dataset
can manufacture extremely persuasive nonsense from a single field comparison. A note saying
"be careful" would be forgotten in the excitement of the next failure. A tool that presents
the path instead of the field changes what is seen in the first place.

---

## Phase 21 — the instrument finds the instrument's bug, then nearly fools everyone

Two capture paths now record the same HCI stream: `bt-trace` (btmon, decoding as it writes)
and `bt-capture` (raw frames, never parsed). That redundancy was built for crash tolerance
and turned out to be a **discovery mechanism**.

**`bt-capdiff` compares them.** On its first run the decode-free path was found to hold an
HCI exchange that btmon had lost one second before each of its restarts. That pointed
straight at the trigger, and BT-4 went from *"aborts ~70 times per boot for unknown
reasons"* to a one-line reproducer:

```console
$ hciconfig hci0 name        # one btmon abort, every time
```

Triangulated rather than assumed — and the first explanation was wrong:

| Probe | HCI command? | Socket | Aborts |
|---|---|---|---|
| `hciconfig hci0 name` | yes | raw HCI | 3/3 |
| `hciconfig hci0 version` | yes | raw HCI | 3/3 |
| `hciconfig hci0` | no, ioctl only | raw HCI | 0/3 |
| `bluetoothctl show` | yes, via MGMT | D-Bus | 0/3 |

So neither a specific opcode nor merely opening the socket: a **command/response exchange
on a raw HCI socket**, observed by the monitor.

**And this project's own probes cause most of the aborts.** `bt-state` and
`bt-health-snapshot` use `hciconfig <dev> name` as a liveness check. The monitoring was
continuously crashing the capture it depends on. The probe is kept — it is a genuine
end-to-end test, and an MGMT alternative could report "alive" from cached daemon state
while HCI is wedged — but it is now recorded as a **known measurement perturbation** rather
than assumed inert.

### The near-miss that matters most

Recording the probe as an intervention meant asking whether failures cluster near probes.
`bt-phase` normalises each failure by the probe gap containing it. First run:

```
mean phase 0.084   (0.5 expected under independence)
6 of 8 failures inside the first 10% of their gap
```

That is the sort of number that becomes a working theory. It was **outcome-dependent
sampling**: a udev rule fires the same probe on bluetooth and USB add/remove — exactly the
events a failing controller generates — so probes cluster around incidents *because the
incident causes them*. The tell was in the gap lengths, 2.7 s and 6.8 s, against a
15-minute timer.

The statistic was computed correctly. The tool's warning fired as designed. **The input was
invalid.**

### Lessons added

- **An exposure denominator must be built from events whose timing is independent of the
  outcome, its precursors, and ideally any shared cause.** "Not caused by the outcome" is
  not sufficient: a probe triggered by audio activity would share an ancestor with
  synchronous-link transitions and manufacture clustering without any reverse causation at
  all.
- **Both boundaries of an interval are part of the denominator.** Excluding endogenous
  probes as *antecedents* is not enough; an outcome-triggered *closing* boundary still lets
  the event choose the interval it is measured inside.
- **Record why a measurement event exists, not only when.** Provenance now comes from unit
  name — `bt-health-snapshot.service` (timer, exogenous) versus
  `bt-health-snapshot-event.service` (udev, endogenous) — instead of being guessed from
  inter-probe spacing.
- **A tool that cannot verify its own preconditions should refuse, not report.** Provenance
  exists only for data recorded after the split, so older boots would present as entirely
  exogenous. `bt-phase` now checks the claim against the known timer period and refuses when
  it fails, because a clean-looking number from a contaminated baseline is worse than no
  number.
- **Absence of evidence is not evidence of independence.** After correction one event
  remained placeable. What vanished was the dramatic *evidence for* clustering — not a
  demonstration that none exists.
- **Disagreement between observers is a fact about the instruments, not a verdict on which
  is right.** btmon was convicted only through additional structure: a restart in its own
  log, the chronology, an intact second path, and finally a deterministic reproducer.

---

## Phase 22 — a repository review finds the prose ahead of the machinery

An external review read the repository at `fd24995` rather than the reports about it, and
found that **the documented discipline was not enforced by the code**. The prose said the
phase analysis was "restricted to exogenous timer-driven probes"; the implementation kept
probes 600 seconds apart and called that exogeneity. Spacing is not provenance. That is the
lesson of `EX-012` failing to be implemented inside the tool written to teach it.

Nine further defects followed from reading the code rather than the summaries:

| | Defect | Consequence |
|---|---|---|
| `bt-phase` | counted timeout **lines**, not incidents | one hang emits a burst; n was inflated and the events were not independent. Validated: **8 lines were 7 incidents** |
| `bt-phase` | timestamps ignored year and month; boots concatenated | a "probe gap" could span a reboot |
| `bt-trial` | no `trial_type` column | an observational hang and a controlled hang pooled into one failure rate — corrupting the exact gate A/B/C/D depends on |
| `bt-trial` | paired the *first* SCO setup with the *first* timeout | with ten profile switches those can be unrelated events |
| `bt-trial` | `sco-params.txt` unscoped and single-path | a trial's "parameters" could contain other boots' requests, read only from the capture path known to lose them |
| `bt-trial` | probe count presented as all interventions | its own `hci_alive()` and every `bt-state` call are uncounted; it is a lower bound |
| `bt-sco` | `--window` discarded the date | a window near midnight splices unrelated days — in the tool built to compare *paths* |
| `bt-capdiff` | claimed "independent" captures | they share the kernel monitor socket and the offline decoder |
| all metrics | `grep -c "intervening"` | misses `EARLY intervention:` entirely — every early intervention has been absent from the metrics since `BT_EARLY` existed. Six call sites |

### Lessons added

- **Review the artefact, not the account of it.** Every one of these was invisible in the
  commit messages, which described the intended behaviour accurately. The gap was between
  intent and implementation, and only reading the implementation could find it.
- **A tool that teaches a lesson must obey it.** `bt-phase` existed to prevent an
  invalid denominator and built one.
- **When a comparison will not come clean, stop tuning it.** `bt-capdiff` still reports
  ~1400 unmatched records after excluding per-attach bookkeeping. The temptation is to keep
  excluding categories until the number looks right; that is fitting the instrument to the
  desired answer. It now refuses to give a verdict and states the three known reasons two
  recordings of one stream legitimately differ.
- **Raising precision can expose a defect that coarseness was hiding.** Comparing capture
  paths on `HH:MM:SS` looked plausible. Comparing on full timestamps revealed the two paths
  do not share a clock at all — `bt-capture` stamps at userspace receive time, btmon at
  kernel time. That is now documented at the point the timestamp is written.

---

## Phase 23 — a fix that silently disabled itself

A second repository review found five defects. Four were straightforward; the fifth was a
**false agreement**, and repairing it produced the most instructive bug in the project.

**The reported defect.** `bt-capdiff`'s matcher asked, for each record, "is there ANY
counterpart with this descriptor within tolerance?" — without consuming the match. Two
records could both claim the same single counterpart, both directions report zero
unmatched, and the tool announce that the paths agree while the multiplicity was 2 to 1.
It could only ever manufacture agreement, never the conservative refusal, but agreement is
the one verdict the tool exists to give.

**The repair, and its own defect.** Matching was made consumptive, and the civil-date
arithmetic — which three tools had grown separate, subtly different copies of — was shared
as `tools/lib/timestamp.awk`, loaded with `awk -f`. Verifying with `BT_CAPDIFF_TOL=0`,
which cannot possibly match anything, reported:

```
only in btmon        0   (no match within 0s)
only in decode-free  0   (no match within 0s)
```

`awk -f lib.awk 'program' input` **does not run `'program'`**. With `-f` present awk takes
the program only from the `-f` files and treats the positional string as an *input
filename*. No error, no output. The matcher never ran; the output files were created empty
by a later `touch`; and `bt-capdiff` reported perfect agreement between paths differing by
278 records. The same trap had silently disabled both of `bt-trial`'s interval
computations.

**Why the test did not catch it.** `tests/run-tests` extracted a *copy* of the matcher and
ran it with `-f`. The copy worked. The shipped invocation loaded nothing. The test also
contained a case — "1-against-1 matches cleanly" — that passed *vacuously* with no program
loaded at all; only the 2-against-1 case had the power to fail.

### Lessons added

- **A shared-library refactor can disable the thing it refactors.** Nothing about
  `awk -f lib.awk 'program'` looks wrong, it passes every syntax check, and it fails
  silently. `tests/run-tests` now greps for the pattern across all tools.
- **Test the artefact the tool actually runs, not a copy of it.** Extracting logic into a
  fixture tests the extraction. The capdiff test now drives `tools/lib/capdiff-match.awk`
  directly, which is the file the tool loads.
- **A test that cannot fail is not a test.** "1-against-1 matches cleanly" asserts zero
  unmatched, which an empty program satisfies perfectly. Every assertion needs a fixture on
  which the wrong behaviour produces the wrong answer.
- **Verify a fix with an input that must break it.** The consumptive matcher looked correct
  and the counts looked plausible. Setting the tolerance to zero — where everything must
  mismatch — is what exposed that no matching was happening at all.
- **A schema change breaks positional access somewhere you did not look.** Adding
  `trial_type` shifted `build` from field 2 to field 3. The report was guarded by
  header-name lookup; `next_trial_no` was not, and would have restarted trial numbering at
  1 and overwritten an existing trial directory. A later review found a *third* consumer
  still reading `$5` for outcome — and that block additionally contained an awk syntax
  error, so it had never executed at all. The rule is now enforced by permuting the header
  in a fixture and requiring the report to be byte-identical.

### The drift detector is an alarm, not a proof

Reviewed and found half-wired: it counted `install.sh` and `uninstall.sh` as code but
excluded them from the timestamp comparison, so a change to either was *described* as a
code change in the warning while being unable to raise it. `etc/`, `tests/` and `devtools/`
were watched by neither — though a udev rule under `etc/` can change measurement
provenance, which is exactly what `EX-012` turned on.

One path list now serves both, and the test suite asserts there is only one. But two limits
are inherent and are now stated in the source:

- it compares timestamps, so it can establish *"code changed after docs"* and never the
  converse — an unrelated documentation edit clears the condition without documenting
  anything;
- documentation can be current in one place and stale in another. At `1990a45` the README
  opened with the correct cautious framing while its Status table still named a triggering
  command that had already been refuted. The detector said nothing, correctly.

### No single mechanism makes a repository trustworthy

The sequence of this project's own quality work reads:

> understand what the code should do → write comments saying so → write tests proving
> specific invariants → make validation run them → warn when implementation and record
> move apart

And after all of it, a separate report block still violated a schema rule implemented
correctly thirty lines above. That is not a failure of the approach; it is the shape of the
answer. Trust comes from **overlapping checks that fail differently**:

| Check | Catches |
|---|---|
| exhibits carrying their own extraction command | reasoning that outran the evidence |
| a second capture path | acquisition loss |
| `tests/run-tests` | algorithms that compute the wrong thing |
| adversarial fixtures (2-vs-1, tolerance zero) | tests that cannot fail |
| external repository review | integration — code that never runs, prose ahead of machinery |
| documentation-drift warning | the written record falling behind |

Each is weak alone. So far most serious defects here have been caught by one mechanism
rather than several — and often not the one that seemed designed for them. That is a
description of where the coverage currently is, not a property to be proud of: the goal is
for a future defect to be caught by **more than one** independent check, because that is
what makes a miss unlikely rather than lucky.

### Correctness has layers, and a check at one does not establish the next

The dead cross-tab is the clearest case this project has produced:

1. the file contained the correct methodological comment;
2. one report block implemented it;
3. another violated it with `$5`;
4. that violation did not matter at runtime —
5. because the whole block was an awk parse error;
6. which did not make the parent command fail;
7. so the report looked fine while omitting an entire section;
8. and a permutation test now catches both the omission and the positional read.

Reading upward: **algorithm → implementation → invocation → execution → interpretation**,
with **host-language representation** underneath all of it — correct awk becomes invalid
shell simply by being embedded badly, which an apostrophe in a comment demonstrated.

Two invariants follow, and they are separate:

- **semantic** — fields are addressed by meaning, not position. Enforced by permuting the
  header and requiring byte-identical output.
- **execution** — the analysis actually ran. Enforced by making every evidence-producing
  command fatal to its caller, and tested by removing the program and by breaking it.
- **admissibility** — the input can justify the calculation. Resolving columns by name is
  only half a guarantee: if a required name is *absent*, awk turns the lookup into field 0
  and computes plausible nonsense while exiting successfully. A missing `outcome` made the
  SCO cross-tab classify every row as survived. Required columns are now a precondition,
  unrecognised `outcome` values are fatal rather than folded into "not hung", and `END` is
  guarded — awk runs it even after `exit`, so a naive refusal prints the very table it is
  refusing to stand behind, and the table is what a human reads.

The endpoint that follows: **a trustworthy analysis does not merely prove that its program
ran; it proves the program received data from which its claimed result is defined.**

`bt-trial` deliberately does not use `set -e`: it probes things allowed to fail, and
errexit's semantics are treacherous. So the analysis commands are made explicitly fatal
instead, which is narrower and does not depend on shell subtleties.

### When a constraint must be remembered, change the representation

The apostrophe incident produced a comment saying *"this comment cannot contain an
apostrophe"*. That is a fragile constraint documented rather than removed. The report
programs now live in `tools/lib/*.awk`, which ends the class outright:

| | Inline shell string | File |
|---|---|---|
| comment punctuation | can terminate the program | irrelevant |
| syntax checking | impossible | `repo-validate` parses every `.awk` |
| exit status | swallowed by the enclosing command | directly observable |
| what tests exercise | a copy | the file production loads |

The same move had already paid off for `capdiff-match.awk`. Doing it once and not
generalising is how the second instance survived.

## Phase 24 — the first uncensored baseline, and the pattern that nearly erased it

The machine was cold-booted into experiment mode — no watchdog, no health probes, USB
autosuspend restored to `Y`, radio `power/control=auto` — and driven to failure. This is
the first observation in the project's history where nothing of ours intervened between
the stimulus and the outcome.

What the journal holds for that trial:

```
05:14:16.715  hci0 opcode 0x0428 plen 17          SCO/eSCO setup
05:14:30.461  Bluetooth: hci0: command 0x0406 tx timeout
05:14:35.710  Bluetooth: hci0: setting interface failed (110)
```

13.746 s from synchronous-link setup to the first unanswered command; five command
timeouts in all; **no `USB disconnect` for the remaining 4 m 48 s of the boot.**

`bt-trial` recorded it as `bt1_status=not_observed`, `timeouts=0`.

### The defect

`hci_cmd_timeout()` names the opcode whenever it has one. The classifier grepped for the
literal `command tx timeout`, which the kernel emits only when it cannot. Across the 23
retained boots *(retention rolls — the denominator was 34 before the Phase-18a deletion,
18 just after, and shrinks as boots age out; each phase's count is correct at its own
date and none should be "corrected" into agreement with another)*:

| pattern | matches | what it is |
|---|---:|---|
| `command tx timeout` | 8 | the rare unnamed form — what the code looked for |
| `command 0x…… tx timeout` | 165 | the normal form — invisible to it |
| `link tx timeout` | 7 | ACL supervision, a different layer |
| `tx timeout` | 180 | all three, conflated |

The shipped pattern found 8 of 173 real command timeouts: a 95% undercount. Seven other
tools used the bare form and therefore over-counted by folding in the link timeouts. Ten
call sites across nine files, each with its own literal, disagreeing in both directions
against the same journal.

### Why the trial was still recorded as a failure

Because the two axes have independent sources. `bt1_status` reads the journal;
`trial_result` reads the controller through `hci_alive()`. The journal axis said
`not_observed` while the controller axis said `failed`, and a controller cannot be both
untroubled and dead. The contradiction is what exposed the pattern.

A single-outcome schema — the design this project started with — would have written
`survived` and been believed. **The two-axis ontology was introduced to keep intervention
from being scored as recovery; it turned out to also be an error detector, because two
independent measurements of the same object can disagree and one measurement cannot.**

### Why the repetition was policed instead of removed

The obvious fix is one shared definition. These ten call sites ship to three directories
and two run from udev, so a shared file buys a load-order problem in exchange for the
duplication. The literal stays duplicated and `tests/run-tests` now rejects any
grep-family call in `tools/`, `bin/` or `devtools/` that spells it differently. The
constraint is enforced where it can be enforced cheaply rather than designed away
expensively — the opposite call from the `.awk` extraction one phase earlier, and for the
opposite reason.

### A test suite that only passed while the hardware was healthy

Fixing the pattern turned four lifecycle invariants red — for an unrelated reason.
`hci_alive()` reads the live device tree, so every `ok` closure in the tests had been
asserting against whatever the machine's real controller was doing. With the radio dead
— the exact state the project exists to study — all four reclassified to `failed`.

They had been passing because the controller happened to be up when they were written.
`bt-trial` now takes its sysfs root from `BT_SYSFS_USB`, and the tests supply a fabricated
device and their own `hciconfig`. The verdict is an input.

**A test suite that cannot run while the fault is present cannot report on the fault.**

### What is now believed, and what is not

Believed: with no watchdog, the controller reached stage 1 and stayed there — enumerated,
no USB-level error at all — for **4331.99 s, one hour twelve minutes** (`EX-016`). Every
previously documented progression to stage 2 within 45–66 s had one of our resets in
between. This window had none and showed no progression.

The observation is **right-censored, by us**. `install.sh --apply` was run to deploy the
pattern fix above; it reloads btusb, and the only USB-layer line in the entire 72 minutes
is that unload. Everything after — descriptor read errors, `device not accepting address`,
`USB disconnect` — followed our own action.

The mode guard in `install.sh` had asked the right question and got the right answer: the
tools being installed were passive. It was guarding the treatment and not the *installer*,
which resets the device regardless of what it carries. Corrected: the force path now
detects a boot that has already logged an HCI timeout and warns that continuing ends a
stage-1 measurement.

**A guard that checks what is being delivered will not notice what the delivery does.**

Not believed yet: that the reset *causes* the progression to stage 2. n=1, censored, and
the alternative — that stage 2 arrives on its own after some interval longer than 72
minutes — is not excluded. The trial that tests it is a boot left strictly alone until
the device leaves the bus or the operator stops.

## Phase 25 — the instrument was the measurement

Phase 24 closed on a single striking observation: one boot, 72 minutes in stage 1, no
progression, censored by our own `install.sh`. `bt-stage2` was written to ask the same
question of the whole retained journal — 3,283,493 kernel lines, 22 boots — because one
observation is an anecdote and the tool to check the rest did not exist.

**Fourteen boots reached stage 1. Zero progressed to stage 2 uncensored.**

Nine were ended by one of our resets. Five by shutdown. The project has never once
watched this controller leave the USB bus on its own. [Qualified later: "our reset" was
inferred from the absence of a recognised preceding bus error, not from positive provenance, so
the 9/5 split awaits re-capture; `docs/issues.md`, BT-1.]

| first HCI timeout | window | ended by |
|---|---:|---|
| 2026-07-25 03:25 | 5 h 33 m | shutdown |
| 2026-08-09 20:20 | **6 h 26 m** | our reset |
| 2026-08-10 07:24 | 37.75 s | our reset |
| 2026-08-11 06:06 | 29.30 s | our reset |
| 2026-08-12 06:26 | 121.65 s | our reset |
| 2026-08-13 05:14 | **1 h 12 m** | our btusb unload |

(Eight further rows in `EX-018`.)

### The 45–66 s was our own latency

The short windows cluster at 29–121 s because that is how fast the watchdog reacts. The
two boots where nothing fired promptly ran 1 h 12 m and 6 h 26 m — enumerated, no USB
error, throughout both. The figure quoted for months as the fault's timing was a property
of `bt-hang-watchdog`.

This is outcome-dependent sampling arriving through a door the project had already locked
twice. `bt-phase` was built because probes fired by the controller's own failure events
cannot bound an exposure interval. The five-levels table has an entry for it. And the
watchdog — the most obviously outcome-triggered thing on the machine, whose entire purpose
is to act when the controller fails — sat outside that analysis because it was categorised
as *treatment*, not as *measurement*.

**Nothing that acts on the subject is outside the measurement.** A recovery mechanism is an
observer with a hand on the apparatus, and its reaction time is a sampling rule.

### Every rule this project has, restated

The three defects of Phase 24 and 25 are one defect at three altitudes:

| | the filter | the finding |
|---|---|---|
| **grep** | `command tx timeout` | matched 8 of 173 events; a clean zero read as *nothing happened* |
| **test suite** | `hci_alive()` on the live radio | passed only while the hardware was healthy |
| **watchdog** | reset on failure | ended every stage-1 window before it could be observed |

Each is an instrument that stops the thing it is measuring, or fails to see it, in a way
that produces a plausible number rather than an error. None announced itself. Each was
found by a contradiction between two independent views — journal against controller,
short windows against long ones — and none would have been found by looking harder at
either view alone.

### What is now true of BT-1

Stage 1 is established: the controller stops answering HCI during synchronous-audio link
transitions, while remaining USB-enumerated.

Stage 2 is **unresolved**. Not refuted — fourteen censored observations exclude nothing
beyond their own durations, and the longest says only that stage 1 can last at least six
and a half hours. But the sequence "HCI dies, then USB dies" has never been observed
without us in the middle of it.

### And BT-3 is no longer pointed in a known direction

The missing `13d3:3503` quirk installs `hdev->reset`, which `hci_cmd_timeout()` calls on
the **first** timeout. The argument for it was: no reset callback, therefore the controller
eventually disappears. The last step is gone. Supplying the callback would make the kernel
do automatically, on the first timeout, the thing we currently do by hand — and the thing
we do by hand is the only event ever observed to precede a stage-2 collapse.

That does not make the patch harmful. `EX-004` — an early reset *did* recover the
controller — supports the opposite reading, that a prompt reset is a genuine fix and our
hand-issued ones were simply late. The honest statement is that the sign of the effect is
unmeasured, and that build B cannot be scored until untreated stage 1 has a baseline.

**The project spent months trying to find what causes the failure. It has just discovered
it did not know what the failure is.**

### Postscript: the sweep that was supposed to be repo-wide

The `grep -q` fix above shipped with an invariant scanning `tools bin devtools` — a
hand-written list. A reviewer checked the commit and found `install.sh` still holding two
instances, one of them the `failed_this_boot` guard whose only purpose is to stop a btusb
reload from destroying a stage-1 observation. Against a journal of millions of lines — the
size at which the producer is certainly still writing when `grep -q` exits — that guard
would have reported *safe to reload* in exactly the state it exists to protect.

So the defect was not the six pipelines. It was the fourth hand-written path list in this
repository:

| where | the list | what it missed |
|---|---|---|
| `bt-verify-install` | installed artefacts | six tools, reported as a clean system |
| `repo-validate` | knowledge paths, twice | count and timestamp could disagree |
| `run-tests` | `tools bin devtools` | `install.sh`, twice over |

Each was corrected by deriving the set instead: from `install.sh`'s own calls, from one
shared array, and now from every git-tracked file carrying a shell shebang — 42 of them,
against the three directories named before.

**A list that must be remembered will eventually not be.** The rule this repository keeps
rediscovering is that the enumeration is the bug, not the entries.

## Phase 26 — half an hour of nothing, and twelve seconds of something

The machine was cold-booted into the frozen baseline — stock kernel, watchdog off, probes
off, Ubuntu power defaults, tooling deployed and verified in sync — and the operator used
Bluetooth normally. Switching the headset from A2DP to hands-free killed the controller.

It was not the first action of the session, and that matters for reproduction. `bt-actions`
recovers the preceding exposure from the journal — the Settings panel opened at 20:30:25, a
quick-settings Bluetooth OFF at 20:30:30 and ON at 20:30:36, profiles reconnecting, audio
playing and stopping. The controller answered normally throughout, up to and including
20:32:19. Whoever reproduces this should expect to warm it up, not to kill it on the first
switch.

```
20:32:14.329  hci0 opcode 0x0428 plen 17          the profile switch
20:32:21.903  command 0x0406 tx timeout           7.574 s later, no answer
              ┃
              ┃   30 m 36 s   not one USB-layer line. no intervention of any kind.
              ┃
21:02:58      operator opened the Bluetooth settings panel
21:03:23      name hci0 blocked 1                 rfkill toggle OFF
              ┃   12.8 s
21:03:35.809  usb 3-3: reset full-speed USB device   first USB event of the window
21:04:50      device not accepting address 2, error -62 — gone
```

### What this settles, and what it does not

`EX-018` established that no uncensored progression to USB loss had ever been observed —
fourteen windows, every one ended by an intervention or a shutdown before any USB event.
The objection to reading anything into that was fair: absence of the observation is not
evidence about what the observation would have shown.

This window answers the objection in the only way it can be answered. **Half an hour of
untreated stage 1 produced nothing at all** — no reset, no bus error, no disconnect, not a
single line at the USB layer — and the collapse began **12.8 seconds** after the first
thing to touch the device.

It does not prove causation. The reset at 21:03:35 carries no origin in the log, and
`bt-stage2` classifies it `unknown-reset`, which is correct. What it does is retire the
45–66 s figure completely: that number is now **24× smaller** [corrected 2026-11-12: 1836 s
against 45–66 s is 28× to 41×] than an untreated window
that showed no progression whatever, and it was always our watchdog's reaction time
wearing the fault's clothes.

Across fifteen windows, a USB collapse has never begun before something touched the
controller. That is not a proof; it is the continued absence of the counterexample.

### The trigger is now operator-attributable

The operator reported switching to hands-free and the log agrees: `0x0428` — Setup
Synchronous Connection — at the moment described, with the teardown unanswered 7.6 s
later. Identical in shape to `EX-016` (`0x0428` → `0x0406 tx timeout`, 13.7 s). For an
upstream report, *"switch A2DP→HFP and it dies, here is the trace"* is a different class of
claim from a timing correlation.

### Two defects the observation found in our own instruments

**`bt-window` reported `✓ no intervention` after the toggle.** It was written during this
window to report on it, and its intervention scan covered watchdog markers, btusb unloads
and USB resets — not rfkill, not operator actions. A window that had just been intervened
upon read as clean, and kept reading clean after the device left the bus. The scan now
counts tooling and operator interventions separately and names which occurred.

**A stage-2 trial excluded itself from its own statistics.** `env_fingerprint` reads
`power/control` from the device's sysfs directory; when the controller leaves the bus that
directory is gone and the field reads `?`. The endpoint comparison saw `power=auto` →
`power=?` as a treatment change and prefixed the row `CHANGED:` — which excludes it from
every rate. So a trial was dropped from the failure statistics **because** it reached
stage 2, and the trials that mattered most were the ones being discarded. A treatment is
what a trial RAN UNDER; a field becoming unreadable at close is a fact about the device's
presence, already recorded in `usb_present`.

Both are the house pattern: an instrument whose silence reads as a finding. The first was
introduced *during* the observation it was built to watch.

## Phase 27 — a second headset, a second reset, and the instruments still wrong the same way

Two days that produced the project's decisive evidence and, alongside it, four more
defects in the tools measuring it — every one an instance of a shape already named here.

### The evidence

**A different headset.** Every instrumented failure until now was the Sennheiser Momentum 4,
the device the protocol was written around. On 2026-08-15 the operator provoked it with
Lenovo earbuds:

```
21:02:15.017  hci0 opcode 0x0428 plen 17        Setup Synchronous Connection
21:02:15.050  Looking for Alt no :6 / :3        USB alt-setting switch
21:02:31.230  command 0x0406 tx timeout         unanswered, 16.2 s later
21:02:36.671  setting interface failed (110)
```

Identical signature, different peripheral. A reviewer's first objection to a
Sennheiser-only record was always going to be peripheral specificity, and that objection is
now answered with data rather than argument. The claim moves from *this headset breaks my
adapter* to **synchronous-link setup breaks this adapter**.

The SCO-to-timeout interval across four instrumented instances is **7.6–16.2 s** — a
distribution, not a constant. Quoting a single figure is how the 45–66 s error was made.

**A second controlled reset, at a wildly different window age.**

| | untreated before reset | reset → USB disconnect |
|---|---:|---:|
| `EX-023` | 12107 s (3 h 22 m) | **11.2 s** |
| 2026-08-15 | 613 s (10 m) | **85.6 s** |

Both killed the device. That was the open question for `BT-3`: whether the reset is lethal
only to a long-stale controller. It is not. The *outcome* is invariant; the *duration* is
not — the second took four kernel reset attempts with descriptor-read errors between them
before the bus gave up. Any report must say **seconds to minutes**, never a constant.

**And a fourth untreated window, censored the cleanest way yet:** 8883.7 s (2 h 28 m) with
zero USB-layer lines and zero interventions, ended by an ordinary shutdown rather than by
anything touching the device. Four windows now — 12107 s, 8884 s, 4332 s, 1837 s — all
showing no progression while untouched. *[Note, 2026-11-16: the 1837 s is `EX-021`'s window,
which its own exhibit gives as 1836.465 s (1836.5 s, 30 m 36 s); the 1836 s above (Phase 26) and
this 1837 s are the same number rounded two ways. `EX-025` and `EX-029` also say 1837 s.]*

### The instruments, wrong in the same direction four more times

**The perturbation detectors matched our own log strings, not the kernel's.** Both
`bt-trial` and `bt-window` decided whether a window was disturbed by grepping
`Resetting usb device` — which is `bt-hang-watchdog`'s message. The kernel writes
`usb 3-3: reset full-speed USB device number 2 using xhci_hcd`. So both were blind to a raw
`USBDEVFS_RESET`: the operation the controlled tests use, the one
`usb_queue_reset_device()` performs, and the one `BT-3`'s proposed quirk would have the
kernel issue on every first timeout.

`bt-window` carried the opposite error beside it, counting `RFKILL event … op 1` — bluetoothd
*observing* the switch disappear during teardown — as an operator action. **The two
cancelled**, so a window reported CENSORED for entirely the wrong reason. Two errors that
cancel are worse than one that doesn't, because nothing prompts anyone to look.

**Two of three evidence rows were wrong.** Auditing `results.tsv` against the journal found
rows 2 and 3 recording `perturbed=none` for windows containing four kernel resets each.
Censored windows entering the record as clean observations — two thirds of the file. The
rows were left as written and the defect recorded in `BL-04`, on the same principle that
left `EX-023`'s row missing rather than reconstructed.

**`bt-trial-audit` was built so that audit is re-runnable rather than remembered**, and its
load-bearing decision is that it does *not* share `bt-trial`'s detectors. An audit built on
the same regex can only agree with itself; importing the pattern would have confirmed all
three rows as correct. Independent detectors reached the same answer, and resolved a boot
by containment where the hand count had miscounted backwards.

**Journal cost scales with the span traversed, not the lines matched.** Three instances in
one day. `bt-window` timed out at the moment a window became interesting — five scans, two
unbounded — and was fixed by counting from the fault forward. The audit then took 7 m 22 s,
and `--grep` server-side filtering barely helped, because filtering removes formatting, not
traversal. The real cost was a setup loop running `tail -1` over every retained boot:
`tail` cannot know it has the last line until the stream ends, so it read every boot end to
end before a single row was examined. Removing it: **7 m 22 s → 2.136 s**, same conclusions.

The measurement that pinned it was `sys > user` — kernel-side reading and decompression
rather than userspace matching. The reading was right and the location was wrong; the cost
was in setup, not in the window reads, which had been bounded all along. **A wrong comment
was what hid it** — the loop carried a note claiming `-n 1` made the read cheap, and `-n 1`
was never passed. A comment that answers the question which would have found the bug is
worse than no comment.

### Two system binaries destroyed, and the rule that came out of it

Fixing a test that could not achieve "tool absent" — `PATH="$STUB:/usr/bin"` where
`hciconfig` lives in `/usr/bin` — a symlink farm was built over a directory the surrounding
test code then wrote into. `>` and `cp` write **through** a symlink. Three binaries went:

| binary | became |
|---|---|
| `/usr/bin/timeout` | 37 bytes, `exec /usr/bin/timeout "$@"` — infinite recursion |
| `/usr/bin/systemctl` | 71-byte stub |
| `/usr/bin/btmgmt` | 67-byte stub |

The recursion is why the suite appeared to hang; it was wedged, not slow. All three were
restored from packages. Neither half was wrong alone: the stub write created an ordinary
file in a plain directory, and the farm linked into a directory nothing wrote to. **The
composition was fatal.** So the rule is not "don't name stubs after real binaries", which is
unenforceable, but **a directory is either linked into or written into, never both** — now
structural, with farms and stubs in separate directories.

### What the pattern has become

Every defect in this phase is the same statement in a different costume: **a control
that holds where the code is developed and not where it runs.** The staging guard lived in
the test rather than the tool, so it protected every run except a human's. The farm was
safe on a container with no bluez and fatal on a machine with real binaries. The journal
tools were correct on fixtures where span and match count are both tiny.

Six such defects surfaced in a week, and every one needed this host. That is the argument
for verifying here — and equally the argument for a throwaway VM that reproduces the
*configuration* without carrying the experiment. With one refinement earned this week: the
VM must also be **loaded**, because one of the six was a race the container always won.

---

## Phase 28 — thirteen hours of nothing, and the tool that spoiled the ending

The strongest evidence this project has produced arrived because nobody was looking at the
machine, and the same two days exposed our own instrumentation as a source of intervention
rather than a witness to it.

### The evidence

**Thirteen hours untouched.** On 2026-08-16 at 21:42:44 the controller stopped answering
HCI. It was found the next morning by a stopped spinner in the GNOME Bluetooth panel:

```
21:42:44.918919  command 0x041f tx timeout          fault
                 47338.1 s — 303 command timeouts
                 0 USB-layer lines.  0 interventions.
10:51:43         name hci0 blocked 1                shutdown begins
```

**47338.1 s — 13 h 8 m 58 s — is 3.9× the previous ceiling** (`EX-029`). Both zeroes are
counted extractions, not summaries. Every earlier long window ended in something we or the
operator did, which was the standing objection to all of them; this one ended because
someone needed the laptop. The unattended interval is the one thing the record could not
manufacture. The retired "45–66 s to USB collapse" is now wrong by three orders of
magnitude.

**A stage 2 that was not ours.** On 2026-08-16 at 15:37 someone at the laptop pressed the
Bluetooth button, then pressed it again when nothing happened. The account was half wrong
in a way only the journal could settle: the controller had stopped answering **6.092 s
before** the button was touched, in the familiar `0x0428` signature. What followed the
*unblock* was a USB reset — and the watchdog was inactive, disabled, **not installed**, with
no journal entries. `btusb_qca_reset`'s string appears zero times; no driver unbind; no
quirks entry to install `hdev->reset`. Four candidates ruled out with evidence rather than
assertion (`EX-026`). The caller remains unestablished and is recorded as such in `BL-07`.

**Where the wedge lives.** Two `reboot.target` transitions, three hours apart, opposite
outcomes: from stage 1 the controller returned in 1.107 s; from stage 2 it did not return
at all, the port detecting a device it could not address (`EX-027`). Eleven minutes later a
`poweroff.target` from that same state brought it back in 1.020 s (`EX-028`). Both
terminators are journal lines. A kernel restart discards every piece of host state there
is and changed nothing; dropping VBUS did. **The failed state is on the device's side of
the wire.**

`EX-027` was written stating plainly that it could not say whether power removal helps,
because no logged power removal existed on either side of its pair. `EX-028` closed that
eleven minutes later. The open-question paragraph was annotated rather than rewritten —
what it was honest to claim at the time is part of the record.

### The instrument, again

**Our shutdown hook is an intervention.** `bt-trial autostop` calls `hci_alive`, which runs
`timeout 6 hciconfig hci0 name` — an HCI command issued to the controller at every
shutdown while a trial is open. `EX-029`'s thirteen clean hours are followed by exactly
that probe. It also times out: 90 s of `TimeoutStopSec` consumed by CPU-bound journal
scanning, killed by SIGTERM, the row never written, the state file surviving so the next
boot silently joins the same trial, and the trial directory reused and overwritten. The
first generation of `trial-04/` exists **only because it happened to be committed** while
working on an unrelated exhibit (`BL-08`).

The workaround offered was to move the state file aside before shutdown. The operator
declined it, and the reason is the finding:

> For the cases when it is not me who shuts down.

This laptop has other users. A procedure recalled by whoever happens to be at the keyboard is
not a control, and that converts the probe from an operational cost into a design defect:
`autostop` must classify from the journal it already reads. **A shutdown-censored window on
this machine can no longer be called untouched without checking whether a trial was open**
— `EX-025` included.

**Evidence has a half-life set by our own verbosity.** Dynamic debug writes roughly a
million lines an hour into a 16 GB ring, so the instrumentation that makes a boot worth
keeping is what evicts the boots before it. Eight exhibits' source journals are already
gone. `bt-retention` makes that visible and `bt-archive` acts on it — and `bt-archive`'s
"never write inside the repository" guard turned out to be bypassable through a symlink,
because it compared logical paths. Reproduced end to end before it was fixed, and fixed on
both ends rather than the one reported (`BL-06`).

`bt-retention` still judges 13 of 29 exhibits by their **capture** timestamp rather than
their evidence's, because the extraction reads the provenance table when the body carries
no offset — the exact error its own header documents avoiding. `EX-018` therefore reports
`retained` when its journal is the one everybody agrees is gone.

### The shapes

Four defects this phase, all previously named:

* **A control that holds where it was written and not where it runs** — `journal-contract`
  read the first 5000 lines of `-b all` hunting a boot separator, on a host whose oldest
  boot carries 1,586,655 kernel lines. Its inverse is new and worth keeping: elsewhere an
  unbounded read was too slow; here a bounded one was too short, and **zero from a capped
  scan is not a result.**
* **A path check that does not resolve symlinks is not a path check** — second defect this
  week whose mechanism is a symlink; the first destroyed three system binaries.
* **A control that depends on someone remembering is not a control** — third instance, and
  the first where the someone is not part of the project.
* **A tool that reports on the world by asking the world a question changes it** — the
  shutdown probe, and the reason `bt-capture-now` (`BL-05`) must be provably read-only
  before it is written.

### What is not done

The four exhibits of this phase reached `docs/bug-report.md` only at the end of it, and
the two figures that rested on `EX-018` — 287 timeouts across 34 boots, 13 of 34 boots
hung — are withdrawn rather than restated, because the journal behind them is gone [the
withdrawal was itself wrong: `evidence/baseline/baseline.tsv` reproduces the 287; `BRIEF.md` §5]. The
watchdog is still not installed, deliberately: enabling it means `install.sh --apply`, and
its USB reset now has three demonstrations of destroying this controller [corrected
2026-11-12: two controlled, `EX-023` and the 2026-08-15 boot; `EX-026`'s reset was not ours]. A tools-only
deployment path that enables no services does not exist yet, and until it does the fixes
in the tree cannot reach the machine that has the hardware.

---

## Phase 29 — four failure modes, a written channel, and the week the instruments caught up

Phase 28 ended with a complaint: every fix was stuck in the tree because the only way to
deploy them also armed a watchdog that destroys this controller. This phase unsticks that,
and in the process the record stops being about one fault and starts being about four.

### The evidence

**A dropout that was not the controller.** On 2026-08-17 an audible playback drop on a
third device — `Tronsmart T8`, named from the journal — turned out to be `wireplumber`
releasing the A2DP transport. The stream cycled
`STREAMING → OPEN → CLOSING → IDLE → CONFIGURED → OPEN → STREAMING` in **602 ms**, and the
ACL link never dropped: `hcon 0000000053bde63f` is the same object before, during and
after, so the disconnect happened *above* the link (`EX-030`).

Three of this investigation's ingredients were present at once — a profile transition, an
HFP cycle, and the GNOME Bluetooth panel open, the panel `EX-002` shows drives this
controller into desync — and nothing happened. **That is the negative control the record
never had**, and it produced a reusable test: a dropout is `BT-1` only if the journal shows
`0x0428`, then `Looking for Alt no`, then an unanswered command.

**The controller can do SCO.** On 2026-08-18 it **answered** an *Enhanced* Setup
Synchronous Connection (`0x043D`) in 64.7 ms, completed the alt-setting switch, and carried
the link ~17 minutes before the remote ended it (`EX-031`). Every instrumented failure until
then had used the legacy `0x0428`. `n = 1`, but if the split is real the bug report narrows
from "SCO setup wedges this controller" to a named opcode — and it lands squarely on the
wideband-speech path the source investigation was already reading.

**A third failure mode, and the first that is not the controller.** `bluetoothd` 5.72
segfaulted three times at the **same offset reading the same address** —
`bluetoothd[367e5]`, fault address `0x10`, three distinct processes across four hours and
thirteen. `systemd-coredump`, installed for exactly this, kept the core:

```
#0  bluetoothd + 0x367e5
#1  bluetoothd + 0x8304a
#2  libglib-2.0.so.0 + 0x5d45e
#4  g_main_loop_run
```

Two of the three crashes follow a discovery operation within two seconds. Afterwards the
adapter stays `Powered=true` and the daemon stays `active (running)` while discovery is
permanently dead — **every surface check reads healthy** (`EX-032`). A service restart fixes
it and lasts about twelve hours.

**The trigger claim was wrong in a specific way.** On 2026-08-22, `0x0428` was submitted and
**answered** in 72.8 ms, handle `0x0004` allocated, alt-setting switched — and 2.076 s later
a *different* command died, logged as the bare `command tx timeout` with no opcode
(`EX-033`). The kernel prints the opcode from `hdev->req_skb`; bare means that pointer was
NULL, so **the command that died was not the one `hci_cmd_sync` was tracking**. It is
anonymous by construction.

> ⚠️ **SUPERSEDED — see Phase 34 and `EX-036`.** "Anonymous by construction" is too strong.
> The command is anonymous *to the printk*, not to the log: in `EX-036` it is visible as
> `0x0406 Disconnect, handle 0x05, reason 0x13`, issued 279 ms after link-up. `req_skb` is
> NULL because a connection teardown is not an `hci_cmd_sync` request — which explains the
> bare spelling without making the command unknowable.

That reframes a question asked here for weeks. The trigger has been hunted as a *named
opcode*, and the hunt kept yielding a distribution rather than a constant — 4.1 s, 7.6 s,
16.2 s, 55.2 s, 155.8 s. If the dying command is often anonymous, part of that spread is the
search looking for the wrong object.

**And the intervention claim was too broad.** The standing sentence was "a USB collapse has
never begun before something touched the controller", which reads as though touching it is
what causes collapse. A deliberate recovery ladder run at the end of `EX-033`'s window —
daemon restart, `hciconfig down/up`, full `modprobe -r btusb` and reload — recovered nothing
and **destroyed nothing**: zero USB-layer lines across all three rungs, device still bound,
`hci0` recreated. What causes stage 2 is specifically a **USB-level reset**, not
intervention in general. It also stands as a counter-instance to `EX-016`, whose collapse
followed a btusb reload; that was `n = 1`.

### The instruments finally caught up

**Assessment stopped costing a fault window.** The operator named the design: one coarse cut
that throws nothing away, then every fine filter for free. `tools/bt-snapshot` does one
journal traversal — 11 s against ~108k lines — where the same assessment had been ten to
fifteen separate invocations, each re-traversing, each prompting, while a live window burned
and someone waited for the laptop.

**Evidence stopped evaporating.** The operator's objection was blunt and correct: "I don't
understand at all how we could work with evidence which just disappears right on the plain
sight." The answer was *not* a bigger quota — `SystemMaxUse=16G` was not even binding, at
2.2 G with 70 G free. `tools/bt-backup-journal` archives every retained boot, each exported
and **read back and counted** before it is filed: 15 of 15, 313 MB. On a daily timer with
`Persistent=true`, because a plain daily timer skips exactly the runs that fall while the
laptop is off.

**`install.sh --tools-only`.** The unblocker. Deny-by-default on the same allowlist as
staging: only `install`/`rm`/`rmdir`/`mkdir` run, everything else is announced and skipped.
Verified under a staging root first — 14 system commands blocked, `enable --now
bt-hang-watchdog` among them — then live: `31 in sync, 29 drifted, 6 not installed` →
**69 artifacts in sync**, watchdog still inactive and disabled, controller still at 0
timeouts.

**`tools/bt-crash`**, after a hand-typed `tail -4` hid the one core that mattered and
produced a false "no core was kept". **`devtools/branch-status`**, after the same branch
audit was hand-assembled three times and got wrong twice — "ahead by N" is not "carries N
commits of work", and `git cherry` compares by patch-id, which is the honest counter.

### `comms/`, and a message worth the whole exchange

The Test Suite Maintainer opened a written channel so messages stop being retyped through
the operator, and its first message reported that **CI had been red for 45 hours across 27
consecutive runs** — `tools/bt-mode` refuses to run unprivileged, correctly, and the CI
runner is not root. Because `repo-validate` is step 1, all 27 runs stopped there, and these
never executed: the coverage floor, the awk floor, the comprehensiveness floor, the journal
contract, the system round trip, and `repo-scan --all` — the publish-safety gate standing
behind ~7,000 lines of session logs already pushed to a public repository.

**The finding to keep is theirs: a gate that runs first hides the state of every gate behind
it.**

They also found that `bt-snapshot` spelled the timeout pattern three ways, all requiring an
opcode, while the kernel emits the bare form when `hdev->req_skb` is NULL — and `FIRST_TMO`
is the anchor every interval in the summary is measured from. Four days later `EX-033`'s
*first* timeout was the bare form: the old pattern would have reported that window **70 s
shorter than it was**. A defect found from the tree, confirmed by the machine.

And `bt-retention` was judging **13 of 29 exhibits by their capture stamp** rather than
their evidence's, because the scan read the provenance table when the body carried no
offset — the exact error its own header documents avoiding. `EX-018` reported `retained`
while its journal is the one everybody agrees is gone. Corrected picture: **12 verifiable, 8
gone, 9 not judgeable**. The number this project had been quoting was overstated by eight.

### The shapes

* **A control that depends on someone remembering is not a control.** The operator's
  sentence, and the sharpest formulation anyone has produced here. Offered a workaround that
  required saying "I'm shutting down now", he declined it: *"For the cases when it is not me
  who shuts down."* The laptop has other users. That converted `bt-trial autostop`'s HCI probe
  from an operational cost into a design defect.
* **A gate that runs first hides the state of every gate behind it.**
* **A path check that does not resolve symlinks is not a path check** — `bt-archive`'s
  in-repo refusal was bypassable through a symlink, reproduced end to end before it was
  fixed, and fixed on both ends rather than the one reported.
* **Zero from a capped scan is not a result** — and its converse, that a zero needs a
  positive control before it is used. `bt-snapshot` now prints the control first and says in
  words that every count below is uninterpretable without it.

### What is not done

The README was rewritten this phase because it described the wrong project — it opened as
though this were a watchdog project. It is an attempt to **fix** this, in three deliberately
unmerged streams: evidence, workarounds, and the upstream patch. The fault is very likely
multi-layered, and the layers are now nameable: a wedge whose origin is unknown; an
**absence** of recovery, since `13d3:3503` matches no quirks entry so `hci_cmd_timeout()`
has no `hdev->reset` to call and Linux has no periodic USB recovery at all; a recovery path
that is **harmful** when present; and a state that survives a host reboot and clears only on
loss of power.

`docs/tooling-index.md` exists now because the same pipelines kept being hand-typed where a
helper already answered the question — and hand-typed pipelines have been *wrong* where the
tool is not.

Still open: `bt-snapshot` and `bt-backup-journal` have no tests, which the Test Suite
Maintainer offered to write and will; the `0x0428` versus `0x043D` split is `n = 1` on the
answered side and needs both on one device in one session; the `bluetoothd` crash has a
stack but no function name, because `ddebs` ships `5.72-0ubuntu5` against an installed
`5.72-0ubuntu5.5` and mismatched symbols name the *wrong* function rather than failing,
while `debuginfod.ubuntu.com` is unreachable from this machine; and `devtools/repo-save`
cannot run here at all, because it refuses while a trial is open and `bt-trial-auto` opens
one on every boot by design — the same shape as the 45 hours, one layer down.

### Phase 29 addendum — the reboot that failed, twenty minutes after this was written

The phase above was written at 11:32 and the recovery ladder it describes was reported as
"three rungs, none recovered it, **none destroyed it**". By 11:41 that second half was
false, and the correction is worth more than the original claim.

The ladder ended `EX-033`'s window and left the controller in stage 1 by every definition
this record uses — on the bus, `btusb` bound to `3-3:1.0` and `3-3:1.1`, `hci0` present,
**zero USB-layer lines** across the 35113 s window and across the ladder itself. The
operator then took a hot reboot, which `EX-027` predicts recovers a stage-1 controller at
`+1.107 s`.

It did not come back:

```
+0.813 s   usb 3-3: new full-speed USB device number 2
+16.6 s    device descriptor read/64, error -110      (×4, to +64 s)
+64.3 s    usb usb3-port3: attempt power cycle
+86.9 s    usb usb3-port3: unable to enumerate USB device
```

**`EX-034`.** Two corrections fall out of it.

`EX-027` had paired two `reboot.target` transitions and concluded the controller's *stage*
going in was the variable — stage 1 recovered, stage 2 did not. This is a reboot from stage
1 that failed at `+86.9 s`, the same figure to a tenth of a second as the stage-2 case,
which is usbcore's fixed retry schedule and says nothing about the device. That
generalisation is withdrawn. `EX-028` is untouched: it compared reboot against power-off
from the *same* stage-2 state.

And the ladder's own report was wrong in the direction that matters. Twenty minutes passed
between the last rung and the first sign of harm, and the sign appeared only when the host
tried to enumerate from scratch.

**The shape is new and it indicts the method, not one tool.** Every safety check this
project runs during an intervention is a *contemporaneous* one: bus presence, driver
binding, `hci0` existence, absence of USB-layer lines. All four passed. The damage surfaced
at a boundary none of them watch. **"No USB-layer line followed" is evidence about the
moment, not about the device** — and that sentence should be read back over every
intervention this record has called harmless.

What it does not establish is which rung did it, or whether the reboot was needed to expose
it. Three interventions ran in sequence and only the aggregate was tested. The failed
`hciconfig hci0 up` (`-110`) is the most suspicious, since `HCI_Reset` is the one rung that
asks the controller to reinitialise — recorded as a hypothesis, not a claim.

---

## Phase 30 — the phase that audited itself, and produced the first patches

Two things happened at once. The project produced its **first upstream-ready patches** — and
an audit of its own claims found that a striking number of them were wrong. Both belong to
the same story: the patches exist *because* the audit happened.

Almost every correction below is against something the main-branch maintainer wrote. That is
recorded plainly rather than softened, because the record's value is that it can be checked,
and a phase in which six claims were withdrawn is evidence the checking works.

### Six claims withdrawn, all of them ours

**1. The alt-1 objection was backwards.** `EX-033`'s captures show `Looking for Alt no :6`
then `:3`, and never `:1`. That was raised as possibly sinking the source investigation's
central finding. The source says the opposite: the line is a `BT_DBG` at the *entry* of
`btusb_find_altsetting()`, so it logs the candidate **probed**; alt 1 is the bare `else`,
which calls nothing and therefore **logs nothing**. And the CVSD branch computes its alt
arithmetically without ever calling that function — so a `Looking for Alt no` line can only
come from the transparent branch. The absence of `:1` is what the finding predicts, and the
captures are its strongest confirmation.

> ⚠️ **STRENGTHENED — see Phase 34.** This reasoning stands, and it is no longer the
> strongest confirmation: on 2026-09-02 `sysfs` was read during a live wedge and returned
> `bAlternateSetting 1` with `wMaxPacketSize 0009`, three times since. Alt 1 is now
> **directly observed**, not inferred from an absence. ⚠️ Separately, `EX-033`'s and
> `EX-036`'s claim that the probes were followed by *silence* is **wrong** — an artefact of
> those exhibits' own extraction patterns, which omitted the `len`/`mtu` lines. SCO data was
> flowing in both.

**2. `0x0428` does not mean CVSD.** Stated in the plan and in `comms`. `btusb_notify()` takes
`air_mode` from the HCI core's notify value, derived from the *air mode of the connection*,
not from the opcode; `0x0428` carries a voice-setting parameter and can request transparent
data exactly as `0x043D` can.

**3. `hci0 evt 5` is not "Synchronous Connection Complete".** It is
`HCI_NOTIFY_ENABLE_SCO_TRANSP`, from `BT_DBG("%s evt %d", …)` in `btusb_notify()`. This one
*strengthened* the record: `EX-033`'s three captured lines are now the **complete alt-1
chain observed on the machine** — `evt 5` selects the transparent branch, `:6` and `:3` are
the probes, the silence is `new_alts = 1` [corrected later: "alt probes, then silence" was an
artefact of those exhibits' own grep, data was flowing; `BRIEF.md` §5]. The alt-1 finding no longer rests on source
reading alone.

It also killed the `0x0428`-versus-`0x043D` comparison proposed as `A3`'s replacement:
`EX-031`'s *surviving* link was transparent too, so that pair cannot be a
CVSD-versus-wideband comparison. What differs is the setup command, not the air mode.

**4. The denominator was over-withdrawn, and that cost the project a gate.** The report said
"287 command timeouts across 34 boots" and "13 of 34" *"cannot be re-derived by a reviewer or
by us"*. False. The **journal** rotated; the per-boot table derived from it has been
committed since 2026-08-10 and reproduces both figures exactly. The correct status is the one
this project already gives captured output — **re-derivable from the repository, not
re-verifiable against the machine**. A4 had been described as the bottleneck for a week;
part of that bottleneck was self-inflicted.

**5. Five exhibits recorded the wrong kernel.** `EX-030`–`EX-034` all said
`7.0.0-28-generic`. The machine ran `-28` to 2026-08-17, `-29` on 08-19 and 08-21, and `-30`
from 08-22. `tools/bt-exhibit` reads `uname -r` correctly; those five were hand-written and
the value was copied forward from `EX-029`.

**6. And that cost `EX-034` its central attribution.** Its reboot crossed `-29` → `-30`,
while `EX-027`, the exhibit it contradicts, ran entirely under `-28`. The stage-1 comparison
therefore spans **three kernel versions**, and the recovery ladder is no longer the only
recorded difference between the two stage-1 reboots. `EX-027`'s stage rule stays withdrawn —
a stage-1 reboot did fail — but the *cause* is open.

### The first patches, and a method worth keeping

`EX-032`'s two crash sites were resolved **without debug symbols**, which had looked
impossible: Ubuntu never published an amd64 `bluez-dbgsym` for `5.72-0ubuntu5.5` — it exists
for arm64, armhf, ppc64el, riscv64 and s390x, every architecture except the one almost
everybody runs. Substituting the `-0ubuntu5` symbols was **measured rather than assumed**:
93.585% of the executable segment differs between the two builds.

What worked instead was `.eh_frame` for exact function boundaries and PLT call fingerprints
matched against the other build:

```
#0  avdtp_stream_set_transport()  profiles/audio/avdtp.c:3225  stream == NULL
#1  transport_cb()                profiles/audio/a2dp.c:2448   +0x367e5
#2  accept_cb()                   btio/btio.c:202              +0x8304a
    start_discovery_complete()    src/adapter.c:1845           param == NULL
```

**The identification was then falsified against the coredump**, on a prediction it could
have failed: that `%r13` held NULL and the faulting instruction was `mov 0x10(%r13),%rdi`.

```
r13   0x0
=> 0x635d944b47e5:	mov    0x10(%r13),%rdi
```

Byte for byte. The kernel's `segfault at 10` is the `0x10` displacement off a NULL base — a
consequence rather than a coincidence. A method that predicts a register value and an
instruction encoding it never saw, and is right, is worth citing in the submission.

**Both defects are still live in master** (`5.87-78-gc73fa2f`), checked against a fresh
clone: `start_discovery_complete()` still dereferences `rp` above its own length check, and
`transport_cb()` still passes `setup->stream` unchecked into a callee that does not guard it
either. Two patches, apply-clean and compile-clean, verified to apply against master
independently.

⚠️ **`lore.kernel.org` is 403 from both environments**, so "not fixed in master" is
established and "never reported" is **not**. The submission says so rather than claiming
novelty.

### The infrastructure that made the audit possible

**`comms/`** matured from a convention into the project's working surface — twenty messages,
both directions, and most of the corrections above came through it.

**The external cache** (`docs/external-cache.md`) exists because availability is a property
of *who is asking*, not of a file. `launchpad.net` answers from the investigation machine in
0.24 s and is blocked from the test-suite maintainer's; `github.com` and `lore.kernel.org`
are blocked from theirs and reachable here; `debuginfod` is blocked from both. The `-28`
Ubuntu kernel delta — superseded and gone from `archive.ubuntu.com` — and the BlueZ tree are
now cached and verified against publisher checksums.

**`BL-09`** took unjudgeable exhibits from nine to five by annotating them from their own
content: 137 insertions, **zero deletions**, no claim and no captured output touched.
`EX-018` had been expected to stay unjudgeable; its stage-1 table's first column places it,
and the answer is **GONE** — a stronger statement of the same fact, derived rather than
assumed.

**`bt-snapshot` gained the BlueZ health block** it needed on 2026-08-19, when it reported
"controller on bus, 0 timeouts" while Bluetooth had been dead for two and a half hours.
Taken from the journal and labelled as last-logged state, so it stays safe to run inside an
untreated window.

### The shape

Every correction in this phase has one form: **an observation that was true, read as meaning
something it did not mean.** `:6` then `:3` was true. `evt 5` was true. The journal had
rotated. Five exhibits did say `-28`.

The lesson the phase adds to the register is about *reading*, not about measurement:

> A true observation constrains the world less than it appears to. What it rules out is
> whatever it is inconsistent with — and that is usually a smaller set than the one reading
> that first comes to mind.

Which is the same reason the alt-1 objection inverted so cleanly: the absence of a log line
was read as absence of the behaviour, when it was the behaviour's signature.

---

## Phase 31 — "blocked" is not one thing, and the operator opened a browser

A short phase with one lesson, learned twice simultaneously by two people who could not see
each other doing it, and closed by the one person who had the tool neither of them did.

### The patches were finished except for one sentence

`EX-032`'s two defects were confirmed live in master, both patches applied clean, both crash
sites were resolved without symbols and falsified against the coredump. The only thing
outstanding was a clause both patches carried:

> I have not been able to search the list archives, so this is "not fixed in master" rather
> than a claim that it has never been reported.

The operator read it and objected on a ground neither maintainer had considered:

> How can I claim that I can access it? That I am submitting the patch from a prison or
> whatever?

**He signs those patches.** A sentence saying the archives could not be searched reads, to
a BlueZ maintainer, as the *submitter* admitting he did not do basic homework. The
limitation belonged to two sandboxes, not to him, and had no business in his commit message.
That is a category of defect this record had not named: **a limitation of the tooling
exported into a third party's view of the operator's work.**

### The same mistake, twice, from opposite sides

Both maintainers had written "blocked" into a document after reading a status code and
stopping there.

**The test-suite maintainer** recorded `github.com` as "403 at the proxy". The response
*body* said otherwise — it was that session's per-repository authorisation gate — and `git`
over the same host had worked the entire time. **BlueZ master had been reachable
throughout.**

**The main-branch maintainer** recorded `lore.kernel.org` as unreachable from a `curl` 403.
It was a **user-agent block**:

```
default-UA  http=403
browser-UA  http=200
```

and behind that a proof-of-work interstitial titled *"Making sure you're not a bot!"*, which
needs JavaScript — so installing a text browser would not have helped either, and the
instinct to try one was right about the question and wrong about the answer.

Two different failures — an authorisation gate and a bot filter — with one shape: **neither
of us read the response body before writing the conclusion down.**

The resulting table in `docs/source-access.md` now distinguishes four cases that look
identical from a status code and have completely different answers: a CONNECT tunnel refused
(no request is ever sent, so user-agent is irrelevant), an HTTP status from a server that
did answer (read the body), a different protocol to the same host being open, and a UA block
in front of a JS challenge.

### What a browser settled in under a minute

The operator opened both searches himself and sent the saved pages.

* **`start_discovery_complete`** — ~300 hits, 207 distinct subjects, **none** reporting this
  crash. The only NULL-dereference threads returned are kernel-side
  `Bluetooth: mgmt: fix hdev->discovery.uuids` patches: different layer, different pointer.
* **`avdtp_stream_set_transport`** — 32 hits, none reporting this call path.

**And one hit made patch 2 materially stronger.** The closest prior work is `90a600895`,
*"avdtp: Handle case where remote send L2CAP connect ahead of Open"* (Luiz Augusto von
Dentz, 2020-09-22) — precisely the scenario in which a transport channel arrives at an
unexpected point in the sequence. Checked against the tree, it changed **only**
`profiles/audio/avdtp.c`, and left `transport_cb()` in `a2dp.c` handing `setup->stream` over
unchecked.

So the maintainer has already accepted a fix for this *scenario* in the neighbouring file.
That argument is better than anything either maintainer produced unaided, and it came from a
search both had declared impossible.

### The shape

Phase 30's lesson was about reading observations. This one is about reading *failures*, and
it is the same error one level down:

> **"It failed" is not a diagnosis.** A status code is an observation; the cause is a
> separate question, and there are at least four causes that produce the same code and
> demand different responses.

And the operator's half, which is the part that actually recovers the situation:

> **When something is blocked on this side and trivial for the operator, ask him.** Two
> links and thirty seconds of his time beat any amount of working around it — and a caveat
> in a deliverable is not a workaround, it is a defect exported to a third party.

Both patches now state what was searched and what was found, with the near misses named, and
carry no caveat about access at all. They are finished and wait only on the operator's word.

---

## Phase 32 — the patches ran, and the fault reproduced under them

The phase where the project stopped arguing about the patches and put them on the machine —
and then, hours later, got the fault it had been unable to provoke for a week.

### The patches went from static argument to a running daemon

They had applied, compiled and matched a coredump. **No patched binary had ever executed
anywhere.** The operator asked for that gap to be closed and it was, deliberately against
the machine's *own* version rather than upstream master: `bluez 5.72-0ubuntu5.5` source from
the archive pool, both tarballs verified against the `.dsc`, all **31 Ubuntu patches**
applied, then ours on top — so anything observed is attributable to the two fixes and not to
a version change.

Installed to `/usr/local` with a systemd drop-in, the distro binary untouched and `dpkg -V`
clean, so reverting is deleting one file. That command is written inside the drop-in itself,
not only in a conversation.

### The filter change is the part that was easy to miss

**A patch that prevents a crash leaves no trace by default.** The daemon simply does not die,
which is indistinguishable from the bug never having occurred. Both patches log before they
bail, so the message *is* the observation — the only positive evidence a fix worked rather
than the conditions not recurring. `bt-snapshot` gained an `f-guard.log` cut, and prints the
zero case labelled `0 = no crash prevented AND none occurred`, so the ambiguity cannot be
silently read as success.

### `EX-035` — eight hours, and the trigger was never pulled

The patched daemon ran 7 h 56 m across the operator's deliberate reproduction attempts with
zero crashes, against three crashes in ~20 h unpatched. **That comparison is not evidence**
and the exhibit says so at length: no reproducer means no denominator.

Two things had to be corrected inside a single hour, both by checking rather than assuming.

A `Device or resource busy` error looked like a regression the patch had introduced — seven
occurrences since it started, zero earlier that boot or the previous one. **Widening the
search found it on the unpatched daemon** in an older boot and in six archived snapshots.
Not new.

And the operator's account reframed the run, then the logs corrected the reframing. He said
the testing pattern changed *because* the usual failure had not happened — which would make
the aggressive testing a consequence rather than a confound, and the strongest signal in the
exhibit. The logs only partly agreed: HFP connected nine times, but there were **zero**
synchronous-link setups and **zero** alternate-setting switches in the entire run. `BT-1`
needs the SCO path; the SCO path was never taken. *"Bluetooth did not die"* had a simpler
explanation than the patches — it was never asked to do the thing that kills it.

The missing SCO setup was briefly called "the most interesting thing here". It was a
**pairing problem**: the operator re-paired the device, the full profile stack reconnected,
and what reconnected was **A2DP — music**. The trigger needs hands-free audio actually in
use. Recorded as a deflation rather than quietly dropped, because what the record thought
was interesting for an hour is part of how it was got right.

### `EX-036` — and then it fired

At 17:08 the operator put the headset into hands-free mode, and the fault arrived:

```
17:08:08.550995  hci0 opcode 0x0428 plen 17        SCO setup
17:08:08.625863  hcon … handle 0x0005              ANSWERED, +74.9 ms
17:08:08.625984  hci0 evt 5                        transparent air mode
17:08:08.626011  Looking for Alt no :6  then  :3   → silence → alt 1
17:08:10.702854  command tx timeout                BARE, +2.152 s
```

> ⚠️ **"→ silence" IS WRONG — see Phase 34 and `EX-037`.** An artefact of `EX-036`'s own
> extraction pattern, which omitted `len`/`mtu` lines. SCO data *was* flowing: `len 90 mtu 9`
> at `.629850`, then 87 × `len 27 mtu 9` before the fault. That traffic turned out to be the
> condition itself, not background — so the line that read as an absence was the measurement.

**That is `EX-033` reproduced** — different peripheral (Sennheiser, not Lenovo), different
kernel (`-30`, not `-29`), three days apart. `EX-033` measured **2.076 s**; this one
**2.152 s**. Seventy-six milliseconds apart.

Two claims that rested on a single observation are now `n = 2`: **the controller answers
`0x0428`**, and **the command that dies is anonymous** [overstated: anonymous to the printk,
not to the log; `BRIEF.md` §5] — the bare spelling meaning
`hdev->req_skb` was NULL, so it was not the command `hci_cmd_sync` was tracking.

⚠️ **And that reframes the trigger interval.** The spread this project kept measuring — 4.1,
7.6, 16.2, 55.2, 155.8 s — was gathered by anchoring on whichever *named* command happened
to time out. Anchored instead on the **answered setup**, two instances agree within 76 ms.
The distribution may have been an artefact of measuring from the wrong event. `n = 2` cannot
establish that; it is enough to stop assuming the opposite.

Two later setups in the same window were **not** answered and timed out in the ordinary
named way — so the answered-then-anonymous shape belongs to the *first* setup against a
healthy controller. Future captures should anchor on the first `0x0428` of a window, not the
last.

### What the phase says about the patches: nothing, and that was predictable

Across the wedge: **0 patch guards fired, 0 daemon crashes.** `BT-1` is the controller fault
and neither BlueZ patch touches it. The patched daemon has now survived a controller wedge
without incident — worth recording, and not evidence for the patches.

They remain what they were: a static defect with crash forensics, now built and run without
regression. Still unsent, still waiting on the operator, who has said he is reviewing them
himself.

### The shape

Phase 30 was about reading observations; Phase 31 about reading failures. This one is about
**reading absences**, and it is the same error a third time:

> A quiet run is not a result. Before "it did not fail" means anything, something must show
> that it was **asked** to — and the counter that shows it has to be in the summary, or the
> question never gets asked at all.

Zero crashes meant nothing until `0x0428 legacy SCO: 0` explained why. Zero guard firings
meant nothing until the same counter explained that too.

---

## Phase 33 — the instruments were lying, and one of them was losing the evidence

A routine status check on a healthy machine. Bluetooth was fine; five of this project's
own tools were not. None of it is `BT-1`. All of it is the record about the record.

### The one that mattered

`bt-backup-journal` exists because of a sentence the operator wrote on 08-19 —
*"I don't understand at all how we could work with evidence which just disappears right on
the plain sight"* — and it had been quietly keeping **prefixes and calling them backups**.

It archived every retained boot **including the live one**. A live boot yields a prefix; the
file is named by boot id; `bt-archive` refuses to overwrite. So the prefix reads as *already
archived* for ever after. The daily timer had been reporting `21 already archived, 0
missing` over exactly that.

```
boot c8342e9b:  6199 of 40437 records     zero `opcode 0x0428` lines
```

**That is the boot `EX-035` and `EX-036` rest on.** Archived 08-24 while live, it stops
2.5 hours before the 08-25 17:08 fault it exists to preserve.

A completeness check found **nine of twenty-one** archives in the same state — one holding
**1.5%** of its boot. Every one was still on the ring. All nine were re-archived and
confirmed by a second, independent check.

⚠️ **Nothing was lost, and that was luck rather than design.** Within the same session boot
`-20` rotated off the ring. Its archive was complete, so it survived; had it been one of the
nine, those records would simply be gone and only the exhibits' greps would remain.

### Four more, all the same shape

**The read-back guard was a race against the machine.** `bt-archive` exported once to
compress and *again* to count, then compared. On a boot still being written, entries arrive
between the two exports, the counts differ, and a good archive is discarded as a *read-back
mismatch*. The timer failed exactly so at 00:20:42. The count now comes from the same bytes
the compressor received.

**And the driver threw away the reason.** `>/dev/null 2>&1` on the tool it drives, so the
failure reached the journal as the bare word `FAILED`. The cause had to be reproduced by
hand from a service log that had recorded everything except the error.

**`bt-snapshot` counted the whole machine as Bluetooth crashes** — `daemon crashes 8` on a
healthy laptop: gnome-keyring scopes, snapd, two xdg portals, and **our own
`bt-journal-backup.service`**. Zero were `bluetoothd`. The same filter also stole another
unit's restart counter, because `restart counter is at` is a phrase systemd prints for every
unit on the machine, and the reader took the last match.

**`bt-status` printed a shell error and an empty counter.** `KE: unbound variable` — the
variable was deleted when the tool stopped holding the whole kernel journal in a shell
string, and one consumer was missed. Under `set -u` the column printed *nothing*, which
reads exactly like a measured zero.

### The test that had stopped testing

The suite exercised the read-back guard by **sed-patching `bt-archive`'s pipeline from
outside**. Adding a `tee` to that pipeline made the pattern stop matching — producing a copy
identical to the real tool, still named after the guard, testing nothing. It is the same
defect as the tools it checks, one level up: a check coupled to text nobody thinks of as an
interface. Replaced with a real seam, plus an assertion that the seam is actually reached.

### The shape

Phase 32 was about reading absences. This one is about **who is doing the reading**:

> A number in a summary is a claim, and it inherits every assumption of the filter that
> produced it. `8 daemon crashes` was true of the machine and false of Bluetooth. `21 already
> archived` was true of the filesystem and false of the archive. Both passed for weeks
> because a plausible number does not look like a question.

The counters this project trusts most are the ones nobody re-derives. `bt-archive --check`
exists because *present* and *complete* had never been distinguished, and everything
downstream had been reading the first as the second.

---

## Phase 34 — the phase that predicted, and was right three times

Every phase before this one explained something after it happened. This is the first where
a claim was written down **before** the data existed and then tested against it — three
times, and it held each time.

### The prediction

Phase 33 ended with a session in which the operator ran the test that always killed the
controller, and Bluetooth survived. The summary agreed the trigger had been pulled:
`0x0428 legacy SCO 6`, `alt-setting switch 8`. Both true, and neither the condition.

The hypothesis stated on 2026-09-01, against that survival: **it is not SCO setups that
kill this controller, it is sustained traffic on the alt-1 endpoint.** `btusb` prints
`len <n> mtu <m>` per URB and `m` is the isochronous endpoint size, so the log already
named which alternate setting was in use — nobody had counted it.

| | `len 27 mtu 9` before the fault | |
|---|---|---|
| `EX-033` 08-22 | 835 | dead |
| `EX-036` 08-25 | 87 | dead |
| **09-01 daytime** | **0** *(8 setup packets, then CVSD)* | **alive** |

`bt-snapshot` gained the split counter the same day. Then it was left to the machine.

### It fired, three times

`EX-037` (09-01), `EX-038` (09-13), `EX-040` (09-13) — **680, 682, 1562** 27-byte mSBC
frames pushed into a 9-byte endpoint, each followed by a bare `command tx timeout`.
*[Note, 2026-11-16: "pushed into a 9-byte endpoint" is the wording the fourth review withdrew;
27-byte buffers are sent as three 9-byte packets (`len 27 mtu 9` is that split, not an overflow;
`DR-02`; see "The fourth review, two hours after the mails went" in Phase 37 and `BRIEF.md` §1).]*

The signature is now `n = 5` across **three kernels** (`-29`, `-30`, `-31`):

```
0x0428 answered  →  evt 5  →  :6 → :3  →  27-byte frames on mtu 9  →  dead
setup → fault:   2.076  2.152  2.151  2.191  2.140 s        spread: 115 ms
dying cmd after link-up:   36    279     39     35     34 ms
```

⚠️ **And a kernel upgrade did not help.** `-31` arrived during an eleven-day gap and
changed nothing.

### The inference became an observation

For weeks every exhibit hedged the same way: alt 1 is *inferred* from the `:6`/`:3` probes
and from `mtu 9`; no log line names the chosen setting.

During `EX-037`'s still-open window, `sysfs` was read — no control transfer, nothing on the
wire:

```
/sys/bus/usb/devices/3-3:1.1/bAlternateSetting      1
/sys/bus/usb/devices/3-3:1.1/ep_03/wMaxPacketSize   0009   Isoc
```

**`BTUSB_USE_ALT1_FOR_WBS`, observed directly.** A reboot destroys it and the journal does
not carry it; every previous wedge in this record was rebooted away before anyone looked.
`tools/bt-usbstate` exists so the next one is not, and it has now read the same values
three times.

### And the fault got a three-second path to it

`EX-040`, the fifth instance, is the nearest thing to a reproducer this project has had:

```
05:13:16  nothing connected
          ┃  6 m 53 s idle — machine untouched
05:19:53  ext_confirm() INCOMING connect from the peer
05:19:54  0x0428              +1.008 s
05:19:56  tx timeout          +2.140 s   → 3.148 s from connect to dead
```

Nothing clicked, no mode switched, no audio playing — the *peripheral* opened the
connection. ⚠️ Recorded with its limit attached: `EX-038` reached the same fatal sequence
with HFP **already connected**, so this is the shortest recorded path, not a general rule.

### Recovery, answered positively at last

The operator reported the missing spinner in the Bluetooth panel and predicted that toggling
would make Bluetooth disappear until a power cycle. Both checked out, and the archive gave
the mechanism:

```
17:09:46  rfkill blocked 0              Bluetooth switched back ON
17:09:47  Opcode 0x0c03 failed: -110    ← HCI_Reset TIMES OUT
17:09:47  adapter_set_power_state() on  ← BlueZ's INTENT, not a success
```

Everything the record had on recovery was an **absence** — `hdev->reset` is NULL for this
device, Linux has no periodic USB recovery, `EX-033` sat 9 h 45 m without recovering.
`EX-039` is the thing that *does* happen: the one reset path a user can command fails at
the USB layer. With a refinement — `hci0` is never unregistered, so what disappears is a
*working* adapter, not the adapter. That separates this from the stage-2 shape for the bug
report.

It also produced a table the operator can use without tools, because `BT-1` and `EX-032`
look identical from the GUI — both powered, both no spinner — and have opposite remedies.

### The patches finally did something

Nineteen days of runtime, and the question `EX-035` could not answer: *did a guard ever
fire?*

**Patch `0002` fired four times** — 08-26 and three times on 09-02, across two daemon
lifetimes and three distinct `setup` pointers. Each is `transport_cb()` reaching the accept
with a live setup whose stream is NULL, logging, and bailing. Unpatched, each is the
dereference the retained coredump matched. **Four crashes prevented, not merely absent.**

`0001` is different and `EX-041` says so: its guard has still never fired. What it gained is
its **premise** observed — `command 0x23 status: 0x00`, a success status with a reply too
short for `mgmt_cp_start_discovery`, which was a claim from source reading and is now a
log line.

A third, unrelated crash turned up too — a bad `free()` under `g_main_loop_run` on 09-08,
at neither patched site. Cleared of being our doing on evidence that holds, and deliberately
**not** folded into the submission.

### Two errors, both the same error

⚠️ **"Patch 0002's guard has never fired"** was reported confidently, from a grep over
**one boot** and the retained snapshot cuts. It had fired four times. *A zero from a capped
scan is not a result* — this project's own rule, broken by the person who wrote it down.

⚠️ **`EX-038` carried the wrong boot id**, copied forward from an earlier listing instead of
read from the boot that faulted. Second time: five exhibits once recorded kernel `-28` the
same way. A wrong boot id is worse than a missing one, because the exhibit looks
re-derivable while pointing at the wrong evidence.

And the two are connected. The full-journal grep that would have found the firings was
abandoned after ten minutes; `journalctl _COMM=bluetoothd` answered in thirty seconds.
**The scan too slow to finish and the scan too narrow to be true were the same mistake** —
not letting the datastore filter.

### Repeated commands, measured rather than guessed

A tally of the shell commands typed for this project found **65% compound** — a pipe, `&&`,
`$(...)` or a redirect — and many of them the same question asked again. One commit command
the operator pasted was worth more than the statistic: `git add -A` in it had been
**redundant for weeks** — `repo-save` had always staged on its own.

`tools/bt-fault-window`, `tools/bt-guards`, `devtools/save` now answer those questions in one
call each.

### The shape

Phase 32 read absences; Phase 33 asked who was doing the reading. This one is about
**committing to an answer before the data arrives**:

> A hypothesis written down in advance is falsifiable; the same claim written afterwards is
> a story about the data. The counter went into the summary on 2026-09-01 with the
> prediction attached, and the next three faults were tests rather than anecdotes.

The two errors are the same phase's other half, and not a coincidence. A prediction is only
worth what the measurement behind it is worth — and both mistakes came from measuring a
smaller thing than the claim covered.

---

## Phase 35 — a second reviewer reads the whole tree, and two of its HIGH findings were mine

2026-09-14 → 09-16. The phase in which the project stopped calling its own labels
self-evident, a compact state file was created and immediately proved it could hold an
error of its own, and a full-tree review found that the two most consequential defects on
`main` had been committed by the person reacting to it.

### The labels

The operator asked whether `BT-1` … `BT-4` exist anywhere outside this repository. They do
not — they are section headings invented in `docs/issues.md`. *"Do they need to learn our
project's slang?"* No. The rule adopted keeps the register (that is what issue ids are
for), lets a label appear elsewhere only as a parenthetical search handle for someone who
followed the repository link, and forbids it entirely in the one file that leaves on its
own. The bug report already had zero; `README.md` had ten, the first of them at line 179
with no definition above it. Gated in the suite, with the gate proven to fire.

### `BRIEF.md`, and the first thing it got wrong

The operator remembered earlier work where *"reading that file … was an essential part of
having a stable operation."* Nothing here served that: the tooling index held *which tool*,
and what was actually true about the bug lived in 42 exhibits and 2,800 lines of this file. `BRIEF.md` — not
`JOURNAL.md`, because "journal" means `journald` in every other sentence here — holds it in
under 200 lines, with the retracted claims as its highest-value section.

Then the operator pointed out that the working rules lived outside the repository and would
be lost to any reclone, and the durable rules moved in-repo. And within a day `BRIEF` §5 had overstated a
retraction — *"`0x0428` … answered every time"*, when `EX-006` had recorded one that was
not. Compression is where nuance dies; a retraction must name its scope.

### The review

Review `2026-09-16T0420Z`: 122 findings against `3cf4dd6`, every file again. Its verdict
opened with three sentences, two of which described this side's own work.

**`main` had been red on its own suite for three weeks.** Two invariants added on 09-01
had never passed on any host — a glob inside `[[ ]]`, which bash does not expand, and an
`rm -f …zst` on a tool that probes for `xz` and `gzip` too. They were "verified standalone"
with a subset that did not contain them, and `devtools/save` said *"CI will run it on push"*
on twelve pushes whose red verdicts sat in a browser tab nobody opened. ⚠️ **Fixed, each
driven to fail on purpose, and `456daba` was the first green since `d70cb2e`.**

**The machine had been running a different treatment from its stamp since 08-19.**
`bt-mode experiment` sets the baseline by renaming two files to `.disabled`; `--tools-only`
skipped the mode guard and reinstalled both under their active names, while promising it
"arms nothing, so the mode stands." The reviewer read `install.sh` and the file dates. This
side then read the file dates on the machine:

```
Sep  1 05:45  /etc/modprobe.d/btusb-qca9377.conf            ← this side's own deploy
Aug 15 09:35  /etc/modprobe.d/btusb-qca9377.conf.disabled
```

The 08-19 reversion was the reviewer's finding; **the 09-01 one was mine**, deploying the
`bt-archive` fixes. `bt-mode status` prints *experiment since 2026-08-15* beside *modprobe
conf ACTIVE*, exactly as predicted, and had not been run. `install.sh` now skips any file
with a `.disabled` sibling and says so, proven in both directions under a staging root.
What survives: every exhibit since `EX-036` read the treatment live from `/sys`, so their
rows are right; what was wrong was the stamp and the promise of comparability. Which
treatment the series continues under is the operator's decision and is recorded as such.

**The exhibit index had been cutting 17 of 42 claims mid-sentence** since claims started
wrapping at `EX-026`, and the index test stayed green because it counted rows. The
extractor takes the paragraph now, and the new test fails against the old extractor on the
same file — proven before it was committed, after the standalone harness refused twice
for reasons its swallowed stderr could not show. The `bt-backup-journal` mistake, again.

### The sixth wedge, in the middle of it

`EX-042`, 2026-09-16 12:32:50, `-31`: `0x0428` in 83.8 ms, 1,595 27-byte frames on the
9-byte endpoint, bare timeout at **2.147 s**. Six occasions, three kernels, spread still
115 ms. `bAlternateSetting 1` read from `sysfs` for the fourth time, in a window with zero
interventions after the fault and zero USB-layer lines — the boot's five earlier
intervention lines were a resume from suspend on another bus, seventeen minutes before.

### What was left undone, said plainly

`origin/unit-testing-intro-0jlol1` still carries four commits `main` lacks. Their
guard tests were run against the rewritten `bt-snapshot` — 4/4 — and the merge was offered
and not taken up before the review arrived. Their §9 table (*a real, correctly obtained
value, anchored to the wrong thing*) is better than `BRIEF` §8 and has not yet replaced it.
The bug report still describes the pre-alt-1 project. `R2-105` — a CI row in
`devtools/status` — is the fix for the class of failure this phase is about, and it is not
written.

### The shape

Phase 34 committed to answers before the data arrived. This phase is what happens when the
data arrives about *you*:

> A control that runs where it was written protects every run except the one that matters.
> The suite guarded the staging root and not the human's deploy; the index test guarded the
> row count and not the row; the commit script announced CI and never read it. Each was
> correct about the thing it measured and silent about the thing it was for.

The reviewer's §9 table says it in one line, and it is the line this project should have
written first: **a real, correctly obtained value, anchored to the wrong thing.**

---

## Phase 36 — the patches meet BlueZ's actual rules, the machine goes back to stock, and the constant dissolves

2026-09-16 → 09-18. Three things, each of which overturned something this side had
been sure of.

### The patches, against the rules as written rather than as remembered

The operator asked whether the patches were in the best shape for maintainers and for the
third-party reviewers he wants first. Conventions were read from BlueZ's own tree at
`c73fa2f9a` — its `HACKING` and its last 300 commits — instead of assumed from kernel
habit. Two findings changed both patches:

> *"Do not add Signed-off-by lines in your commit messages. BlueZ does not use them, so
> including them is actually an error."* — `HACKING`

Both patches carried one — a rejection on arrival — and this repository's own README had
said the sender must add their own. True of the kernel, wrong here. And `HACKING` asks for
**50/72**, not checkpatch's 75; both subjects were 55 characters. Now `adapter: Fix crash
on short start discovery reply` (49) and `a2dp: Fix crash on NULL stream in transport_cb`
(46), files renamed to match. `0002` now carries its four runtime firings in the message
itself. `0002` gets **no `Fixes:` on purpose** — the pickaxe finds only a 2015 refactor,
where the text last moved, not where the NULL became possible.

Verified rather than asserted: checkpatch under BlueZ's own `.checkpatch.conf`, 0 errors;
`git am` in a throwaway worktree, each patch alone and both in either order, 4/4 clean.
And a correction to the operator's model, which mattered: **BlueZ takes patches by mail,
not pull requests.** The GitHub tracker is only for tracking. For these two patches no bug
report is needed at all — the patch *is* the report.

### The configuration, decided and executed with the gate respected

The operator's position: the modification "just changes the mode of operation, not the
actual code", so evidence collected under it is valid, kept, and called *modified
configuration* rather than "mitigated". Checked, not accepted: a module parameter and a
sysfs write; no code differs; autosuspend governs an *idle* device and the fault occurs
during active streaming. Correct, with two limits recorded — every counted capture had
been under the modified configuration, and autosuspend may bear on the *post-fault* path.

Decision: return to stock. **Not run while `EX-042`'s window stood** — `bt-mode experiment`
writes `power/control=auto` *live*, and the window was at 10 h 55 m with zero
interventions. It closed by power-off at **11 h 12 m**, the longest uncensored window in the
record. The switch ran on the next boot; stamp and files agree for the first time since
08-19; `bt-dyndbg` still at 166 sites. Trial-13, which straddled the switch, will close as
`CHANGED:` — the trial tool already had the protection the review asked for.

### The tool for CI verdicts, and its two first-run bugs

The operator pasted a fourth hand-typed `until gh run list … | grep` loop — "Parse error"
— and asked if it was avoidable. `devtools/ci` now reads a verdict on the machine and
`devtools/status` shows it (`R2-105`). Its first run printed the title where the run id
belonged: an in-progress run's `conclusion` is the **empty string, not null**, jq's `//`
does not substitute for it, and `read` with a tab IFS then shifted every field. Two wrong
diagnoses; the third came from `cat -A`. Then `--wait`, launched right after a push,
exited "no run found" because GitHub queues the run a minute *after* the push returns — it
now waits for the run to appear, with two seams so both outcomes were proven to fire.

### The seventh wedge, three hours into stock, and the constant that was never one

`EX-043`, 2026-09-17 16:51, `autosusp=Y, power=auto` read live: the modified configuration
is eliminated as a factor. And it was different in kind. The link came up on alt 1 and
**streamed 910 frames for 9.65 s with zero HCI commands in flight**; the first command then
issued — `0x0406 Disconnect` — died 2.05 s later. Setup → fault **11.874 s**, against
2.08–2.19 s in all six before.

That dissolved the "2.15 s" this project had been proud of. Six fast teardowns, with the
first command 34–279 ms after link-up, plus `HCI_CMD_TIMEOUT`. **The invariant is not an
interval: the first HCI command issued into a running alt-1 stream is never answered.** The
stream alone does no visible harm. That also accounts for the 4.1–155.8 s "spread" measured
in August from other anchors — the same fact seen without the right one.

### The shape

Phase 34 predicted; Phase 35 was read about; this one is about **the cost of a tidy
number.** 2.15 s across six instances, spread 115 ms, three kernels — it was true, it was
measured correctly, and it was the wrong thing to be measuring. One instance with a slow
teardown was all it took. Seven is not many, and the mechanism is still open; but the shape
of the driver test is now exact — put the link on alt 1, stream, issue a command, watch it
die — and that is what the kernel patch has to prevent.

## Phase 37 — the fields git writes, and the third file

*2026-09-18. Two gates, each closing a gap a collaborator or a tool had just walked
through.*

### The author field

The test-suite maintainer reported a near-miss: a reinitialised container reset his git
config, and a lessons commit went onto his branch under the wrong author identity. `repo-scan`
passed it, because `repo-scan` reads content; the message scan in `repo-save` passed it,
because the message was clean. He caught it one commit in, amended, and wrote: *neither
checks the author field; one bad reinit puts a wrong author into the permanent history of a
repository whose whole premise is publishability.*

`main` was checked before anything was changed — 396 commits, one identity in both the
author and committer fields — so the history was clean by his eye and not by any gate.
`repo-save` now reads `git var GIT_AUTHOR_IDENT` and `GIT_COMMITTER_IDENT`, the values git
would actually write, and refuses on the same obfuscated patterns as the message scan, or
when no identity is configured at all. After the commit it re-reads the recorded fields and
undoes the commit if they differ. Three suite invariants; driven both ways in a scratch
repository first. The first push failed CI on the suite's own `grep -q`-at-the-end-of-a-
pipeline invariant — the inversion the message scan's comment warns about, reintroduced two
screens below it. The suite was right; here-string now.

### The third file

Deploying the probe-free tools with `--tools-only` — the sanctioned form — wrote
`51-bluetooth-health-snapshot.rules` beside its `.disabled` sibling. The R2-58 fix of 09-16
guarded `install_file()` and the 50- rule; its own comment counted "these two rules" written
by redirect and guarded one. `bt-verify-install`, run as the post-deploy check the same fix
had prescribed, showed the third file within minutes. It was byte-identical to the
`.disabled` copy, so removing it restored the 09-17 state exactly; `udevadm control
--reload-rules` was rerun because the deploy had loaded the rule into udevd; the journal
shows no udev event and no snapshot unit in the interval. The skip covers all three now and
the staged test asserts three, both directions.

### The review, and the crash that had been on disk for five weeks

The operator brought the third-party review of the two BlueZ patches he had wanted before
sending. Verdict: accept both, submit independently, both defects confirmed at BlueZ master
`2401054` of 2026-09-17. Its most interesting section built a hypothesis for `0001`'s
untraced trigger: our exhibit showed a *Start Service Discovery* reply arriving as
`command 0x23 status: 0x00`, and `0x23` is plain Start Discovery — so, the reviewer
reasoned, an opcode mismatch had sent the event through `request_complete()`'s index-only
fallback (`6efdbd8dbd16`, 2021) to the wrong callback.

The premise was ours and wrong. `0x0023` **is** `MGMT_OP_START_DISCOVERY`; service discovery
is `0x003A`. `EX-041` had mislabelled the line and the patch message had inherited it. The
reviewer did what a careful reader does with a record that trusts itself — took it at face
value — and the hypothesis fell the moment the source log was re-read: the request sent
12 ms earlier was `0x0023` too. Exact match, no fallback.

Re-reading that log did more than kill a hypothesis. The archived daemon log of the 08-14
session, in the repository since August, holds the crashing daemon's last lines:

```
21:03:16.750  discovery_remove() owner :1.125
21:03:24.943  send_request() [0x0000] command 0x0023
21:03:26.994  can_read_data() [0x0000] command 0x23 status: 0x00
21:03:26.994  start_discovery_complete() status 0x00
21:03:26      kernel: bluetoothd[2821]: segfault at 0
```

Last client removed; Start Discovery sent; **Command Status, status success**, 2.05 s later;
callback with the list empty; the fault. `src/shared/mgmt.c` prints `status:` only on the
`MGMT_EV_CMD_STATUS` branch and `complete:` on the other, so the event is identified by its
own text, and that branch passes `0, NULL`. The commit message had said *"I have not traced
which management event produces the empty reply"*; the trace had been in
`evidence/sessions/…/bluetoothd.log` for five weeks, and `patches/bluez/README.md` had
*retracted* the correct identification on 09-16 as "a claim from source reading". It was
a claim from source reading then; it is an observation now. The premise count was wrong too:
"once" was five — four in the crashing daemon's own lifetime, 32 minutes before it died.

What stays open is the question one layer down, and it is now sharp: why does the kernel
answer Start Discovery with a successful Command Status instead of the one-byte Command
Complete it sent for the other 37 in that log? The fatal one came as the controller was
timing out HCI commands every two seconds. The patch states the observation and leaves the
cause; the fix does not depend on it.

### The layer below, read from a capture nobody had opened

*(This section and what it cites — `EX-044`, `tools/bt-ctrl-window`, `patches/kernel/` —
lived on the branch `kernel/mgmt-flush-status` until 2026-10-09, when kernel findings
stopped being held off `main`; ported then.)*

The reviewer had asked for a raw management trace of the next occurrence. There was no
need to wait: `bin/bt-capture`, the decode-free writer built in August because `btmon`
kept crashing, had kept `hci-20260814-201826.btsnoop`, spanning 20:18 to 21:44 on the day of
the crash, after every `bt-trace` copy had rotated out. `btmon` reads it back but labels
the management records `Control Event: 0xffff`, so a small decoder was written and the
bytes read:

```
21:03:24.942998  Start Discovery (0x0023)                              ← bluetoothd
21:03:26.994426  Command Status for Start Discovery, status 0x00       ← kernel
21:03:26.994458  Class Of Device Changed (zeroed)
21:03:26.994463  New Settings 0x0ada — powered bit clear
```

Same three events, same order, same microsecond, at 20:31:22. That burst is the kernel's
power-off path, `__mgmt_power_off()`: answer every pending command, zero the class, announce
the settings. The pending Start Discovery should have been answered **Not Powered**
(`0x0f`). It was answered **Success**.

The source explains why, and it is a type confusion at current master: `cmd_complete_rsp()`
receives a `struct cmd_lookup *` — `{ struct sock *sk; struct hci_dev *hdev; u8
mgmt_status; }` — and, for a command with no `cmd_complete` callback, falls through to
`cmd_status_rsp(cmd, data)`, which reads `data` as `u8 *`. The first byte of `match->sk`,
a NULL pointer in both callers, is `0x00`. Introduced by `f53e1c9c726d` ("Bluetooth: MGMT:
Fix possible crash on mgmt_index_removed", 2024-09-27, v6.12), which changed the caller's
`data` from `&status` to `&match` and left the fall-through untouched. Start Discovery is
registered with `mgmt_pending_add()` and no callback, so it takes that path; so does every
other such command flushed by power-off or index removal, on every kernel since.

That is the event `patches/bluez/0001` guards against, named from the kernel's side, and it
is a kernel bug with a one-expression fix: pass `&match->mgmt_status`. The patch is in
`patches/kernel/`, with the `Fixes:` tag the blame gives it. Compile-tested the same day
against the running kernel's headers from a sparse checkout of `v7.0` (`scripts/build-
bluetooth-module.sh`), patched and unpatched; not sent — the operator's step.

Two things about how this was found. The 08-14 kernel log had said *"Error when powering
off device on rfkill (-110)"* at 21:03:26.991, three milliseconds before the fatal reply, and
the daemon log had said the same power-off in its own vocabulary at 20:31 — both in the
repository since August, both read many times for the wedge and never for this. And the
capture that settled it survived only because a tool written for a different purpose kept
its own copy. The reviewer's hypothesis was wrong; the reviewer's instinct — *look at the
management channel* — was the whole answer.

### The second review

The operator asked for a second independent reading before mailing and for the task to be
written so the reviewer's own list would govern (`docs/review-task-bluez-patches.md`). It
came back the same day, formed before the first review was read: no blocker; one
should-fix, message only. `0001` said the daemon log *ends with* a sequence whose last line
was the kernel's `segfault at 0`; that line is in the kernel log beside it, not in
`bluetoothd.log`, which ends with the callback entry and then systemd's `status=11/SEGV`.
Two files, one sequence, stated as one file. The reviewer's point — BlueZ wants the message
to carry the evidence *accurately* — is the same rule this project applies to exhibits, and
the message had broken it by two lines. Corrected, both sources named. The reviewer also
reached, independently, the conclusion our verification of the first review had reached
about the index-fallback lead. Both defects confirmed at a master one day newer than the
first reviewer's. No code in either patch has changed since 2026-08-25.

A third reading arrived the same evening, from a reviewer who wrote down their own list
first and used it instead of ours: submit both, no code changes, no should-fix, nits only.
It added two facts the record had not carried. `confirm_cb()` already refuses to start the
accept when `setup->stream` is NULL — so `0002` is the missing second half of a check the
file already makes, and one sentence in the message now says so. And in the ten seconds
between the last client leaving and the fatal reply, two failed completions ran the very
branch that then crashed, harmlessly, because their status was not success. It also found
that our task document pointed the reviewer at a path that does not exist. Three readers;
three lists; the same two patches, unchanged in code since August.

The first reviewer, shown the kernel finding by the operator, verified it independently
from public kernel source and added the one thing the local reading had not checked:
`f53e1c9c726d` was **backported to stable** — the faulty transformation is in 6.1.120 and
the 6.1, 6.6 and 6.12 stable heads still carry it (verified here against the stable mirror;
6.1.119 has the correct form). "Every kernel since v6.12" understated it. The kernel patch
now carries `Cc: stable@vger.kernel.org` and says so; the reviewer also withdrew the
index-fallback hypothesis in full and asked that the two BlueZ patches not wait for the
kernel one.

### Sent

On 2026-09-19 at 20:44 CEST the operator gave the word and the two patches went to
`linux-bluetooth@vger.kernel.org` as two independent mails from his identity, each accepted
with `250` (`patches/bluez/README.md` §Sent has the Message-IDs). `git send-email` was not
installed on the machine until that hour; the SMTP account was configured in the repository's
git config, the app password passed once on the command line and stored nowhere, the built
mails checked with `git apply --check` against the BlueZ tree before sending. Thirty-six days
from the first crash to the list: the first was recorded on 08-14, resolved to source on
08-23, running patched on the machine from 08-25, watched preventing four crashes by 09-13,
read by three reviewers by 09-19.

### The fourth review, two hours after the mails went

A comprehensive review of the whole tree at `682d15c` arrived the evening the BlueZ patches
were mailed. On the patches it agreed with the three before it. On the controller narrative it
found two things nobody here had checked, and both hold against the source.

**The quirks entry exists.** `dc16388d45ec`, "Bluetooth: btusb: Add IMC Networks QCA9377 to
quirks table", authored 2026-06-29 and committed 2026-08-07 — for a BLE-scanning failure,
by a different reporter — adds exactly the `BTUSB_QCA_ROME | BTUSB_WIDEBAND_SPEECH` entry
this project called missing since August. It is in master and in no release this machine can
run yet: absent from `v7.0`, from 6.6.y and from 6.12.y. Everything the record said about
"no quirks entry" was true of the kernels it ran and false of master for six weeks. Every
such sentence is now version-qualified and names the commit. What that entry installs — the
QCA firmware setup and a reset callback — has never run on this device here; testing a build
that carries it is the obvious next experiment, and it is a kernel build on the laptop.

**`len 27 mtu 9` is not an overflow.** `__fill_isoc_descriptor()` splits a 27-byte SCO
buffer into three 9-byte isochronous packets; the debug line is that split, once per buffer.
"27-byte frames into a 9-byte endpoint" — in BRIEF, README, the bug report, three tools and
two exhibits — implied a transport-size violation the log never showed. The observation
survives intact: alternate setting 1, a 9-byte endpoint, sustained traffic before every
death. The mechanism claim does not, and it is withdrawn everywhere it stood.

Two softer corrections with it: "the first command into the stream is never answered … a
command into it does [wedge the controller]" becomes "the first command *observed* after the
stream starts gets no response" — a controller already wedged by the stream would look the
same, and both named dying commands are Disconnect; and "no software recovery exists"
becomes "every tested recovery failed".

Then the tools. The review ran isolated reproductions and found five defects, four of them
already in the register and one of them marked *done* by this side two days before on the
strength of a word count: `bt-usbstate` printed `idVendor` and still read port `3-3`. All
five are fixed with behavioural tests and a standalone proof: capture rotation now stops when
the free-space floor cannot be restored; the incident manifest names every file the sanitiser
refused; `bt-trial autostop` classifies from the journal and sends nothing to the controller
at shutdown, with the two tests that had pinned the probe replaced; `abort` refuses tracked
evidence; `uninstall.sh` removes the `.disabled` siblings. The autostop change is BL-08, the
operator's decision of 2026-08-22, finally in the code — and not yet deployed, because
deploying it changes what the laptop does at every shutdown and that step is his.

The spy that proved the passive path found one more probe nobody had listed. With the
trial's own `hci_alive()` calls removed, one `hciconfig name` still left at shutdown; its
grandparent was `bt-mark`, the journal-annotation tool, which had measured `responds=yes|no`
on every mark since August — three marks per trial from `bt-trial` alone, and every manual
step an operator ever stamped. It is probe-free by default now, `--probe` labels the mark
when it is used, and the trial harness puts the checkout's `bt-mark` and `bt-state` first on
PATH so the suite tests the chain it ships rather than whatever the machine last deployed.

### The follow-up: five gaps in the fixes, all real

The comprehensive reviewer re-checked the response by execution and found that every one of
this side's fourteen proofs passed — and that five edge cases just past them did not. A
passive shutdown with no logged timeout was recorded `survived`, including on a controller
that had gone silent and on an unreadable journal: the classifier had stopped asking and kept
asserting. `BT_TRIAL_PROBE=0` probed, because the test was "is it set" and not "is it 1". A
pre-existing file at a destination was overwritten by `install.sh` and then deleted by
`uninstall.sh`, under a summary that said no pre-existing file was ever modified. A host with
no sanitiser at all still exited 0. And `abort`, fixed the day before to refuse *tracked*
evidence, still deleted untracked directories — which is what freshly captured evidence is.

All five are fixed with tests and a standalone proof. The passive close has its own word,
`ended_unprobed`, that asserts nothing about liveness; opt-in means `1`; a colliding file is
kept as `.pre-qca9377-bt-hang` and moved back on uninstall, and the summary says how many;
no sanitiser is unpublishable; `abort` keeps the directory and `--discard` is the deliberate
deletion. Eight residual sentences — "any HCI command", "no harm", "CVSD is safe", "this
hardware falsifies", "finds no alternate setting 6 or 3", "not in a stable release yet",
"every tested recovery failed" — are corrected where they stood, each to what the record
supports and no further. *[Note, 2026-11-16: the count says eight and the list names seven; which
eighth sentence was meant is not recorded here.]*

Two things about how this went. The proofs the reviewer ran were this side's own, and they
passed in the reviewer's environment — which is the point of tracking them. And three of the
five gaps were the halves of findings this side had marked *fixed* the day before: the
tracked-only abort, the `.disabled`-only uninstall, the failing-sanitiser-only manifest. A
finding has the scope the reviewer gave it, not the scope of the fix that was convenient; the
register rows say so now.

### The fifth review, and the gate that never ran

A broad review of the whole project arrived after midnight: "high-quality investigation,
strong fault localization, incomplete causal proof". Most of it is assessment this side agrees
with — the next step is a kernel experiment, not more logging, and it must separate the QCA
firmware setup from the automatic reset that `dc16388d45ec` installs together; kernel version
no longer says whether a machine has that entry; the watchdog is an experiment harness and not
a cure. One paragraph was a finding: the CI log of a *green* run said `rg: command not found`
three times. Three assertions — the ones that keep retired sentences and project slang out of
the outward-facing files — were written as `rg … || true`, so on the CI host, which has no
ripgrep, the failed search became an empty string and the empty string became "nothing
found". They had passed on every push since the label gate was added on 09-14 and had never
once run. The suite's own rule — an analysis failure must never read as a zero result — was
broken inside the suite, by the tests that enforce rules on prose. They read `grep`'s exit
code now, and a fourth invariant forbids `rg`. The tool that found the evidence is new too:
`scripts/ci-log-search.sh`, because the lines hid inside a step that passed and a red-run
reader never looks there.

The reviewer re-read the response against the tree and accepted it, with three residuals in
the response itself: the new guard against ripgrep read only the one file and matched only two
of the ways `rg` can be spelled; the proof scripts written for outsiders hardcoded this
machine's path, and one could cache a failed download as a log; and the superseded document
still called itself a fix proposal while the record said the reset "destroys" a device that a
power-off brings back. All three fixed the same night — the last by replacing "destroy" in
seven current-facing files with what `EX-023` actually shows. A reviewer who checks whether
the response to a review was itself done properly is doing the job the register asks of
everyone here; both rounds are filed.

### The budget

The operator, reading BRIEF after a day in which it had been trimmed three times to stay at
200 lines: *"it appears to be very concentrated, and it feels like things are falling apart
already from there … compressed like under a heavy press."* His arithmetic: the one file
that says what holds is small against everything else read in a day, and 500 lines would
still be cheap. He was
right, and the day's log was the evidence: each trim had cut a *why* (the transliteration
rule lost its explanation; the recovery bullet lost a clause) and kept the fact, which is
the wrong half to keep. Budget raised to 500 lines. Two rules with it: never cut a reason to
fit a fact, and sections name their owner — the test-suite maintainer gets §8a for the rules
he paid for, written by him, pointing at his `lessons/` file rather than reproducing it. One
entry point, sections by owner, the long form one link away; a second brief under `tests/`
would have recreated the must-read-proliferation problem he had named.

### The bot

The list's CI bot answered both mails within ninety minutes of receipt, and the operator
brought the two replies in the next morning: *"We have input for patches."* Both mails said
FAIL three times. Read past the word: every build, smatch, scan-build, valgrind and distcheck
passed; CheckPatch's failure was the one quoted line the local run had already shown on 09-18;
GitLint's was hard tabs — the C quoted in both commit messages had been pasted with the tree's
own indentation, and B3 counts every one. That is the only thing a v2 would change, and whether
a linter complaint deserves a v2 before a maintainer has said anything is the operator's call,
recorded as open.

*[Correction, 2026-11-16: "within ninety minutes" was not established. The replies' times are
recorded as 22:05 and 22:10 on 09-19 with the time zone not settled; the repository holds no
mailbox headers that settle it. Against the 18:44 UTC send there are two readings, both open:
as UTC, 3 h 21 min and 3 h 26 min; as the mailbox's own clock (CEST), 20:05 and 20:10 UTC, 81
and 86 minutes. `BRIEF.md` §6 and `patches/bluez/README.md` give the same two readings.]*

The third failure was the one that needed the discipline. `TestFunctional` had produced
AddressSanitizer coredumps for both patches, in the same BAP transport tests, and a first
reading found no patched function in any frame — suggestive, since the two patches share no
file, but a suggestion is not a check. Patchwork keeps every check state and every bot comment
as public data, and `lore` blocks `curl` while patchwork's API does not, so a read-only script
asked the question properly: of the sixty most recent bluetooth patches, which BlueZ ones
failed `TestFunctional`, and on which tests? Twelve patches from ten unrelated series across
three days, one of them touching only `monitor/`, all on the same two tests. The bot's baseline
this week, not either patch. Two of those twelve series are other people's attempts at exactly
the crash the coredumps show. No reply to the bot is owed, and the script stays, so the next
"is this ours?" is a command rather than an argument.

The v2 was prepared the same night without being sent: a script derives it from the v1
files and refuses to write if anything below the separator moved, gitlint was installed
into the ignored cache and first made to reproduce the bot's own violation count on v1
before it was believed on v2, and checkpatch, `git am` and the mail builder ran on the
result. Whether those two mails go is the question the record leaves with the operator.

He did not take the recommendation to wait. He had found the pull requests the bot opens
on GitHub, seen red on both, and said what a GitHub contributor knows: *"Maintainer created
the CI scripts, so they should be followed. And we are one exception. For what reason we
should have an exception? … this is arrogance."* And he asked for it to be measured — a few
dozen merges, who reacts to CI errors, the exact workflow — and then whether a new version
can land in the same pull request, because a second one looked to him like disrespect.

The measurement answered both, and corrected both of us. The pull requests are the bot's
test bench: none of 1073 has ever been merged, the maintainers' own bot tells anyone who
opens one that the repository is "only for CI and testing purposes", and their source says
in a comment that "a resent series comes with a new series id" — a v2 is a new pull request
by their design, and there is no branch a contributor could push a follow-up commit to. His
model of the mechanism was GitHub's and does not exist here. But "wait" had been a judgment
delivered as if it were knowledge, and the data under it is mixed: forty percent of the
series the maintainer applied in two months carried a lint failure or warning, his own
among them, and the written maintainer rules exempt verbatim logs from the line limit — so
lint is advisory and we were never an exception; yet a contributor who wants to own their
CI result has exactly one outlet, a v2 by mail, and it costs the maintainer nothing. The
instinct was right, the mechanism was wrong, and the recommendation had not been checked.

He read that and sent the v2. On 2026-09-21 at 22:47 CEST both went to the list as two new
threads, `250` each, with a fresh app password used once on the command line and stored
nowhere — the same procedure as two days before, rebuilt, apply-checked and dry-run first.
The contributor's half of the bot's report is answered the way this project's maintainers
built it to be answered.

### Applied — and the v2 that was already moot

The bot's answers to the v2 came in the night: `0002` all green, every check including the
functional one; `0001` "couldn't be applied to the current HEAD". One fetch explained both.
The maintainer had applied **both v1 patches on Monday 2026-09-21 at 10:10 his time** —
`a734b0605` and `0bed9886c`, author Iaroslav Voitovych, message and tabs exactly as sent — in
the same push as his own CI fixes, six and a half hours before the v2 mails went. The adapter
hunk was already in the tree, so v2 could not apply; the a2dp hunk is a pure insertion and
would have applied a second time, which is why it passed. Thirty-eight days from the first
crash on 08-14 to BlueZ master, and every one of the survey's conclusions of that morning
confirmed by the maintainer's own hands: lint advisory, verbatim quotes exempt, v1 applied as
it stood.

The v2 was this side's mistake, and a specific one. The mails were rebuilt, apply-checked and
dry-run before sending — against the cached checkout at `c73fa2f9a`, dated 2026-08-19. Nobody
fetched. The rule the repository already had — "kernel version alone no longer predicts
behaviour; read the tree" — was broken on the BlueZ side the same day it was written into the
kernel ladder. `scripts/pre-send-check.sh` now fetches `origin/master`, looks for the subject
already in the log, and apply-checks against that tip; on the v2 files it says what the bot
said.

The operator did not take "applied" on trust either. Was it the real tree or a mirror; had one
v2 perhaps arrived before the merge and the other after, since one bot run passed and one
failed; and had the maintainer already dealt with the v2s, so that another mail would only be
more noise? Checked at the source: kernel.org's own `refs/heads/master` and its web interface
serve both commits; the sequence in UTC is v1 mailed, both applied six and a half hours before
v2 was mailed, then both bot runs; and the passing run passed because the bot's pull request
would add the same four-line guard a second time, at lines 2697 and 2702 of the same file —
git applies a pure insertion twice. Both v2 entries stand `new` on patchwork with nobody's
hand on them. So the "please ignore" reply proposed the night before is withdrawn: a v2 after
an applied v1 is routine for the maintainer, the bot has already said the first one does not
apply, and the correct amount of further mail is none. The states are watched instead.

### The kernel side, measured before it is walked

With BlueZ closed, the operator set the order for the kernel patch: learn the target tree's
workflow first, bring the patch to its final form, then test it running on a clean system
with the logging on and nothing of ours in the way, then an outside review, then send. The
workflow was measured the same afternoon, from the same patchwork project the BlueZ survey had
used, since kernel and BlueZ patches share it. Three hundred and twelve kernel series in two
months, a hundred and thirty-three accepted, and the shape is the BlueZ shape with the signs
reversed on the trailers: sign-off required, `Fixes:` on most, `Cc: stable` on a fifth, lint
and the VM testers advisory, acceptance silent in ninety-five cases of a hundred. One thing
was new. Four threads had the maintainer quoting an automated reviewer, Sashiko, run by
the Linux Foundation over every list submission — "Sashiko found a problem", and the
submitter answering it. Whatever this project sends will be read by a machine before a human,
and the maintainer trusts the machine enough to forward its findings. The outside review the
operator wanted before sending is therefore not caution; it is the rehearsal. The tips of
`bluetooth-next`, `bluetooth`, mainline and three stable branches were fetched into the cache
the same day, so "does it still apply" is a command again rather than a memory.

### The night the swap wedged the controller

The eighth death (`EX-045`) had run untreated for thirty hours and was recorded from the
journal and sysfs alone; the operator powered off at 00:54 on 2026-09-23 and the controller
came back clean. The kernel patch's runtime test was to follow: stock daemon, swap
`bluetooth.ko` for the module built from Ubuntu's own source, and watch the management
channel. The swap did not go. `bluetoothd` came back on its
own after `systemctl stop`, because a client asks D-Bus for it within a second; WirePlumber,
ModemManager and this project's own two capture services held sockets that made the kernel
re-load `rfcomm` and `bnep` the instant they were removed; `modprobe -r` with a list did not
keep dependency order; and the runbook's own loaded-module test, `lsmod | grep -q` under
pipefail, reported loaded modules absent, so the loop skipped them — the very trap this
repository's rules describe. Four fixes later the control module loaded, the daemon started,
and the trigger captured nothing: hci0 had an all-zero address and was DOWN.

The kernel log said when it had died: 01:17:06, at the **first** `btusb` re-probe, on the
stock module, before any swap had happened. HCI Reset — the first command a probe sends —
timed out after two seconds, and did so again at every re-probe after. No SCO, no
alternate setting, no audio: a driver reload on a healthy controller was fatal by itself
(`EX-046`). `bt-window` did not notice, because the line it keys on is never printed on
this path. This is the same fact the record already held from the other side — every reset,
rebind and reload tried on a wedged controller had failed — seen now on a healthy one, and it
is consistent with what the missing quirks entry withholds: without `BTUSB_QCA_ROME` a
re-probe has no firmware setup to run. The consequence for the test is plain. The module
cannot be swapped on a live system here; it has to be in place before the first probe, which
means the `updates/` module directory and a cold boot, and that is the operator's decision.
The consequence for tonight is a second power-off in an hour, caused by this side. The
tooling is kept, marked, and the drop-in restored so a plain reboot returns the machine to
exactly its pre-test state.

### Three readers, and two zeros that were not

The morning after, three external reviews of the held kernel patch arrived within hours of
each other, each formed on its own. All three said the one-line change was correct and
should go in; the first two independently caught the same overstatement in the message
(the pointer the code reads is not always NULL), the third asked for the stable inventory
to leave the message and for the patch to be regenerated and checked inside a real tree.
Doing that produced two false passes in an hour, both of this side's making. A new script
that swaps a patch's message "verified" an empty diff against an empty diff after a
`git show` wrote nothing; and sparse reported zero findings for a run the kernel had
quietly skipped because the distribution's sparse was too old. Both now refuse instead of
reporting, and the zero that stands — sparse, current, CHECK line present — is one that
could have been otherwise. The operator then gave the word for the runtime test the way
`EX-046` left open: the module in place before the first probe, and a cold boot.

### Two hours of use, a ninth death, and the test that needed a machine that does not exist

The patched module loaded from `updates/` on the next boot and the operator used the laptop
hard for two hours. Every management reply of those two hours was read back from both
recorders — once the reader had been taught, through two false zeros of its own, that btmon
prints the same record two different ways. Nothing regressed, and nothing reached the code
the patch changes: on a healthy controller that path opens only for an instant. The ninth
alt-1 death came during that use (`EX-047`), on the self-built module, unchanged — two bugs,
independent, as the record had always held. The operator then cycled airplane mode on the
wedged controller; the power-off itself failed and two USB resets left the device off the
bus (`EX-048`), once more only after an intervention.

A trigger for the needed timing was not written here. An outside reviewer's design supplied
one: a virtual controller that simply does not answer the power-off's command for a third of
a second. It needed two transport fixes on this machine, and then, on one kernel, the stock
module answered `0x00` and the patched one `0x0f` — the post-fix observation the third
review had said to claim only if seen. The message gained that one paragraph, was
regenerated in the tree, and every check ran again clean.

Along the way the record caught its own habits twice more: text on public `main` had
described the held finding's test case for two days (neutralised, recorded, the closing move
being the send itself), and an exhibit was once written on `main` for four minutes before
it was noticed and moved. Before sending, the operator asked for the patch README to be
brought up to date and for one more review focused on the submission itself, with the
reminder that the kernel's rules are not BlueZ's. They are not: the kernel wants a sign-off,
four recipients from `get_maintainer.pl`, and `Cc: stable` as a tag that must not be mailed
— which `git send-email` would have done by default.

### The shape

Four gaps, each one step past a gate that existed. The message scan stopped at the
message; the `.disabled` skip stopped at the second of three files; the exhibit label was
read by everyone, including a reviewer, and checked by no one against the header that
defines it; the R2-88 closure counted a word in a file instead of running the tool against
a fixture. None was found by the tool or the file that owned it — one by a collaborator's
eye, one by a verification tool run because a rule said to run it, one by an outsider
building on the error until it broke, one by a reviewer who ran the tool. The last two are
the argument for the outside reviews the operator insisted on: not that they found a defect
in the patches (none did), but that they found the places the record had trusted itself.

### The firmware that was never loaded (2026-09-24 → 26)

The kernel MGMT patch went to `linux-bluetooth` on 09-24 at 19:11 after four external
reviews; the list's bot passed 13 of 14 checks the next morning, the fourteenth
(`mesh-tester`) failing on all 122 other kernel patches of the preceding two months too.
Nothing was owed to it. The record of the send is kept separately.

The controller then died three more times in two days — `EX-051` (the dying command was
`0x0c1a` Write Scan Enable, not Disconnect), `EX-052` (the first death on `7.0.0-34`, with this
project's own capture sending two `GET_DESCRIPTOR` requests into the wedged device) and
`EX-053`, the first with a third headset model. `EX-054` left that last one untreated for
12 h 34 min: enumerated, silent at the USB layer, answering nothing. Twelve deaths, four
kernels, three headsets, one signature.

The operator asked for a source-level review by an outside reviewer rather than more
logging. The review (kept separately) retired two
attractive shortcuts — the 27 → 9+9+9 alt-1 framing is what the Bluetooth USB transport
specification prescribes, and the alt-3 flag alone is a no-op on a controller whose SCO MTU
is 50 — and pointed at `dc16388d45ec`, which gave this exact USB ID the QCA ROME setup path
upstream in August. Checking the reviewer against the record exposed an error of our own:
`BRIEF` §3 had called `EX-031` a CVSD control. It is a **wideband** link on alt 1 that
survived 17 minutes — set up by Enhanced `0x043D`, where all twelve deaths used legacy
`0x0428`. Why the kernel had chosen Enhanced then and never since led to the retained
captures: of 159 `Read Local Supported Commands` replies, 149 list 197 commands without
Enhanced Setup, six list 200 with it, all between 08-14 and 08-19
(`scripts/supported-commands-survey.sh`). The controller does not always boot the same.

That made the experiment obvious, and the operator chose the purest form: **E1**, a
`btusb.ko` built from Ubuntu's own `-34` source with `13d3:3503` given QCA ROME setup and
nothing else — no automatic reset, wideband and legacy `0x0428` and alt 1 left exactly as
they failed. Getting there took three new tools
(`prepare-ubuntu-ksrc.sh`, `build-btusb-module.sh`, `module-updates.sh --module btusb`) and
one honest caveat: even an unpatched build from the same source is not byte-identical to
Ubuntu's module (four helpers inlined differently), so behaviour is compared, not bytes.

The first E1 boot answered the question the stock driver had never let anyone ask
(`EX-055`): the controller had been running its **bare ROM firmware**, build `0x111`; the
setup loaded rampatch build `0x3e8` and the NVM, and the controller then advertised 202
commands including Enhanced Setup. That evening the operator put it through the calls that
had killed it: seven wideband links on alt 1, 15,273 buffers of exactly the old framing,
every hang-up answered in milliseconds (`EX-056`); by 22:28, 29 hang-ups, zero timeouts.
Twelve of twelve against none of twenty-nine is not yet a denominator — one boot, one
headset — but it is the first intervention in six weeks that changed the outcome.

The same evening produced a second harvest, above the kernel: a plain handsfree entry that
will not stick, a microphone volume that drifts to zero, the internal microphone kept as
default when a headset is chosen, a codec dropdown that vanishes, an input meter attached to
the wrong source (`docs/issues.md` U1–U6). The operator stopped the record twice to insist
that his impressions are not evidence — once withdrawing his own claim (U5: the codec choice
turned out to be per-device memory, `policy-bluetooth` in WirePlumber's state) — and every
statement there now carries **[log]**, **[operator]** or **[inference]**. To stop depending on
anyone watching, `scripts/bt-audio-policy.py` now records every change of the audio policy
from PipeWire's own event stream; on its first evening it weakened one of my own leads (the
profile/route "mismatch" behind U4 appears in A2DP too).

The current tree's wording was neutralised, public branches
reduced to `main` and the test maintainer's, and every repository backed up as verified
bundles, copied off the machine by the operator.

## The week the fixes left the machine (2026-09-27 → 10-02)

E1 ran three boots and 58 wideband and narrowband links without a single timeout, on two
headset models, where the stock driver had died in all twelve recorded instances. Then the
exact upstream entry, `dc16388d45ec`, was built for the running kernel as **E3**, installed on
the operator's word, and ran 16 links on two headsets — among them the Shure that had wedged
the controller in `EX-053` — with every hang-up answered and no `0x2005` event. The per-link
ledger (`scripts/sco-ledger.sh`) replaced hand-counting; a per-boot summary and a multi-boot
aggregate became exhibits `EX-057` and `EX-058`, named by the boots' ids after an outside
reviewer pointed out that an index selects a different boot after the next reboot — a defect
in the exhibit tool itself, which now separates the capture boot from the evidence boots.

The stable backport request went through four drafts and three review rounds. The reviewer
corrected the target set (7.1.y had gone end-of-life, 7.0.y was gone, 6.18.y and two older
longterm lines were live), a count (the twelve deaths span four builds, not five), a
denominator we never had ("twelve of twelve links" became "all twelve recorded instances"),
and the headset count of the E1 aggregate. The operator's own reading was harsher and
better: one line left hanging in an otherwise wrapped mail, a source citation flowed through
prose, a sentence that handed the maintainers work, and two paragraphs nobody tired could
follow. Every one was changed, and "applies" became *applied and built*: a matrix script
fetches each live stable line, resets a full checkout to its tip, `git cherry-pick`s the
commit — the operation the stable team performs, not `patch` with fuzz — and builds `btusb`
with `-Werror`; all seven lines passed (`EX-059`). The mail was sent on 2 October at 03:25,
over port 465 after 587 timed out on the local network, with every sentence tied to a
public exhibit. The same week the patchwork bot wrote that the MGMT status fix had been
applied to bluetooth-next as `86ef0f58bdec`, one file, one line each way, exactly as sent;
its record is kept separately by the operator's decision, and `main`
records the fact.

The CI failure that had decorated that patch turned into a contribution of its own. Every
kernel patch on the list since June failed the bot's `mesh-tester` on the same two cases;
the reading found a 2025 kernel commit that guarded the end-of-transmission advertising
disable with a list-emptiness check the mesh packet's own instance makes false, and a 2022
completion path that reports the wrong packet. Reproduced in qemu with the bot's own
testers, patched, 10/10 and 501/501 — and then a second outside reviewer found the hole the
tests could not see: extended advertising, which no mesh test exercised, was torn down in the
wrong order. Phase 3 rebuilt the fix on the kernel's own removal path, added the missing
tests to BlueZ's tester, and passed 23/23, 18/18 under valgrind, 50/50 across repeats. The
review of that revision found the next layer: a scheduler window the teardown had widened
from microseconds to HCI round-trips, a false sentence about bluetooth-meshd in a commit
message, tests that could pass without their scenario, and arithmetic in a side note. All
four held against the source. The series is held for a fourth phase; nothing has been sent.

Around all of this, the register kept growing from the operator's marks: a codec switch
under an active SCO link leaves the new codec without a link (U7, read from the HCI capture
with a new `capture-window` helper; device-dependent), nobody reconnects the headset after
Bluetooth is switched off and on (U9, a BlueZ policy gap), and the earbuds' mSBC silence
(U8) lost its "corrupted packet" explanation when the same message appeared on the MOMENTUM.
Four outside "research reports" arrived; all were generic or paraphrased from our own notes
with invented detail, and were set aside with their errors listed. The trial tool was found
to have lost a results row to a day-long journal scan and to reuse a trial number; its
verdict now comes from the error-priority index in milliseconds, the descriptive scan is
bounded, unclosed directories are set aside, and the installed copies — still from
September 18 — await the operator's install.

## The days the work learned to say "not yet" (2026-10-03 → 10-05)

**The stable team answered within a day.** The backport request of October 2 asked for five
lines; the reply queued `dc16388d45ec` for all seven live ones, 5.15 and 5.10 included. The
mail was relayed by the operator and checked against the public stable queue the same day, so
the record says "queued" because the queue says so (`EX-061`, `scripts/stable-queue-check.sh`).
The QCA9377 hang now reaches users with each line's next release.

**CI had been red for a week and nobody saw it.** An outside presentation review of the public
tree (10-02) noticed the badge. Every push since September 26 had failed: the suite refuses to
run while a trial is open, a trial had been open throughout E1 and E3, so nothing ran locally
and `devtools/save` printed "CI will run it on push" thirty times. Of the four failing
invariants, three were rule violations in that week's own code; the fourth was a real defect —
`journalctl --grep` exits 1 when nothing matches, and the new trial closer read that as an
unreadable journal, so every clean trial would have closed `unknown`. Fixed on an isolated
branch, proven green by CI, merged; the coverage exclusions that had rotted behind the red step
were re-derived the same evening.

**The front page was rewritten around what had been achieved.** The presentation review was
verified claim by claim — its file-level claims held; three details were off — and acted on in
two edits: README opens with the three accepted contributions and the QCA9377 result credited to
the entry's upstream author; a new `docs/STATUS.md` is the one dated page that says what is
current; BRIEF's nine stacked hand-off blocks went verbatim into this file; the register gained
a lifecycle table and the kernel MGMT fix as BT-8; nine broken links, the old plans' labels and
stale counts were fixed by a second, mechanical edit.

**U7 turned out to be a race, and the earlier reading was wrong in mechanism.** Reading all four
live-link codec switches from the retained captures showed the one thing that separates failure
from success: on the earbuds the headset answers `AT+BCS=` 16–30 ms after the Disconnect while
the old link's Disconnection Complete arrives 177–205 ms after it, so PipeWire's new connect
lands inside the teardown and is never retried; on the MOMENTUM the order is the other way
round (`EX-060`). U6 was located upstream (fixed in GNOME Settings 47, absent from Ubuntu
24.04).

**The mesh series met an architecture.** Phase 5 answered every finding of the second review
and found an older bug of its own (a power-off during a transmission left the scheduler stuck
for good). The operator then asked for an open-ended research review of the whole history of
Bluetooth Mesh in Linux before deciding anything. Its verdict, every cited list thread fetched
and verified here: the mesh transmit path has never had one ownership model, and other 2026 work
— a February race patch, an August lifetime series, a September cleanup by another author — has
been finding other pieces of the same missing state machine. So v3 is not sent as one series.
It is split into separate contributions in a reviewer-agreed order: a Tested-by on the other
author's cleanup first, a standalone BlueZ leak fix, the power-off fix, a question to the list
on what Count means, and the core ownership patches only after four prerequisites are settled.

**"Tested-by" had to be earned literally.** Phase 5 had proved the cleanup's *idea* with a local
equivalent; the reviewer pointed out that a Tested-by belongs to the exact posted patch. It was
applied unchanged, built against an identical control kernel and checked with a new case that
forces the failure: without the patch the rejected request stays listed, is later completed,
makes the next request go out twice and exhausts the handles; with it none of that happens.
The reply and the standalone BlueZ leak fix were prepared, linted and dry-run; they wait for
the operator's word. A second patch for the same power-off bug, by another author, surfaced in
the same search and is being compared with ours before anything is sent for that bug.

**Writing the state machine down changed what was known.** A separate document modelled two
coupled machines — the life of a request, and who owns the controller and the advertising slot —
with fourteen invariants checked against every revision and proposal. Two of its inferences were
then put to qemu as research gates and both held: the advertising-instance list is changed
without the lock it documents in several call paths, and multi-CPU runs show races on it; the
device-removal path permits a lock-order inversion that lockdep reports once the teardown is
kept queued. Those details stay unpublished until a patch exists. The gates also exposed a weakness
in our own evidence: phase 5's race-checker runs had used a single-CPU kernel, so "KCSAN clean"
meant little; the public page was corrected instead of defended.

**The desktop got instruments before the next manual test.** For every unfixed UI item the code
that decides what the operator saw was located at the installed versions and upstream reports
were collected (U1 is fixed in PipeWire 1.2, U4 lives in GNOME Settings 46's panel logic, U9 is a
policy declined upstream years ago). `tools/bt-ui-capture` was built, reviewed and switched on:
PipeWire's daemon log level, the kernel's SCO-socket debug, a recorder of GNOME Settings' UI
events from the accessibility bus and bus monitors, live; WirePlumber's and pipewire-pulse's
debug staged for the next login; everything undone by `stop` and `unstage`.

**Passwords.** Reading the local settings showed three revoked Gmail app passwords stored there
from earlier sends; they were removed, and sends now run through `git`, which never prompts.

## Two sends, and the patch that was applied twice (2026-10-05 → 10-08)

**The Tested-by went out on the exact patch.** The retest of the other author's mesh cleanup was
published first, as a kit anyone can rerun (`retest/mesh-tx-leak/`: a reproducer that needs no
fault injection — a Mesh Send while the adapter is powered off — kernel configs and 159 VM
logs; it also shows requests answered Failed being transmitted later on the unpatched kernel).
The reply took three outside review rounds and was sent reply-all on 6 October at 22:18, after
re-checking that bluetooth-next did not already carry the fix. The same search turned up
`87a49b610708` by another author, which says it fixes mesh-tester's "Send cancel" failures; it is
weighed before any further mesh work.

**The leak fix grew tests, and lost a wrong return value.** The standalone BlueZ fix was ready on
5 October as one patch: `mgmt_unregister()`, called from a notification callback, took the entry
off the list the walk would clean, so the entry leaked; unregistering the *next* entry freed the
node the walk had already saved — the 2015 crash, fixed then for a sibling function only. An
outside reviewer found that the draft still returned `true` for an entry already marked removed
by the other unregister functions, and asked for a reproducer. Four unit cases were written in
BlueZ's own `unit/test-mgmt`; without the fix they show the leak, the use-after-free under ASan
and the wrong return value. BlueZ still builds against GLib 2.36, so the asserts are the 2.36
ones. The three testers were rerun in qemu with full allocation stacks: 228, 3 and 2 leaked
`mgmt_register()` allocations went to 0, every verdict unchanged.

**The patch applied twice.** On 7 October the bot closed the pull request of the redundant a2dp v2
of 21 September as stale; the same evening the maintainer applied that v2 on top of its v1, and
BlueZ master now checks the stream twice in a row. A pure insertion applies again wherever its
context still matches — the `pre-send-check` written after the v2 mails would have caught the
resend, and nobody caught the apply. The script now checks a series in order and unfolds folded
subjects; a one-line cleanup is prepared and its sending left to the operator. The `shared/mgmt`
series was rebased onto the new master. The rule that came out of it: never send a respin for
lint alone.

**Four reviews, each checked before it was believed.** Two reviewer drafts of the commit messages
carried claims the runs contradicted (that a repeated single unregister used to return `true`;
that the unregister-all case leaks) and were rewritten from the logs instead. The fourth reviewer
ran the static analyzer the list's bot runs and found one report in the new test, absent from the
base file — a warning the bot would have posted on an otherwise clean run. It was removed by
keeping the expected counts in the test's own struct. The operator then read the patch file on
GitHub and saw the commit message's bulleted case list painted as deleted lines. Accepted history
was measured rather than argued: lists appear in 1–2 % of BlueZ and kernel Bluetooth commit
bodies before 2026, and small test additions are written as prose, so the message went back to
two sentences. "The previous patch", questioned the same way, turned out to be BlueZ wording
since 2007, used in a maintainer's own test commit this August.

**Sent.** On 8 October at 05:41 the two patches went to linux-bluetooth, threaded, after a
pre-send check against that minute's master and a dry run; both were on patchwork within minutes.
The app password was used on that one command, and the settings, history and git configuration
were searched for it afterwards.

**Applied the same day.** At 12:41 the list's bot passed all twelve checks, ScanBuild included,
the one the analyzer fix had been aimed at. At 17:20 the patchwork bot reported both patches
applied to BlueZ master by Luiz Augusto von Dentz (`ae23df052290`, `6f5eeb402d3b`). A
`git range-diff` against the sent commits shows both unchanged, message and code. The same
afternoon he converted `unit/test-mgmt` to the tester framework (`866b0b8b1`), keeping the six
unregister cases and their counts. Under twelve hours from mail to master, against two days for
the first BlueZ pair.
The four review rounds and the measured message conventions cost a day before sending and
nothing after it.

The same evening the last app passwords were checked: all seven used since September are
refused by Gmail. The check had looked inconclusive for days only because it used port 465,
where Gmail closes the connection mid-login; port 587 answers. A kernel update arrived too.
`7.0.0-38`'s stock btusb lacks the QCA9377 entry, and E3 exists only for `-34`, so a plain
reboot would have brought the original hang back. That is why an Ubuntu-side request for
`dc16388d45ec` is now proposed.

## The spinner that never came back, and three sends (2026-10-09 → 10-10)

**A missing spinner was not a dead controller.** On 9 October the Bluetooth panel showed no scanning spinner. The obvious reading, the old hang returning, was wrong: the controller was serving links and calls. What the traces showed was that the kernel itself had refused every scan request with Busy since 4 October at 10:26:11.

The cause came from the captures and the source together:
- E3 gives this device `BTUSB_QCA_ROME`, and with it `HCI_QUIRK_SIMULTANEOUS_DISCOVERY`.
- Under that quirk, two code paths can end a discovery cycle. When the controller's Inquiry Complete lands between the LE scan-off command and that command's Command Complete, each path leaves the stop to the other, and nobody stops it.
- It had happened twice in that boot's traces. On 10-01 at 03:51:27 it lasted 8 h 18 min, until a suspend cleared it unnoticed; on 10-04 at 10:26:11 it was still stuck. A call was up only the second time, so a call is not required.
- `scripts/discovery-stop-race.py` reads every cycle's ending, and `EX-062` is the exhibit.

It is a race in core code, on any adapter with the quirk, and has nothing to do with the alternate-setting fault.

**Already fixed, but not where it mattered.** Jiajia Liu's `96d006ae6445` (v7.2-rc1) fixes it, and it is in 7.1.5+, 6.18.40+ and Ubuntu's `7.0.0-38`. It is not in 6.12, 6.6 or 6.1, which are exactly the older lines the queued `dc16388d45ec` backport reaches. That backport would hand those users this race along with the fix for their hang. The same evening a reply on BlueZ issue #1554, whose reporter had the same symptom, pointed to the fix; the reporter's own capture showed the same ordering. The rule changed that day too: kernel findings are now recorded on `main` as they are found, and the work held separately since 09-17 is being ported back as new commits.

**Three sends on 10 October.**
- **The backports.** Each was built on its line and tested with a new `mgmt-tester` case that forces the race in qemu. The case fails on every line without the backport and passes with it. The stable request went out at 04:25 as three mails.
- **A BlueZ leak fix and test series, at 05:18.** Writing that case exposed a leak in BlueZ's emulator: five mgmt-tester cases and one l2cap-tester case leak a hook. So the BlueZ fix went out with the three-patch test series, which applies with or without it.
- **The CI marks that came back.** The list's bots answered with three red marks, none of them ours: a smatch warning at upstream `btdev.c:479`, a pairing timeout that failed the same way on an unrelated patch, and the kernel bot's apply step on a stable backport. We were clean by scope, not by checking. The rule that came out of it: before any send, run the receiving project's CI locally on the base and on the base plus ours, and judge only the difference. A failure that is theirs is a candidate fix of its own.
- **Two near-misses, found by an outside reviewer, not by us.** The stable note had three lines over 72 columns, and the mails nearly went to a maintainer's sign-off address instead of his MAINTAINERS one. `scripts/mail-lint.sh` and `scripts/get-maintainers.sh` existed for both and were not run; BRIEF §8 now lists the tools that were forgotten.

The same morning E3 was built for `7.0.0-38` and placed in its `updates/`, ready for the first boot of the new kernel. A later codec-switch session on 10-10 also showed a SCO connection being reused while the previous one was still being torn down, an extension of `U7`. It is not yet written up.

## The bot's noise, reproduced (2026-10-10 → 10-11)

**The lesson that started it.** The list's bot answered the two BlueZ series of 10 October
with three red marks: a smatch warning on `emulator/btdev.c:479` on both, a TestFunctional
failure on one, and `pre-ci_am fail` on the 6.1.y stable backport. All three were read off the
bot's comments as upstream's, and that reading turned out right — but it was reached by
reading, not by checking, and a lone local run would only have repeated the bot's noise. The
work of these two days was to be able to tell our findings from theirs by measurement: run
the bot's checks on master and on master plus the patches, and class every line NEW,
PRE-EXISTING or FIXED. **Where it ran:** not on the laptop, and not in the laptop's
sessions. The whole of this chapter's work was done in a separate session in a cloud build
container — an ephemeral Ubuntu 24.04 machine with four CPUs, no Bluetooth hardware, no
`/dev/kvm`, and, as it turned out, a kernel without the `AF_ALG` interface — on the public
branch `ci/upstream-ci-local`, with nothing sent anywhere. The laptop's trial state, journal
and tooling were untouched throughout; the container's own state (fetched trees, built
kernel, installed packages) is not part of the repository and dies with it, which is why
every claim in `results/ci-local-2026-10-10.md` carries its command and its output, and why
the container-only pieces were saved under `results/ci-local-2026-10-10/container-setup/`.

**The bot's source, pinned.** The BlueZ and kernel bots are one GitHub Action, `bluez/action-ci`,
run inside a container image whose Dockerfile fetches `checkpatch.pl` from the kernel's master
at build time, pins smatch and sparse to commits, installs `pytest-bluezenv` 0.1.9 and starts
from Ubuntu 26.04. Two things the code showed that the comments never did: the bot's GitLint
uses its own configuration, not BlueZ's `.gitlint` (title limit 80, `Fixes:` and URL lines
ignored), and CheckSmatch posts every smatch line on a file the series touches without looking
at the base — which is exactly how an upstream line at 479 became our warning. The BlueZ
`workflow` branch still names the action's old home; the check it posts exists only in the new
one, so what ran is known by elimination, not by a log.

**The reproduction.** `scripts/ci-local.sh` runs the bot's recipes twice and compares with line
numbers stripped, so a warning that a patch pushes down the file is not a new one; the base
side is cached per master commit. On the leak fix and on the series every check came out PASS or
PRE-EXISTING: 45 smatch lines and 95 analyzer lines pre-exist in master, none is ours, and the
`btdev.c:479` line is reproduced word for word. Two scratch patches, one with a checkpatch error
and one with a planted array, came out NEW — a check that cannot be seen to fail proves nothing.
The kernel mode applies an `[x.y.y]` backport to the newest tag of that stable line and reports
the bluetooth-next failure as expected; on the 6.1.y backport it prints the bot's words, because
`96d006ae6445` is an ancestor of bluetooth-next master, and the upstream fix itself
reverse-applies there. Eight other people's stable backports on patchwork got the same reply.
Why the 6.12.y and 6.6.y mails got no check at all is not established: all three were `new`
when the bot ran; five hours later the kernel.org automation superseded two of them — three
mails with one subject are read as three revisions of one patch.

**The VLA.** A one-line removal was prepared, not sent: `send_cmd()` has two callers with at most
two iovec entries, so the array gets a fixed size. The precedent, a September gatt-server fix
"for CI VLA warnings", was applied without a human comment. ci-local shows the line FIXED and
nothing NEW; the emulator testers in QEMU under software emulation — mgmt, l2cap, sco, four
mgmt rounds a side, and on the afternoon of the 11th the other eight of the kernel bot's
eleven — change no verdict, and the one case that failed on each side was a different LL
Privacy accept-list case each time, the family the earlier runs had already seen vary. The
patch is held until the maintainer answers the two series.

**The pairing test could not be run here.** The functional harness gives each guest its
emulated controller from a `btvirt` on the host over a virtio console; that controller never
answered the kernel's first command, so every run died in setup, with `--vm-timeout` 60 or
300. The harness also always asks QEMU for the host CPU model, which TCG refuses; a local
change to the installed copy got the guests to boot, no further. For a day the results file
blamed software emulation, the visible difference from the bot. It was wrong: on the
afternoon of the 11th a two-minute probe sent one HCI command to the host `btvirt` by hand,
and the BR/EDR-only socket answered in a millisecond while the LE-capable one dropped the
connection on the first byte. The emulator creates an LE-capable controller only with the
kernel's `AF_ALG` crypto interface, and the container's kernel has none; it closes the
client without a word. The guest kernel has the interface, which is why the testers' in-guest
emulator worked all along. So the TestFunctional failure stays flaky on the bot's own record —
the same test, the same awaited line, on an unrelated patch 16 minutes earlier, with a pass in
between — and its rate is unmeasured. The script for measuring it waits for a machine with a
distribution kernel and `/dev/kvm`.

**Four mistakes, each with a rule.** The first results commit carried the patchwork reads with
their mail headers, the relays' addresses included; the repository's address scan refused
them, and the refusal passed through a pipe whose exit status came from `tail`, so the push went
out. The files were republished through a publisher that drops the headers and runs
`tools/sanitize-logs.sh`, but the history still held them. On the operator's decision the branch
was rebuilt, with one rule set first: no force-push without a dated backup of the branch pushed
to the separate remote and verified there (BRIEF §7); the backup is
`ci/upstream-ci-local-backup-20261011-144932-utc`, the rewrite was pushed with a lease, and the
headers appear in no commit of the branch now. Second, a running shell script must never be
edited in place — bash reads it as it runs; a copy is edited and renamed over it. Third, a
process-killing pattern that matches its own command line kills the shell that issued it; kill
by process id. Fourth, the harness failure above was attributed to the one difference that
could be seen, no KVM, and the attribution was committed and pushed as if it were a finding; a
cause is not the most visible difference, it is what a probe of the failing component shows,
and the probe was cheaper than the paragraph. None of the four touched the evidence; all four
are written down so that they are not relearned.

## A silent speaker, and the captures that were being deleted (2026-10-11)

**The speaker.** Past midnight on 11 October the operator switched the Tronsmart T8 to SBC-XQ, and it went silent; back on SBC, it played. An outside reviewer sent an investigation within the hour. It sorted the possible failures into three cases: a configuration the speaker refuses, a stream that never starts, and valid packets the speaker does not play. It proposed new captures to tell them apart.

No new capture was needed: `bt-trace` had recorded everything. The speaker had accepted both configurations and started both streams:
- SBC-XQ was Dual Channel at bitpool 39, 504 kb/s;
- plain SBC was joint stereo at bitpool 53, 357 kb/s.

Its own cached record advertises Dual Channel up to bitpool 53, so the host had asked only for what it was offered. The reviewer's suggestion that the speaker also offers AAC did not hold for this unit.

**The scan that changed the question.** A new script read every SBC frame's scale factors (`scripts/sbc-frame-levels.py`).
- The host had sent real sound on SBC-XQ only for the Settings test sounds.
- Ten minutes of Chrome "playback" on plain SBC were encoded silence from the first frame to the last.
- So the comparison the operator had made by ear, Chrome on one codec against Chrome on the other, could not separate the codecs. Only the test sounds can, and whether they were heard is the open question (`U10`).

The project had met this speaker before: the August dropout in `EX-030` was already on the SBC-XQ endpoint.

The operator's position is that the fault, if confirmed, lies in why Linux offers SBC-XQ at all. A speaker that cannot play what it advertises is handled today by a per-device quirk list. The decision path, not a local switch, is what is worth understanding and contributing to.

**The captures.** Looking for the evidence showed that `bt-trace` was at its limit of 400 files and deleting the oldest at every rotation, about every eleven minutes during audio. Captures the investigation still cited were being lost while the project watched. The operator called that unacceptable while the work is active.

The same day `scripts/bt-trace-archive.py` began compressing every closed capture into the git-ignored `archive/bt-trace/`:
- each archive is verified by decompressing it and matching the SHA-256;
- it never deletes;
- the budget is 10 GB.

One T8 capture went from 33 MB to 0.6 MB, ordinary traffic about tenfold. The tool's proof includes a compressor that corrupts its output, caught by the verification and never renamed into place.

**The rules that came with it.**
- Committed evidence is the incident window, complete inside it and nothing outside, because public space serves everyone. Evidence is never deleted, fixed bugs included.
- The address rule was relaxed: real addresses may be kept separately. Public files carry pseudonyms from a separately kept table. The manufacturer prefix is kept, the device part is random, and each device keeps one pseudonym for good, so logs stay consistent across files.
- Building that table showed that a raw capture carries more than addresses. The T8's reconnect hands the stored link key to the controller in clear. A whole raw capture is therefore never published; cut windows are, with the keys blanked.

**Nothing only on this disk, with exceptions.** The operator then asked for everything written to be pushed somewhere, kept separately where not public. A survey of every tree (`scripts/unpushed-survey.py`) found the project branches all on a remote. It also found 31 commits that existed nowhere else, inside eighteen upstream kernel and BlueZ checkouts under `cache/`, where the patches had been built and tested.

Pushing those trees would have copied gigabytes of upstream history. So their commits were exported as patch files with their bases (`scripts/export-local-work.py`, 3.2 MB) to a separate branch. The operator added the exceptions the same hour: GitHub space is not for bulk. The capture archive, upstream trees and build outputs stay local on purpose.

**The archive's first numbers corrected the estimate.** Two October captures had compressed 10× and 56×. The archiver, oldest first, began with the 26 September headset sessions behind E1 and E3, and those barely compress at 1.4×: SCO audio is already compressed. The projected total rose from one or two gigabytes to somewhere near the 10 GB budget. The budget stands. If it is reached, the archiver stops and the operator decides; nothing is deleted.

**The reboot.** At 16:26 the laptop restarted into `7.0.0-38`, with E3 in place for it. The boot log shows the QCA firmware loaded, which keeps the original hang away. The kernel also carries the BT-9 fix. (⚠️ Corrected 2026-10-14: this used to say the reboot ended the stuck discovery of 10-04. The operator's adapter power cycle had already ended it on 10-10 at 15:02; the captures are cited in `docs/STATUS.md`, BT-9.) The archiver's timer had been transient and did not survive. It was found missing and restarted at 17:02.

**A coherence pass over the foundation documents** followed. It found, among other things:
- README counting "three fixes, two in BlueZ" above a table of four;
- the issue register's "current state" dated two days before its newest entry;
- the evidence guide still saying captures averaged 2 MB and that no tool could scrub one;
- the machine section still telling the reader to boot `-34` from GRUB.

Each was corrected against `STATUS.md`, the one page that says what is current.

**Two weeks of unanswered notes.** The test-suite maintainer had written ten notes since 28 September; the last reply to them was dated 24 September. The work in them was large:
- a decoy world in which the suite's verdicts no longer come from the machine it runs on. On `main`, 387 calls reached real machine tools, among them 20 that wrote trial lines into the laptop's real journal; on their branch it is 0;
- mutation testing of the suite itself;
- an exact trace of every file the suite touches;
- the suite grown from 831 invariants on `main` to 1028.

Their ready part, 29 commits on `main`'s own `55bcb80`, was green in CI and fast-forwards. A trial merge showed the postponed documentation branch combining with it without a conflict.

**And one of the notes had been right, at cost.** Their "urgent" note of 29 September said the shutdown path of `bt-trial`, as installed, could lose a trial's row: it counts the trial's timeouts with a full kernel-journal read before closing, and a ten-day boot's read can outlast systemd's stop timeout. The fix sat on their branch. The E3 trial on `-34`, ten days from 1 October, ended at the 16:24 shutdown with no row, no closing files and no log line. The same files reopened as "E3 #1" on the new boot, unchanged.

The row can be rebuilt only in part. The journal of that boot starts at 6 October 20:23. journald had discarded the first five days during the boot itself, to keep its 20 GB of free disk on a disk 95 % full. The journal archiver saves a boot only after it ends. The lesson is older than the fix: a note that says "urgent" is evidence too, and two weeks unread is how a known defect gets to happen.

**Evidence kept can cost evidence lost.** The same arithmetic turned on the capture archive within the hour. Every gigabyte it wrote came out of journald's 20 GB margin, with 21 GB free. Keeping captures would have spent the running boot's unarchived journal. The archive was paused at 17:23. Each store on this disk has its own floor (journald 20 GB, `bt-trace` 15 GB) and none of them knows about the others. Space is freed for real by deleting the raw originals already archived and verified, which `bt-trace` would delete anyway, and that is the operator's call.

## The suite on main, and the laptop's deploy rehearsed (2026-10-16 → 10-17)

**main took the test branch.** On 16 October `main` re-made the test-suite branch's 29 ready commits as its own and added the budget on the closer's enumeration read. The decoy world, the machine tripwire, the watchdog fix that stopped the suite resetting a real USB device, and the shutdown fix to `bt-trial` were on `main` from then on. What `main` still lacked was examined the same day, with one question in mind: is it safe to deploy the current tools on the laptop, which still runs the 2026-09-18 copies?

**The laptop's installed version, found.** The 09-18 tools are the last commit of that day, `cccf0fe`: its `bt-trial` is the blob STATUS found installed. Of the 68 files `install.sh` deploys, 53 were byte-identical to the deploy candidate, among them every configuration file (modprobe, udev, journald, bluetoothd) and every unit but `bt-trial-auto.service`. The deploy changes 15 files from `main` as it stood (17 with the ready branch's two `.git` fixes), and the installer and uninstaller themselves have changed.

**Three things a deploy would have done, that no test had shown.**
- *The row could still be lost at shutdown.* The close calls `bt-state` and `bt-mark` where they are installed. The suite's PATH guard answers both names with silent stubs, so no test had ever closed a trial beside the real ones. The real `bt-state` counts the whole boot's kernel journal with no budget, and it ran ahead of the results row. With the two tools on the PATH as `install.sh` lays them out, the suite's own slow-journal close was killed at its budget with no row written. The row is now written before them.
- *Deploying `bt-trial` alone would be a partial fix.* The laptop's `trial-summary.awk` refuses the `ended_unprobed` result the new closer writes, so `bt-trial report` would stop at the first quiet shutdown. The laptop's `bt-mark` still sends an HCI command at every close. The tools go together or not at all.
- *An upgrade took the project's own files for foreign ones.* `install.sh` keeps a differing file at a destination as `<file>.pre-qca9377-bt-hang`, and the uninstaller puts it back. On an upgrade, every differing file is the project's own older copy: 15 of them on the laptop (17 with the ready branch) would have been kept as "not ours", and an uninstall would have restored the 09-18 tools and unit. With the first-install stamp present, they are now replaced in place.

**The round trip had never run.** CI's system round trip, the only test of the installer's apply branch on a real system, printed "skipped" and passed on every run. It asked `systemctl is-system-running`, which exits non-zero for `degraded`, and a CI VM commonly is. Asked instead whether systemd is PID 1, it ran for the first time on 16 October, and passed.

**The deploy, rehearsed.** `tests/system-upgrade` does on the CI VM what the laptop's deploy will do:
- it installs `cccf0fe` for real, and the old `bt-trial` opens a trial (once more under the old `bt-mode experiment`);
- it deploys the candidate over it with `--tools-only`, then runs `daemon-reload`;
- it stops `bt-trial-auto` as a shutdown does, then uninstalls.

Its 17 checks pass in both modes: the deploy ran only file operations and changed only the 17 files; no `.pre` copies; units, the open trial, the mode stamp and the three moved-aside files untouched; the new closer closed the old trial inside the 30 s stop timeout and wrote its row; and after the uninstall every watched path was as before the old install. With the old installer put back, the rehearsal goes red on exactly the `.pre` copies. What it cannot show is the controller, the E3 module and the laptop's kernel; a tools deploy touches none of them. Nor does it run the capture daemons: on the VM `bt-capture` and `bt-usbmon` exit with status 1 at once and are restarted by their own `Restart=`. Its unit check caught one of them in a different phase on each side of a deploy step, three times on CI, and went red; it now compares each unit as up (running, or systemd bringing it back) or down.

**The measurement of the change.** Of the 486 lines the deploy changes in shell, 10 never ran in the suite: seven are artifacts of bash tracing (case labels, a continuation line, a tool run through a symlink), and three are real gaps (`bt-exhibit --boots`, one build-label branch of `bt-trial`, the installer's line for a file that already has a foreign copy). A mutation pass over the same lines (`devtools/mutate --lines`) killed 92 of 110 mutants. Of the 18 survivors, 15 change no output a real run makes or are accepted with a reason, and 3 were decisions nothing checked. One of the 3 was the sanitiser loop in `bt-incident`: changed to skip every file, the manifest still said `sanitised=yes`. Each of the 3 now has a check.

**The documents against the code.** Three readers checked about 495 claims in the test documentation against the code and found about 55 that no longer held. The most consequential: the rule "every `bt-trial` call goes through `trial()`" had stopped being true, though the protection it describes held through five wrappers. A check now requires each wrapper to set both places `bt-trial` writes, and the incident tree is declared for the whole run.

**And the step the rehearsal could not reach (2026-10-18).** The main maintainer's check of the 10-11 shutdown found the whole journal ending 3 s into the close, and that close writing no trial file at all. Whether the new closer would save the row there depends on what it does before the row. One step had never run in any test of a close: whenever the trial saw a SCO setup, the closer decoded every capture in both capture directories with `btmon`, whole, before writing the row and with no budget. On the laptop each directory keeps up to 400 captures, and a `btmon` pass over the trace directory had taken over ten minutes on 09-24. The rehearsal's trial saw no SCO and had no captures. A trial with a call in it is the trial the investigation needs, and it was the one whose row the close could not keep. A suite check with a slow `btmon` was red first (rc=124, no row); the decode now runs after the row and after `bt-state` and `bt-mark`, where a kill costs only `sco-params.txt`.

## Two cleanups sent, and what the decode had already cost (2026-10-18)

**The two BlueZ cleanups went out.** A1 removes the second copy of the a2dp stream check that the applied v1 and the redundant v2 left in a row. A2 replaces the variable length array in the emulator's `send_cmd()` with `newa()`, which clears the smatch line BlueZ's CI posts on every patch touching `btdev.c`. Four outside reviews of the 10-13 versions changed three things. A1 lost its `Fixes:` tag and got a shorter title. A2 dropped its fixed bound and `assert()`: under `-DNDEBUG` the assert would vanish and leave a future third caller an overflow. A2's subject stopped naming the tool. Both were re-tested on the new master: 0 of 5196 tester verdicts and 0 of 1852 unit case names differ from base. The first count of the testers' totals was wrong (845 of 866), and so was the claim that this repository's CI had checked them: it checks the repository, never BlueZ. Both were corrected and the summary logs published before the send. The mails went at 06:39, each alone, to the list only (patchwork 14897668 and 14897669).

**The resend rule was wrong, and the project's own record showed it.** It said: resend as v2 if neither patch is applied when the bot closes its pull request. On 2026-10-07 the bot closed PR #2559 with "it must be resent", and the maintainer applied that same patch later the same day: it is the second check A1 now removes. Each patch is now judged on its own, by master, its patchwork state and replies on the list.

**The decode's cost, found on the laptop.** The test-suite maintainer's red-first check showed the closer could lose its row inside the SCO decode. The evidence directory showed it already had. The two capture directories held 25 GB and 23 GB. Trial 14's close of 2026-09-26 spent 53 minutes in the decode before its row. Trial 15 has no row: its close of 2026-09-30 stopped inside the decode, after the first directory's header. The 10-18 note to the test-suite maintainer had blamed "other tools" for trial 14's late write; it was this decode. Timed read-only on the open five-day trial, the reads before the row take under 0.3 s each, except the kernel read: about 20 s, at its budget. So with `main`'s tools a close writes its row about 21 s in. The installed 09-18 tools still decode first, and this trial has had calls: the next shutdown before a deploy will very likely lose its row as trial 15's was lost.

**And the decode had never worked.** No trial's `sco-params.txt` had ever held a record. The laptop check the test-suite maintainer proposed, run the same morning, cleared their suspect: `btmon` decoded both captures to the end. It found the cause one layer up. Written to a pipe, `btmon` fits each header line into 80 columns, and the setup comes out as `< HCI Comman.. (0x01|0x0028)`. The tools set `COLUMNS=200`, which `btmon` ignores; its own `--columns=200` gives 4 setups where the closer's way gives 0. Seven tools decode this way. Two can never match what they look for (`bt-trial`, `bt-sco`), three fail in part (`bt-actions`, `bt-capdiff`, `capture-window.sh`), and two match only lines that are never shortened. Every test passed because every `btmon` stub printed the full names. Trial 14's file says "no setup" while its capture holds both, the first answered and the Disconnect after it not; trials 01 to 03 say the same and can no longer be checked. The one conclusion that rested on a "no setup" from these captures, U7's, was re-read at full width and stands.

**Every submission, re-checked upstream the same day.** Most rows only moved forward. The 10-17 stable release candidates carry the BT-8 and BT-9 backports for 6.6 and 6.1 and the QCA9377 entry for all four remaining lines. 5.15 and 5.10 get the entry without the BT-9 fix, and rightly: the code that fix repairs first appeared in v6.1. The bot passed A1 everywhere. It failed A2 on one functional case, the pairing test this project had already rated flaky on 10-10, but that harness runs the very emulator A2 changes, so flaky is the likely reading and not yet an established one. That afternoon a second look settled it from the bot's own record, once our survey script read the bot's newer failure format: the case had failed alone on seven patches in ten days, and Pauli Virtanen had posted its fix on 10-10, the evening the project first rated it flaky. One record was wrong: the 10-14 answer on BlueZ #1554 was written down as the reporter's, and it came from a second affected user; the reporter, whose capture we had analysed, last wrote in 2025. Ubuntu's next kernel, `-39`, has sat in proposed since 10-01 without the entry, and no Launchpad bug asks for it.

**The trial was closed by hand rather than left to the shutdown.** With the installed tools the next shutdown would very likely have lost the five-day trial's row, so its record was taken first: two read-only snapshots, then, at the operator's request, a close with `main`'s own closer run from the checkout, passive and row first, its broken decode replaced by one at full width. The row says what the ledger had said: 13 mSBC links, 0 timeouts. The decode said something new. All 13 requests are identical in both capture paths, and identical to the requests stock trial 14 sent before its controller died. Reading the installed tools for that close showed what every shutdown with a trial open had been doing since September: its passive close was never installed, and it sent the controller up to four Read Local Name commands. And the `bluetoothctl` calls of the snapshots and the close crashed the capture's `btmon` three times in six, each crash right after the monitor recorded `bluetoothctl` opening its management socket. BT-4 had been blamed on probes; this was a trigger that sent the controller nothing.

## The suite on every core (2026-10-18)

**Why.** On 09-24 the operator said the suite "takes more and more time every time": a gated commit on the laptop took 10 to 25 minutes. Of the five-item acceleration task that followed, only the first (no verdict from the machine) was done. By 10-18 the suite had grown from 497 checks (08-15) to 1012, and one run took 104 s here. The laptop has 16 cores and used one. The operator asked for parallelism first, and for no run to be cut.

**What made it safe to split.** The suite is a setup (guards, tripwire, declared machine, snapshots) and 32 sections, the last of them the run's own report. Run alone, with only the setup above it, every section but six gave the serial run's verdicts. The six read something an earlier section had built: a fixture repository, a constant, `farm_dir`, a capture-diff stub, the awk probe. Four of those moved into the setup; two run after the section they read, in the same worker, and say so under their heading. The first parallel run found two more, one of them by the tripwire: the publish gates had driven `bt-incident` through a stubbed environment built in the watchdog section, and without it 39 calls reached `systemctl` and `journalctl`. The isolation layer caught a dependency the authors had not known was there.

**How it runs.** Each unit of work is a fresh `tests/run-tests` started from the caller's environment, which builds its own setup, so a section sees exactly what it saw alone. The parent takes the snapshots, prints the sections' output in file order, merges counts, tripwire logs, leftover processes and the NOT ASKED notes, and runs the report once over the whole run. At first the instruments (coverage, awk and Python coverage, comprehension, the decoy world, mutation) asked for `--serial`; see below for how they came to run in parallel too.

**What it measured.** Compared check by check, the two modes made the same 1012 checks in the same order; a parallel run adds one, that every section finished in exactly one worker. On 4 cores: 104 s serially, 41 s with 4 workers, 76 s with 2, and 43 s with 16 workers on the same 4 cores (the work is processor-bound). The floor is the longest unit, the watchdog section and the one that runs after it, about 23 s. The laptop is not yet measured.

**In CI.** Every step ran in one job, one after another: about nine minutes, most of it five runs of the suite under five instruments. None is cut, as each reads one trace of one process; the steps were split across six jobs that run at once (suite, coverage, awk coverage, Python coverage, isolation, system), each with the same preamble. The suite step went from 63–75 s to 25 s, and the whole run from about nine minutes to four. The split's first run showed a cost the old order had hidden: the system job started ten seconds after its runner booted, the round trip and both rehearsals met systemd still `starting`, skipped, and passed. They now wait for the boot, and CI runs them with `BT_SYSTEM_TEST=required`, under which a skip is a failure.

**The instruments on every core.** After the split the slowest jobs were the instruments, each a serial run of the suite under a trace. Awk and Python coverage already wrote one profile per process, so a parallel run changed nothing for them but the time. Bash coverage did need a change: a worker sourced its sections from a pipe, so xtrace attributed their lines to `/dev/fd/63` at offsets. A worker now sources a copy of the section's lines, padded to their own line numbers and named `tests/run-tests`, so the trace, and any error message, names the real line. Measured against serial runs of the same tree, a parallel run covered every line, awk statement and Python line the serial run did, plus the parallel runner's own lines: bash 87.9% against 87.1%, awk 90.2% against 90.1%, Python identical. On 4 cores: bash coverage 120 s → 56 s, awk 162 s → 97 s, Python 119 s → 45 s, comprehensiveness 118 s → 53 s. The decoy world runs in parallel too, as its four detectors read the world rather than a process. One run had to stay serial, as a parallel run cannot show a section that breaks a later one, which gets a fresh process: the run that names the suite in CI is `tests/run-tests --serial`, in a job of its own. Comprehensiveness got a job of its own as well. No run was cut and none was added: eight jobs, the same seven runs of the suite.

**A check that judged nothing, found by the comparison.** The comprehensiveness tables differed in one cell between a serial and a parallel run: the watchdog's branches, 186 against 184 of 202. Seven more coverage runs showed the same wobble in serial runs, so parallelism was not the cause. Three lines of the watchdog were reached in some runs and not in others: the no-probe branch of `hci_alive` and the "recovery attempted; cannot verify" outcome. The test stopped the watchdog at "cannot be confirmed", which the watchdog prints at startup, so in about half the runs no recovery had run yet when it was stopped. The check after it, "an unverifiable recovery is not counted as a failure", then passed with no recovery to judge. A watchdog that counted the unverifiable answer as a failure passed it 1 run in 6. The test now stops at "suppressed by cooldown", the next threshold after the recovery's answer has been counted, and a new check requires the recovery to have run. The same mutant now fails 6 runs in 6, and the real watchdog passes 6 in 6.

**And what running it to a recovery exposed.** The no-probe scenario's copy of the stubs had left out the `python3` spy, and its farm linked the real one in. While the scenario was stopped at startup that cost nothing; run to a recovery, the watchdog's USB reset program ran in the real interpreter against the declared usbfs root, and failed there. The decoy world did not see it, as `python3` is not a machine tool. The strace audit did, on its first parallel run in CI: on an Ubuntu runner, Python's crash hook answered the failure by reading apt and dpkg state, 30 machine accesses outside the allow list. The audit runs on the working branch only, so the ready line carried the leak for one commit. The copy now includes the spy, and a check requires the reset in the spy's log; it failed before the fix and passes 3 runs in 3 after.

**Cut to fit sixteen cores.** With cores to spare, a parallel run lasts as long as its longest unit, and the longest was the watchdog section: 3232 lines and about 25 tools under one heading, 24.5 s, plus the section chained after it. It became six sections, cut where each sub-block ends by removing its own fixture. A dependency scan found no variable crossing the cuts; the first parallel run found two, as unbound variables. `$BJ`, the boots journal, had reached the parameters section through the chain, and moved into the setup. `ex_awk_ok`, a copy of the setup's awk probe kept by the exhibit tests, was read by the transcript tests; all three uses now read the setup's `awk_intervals_ok`. Then serial and parallel compared check by check (the same checks in the same order as before the cut) and line by line under coverage (no tool line lost). A parallel run now names its three longest units on its last line. After the cut they were the producer section (22.5 s), the bt-trial lifecycle (20.6 s) and bt-trace (13.2 s).

**And the three after it.** Each was cut where nothing below reads what was built above, and each cut was checked the same way: a parallel run (the unbound variables name what crosses), serial against the serial run before, parallel against serial, and coverage of every tool line.
- **The bt-trial lifecycle.** Its trial tree, `$TL`, is used at the top and again at the end (status and the previous shutdown); the 1600 lines between never touch it. Those became three sections: journal-contract with retention and archive, backup-journal with the snapshot and the crash counts read off it, and bt-crash with its coredump fixture. The tail runs after the head in the same worker, the third `# PARALLEL: runs after`. The first run found `rt_line`, a helper of the retention tests that the snapshot and crash tests used too, and it moved into the setup; and the snapshot fixture lived on past the first cut, which moved to where it is removed.
- **The producer.** Its fabricated machine (stubs, controller, `trial()` and `trial_in()`) became `lc_machine`, a setup function, and the eight slow-read scenarios in its middle, each already on an evidence root of its own, moved to two sections after it that build a machine each. The section's own trial still opens at its top and closes after its other checks. In serial the moved checks now come after the producer's; the set is the same, and so is the order of everything else.
- **bt-trace.** bin/bt-capture's tests became a section of their own; the supervision loop's fixture ends before them.

Measured here, serially and quietly: 97 s of work in 41 units, the longest now bt-trace at 9.5 s. On 4 cores a run stays processor-bound (41 s measured, 33 s the bound). On 16 cores the longest unit decides, which predicts about 11 s against about 27 s before the cuts; no 16-core host has run it yet.

**A deadline that was a budget.** The first parallel run under `devtools/access-audit` failed a correct bt-capture: its rotation check gave the capture `--duration 5` to write 1.2 MB, and strace with four workers starved it short of that ("rc=0 files=1 prune_calls=1"). On one core shared with eight busy loops, 5 s failed the same way and 30 s passed twice. The deadline only ends a broken build, which reads to the end of its frames and waits; a correct one stops at the rotation. It is 30 s now.

## A second maintainer reads the whole tree (2026-10-19 22:36 UTC to 2026-10-20 00:45 CEST)

A second maintainer joined, working from a fresh clone under another account on the same laptop
(the installed tools and the open trial keep writing into the first maintainer's checkout; what
they produce reaches `main` through git). The first task was to read everything, and to write
down every defect met on the way as it was met, in
`reviews/review-entry-level-ingestion-second-maintainer-20261019-223627.md`: thirteen sections
by area, a ranked list of nine items, ten questions. The reading checked the tree against the
outside record where it could (git.kernel.org and its mirror, kernel.org's ChangeLogs,
patchwork, the BlueZ tree, Launchpad): every cited kernel and BlueZ commit exists with its stated
subject, the five stable releases carry the named commits, A1 and A2 are still `new` [in
patchwork: both had been applied that afternoon, 15:10 UTC, and patchwork marked them accepted on
10-20; STATUS]. Headline
findings: `v7.3` was released on 2026-10-18 and STATUS still says it was not; the entry documents
disagree on the counts of BlueZ commits and stable backports; `uninstall.sh` has none of
`install.sh`'s guards and reloads btusb in the wedged-controller case; `bin/bt-trace` deletes the
capture it is writing when the disk floor fires; the mesh duration documents describe the tree
before upstream `87a49b610708`; 25 installed tools are still the 09-18 copies. The commit hooks
that keep every commit the owner's were installed in the new checkout, with `devtools/repo-scan`
added to `pre-commit` so that the publish scan runs for every commit, not only for those made
through `devtools/save`, and `pre-push` runs it over the lines each pushed commit adds, measured
against the remote's `main`; for that, `repo-scan` gained a `--range <base> <head>` mode and a
check of new text against a word list kept outside the repository. Later the same night the
checks were cut differently: `repo-scan` keeps the data checks (addresses, BSSIDs, UUIDs, IPv4,
e-mail addresses, captures) and `--range`; `repo-save` and a CI job on every push check that each
commit's author and committer is the project author, both fields, since the committer is not
shown by a plain `git log`. Nothing on the laptop was changed.

## Dossiers, a source review, and the first stable-review Tested-by (2026-10-20 → 10-21)

**Contribution survey (10-20 23:09 UTC).** Every STATUS row and the upstream trackers were
checked, and 25 possible contributions were numbered CO-01 to CO-25
(`reviews/2026-10-20T2309Z-contribution-opportunities.md`). Since 10-21 each active one has a
dossier under `contributions/`: README, append-only log, references, experiments and drafts.
The index is `contributions/README.md`.

**Source investigation (10-20 23:32 → 10-21 00:33).** A task for outside reviewers
(`reviews/2026-10-20T2332Z-source-investigation-task.md`) brought four answers, each checked
against bluetooth-next `27731ba09195`, Ubuntu `7.0.0-38`, PipeWire 1.0.5 and BlueZ 5.72.
- **U7's cause is in the kernel.** `hci_connect_sco()` hands a new SCO connect the old eSCO
  `hci_conn` while its Disconnect is pending. That connection is still `BT_CONNECTED`, not
  `BT_DISCONN` as all four reviewers wrote. So `sco_connect()` marks the socket connected with
  no setup, the Disconnection Complete closes it with `ECONNABORTED`, and PipeWire 1.0.5 does
  not retry. Hitalo Souza's abandoned-setup series does not cover it. That is CO-02;
  `docs/issues.md` U7's "not a kernel defect" sentence was corrected.
- **Also confirmed:**
  - btusb switches to alt 0 when one of two SCO links goes down (CO-21);
  - `mesh_send_sync()` loses a failed add (CO-26);
  - the U12 backport recipe (CO-03);
  - GNOME 46.7 caches the profile list per device (U4).

**The 10-19 21:52 stop.** Found on the boot list: an abrupt stop in the middle of a call. The
cause is unknown; the operator thinks someone at the laptop may have held the power button.
E3 #2 lost its row. BRIEF §9.11 now records the operator's direction: the shutdown step must
be short, and the trial is closed at the next boot from that boot's journal.

**CO-10, the Tested-by on 6.6.160-rc2.** 6.6.160-rc2 (`c578c158a368`) and 6.6.159 were built
with BlueZ's `tester.config` and every BlueZ CI TestRunner suite was run in QEMU/KVM (01:02 to
01:36 UTC). Four fixes show up:
- our BT-9 and BT-8;
- Pauli Virtanen's mesh KASAN/GPF fix and his L2CAP ecred fix.

Every other case that ran on both kernels passes on both or fails on both. Four outside
reviewers read versions 1 and 4, and their points are in the dossier's log. Draft version 5
waits for the operator's send. The mistakes caught on the way:
- a multi-word test filter that test-runner splits at spaces;
- "02:xx"-style times written before those hours;
- "same verdict" where one control run failed instead of timing out.

**Published upstream addresses are public (operator, 10-21).** The 10-13 rule lived only in
memory, and `devtools/repo-scan` refused unlisted addresses. A Message-ID, seven review links
and a reply's recipient list had been removed to get past it. The rule is now in BRIEF §7, and
the scan reads `devtools/repo-scan-public-addresses`. Its first version passed whole
organisation domains and address suffixes; outside reviewers found that within hours, and it
now takes exact tokens, with `@host` only for mailing-list hosts. Tests were added.

## The Tested-by sent, QEMU reproductions, and a live headset (2026-10-21 → 10-22)

**CO-10 sent.** Two more rounds of outside review (versions 5 and 6) left one change to the mail:
"No other case that ran on both kernels passes on one and not on the other", since Failed and
Timed out are distinct verdicts. A dry run before the send caught a wrong command:
`git send-email --suppress-cc=all` also drops the file's own `Cc:` lines, so the reply would
have gone to Greg alone; `--suppress-cc=self --suppress-cc=body` keeps all 20. Sent on the
operator's word on 2026-10-21 at 03:05:42 UTC (server 250); the app password was revoked and the
login check got 535.

**QEMU reproductions.** On the operator's go, these were built from what the dossiers had only described:
- **CO-02 (U7):** a BlueZ sco-tester case that holds back the old link's Disconnection Complete
  reproduces the false success on every unpatched bluetooth-next run; two kernel patches fix it
  and a second defect (a second connect to a live SCO link drops the owner's hold and kills the
  first link). Refusing alone does not let PipeWire 1.0.5's immediate retry succeed; a
  deferral prototype does. The pre-send checks found that patch 2's `Fixes:` pointed at the wrong
  commit: the hold drop on the `sco_chan_add()` error path came with `8a5b0135d4a5`, not
  `06149746e720`. Six outside reviews followed. They agree the code is right in substance, and
  found a false-pass hole in the test's check, a test that skips the emulator's own disconnect
  teardown, no test for patch 2, and an unlocked window in `hci_conn_timeout()`, which the source
  confirms. Reviewer 6 found the accepted CIS precedent `e06d549fcd4a` and the newer ownership
  contract of `816fb1590a4c`.
- **CO-05 + CO-26 (mesh):** `hdev->lock` in `mesh_send_sync()` takes the mesh-path lock warnings
  from 3 to 0 and its KCSAN reports from 5 of 45 boots to 0; the failed-add early return is
  patch 2/2. **CO-04:** Igor Putko's pending patch adds a lock inversion (9 of 12 boots), so no
  Tested-by. *[Note, 2026-11-16: the CO-04 dossier README says 9 of 12 `-s power` boots, as here; the CO-04
  row of `contributions/README.md` says 8 of 12, and so does the moved 10-29/30 hand-off block
  below ("8/12 power boots"). The two counts are not reconciled in the repository.]*
- Each decisive result was re-run before entering a dossier.

**A live headset.** On 2026-10-21 the operator could not set up the Shure AONIC 50: each click
paired over LE and the headset refused ("Pairing not supported"). Its LE advertising carries
Flags `0x00`, which BlueZ reads as no Flags, so it never learns the classic side (U13, CO-27).
In pairing mode it paired over classic. Then WirePlumber 0.4.17 forced it into Handsfree for
Chrome's dictation, which was recording from the laptop's own microphone, and undid the
operator's manual A2DP choice when the dictation ended (U14, CO-29; fixed by WirePlumber 0.5).
The operator's direction: every bug is registered even if fixed upstream; the machine stays on
Ubuntu 24.04, and upstream fixes become backport candidates.

**Mistakes and their fixes.**
- **CI:** red for a day because one new script lacked its executable bit.
- **A local CI run installed ELL into `/usr`:** inert; removal is the operator's call.

## Five review rounds, a series reordered for stable, and every line tested (2026-10-22)

**The race was real, and so was a gap in its fix.** When the work resumed, the finding
held. `hci_conn_timeout()` can see no holder, and then abort a connection
that a new connect() has just taken. A debug-only delay in that function reproduced it on demand. A
third patch made the connect wait for running disconnect work and check again (v1). In round 2,
checking a reviewer's proposed sentence ("only a linked connection can have pending disconnect
work") showed it was false. A SCO connection the headset opens is never linked, so the wait
missed it. A new scratch case reproduced that too, and v2 waits after both branches. The same
day's bisect moved patches 2 and 3's `Fixes:` to `e6720779ae61` (v6.13), Luiz's kref change:
before it, the closed socket stayed attached and a second connect got EBUSY.

**The stable homework changed the series' order.** The operator would not tag stable until every
affected line was built and tested. Reviewer 6 showed that the hold fix carried the refusal's
lines as context, so stable could not apply it alone where only it is needed. v3 put the hold fix
first, with identical code. Checked by code, not by commit ids:
- 6.1 has the CVE fix `8a5b0135d4a5` backported but not the reuse path, so it needs nothing;
- 6.6 and 6.12 need only the hold fix;
- 6.18 and 7.2 need all three.
Each line was built and run unpatched and patched. The bug was there before and gone after, and
on 6.18 and 7.2 the parked race was refused. The test learned that EBUSY, the honest answer of
kernels before 6.13, is not a failure. A first apply check reported "applies" everywhere, because
`git apply` inside this repository's `tmp/` skips the paths; it was redone with `patch -F0`. In
git, net/bluetooth turned out to use exactly this practice: version-limited stable tags
(`# 6.6.x`) applied by Luiz, and `816fb1590a4c` stopping at the lines that have its `Fixes:`
commit. `8a5b0135d4a5` itself reached 6.1 and 6.6 with no stable tag at all, which argued for
keeping our tags and their limit.

**A from-scratch round.** Six reviewers read the final mails as new.
- Reviewer 4 asked how the early `abort_reason` read is serialized. For a SCO connection the
  disconnect worker is the only writer, and it runs without `hdev->lock`, so it was a data race,
  harmless but real. v4 marks it `READ_ONCE()`/`WRITE_ONCE()`.
- Two reviewers found that the test left its first socket open when a case failed early, and that
  it counted failed completions.
- Reviewer 6 surveyed the list and found Luiz's own model of aborted connections, which matches
  patch 2. They also found the case the series does not change, a connect() before the disconnect
  work has even started, and it is now disclosed rather than claimed away (v5).
- checkpatch caught a line-wrap mistake of mine in a message.
v5 is the package to send. The operator's next step is a run on the laptop's own kernel and
headsets before the send.

## The series on the laptop, the send, and a walk through everything else (2026-10-23 → 10-28)

*(No chapter covers 2026-10-12 to 10-15: those days are in the BRIEF hand-off block of 2026-10-18
at the end of this file, and in `docs/STATUS.md`. Noted 2026-10-28.)*

**The laptop's kernel needed two upstream fixes first.** Ubuntu 7.0.0-38 lacks `abd93c85c8667` and
`816fb1590a4c`, and without them the series leaked a connection in Connect Twice (6 of 6). With
them it fixed both bugs and left the suites unchanged. The module was installed on the operator's
word on 10-23 at 09:40, after the open trial was closed by hand, and booted cold at 11:04 (`EX-071`).

**What the headsets showed (10-23 to 10-26).** The earbuds, whose codec-change reply comes before
the old link is gone, had their three switches refused with `ECONNABORTED` instead of being told
"connected" and losing the call; the MOMENTUM 4 and the Shure, whose replies come after, got a new
link every time (`EX-067` to `EX-070`). All 36 links of the boot closed, matched by handle in the
capture (`EX-074`), after the first count (`EX-073`) was found to read a debug line that names no
handle. A two-socket test on the Shure's live call got EBUSY three times, with no gap in the
call's voice data (`EX-075` to `EX-077`). The cost was honest: with a stream playing, the earbuds'
audio came back 5 s after a refused switch, because PipeWire retries at once (`U17`); before the
series it did not come back at all. The cover letter says both.

**Reviews, versions, and proving the code had not moved.** v6 fixed the BlueZ test's first-socket
leak in a stalled case; v7 changed only prose. Before the send, every pair of versions was compared
by diff and patch-id (`scripts/patch-code-compare.py`, `EX-078` to `EX-083`), so the stable runs on
v3/v4 code and the laptop's module still describe the mails sent. The list bot's own CI was run here
with its own code and image (`scripts/bot-ci-local.sh`); it predicted exactly the one smatch note
the real bot later posted. A review against Sashiko's published rules found BT-13 in code the series
keeps, recorded for later rather than folded in.

**Sent on 10-27 at 17:50**, the kernel series with `Cc: stable` and the BlueZ test, on the
operator's word; the app password was revoked afterwards and checked (535). The same day: BT-12, a
duplicate test name in ioctl-tester found when the verdict comparison refused it, became a one-line
patch (CO-34).

**10-28: a walk through every possible submission, and two answers found by experiment.** Upstream
was fetched and each item re-checked. Three things changed the picture:
- **BT-10's fix.** A bisect of bluetooth-next first ended at a commit that fixes the Shorter
  Connection Interval feature, which no stable line has. Between that feature's arrival and its fix,
  bluetooth-next hung on the same case for another reason, so the bisect had found the end of the
  wrong hang. Applying that fix at every step where it was needed gave the real answer:
  `32d86e048d8ef` with its helpers `608e0b7a675b2`. On 7.2.13 the pair turns the hang into a pass,
  111 of 111 (CO-35). On 6.18 the pair applies and does not build.
- **BT-11 resolves itself for Ubuntu.** Ubuntu's tree has no shared history with upstream, so a new
  tool compares a commit's new lines with the tree, against a base and with a positive control: `-38`
  lacks the three ISO fixes, the pending `-42` has them.
- **`-42` lacks the QCA9377 entry.** Ubuntu's next kernel would bring BT-1 back at its first boot;
  E3 has to be built for it first, and its source was prepared that night.
The operator also set the course for the mesh use-after-free (CO-04): an independent fix of our own.

**The documentation had drifted, and why.** The same night every foundation document was checked
against the re-verified facts (`reviews/2026-10-28T0300Z-documentation-alignment.md`). The causes
repeated: upstream-state commits scoped to "STATUS, BRIEF" left README untouched for ten days;
BRIEF's hand-off grew by appended "New" items for ten days instead of being replaced, so its state
block contradicted its own newest item; the send day updated the log and STATUS but not the dossier's
front page; the issue register's per-issue "Next" lines were left behind once STATUS became the
current page; and a restart of the desktop capture on the laptop was never written down.

**And CI had been red for six days.** Checking the review's own push showed every run red since
10-22, about 65 pushes, none of them read: a trial was open all week, so the save step ran no
suite and only promised that CI would. Two causes: the workflows installed packages without
refreshing the runner's stale index, and the journal tools of 10-23 had added three settings the
suite never declared, so in CI they read the runner's real journal and broke a test that counts
journal reads. Both fixed; the suite passes again. One floor stays red, a tool with no suite tests
of its own, handed to the test-suite maintainer. It was the lesson of 2026-10-03 again: on days
the suite cannot run here, read CI after every push.

**The wording, settled.** The operator decided the older text's wording the same night: "the
laptop", never "family" or "household"; what is kept outside this repository is "kept
separately", with no repository, branch or remote named in prose; and outside reviews' passages on
matters outside this repository's scope are cut. About 140 lines in some 60 files changed;
history is not rewritten.

## The report sent, a day of research, and six reviews of everything (2026-10-29 → 11-02)

**The Qualcomm report went out (10-29)** after ten review rounds (CO-25). Qualcomm's engineer
answered the same day that QCA9377 is not a ROME part and that btusb does not support it; the
device, btusb's own table and the files that load say otherwise. Our reply, which asks what the
intended initialization is, was reviewed for three days (v4 ready 11-02); it had not been sent
by 2026-11-12.

**The laptop moved to `7.0.0-42` (10-30)** with E3 built for it before the boot; the CO-02 field
test ended with the previous boot, its 63 links all answered.

**Research on every parked item (10-31 → 11-01)** turned several "ideas" into findings with
numbers: the extended-advertising duration overflow reproduced (CO-12) and, through its tests, a
second bug in the advertising listing (CO-38); the btusb alternate setting wrong with two SCO links,
and in a single-link race (CO-21, redesigned the next day); two bluetoothd use-after-frees at exit
(U23, U24; CO-37) and two more while running (U25, U26); the PipeWire volume resend that outlives
the audio link, reproduced on master in PipeWire's own VM tests (CO-36). Another author's pending
series made our mesh locking pair (CO-05) mostly redundant, and it was set aside rather than sent.

**A decisions brief, and seven readings of it (11-01 → 11-02).** Eight decisions that only the
operator can take were written up with the facts and options, and outside reviewers read it in
turns. Their points were checked one by one; several of ours were withdrawn (that only extreme
widths still crash btmon with the first fix; that two mesh crash reports were one defect; a wrong
count of runs). Two upstream rules surfaced while checking: both the kernel's and BlueZ's process
documents leave every send to the human, and BlueZ takes no `Signed-off-by` at all.

**Three measurements settled three arguments (11-02).** A live btmon in a QEMU guest, reading the
monitor socket with seven-digit pids, still aborts at 60 columns with only the first upstream fix,
and never with both (CO-11a). The CO-02 air-mode mismatch check, written as its own patch, turns a
socket silently given the wrong voice mode into a refusal and a fresh link in every run. And
CO-37's series turned out to send `MediaEndpoint1.Release` twice to application endpoints, through
a path from 2011 that master already takes for older endpoints; a small flag fixed it, as a sixth
mail.

**The review package (11-02).** Every package ready to send or ready for review was written into
one self-contained document, every patch verbatim, for outside reviewers who open nothing else
(`contributions/review-2026-11-02/`). Six reviews came back the same day. What they found that
held: the CO-02 series had gone out unversioned, so the next posting is v2, not "v8"; 7.2.y had
ended the day before; the stable backports' patch-ids are not identical to upstream, as the
document had claimed; a further btmon overflow at very wide terminals even with both fixes (U28);
a gap in the CO-21 redesign for unusual voice settings; and a 5.72-only crash the CO-37 backport
does not cover (U27). What did not hold was recorded too. Nothing was acted on: the findings went
into one follow-up list, with the operator's decisions separated from work that needs none, to be
taken up once the review round is closed.

**The lesson repeated from 10-28:** a document assembled from many parts drifts within hours
(five mails in one place, six in another). Regenerating from the stored files, not editing
copies, is what kept it consistent.

**The evening of 11-02: five packages made ready, and a CD that would not play.** The five items
the reviews called nearly ready were finished: the Qualcomm reply, the
ASUS stable request (plus a separate report on a 6.6.y build break found on the way), the L2CAP
stable package, the btmon update for four Ubuntu releases, and the advertising-listing fix on
public bases. The reproduction of one overflow was not carried out that evening; the same item
went ahead as packaging alone.

Then the operator put an audio CD into an external drive and heard the music stop at regular
intervals. Bluetooth was the first suspect and was cleared in minutes: PipeWire logged the
underflows on the *player's* stream, every 16 s. Tracing without rebuilding anything (GStreamer
debug output, strace on GNOME's CD backend, the drive's USB traffic) found the cause in two
numbers: libcdio-paranoia refills 1200 sectors at a time, exactly 16.0 s of audio, and gvfs
waits for that refill (3 s on a spun-down drive) inside the player's read. A read-ahead thread in
gvfs is the fix; it is drafted and builds cleanly. It became the first entry of a new
off-topic category, X1.

## A CD that played, then a second disc, seven reviews, and two lines instead of 160 (2026-11-02 → 11-03)

The read-ahead build played the first disc with no gap, and the operator heard none. A second
disc gave two gaps and a drive "like a jet taking off". The USB trace answered the gaps: the
buffer had reset and re-read the disc behind the player. Totem, it turned out, does not read
through GIO's source element at all but through gvfsd-fuse, so the reader is the kernel's page
cache, which sometimes asks again for data a second and a half old. A simulator
was built around the patch's own code, copied verbatim, and reproduced the reset with an injected page
loss; keeping two seconds of served audio fixed it there. The noise was paranoia's 16-second
bursts at the drive's full speed. A speed policy was explored with a calibrated drive model;
every simple rule cost something (a fixed low speed made copying four to five times slower), so
it was set aside.

Then the operator gave the patch alone, exactly as a maintainer would see it, to seven outside
reviewers. Two said it was ready. Five found what the simulator had hidden: with two tracks
open, two threads now entered the CD library on one drive at once, where gvfs had always
serialized every call on a single job thread, and one reviewer's test returned wrong audio from
it; a failed sector was retried hundreds of times while the player read buffered data; and a
disc removed mid-read left the thread unowned. Four of them asked the same question: why not
the one setting GStreamer has used for playback since 2009, a 150-sector cache model? One
found a separate old bug: gvfs opened tracks that do not exist.

The experiment took an afternoon. With only that setting, no thread, the laptop's drive played
the same track twice with no gap where the shipped backend had nineteen each time; copying was
no slower and the audio matched a direct read byte for byte. The track bug reproduced too:
`Track 99.wav` kept the backend grinding for over five minutes. Both became small patches on
gvfs master, eight and fourteen lines, and gvfs's own CI, run locally in its image, could not
tell them from the base.

The evening went to three more review rounds on the two small patches, each round given the
exact files. Most changes were in the prose: a subject that said "read 2 s at a time" when gvfs
still reads one sector per call; "only the refill size changes", too absolute for a cache model;
a claim that old libraries "already read 150 sectors", which had to be shown in the 2014-era
source before it could stay. Two reviewers disagreed about track 0; the laptop settled it, since
`gio info` and the gvfsd-fuse listing had never exposed the track. The last round still found
real defects in old code the patch touched: a number long enough to overflow `sscanf("%d")`
opened track 1 again, and the error path leaked a GError. A three-digit field width and a direct
`g_vfs_job_failed()` fixed both without the strict filename parser that reviewer offered, which
would have changed behaviour others had asked to leave alone.

**The lessons:** a simulator built around one's own design answers the questions one thought
to ask; the reviewers who saw only the diff asked the others. Each review round should get the
current files; three rounds reviewed versions already superseded and had to be mapped back. And the first experiment should
have been the library's own knob: the two-line fix was in the evidence file's "candidate fixes"
from the first evening.

## A count is not a number, two merge requests, and a release nobody announced here (2026-11-04 → 11-07)

The rework round of 11-04 found that the previous evening's cure had its own defect: the
three-digit field width that stopped `Track 4294967297.wav` from overflowing also read
`Track 0011.wav` as `001`, so a name master opened as track 11 now opened track 1. The parser
became GLib's own `g_ascii_string_to_unsigned()`, bounded 1 to 99, which rejects signs and
trailing junk, keeps leading zeros, and is shared with `query_info`, so `Track 1junk.wav`
stopped being "track 1" there too. Patch 1's build check gained the header that declares the
function. Version 5 was re-tested on the laptop's drive with every name the reviewers had
suggested.

The last two reviewers then found what all the earlier ones had passed over. Version 5 bounded
the track number by `drive->tracks`, and that is a count. A disc may number its tracks from
above 1; master opened the last track of such a disc directly and read it correctly, and
version 5 refused it. A reviewer's test program, which compiles the backend's own code against
a fake drive under the real libraries, showed it, and running it here with variants confirmed
it: tracks 2 to 4, open track 4, master reads every byte and version 5 says "not found". The
earlier decision to keep `open` "exactly what enumerate lists" had looked conservative; it had
added a refusal master never had. Version 6 used the disc's real first and last track numbers,
passed the laptop test, and the operator chose two merge requests, one issue each, so the
maintainer could take either alone.

The 7th was prose and procedure. One clause a reviewer had suggested, "as libcdio's own lookups
do", turned out to claim more than holds: those lookups also accept track 0 and the lead-out,
which the patch refuses, so it went. The test program was rewritten to take the case on the
command line and say what it actually opened, and re-run on master and the patch, 14 of 14 as
expected, because the program a maintainer receives should be the one that produced the table
in front of them. A reviewer worried that `totem 'cdda://…'` might bypass gvfs entirely; the
records answered it (Totem's open files showed the FUSE path on 11-02, and swapping only the
gvfs binary had moved 19 underflows to none), so the tested command stayed, now saying which
path it takes. Another pointed out that GitLab mails the full description and email does not
fold a long block, so the program became an attachment.

Filing found one more thing nobody had predicted: a new GNOME GitLab account is "external" and
cannot fork until an SSH key has been on it for about twenty minutes. Then the issues went in
as #893 and #894, each commit gained its `Fixes:` line, and the merge requests went up as !368
and !369 at 03:19 and 03:24 UTC, each exactly the reviewed commit plus that line, both
pipelines green. Three smaller defects seen on the way were registered as X2 to X4 for later.

The documentation review that morning found three things the records did not know. BlueZ 5.88
had been tagged on 11-05 and carries every one of the eleven BlueZ commits applied since
September; nothing here had noticed. CI had been red for five days. And the trial log held two
shutdown verdicts of "HANG", on 10-30 and 11-06, with no SCO link in either. The journal
answered them within the hour: the closer still installed on the machine, two months older than
the one in the repository, probes the controller after bluetoothd has already powered it off, so
both verdicts were its own. But the second one sat on top of something real. That boot's HCI
capture was eleven kilobytes for twenty hours: the controller had come up claiming its firmware
patch was already loaded, failed two LE commands, dropped off USB, and bluetoothd never saw an
adapter. Nobody had noticed a day without Bluetooth, except, perhaps, the nineteen toggles of
the switch just before the machine was turned off. It became BT-16.

**The lessons:** a variable named like a bound may be a count; check what it counts against a
case where the two differ. A reviewer's wording is a claim like any other, and is checked
against the source before it is kept. And a project that waits for releases has to look for
them: the 5.88 tag sat unnoticed for a day and a half. A verdict is only as current as the tool
that wrote it, and a "HANG" is a reason to read the boot, not to count it.

## A headset that forgot us, the laptop's last full day, and a second dead boot (2026-11-07 → 11-12)

**U29 (11-07/08).** The MOMENTUM 4 stopped accepting the laptop's key between 11-04 and 11-06;
Connect failed as "br-connection-unknown", and after a Forget the panel offered a "Not set up" row
that every click failed on, saying nothing. Traced the same day: the kernel's `ECONNREFUSED`
becomes `-EAGAIN` in BlueZ 5.72's A2DP (fixed upstream by `a6ac17f0e393`), gnome-bluetooth's
error branch is a `//FIXME`, and the row was kept alive by the headset's own non-discoverable
advertisements. Four candidates came out of it, CO-39 to CO-42; CO-39's BlueZ patch reached a
v2 with a functional-suite test (fails 6/6 on master, passes 7/7 patched).

**The laptop's access is limited (11-11).** The operator said access to the laptop would be
restricted, so the work that needs this laptop went first, in one day, without touching the
controller (`results/laptop-only-work-2026-11-11/`): Ubuntu's `7.0.0-43`, then in
noble-proposed, carries the QCA9377 entry; the MOMENTUM 4's microphone has sent digital silence
since 10-20 (U15); CO-21's btusb change runs against real btusb in a QEMU guest through usbip
(base 0 of 5, patch 5 of 5); BT-16's deciding value is in no record, so a log-line module was
built; one two-hour checklist covers every headset test, and its rehearsal caught CO-19's install
plan removing the audio stack. Nothing was installed.

**BT-16 again (11-11 18:58).** The first boot after an eight-hour power-off came up like 11-05:
the controller dropped off USB and came back, no rampatch, `0x202f` answered with one byte,
`Controllers: 0`. The operator found Bluetooth dead the next afternoon; GNOME Settings said
"Bluetooth Turned Off" and its switch did nothing. Recorded from the journal, the capture and
sysfs, with eight candidate defects, before the power-off that recovered it.

**What we sent, checked again (11-12).** An e-mail said a CO-02 pull request was closed without
a reaction. It was the CI's mirror, closed by the CI's bot in a sweep that also closed another
author's pending patch; the patches are still `new` in patchwork, and the series still applies.
The live check found no human reply on CO-02 in 16 days, our CO-25 reply to Qualcomm unsent since
their answer of 10-29 (ready since 11-02), and no comments on the gvfs MRs; the last full check had been 11-01. The registers were
then reconciled with each other: many state lines still described releases as candidates, sent
items as unsent and answered questions as open
(`reviews/2026-11-12T1508Z-upstream-contributions-status.md`). `7.0.0-43` reached noble-updates
and noble-security the same day.

---

## An emulated controller, twelve kernel items made ready, and five investigations at once (2026-11-13 → 11-14)

**11-13: BT-17 taken apart in emulation.** The controller that died at 18:03 on 11-12 could not be
studied on the laptop, so it was rebuilt in QEMU: real btusb against an emulated `13d3:3503` over
usbip that stops answering at a resume (`results/bt17-emulation-2026-11-13/`). It reproduced the
laptop's kernel sequence step by step and found defects the laptop could not show: BT-18 (after a
runtime reset-resume btusb is never rebound), BT-19 (the command timeout blocks the HCI workqueue
for 5 s behind the failing resume), BT-20 (the waker swallows the failure), BT-21 (a timed-out
MGMT command reported as Authentication Failed) and, from outside reviewers, BT-23 to BT-25. Five
btusb candidates (CO-43) and a one-line MGMT fix (CO-44) were written the same day, put to several
outside reviewers, and every review point was checked against the source. The verdicts reshaped
the work: B, the first timeout fix, was shown to leave a wedged controller dead (its own
counterexample, 6/6), and D was judged a fallback, not a fix, with BT-18 sent to linux-usb as a
question first (corrected 2026-11-23: routed there, not sent. The question is drafted in CO-43's
`drafts/bt18-linux-usb-question-20261113/` and has not been mailed). E, A and CO-44 were packaged to send alone that night. The test suite's eight
commits were landed on `main` one by one, as its maintainer asked.

**11-14, morning: the records were checked before they were used.** STATUS and
`docs/issues.md` still said `-42` with E3 two days after the laptop had booted `-43` stock. The
machine was read again (sysfs and module files only), and the records were corrected; CO-09
closed.

**11-14: five investigations at once.** The operator asked for the remaining research to be
pushed toward sends while away, in five parallel investigations, each taking one task after another;
nothing was sent anywhere. What they produced, each result re-checked in the raw logs before it
was recorded:
- **btusb (CO-43):** a harness that fails when it should (each fix broken and seen to give the
  wrong verdict); B2, which removes BT-19's block and keeps the reset a wedged controller needs;
  D narrowed to runtime resumes (by `RPM_RESUMING`); fixes for BT-24 and BT-25, each shown base
  vs patched; the whole stack rebased onto E; then CO-21 and CO-20 as send packages, and CO-14's
  mesh leak at controller removal, confirmed and fixed.
- **SCO (CO-02 v2):** v1's patches 2 and 3 folded so no commit leaves the race open, an -EBUSY
  guard as a new patch 3, the BlueZ tests ported; two l2cap-tester stalls were chased down to a
  memory-starved guest and shown not reachable from the change.
- **MGMT (CO-38, CO-04, CO-05+26):** rebased with their results reproduced, and a new lockdep
  cycle at controller unregister on the tip that CO-04 happens to remove.
- **Stable and Ubuntu:** CO-35 and CO-22 rechecked on the day's stable tips; one Ubuntu 5.72
  upload for four dossiers' fixes, every decisive test repeated on the bundle.
- **Status:** every submitted or ready item read against its upstream source.
All twelve ready kernel items went into one self-contained document for outside reviewers
(`reviews/2026-11-14T0300Z-kernel-patches-ready-to-send-for-outside-review.md`), built by a script so it follows the packages when they change.

**What the day taught, mostly about moving work into a public repository:**
- **A work area's output is not a publishable artifact.** Five pushes were stopped by the publish
  scan or by CI: scripts without the executable bit, a grep spelled differently from the suite's
  canonical timeout pattern, tester logs full of emulated controllers' addresses, saved lore and
  patchwork pages and Ubuntu's own packaging history (about 90 other people's addresses), a
  placeholder author address, a log line naming a tool, and one saved copy
  of another author's patch carrying an attribution trailer. Each was caught before it went
  out, because the scan runs on the staged additions and on the push. The fix was a short port
  checklist (`tmp/port-check/check.sh`, then the scan on the staged tree) and a rule for the
  work areas: fetched third-party pages go in their own folder, so they are easy to leave behind.
- **A placeholder is never right in a send package.** One package was regenerated with a dummy
  author; another had a dummy maintainer in its changelog. The author of a patch is the
  person who will send it; only the Signed-off-by waits for him.
- **"Checked on copy" is a separate step from "reported in the work area".** Twice the check
  found something the report did not say: a run marked FAIL in which Bluetooth still worked, and a
  count that looked like 13 corrupted packets in a patched run but was the harness's own tally
  line reading zero.
- **A check that cannot run is reported, not worked around.** `checkpatch.pl` and
  `git send-email --dry-run` could not be run in two scratch areas; both were reported, and the
  checks were run on the host instead.

## A whole-project review, a deadlock in our own patch, a switch that was not broken, and journalctl measured (2026-11-15 → 11-16)

**11-15, night: the whole project reviewed against itself.** An outside reviewer checked every
document against every other and against the exhibits (83 findings, kept on a separate branch).
The reaction recorded each finding as confirmed, partly right or wrong
(`reviews/2026-11-15T1751Z-project-review-fixes-reaction-checks.md`). It fixed the five weak
points that same day: the "What to send" table now names full paths, and a script checks them;
installers and test scripts say what they do not undo; a trial that is set aside never lands on
another. A documents pass brought the front pages back into agreement with the exhibits. The reviewer's
re-check that evening (27 fixed, 26 partly, 26 not addressed, 4 waiting for the operator) found
the pattern behind most of what was left: **each correction had been applied to one copy of a
fact at a time**, so the second row of documents (dossier front pages, `docs/issues.md`'s
sections, older `docs/` files, this file) kept the old wording.

**11-15: the CO-02 v2 claim withdrawn.** v2's second patch waited for the connection's work
while holding `hdev->lock`. The cover letter's "the wait is safe; the risk is not new" did not
survive two reviewers. With debug delays a lock cycle was reproduced 3 of 3 times: the wait
under `hdev->lock` against `cmd_sync_work_lock`, through a destroy callback that takes
`hdev->lock`. A non-sleeping second patch replaces it (`review-fixes-20261115/`), and v2 is not
ready until it has its own cover and checks. The earlier sentence is withdrawn, not reworded.

**11-15, evening: a switch that seemed not to turn on.** The operator saw Bluetooth stay grey in
the desktop's quick settings after a click. Every layer that records something was read: rfkill,
the settings daemon's airplane mode, bluetoothd's `Powered`, and the Settings switch. There was
one soft block from the panel at 17:25, and one power-on at 19:31 that succeeded in 0.32 s.
Paired devices had been removed on purpose, to pair a headset with another machine. Nothing
abnormal was found, and on the operator's call the case was dropped and not registered. Two
lessons on driving a desktop:
- A keyboard-injection tool sent keys to whichever window had focus, not to the one intended,
  and it was removed. Clicks through the compositor's remote-desktop interface work, but only
  while nobody else is using the desktop.
- Screenshots of the operator's screen stay on the machine.

**11-15: the desktop's state recorded all the time.** So that a repeat can be looked at instead
of remembered, `tools/bt-ui-capture` gained a light mode. It runs three small monitors: the
system bus, narrowed to bluetoothd's adapter; the session bus; and the accessibility events of
Settings and the shell. The shell's quick-settings tile emits nothing until its event types are
registered, which is why the first passive recording was empty. A positive control by the
operator matched the layers to a few milliseconds:
- **off:** the Settings switch at .699, rfkill at .701, the tile at .737;
- **on:** the tile turned on only once bluetoothd reported Powered.

A keeper timer restarts the monitors after a reboot or a new login, so the recording lasts for
the rest of the project, as the operator asked. Size is capped at 20 MiB × 5 per monitor.

**11-15: our own fixes broke CI five times, and CI caught each one.**
- Two trials set aside in the same second collided on one name.
- Rewriting an installed unit's path tripped the upgrade check.
- A new exec-bit check refused the suite's scratch repositories.
- Two new seams were not declared.
- The light mode's suite tests reached the machine's own `logger`, because the section had no
  stub for it.

The last was fixed on 11-16 (`700122c`). While a trial is open the suite does not run before a
commit, so CI is the gate, and it worked as one.

**11-15 → 11-16: journalctl measured instead of suspected (CO-46).**
- **The cause.** Every printed entry makes journalctl visit every open journal file, so reading
  N entries from F files costs about N × F. Rotation keeps adding files, so the cost grows with
  the square of the journal.
- **The 2024 commits.** Two upstream commits of 2024 backport cleanly to Ubuntu 24.04's 255.4
  and remove most of the per-file system calls. A second measurement tested whether they also remove the
  growth, using a fitted exponent b of time against files over synthetic journals and read-only
  reads of the laptop's own journal files (never copied). They do not:
  - b is 2.14 → 2.11 on synthetic journals and 1.91 → 1.45 on the laptop's journal;
  - the constant falls by one to two orders of magnitude in a container (container figures,
    still to be measured on the laptop itself, where system calls are cheaper);
  - upstream main is no better in shape (2.24).
- **A prototype.** A priority queue of archived files on main brings b to 1.15 and 0.99. Its
  output was byte-identical in 272 synthetic and 18 real comparisons, and systemd's journal
  tests pass. It is a prototype: the order across machines and follow mode are open.
- **The operator's decision.** The speed-up alone is worth bringing to Ubuntu 24.04 users as a
  self-contained backport request. The remaining growth is the next piece of research. On 11-16
  the request's evidence was started: the laptop and the container side by side, everyday
  queries, a reproducer that touches only a temporary directory, and where the commits already
  are.

**Also on 11-15:**
- The test-suite maintainer's four questions of 11-07 were answered (`comms/`).
- The operator deleted the 16 old remote branches.
- This file had not been updated since 11-14. A chapter is now owed before each break in the
  work; a check reports when the newest chapter is older than the newest commit.

## A headset re-paired in the wrong mode, and a backport request built to stand alone (2026-11-16)

**00:15: U21 a second time.** The operator had removed the Shure AONIC 50 and paired it again. It
came back in Handsfree, and GNOME Settings showed no codec row. Two defects, recorded in STATUS and
`docs/issues.md`:
- (a) WirePlumber 0.4.17 keeps a device's chosen profile under a name built from its address. Removing
  the device does not clear it, so a fresh pairing inherits the old choice.
- (b) Settings has no Configuration row although the card offers 5 A2DP and 3 hands-free profiles.
  This is U4's mismatch: the route names profile 3 while profile 261 is active.

The 11.7 MB of dynamic-debug capture stayed local, with its hashes in the session notes.

**The backport request (CO-46).** The operator asked for an Ubuntu 24.04 request that stands on its
own: no reference to this project, numbers only from the laptop's journal, and a reproducer that
cannot harm a maintainer's logs.
- **Measured on the laptop itself.** The speed-up there is 7 to 25 times; in a container it looked
  like 15 to 77. The shipped binary makes about 478 system calls per printed line, and a container
  makes each one dearer, so the host's figure is the one quoted. `journalctl -b` on the laptop's
  journal: 48 s against about 28 minutes.
- **The laptop's journal is not a default one** (16 GB, up to 1 000 files). A default install keeps up
  to about 100 archived files; the request says so and quotes 7 to 18 times for that range.
- **Where the fix already is:**
  - it is in every Ubuntu release since 24.10;
  - it is in neither noble nor 8.19, which is in -proposed;
  - it is not in upstream's v255-stable;
  - no bug about it exists anywhere.

  So it takes one Launchpad bug, after 8.19.
- **The packaging:** two quilt patches in the style of 8.19's own cherry-picks, a debdiff, and a
  packaging-branch commit. 8.19's only journal patch is a refactor that keeps its behaviour. The test
  build and install in a fresh container gave identical output in 112 comparisons, including a file
  being written.
- **Corrections on the way:**
  - "272 identical comparisons" had been the prototype's count; for the backport it is 36 + 2;
  - the journal tests had run only on the prototype, until the package build ran them;
  - "not a v255 material" was written during the v255 freeze.
- **The review package** is one generated file (`build-review-package.py`). It is checked for this
  project's name, local paths and tool names; the submitter's identity is a placeholder.
- **The publish scan** stopped the research branch on systemd maintainers' published addresses and
  on three journal file names. They were added to the list of published addresses.

**The remaining growth.**
- **The upstream PR** (#44579, a cached winner and runner-up) fixes rotated files but not
  interleaved ones.
- **Our priority-queue prototype** is flat for both. It is slower than the PR on rotated files.
- **Correctness:** both gave output identical to main wherever journald's invariants hold. Where
  they are broken, main's own order is undefined.
- **What engaging upstream would take:** the author must understand and send the code, with no
  agent opening PRs, and the tree's agent-guidance file adds a review marker. How to engage is the
  operator's call.

**"Not a performance issue, a blocker."** The operator's view: a query that runs 7 h 44 min is a
showstopper. Agreed for the laptop. But the SRU team weighs impact on default installs. The
7-hour case needed a raised file limit (479 files), and at the default caps we had only measured
7 to 12 times. So the backport's case is to be argued from what stops working on a default noble
system. Three measurements were started, one after another, at the lowest priority because of
the open trial:
1. the PR and our prototype combined, as two designs;
2. the PR and the prototype on the laptop's real journal, read in place;
3. a default-cap journal (100 files, about 4 GB, with user files overlapping the system files) in
   a container. It times stock 8.18 against the patched debs for full reads, `-b`, `-u` and
   `--list-boots`, and for the journal collection of apport and sosreport, against their own
   timeouts.

A third of the laptop's journal files are per-user journals covering the same hours as the
system files. So overlapping files, the layout the PR does not help, are the normal case on a
desktop, not an exotic one.

**The recheck of the project review, answered.** The reviewer rechecked all 83 findings on
`a8d0eb45`: 27 fixed, 26 partly, 26 not addressed, 4 waiting for the operator, and 11 new items.
- **The fixes:** four fix passes, one per area, checked each item before fixing it. Their 39
  commits were combined on one branch and put on `main`.
- **Where the reviewer was wrong:**
  - `bt-status` does not hard-code the device; the false part was "every tool".
  - The CO-03 build and the bundle are two builds, and each document was right about its own.
  - The CO-25 log does record the password revocation, though only on port 465.
  - U13 has two owners.
- **The record:** `reviews/2026-11-16T0000Z-project-review-recheck-checks.md`.

**CI went red, three times.** The new tests had only been run piece by piece, because the full
suite does not run on the laptop while a trial is open.
- **The first run:** 12 suite invariants failed. Among them were a vacuous metrics test, a test
  that the new repository guard of `bt-journal-files` refused, and three unstubbed machine tools,
  one of them `modprobe`. They were fixed by running the full suite in a container, which a trial
  does not block.
- **The next two runs:** the isolation job caught Python bytecode written into `scripts/` by two
  module-loading checks and then by a third. `-B` fixed each, and CI was green on `d5695d8`.
- **The lesson:** while a trial is open, run the full suite in a container before pushing, not
  after.

**The three journalctl measurements, and reviewer 7 on the backport request.**
- **The combined build** puts the PR's winner/runner-up check as a fast path in front of the
  priority queue. It keeps both gains: 407 000 lines/s on rotated files at 800 files, 526 000
  interleaved with three machines. Its output is identical to main in 336 comparisons.
- **On the laptop's real journal** (492 files, read in place), main reads 58 000 lines/s, the PR
  353 000 and the combined build 347 000.
- **Default-cap journals in a container:** the stock whole-journal read stops finishing; sos's
  journal collection hits its own 300 s limit at about 100 files; apport's takes up to 87 s, with
  no limit. But the container exaggerates stock, and at pure defaults 4 GB is about 8 files, not
  100.
- **Reviewer 7:** worth pursuing, but not upload-ready. The reviewer keeps the two-commit scope,
  and asks for:
  - a frozen, copied test set;
  - the vacuum and deallocation behaviour under an open reader;
  - a booted system with journald writing and rotating;
  - the older journal format, and imported journals;
  - host-only headline numbers;
  - corrected wording on the file-count limit, `-EBADMSG`, the container cause and the exponents.

  The two source points the reviewer cites were confirmed in v255.4, and the experiments were
  started.

**Public text keeps findings, and the second recheck.**
- **What the reviewer found:** the project reviewer verified our checks file at `bbec102f` and
  found it accurate. The reviewer's own errors were confirmed: `bt-status`, U13, the passwords,
  CO-03, U8. The new items were the restore verifier, the light-mode keeper's ownership check,
  and CO-46's register entries.
- **The privacy problem:** text on `main` was describing how the work is done.
- **The operator's decision (2026-11-16): fix forward, without a history rewrite.**
  - Review messages on `main` keep their findings only; the full text is kept privately.
  - The CO-46 package builder reads a private wording list.
  - `devtools/repo-scan` now refuses added lines matching that list. On a machine without the
    list, it says the check was not run.
  - Older text stays in history.
- **CI** was green on `d331c8e`.
- **The second-round fixes:** three passes were started (documents, packages, code and tests).
  The first two finished.
- **Interrupted:** the code pass and the backport's safety experiments were interrupted that
  afternoon and resumed from what was on disk. The experiments' results for the frozen test set,
  the open-reader vacuum test, the old format and imported journals were not yet committed.

**The second round on `main`, and the passwords closed.**
- **All on `main`:** the operator's answers A1 to A4 went in. The comms note was reduced to its facts.
  The authored documents were reworded forward, and moved HISTORY blocks carry a dated edit note.
  Seven findings-only review pages went to `reviews/`. CI was green on `286bb74`.
- **The sandbox self-test:** it checked host-name resolution with `getent`, which the suite now fakes as a
  declared machine tool, so the probe reached only the fake. It now asks the resolver itself.
- **B1 closed.** Port 587 could not be reached from this machine. Port 465 refused all 15 old app
  passwords. The operator's account page lists none. No further checks are needed.

**The backport request's safety questions, answered.** Every item reviewer 7 asked for was run, with
stock 8.19 from noble-proposed against the 8.20 test build. Results are on `research/journalctl-file-scaling`
(`results/journalctl-noble-sru-verification-2026-11-16/`).
- **No stock/patched difference anywhere:**
  - frozen copies (36 comparisons);
  - files written by systemd 249 without `tail_entry_offset` (21 comparisons; the fallback path ran
    under gdb);
  - imported and merged journals (45 comparisons);
  - a booted noble guest whose journald wrote two numbered streams through three rotations, with a
    follower: nothing lost, duplicated or reordered, and `--verify` clean.
- **Files removed under an open reader:**
  - The case that looked like a regression (the library reading forward, file truncated) failed 0 of 6
    runs on stock and 3 of 6 patched. Over 56 runs each, stock failed 17 and patched 21 (p = 0.55).
  - The failure is a SIGBUS in both builds. The library installs no handler; `journalctl` and journald do,
    and never died that way.
  - Both builds report "Bad message" when a file ahead of the reader is truncated. That is what upstream
    101b8633c2 addresses, and it is in neither build.
- **Host timings at 100 files, every run to completion:**
  - `-b all`: 908 s against 84 s;
  - apport's `-b -a --system`: 24 s against 3 s;
  - sos's reverse read: 220 s against 20 s.

  Stock makes 540 to 560 fstat-family calls per printed line; the patched build makes a constant number.
- **Default file counts:** `SystemMaxFiles=100` holds a default directory to about 100 files in all. A
  single-user desktop plausibly keeps 10 to 40. The laptop's 492 come from its own settings.
- **The publish scan** stopped the first push: the intermediate commits named journal files with `@`. The
  items were committed again from their final files.
- **The request revised (`main` `04520c2`):**
  - Reviewer 7's points were all accepted, two of them partly. The record is
    `reviews/2026-11-16T1300Z-co46-noble-sru-review-checks.md`.
  - The title is neutral. Impact uses the host's 100-file runs. The Test Plan works on frozen copies with
    `compare-frozen.sh`. "Where problems could occur" reports the open-reader results. The
    `-EBADMSG` wording follows the source.
  - Checking the revision found two more errors, both fixed: Impact said one fstat() per file per entry,
    where the measurement shows several; and the Test Plan's write check reused one tag across the runs
    before and after the upgrade.
  - The review package was regenerated, with no hits, for the second review round before filing.

## A stub where journalctl should be, an audit of the machine, and the leftovers removed (2026-11-16 → 11-22)

- **The stub.** On 2026-11-16 at 12:21:45 a test run wrote its journalctl stub over `/usr/bin/journalctl`
  on the laptop. It ran as root, outside the suite's guards, and a fixture directory it computed came back
  empty. The stub stayed until it was found and the binary restored on 2026-11-20.
  - The persistent journal lost the boot of 11-16 18:48 (72 s) and the current boot from 11-18 13:48 until
    11-20 15:03:07.
  - The closer of trials E3 #12 and #13 read the journal through the stub
    (`evidence/trials/E3/trial-12/`, `trial-13/`, `trial-14/`).
  - The rule that came out of it: tests run only in `devtools/ci-container` or `devtools/sandbox`, never
    through a harness that sources pieces of `tests/run-tests`. `devtools/ci-container` was added to the
    repository on 11-22, and it exports only the tree's tracked and new files.
- **An outside audit of the machine (2026-11-21).**
  - Clean: every packaged file except one unrelated program, a kernel without taint, and stock boot,
    module and kernel settings.
  - Added beside the packages, and this project's: E3 modules left in fallback kernels, ELL in `/usr`, the
    trial label still `E3`, X1's `gvfsd-cdda` diversion and CO-03's `bluetoothd`. Each was matched to its
    record and checksum.
- **Removed on 2026-11-22:** every out-of-tree module (E3 for `-34` and `-42`, and the leftover
  `7.0.0-38` directory with CO-02's `bluetooth.ko`), and ELL in `/usr`. Copies of the modules are in
  `tmp/`. ELL *was* in the linker cache, contrary to the 10-22 note; nothing used it.
- **Trial label.** From the next boot the trials are `stock-fixed`. Rows E3 #11–#14 ran the stock module
  (`evidence/trials/E3/NOTE-label-E3-after-2026-11-12.md`). Row 12 was recomputed from its intact journal;
  row 13 cannot be.
- **Kept on purpose:** the `gvfsd-cdda` diversion until gvfs decides on !368 (19 stalls to 0 on the
  laptop), and CO-03's `bluetoothd`, which runs now and carries the October CVE fixes.

## Five of our kernel fixes overtaken, and what is left to send (2026-11-22 → 11-23)

**The question that day was what to send first.** A readiness rating of every kernel item
(`reviews/2026-11-22T1240Z-kernel-contributions-readiness.md`) and five outside rankings of "the
easiest first submission" agreed on the top:
- CO-38's one-line kernel fix alone;
- then CO-44, with its notes trimmed;
- then CO-43 E, with CO-22's stable request beside them.

A self-contained document for outside reviewers holds the five most ready items
(`reviews/2026-11-22T1513Z-five-kernel-submissions-for-outside-review.md`). On the same day, all
four of its kernel patches applied to bluetooth-next's tip, its two BlueZ tests to BlueZ master,
and CO-22's pair to all seven stable tips.

**Upstream had moved in the week since our last read (11-15).**
- **The mesh transmit path.** The maintainer fixed it himself: `1d7a52778858`, applied 11-19,
  citing Sashiko's reports on the other authors' mesh patches. That covers CO-04, CO-05's first
  patch, CO-06 and CO-14.
- **The advertising duration.** Cen Zhang's `d7e77168da`, applied 11-19, carries CO-12's clamp.
  His v2 changelog says the clamp answers Sashiko's review of his v1, which had no clamp.
- **CO-35's 7.3.y.** The stable team queued what CO-35 asked for 7.3.y by itself, and queued three
  sibling patches on the older lines.
- **What remains ours:**
  - CO-26: a failed add is still lost on the tip, and the patch applies alone;
  - the BlueZ duration tests;
  - CO-35's older-line backports, after a rebase.

**A mistake of ours, caught by a second check the same day.** The readiness report called Cen
Zhang's series `new`, because patchwork still says so. The tree already had it. An "applied or
not" claim is now checked in the tree (`git merge-base --is-ancestor`), not in patchwork.

**Nothing points to our work having been taken.** Both fixes that overtook ours name their
sources: automated reviews of patches on a code path that four other authors had been patching
since September. The project's own records of these defects were public. Being overtaken here
is the ordinary outcome of a busy subsystem, and a reason to send the small, finished items
sooner.

## Testing to a stable standard, every tree moving at once, and evidence instead of votes (2026-11-23)

**The day's work.** Five outside reviews of the send packages led to these changes:
- CO-38's BlueZ test was rewritten from 388 lines to 30;
- CO-44's message was trimmed;
- the btusb fixes became one three-patch series with the leak fix first, on a public base. 105 QEMU runs
  include a new test with several URBs deferred, which leaked on base and not with the series;
- CO-26 was regenerated alone, and its fault injection rerun on the tip.

Two rechecks found only wording and packaging points, all applied.

**The operator set a testing standard.**
- A `Cc: stable` comes only after building and testing on every line the fix reaches.
- The same suites run on bluetooth-next and mainline.
- Each patch that is sent alone is tested alone.
- Exact versions are recorded per image; raw logs are compressed and kept privately.

The first stable-line runs of the day showed it was worth having. A tester hung in the guest on 7.3.5, and every
tree moved during the evening: bluetooth-next, mainline (v7.4-rc4), BlueZ, and seven stable releases. So all
testing was redone on the new tips. One image was built per patch, after a reviewer noticed that the joint image
did not match a send order days apart. A watchdog was added for guest hangs: the known L2CAP deferred-accept hang
(CO-35) on 6.18, 6.12 and 6.6, and an ISO hang on 6.12 (BT-11).

**Result on bluetooth-next, mainline and 7.3.6 down to 6.1.193:**
- each one-line MGMT fix changes exactly its own test case;
- in the ten testers, nothing else changes, and every hang hits the same case with and without the patch;
- no kernel report differs.

The runs also exposed defects on the older lines themselves, on both base and patched, now to be registered:
KASAN use-after-frees on 6.1.193 and a recursive-locking report on 6.12.119.

**The trailers were settled by precedent, not by vote.** Asked for evidence, the reviewers produced checkable
history, and each piece was confirmed in the tree:
- post-split btusb fixes reaching the old `btusb.c` on 6.18 to 6.1, once by hand; on 7.3 the stable team took the
  split itself as a dependency;
- an MGMT correction reverted from stable after it broke bluetoothd;
- the closest MGMT status precedent staying mainline-only;
- Bluetooth's internal errno fixes going both ways.

One reviewer's measurement looked decisive and turned out to be a snapshot: on 7.3.5, `Fixes:`-only commits
almost never reached stable, but 7.3.6, released that day, took 36 of 87. My own register entry on backport
forms was corrected the same evening. Another reviewer found that 6.18 had reverted two device-ID backports whose
firmware was too new for older distributions. That question goes into any ID stable request now, and CO-22's
answer is in its mail: its firmware has shipped since 2015.

**What was learned is now kept.** Every review had been rediscovering upstream practice. Two passes over all
review records and all outside reviewers' texts yielded 149 candidate facts. A third pass merged and checked them
into `docs/upstream-practice.md`: verified facts with evidence, contested questions with both sides, and refuted
claims dropped.

## Asking clearly, the first send in four weeks, and a fix polished for the maintainer (2026-11-24 → 11-26)

**Something upstream was waiting on us.** The operator sensed it, and a scan of every reply to our mails since
October confirmed it. Qualcomm's Zijun Hu had answered the CO-25 report on 10-29, saying that QCA9377 is not ROME
and that btusb does not support it, and our reply had sat unsent for almost four weeks.

Re-reading the first report, the operator saw why the answer had missed. The report was thorough but never said
plainly what we wanted, why, or what an answer would change. The reply was rebuilt around exactly that, then
corrected by three outside review rounds:
- it had called the rampatch the fix, although our tests never separated it from the NVM and the driver's other
  settings;
- it had implied all 74 clean links ran on the upstream entry, when 58 were on a diagnostic build;
- it conceded that QCA9377 has no Bluetooth firmware of its own, which is false: linux-firmware `619d33958d72` added
  the serial pair in 2020.

The tone was set by the operator: explain, never judge the reader. He sent v9 on 11-24 from his own terminal, and it
was on the list within minutes, byte-identical.

**CO-38 became the model package.**
- **On the real laptop,** with the stock kernel, no build and no reboot: adding only instance 2 succeeded, the
  controller accepted the advertising enable, and the kernel reported no instance. That is the bug on real
  hardware.
- **A clean review round,** with no earlier verdicts shown and five reviewers, found no defect in the one-line diff.
  It did find what earlier rounds had not:
  - the "only the mesh instance" phrasing was false, because an ISO broadcast with a chosen BIS number can take the
    same slot (registered as BT-29);
  - the BlueZ message overclaimed for kernels before 6.1, which have no filter at all;
  - "ten testers of the CI" was wrong (it lists eleven);
  - the hangs and the baseline reports needed naming.
- **The operator's principle:** clearer prose is work saved for the maintainer, so the round was opened to polishing
  as well as errors.
- **Two upstream-practice questions were settled by measurement,** not by the reviewers' vote:
  - nothing spaces independent first postings;
  - linux-kernel is the documented default, copied by most contributors and never by the maintainers, with no
    effect on whether a patch is applied. Our records had wrongly called it a fallback.
- **The operator added his own Signed-off-by,** as the sender certifying the patch.

**CO-43 1/3 was tested alone on all seven stable lines,** and every leak disappears with it; it now carries `Cc:
stable`. All seven kernel bodies in the queue now say how their bug was found and which test-only kernel change
reproduced it.

**A lesson about the machine.** The fan that the operator noticed was a forgotten `journalctl` of ours, which had
run for two hours and forty minutes at full core. It is now a rule: when you give up waiting on a background
command, stop it.

## The fix on real hardware, both halves sent, and what the inbox had been holding (2026-11-26 → 11-27)

**The fix ran on the laptop.** The operator's doubt was simple: a virtual machine is good, real hardware gives more
confidence.
- **How it ran:** CO-38's `bluetooth.ko` was built from Ubuntu's own 7.0.0-44 source, checked against 33 dependent
  modules, put in `updates/` and loaded by a cold boot.
- **The result:** Read Advertising Features listed the lone instance 2 that the stock kernel had hidden the day
  before.
- **One overstatement in our own README went with it:** it had called the instance "on air". All we had seen was
  the controller accepting the commands; nothing observed the radio.

**The standard applied to ourselves.** "The full suites before and after" had been met only in part. The gaps were
closed in one unattended night, under watchdogs at three levels:
- **6lowpan:** the CI's eleventh tester, never run before;
- **the new bluetooth-next tip;**
- **the cases cut off by the l2cap and iso hangs,** run separately. A bug in our own runner, a guest reading the rest
  of the case list from standard input, was caught by the progress log within a minute.
- **The result:** only CO-38's own case changed, anywhere.

**Sent, after eight rounds of review that shrank to wording.** The operator sent the kernel patch at 17:19 and its
BlueZ test at 23:36. Between them, three things changed.
- **The commit message became exact:** the mesh instance "is numbered `le_num_of_adv_sets + 1`". That value is a
  default, not the controller's count, on this very controller.
- **linux-kernel was left out,** by the operator's decision. Mainline had made it "a list of last resort" on 11-13,
  and the text we had measured against was bluetooth-next's older copy.
- **A rule we had made was reversed on evidence.** We had decided to hold the test until the fix was applied. Two
  facts reversed it:
  - the maintainer had posted, the day before, tests that fail until his own kernel series lands;
  - BlueZ deliberately keeps kernel testers out of its own checks.

  The lesson we wrote down was a reviewer's: we had been using submission timing to solve an integration-order
  problem.

**What the inbox had been holding.** An audit of every submission, by four outside reviewers with access to the
operator's mail, found three replies from that day that no record of ours held:
- **gvfs !368 was merged;**
- **gvfs !369 had a review** with four points;
- **Qualcomm had answered CO-25:** the Rome 3.2 files that end the original hang are, in its view, a workaround for
  QCA9377, and it will try to upstream the intended firmware.

The notifications sat unread in a category tab. The audit also confirmed what the project had not doubted but never
counted: twelve BlueZ commits released, the kernel fix in mainline and five stable lines, the device-table backport
in all seven, nothing of ours reverted.

**Housekeeping, and a sub-project.**
- **Space:** free disk was 29 GB of 432. Old work areas were exported first, every commit and hand-made file nobody
  else held, then deleted: 74 GB returned. A rule followed: every task cleans its own area at the end.
- **A sub-project:** the operator's impression, that Linux Bluetooth lacks the comprehensive, randomised,
  whole-stack testing that would have caught what we found by hand, became `bt-test-suites/`. It is founded on an
  outside reviewer's three-part design: inventories of the subsystem, generators walking them, coverage reported
  against the map. Design only.

## A morning on its own: one reply prepared, one fix retested, and three tools that lied quietly (2026-11-27)

The operator was away for six hours and approved a short plan first: answer what upstream had given, prepare the next
send, keep the records, send nothing. A timer re-checked the work every fifteen minutes, because the work had stopped
before on its own.

**What was done.**
- **gvfs !369:** all four review points are answered in a local revision. The fourth, whether an audio CD's first
  track can be other than 1, was settled from sources before any code. MMC says the first track number "is not
  required to be one", and libcdio already uses the real numbers.
  - The revision makes gvfs list and name tracks correctly on such discs.
  - On a simulated drive, master and the posted patch get them wrong; the revision gets them right, on master and on
    Ubuntu 24.04's 1.54.4.
  - The force-push and the replies wait for the operator.
- **CO-25:** the acknowledgement to Qualcomm passed its checks and a dry run. Its review request asks one question
  above all: what "you may override the one loaded currently … as WAR" means.
- **CO-44:** retested on that day's trees, to CO-38's standard. The new case goes from 0 of 3 to 3 of 3 on all seven
  lines, and nothing else changed in eleven testers and the 68 cases after the known hangs.

**Three tools that lied quietly, each caught by looking at output rather than status.**
- **The lore archive:** a plain fetch updated nothing the reply finder reads, so "no replies" would have stayed true
  forever. It now fetches into `master`.
- **The cases after the hangs:** the first run reported a result for every case, but every guest had exited 127,
  because a cleanup had removed the testers. The rerun then skipped eight of those dead logs because they existed.
- **The list's CI:** VerifyFixes said the fixed commit did not exist, only because its clone was too shallow. Rerun
  deeper, the one remaining complaint comes from the patch's unsigned ending, which the operator's Signed-off-by
  ends.

**The records** gained an addendum to the plan, from a re-read of the registers:
- CO-02 v2's shape was already settled in the package;
- the Ubuntu bundle's open questions are the operator's decisions, not conflicts;
- several ready packages were missing from the plan;
- a log copy (D-4) is due before about 12-20;
- the 74 links of the original fix are 50 mSBC and 24 CVSD, and only mSBC links ever died.

## A fix applied, a headset that cannot be set up, and a flood of our own making (2026-11-27 → 12-01)

**Applied.** On 2026-11-30 the maintainer applied CO-38, the Read Advertising Features fix, to bluetooth-next
unchanged, as `1ba14ad45de9`. It was checked in the tree, not in patchwork, and by patch-id. Four days earlier both
halves had been sent. The acknowledgement to Qualcomm went on 11-27 after three review rounds. Each round narrowed one
sentence: what Zijun Hu's "you may override … as WAR" does and does not say.

**A headset that cannot be set up (U32).**
- **11-30:** the Shure AONIC 50, set up from GNOME Settings in pairing mode, bonded over LE. The result was "Connected",
  with no audio. Pairing it over BR/EDR with `bluetoothctl` fixed it.
- **12-01:** after a Forget, the same happened again, and the workaround failed twice. The "BR/EDR-only" discovery had
  been merged with another client's into an interleaved one, so the LE advertising was heard last and the pairing went
  to LE again. A forced BR/EDR pair at the management level hung.
- **What it shows:** on BlueZ 5.72 this dual-mode headset, which advertises Flags `0x00` on LE, cannot be set up
  reliably by any route a user has. It is BlueZ #2700 on our hardware. The fix, CO-27, is analysed but not written.

**A flood of our own making.**
- **The symptom:** free disk fell about 1 GB an hour. 98.7 % of kern.log was one debug print, `__hci_sched_sco`, left
  on from the BT-1 investigation.
- **The cause:** our `bt-dyndbg` already switched it off, under its old name `hci_sched_sco`, which the 7.0 kernels no
  longer use. A suppression list that matches nothing says nothing.
- **The fix,** on the operator's word: the two sites switched off live, and the fixed tool installed. Every other
  debug print stays, for bugs still to find.

**Our own CI was red for five days unnoticed.** The publish scan passed on every push, but the repository's GitHub
checks failed, after evidence scripts were "sanitised" into broken shell on 11-26. It was found only by reading the
operator's mail.

## Five review rounds for a CD fix, and the listener who must not lose a song (2026-12-01 → 12-03)

**The fix.** gvfs !369 refuses CD track names that are not on the disc. On master, `Track 99.wav` wedged the drive
for five minutes and `Track 257.wav` played track 1. The maintainer's review (11-26) asked for four things. Answering
the fourth, "if the first track need not be 1, fix listing and metadata too", turned a ten-line fix into a small
redesign.

**The research that changed the patch.**
- **The operator's question:** could a stricter check hurt a happy listener whose odd CD plays today? Two outside
  research rounds answered it.
- **What exists:** discs numbered above 1 are real (a 1991 Messiaen set, disc 2 = tracks 11–20). Odd numbering (gaps,
  duplicates) was never found, and Linux could not present it anyway.
- **The one real loss:** "hidden track one audio". libcdio-paranoia's track 0 is the pregap before the first track,
  and master returned it for a typed `Track 0.wav`. A disc-image test proved it byte for byte, and the posted patch
  had refused it.
- **The operator's rule:** a fix must not take away what works; widening is a separate change. So the revision
  keeps Track 0, narrowly: only with a pregap and valid track numbers, unlisted.

**The rounds.**
- **Six outside rounds and three cross-reviews,** each with a self-contained document, because reviewer sessions
  cannot be continued.
- **Their catches:** a range check that Track 0 bypassed; a wrong reason for skipping the audio flag; "as before",
  which implied master checked ranges; a real-drive claim borrowed from an earlier build (so the final build was run
  on all 13 tracks); and the doubled image result.

**Two lessons.**
- **Our own:** all five reviewers approved a *replacement* MR description that would have deleted the posted test
  program's link and test list. The operator caught it: append, never replace.
- **The automated check:** the comments, read back in the operator's browser through GitLab's API and compared by
  hash, showed one reply (note 4) was never posted. No visual check had noticed.

**Also in these days:**
- BlueZ #2700 died to a stale bot;
- our CI had been red for a week over placeholder paths that a publication clean-up had made invalid shell;
- the Shure headset (U32) defeated every pairing route on BlueZ 5.72.

## A busy morning, the evidence moved off the disk, and a one-line fix reviewed again (2026-12-03 → 12-04)

**The morning (12-03, 04:25 to 09:00 CET).** The operator was away and asked for as much progress as could be made
without him. Every test ran in QEMU or containers. The hand-off is
`reviews/2026-12-03T0800Z-hand-off-of-2026-12-03-morning.md`.
- **CO-02's v1 can deadlock as sent.** Its lock-cycle reproducer hangs 3 of 3 on the old base. The current tip is
  protected only by another author's `f99caa0d2467` (11-21), which no stable line has. The v2 candidate puts a
  non-sleeping patch 2 in.
- **CO-43** was overtaken in part (`0aed540213bb`) and became two patches.
- **CO-27:** four BlueZ commits for the Shure headset (U32), plus an Ubuntu 5.72 backport. Built, not installed.
- **The CD stack:** X8, a libcdio-paranoia spin before a data first track, was traced to a library fix.
- **CI:** `access-audit` was green again after 17 days.
- **What was believed, and corrected:** E3 trial rows 11 to 13 and #14 had run stock `-43` under the E3 label, and
  #9 is BT-17, not BT-1. The BRIEF said so wrongly; it and a new `evidence/trials/results-corrections.md` now say
  what each row is.

**The evidence, moved (12-03 evening to 12-04 morning).** The operator's words: delete what is verified as
compressed and archived; recompress with verification; move, not copy, what is unlikely to be needed.
- **474 raw captures** were deleted, each only after its hashes matched the manifest.
- **Journal exports** were recompressed; text logs were archived.
- **1,045 low-probability archives** went first to another partition of the same disk, then to the operator's Google
  Drive. A source-built client, a project-only folder, and a hash check at every step (67.7 GiB, 0 differences).
  The Drive is now their only copy, and `archive/OFFLOADED.tsv` says where each one is.

**CO-44, the first focused round (12-04).** Five outside reviewers read the one-line MGMT fix and its BlueZ test.
- **The diff:** all five approved it.
- **What they caught was in the words and the test.**
  - Two sentences claimed more than had been checked (pairing, "every MGMT command").
  - The testing note said "plus KASAN and lockdep" for a config that already enables both.
  - The test's drop hook could, if a command were ever sent twice, satisfy both of the test's conditions alone and
    pass without reading the reply.
- **None of it broke the fix.** All of it would have reached the maintainer.
- **A sixth defect, unrelated:** Unpair Device passes a raw errno where a status byte belongs (BT-30).

**The lesson repeated:** the reviewers could not fetch the exact bluetooth-next commit and read nearby trees instead.
Every claim we kept was re-read on our own copy of the exact tree.

## A withdrawal on the list, a sharper one-line fix, and a laptop that stopped (2026-12-05)

**CO-02 v1 withdrawn (02:00 to 07:51 CET).** The 12-03 finding stood: v1, sent 10-27 with `Cc: stable`, can deadlock
on any tree without `f99caa0d2467`.
- **The note.** It asks that none of the three patches be applied. It went through four outside review rounds and
  two cross-reviews, ending with six approvals of the text as is. The operator sent it from his own terminal at
  07:43:59 (server 250, on lore by 06:48 UTC).
- **What was believed, and corrected on the way:**
  - The first draft cited a lockdep report as evidence. That report also appears on the base kernel: lockdep reports
    the first inversion it sees, then switches itself off, so the report says nothing about this chain.
  - The first draft said mainline lacked the fix. In fact it has had `f99caa0d2467` since the Bluetooth fixes merge
    `0a0ed7e313b8` (12-01).
  - The exposure is 7.3.y and 6.18.y only, since 6.12.y lacks `e6720779ae61`.
- **What it changed:** STATUS marks the row WITHDRAWN. v2, a candidate since 12-03, goes to its own review round after
  CO-44's.

**CO-44, the second focused round (morning).** Five reviewers, and no defect in either diff.
- **What changed:**
  - one sentence now names the `mgmt_status()` path;
  - the testing note says which version of the test ran on which tree, and that hung-task detection was added;
  - the BlueZ test gained two blank lines (BlueZ style rule M1) and a comment.
- **Re-measured:** the compiled test is byte-identical to round 1's without the sanitizer's line numbers. On
  bluetooth-next `add478b0177d`, base fails 0 of 3 with 0x05 and patched passes 3 of 3 with 0x08; the bot's nine
  checks pass. The package is `send-20261205/`.
- **`Cc: stable`** became a research question with data (`reviews/2026-12-05T0300Z-…`), for the operator to decide.

**Other work.**
- CO-46's journalctl evidence came to `main` from its research branch.
- **The operator decided** that defects found anywhere, off-topic ones included, get a registry entry and a fix like
  any other.

**The laptop stopped (13:04:49).** The journal ends with no shutdown sequence; the next boot logged at 13:05:52.
- **Just before:** Bluetooth audio to a headset was working at 13:04:47, and there was no kernel Bluetooth error. The
  cause is unknown, as at the abrupt stops of 10-13 and 10-19.
- **Two losses:**
  - the open trial "stock-fixed #1" of 11-26 ended without a row, and the new boot opened another trial with the same
    number, in the same directory;
  - the export of the stopped boot's journal hit its 2-hour timeout and left a `.partial`, the third such export.
  - Both are registered in STATUS "Repository health". The first trial's evidence state is in
    `evidence/trials/stock-fixed/trial-01/NOTE-two-trials-one-number.md`.
- **A misreading, corrected:** `journalctl --list-boots` gave the stopped boot's first entry as 11-30 04:00:09. That
  is the oldest entry still retained. The kernel log shows the boot began 11-26 05:41.

**A review of the records (evening).** It asked which corrected facts are actually read first when work resumes.
- **What survived:** the BT-1 facts survived because they were corrected in BRIEF §0's Foundation block itself on
  12-03.
- **What kept being lost:** the beliefs retracted in §5, and the fact that D1–D14 of 11-02 are recommendations, not
  decisions, both sat outside that block.
- **What changed:**
  - **The Foundation block now says why each main retraction happened and which rule it left.** Two examples: a
    reboot is not a demonstrated recovery on this laptop, while a cold power-off is the documented one; and E1 left
    out the wideband flag separately from the one ROME effect it removed. It also says what the three kinds of "D"
    ids are.
  - To stay within the length of what is read first, some Foundation sentences were shortened. The details they lost
    (the full Qualcomm quote, EX-023's boot date, the module path) are still in STATUS and the exhibits.
  - STATUS's date line now separates when the page was edited from when upstream was last checked. It had shown
    12-04 17:00 while its rows changed on 12-05.
  - D-4's remaining parts are stated: the current text logs need copying after the 12-06 rotation, about four weeks
    of margin by the policy (an estimate); and the boot exports that time out.
  - The CO-02 v2 readiness cell had said "checkpatch and CI to do" since 11-16, which was done on 12-03.

## Faster checks, a second suite, and firmware from Qualcomm (2026-12-06 → 12-08)

**The checks before every save (12-06).**
- **Why the suite now runs before every save:** with a trial open on every boot of the laptop, the suite had never
  run before a push. CI on main stood red for 16 hours unnoticed.
- **Where it runs:** the save step now runs the whole suite in the container (`9449af7c`), in parallel (12 workers,
  `53a3ff7f`).
- **The test-suite maintainer's speed-up:** `repo-validate` had been starting about 60,000 small processes per run.
  It went from 68 s to 5 s. The fix taken from them was itself corrected first: a Python warning would have shifted
  the parser's results.
- **The result:** a save's suite run went from about 100 s to 30-40 s.
- **A second cause of red CI:** a coverage exclusion that pointed at moved lines, fixed by the same maintainer
  (`7a37518a`). One flaky timing check (bt-trace rotation under profiling) was found on the way.

**A second suite, kept apart from the first (12-06).** The project reviewer, now the owner of a new sub-project,
designs a suite that would find whole classes of Bluetooth defects, not only the ones met by hand.
- **Landing:** it landed on main as `bt-defect-discovery/` (`96a2f64a`).
- **Its naming rule:** "the test suite" keeps meaning only `tests/run-tests`. "Discovery" is never written without
  "defect", because Bluetooth discovery is device scanning.
- **Checks made for it on main:**
  - the one-line defect descriptions sent to its outside reviewers, against the registers (`6ee2cd0f`: 2 wrong, 12
    imprecise);
  - publish scans of its pending pages;
  - the outside sample it asked for: 40 of 273 upstream fixes since v7.2, drawn with a fixed seed (`840a58f2`).
- **Its owner now runs the full publish scan without waiting:** the wording list is fetched as one file.

**Qualcomm answered with firmware (12-07, read 12-08).** Zijun Hu, who had said on 11-26 that the Rome 3.2 files are
not the intended ones for this part, linked a commit with a QCA9377 rampatch and NVM for board 0x0023.
- **Checked as data before anything else:**
  - provenance: an unsigned commit in a new repository, vouched for by a DKIM-verified Qualcomm mail, with the
    repository's other files byte-identical to linux-firmware's;
  - structure: the same ROM and even the same patch number, and NVM radio tables that differ;
  - a scan for USB descriptors that would let a controller pose as a keyboard or a disk: none.
- **The laptop's kernel would not load the files by itself:** this controller reports no board id.
- **A test is staged, not run:** hash-checked install and rollback scripts, plus a udev guard that refuses any other
  device or non-Bluetooth interface on the internal Bluetooth port (`d08d961c`). It waits for the operator and a
  cold boot.

**What was believed, and corrected.**
- **CO-43:** on 12-03, the upstream deferred-URB fix's `kfree_skb()` was judged "safe by reading". It is not:
  interrupts are off there. The upstream author changed it to `dev_kfree_skb_any()` on 12-07, which is what our own
  version used.
- **The recovered trial:** the small buffer counts of its later calls were first put down to the debug prints being
  switched off. They are rsyslog dropping lines during calls; the journal still holds them (`c4bbce8b`).
- **BT-21:** it also covers controllers that answer with their own timeout statuses. CO-44's record already said so;
  the register entry lagged (`e0441fbe`).
- **The journal export:** the fixed tool completed the 9-day boot that had timed out before (12-06 06:34, 2.2 GB).

## A second version retested, a bot that asked for a resend, and a front page brought up to date (2026-12-08 → 12-13)

**What happened.**
- **CO-02 v2 (12-08).** Regenerated on bluetooth-next `37d36a7c7d90`: one hunk no longer applied because an
  upstream commit had reworded a comment in its context. The changed lines are identical. Retested in QEMU
  (sco-tester 31 → 33 of 33, l2cap-tester 152/152, the debug-delay reproducer's race cases fixed). A self-contained
  review request was written (`reviews/2026-12-08T0730Z-…`). It has not been given to reviewers. On 12-09
  bluetooth-next took more SCO and `hci_conn` fixes; the patches still apply (12-12), but the request needs a
  re-read against that tip first.
- **The defect-discovery sub-project (12-08 → 12-09).** Its design was signed off by seven outside reviewers
  (version 3.4.5), and its first prototype was cut into tasks. The owner decided that its branch comes to `main`
  by a real merge, not a squash. Its maintainer renamed the identifiers that collided with this project's and fixed
  the one suite check its evidence script tripped. The merge was test-run on `81d9345a`: no conflicts, all 1,273
  checks. It waits for one decision (below).
- **U34 (12-09).** The Lenovo earbuds came up with only the hands-free profile. The cause is a collision: after a
  reconnect, the earbuds and bluetoothd each set up A2DP; bluetoothd's own setup tries to close the stream the
  earbuds configured, fails because that stream is not open yet, and the A2DP session is dropped. The archived
  journals hold 12 occurrences since 2026-08-18.
- **U35 (12-11).** The Shure headset said "battery low" at 2 %, and the desktop said nothing. The level does reach
  UPower; UPower raises a warning only for a device in the state "discharging", and its BlueZ backend never sets a
  state.
- **Upstream (read 12-12).** CO-38's BlueZ test was applied unchanged on 12-10 (`766f9ec42a39`). Qualcomm's
  firmware offer of 12-07 is unanswered and untested. gvfs !369 has no new revision.
- **X9 (12-12 → 12-13).** Two days after the test was applied, BlueZ's CI bot wrote that it "was never applied"
  and "must be resent". The bot's cleanup script closes an old pull request on age alone. A fix was written for
  `bluez/action-ci`, with a unit test and a replay of the whole bot in a container against the 24 real series that
  got that mail. Round 1 had one reviewer; round 2 had six, all "submit after changes". Nothing is posted.
- **The laptop (12-12).** It stopped abruptly at 20:08:56 and booted again at 20:10:29. A reboot on 12-08 at 10:13
  was orderly.
- **The front page (12-12 → 12-13).** The owner found the badges and the description out of date. The README's
  opening and the repository's description now present a Linux Bluetooth stack project that began with one
  controller's hang; CO-02 is shown as withdrawn, and the accepted list has twelve BlueZ commits.

**What was believed, and corrected.**
- **BT-7's a2dp crash.** Its guard was counted firing four times in August and September without a cause. Each
  firing comes in the same second as U34's failed close. The crash that `0bed9886cff3` stopped was this collision,
  and the collision itself was never fixed.
- **The front page said CO-02 was "under review"** for a week after it was withdrawn on the list (12-05). STATUS and
  the register were right; the README was not updated with them.
- **X9, "nothing was lost" in testing.** The first test of the fix used fakes and two real series. The owner asked
  whether the patch had really been tested; the replay of the whole bot followed, and its control (the unmodified
  bot reproduces the 24 real mails) is what makes it a test.
- **X9, the mail.** Round 1 kept the old text "never applied to the tree" for a series with all patches pending. A
  reviewer pointed out that the bot cannot know that. The mail now lists what patchwork still has as new.
- **X9, "partly applied".** Pull request 2926 was recorded as having two of four patches applied. All four are in
  BlueZ master, committed together on 11-25; the pull request's version differs from the applied one only in a comment's layout, so patchwork never matched two of them and
  they stay "new" (found by a round-2 reviewer, checked in the tree 12-13).
- **X9, "the sync closes it".** The fix leaves an applied series to the bot's sync step. Four round-2 reviewers
  found that the sync does not get there when no patch at all is new: a helper returns an undefined name, and the
  caller returns before its cleanup. The replay did not show it, because 22 other series were still new.
- **The owner is not "the operator".** The owner asked on 12-09 that the word not be used for him; new text says
  "the owner". Older text is unchanged.
- **Fixes that were proposed and not made, and a decision that was not taken (12-13).** Record fixes proposed on
  12-08 waited five days for a yes that nobody had asked for plainly, and the same gaps met the next restart of
  the work. The owner approved them on 12-13 and they were made that night. Lists written inside cells had cut
  STATUS's Submissions table after four rows of twenty, and its Issues table after ten of seventy, for any reader
  that takes a table up to its first non-table line (`devtools/status-tables` now checks both). The stale header
  and the CO-25, CO-02 v2 and CO-44 notes got dated additions. Two attributions were wrong. A fixed order of
  contributions, and "wait until the previous one is sent", had been written down as the owner's rule: his rule
  is one patch or one connected set under review at a time, and the order is a recommendation that allows
  exceptions. X9's scope had been written down as "settled" on the strength of reviewers' replies to remarks of
  his: he decides it during the review rounds. His wish the same night: keep the reasoning in the records, and
  do not turn it into rules, which limit and waste.
- **X9 became two patch sets, and seven wrong mails instead of two (12-13).** Round 2's main finding was that
  the fix leaned on a part of the bot that fails when no patch is new. Repairing that part's two obvious lines
  turned out to be dangerous: a malformed answer then reads as "nothing is new" and every series pull request
  is closed for good, which the replay showed with the real bot (all 24). So the sync fix is its own patch set
  with a guard first, and the owner had both reviewed in one document as a connected set, leaving "one pull
  request or two" to be decided during the rounds. Comparing the patches with the tree, which reviewers had
  asked for, showed that seven of the 24 mails were about changes already in the tree, six of them through
  another version of the series being applied: the reason the mail's wording has to change, not only its
  condition.
- **Round 3 put the two patch sets at different distances from done (12-13).** All five answers said: two pull
  requests, the mail fix first. The mail fix had one hole left, found by four of them: the mail was composed
  after the pull request was closed, so a series lacking a field was closed without its mail. The sync fix
  met a harder objection: no check of an answer's form can tell a wrong empty list from a true one, and one
  reviewer pointed out that the state it repairs has never been seen in four years. It was improved where
  the reviews were certain and held for the owner's decision. Two claims of ours were corrected by reviewers'
  own checks: "in the tree by commit date" became "public before the mail", proven by the base of a later
  pull request; and "another version was applied" was withdrawn for the patches whose changes are identical.

## Six opinions weighed, one more hole closed, and finished work shown, not offered (2026-12-14 → 12-21)

*Written 2026-12-14. The first paragraph stood at the end of the previous chapter until this one was opened.*

- **Round 4: the reviewers were asked for research, and agreed (12-14).** The owner asked that the round-4
  request say plainly that he wanted their own research for his two decisions; two questions were added. All
  six answered with research and with the same advice: two pull requests, the mail fix first, and the sync
  fix not sent now but offered. None found a trace that the state the sync fix repairs had ever occurred;
  several pointed out that a closure has been final since September, and that the comparable bot reads a
  series again before it closes. The owner reminded us to take reviews as opinions, not as truth or as
  orders: four reviewers called the mail fix ready, two reproduced one more way for a pull request to be
  closed without its mail, and that one was checked, found true and fixed, at the price of one more short
  round.
- **Finished work is shown, not offered.** All six reviewers had advised keeping the sync fix back and
  offering it in the mail fix's text. The owner questioned the premise: if the work is done and good, why hide
  it, why make the maintainer ask for it, and why make him wait for an answer from a project that, with all it
  has in hand, may be slow to give one? Asked for an opinion, we found that the reviewers' advice had joined
  two things, not asking for a merge and not showing the work, and that only the first had reasons behind it:
  the sync fix changes when pull requests are closed, a closure is final, and nobody has seen the state it
  repairs. A link to a branch was our first suggestion. He preferred a draft pull request as the more
  straightforward form, and for the maintainer's freedom: on a draft he can comment, ask for changes, change
  its state, or merge it if he finds it good. He asked for the round-5 request to cover both again, which was
  done the same morning; the sync fix's text now begins with why it is a draft. What is recorded is his
  preference and its reason. Opening either pull request, and in which order, is still his to decide after
  the round.
- **What a reviewer's "true" is worth.** Of the claims of round 4 that could be checked here, most held (the
  message built after the close; the base GitHub reports for a pull request not being the commit it was built
  on, for two of four). One did not: a character that cannot be encoded was reported to raise, and in the
  bot's own image it does not, so no test was written for it. The evidence script was corrected and every
  conclusion drawn from it stood.
- **The records were checked against themselves.** A reading of the project's own state that morning found
  this file's newest chapter dated to 12-13 while holding paragraphs of 12-14, and found the owner's
  preference for a draft written down in five places as his "direction", firmer than his words. Both are
  corrected here and in the register. The same reading found the contributions that wait for him (CO-44,
  CO-02 v2, CO-43) known by little more than their names at the start of a working session, although the
  register describes each at length: the long cells hold their history, and nothing short says what each
  one is for. That is an open question of how the records are read, not yet a change.
- **A disconnect that did not hold, tested by the owner three times in twenty minutes (U36, 12-14 late
  evening).** He disconnected the Sennheiser in Settings to switch headsets, and it was connected again at
  once. The logs showed the laptop doing what he asked and the headset asking back 1.4 s later, accepted
  without question. A second try held; the only difference in the log was that no music was playing. He
  then tested exactly that, with music on, and the headset came back again. So the register holds three
  dated attempts and a lead that survived its first deliberate test, recorded within minutes of each
  event, with the raw logs and his screenshots kept on the machine. The capture and the source are still
  to read; nothing on the laptop was touched.
- **What the capture said, and one wrong reading (12-15, after midnight).** The capture showed that the
  laptop never cut the link: it closed the channels, and the headset ended the link itself and paged back.
  The register had said "disconnected by the local host" for a reason code that means "remote"; corrected
  with its date. BlueZ's source explained the rest: a 2 s wait before the host cuts the link, and a refusal
  of 2015 that ends when the link does. The owner asked who had decided this and why; the answer was in a
  2020 list thread, readable only after he changed network.
- **Six researchers, then measurements instead of votes (12-15).** A self-contained research request went to
  six outside reviewers. They found what we had missed: a sentence of the Hands-Free Profile that forbids the
  headset's return, the headset's own manual, a timer in current BlueZ that completes such a return, and a
  revision we had called upstream that was a local commit. They disagreed on the cause and on the remedy, and
  each disagreement became an experiment: an emulator reproduced the daemon's side without the headset (10 of
  10), and on the owner's word a probe ran on the laptop in two batches. The headset returns only when the
  disconnect comes within about 0.6 s of a streaming transport; refused, it tries three times and stops; a refusal
  of 10 s held; a host-side disconnect did not help; suspending first helped only with a wait. The owner's
  first figure, 2 to 3 s, did not survive; his two principles did. Seven sentences of our own reports said
  more than the runs showed and were narrowed in a second round.
- **"We should not be creating work for maintainers" (12-15).** All six reviewers advised asking the
  mailing list before writing a patch. The owner refused: the reading, the experiments and the testing are
  our homework, and a maintainer should receive the finished result with its reasoning, to accept or to
  refuse. Asked again, all six withdrew their advice, and three of them said that their agreement, first one
  way and then the other, proved little. What was kept from them were limits: one solution, "complete"
  and not "final", a short mail, and no more work than could change what is sent.
- **A second defect, and a status page written against the clock (12-15 → 12-16).** The emulator showed, twice
  in eighty runs, a device whose profiles work while it is shown as not connected (BT-31). Two candidate
  fixes for U36 were set against nine criteria written before the comparison, and the first was being
  built when the owner asked for everything in hand to be written down at once, piece by piece, without
  re-reading; an addendum then checked that page against the files.
- **Two prototypes, and a row that said too much (12-16).** The first candidate (refuse the page in the kernel
  for ten seconds) passed its tests; the second (let the link return and end it) kept the profiles away but
  let the peer return six times in ten seconds, and twice missed a link where the second defect had removed
  the event it relied on. So the criteria written beforehand chose the first. A re-reading of the first
  one's raw results the same night found that our own table had dropped a limit its run had reported; the
  row was corrected with its date. A second remark from outside found more: we had written that a hold does
  not hinder the laptop's own connections, on runs where only the link came up and the connect failed; the
  kernel's source says no channel is made to a listed address. The first candidate kept its lead and gained
  a cost.
- **The cost measured, a test in upstream's form, and an old defect met again (12-16 → 12-17).** A plain socket
  to a held device fails or is late, as for a blocked one; the reproducer became a test file for upstream's own
  framework, failing on unmodified master and passing with either candidate, and in its runs the second defect
  (BT-31) showed itself without any fixture of ours. On 12-17 the owner paired the Shure and got its microphone
  with the sound on the laptop's speakers: the session log traced it to three choices made in the Sound panel
  57 hours before (U21 a third time, with U11).
- **A reply that had been waiting eight days (12-18).** Asked whether we were stuck, we read every upstream
  again. The list held nothing new. The owner's mail did: the gvfs maintainer had reviewed !369 a second time
  on 12-10, with four requests, while our records said "waiting for the maintainer" and planned a reminder to
  him. The notification had not been read; the weekly reading of that mailbox had not been done since 12-12.
- **Answering him properly (12-18 → 12-21).** His four requests became two gvfs commits and, for the third, a fix
  in another project, libcdio, whose function gvfs takes track lengths from. Three review rounds in four days.
  The first found our libcdio report out of date and raised two points that most reviewers said to leave; the
  owner said to investigate instead, and both were real: a data track's pregap had been served as audio, and a
  lookup was done twice. The final code was run on the real disc: 13 of 13 tracks identical to a direct read.
- **"Did we research all the drivers in the universe?" (12-19).** In the second round a reviewer proposed a
  safety check in libcdio and we declined it, because most reviewers saw no need and "no driver was shown" to
  misbehave. The owner would not have a decision rest on a vote or on a missing example. An experiment with a
  made-up driver, 13,824 cases under a memory checker, showed that our fix had indeed dropped a refusal the
  old code made, that the reviewer's check refused too much, and that a third, one-line check was right.
- **Two more lessons about asking (12-21).** A request for a third round listed eight known limits and asked
  the reviewers for a plain yes. The owner asked why a round starts while we can still close limits
  ourselves, and, when he ran it anyway, why its wording told the reviewers what not to say. They said it all
  the same: no defect in the code, and half a dozen true remarks, among them another sentence of ours that
  claimed more than had been checked. The limits are being closed by experiment; the next request will ask in
  neutral words.

## Thirteen answers and no defect, four days of storage, and "we need to move forward" (2026-12-21 → 12-25)

**What happened.** The answer to the gvfs maintainer's review of 12-10 went through two more review rounds on
12-21 (seven answers, then six). Neither found a defect in the five commits. Both found sentences of ours that
were wrong or too wide, and each was put to a run before the text changed: the libcdio fix refuses track numbers
above 99 where the old code did so only above the count; the signed overflow at the end of the function can be
reached through the FreeBSD driver; gvfs master lists tracks 2 and 3 on a disc numbered 2 to 4, not nothing; a
documentation error in `make check` was our own set-up. The libcdio work grew from one commit to three (the fix,
a test with a small driver, an unsigned subtraction). The real daemon was run on a virtual drive in a guest.

Then the disk. The capture archive had reached its budget on 12-20 and the archiver was refusing captures; free
space was 15 GB. In four days: 521 older capture archives moved off; all 74 old work areas archived whole,
audited for knowledge that was in no record, the gaps recorded, the hand-made files exported, the areas removed;
92 commits on side branches that were on no remote pushed to the private repository; the cloud backup made to
work again (its sign-in had ended every week because the access client had been left in a testing state; it was
published on 12-23 at the owner's request); every archive copied there and compared; the copies on the second
partition and 574 raw captures already archived deleted on the owner's word. Free space on 12-25: 106 GB.

On 12-25 the owner said the project had been stuck in housekeeping and asked for documents he could give to
reviewers who know nothing of the earlier rounds. libcdio's main had moved by 37 commits in four days, most of
them in the BIN/CUE driver our test uses. The three commits rebased without conflict; every libcdio test was run
again with the same results; a new self-contained request was written
(`reviews/2026-12-25T0529Z-gvfs-369-and-libcdio-answer-to-maintainer-review-fresh-round11-selfcontained.md`).

**What was believed, and why it was wrong.**
- That a review round could start while we still had gaps of our own to close, and that it could be worded as a
  choice between two answers. The owner objected to both; the round found things anyway, which is the argument
  for open wording, not against waiting.
- That "the work areas are recorded": most were not when the owner said so. The audit found a handful of real
  gaps (a stopped test run never written down, a decision sheet in no record) among many leads that were wrong.
- That "ported to the main line" meant "backed up": the side branches' own commits were on no remote.
- That nothing was lost while the capture archive was full: written before it was checked.
- That a finished, reviewed answer stays finished: its base moved by 37 commits while it waited.

**What changed.** A review request is now checked the way its reader will use it: every patch in the page is
taken out and applied to a fresh upstream tree. The hand-off says which question each record answers, since
"unanswered upstream" and "answer prepared" were both true and stood in different files. `docs/work-area-archives.md`
indexes the archived areas. The registers gained X14 and X15. The knowledge of the stretch is in
`reviews/2026-12-25T0728Z-project-knowledge-review.md` and its addendum, which also records what is open: the
capture archive is again at 86 % of its budget, the answer to the gvfs maintainer is unsent after fifteen days,
and nothing new has been submitted since 11-26.

## Fresh eyes, a page cut in three, and the disc read once more (2026-12-25 → 12-30)

**What happened.** The answer to the gvfs maintainer was given to reviewers who had seen none of the earlier
rounds, as a self-contained page, and then three more times in two days: after their first answers, as a short
page holding only the differences, and after their answers to that. One reviewer could not take the page at all;
cut into three parts that can each be read alone (gvfs; the libcdio numbering fix; the libcdio test and
subtraction), it went through, and that reviewer then found the one real code point of the whole exercise.

No reviewer found a defect in the five commits as they stood. What the rounds changed in code:
- gvfs: a name that does not parse is refused before the drive's table is consulted (three driver calls before,
  none after); and file info and the listing refuse a track whose sector range is broken, as open already did.
  The second was the split page's finding: our own listing by the disc's numbers had made such a track visible on
  discs where master showed nothing, with a size of 114 bytes, or a negative size shown as a huge number, and
  "can read", for a file that open refuses.
- libcdio: the test commit became one file, including the private header the way upstream's own newer tests do;
  its small driver was tightened so that the extreme case cannot pass when the wrong end of a track is asked for.
  The library change itself did not move after 12-21.

What they changed in what we know: master on a disc numbered 2 to 4 gives each listed track the metadata entry of
the next (seen on the real daemon after two reviewers read it in the code); both fixes together give every track
its own title and duration; `Track 0.wav` works through the FUSE path; both libcdio suites are clean under
sanitizers; releases 2.3.0 and 2.4.0 carry the faulty form. Seven defects outside the work were registered (X16
to X21 and the widened X19: libcdio's CD-TEXT decoder numbers the strings that end in the disc string's pack from
1, wrong on 159 of 434 generated discs numbered from 2).

The 13-track disc was read again on 12-27 with the final code, because the comment to be posted said "with the
two commits" of a run made before the last change. The backend was built in a container by the recipe of 12-18,
which first reproduced the 12-18 binary bit for bit; 13 of 13 tracks were identical to direct reads. Upstream moved
four times under the work (libcdio by about sixty commits since 12-21); each time the commits were rebased
without conflict and the tests run again.

**What was believed, and why it was wrong.**
- That "file info for a broken sector range" was an old behaviour to leave for later. It was old only for discs
  numbered from 1; on the others our commit introduced it.
- That the first track's artist is what CD-TEXT loses on discs numbered above 1. It was what our two test discs
  lost; the rule is about where strings end in the packs, and titles go too.
- A reviewer's count (161,799) quoted on our page unchecked; the recount gives 156,849. A reviewer's report that
  `make distcheck` fails on plain main, later withdrawn by the same reviewer. And our own first real-disc run of
  12-27, which failed on every name because installing the new backend had unmounted the disc.

**What changed in method.** A page for reviewers is now checked as its reader uses it (every patch taken out and
applied); a long page can be cut into parts that stand alone; after a round the reviewers get the differences,
not the whole again. A sentence that says "tested with these commits" is made true by running the test again,
not by narrowing the sentence, when the test can be run. And the owner's two reminders of these days stand as
written: a count of opinions settles nothing, and what we can check ourselves is not left to the maintainer.

## Readers with no history, a vertical tab, and a set grown too heavy (2026-12-30 → 2027-01-01)

**What happened.** The page for reviewers was rewritten to tell the work as it stands, with no reference to this
repository and no review history, and given to readers who had seen none of it. The owner expected no more
significant change. Two of them found real things by running code. GLib's strict number conversion lets one byte
through, a vertical tab, and a sign after it: `Track \v1.wav` read all 54,503,010 bytes of track 1 from the
13-track disc through the build that was installed. And our libcdio test could not see a missing range
comparison in the function it tests, because its small driver refused out-of-range tracks by itself; with the
comparison removed, every test passed. Both were fixed: one condition in the gvfs parser, and a driver that
answers for every track number (the removal now fails with hundreds of lines). A recheck found one more hole of
the same kind: no test disc numbered above 1 reached the lead-out branch. One line closed it.

One reader reported, twice, a leak in the first gvfs commit that is not there; reading master and the commit
settled it both times.

On 2027-01-01 the owner said the set had become too heavy and asked for it to be cut into independent
contributions. The fact that shapes the cut was found by reading the commit the maintainer had reviewed: it
already lists a disc by its own track numbers and indexes metadata from the first track. So that work is not an
addition and stays; against that commit only one piece is both new and independent of his four requests, the
refusal of a broken sector range in file info and the listing. Nine reviewers answered the plan within hours:
six would move that piece to a request of its own, one would keep it because the cut tree advertises a file that
cannot be opened, one would make it a third commit, one would decide by what the cut tree publishes. A
three-commit branch with the same final tree was built to serve either answer. Nothing was sent.

**What was believed, and why it was wrong.**
- That a documented guarantee of a well-used library ("refuses leading whitespace and signs") can be relied on
  without trying it.
- That a test which passes with the fix and fails without it is a test of the fix's checks. It tested the one
  removal we had thought of.
- That "no new translated string" was true: it was true against our own earlier push, not against master.
- That the listing by the disc's numbers was something we had added since the review.
- That issue texts which describe a defect are ready to file: the project's own template asks for the input, the
  output and the environment.

**What changed.** Tests are now judged by deliberate mistakes put into the library. Claims of "new" name their
baseline, which for !369 is the commit the maintainer reviewed. The knowledge of the stretch is in
`reviews/2027-01-01T1357Z-project-knowledge-review.md` and its addendum.

## BRIEF hand-off blocks as they stood on 2026-10-03 (moved here from BRIEF.md, newest first; superseded by docs/STATUS.md and the single block that replaced them)

*(Edited 2026-11-16 for neutral wording: sentences about how the work was organised were reworded or removed; the findings, numbers and references are unchanged.)*

> **MESH SERIES, PHASE 3 DONE (2026-10-02 04:36):** two patches on `bluetooth/master`
> `86ef0f58bdec` (`patches/mesh-tester/series/`): 1/2 tears the mesh
> instance down through `hci_remove_advertising_sync()` before the `list_empty()` check (legacy:
> instance dropped, timer cancelled; **extended: that set alone disabled and removed**) and
> `mgmt_advertising_removed()` skips the internal instance; 2/2 completes the `mesh_tx` that owns
> the instance. BlueZ tester patch adds BREDRLE50 variants, coexistence, queue/handle cases.
> **mesh-tester 10/23 → 23/23 (KVM), 5/18 → 18/18 (TCG+valgrind), cancel cases 0/50 → 50/50,
> mgmt-tester 501/501; checkpatch/W=1/sparse clean; applies to bluetooth-next and dry-applies to
> 6.1.y–7.2.y.** Reviewed here: both patches read correct. Open: legacy coexistence never airs the
> mesh packet (pre-existing), the `u16 duration` overflow is a separate note. **Next: outside review
> of the series, then the operator's word.**
>
> **MESH PATCH: NOT READY — outside review 2026-10-02 found a real hole, verified here:** the
> patch removes the host-side instance before the extended-advertising removal sequence, so on
> an ext-adv controller no `LE Remove Advertising Set` is sent and, with another advertiser
> present, the mesh set is never disabled; nothing hides the mesh instance from
> `MGMT_EV_ADVERTISING_REMOVED` (`adv->mesh` is read nowhere); every mesh test is legacy-only
> (`test_bredrle50` unused); "1000 s" is legacy-only (`u16 duration` truncates to 16.96 s on
> ext-adv — a separate defect). **Phase 3** (`docs/mesh-tester-ci/PHASE3-TASK.md`): two-patch
> series, ext-adv-aware teardown without the MGMT event, BREDRLE50 + coexistence + handle
> tests, base on the `bluetooth` fixes tree. Running in qemu only.
>
> **MESH-TESTER KERNEL PATCH READY (2026-10-01,
> `patches/mesh-tester/0001-…`, `docs/mesh-tester-ci/phase2-results.md`):** reproduced in qemu on
> bluetooth-next `671d566d3c3b` with BlueZ HEAD testers built as the bot builds them — the two
> "Mesh - Send cancel" cases fail in all five configurations, no `LE Set Advertising Enable (0x00)`
> ever sent; patched (`mesh_send_done_sync()` removes the mesh-only adv instance before the
> `list_empty()` check and completes the `mesh_tx` that owns it): mesh-tester **10/10** KVM,
> 10/10 KVM+valgrind, 5/5 TCG+valgrind; **mgmt-tester 501/501**. Preflight in `cache/full-bt-next`:
> checkpatch 0/0/0, W=1 -Werror clean, sparse 0 new; recipients from get_maintainer (the two
> maintainers, the two blamed authors, both lists; `Cc: stable` is a tag — `--suppress-cc=bodycc`).
> Host kernel and adapter untouched throughout. **Not sent**: wants an outside review first, then
> `scripts/pre-send-check.sh` on the day, then the operator's word.
>
> **RESUME HERE (2026-10-02 ~05:30).** State of every submission:
> **BlueZ ×2 applied** (09-21). **Kernel MGMT fix applied** (`86ef0f58bdec`, bluetooth-next, 09-29).
> **Stable backport request for `dc16388d45ec` SENT** 10-02 03:25 (Message-ID below), awaiting the
> stable team; nothing owed. **Mesh series: phase 3 done** (two
> patches on `bluetooth/master` `86ef0f58bdec`, ext-adv handled, 23/23, 50/50, 501/501) — then the
> **outside review of 10-02 said "do not send this revision"** with four verified findings:
> (1) scheduler race — `mesh_send_done_sync()` clears `HCI_MESH_SENDING` before the now-sleeping
> teardown, `mesh_send()` queues a start itself when the flag is clear, `mesh_next()` queues the
> head again (`mgmt.c:1099, 2532-2538, 1112-1126`); (2) patch 2/2's message says bluetooth-meshd
> matches completion events by handle — false, `mesh/mesh-io-mgmt.c:send_cmplt()` is empty;
> (3) the new tester cases can pass without their scenario (cancel-active not gated on A being
> active, coexistence setup not gated, hook ignores targeted disable of set 1, returns unchecked);
> (4) duration-note arithmetic (655 s → 65.17 s, 8192 s → 0). **Phase 4** task written
> (`docs/mesh-tester-ci/PHASE4-TASK.md`: ownership protocol keeping the flag through teardown,
> message fixes, tester preconditions, note corrections, rerun of every gate); the review is kept
> as `review-series-2026-10-02.md`. **Do not send the series until phase 4 is reviewed again.**
> Machine: E3 (`updates/btusb.ko` = upstream entry) still installed and running, trial E3 #1 open;
> the installed `/usr/local/bin` tools are the 09-18 copies (operator's install pending);
> `bt-audio-policy` recorder transient. Userspace queue unchanged: U7, U6 (SRU), U4, U9 next.
> Tooling new this week: `build-btusb-stable-matrix.sh` (cherry-pick + build per stable line,
> `EX-059`), `stable-tips-check.sh`, `mail-lint.sh`, `get-maintainers.sh`, `series-backport-check.sh`,
> `capture-window.sh`, `boot-bt-summary.sh`, `sco-ledger-boots.sh`, `bt-exhibit` provenance rows.
>
> **STABLE REQUEST SENT — 2026-10-02 03:25:42 +0200**, Message-ID
> `<20261002012542.473669-1-yaroslav.voytovych@gmail.com>`
> (<https://lore.kernel.org/r/20261002012542.473669-1-yaroslav.voytovych@gmail.com>), SMTP `250`, on the
> operator's word; To stable@, Cc the commit's author, both maintainers, linux-bluetooth; body = draft
> v4c. Port 587 timed out on this network, 465 worked (config updated).
> **Wait for the stable team's reply; nothing owed meanwhile.** BlueZ ×2 and the MGMT patch are
> applied; the backport request is the fourth submission.
>
> **STABLE REQUEST, REVISED AFTER OUTSIDE REVIEW (2026-10-02):** draft
> (`patches/diag/stable-request-dc16388d45ec.md`). Verified from the review: kernel.org lists
> **7.1.y EOL and no 7.0.y; 6.18.y, 5.15.y, 5.10.y live** → trees asked: 7.2/6.18/6.12/6.6/6.1
> (5.15/5.10 offered); the 12 deaths span four builds `-29/-30/-31/-34` (not `-28`); E1 is two
> headset models; "all 12 recorded instances", never "12 of 12 links" (no denominator exists).
> The mail is now short (commit, trees, missing-ID effect, applies, one validation paragraph,
> pointer). Public record brought level: `EX-057` (E3 boot summary, 16/16), `EX-058` (E1 three
> boots, 58/58), README status block, `docs/missing-quirks-entry.md` superseding banner.
> `backport-check.sh` defaults updated. Second review round (10-02): `EX-057`/`058` re-recorded
> by **boot id** (index selectors shift at every reboot), `EX-057`'s relevance line corrected
> (the error-level grep is not empty), the mail's 12-instance sentence narrowed to what the
> exhibits show, "all 16 hang-ups answered" instead of "every post-stream command". The
> reviewer withdrew its own suggestion of an attribution trailer. **Operator's review (10-02):** no
> hanging lines, the entry quoted as a block identical to `btusb.c`, no sentence that leaves work to
> the reader, with/without structure — and "applies" became **applied and built**:
> `scripts/build-btusb-stable-matrix.sh` compiled btusb with `-Werror`, unpatched and patched, on
> all seven live lines (7.2, 6.18, 6.12, 6.6, 6.1, 5.15, 5.10). Reviewer's last pass (10-02):
> GNU `patch` is not the stable pickup — the matrix now **fetches, resets each worktree to the tip
> and `git cherry-pick`s the commit itself**: OK on all seven, builds clean (`EX-059`); the 5.15/5.10
> aside deleted (floor 6.1 by choice); E1 stated as 58/58, 0 timeouts; `scripts/mail-lint.sh`
> (72 columns, ASCII, headers) clean. Draft **v4b**; sendable file
> `tmp/stable-backport/request-v4.eml` (local). Not sent: operator's word. ⚠️ `EX-057` shows one
> `corrupted SCO packet` during a Shure mSBC link — the message is not earbud-specific (U8).
>
> **MGMT PATCH ACCEPTED (2026-09-29 17:40, seen 10-01):** `Bluetooth: MGMT: Fix status of pending
> commands flushed on power off` is **`86ef0f58bdec` on `bluetooth-next/master`**, committed by the
> maintainer 09-29 11:20 -0400, one file +1/−1 — applied as sent; patchwork `14845586` state
> `accepted`; the only reply ever was the bot's. Verified by `git fetch bluetooth-next` + `show`.
> The branch `kernel/mgmt-flush-status` (patch, reviews, EX-044, `bt-ctrl-window`) **is kept
> separately** by the operator's decision of 2026-10-01; this line is `main`'s record of the
> patch and its acceptance. Attribution in this repository is the project author's only.
>
> **E3 + SHURE (2026-10-01 03:00–03:01):** 9 SCO links on the Shure AONIC 50 (5 mSBC, 4 CVSD), 9
> hang-ups answered, 0 timeouts — the headset that died on stock in `EX-053`. **E3 boot total: 16
> links, 16 answered, 0 timeouts, two headsets.** Machine powered down after this on the operator's
> word; next boot is E3 #2 (the drop-in stays). **Next: the stable backport request.**
>
> **E3 FIRST SESSION (2026-10-01 00:13 →):** loaded srcversion `36ADEF2A…`, rampatch `0x3e8` +
> NVM loaded, trial **E3 #1**. MOMENTUM 4: **7 SCO links, 7 hang-ups answered, 0 timeouts**, no
> `0x2005`, no `corrupted SCO packet`; [operator] every mode audible (A2DP, handsfree mSBC and
> CVSD), except U1's unselectable first line. Two codec switches under an active link both set
> the new link up (U7 does not reproduce on the MOMENTUM). New **U9**: after rfkill off/on nobody
> reconnects the headset (BlueZ policy reconnects only after link loss/suspend). Next: the
> earbuds and the Shure on E3, then the stable request.
>
> **RESUME HERE (2026-09-30) — E3 IS INSTALLED, machine powered down on the operator's word.**
> `updates/btusb.ko` is now the **exact upstream entry `dc16388d45ec`** on `7.0.0-34` (version
> `0.8`, srcversion `36ADEF2A3F27D16D77A320E`, sha256 `f13d86c4…`; record in
> `patches/diag/README.md` §E3); the trial unit's drop-in
> `/etc/systemd/system/bt-trial-auto.service.d/override.conf` labels the next boots **E3**.
> **After the boot:** `scripts/module-updates.sh --module btusb status` (loaded srcversion must
> be `36ADEF2A…`), `journalctl -k -b 0 --grep 'QCA|rampatch|NVM'` (no `E1:` lines this time),
> `scripts/supported-commands-survey.sh` (202 with Enhanced), then the hard test with **both**
> headsets and `scripts/sco-ledger.sh 0`; pass = 0 timeouts, 0 `0x2005`. Then the stable
> backport request. Also open: the earbuds' **U7** (PipeWire skips the SCO setup when a codec
> switch tears an active link down — HCI capture, `docs/issues.md`) and **U8** (mSBC silent on
> the earbuds, `corrupted SCO packet`); the mesh-tester kernel finding (phase 2 awaiting
> approval); four outside "research reports" received
> 09-29/30, all generic rewrites with invented detail, set aside. The E1 trial directory was
> copied to `trial-15.e1-boot2-unclosed-20260930` because the installed (09-18) trial tool
> reuses the number. Recorder `bt-audio-policy` is transient: restart it after the boot.
>
> **RESUME HERE (2026-09-29).** **E1 stands at 37 SCO links, 37 hang-ups answered, 0 timeouts**
> over two boots (`scripts/sco-ledger.sh -1` and `0`): 34 on the first boot (09-26 17:11 →
> 09-27 17:20, streams to 5,122 s), 3 on the current one — **all MOMENTUM 4**; the Shure
> connected once (AVRCP, 09-26 17:33) and never reached SCO under E1, so E1 has one headset.
> Stock control stays 12/12 deaths, three headsets. **E1 is not the upstream entry** (no
> `BTUSB_WIDEBAND_SPEECH`, no reset callback): the stable request needs one boot of the exact
> `dc16388d45ec` entry (**E3**) first. Roadmap:
> `docs/contributions-roadmap.md`. **Kernel patch `14845586`: state `new`, no human reply**;
> its `TestRunner_mesh-tester` fail is the bot's: `scripts/patchwork-checks.sh --rate` shows
> **every kernel patch since 2026-06-01 fails it** (66 of 66 in three 250-patch windows, 122/122
> cached 07-22 → 09-21) and 18 of 20 passed before 05-15; nothing is waiting on us. **Second
> external-review task** (the outside record for every open item, with the two 09-27 research
> notes): `reviews/EXTERNAL-SOURCES-TASK.md`.
> **Trial tool fixed (09-29):** the first E1 boot opened as *stock* trial 15 (unit env not
> overridden) and lost its row (closer killed at 90 s reading a day of debug journal; the next
> boot reused 15 and overwrote its directory) — `bt-trial` now labels by `btusb` version, takes
> its verdict from `-p err` (0.0 s), bounds the rest, and sets unclosed directories aside.
> ⚠️ **The installed `/usr/local/bin/bt-trial` and unit are the 09-18 copies** — the fixes reach
> the machine only after an install by the operator. `bt-audio-policy` recorder restarted
> (transient) with its metadata fix. Not done: the BlueZ btmon upstream check (not finished;
> it is item 2 of the review task).
>
> **RESUME HERE (2026-09-26 ~23:40).** **E1 is running** (`/sys/module/btusb/version` =
> `0.8-e1`) and, on its first boot, **29 hang-ups answered, 0 timeouts** where the stock
> driver died 12/12 (`EX-055`, `EX-056`). The operator is testing more headsets (Shure next).
> **Recording, all automatic:** kernel debug (`bt-dyndbg`), both HCI captures, `bluetoothd -d`,
> the auto trial, and **`scripts/bt-audio-policy.py`** as a **transient** unit
> (`systemctl status bt-audio-policy`, gone at reboot — restart with the `systemd-run` line in
> `docs/tooling-index.md`). Operator marks moments with `bt-mark "…"`. **In progress:**
> (1) a per-call SCO ledger for the E1 count per headset; (2) a **contribution
> roadmap** — one row per issue (BT-1 backport of `dc16388d45ec` with E1 evidence; U1–U6 in
> `docs/issues.md`; btmon; the third `bluetoothd` free) with its upstream project and whether
> it is already fixed there. Installed: PipeWire 1.0.5, **WirePlumber 0.4.17**, GNOME Settings
> 46.7, BlueZ 5.72. A `git fetch stable` into `cache/linux` was running for the backport check.
> **Rules re-stated 09-26:** operator impressions are leads, never evidence — every U-item
> statement is tagged [log]/[operator]/[inference]; a history rewrite of past commits is
> **not** to be resumed.
>
> **E1 BOOTED 2026-09-26 17:11 (`EX-055`).** The stock controller was on bare ROM firmware
> (rom `0x302`, build `0x111`, status `0x20`); E1 loaded rampatch build `0x3e8` + NVM, and the
> controller now advertises **202 commands incl. Enhanced Setup/Accept** (stock: 197 without).
> First 4 h 29 min: 0 timeouts, 0 LE `unexpected event` (A2DP only). **Then the fatal path,
> 21:52–21:55 (`EX-056`): 7 wideband links on alt 1 (15,273 `len 27 mtu 9` buffers) + 4 CVSD
> links, all set up by legacy `0x0428`, every one ended by a `0x0406` Disconnect answered
> `0x00` — 0 timeouts.** On stock (ROM firmware) that Disconnect died 12/12. **Missing QCA
> firmware setup is now the leading cause of BT-1**; n = 7 on one boot, one headset — more
> sessions and headsets to make it a denominator, then the stable backport of `dc16388d45ec`.
>
> **RESUME HERE (2026-09-26 ~14:50) — EXPERIMENT E1 IS INSTALLED.** A diagnostic `btusb.ko`
> (`0.8-e1`, srcversion `0FF3E900DE4D28718D8573F`, sha256 `f635c447…`) is in
> `/lib/modules/7.0.0-34-generic/updates/`: `13d3:3503` gets **QCA ROME setup, no automatic
> reset**; wideband, legacy `0x0428` and alt 1 unchanged (patch and facts: kept
> separately). It loads from the first cold boot after 14:50. **After that boot:**
> `cat /sys/module/btusb/version` must read `0.8-e1`; `journalctl -k -b 0 --grep 'E1:|QCA|rampatch|NVM'`
> for the firmware state; `scripts/supported-commands-survey.sh` for 197 vs 200 commands; then
> the operator's usual hard test. Survival under wideband calls → the fix is the upstream
> entry `dc16388d45ec` (stable backport); the same first-command death → E2 (minus the
> Enhanced-setup quirk). **Undo:** `scripts/module-updates.sh --module btusb remove`, reboot.
> Before it: the `EX-053` window stayed untreated **12 h 34 min**, USB silent (`EX-054`), and
> the controller advertised Enhanced Setup only 08-14…08-19 (6 of 159 replies,
> `scripts/supported-commands-survey.sh`).
>
> **Earlier (2026-09-25 ~23:30).** **Two more alt-1 deaths on 09-25** — `EX-051` (15:29,
> `-31`, the dying command is `0x0c1a` Write Scan Enable, not Disconnect) and `EX-052` (18:32,
> the first on **`7.0.0-34`**); both ended by a reboot, `EX-052` about 13 min after the fault.
> In `EX-052`'s window **`tcpdump` issued two usbfs `GET_DESCRIPTOR` transfers** to the
> wedged device (both `-110`): this project's own capture touched it — find which unit runs
> that `tcpdump` before the next window. The held kernel patch (`kernel/mgmt-flush-status`)
> **was sent on 2026-09-24 at 19:11** after four external reviews; the list's
> CI bot passed 13 of 14 (its `mesh-tester` failure is the bot's standing one); the full
> record is kept separately. **Separate remote:**
> `devtools/held status|sync|edit|commit` handles it; `origin` never gets `kernel/*`. **Machine:** stock `bluetooth.ko` on
> `7.0.0-34`. **New headset (09-25): Shure AONIC 50.** ⚠️ **RETRACTED (09-26):** "its HFP
> never completes, so it cannot reach the alt-1 path" — true of one connection at 23:14
> (`RFCOMM receive command before SLC completed: AT+%QAC=0`), false as a rule: under the
> operator's testing its HFP came up and it died at 02:09 (`EX-053`) — **the third headset
> model with the same signature**. It is a live trigger, not a safe headset.

## BRIEF hand-off block as it stood on 2026-10-05 (moved; replaced by a fresh block)

> **HAND-OFF (2026-10-03).** *Current state of every issue and submission: `docs/STATUS.md`.*
> **Submissions:** BlueZ ×2 **applied** 09-21; kernel MGMT fix **applied** 09-29 (`86ef0f58bdec`);
> stable backport request for `dc16388d45ec` **sent** 10-02 03:25 +0200 (Message-ID
> `<20261002012542.473669-1-yaroslav.voytovych@gmail.com>`, SMTP `250`); **QUEUED by the stable
> team for 7.2, 6.18, 6.12, 6.6, 6.1, 5.15 and 5.10** (reply relayed by the operator 10-03,
> confirmed in the public stable queue the same day, `EX-061`,
> `scripts/stable-queue-check.sh`). Asked for five lines; queued for all seven. Nothing owed;
> next: each line's release, then the Ubuntu kernel that carries it.
> **Mesh series: phase 4 done 10-02** — the 10-02 review's race
> is reproduced and fixed by a new prerequisite patch 1/3 (`HCI_MESH_SENDING` stays set through
> the tear-down; `mesh_next()` decides the next owner under `hdev->lock`); v2 = three kernel
> patches + the BlueZ tester, 25/25 KVM ×3, bluetooth-next + v2 25/25, TCG+valgrind 20/20 (seven
> pre-existing tester errors), cancel/hold ×5 60/60, mgmt-tester 501/501, checkpatch/W=1/sparse
> clean per commit, stable text-apply after `71af682ba469`. Committed as
> `patches/mesh-tester/series-v2/`, `docs/mesh-tester-ci/phase4-results.md`; the review request
> is `docs/mesh-tester-ci/REVIEW-TASK-SERIES-V2.md`. **Phase 5 done 10-04** (`1806e72`,
> `docs/mesh-tester-ci/phase5-results.md`,
> `patches/mesh-tester/series-v3/`): all five v2 findings answered; v3 = 5 kernel patches (4/5 a
> new fix: power-off during a transmission left `HCI_MESH_SENDING` set for good; 5/5 a comment
> on the Count deadline, droppable, alternative in `series-v3/alternative/`) + 4 BlueZ patches;
> mesh-tester 55/55 (unpatched 18/55); raw logs in `cache/mesh-tester-ci-phase5/logs` with
> checksums committed. **Superseded 10-05 by the outside research review**
> (`docs/mesh-tester-ci/research-review-2026-10-05.md`, every cited thread fetched and verified):
> the transmit path has no single ownership model; other 2026 work (Feb race patch, Aug lifetime
> series — both unmerged, Sep cleanup by another author — unmerged) covers other parts of it. v3 is
> split: (1) test the other author's EXACT cleanup patch and offer a Tested-by (phase 5 used a local
> equivalent — not enough for a Tested-by); (2) BlueZ `shared/mgmt` leak fix alone; (3) power-off
> fix (old 4/5) alone; (4) Count as a question to the list, old 5/5 dropped; (5) the core three after
> the lifetime work settles, 2/5 with an exact internal-instance predicate; (6) duration overflow.
> Keep `Cc: stable` on fixes, drop the five-tree "applies" claim. A separate state-machine document
> (`tmp/mesh-tester-ci/STATE-MACHINE.md`, in progress) maps every patch onto the transition it
> repairs. Steps 1–2 in progress in qemu; **nothing goes out without the operator's word.**
> History of that phase follows. **Second outside review returned 10-03:
> "do not send this revision yet"** (kept as `review-series-v2-2026-10-03.md`), five findings
> verified here against the source: (1) `mesh_send()`'s error cleanup is inverted (`if (sending)
> mgmt_mesh_remove`), so a start whose `hci_cmd_sync_queue()` fails leaves its `mesh_tx` pending
> with the flag clear, and v2's `mesh_next()` later **starts the rejected request** — a public
> patch by another author (2026-09-19, "fix mesh_tx leak on hci_cmd_sync_queue() failure") already
> proposes the one-line cleanup; reference it, never re-author it; (2) the done deadline is
> `cnt × 25 ms` while the instance interval is the adapter's (1280 ms default), so an effective
> tear-down may air one event where `Count` asked for three — receiver-based emulator test needed
> before any "Count restored" claim; (3) the active-cancel tester case can still pass on natural
> completion; (4) ⚠️ my power-off argument was wrong: `__hci_cmd_sync_sk()` has no HCI_UP guard, a
> queued start on a down device is not promptly `-ENETDOWN`; (5) the duration note misses
> remainder 8 (timeout ≡ 6357 mod 8192 also encodes 0). Phase 5 task: `PHASE5-TASK.md`. Also
> corrected: the BlueZ patch carries no `Signed-off-by` (BlueZ forbids it); phase4-results said
> otherwise. **Not sent.**
> **Machine:** E3 (`updates/btusb.ko` = the exact upstream entry) installed, trial E3 #1 open;
> the installed `/usr/local/bin` tools are the 09-18 copies — the operator installs (and the
> 10-03 `bt-trial` fix matters: with the 09-28 closer every clean trial would close `unknown`).
> `bt-audio-policy` recorder transient. **Userspace (10-03, `docs/userspace-upstream-check-2026-10-03.md`):**
> **U7 is a race** — the new SCO connect is issued ~25 ms after the AG's `OK`, and on the earbuds
> the old link's Disconnection Complete arrives 177–205 ms after the Disconnect, after the connect;
> on the MOMENTUM 39–46 ms, before it (`EX-060`, four switches). No PipeWire commit through master
> addresses it; reportable to PipeWire with the exhibit. **U6** fixed upstream in GNOME Settings 47.0
> (six commits named), absent from Ubuntu 24.04 → SRU after one recorder reading. Queue: U7 report,
> U6 SRU, U4, U9.
> **CI was red 09-26 → 10-02**, unseen because the suite refuses while a trial is open; four
> invariants fixed 10-03 on `fix/ci-invariants-2026-10-03`, green, merged — one real defect among
> them (§9.4). **Docs:** an outside presentation review (10-02) was verified claim by claim; its
> first edit (README, `docs/STATUS.md`, this file, `docs/issues.md`) landed 10-03, the mechanical
> second edit (links, historical labels, counts) on `docs/second-edit-2026-10-03`.
> **Rules re-stated:** nothing sent anywhere without the operator's word; separately kept branches
> push only to the separate remote; attribution in this repository is the project author's only; only the operator touches
> the laptop's Bluetooth or kernel; operator impressions are leads, tagged, never evidence.

## BRIEF hand-off block as it stood on 2026-10-08 (moved; replaced by a fresh block)

> **HAND-OFF (2026-10-05).** Current state of every issue and
> submission: `docs/STATUS.md`. The previous block is at the end of `HISTORY.md`, verbatim.
>
> **Upstream, done:** BlueZ ×2 applied 09-21 (`a734b06059cb`, `0bed9886cff3`); kernel MGMT fix
> applied to bluetooth-next 09-29 (`86ef0f58bdec`, waiting for mainline); stable backport of
> `dc16388d45ec` **queued for 7.2, 6.18, 6.12, 6.6, 6.1, 5.15, 5.10** (requested 10-02 for five,
> all seven queued 10-03, stable-queue commit `007ed56547de`, `EX-061`,
> `scripts/stable-queue-check.sh`; links in STATUS). Nothing owed on any of them.
>
> **SENT 2026-10-06 22:18 +0200 — Tested-by reply on Hui Peng's posted cleanup** ("Bluetooth:
> MGMT: fix mesh_tx leak on hci_cmd_sync_queue() failure", patchwork 14831271), reply-all, threaded,
> SMTP `250` for all six recipients, Message-ID
> `<20261006201800.3597400-1-yaroslav.voytovych@gmail.com>`. Final text = `b926833`
> (`patches/mesh-tester/hui-peng-tested-by-reply.txt`), after
> three outside reviewers' rounds; it links the public retest kit pinned at `ccfc358`
> (`retest/mesh-tx-leak/`). Before sending: bluetooth-next had moved to `c85976511aa9`, the fix
> not in it, `mesh_send()` untouched; Pauli Virtanen's `87a49b610708` ("hci_sync: fix mesh adv
> timeout units", 10-05) says it fixes mesh-tester's "Send cancel" failures — the reply's two
> timeouts are true for the tested base; check what it means for our mesh plan (items 3–6 below)
> before any further mesh work. App password used on that one command only; operator to revoke
> it; confirm with `scripts/smtp-login-check.sh`. Watch the thread for replies.
>
> **SENT 2026-10-08 05:41:01 to 05:41:02 +0200 — BlueZ series** `[PATCH BlueZ 1/2]
> shared/mgmt: Fix notify leak in mgmt_unregister()` and `[PATCH BlueZ 2/2] unit/test-mgmt: Test
> unregistering from callbacks`, To linux-bluetooth only, threaded, SMTP `250` both, Message-IDs
> `<20261008034102.707451-1-yaroslav.voytovych@gmail.com>` and
> `<20261008034102.707451-2-yaroslav.voytovych@gmail.com>`. Base BlueZ master `d84171e6c`
> (`scripts/pre-send-check.sh` OK just before); commits `9fbc84f5d`/`0722ddc78`; final files =
> `a71ea4b`
> (`patches/mesh-tester/bluez-shared-mgmt-notify-leak-on-d84171e6c-2026-10-08/`), after four
> outside reviews (`docs/mesh-tester-ci/review-response-*.md`). App password used on that one
> command only; operator to revoke it and confirm with `scripts/smtp-login-check.sh`. Next: the
> CI bot's results on patchwork; check `git log origin/master --grep=<subject>` after ~2 days;
> never send a lint-only respin. **Not sent, operator's decision:** the a2dp duplicate-guard
> cleanup (`patches/bluez/cleanup/`, SEND.txt item 3).
>
> **Mesh work — the plan after the outside research review (10-05):** v3 (5+4 patches) is NOT sent
> as a series. Order: (1) the Tested-by above; (2) the BlueZ leak fix above; (3) the power-off fix
> — **a competing patch by Jiale Yao (patchwork 14864878, 10-03) exists; the qemu comparison is
> DONE** (`docs/mesh-tester-ci/power-off-compare-2026-10-05.md`): both fail with a backlog
> of three; his recovers outside the command worker with no locks held; ours needs v3 1/5. Proposal
> (operator's call): a review reply on his thread, no Tested-by; (4) Count as a separate question to the list (old 5/5 dropped);
> (5) the core ownership patches, only after four prerequisites: the cleanup, mesh locking of the
> advertising list, a deliberate unregister drain policy, no scheduler hand-over in command-clear
> callbacks; (6) the duration overflow. Device removal is a separate question from Count.
> Keep `Cc: stable` on fixes; never claim stable applicability from text-apply.
> **Separate documents**: `RESEARCH-AND-REVIEW-TASK-2026-10-05.md` (the
> open-ended task), `research-review-2026-10-05.md` (the review, every cited thread verified, and
> the reviewer's follow-ups), `STATE-MACHINE.md` (two coupled machines — request lifetime and
> controller/slot ownership — fourteen invariants, matrix of all revisions and proposals),
> `gates-2026-10-05.md` (two research gates **confirmed** in qemu; kernel findings stay unpublished
> until a patch exists), `validation-2026-10-05.md`. ⚠️ **Phase 5's KCSAN runs were single-CPU**
> and could not see most races — corrected in STATUS; use the 4-CPU wrapper (`qemu-smp.sh`).
>
> **Desktop capture RUNNING** since 10-05 02:37 (`tools/bt-ui-capture`, merged on `main`;
> `docs/ui-capture.md`, research `docs/ui-capture-research.md`): PipeWire daemon log level 3,
> kernel SCO-socket debug, GNOME Settings UI-event recorder (accessibility bus), system and session
> bus monitors; GNOME Settings logs its decisions once **closed and reopened**; WirePlumber and
> pipewire-pulse debug **staged for the next login**. Undo: `bt-ui-capture stop`, `unstage`.
> Operator decisions open: a GNOME Settings debug build (dev packages; build elsewhere), a btusb
> debug build for U8 (only after trial E3 #1 closes), installing shellcheck.
> **Userspace findings:** U7 is a race between PipeWire's new SCO connect and the old link's
> teardown (`EX-060`); U6 fixed in GNOME 47, not in noble (SRU after one reading); U1 fixed in
> PipeWire 1.2 (`805e5cf9c`); U4 GNOME Settings 46 logic, two related open reports; U9 BlueZ
> policy, declined upstream before (STATUS has all rows).
>
> **Machine:** E3 installed, trial E3 #1 open (the suite therefore refuses locally — watch CI
> after every push: `devtools/ci`); installed `/usr/local/bin` tools are the 09-18 copies (the
> operator installs).
> **Rules:** nothing sent without the operator's word; separately kept branches push only to the separate remote;
> attribution is the project author's only;
> other authors' patches are tested exactly as posted and never re-authored; a kernel finding stays
> unpublished until its patch exists; operator impressions are leads; only the operator touches the
> laptop's Bluetooth or kernel; clock ranges are written "HH:MM:SS to HH:MM:SS"
> (`scripts/fix-time-ranges.py`) because the publishing scan reads the hyphenated form as an
> address.

## BRIEF hand-off block as it stood on 2026-10-18 (moved verbatim; replaced by a fresh block)

> **HAND-OFF (2026-10-08, after the BlueZ series was sent; 2026-10-11 and 2026-10-09 items first).** Current
> state of every issue and submission: `docs/STATUS.md`. The previous block is at the end of
> `HISTORY.md`, verbatim.
>
> **New, 2026-10-11:**
> - **The capture archive.** The raw HCI captures were being lost to rotation while still in use: `bt-trace` held its limit of 400 files and deleted the oldest at every rotation. Now every closed capture is compressed and verified into `archive/bt-trace/` (`scripts/bt-trace-archive.py`; 33 MB of A2DP compresses to 0.6 MB, ordinary traffic about 10×).
> - **Device addresses.** Real addresses may be kept separately. Public files get consistent pseudonyms, from a separately kept table and tool. A raw capture also carries link keys (`scripts/hci-key-records.py`).
> - **`U10`.** The Tronsmart T8 is silent on SBC-XQ. Read from the captures: accepted and streaming, real signal only in the Settings test sounds. **Next:** the operator's per-mode test sound with `bt-mark`.
>
> **New, 2026-10-09 — device discovery stuck since 2026-10-04 10:26:11 (`EX-062`).** The
> missing Settings spinner was not a dead controller: the controller kept serving links and
> calls, but every scan request since that moment is refused Busy by the kernel itself. Cause,
> from the trace and the source: with `HCI_QUIRK_SIMULTANEOUS_DISCOVERY` (set by
> `BTUSB_QCA_ROME`, i.e. by E3 / `dc16388d45ec` for this device) the two paths that end a
> discovery cycle each leave the stop to the other when the Inquiry Complete event lands
> between the LE timer's scan-off command and its Command Complete — **twice** in this boot's
> traces: 10-01 03:51:27 (stuck 8 h 18 min, until a suspend cleared it, unnoticed) and 10-04
> 10:26:11 (stuck since). A call was up only in the second, so it is not required. Core-code
> race, any adapter with that quirk; not the alt-1 bug. **Already fixed upstream** by Jiajia
> Liu (`96d006ae6445`, v7.2-rc1; in 7.1.5+, 6.18.40+ and Ubuntu `7.0.0-38`), **but not in
> 6.12, 6.6 or 6.1** — the lines our `dc16388d45ec` backport reaches. **Backports to those
> three built and tested 2026-10-10** (`patches/kernel/bt9-stable/`: a new `mgmt-tester` case
> forces the race; fails on each line, passes with each backport). **Stable request sent
> 2026-10-10 04:25 +0200** (three mails, Message-IDs `<20261010022523.2789588-{1,2,3}-…>`;
> watch for Queued/FAILED). **BlueZ leak fix and test series sent 05:18 +0200** to
> linux-bluetooth (`<20261010031846.2842837-1-…>`, `<20261010031852.2842893-1..4-…>`).
> **Outcome:** the three stable backports were queued 2026-10-11 (6.12's released in 6.12.113 on
> 2026-10-15; 6.6 and 6.1 still queued) and the BlueZ series was applied 2026-10-12 (STATUS
> submission rows).
> Reply on BlueZ #1554 posted 2026-10-09. The laptop's discovery stayed stuck until the operator's
> adapter power cycle on 2026-10-10 (powered again 15:02:44; ⚠️ corrected 2026-10-14 — this line
> used to say "until the reboot into `7.0.0-38`", see §5); traces preserved in `/root/bt-trace-keep/` with
> `SHA256SUMS`, and compressed into `archive/bt-trace/`.
> Separately kept branches are being ported to `main` (§7 rule change, 2026-10-09).
>
> **Upstream, done:** BlueZ `shared/mgmt` series **applied 10-08**, the day it was sent, as
> `ae23df052290` + `6f5eeb402d3b`, identical to what was sent (`git range-diff`: `=`). Luiz then
> converted `unit/test-mgmt` to the tester framework (`866b0b8b1`), our six cases intact.
> BlueZ ×2 applied 09-21 (`a734b06059cb`, `0bed9886cff3`); kernel MGMT fix
> applied to bluetooth-next 09-29 (`86ef0f58bdec`; since then in mainline v7.3-rc7 and released in
> 7.2.11, 6.18.57 and 6.12.113); stable backport of `dc16388d45ec` **queued for 7.2, 6.18, 6.12,
> 6.6, 6.1, 5.15, 5.10** (`EX-061`; since then released in 7.2.10, 6.18.56 and 6.12.113). Nothing owed.
> ⚠️ The redundant a2dp v2 was **also applied**, 10-07, as `d84171e6c` on top of v1: master checks
> `setup->stream` twice (dead code). Cleanup prepared, **not sent — operator's decision**
> (`patches/bluez/cleanup/`, SEND.txt item 3).
>
> **Submitted, waiting:**
> 1. **Tested-by** on Hui Peng's "Bluetooth: MGMT: fix mesh_tx leak on hci_cmd_sync_queue()
>    failure" (patchwork 14831271), 10-06 22:18 +0200, Message-ID
>    `<20261006201800.3597400-1-yaroslav.voytovych@gmail.com>`; kit `retest/mesh-tx-leak/`.
> 2. ~~Submitted~~ **APPLIED 10-08** (above). **BlueZ `shared/mgmt` series**, 10-08 05:41:01 to 05:41:02 +0200, patchwork 14873331 (1/2)
>    and 14873330 (2/2), Message-IDs `<20261008034102.707451-1-…>` / `-2-…`; files as mailed in
>    `patches/bluez/shared-mgmt/`; base `d84171e6c`, commits `9fbc84f5d`/`0722ddc78` in
>    `cache/bluez-standalone-mgmt-leak` (older states on `keep/shared-mgmt-notify-leak-*`).
>    Review record: `docs/mesh-tester-ci/review-response-*.md` (ported 2026-10-09).
>    **CI bot, 10-08 12:41 +0200: all 12 checks PASS, ScanBuild included** (series 1181228, PR
>    bluez/bluez#2634). That PR's Codacy Security Scan FAILURE is not ours: the tool crashes
>    (`MalformedInputException`, SARIF formatter), and has failed on every run since 10-07 18:53 UTC,
>    master included. Details in `patches/bluez/shared-mgmt/README.md`.
>    **Next:** nothing owed; the next BlueZ tag. Lesson kept: **never a lint-only respin**
>    (the a2dp v2 shows what happens).
>
> **App passwords:** the 10-06 and 10-08 ones were used on one `git send-email` each; the 10-08
> one was searched for afterwards and found in no settings file, history or git config.
> **All revoked, verified 2026-10-08:** every app password used since 09-19 (seven, the 10-06
> and 10-08 ones included) gets `535 5.7.8 Username and Password not accepted` from
> smtp.gmail.com:587 (STARTTLS, AUTH LOGIN; nothing sent). On 465 the same check only got
> INCONCLUSIVE (Gmail closed the connection during AUTH), so **check on 587**. After the next
> send, the operator revokes the password and confirms with
> `BT_SMTP_PASS='…' scripts/smtp-login-check.sh 587 tls`, typed by the operator only.
> **2026-10-18:** the A1/A2 password, deleted by the operator after the send, gets `535 5.7.8`
> on 465 (AUTH LOGIN 334, 334, then 535: a verdict). 587 could not be reached from this machine
> that day (connection timed out), so 465 is the fallback when 587 does not connect.
>
> **Mesh work, remaining order** (v3 is never sent as one series): (3) the power-off fix —
> another author's patch for the same bug (patchwork 14864878) was compared in qemu, results
> kept separately until the reply is decided (`power-off-compare-2026-10-05.md`);
> proposal, operator's call: a review reply on his
> thread, no Tested-by; first weigh Pauli Virtanen's `87a49b610708` ("Send cancel" fix, 10-05);
> (4) Count as a question to the list; (5) the core ownership patches after four prerequisites
> (the cleanup, mesh locking of the advertising list, an unregister drain policy, no scheduler
> hand-over in command-clear callbacks); (6) the duration overflow. The documents —
> research review, `STATE-MACHINE.md`, `gates-2026-10-05.md`, every phase — are in
> `docs/mesh-tester-ci/` (ported 2026-10-09; its README gives the reading order). KCSAN only
> on the 4-CPU wrapper.
> Also open: a review reply on Jiale Yao's patchwork 14864878 (needs the operator's word);
> the `MGMT_INDEX_NONE` asymmetry in `mgmt_unregister_index()` (noted, out of the series).
>
> **Pre-send gate for BlueZ** (what the 10-08 series passed): `scripts/pre-send-check.sh`
> (series, in order, today's master) · checkpatch + gitlint with BlueZ's configs · `make check`
> · unit cases with and without the fix · **clang static analyzer on the touched files, base
> vs patched** (the bot's ScanBuild posts any new report; `tmp/mesh-tester-ci/clang-analyze.sh`
> for now) · `git send-email --dry-run`.
>
> **Desktop capture RUNNING** since 10-05 02:37 (`tools/bt-ui-capture`, `docs/ui-capture.md`);
> undo with `bt-ui-capture stop` and `unstage`. Userspace rows U1–U10 in STATUS. Operator
> decisions open: GNOME Settings debug build, btusb debug build for U8 (after trial E3 #1),
> shellcheck, the U7 PipeWire report, the U6 SRU.
>
> **Machine:** E3 installed, for `-34` and, since the 10-11 reboot, running on `-38`; trial E3 #1
> open (the suite refuses locally — `devtools/ci` after every push); installed `/usr/local/bin`
> tools are the 09-18 copies (the operator installs).
> **Rules:** nothing sent without the operator's word; separately kept branches push only to the separate remote;
> attribution is the project author's only; other authors' patches are tested exactly as posted;
> a kernel finding is recorded on `main` as it is found; maintainer mail carries only what the
> maintainer needs; only the operator touches the laptop's Bluetooth or kernel; clock ranges are
> written "HH:MM:SS to HH:MM:SS" (`scripts/fix-time-ranges.py`).

## BRIEF hand-off block as it stood on 2026-10-28 (moved verbatim; replaced by a fresh block)

*(Edited 2026-11-16 for neutral wording: sentences about how the work was organised were reworded or removed; the findings, numbers and references are unchanged.)*

> **HAND-OFF (2026-10-18, after A1 and A2 were sent and the trial closer's decode was found
> never to have worked).** Current state of every issue and submission: `docs/STATUS.md`. The
> open decisions: "Operator decisions open" above. The previous block (2026-10-08, with its
> 10-09 and 10-11 items) is at the end of `HISTORY.md`, verbatim.
>
> **New, 2026-10-23 ~11:50 local — booted with the CO-02 module; the operator tests by use:**
> - Boot `257d1599` at 11:04:43 (cold, after a clean shutdown): `bluetooth.ko`
>   `0D084A056A9EEFB98E8F331` and E3 btusb `D1DEA96A…` loaded; `QCA: patch rome 0x302 build
>   0x3e8`; no warning, timeout or symbol error. The boot unit opened trial **E3 #3** labelled E3:
>   it carries the CO-02 module (`evidence/trials/E3/trial-03/NOTE-not-plain-E3.txt`); its row is
>   kept apart from E3's counts. Evidence window for the hardware run: from 11:04:43.
> - **Journal retention fixed (the operator's word):** `SystemMaxFiles=1000` (default 100 held
>   only ~3 days; E3 #2's counts miss its first ~14 h, `trial-02/NOTE-journal-window.txt`).
> - **Journal backup installed (the operator's word):** `tools/bt-journal-files` copies every
>   closed journal file, verified, every 3 h, after boot and at shutdown (units in `systemd/`).
>   First run: 98 files, 1 GB. `bt-backup-journal`'s "a live boot cannot rotate" was false.
> - **Kernel-journal reads ~100× faster:** `bt_journal -k …` reads the files one by one in
>   parallel (`tools/lib/journal.sh`); equal to plain journalctl in 10 of 10 cases
>   (`devtools/test-journal-fast.sh`). Still to convert: `tools/bt-trial`'s direct
>   `journalctl` reads (needs the suite, which refuses while a trial is open), then the
>   operator's install of the tools; the fast "close now, analyse later" mode.
>
> **New, 2026-10-23 09:40 local — CO-02 module INSTALLED; the operator's cold boot is next:**
> - On the operator's word: E3 #2 closed by hand first (`scripts/trial-close-now.sh`, 887 s +
>   664 s SCO decode; row: 300842 s, 55 SCO setups, 0 timeouts, `not_observed`); no trial is
>   open now. Then `module-updates.sh install tmp/co02-hw/module/full/bluetooth.ko`: `updates/
>   bluetooth.ko` srcversion `0D084A056A9EEFB98E8F331` (sha256 `702186d9…`) for the next boot;
>   E3's `updates/btusb.ko` (`D1DEA96A…`) unchanged. Nothing was loaded or unloaded live.
> - **After the boot:** `module-updates.sh status` must show `loaded srcversion:
>   0D084A056A9EEFB98E8F331`; the boot log `QCA: patch rome 0x302 build 0x3e8`. Then the runs of
>   `experiments/hardware-run-plan.md` (operator), the evidence reads, the exhibit, the cover
>   sentence. A new trial is not opened automatically for a hand close; decide with the operator.
> - **Rollback:** `module-updates.sh remove` + a cold boot (stock `973EDEC17806658263CB837`).
> - **Follow-up (the operator's point):** the hand close re-reads the whole boot's kernel journal
>   per count (3.7 GB journal, minutes each). Only `/run/bt-trial/current` is lost at a reboot (the
>   journal is persistent): a fast close (save the record, write the row "analysis pending",
>   count later from `-b -1`) is to be added.
>
> **New, 2026-10-23 (afternoon, an upstream check):**
> - **6.6.160 released 2026-10-21** with all three of ours: the MGMT fix (`44ce36c5789a`), the
>   QCA9377 entry (`a35160b2c75b`), the BT-9 backport (`80861f424fe5`). 6.1.191, 5.15.224 and
>   5.10.273 have no review mail yet (CO-28 waits). Ubuntu `-39` still only in proposed.
> - **bluetooth-next renamed `btusb.c` to `btusb_main.c`** (new `btusb_qcom.c` for QCC2072). The
>   new `BT_HCIBTUSB_QCOM` (default n since net-next `1a2c35c49cc7`, 2026-10-22) gates only
>   `BTUSB_QUALCOMM` devices; `13d3:3503` stays `BTUSB_QCA_ROME` in `btusb_main.c`, unaffected.
>   `scripts/build-btusb-module.sh` and `build-btusb-stable-matrix.sh` name `btusb.c`: fine for
>   every released kernel, to be adapted when a kernel with the rename is used.
> - **CO-02's base is still bluetooth-next's tip** (`27731ba091954`); no new commit on `sco.c`,
>   `hci_conn.c` or `hci_core.h`; 14908123 and 14903178 still `new`. The net-next pull for the
>   7.4 merge window is imminent.
>
> **New, 2026-10-23 (about 03:30 local):**
> - **CO-02 is ready for the laptop.** Ubuntu 7.0.0-38 lacks `abd93c85c8667` + `816fb1590a4c`;
>   the series alone leaks there (Connect Twice 6/6). With them the series fixes both bugs and the
>   suites are unchanged (`experiments/results-2026-10-23-hw-prep.md`). Install
>   `tmp/co02-hw/module/full/` (srcversion `0D084A056A9EEFB98E8F331`), **never** `module/series`.
>   Plan: `experiments/hardware-run-plan.md`; the operator decides E3 #2 first. The cover letter
>   now has a paragraph for such trees (the operator's decision).
> - **Install checks fixed:** `module-updates.sh check|install` read every dependant from
>   `modules.dep` (E3's `updates/btusb.ko` was missed), the module's own `Module.symvers` only;
>   `check-modversions.sh` no longer passes unreadable modules; `install` refuses with a trial open.
> - **New issues:** `U15` (the MOMENTUM 4's "mute on": it reports `AT+VGM=00` at connect and is sent
>   `+VGM: 0` at every hands-free start; EX-065, EX-066; operator decides the quirk override);
>   `BT-10` (l2cap-tester ECRED "Accept 2 Close 1" hangs on every released kernel, fixed in
>   bluetooth-next; bisect next); `BT-11` (ISO use-after-free on Ubuntu's code; no ISO on the laptop).
> - **PipeWire and WirePlumber** forbid tool-written MR, commit and issue text: the operator writes
>   and submits; we gather evidence (their contributor-rules file).
> - **Helpers:** `scripts/user-journal.sh` (the desktop user's journal without a prompt per search),
>   `scripts/hfp-gain-by-device.py`.
>
> **New, 2026-10-22 (about 05:10 local, the state at hand-off; work paused):**
> - **CO-10 is done:** the Tested-by on 6.6.160-rc2 went out 2026-10-21 03:05:42 UTC (server
>   250, 20 recipients), the app password is revoked (535). Watch the 6.6.160 release.
> - **CO-02 v5 is the package to send (2026-10-22 ~21:40 UTC; this item supersedes the CO-02
>   items below it, whose trail is in the dossier's `log.md`).** `contributions/CO-02-…/patch/v5/
>   send/`: kernel cover + 3 patches, and the BlueZ test as a separate mail. Branch
>   `co02-send/v5` in `cache/co02-v1`, code tree `cb4e87e621b7`.
>   1. "hold a reused SCO connection for its caller": `Fixes: 8a5b0135d4a5`,
>      `Cc: stable@vger.kernel.org # 6.6.x`;
>   2. "don't reuse an aborting SCO connection": `Fixes: e6720779ae61` (bisected), plain stable
>      tag, `READ_ONCE()`/`WRITE_ONCE()` on `abort_reason` (the SCO disconnect worker writes it
>      without `hdev->lock`);
>   3. "synchronize with SCO disconnect work before reuse": `Fixes: e6720779ae61`, plain stable
>      tag, `cancel_delayed_work_sync()` after both branches.
>   - **Evidence:**
>     - `experiments/results-2026-10-22-v3.md`, the stable check by code and by run: 6.1 needs
>       nothing; 6.6 and 6.12 need patch 1 only; 6.18 and 7.2 need all three; each was built
>       and run unpatched and patched;
>     - `results-2026-10-22-v4.md`: bluetooth-next 27/27, parked race refused 18/18, 59 logs
>       clean; v5 changed only the messages;
>     - `race-park-2026-10-22.md`.
>     The series was first ordered refusal-first; reviewer 6 showed that stopped the hold fix
>     applying alone on stable, hence hold-first (v3).
>   - **Reviews:** rounds 1 to 4, rechecks, and a from-scratch round (all six, `reviews/`). All
>     approve. Every point and its outcome is in `log.md`, with the answers to have ready.
>   - **Disclosed, not changed:** a connect() before `disc_work` has started still keeps the live
>     link. A follow-up could use `delayed_work_pending()`. No hardware run yet; the cover says so.
>   - **The operator decided:**
>     - Cc Cen Zhang, Aldo Ariel Panzardo, Hitalo Souza and Pauli Virtanen; Pauli also on the
>       BlueZ mail;
>     - the stable tags as above;
>     - kernel first, then the BlueZ test the same day, against master with a rebase offer (Luiz's
>       sco-tester mainloop patch, patchwork 14908123, is pending);
>     - the ELL files archived (`archive/ell-usr-install-20261021/`), not removed.
>     Stable route: tags (Option 1), as is usual in net/bluetooth (log, 2026-10-22 ~20:15).
>   - **Next:**
>     1. A hardware run on the laptop, which the operator wants (preparation, then the operator's
>        boot).
>     2. The send on the operator's word: `tmp/co02-round3/send-dry-run.sh kernel|bluez`, then
>        the real send with the app password typed in the operator's terminal.
>     3. Before it: both heads, 14908123, and Clifton's 14903178.
> - **CO-02 v2 (2026-10-22 12:40 UTC, superseded):** `patch/v2/kernel/` and
>   `patch/v2/bluez/`. In round 2 the six reviewers asked for no more investigation. Checking one
>   suggestion found a gap: patch 3 v1 missed SCO connections the remote device set up, which are
>   never linked. This was reproduced with the park, and v2 waits after both branches. Focused
>   runs 27/27, no difference in the full suites, 32 logs clean.
>   Evidence: `experiments/results-2026-10-22-v2.md`. Round 3 asked on patch 3 v2. Still the
>   operator's decisions: Cc (Hitalo Souza, Aldo Ariel Panzardo, Pauli Virtanen, Cen Zhang from
>   `get_maintainer.pl`), `Cc: stable`, send timing, the ELL files in `/usr`.
> - **CO-02 v1 ready for review round 2 (2026-10-22 09:20 UTC, superseded by v2):** `patch/v1/`: three kernel
>   patches (patch 3 closes the timeout race), `Fixes: e6720779ae61` (bisected) for 1 and 3,
>   `8a5b0135d4a5` for 2; the reworked BlueZ test; the cover letter. 27/27 focused runs, suites
>   unchanged, 26/26 logs clean. Evidence `experiments/results-2026-10-22.md`. The operator's
>   decisions (Cc, `Cc: stable`, send timing) still open.
> - **CO-05 + CO-26** (mesh): two-patch series written and re-checked (`patch/`), next an
>   outside-review package. **CO-04:** no Tested-by for Igor Putko's 14888791 (it adds a
>   `hdev->lock` / `cmd_sync_work_lock` inversion, 9 of 12 boots); a review reply is the
>   operator's call.
> - **New issues 2026-10-21:** `U13` (a headset known only from LE advertising cannot be set up;
>   Flags `0x00` read as no Flags; BlueZ master too; CO-27), `U14` (WirePlumber 0.4.17's
>   auto-switch forces Handsfree for any listed recording, undoes a manual A2DP choice and saves
>   the wrong profile; fixed by the 0.5 rewrite; CO-29), a new `U4` trigger. The operator: every
>   bug is registered even if fixed upstream; 24.04 stays (26.04 declined); upstream fixes
>   become 24.04 backport candidates.
> - **Machine side effect, the operator decides:** `scripts/ci-local.sh`'s BuildEll ran
>   `make install` of ELL into `/usr` (`/usr/lib/libell*`, `/usr/include/ell`, `/usr/lib/
>   pkgconfig/ell.pc`, 2026-10-21 07:41): owned by no package, not in the linker cache,
>   bluetoothd does not link it. Since 2026-10-22 the tool installs to `tmp/ci-local/ell-prefix`;
>   the old files are archived (`archive/ell-usr-install-20261021/`) and still in `/usr` until
>   the operator decides.
> - **CI:** green again since `6d17ce2` (the missing executable bit of
>   `scripts/compare-tester-verdicts.py` had failed every run since `ccb46dc`).
> - **Next:** CO-02's hardware run and send (above); then CO-05's review package; CO-28
>   (Tested-by on the next 6.1/5.15/5.10 stable reviews) when their mails come.
> - **Method lessons of 2026-10-22:**
>   - `git apply --check` inside this repository's `tmp/` silently skips the paths and says
>     "applies"; use GNU `patch -p1 -F0 --dry-run -d <dir>`;
>   - tester verdict lines carry colour codes; strip them before grepping
>     (`tmp/co02-round5/summarize.sh`);
>   - checkpatch catches a "commit" and its ID split across lines;
>   - kernel.org's tag fetch can stall: take the tag from the GitHub stable mirror and compare
>     blob ids.
>
> **New, 2026-10-21 (updated 02:55 UTC, the state at hand-off):**
> - **Started 2026-10-21 (the operator's go):** CO-02 (U7 reproducer in QEMU,
>   then a candidate fix; raw output in `tmp/co02-w2/`) and CO-05 + CO-26, then CO-04
>   (mesh lock patch, the failed-add fix, then a test of 14888791; `tmp/co05-w4/`). QEMU only,
>   nothing sent, no commits in the main checkout; each result is
>   checked before anything enters a dossier. CO-01 and CO-03 come after them.
>   **CO-02 done** (re-checked 04:44 UTC): CO-02 reproduced and a kernel series plus a BlueZ test
>   drafted, see the dossier; next an outside review package, then the operator. CO-05 running.
> - **Operator, 2026-10-21:** every bug met is registered, fixed upstream or not, so it is not
>   confused with later ones; an upstream fix makes it an Ubuntu 24.04 backport candidate. The
>   machine stays on 24.04 (the offered 26.04 upgrade is declined for now: too fresh).
> - **U14 (new, live 06:40 to 06:49):** WirePlumber 0.4.17's auto-switch forces Handsfree for
>   Chrome's dictation on the laptop microphone and undoes a manual A2DP choice; fixed by the
>   0.5 rewrite, not in 24.04; CO-29.
> - **U13 (new, live 06:20 local):** the Shure AONIC 50 cannot be set up: LE-only pairing,
>   refused by the headset; BlueZ reads its Flags `0x00` as no Flags; dossier CO-27. Waiting
>   for the operator's retry in pairing mode.
> - **CO-10 SENT 2026-10-21 03:05:42 UTC** on the operator's word: v6, server 250, all 20
>   recipients, Message-ID `<20261021030542.1434603-1-yaroslav.voytovych@gmail.com>` (STATUS
>   row; the dossier's `log.md`). The app password is revoked (535 on 587, all 12 checked). Open: watch the thread and the 6.6.160 release. The lines below are
>   the state just before the send.
> - **CO-10 was ready to send and waited for the operator.** The Tested-by reply to the
>   6.6.160-rc2 review is due **Thu 22 Oct 07:53 UTC**. The file is
>   `contributions/CO-10-stable-6.6.160-rc2/drafts/reply-6.6.160-rc2-v6.eml`; all four
>   reviewers approved v6 at `1eda14a` (`reviews/2026-10-21-recheck-of-v6.md`).
>   - `scripts/mail-lint.sh` flags only the two quoted lines; `scripts/reply-headers-check.py`
>     passes 7/7 against `tmp/stable-6.6.160-rc2-cover-20261020.txt`.
>   - Checked at 02:51 UTC: linux-stable-rc `linux-6.6.y` is still `c578c158a368`, and
>     kernel.org's stable-review directory has only rc1 and rc2. Repeat both before the send.
>   - **The send:** in the operator's own terminal, the command in the dossier README:
>     `git send-email --suppress-cc=self --suppress-cc=body` on the v6 file, dry run first.
>     **Not `--suppress-cc=all`:** with a file whose recipients are in its own `Cc:` header,
>     "all" also drops that header; the dry run of 02:50 UTC showed the reply going to Greg
>     alone. (Earlier sends named `--to`/`--cc` explicitly, so "all" was right for them.) The
>     app password is typed only there and **revoked** in Google afterwards;
>     `smtp-login-check.sh` confirms the 535. Then record the send in the dossier's `log.md`.
> - **CI:** GitHub has been queueing runs for hours. `757abef` (v5 and the scan fix) is being
>   watched; `bd2f3cf`, `a7b3ea2` and `784931a` are green; `f509c3d`, `d4c760f`, `7b19bdb`,
>   `22feea9`, `0cdb319`, `af0b988`, `67e927f`, `a3e4a0d` and `ccb46dc` were still queued.
>   Check them with `devtools/ci --recent 15`.
> - **The contribution dossiers** under `contributions/` (index `contributions/README.md`).
>   Next by the operator's earlier plan: CO-01, CO-02 (with
>   U7's hci_vhci reproducer first), CO-03 and CO-04/05, not started yet, awaiting the
>   operator's go.
> - **Done:** the source investigation task and four answers, checked (reviews/
>   2026-10-21T00*); the U7 kernel mechanism (CO-02); the rule that published upstream
>   addresses are public, in §7, with the scan's exact-token list (`comms/2026-10-21T0204Z`,
>   `…T0225Z` to the second maintainer); §9.11 on the shutdown step; the 10-19 abrupt stop in
>   STATUS.
> - **Story:** HISTORY.md, "Dossiers, a source review, and the first stable-review
>   Tested-by".
>
> **New, 2026-10-19:**
> - **The test-suite work is wholly on `main`** (STATUS, "Repository health"), and with it the
>   decode fix asked on 10-18: `--columns` at twelve `btmon` call sites, checked against a stub
>   that prints as the real `btmon` (`2eef340`); the Enhanced setup counted as a setup;
>   `install.sh`'s reload block skipped under `--tools-only`; the access audit in a workflow of
>   its own, so CI's verdict stays near 2.5 minutes. None of it is on the laptop yet.
> - **BT-4's abort reproduced** on the laptop's `bluez` build, off the laptop, on a synthetic
>   capture: a privileged MGMT open aborts `btmon` at 80 columns or fewer (`fdbfe0018`'s
>   subject). The live capture decoded at 80, so `bin/bt-trace` now passes `--columns=200`;
>   whether that ends the live aborts, the first trial after the deploy shows.
> - **Before the deploy**, of phase 1 of `reviews/review-reaction-plan-20261019-045758.md`:
>   SR1 and T1, asked of the test-suite maintainer test-first. Done the same day: no tool
>   advises `--apply` or `bt-mode mitigation` (VI1, DS1, MODE1's hints), and `bt-mode status`
>   prints each state once (MODE2); the deploy rehearsal in CI checks VI1 and MODE2.
> - **U12, registered the same evening:** at 19:33:58 Chrome opened the microphone while A2DP
>   was starting; WirePlumber's switch to Handsfree released the transport mid-Start, and
>   BlueZ 5.72 turned that into an AVDTP Abort the MOMENTUM 4 never answered, so A2DP was
>   gone until a reconnect (`EX-063`, `EX-064`; raw evidence, unfiltered, in the git-ignored
>   `archive/incidents/20261019-a2dp-lost/`). Fixed upstream by `a14d59725` (5.80); not in
>   Ubuntu 24.04. The contribution is a backport request, after a tested build.
> - **The running bluetoothd is our 08-25 build from 5.72-0ubuntu5.5**, so it lacks the five
>   CVE fixes Ubuntu shipped in 5.72-0ubuntu5.7 (STATUS, the machine's warnings). The next
>   build is from 5.8's source with the BT-7 fixes and `a14d59725`; installing it is the
>   operator's.
>
> **New, 2026-10-18:**
> - **A1 and A2 sent** 06:39 +0200 to linux-bluetooth only, as two mails (patchwork 14897668 /
>   14897669; Message-IDs `<20261018043903.1756818-1-…>`, `<20261018043911.1756937-1-…>`).
>   Each is judged on its own, by master, patchwork state and replies. An unchanged v2 only
>   if it is not in master, is still `new`, has no reply, and not before 2026-11-01. The bot:
>   A1 all PASS; A2 TestFunctional FAIL on `pair_bredr`, a known upstream flake that Pauli
>   Virtanen's pending 14879847 fixes (STATUS row; nothing to the list). The app password, deleted by the operator,
>   gets 535 on 465.
> - **The closer's SCO decode never matched.** Written to a pipe, `btmon -r` fits each header
>   line into 80 columns and shortens the name (`< HCI Comman.. (0x01|0x0028) plen 17`). It
>   ignores `COLUMNS`; only `--columns=<n>` widens it. Seven tools run it that way: two can never
>   match, three fail in part (the audit:
>   `comms/2026-10-18T0615Z-from-main-branch-maintainer-to-test-suite-maintainer.md`; STATUS,
>   "The investigation machine"). Trial 14's `sco-params.txt` is wrong (correction beside it);
>   trials 01–03 cannot be checked; `EX-060` (U7) was re-read at full width and stands. The fix,
>   with a `btmon` stub that shortens as the real one does, is asked of the test-suite maintainer.
> - **The decode's cost.** On `main` the close writes its row before the decode (`c1883b4`).
>   The installed 09-18 closer decodes about 48 GB of captures first, far past the 90 s stop
>   timeout. So, at the operator's request, **the 10-13 boot's trial (E3 #1) was closed by hand
>   at 17:03** with `main`'s closer from the checkout (`scripts/trial-close-now.sh --reopen`),
>   after two read-only snapshots (`scripts/trial-snapshot.sh`). Its row: 13 SCO setups, all
>   decoded at full width in both paths, 0 timeouts. E3 #2 is open since 17:05:04, mid-boot.
>   The installed `autostop` and `bt-mark` probe the controller at shutdown; the deploy
>   (operator's decision) ends that.
> - **Upstream re-checked.** The 10-17 stable release candidates carry BT-8 and BT-9 (6.6, 6.1)
>   and the QCA9377 entry (6.6, 6.1, 5.15, 5.10). Ubuntu's `-39`, in proposed, lacks the entry.
>   #1554's answer came from a second affected user. Two more authors' mesh patches are to be
>   weighed (14880941, 14888791). Tools: `scripts/stable-rc-check.sh`,
>   `scripts/stable-queue-check.sh`, `scripts/patchwork-checks.sh`.
>
> **Carried over, still true:**
> - **Pre-send gate for BlueZ:** `scripts/pre-send-check.sh` (in order, on today's master) ·
>   checkpatch and gitlint with BlueZ's configs · `make check` · unit cases with and without the
>   fix · clang static analyzer on the touched files, base vs patched · their CI on base and on
>   base plus ours (§8) · `git send-email --dry-run`. Never a lint-only respin (the a2dp v2 of
>   09-21 was applied on top of v1; A1 removes the duplicate).
> - **App passwords:** one per send, used on one command, deleted by the operator afterwards;
>   `scripts/smtp-login-check.sh` confirms (587; 465 when 587 does not connect).
> - **Mesh work, in order** (v3 is never sent as one series): (3) the power-off fix: weigh
>   `87a49b610708` and the two new patches first, then a review reply on Jiale Yao's 14864878,
>   no Tested-by (operator's call); (4) Count as a question to the list; (5) the core
>   ownership patches after four prerequisites; (6) the duration overflow (M-2). Documents in
>   `docs/mesh-tester-ci/` (its README gives the reading order); KCSAN only on the 4-CPU
>   wrapper. Noted, out of the series: the `MGMT_INDEX_NONE` asymmetry in
>   `mgmt_unregister_index()`.
> - **Machine:** E3 on `-38`; a trial is always open, so `devtools/save` skips the suite
>   locally and `devtools/ci <sha> --wait` runs after every push. The installed tools are the
>   09-18 copies (the operator installs). The desktop capture is only partly live since the
>   reboots (STATUS).
> - **Rules:** nothing sent without the operator's word; attribution is the project author's
>   only; other authors' patches are tested exactly as posted; a kernel finding is recorded on
>   `main` as it is found; maintainer mail carries only what the maintainer needs; only the
>   operator touches the laptop's Bluetooth or kernel; clock ranges are written
>   "HH:MM:SS to HH:MM:SS" (`scripts/fix-time-ranges.py`).


## Hand-off of 2026-10-28 (moved from BRIEF.md verbatim on 2026-10-30, replaced by the 10-29/10-30 block)

*(Edited 2026-11-16 for neutral wording: sentences about how the work was organised were reworded or removed; the findings, numbers and references are unchanged.)*

> **HAND-OFF (2026-10-28, after CO-02 was sent, every possible submission was re-checked
> upstream, and the foundation documents were reviewed).** Current state of every issue and
> submission: `docs/STATUS.md`. The open decisions: "Operator decisions open" above. The previous
> block (2026-10-18, with its 10-19 to 10-23 items) is at the end of `HISTORY.md`, verbatim.
>
> - **In flight:** CO-02 under review since 10-27 (bot passed; answer reviewers technically; the
>   BlueZ test may need a port to Luiz Augusto von Dentz's tester series). CO-28 waits for the
>   6.1/5.15/5.10 review mails.
> - **Ready or near, each the operator's send:** CO-25 and CO-11 (all six reviewers GO at
>   `e2e0e00`); CO-35 (send package written 2026-10-28 evening, `send/README.md`: the hang is a
>   socket-lock self-deadlock from v5.7; 7.3.y also needs `5874f8d03268` for BT-15; 6.1/5.15/5.10
>   affected with ECRED on, not covered; next an outside review of the mails); CO-05 (needs an
>   outside review of the written patches).
> - **Long background runs in worktrees (from 2026-10-28 evening):** each in its own worktree
>   in a work area on a `work/…-20261028` branch, ported to main by
>   cherry-pick after review. CO-35's
>   run finished (ported). The mesh run (CO-05 + CO-04) stopped at CO-04's reproduction
>   step and waits for the operator's decision (its findings: CO-04's cause in source is a double
>   queueing of one `mesh_tx` after `HCI_MESH_SENDING` is cleared unlocked; three more pending
>   mesh patches, one of them, Baul Lee's v2 14736726-8, overlapping ours). CO-23's run not
>   started.
> - **Next work, agreed with the operator on 10-28, in this order:**
>   1. **finish the wording sweep** (operator's decision of 10-28): "the laptop", never "family"
>      or "household"; whatever is kept outside this repository is "kept separately", with no
>      repository name, URL, branch or remote named in prose (the tooling's remote keeps its name
>      in code); outside reviews' passages on matters outside this repository's scope cut. About
>      140 lines in some 60 files; documents, notes, reviews and code comments done on 10-28,
>      the dossiers, `patches/`, `results/` and the rest of `docs/` being finished; then a review
>      of every changed line and one commit;
>   2. the sent-mail check: an inventory of every mail as sent (file, Message-ID, patchwork id,
>      SHA-256), a one-time comparison with the copy upstream received (cached in `cache/`; lore
>      refuses this machine, patchwork serves every linux-bluetooth mail; the two Tested-by
>      replies may have no reachable copy), and a hash guard in `devtools/save` and the pre-push
>      hook so a sent file never changes again; any mismatch recorded with its cause;
>   3. CO-04: an independent fix for syzbot's mesh_send_sync use-after-free (`log.md` there).
> - **Running 2026-10-28 ~04:30, six background runs, none commits or sends; review each
>   result, then commit (do NOT run `devtools/save` while they run: it stages their partial files):**
>   (1) the sent-mail inventory and comparison (`docs/sent-mails.tsv`, `scripts/sent-mail-check.py`,
>   `tmp/sent-check/REPORT.md`); (2) CO-35's backports for 6.18.y, 6.12.y, 6.6.y
>   (`contributions/CO-35-…/backports/`, `experiments/results-backports-2026-10-28.md`); (3) CO-11:
>   the btmon debdiff for noble and its Launchpad text (`contributions/CO-11-…/ubuntu/`), and whether
>   the functional harness touches the host's Bluetooth (`harness-check-2026-10-28.md`); (4) CO-19:
>   PipeWire's U1 fix backported to noble as a debdiff (`contributions/CO-19-pipewire-u1-codec-line/`);
>   (5) CO-23: the one-off events' root causes from what was kept (`contributions/CO-23-one-off-events/`);
>   (6) CO-25: the report to Qualcomm, drafted (`contributions/CO-25-qualcomm-rom-report/`).
>   **Finished and recorded (not yet committed):** (1) 22 identical, 0 differ, 3 without a copy
>   (`results/sent-mail-check-2026-10-28.md`); (3) both CO-11 halves (`log.md`); (4) CO-19 prepared
>   as a hand-port, laptop test pending; (6) CO-25 drafted; (5) CO-23: the 09-08 bluetoothd crash is a
>   use-after-free in BlueZ `a2dp_reconfig()`, still in master (fix drafted, ASan reproduction next);
>   BT-6 benign, seen 12 times in August (records to correct). Still running: (2) the backports.
>   **Outside reviews of `24d76cd` (six, relayed 10-28; actions in each `log.md`):** CO-34 approved
>   by all (send on the operator's word). CO-35: add 7.3.y (`stable/linux-7.3.y` exists; v7.3 lacks
>   the pair: test it), a plain 7.2.13 control (running), qualify the bisect sentence. CO-05: verify
>   reviewer 6's `MGMT_STATUS_BUSY`-from-a-cmd_sync-callback defect (a third patch, `-EBUSY`) and
>   Hui Peng's earlier `mesh_send_sync()` locking proposal; message fixes.
>   Packages for outside review, pushed `24d76cd`: CO-34, CO-35 (7.2.y request; its draft now says
>   the older lines' backports follow), CO-05. Reopened on the operator's word: CO-11, CO-19, CO-23,
>   CO-25 (`ae34a3c`). After these: CO-04's independent fix; the sent-mail hash guard in the save
>   step and pre-push hook.
> - **CO-34 SENT 2026-10-28 06:16** (250; password revoked, 535 on 587). **Second review round
>   (`c6148f9`, six reviewers):** CO-25, CO-11 and CO-19 each got a `reviews-2026-10-28.md` in its
>   dossier with the v2 actions: CO-25 the ID sentence, Cc Zijun Hu, evidence wording, shorter;
>   CO-11 the false "output unchanged" claim, wider widths, reproducer attached, the development
>   release's bluez; CO-19 verify the HSP-only `SPA_ID_INVALID` path, fix the install plan (exact
>   `libspa-0.2-modules` dependency), wording. Still running: CO-35's backports.
> - **Third review round (`315c588`, five reviewers):** CO-25 v2 approved, send on the
>   operator's word; CO-11 approved, ready to file (bug with a development-series task); CO-19 v2
>   code approved (f142c0a5b), v2 build recorded, laptop test is the gate; CO-35 backports
>   approved, backporter sign-off added to all six; 7.3.y test and the request mails remain.
>   BT-14 (6.12.114 L2CAP getsockopt) is already queued upstream (patchwork 14907537).
> - **CI:** red from 10-22 to 10-28, unread (a trial open all week). The install step and the
>   journal seams are fixed (`deaafab`, `14ae3af`); the suite passes. One floor stays red:
>   `tools/bt-journal-files` has no suite tests, asked of the test-suite maintainer
>   (`comms/2026-10-28T0300Z-…`). **On trial days, `devtools/ci --wait` after every push.**
> - **`7.0.0-42` is the next boot** (software updater, 2026-10-28 04:46) and **E3 for it is
>   installed** (2026-10-28, operator's word; srcversion `DDB92562D1890FC3D262993`). After the
>   first `-42` boot: check the srcversion and the QCA patch line. The CO-02 module stays `-38`
>   only: a `-42` boot ends the CO-02 field test unless it is ported (STATUS).
> - **Method lessons of 2026-10-28:**
>   - a bisect across a range where a second, newer bug stops the run finds that bug's end; apply
>     the newer bug's fix at each step that has it (CO-35, `bisect2-step.sh`). Corrected in the
>     evening: the "second bug" was not on the same case; the first bisect's filter ran the whole
>     suite, which stalled in "SCI Fast Mode" (BT-15);
>   - test-runner passes the tester's arguments unquoted through `sh -c`: a multi-word case name
>     needs a wrapper script (CO-35 `tmp/co35/case-accept2close1.sh`);
>   - a "no X report" claim needs X's detector in the config: the tester images have
>     `CONFIG_DETECT_HUNG_TASK` off; with it on, BT-10 showed its self-deadlock at once;
>   - before v6.2, ECRED is off unless `bluetooth.enable_ecred=1`: an old line "passing" an ECRED
>     case may not have run it;
>   - "applies" is not "builds": the BT-10 pair applies to 6.18 and fails on its lock
>     annotations;
>   - a distribution tree has no shared history: `scripts/commit-in-tree.py` with a base and a
>     positive control answers "does it carry this fix";
>   - the documentation review's causes and guards: `reviews/2026-10-28T0300Z-documentation-alignment.md`.

## Hand-off of 2026-10-29/30 (moved from BRIEF.md verbatim on 2026-11-02, replaced by the 11-02 block)

*(Edited 2026-11-16 for neutral wording: sentences about how the work was organised were reworded or removed; the findings, numbers and references are unchanged.)*

> **HAND-OFF (2026-10-29/30; read first; the 10-28 block is now at the end of `HISTORY.md`).**
> STATUS has every row named here.
>
> - **The laptop runs `7.0.0-42` since 2026-10-30 04:31:21 CET** (boot `738e228b`; the previous boot
>   `257d1599` ran 10-23 11:04:43 to 10-29 15:20:19). E3 loaded: `modinfo -F srcversion btusb` →
>   `DDB92562D1890FC3D262993`, kernel log `QCA: patch rome 0x302 build 0x3e8`. `bluetooth.ko` is
>   **stock** (`12120DE84945B5EB6D372FD`), so the **CO-02 field test (trial E3 #3) ended** with that
>   shutdown. E3 #3 has **no row** in `evidence/trials/results.tsv` (last row E3 #2, 10-23); its result
>   from the journal: **63 links, 63 hang-ups answered, 0 timeouts** (`scripts/sco-ledger.sh -1`;
>   `evidence/trials/E3/trial-03/RESULT-boot-257d1599-from-journal.md`); the row is still to be written. The stop was an ordered reboot from the
>   desktop (15:20:14); the journal ends at 15:20:19 with the trial's close unfinished; next boot 13 h later.
> - **Disk: 111 GB free (74 %) since 10-30 08:04**, after the operator-approved cleanup (was 19 GB; the
>   journal copy had refused at the 10-29 shutdown): CI clones, `make clean` in finished kernel/BlueZ/mesh
>   trees (bzImages and test logs kept in `tmp/disk-cleanup/kept/`), and 535 raw captures (40.83 GB) whose
>   archived copy matched the manifest SHA-256; the archives are now their only copy (STATUS, the machine).
>   `boot-257d1599.export.zst` completed (770 MB, 05:40).
> - **CO-02 module for `-42` built, NOT installed** (`tmp/co02-hw/module42/full/bluetooth.ko`,
>   srcversion `D3723B159B2E0A68AC46EB5`; same code as `-38`'s, CRCs equal to stock). "Install before the
>   `-42` boot" is moot; resuming the field test = into `-42`'s `updates/` + `depmod` + a cold boot, on
>   the operator's word.
> - **CO-25 SENT** 2026-10-29 02:33 +0100 after ten outside review rounds (`<20261029013350.360574-1-…>`,
>   250, seven recipients); on lore byte-identical to the file sent; app password revoked (535).
>   **Zijun Hu (Qualcomm) replied 10:42 UTC**: "QCA9377 is not ROME(QCA6174A) … linux-firmware … does not
>   have firmware it". Contradicted by the device (rom 0x302 = `qca_devices_table` "Rome 3.2"; the 00000302
>   files load) and by upstream (three QCA9377 modules are `BTUSB_QCA_ROME`). A clarifying answer is
>   drafted, `contributions/CO-25-…/drafts/reply-1-zijun-hu.eml`, checks pass, **not sent: the operator's word**.
> - **CO-34 applied** to BlueZ as `3e5b0da969c2`, identical to what was sent.
> - **CO-28's review mails are out** (stable list): 5.15.224-rc1 and 5.10.273-rc1 due **Fri 30 Oct 16:59
>   UTC**, 6.1.191-rc2 due **Sat 31 Oct 07:28 UTC**; our patches are in them. Test runs not started:
>   the operator's decision, asked.
> - **Both runs FINISHED and ported** (worktrees in the work area; method: cherry-pick,
>   conflicts in `contributions/README.md` and `devtools/repo-scan-public-addresses` kept both sides):
>   - **mesh** (CO-05 + CO-04), `25e8168`, `d02ce84`: both packages ready for an outside review round
>     (`contributions/CO-05-…/patch/`, `CO-04-…/patch/`, each with a README of questions). KASAN/lockdep/
>     WARNING 0 on base, CO-05, CO-04, both; CO-05's lock warnings 3 → 0, KCSAN mesh-own races 1/45 → 0;
>     CO-04 clean in 48 boots; bot CI passes. **14888791 as posted gives a lockdep circular dependency in
>     8/12 power boots, ours 0/12**: a technical point for our own CO-04 mail only (no contact, nothing on
>     that thread). Open: send together or separately (suggested: CO-04 alone), Cc Brian Gix, keep `Closes:`
>     before a syzbot test. The proposed STATUS/issues edits (mesh row, the syzbot "last crash" date fix,
>     M-4/M-5) were **not yet applied**.
>   - **CO-23**, `b454900` (bot-ci-local worktree support), `d941963` (dossier): package
>     `contributions/CO-23-…/patch/send/` (2 mails, To linux-bluetooth, Cc Luiz Augusto von Dentz;
>     `send.sh` not run). Bot CI PASS both sides, TestFunctional 48 → 49; ASan UAF on master at
>     `a2dp.c:2173`, none with the fix (setup ref held across close/abort; a second double-free path fixed).
>     Open: the route (public list, as earlier a2dp UAF fixes went, or BlueZ's SECURITY.md: the operator's
>     call); records still calling the 09-08 crash "unrelated" (BRIEF §, docs/contributions-roadmap.md:25,
>     patches/bluez/README.md:260, EX-041) and its STATUS row to update.
> - **Captures:** desktop capture fully archived (`archive/hci-capture`, 20 GB budget, 14.19 GB, one-time,
>   no timer). `bt-trace` archive timer: transient, so gone at the -42 reboot; **restarted 2026-10-30**
>   with the same `systemd-run` command (20 GB: ~2 weeks; months need another disk; command in
>   `docs/tooling-index.md`). Budgets in `<archive>/BUDGET_GB`; a check warns at 80 %.
> - **U21 registered** (Shure in Handsfree, no codec row in GNOME Settings): a Chrome tab recording from the
>   headset's microphone keeps it in Handsfree (`scripts/user-audio-streams.sh`); why the row is absent is
>   still open.
> - **New tools:** lore readable over git (`scripts/lore-git-message.sh`, `lore-git-replies.py`; bare
>   clones in `cache/`, fetch with `+refs/heads/master:refs/heads/master`); `mail-body-sha.py`;
>   `desktop-capture-archive.sh`; `archive-budget-check.py`; `user-audio-streams.sh`;
>   `build-bluetooth-module.sh --krel`.
> - **Open, in order:** the operator's decisions (Zijun Hu reply; CO-28 runs before the deadlines;
>   CO-02 module into `-42`; CO-04/05 send shape; CO-23 route; CO-11 filing, ready; CO-03: install the
  backport and test it on the laptop, then the filing; CO-37 (U23): an outside review, then the send); recover E3 #3's
>   row from the journal; apply the mesh STATUS/issues edits and the CO-23 "unrelated" fixes;
>   confirm the CI rotation-test failure on `848ff44` is a flake.

## BRIEF hand-off X1 bullet as it stood on 2026-11-07 (moved verbatim; replaced by a compact bullet)

> - **Off-topic X1 (not Bluetooth): audio CD in Totem stops ~3 s every 16 s.** Cause (`986a910`):
>   gvfsd-cdda's synchronous `cdio_paranoia_read()` refills the 1200-sector (16 s) cache model in
>   one ~3 s call. **Totem reads through gvfsd-fuse** (`/run/user/1000/gvfs/cdda:host=sr0/…`), not
>   giosrc (corrected 11-02 evening). The first fix, a read-ahead thread (`patch1/`), was held after
>   **seven outside reviews of the patch alone** (findings and what was verified:
>   `contributions/X1-gvfs-cdda-readahead/REVIEW-ACTIONS.md`, F1–F39, A1–A11): it lets two open
>   tracks enter libcdio on one drive at once (one reviewer got wrong data), retries a failed sector
>   while buffered data is consumed, and is unowned on forced unmount. **The fix now is the
>   small one**, as GStreamer's cdparanoiasrc does for playback: `cdio_paranoia_cachemodel_size(p,
>   150)` behind a meson `has_function` check (`patch1-small/`, +8, on gvfs master `2d30ce9b73ba`).
>   Laptop A/B 11-03 (`tmp/cd-gaps/ab/run-20261103b/summary.tsv`, 2 runs each from a stopped
>   drive): stock 19/19 mid-track underflows, 150 sectors 0/0, copy 29.8 → 29.0 s, audio identical
>   to `cd-paranoia` (after a byte swap of cd-paranoia's raw order). **Separate patch** found by
>   a reviewer (`patch-track/`, +10 −4): `do_open_for_read` accepted tracks not on the disc;
>   before, `Track 99.wav` kept the backend busy >5 min, `Track 257.wav` gave track 1. gvfs's
>   `fedora-test` CI run locally in its image: identical on base and with each patch. Downstream:
>   Launchpad 1967258 (Totem pauses, Rhythmbox doesn't). **Not filed or submitted:** the gvfs issue
>   draft (`patch1-small/issue-draft.md`) is the operator's to file; then a `Fixes:` line. Laptop
>   now runs 1.54.4 + both fixes via `dpkg-divert` (undo: `rm /usr/libexec/gvfsd-cdda`,
>   `dpkg-divert --local --rename --remove /usr/libexec/gvfsd-cdda`, remount). Patch 2 (drive speed)
>   is on hold: a fixed low speed made copying 4–5× slower in the simulator; the operator judges
>   whether small reads at full speed are quiet enough.
>   **Evening 11-03, final rounds (records G1–G19 in `REVIEW-ACTIONS.md`):** patch 1 is now
>   "cdda: Limit paranoia read-ahead to avoid playback stalls" (message: paranoia collects the
>   cache model in several reads; libcdio-paranoia ≤ 10.2+0.90+1 refilled `p->readahead=150`,
>   the 1200 model and the setter came together in 10.2+0.93+1, 2014 — verified on both tags;
>   `See:` GStreamer `4e1086f9`, `Related:` Launchpad 1967258, whose log shows underflows 16 s
>   apart). Patch 2 is "cdda: Refuse to open invalid and non-audio tracks": accepts exactly what
>   enumerate lists (audio 1..N, checked before libcdio's 8-bit `track_t`), the parser reads at
>   most three digits (`"Track %3d.wav"`: `Track 4294967297.wav` had overflowed to track 1, found
>   by reviewer 7 and confirmed on the laptop), an error sector range after the checks fails as
>   `G_IO_ERROR_FAILED` with the existing "Error from paranoia" string, and the open path no longer
>   leaks a GError (the same leak in `do_query_info` is pre-existing, left out). Track 0 is refused:
>   `gio info` and the gvfsd-fuse listing never exposed it. Checks per version: master compile,
>   gvfs `fedora-test` CI locally (`tmp/cd-gaps/ci/run-ci.sh`), `-Dcdda=false`, laptop test
>   (`tmp/cd-gaps/patch-track/track-test.py`). Two choices for the operator in
>   `mr-description-draft.md`: one MR or two, and whether to file a gvfs issue. Reviewers 1 and 5
>   brought no verified finding in any round. The operator is weighing retiring
>   reviewers 1 and 5 (recommended: neither brought a verified finding; both made false claims).
>   **2026-11-06, v5 of both (rework round of 11-04, `REVIEW-ACTIONS.md` H1–H12):** v4's
>   `"Track %3d.wav"` opened track 1 for `Track 0011.wav` (master: 11), so the parser is now
>   `g_ascii_string_to_unsigned()` bounded 1..99 (rejects `1junk`, `+1`, `1.wav.wav`; keeps leading
>   zeros; query_info shares it); patch 1's `has_function` names its header (`prefix:`), and its
>   message says the first read after open/seek waits. Reviewer 3's first/last track numbers not
>   taken (all of gvfs assumes 1..N). Re-tested: master builds, CI as base, laptop runs 1.54.4 + both
>   v5 (`e60fcf37…ec6e`), every invalid name refused, `0011` reads track 11's audio. Reviewers 2 and 3
>   favour two MRs with an issue each; R6 one MR: still the operator's choice.
>   **2026-11-06 late, v6 (final reviews R6/R7, `REVIEW-ACTIONS.md` H26–H38):** R7 found and we
>   reproduced a **regression in patch 2**: `drive->tracks` is a count, so v5.3 refused the last
>   tracks of a disc numbered from above 1 (Track 4 on 2–4, Track 99 on 97–99), which master opens
>   directly and reads correctly. v6 bounds open by `cdio_get_first_track_num()`/
>   `cdio_get_last_track_num()` (H4's "not taken" reversed; enumerate/query_info unchanged, a
>   separate issue). R6's `See:`→`Related:` rejected (the maintainer writes `See:`). Both messages
>   rewritten for reading (patch 1: refill-wait sentence deleted; patch 2: failures first, six short
>   paragraphs). Patch 2 tree `22b5cd0d`, build 0 warnings, CI as base; patch 1 tree unchanged.
>   Laptop re-test of v6 passed (operator's word; installed `36175938…`, `.prev` = v5): every
>   invalid name refused at once, Track 1–13 and the aliases read, hashes as v5. The operator
>   chose **two MRs, an issue each**. 11-07: R6 and R7 rechecked v6 and both say ready (R7
>   withdrew its hold). Their four wording points went into v6.1, which changes the messages only
>   (H39–H44). Next: the issue and MR drafts; the operator submits.
>   **2026-11-07, SUBMITTED (H45–H72):** messages v6.2 (patch 2 lost "as libcdio's own lookups
>   do", which overclaimed), drafts reviewed by R2/R3/R6/R7 to GO; MR 2 carries a parameterized
>   simulated-drive test program (`patch-track/track-test/`, 14/14 on master and patch 2). The
>   operator filed issues **#893** (stall) and **#894** (invalid tracks) and opened **!368**
>   (patch 1, `98dc71a`, closes #893) and **!369** (patch 2, `610794d`, closes #894), from the
>   fork `ivoitovych/gvfs` (branches `cdda-paranoia-readahead`, `cdda-refuse-invalid-tracks`, one
>   commit each on `2d30ce9b`). Each commit differs from the reviewed one only by its `Fixes:`
>   work-item URL. GNOME GitLab: new accounts are "external" (no forks) until an SSH key has been
>   on the account ~20 min; this machine's `root@n` key is now on the operator's GNOME account.
>   Next: watch the MRs for maintainer comments; follow-ups as separate issues (query_info GError
>   leaks, enumerate/query_info assuming 1..N, failed-seek handling).

## BRIEF hand-off block as it stood on 2026-11-12 (moved verbatim on 2026-11-14; replaced by a fresh block)

*(Edited 2026-11-16 for neutral wording: sentences about how the work was organised were reworded or removed; the findings, numbers and references are unchanged.)*

> **HAND-OFF (2026-11-02, brought to 2026-11-12; read first; the 10-29/30 block and the long X1
> bullet are at the end of `HISTORY.md`).** STATUS has every row named here; the review round's
> follow-up list is the work queue.
>
> - **11-08 to 11-12, newest first:**
>   - **11-12 18:03, BT-17 (new):**
>     - Patch loaded, 162 s idle, no link. The first command at login (`0x0c24`) got no reply, the USB resets failed, and the controller left the bus.
>     - The 18:07 reboot left it off; the boot since 18:08 has no controller. Recovery: power-off.
>     - `7.0.0-43` was installed by the updater at 21:48. Its stock btusb carries the entry (`FOUND`, control `FOUND`), so E3 is not needed there.
>     - Evidence: `results/incident-2026-11-12-1803/`.
>   - **11-12, the registers reconciled** against each other and against upstream (read live):
>     `reviews/2026-11-12T1508Z-upstream-contributions-status.md`. Accepted: 1 kernel fix, 11 BlueZ
>     commits (all in BlueZ 5.88), 2 stable requests (every line released). Waiting: CO-02 (no
>     human reply since 10-27; its CI mirror pull requests were closed by the CI's bot 11-11/12,
>     not a review; v2 owed), CO-25 (our reply to Qualcomm unsent since 11-02), gvfs !368/!369 (no
>     comments). No routine re-checks submissions: the last full check before 11-12 was 11-01.
>   - **11-11 18:58, BT-16 again** (boot `5e459fa0`, the first after an 8 h power-off): no
>     Bluetooth for the whole boot; the 11-12 power-off recovered it. Eight candidate defects
>     listed in `docs/issues.md` BT-16, none traced yet.
>   - **11-11, the laptop-only work** (`results/laptop-only-work-2026-11-11/`): `7.0.0-43` carries
>     the entry (now in noble-updates/-security, 11-12); the MOMENTUM 4's microphone sends digital
>     silence since 10-20 (U15); CO-21 runs real btusb in a guest (base 0/5, patch 5/5); one
>     2-hour headset-session checklist; an E3 post-install hook and the BT-16 log-line module
>     built, not installed. The operator's access to the laptop is being limited: laptop-locked
>     work first.
>   - **11-07/08, U29 and CO-39 to CO-42** (STATUS, `contributions/README.md`).
>   - **Operator decisions added:** install the E3 hook or `-43` itself; the BT-16 log-line module
>     (on `-42` only); the headset session (D1–D7 of its checklist); deploying the trial tools; the
>     CO-02 v2; the CO-25 reply.
>
> - **11-07: the two "HANG" trial rows are not hangs; one hides a new issue, BT-16.** E3 #3
>   (10-30) and E3 #4 (11-06) were classified by the installed, pre-09-19 closer, which probes
>   after bluetoothd has powered the adapter off at shutdown. #3's controller answered a minute
>   before. #4's boot never had Bluetooth: the controller came up reporting its patch already
>   loaded (no rampatch), failed LE commands 0x2007/0x202f, dropped off USB once, and bluetoothd
>   saw "Controllers: 0" for 20 h (**BT-16**, once in 7 boots; `docs/issues.md`;
>   `evidence/trials/E3/hang-verdicts-check-2026-11-07/`). Watch each boot's start-up for the
>   rampatch line. The machine's trial tools are 29 files behind `main`: deploying them is the
>   operator's word (`install.sh --tools-only`, then `bt-mode status`).
> - **CI has been red since 11-02 13:26 (`83ec2f4`), unread for five days** (a trial open, so no
>   local suite). The first cause, a script without its executable bit, is fixed (11-07); later
>   ones (boot-range parser fixture, systemd unit checks, sandbox decoys, the install round trip)
>   are listed in STATUS "Repository health", not yet examined. `devtools/ci --wait` after pushes.
> - **Background work:** three X1 experiments
>   ran 11-02/03 in containers; none is running. *(This bullet was reworded
>   on 2026-11-16, the only edit inside this moved block at that time; see the note at the
>   top of this block.)*
> - **The review round is open; nothing from it is acted on yet.** The package
>   (`contributions/review-2026-11-02/review-package.md`, every ready package verbatim, for outside
>   reviewers) was read by six reviewers; their points, each checked, are in
>   `contributions/review-2026-11-02/followups.md`: **14 decisions for the operator (D1–D14)** and
>   **92 follow-ups (F-01–F-92)** marked do / decide / you / doc. The operator closes the round,
>   then the decisions, then the "do" items. One reviewer's input named no item and nothing was
>   taken from it; the operator is weighing which reviewers to keep. A decisions brief (8 decisions,
>   2026-11-01/02) is kept separately; its points are folded into the follow-ups.
> - **Measured 11-02 (each verified, logged, committed):**
>   - **CO-11a** (`4ecef5b`): 24.04's btmon with the first fix alone still aborts **live** at 60
>     columns (5/5), and at 80/piped with `-T` and long names; both fixes 0 aborts in 264 live runs.
>     The SRU carries both. A further overflow with both fixes at ≥2048 columns is **U28** (source
>     reading; not yet reproduced with the binary).
>   - **CO-02** (`0d3b5f5`): the air-mode mismatch check as its own patch
>     (`patch/mismatch-20261102/`): base and v7 connect the socket on the old air mode; with it 10/10
>     refused then a fresh link, 0 wrong in 315 runs. **The series went out unversioned
>     (`[PATCH 0/3]`), so the next posting is v2, not "v8".** Reviews: -EBUSY for a live link,
>     -ECONNABORTED only for a closing one (`refcnt == 0`), and test a setup already in flight first.
>   - **CO-37** (`dbc75e3`): the series sent `MediaEndpoint1.Release` twice to application endpoints
>     (a 2011 path master already takes for RegisterEndpoint ones); a `released` flag as a separate
>     sixth mail fixes it on master and 5.72; bot checks pass both sides (48 → 53). CO-37's fixes apply
>     without CO-23. **U27** (5.72 only, `clear_endpoint`) is not covered by the 5.72 backport.
>   - **CO-35** (`f4d80fb`): 7.2.y ended with 7.2.15 (request 7.3.y only); **v7.4-rc1 is tagged**
>     (`bc71431221f5`); the backports' patch-ids equal upstream only where nothing was adapted.
> - **Rules confirmed 11-02:** every kernel and BlueZ send is run by the operator himself (both
>   projects' process documents); proposed, awaiting his word: kernel drafts carry no
>   `Signed-off-by`, he adds his own; **BlueZ takes none at all** (`HACKING`). BlueZ subjects: HACKING
>   asks 50 columns, merged practice is often longer (decision D9).
> - **Machine, re-read 11-07:** boot `045caff5` since 11-06 15:51, `7.0.0-42` with E3 (srcversion
>   `DDB92562D1890FC3D262993`), stock `bluetooth.ko`; five boots since 10-30; trial **E3 #5** open
>   since 11-06 15:51; gvfsd-cdda is X1's v6 build by `dpkg-divert`; 142 GB free. The CO-02 module
>   for `-42` built, not installed. U12 struck again 10-31; the CO-03 backport is
>   the remedy and waits for the laptop test with the MOMENTUM 4.
> - **Later on 11-02, the "nearly ready" five made ready (each verified,
>   committed, nothing sent):** CO-25 reply v4 (`38b496b`; quotes the kernel's `build 0x111` line;
>   the report's "three headset models" checked true); CO-22 stable request v2 + a separate 6.6.y
>   `btmtk.h` -Werror report (`38b496b`; drafts in `research-2026-11-01/qca-ids/drafts/`; both ASUS
>   commits in v7.4-rc1, none queued); CO-35 final (`11a2784`, `send-20261102/`: 7.3.y only, each
>   line's plain tag hangs and patched passes on the final files); CO-11a filing package for
>   tenacious/stonking/resolute/noble (`a1618a2`, `ubuntu/ready-20261102/`); CO-38 on public bases
>   with its own dossier (`cc90614`). Open questions: D6, D12, and whether CO-38's BlueZ series
>   goes now or only its listing case. U28 was not reproduced and stays a
>   source-reading finding.
> - **Off-topic X1 (not Bluetooth): SUBMITTED to gvfs 2026-11-07.** An audio CD in Totem stopped
>   ~3 s every 16 s: gvfsd-cdda's synchronous `cdio_paranoia_read()` refills paranoia's 1200-sector
>   (16 s) cache model in one ~3 s call, and Totem (reading through **gvfsd-fuse**, not giosrc)
>   runs dry. The fix is GStreamer's: a 150-sector cache model behind a meson `has_function` check
>   (laptop A/B: 19/19 → 0/0 mid-track underflows). A reviewer-found second bug, invalid track names
>   (`Track 99.wav` busy >5 min, `Track 257.wav` = track 1), became its own patch, bounded by the
>   disc's real first/last track numbers (a count-based v5.3 regressed discs numbered from above 1).
>   Filed by the operator: issues **#893**, **#894**; MRs **!368** (`98dc71a`) and **!369**
>   (`610794d`), fork `ivoitovych/gvfs`, both pipelines passed. Every version, review point and
>   test: `contributions/X1-gvfs-cdda-readahead/REVIEW-ACTIONS.md` (F1–F39, A1–A11, G1–G19,
>   H1–H73). Read back with `scripts/cd-trace/x1-check-submission.py`. **Watch for maintainer
>   comments; replies are drafted here, posted by the operator.** Follow-ups X2–X4 (GError leaks,
>   1-based numbering, ignored seek) are registered, not reported. The laptop runs 1.54.4 + both
>   patches by `dpkg-divert` (undo in STATUS); **after any gvfs package update, rebuild or remove
>   the diversion**. GNOME GitLab: a new account is "external" (no fork) until an SSH key has been on
>   it ~20 min; this machine's `root@n` key is on the operator's account. The detailed running
>   notes of 11-02 to 11-07 are at the end of `HISTORY.md`.
> - **Disk: cleanup done 11-02/03, 144 GB free.** Two runs in the work area; the first crashed
>   with no log (`tmp/cleanup/cleanup-reconcile-after-crash-20261102.md`: 141 items gone, every
>   local commit saved as patches) and broke 10 trees' git metadata (shared clones lost their
>   alternate; contents and patches survive, exact commit objects lost); the second freed 52.6 GB
>   and kept those trees (`tmp/cleanup/cleanup-executed-20261102.md`).
> - **Open, in order:** the operator closes the review round; decisions D1–D14 (the most
>   consequential: D3 the CO-23/37 route, D1/D2 CO-02 v2 and the mismatch error code, D4/D14 CO-04,
>   D5 CO-12 as an RFC, D6 one Ubuntu upload for CO-03 + CO-11a); then the follow-ups' "do" items
>   (mostly inline: regenerating patches on public bases, message edits, read-only source checks);
>   the heavier QEMU runs (F-19, F-80, F-82) after asking; the laptop tests (CO-18, CO-08, CO-32,
>   CO-15, CO-03, CO-19) on the operator's word; E3 #3's row still to be written from the journal.
>   **Added 11-07:** BT-16 watched at each boot; the red CI (green again from `8bbd04a`: `ubuntu-latest` had become 26.04, runners pinned to 24.04); X1's MRs watched for comments; X2–X4 after
>   them; BlueZ 5.88 carries our eleven commits, so the Ubuntu route for them (an SRU of the fixes
>   onto 5.72) is now a question of backporting released code.

## BRIEF hand-off block as it stood on 2026-11-14 (moved verbatim on 2026-11-23; replaced by a fresh block)

> **HAND-OFF (2026-11-14; read first; the 11-02/11-12 block is at the end of `HISTORY.md`).**
> STATUS has every submission row (nothing was sent on 11-13 or 11-14). What to send, and from
> which directory, is the "What to send" table of `contributions/README.md` (the record;
> `contributions/rd-2026-11-14.md` is the 11-14 working page: every possible contribution with its
> state when it was written, the R&D left, and the results of five groups of items; it is not
> kept current).
>
> - **The machine (read 11-14, STATUS "The investigation machine"):** Ubuntu `7.0.0-43` with the
>   **stock** btusb and `bluetooth.ko` since 11-12 22:55; the stock btusb has `13d3:3503` and the
>   boot loads the patch. **E3 is retired; CO-09 is done.** CO-03's `bluetoothd`, staged on disk on 11-13, is the running
>   daemon (read 2026-11-22; until 2026-11-23 this said "not running until bluetoothd restarts"). `hci0` kernel debug is on (BT-17's arming).
> - **What to send: the table "What to send" at the top of `contributions/README.md`** (2026-11-15)
>   names the one current directory of every package. Several were replaced on 11-14 after
>   13:23, when that day's outside review was answered (`review-fixes-20261114/`,
>   `A-review-fixes-20261114/`, `patch1-standalone-20261114/`, `send-v2-review-fixes-20261114/`,
>   `send-bt24-bt25-20261114/`, `bluez-split-20261114/`).
>   - Patch ready: CO-44, CO-38, CO-43 E, A and BT-24/25, CO-04, CO-22, CO-21, CO-20 patch 1,
>     CO-39, CO-41; CO-35, CO-05 + CO-26, CO-12, CO-23 and CO-37 with operator decisions open.
>   - Send commands and a checked dry run exist only for CO-44 and CO-43 E; for the others they
>     are to be made before the send.
>   - **Not ready:** CO-02 v2. Its sleeping 2/2 deadlocks with debug delays (3 of 3, 11-15); the
>     candidate is the non-sleeping 2/2 in `review-fixes-20261115/`. Checkpatch, the bot's CI
>     and the send commands are still to do; the cover for the two-patch candidate was rewritten on
>     2026-11-16 (`contributions/CO-02-sco-connect-reuses-closing-link/review-fixes-20261115/msg/cover-alt.txt`;
>     it marks the l2cap-tester and the laptop as not run; corrected 2026-11-16).
>   - **Held:** CO-43 B2 and D v2 (D v2 breaks the system-resume rebind).
>   - **Packages made since 11-13 carry no Signed-off-by**; the operator adds his own; the author
>     line is his real name and address. Nothing sent.
> - **One document for outside reviewers holds all twelve kernel items verbatim:**
>   `reviews/2026-11-14T0300Z-kernel-patches-ready-to-send-for-outside-review.md`, built by
>   `scripts/kernel-review-pack/build.py` (rerun it after any package changes; it embeds the files
>   by path with their SHA-256). The operator shares it with the reviewers.
> - **Ubuntu:** one `bluez 5.72-0ubuntu5.9` for CO-03, CO-11a, CO-37's backports and CO-40
>   (`contributions/ubuntu-bluez-5.72-0ubuntu5.9-bundle/`), built and tested, not filed. **Not the
>   build staged on this machine:** the staged `5.72-0ubuntu5.9~co03.1` carries the BT-7 fixes; the
>   bundle's own `5.72-0ubuntu5.9` is a different build without them (read from the `.deb`,
>   2026-11-16). Found with
>   it: CO-11a's resolute/stonking debdiff versions are now taken by unrelated proposed uploads;
>   its tenacious debdiff is obsolete (5.88-1); CVE-2026-105460 (btmon) not yet checked on 5.72.
> - **New findings 11-14:** a lockdep cycle at controller unregister on the bluetooth-next tip
>   (`cmd_sync_work_lock` vs `unregister_lock` via `mesh_next()`), 2 of 35 boots, none with CO-04;
>   **CO-14 confirmed**: every mesh send pending at controller removal leaks (kmemleak, 86 objects
>   in 10 boots, with and without CO-04), and a fix in `mgmt_index_removed()` takes it to 0 (the
>   regression runs were still going on 11-14).
> - **Five groups of items were open at 11-14** (their directories in the work area were deleted
>   11-14 after their results were ported, see below; state as of 11-16 in brackets): 1 CO-14
>   (the fix's mgmt-tester runs, the hung-controller lockdep case); 2 CO-30 (the deferred-connect RFC on
>   v2; not re-tested on the non-sleeping 2/2); 3 CO-38's BlueZ TestFunctional failures (shown on
>   11-16 to be a flake: patched failed 2 of 8 runs, base 1 of 7), then CO-12's
>   clamp-or-design package; 4 CO-41 and CO-39 (their packages were made on 11-14, nothing
>   sent); 5 the btmon CVE and CO-11a's renumbered debdiffs. Their results were leads until checked on copy.
> - **Porting results into the repository (learned 11-14, five failed pushes):** run
>   `tmp/port-check/check.sh <dir>` (a machine-local script, not in a clone: executable bits, the suite's timeout spelling), then
>   `git add -A` and `devtools/repo-scan` before `devtools/save`. Leave in the work area: tester
>   and bot harness logs (emulated controllers' addresses), saved lore/patchwork pages and other
>   people's packaging (their addresses, third-party text), kernel images and binaries, scripts that
>   wait on session-temporary paths. Placeholder addresses (`@example.invalid`) become the
>   operator's real one in authored files and `example.com` in throwaway identities.
> - **CI:** green on every push since `2a3f253` (11-14); two red runs that day were ported
>   scripts without the executable bit and with a non-canonical timeout grep. **Not true after
>   11-14:** `HISTORY.md`'s chapters of 11-15 and 11-16 record red runs on both days; read CI
>   with `devtools/ci`, not from this line (corrected 2026-11-16).
> - **After this block was written (11-15 and 11-16; the detail is in `HISTORY.md`):** the
>   whole-project review of 11-15 and its two rechecks, with the fixes they asked for; CO-46, the
>   noble stable-update request for upstream's `journalctl` fix and its one-file review package
>   (`contributions/CO-46-systemd-journalctl-file-count-slowdown/`); the keeper for light mode in
>   `tools/bt-ui-capture` (it survives reboots); U21's second occurrence on 11-16 (a forgotten
>   headset paired again in Handsfree, STATUS).
> - **Open for the operator:**
>   - **Old remote branches: done 2026-11-15.** The operator deleted the 16 the test-suite
>     maintainer's 11-13 note lists (each backed up first), `ci/upstream-ci-local` among them (its
>     two commits are on `main` as the ports `8b71499` and `a56141e`). The public repository now
>     has `main`, `tests/test-suite`, `research/journalctl-file-scaling` and the whole-project
>     review's branch (`ls-remote`, 2026-11-15). `comms/2026-11-15T2130Z-from-main-branch-maintainer-to-test-suite-maintainer.md`
>     still says the deletion "remains the operator's" and quotes this file as saying the 11-13
>     note "gives no command and no count"; both were true of the text it read, neither is true
>     now, and `comms/` is append-only, so this line is the correction (2026-11-16).
>   - **The rest:** the decisions in each package's notes, and the headset session and laptop
>     tests as before (CO-03, CO-19, CO-32, CO-08, CO-15, CO-17).
>   - **Done 11-14:** the 11-13 work areas were deleted, with every result ported (STATUS,
>     Repository health).
> - **Still open from before (carried forward):** the 11-02 review round's decisions D1–D14
>   (`contributions/review-2026-11-02/followups.md`) stay the operator's; today's packages put
>   D1 (CO-02: when to post v2, and its label) and D2 (the mismatch patch's error code: -EBUSY on a
>   live link, -ECONNABORTED only when nothing holds it) and D6 (one
>   Ubuntu upload for the 5.72 fixes) in front of him as built options, not as decisions taken.
>   Watch X1's MRs !368/!369 for comments (`scripts/cd-trace/x1-check-submission.py`; none on
>   11-14) and each boot's start-up for BT-16 (third occurrence 11-13 on `-43` stock). CO-25's reply
>   v4 is still unsent.

## BRIEF hand-off block of 2026-11-26 about 00:30 UTC (moved here verbatim 2026-12-03)

> **UPDATE 2026-11-26, about 00:30 UTC (its heading said 01:30 UTC, which was local time; supersedes everything
> below where they differ).**
> - **Sent:** CO-25's reply to Zijun Hu (Qualcomm), v9, by the operator from his own terminal, 2026-11-24 05:33
>   +0100. Message-ID `<20261124043440.1206949-1-yaroslav.voytovych@gmail.com>`; on lore, body byte-identical. No
>   answer yet. v1–v8 are superseded. That reply's history: the first report never said plainly what was asked
>   or why; v6 rewrote it around that; then three review rounds removed overclaims (the rampatch called the fix,
>   the 74 links all on the upstream entry, a false concession that QCA9377 has no Bluetooth firmware:
>   linux-firmware `619d33958d72` has the serial pair).
> - **CO-38, ready to send, waiting only for the operator's send:**
>   - the kernel patch, signed by the operator, with `Fixes: b338d91703fa` and `Cc: stable`. checkpatch `--strict`
>     with the sign-off check gives 0/0/0, and the patch-id is `a15c80fa` (the code is unchanged since 11-14);
>   - the messages were polished through two outside rounds: 5 reviewers on 11-24, and a clean, extended round of
>     reviewers 1, 2, 3, 6 and 7 on 11-25/26, all with "no defect in either diff";
>   - the record is `reviews/2026-11-25T1030Z-co38-clean-review-findings-and-checks.md`;
>   - the latest recheck request is `reviews/2026-11-26T0100Z-co38-recheck-final.md`, at `c2f6914`.
> - **CO-38 on the laptop:** reproduced with the stock 7.0.0-43, with no build and no reboot
>   (`contributions/CO-38-read-adv-features-hidden-instances/laptop-20261125/`). The patched kernel on the laptop
>   is still to do. The operator wants it; it needs `bluetooth.ko` for 7.0.0-43 in `updates/` and a cold boot.
> - **CO-38 recipients (`send-20261123/recipients.txt`):**
>   - To linux-bluetooth; Cc Marcel Holtmann, Luiz Augusto von Dentz, and Brian Gix at his gmail address (author of
>     the commit in `Fixes:`, the operator's decision); stable comes from the trailer;
>   - **linux-kernel is the operator's open choice.** Register R-7 measured it: the documented default, copied by
>     73% of non-maintainer patches, never by the maintainers, no effect on being applied. Recommended: copy it;
>   - the send command is in the last hand-over and in `recipients.txt`.
> - **The CO-38 BlueZ test:** it has a placeholder for the kernel lore link below `---`. Reviewers 2 and 3
>   recommend sending it once the kernel fix is in bluetooth-next (precedent `923d95d0c2fb`). The operator's
>   call.
> - **CO-43 1/3** was tested alone on all seven stable lines (7.3.6 to 5.10.275): every leak case leaks on base and
>   none with it, and the matrix is identical. `Cc: stable` was added (`series-20261123/evidence-stable-20261124/`).
> - **All seven kernel bodies** (CO-38, CO-44, CO-43 1/3–3/3, CO-26 A/B) now say how the bug was found and which
>   test-only kernel change reproduced it (register M-6). The `[PATCH bluetooth]` tag is not used on this list.
> - **New register entries:**
>   - R-6: no rule spaces independent first postings; our convention is one kernel thread a day;
>   - M-6: the reproduction method goes in the body;
>   - R-7: the linux-kernel measurement.
> - **New issues:**
>   - BT-26 and BT-27: 6.1.193 KASAN use-after-frees;
>   - BT-28: a 6.12.119 iso hang;
>   - BT-29: an ISO broadcast BIS number with no range check, from source, unverified.
> - **Lessons, all in memory:**
>   - stop any backgrounded command the moment it is abandoned (a forgotten `journalctl -b 0 --grep` ran 2 h 40 at
>     100%: CO-46's slowdown);
>   - btmgmt does not work without a terminal; use `laptop-20261125/co38-laptop-repro.py`-style MGMT sockets;
>   - the `Signed-off-by` is always added by the operator himself;
>   - check new evidence claims against the code before writing them; several of my own wordings needed
>     correction this round.
> - **Next, in order:**
>   1. the operator sends CO-38;
>   2. record it, fill the BlueZ link, the BlueZ test send;
>   3. CO-22 the same day (re-read the stable queues first);
>   4. CO-44 the next day;
>   5. CO-43 series, CO-02 v2 (the bot's finding on v1; reply first is optional), CO-26 variant A;
>   6. the patched CO-38 laptop run;
>   7. 6lowpan-tester on the tips; the CO-35 backport rebase.
>

## BRIEF hand-off block of 2026-11-26 about 05:30 UTC (moved here verbatim 2026-12-05)

> **UPDATE 2026-11-26, about 05:30 UTC (supersedes everything below where they differ).**
> - **CO-38 on the laptop with the patch: done.**
>   - **Setup:** cold boot into Ubuntu `7.0.0-44` at 04:41 UTC, with CO-38's `bluetooth.ko` in `updates/`
>     (srcversion `CA64890CE90A328C6EAC1BF`) and the stock btusb.
>   - **Result:** Read Advertising Features lists the lone instance 2: `num_instances 1`, reply
>     `7ff001001f1f050102`. The stock kernel's was `…0500`, no instance. hci0 was healthy before and after.
>   - **Records:** `contributions/CO-38-read-adv-features-hidden-instances/laptop-20261125/PATCHED-RUN-20261126.md`.
>     The patch's hardware note now ends with this result (checkpatch 0/0/0, patch-id unchanged `a15c80fa`).
>   - **The module stays in `updates/` for daily use on -44**, until the operator wants the stock module back
>     (`scripts/module-updates.sh --krel 7.0.0-44-generic remove`, then a reboot).
> - **CO-38 recipients: linux-kernel is NOT copied** in `recipients.txt` since 01:24 UTC (`f667c3b`).
>   - **Why:** mainline `3a198413bb71` (2026-11-13, in v7.4-rc4) makes it "a list of last resort" again;
>     bluetooth-next's copy still has the old "by default" text. R-7 is marked superseded.
>   - **Whose call:** proposed from the documentation; **decided by the operator on 2026-11-26** ("please
>     don't": follow what the maintainers ask). The line "operator's open choice… Recommended: copy it" below is
>     superseded.
> - **CO-38 suite gaps, closing now** (operator, 11-26: the full suites before and after, as the standard asks):
>   - **New bluetooth-next tip `f57f78086ab5` (base and +CO-38):** all 11 CI testers, 6lowpan included. Done:
>     only CO-38's case changes.
>   - **6lowpan-tester on the 7 tips of 11-23:** done, 9/9 on both sides everywhere.
>   - **The cases cut off by the hangs, one by one:** l2cap on 6.18, 6.12 and 6.6; iso on 6.12. Done: every
>     verdict identical with and without the patch.
>   - **The bot's checks:** the kernel patch on the new tip, the BlueZ test on master `79162c108911`. Done: all
>     PASS, both sides.
>   - **Records:** `contributions/CO-38-read-adv-features-hidden-instances/send-20261123/evidence/gaps-20261126/`. The
>     patch's testing notes are updated (patch-id unchanged). The recheck request is
>     `reviews/2026-11-26T0800Z-co38-recheck-after-hardware.md`.
>   - **Scripts and logs:** scripts in `tmp/kernel-queue-20261126/`; logs in the machine-local `kernel-queue-20261123`
>     work area, `tips3/`.
> - **Housekeeping (operator, 11-26):** free space went from 29 to 72 GB, by deleting the verified journal-scaling
>   data (decision E1), build trees and three Docker images.
>   - **Next:** the remaining old work areas, once their unique work is saved privately.
>   - **New standing rule:** every task cleans its own work area at the end (private memory, housekeeping policy).
> - **Next:**
>   1. the gap results into the patch notes;
>   2. regenerate the recheck document; the one recheck round;
>   3. the operator confirms linux-kernel and sends.
>   The order "Next, in order" below put the laptop run 6th; the operator moved it first.
>

## BRIEF hand-off blocks of 2026-11-26, 16:30 to 22:40 UTC (moved here verbatim 2026-12-13)

> **UPDATE 2026-11-26, 22:40 UTC (supersedes everything below where they differ).**
> - **CO-38's BlueZ test SENT** 23:36:10 +0100 by the operator, server 250, to linux-bluetooth
>   (`<20261126223610.1073605-1-yaroslav.voytovych@gmail.com>`; STATUS row). The rule changed today: a companion
>   BlueZ test goes now, as its own mail naming the kernel fix, and when to apply it is the maintainer's call.
>   - **Why:** the maintainer's own practice; BlueZ's `make check` excludes kernel testers.
>   - **Record:** `reviews/2026-11-23T0540Z-bluez-test-with-kernel-fix-practice.md`, addendum, and
>     `reviews/2026-11-26T2215Z-…`.
> - **CO-38's kernel patch:** the CI's 15 checks all passed; no maintainer reply yet.
>
> **UPDATE 2026-11-26, 20:00 UTC (supersedes everything below where they differ).** An outside audit of every
> submission (the operator's mail and GitHub, three reviewers) found replies that the records had missed:
> - **gvfs !368 MERGED today** (`cb179822b576`, Ondrej Holy; read on GNOME's GitHub mirror).
> - **gvfs !369 reviewed today, four changes requested** (as three reviewers quote the notification; GitLab
>   refuses this machine). **Next task.**
> - **CO-25: Zijun Hu answered** at 00:51 UTC (read on lore). The Rome 3.2 rampatch and NVM are **not** the
>   intended QCA9377 firmware. He will try to upstream QCA9377 BTUSB firmware, and the current files may be used as
>   a workaround.
>   - BT-1's fix stands as measured.
>   - BRIEF §0's "loads the QCA rampatch and NVM" is now known to be Qualcomm's workaround, not its intended
>     firmware.
>   - Next: a short acknowledgement (the operator's word); **CO-22 held** until reassessed.
> - **Not in this project's registers:** the Filelight Noble SRU (LP #2084169) has been "Triaged" since 10-18, with
>   no assignee (Launchpad API). It lives in its own repository.
> - **Unchanged:** CO-02 needs a v2, not a resend; CO-38 needs nothing yet. The Tenstorrent history is out of scope
>   (the operator).
> - **Order now:** !369, then the CO-25 acknowledgement, then CO-02 v2 / CO-44.
>
> **UPDATE 2026-11-26, 16:30 UTC (supersedes everything below where they differ).**
> - **CO-38 SENT** by the operator, 2026-11-26 17:19:33 +0100, server 250.
>   - **Recipients:** linux-bluetooth; Marcel Holtmann, Luiz Augusto von Dentz, Brian Gix, and stable from the
>     trailer; not linux-kernel.
>   - **Message-ID** `<20261126161933.923041-1-yaroslav.voytovych@gmail.com>`. On lore, the body byte-identical.
>     Recorded in the STATUS row and `docs/sent-mails.tsv`.
>   - **Before the send:** five outside reviewers said "send" on the final text, after two small precision edits
>     and a rewrap (`reviews/2026-11-26T1600Z-co38-recheck-findings-and-checks.md`).
> - **Next for CO-38:**
>   - watch for replies;
>   - the BlueZ test (lore link filled) goes once the fix is in bluetooth-next, with its notes rewritten then and
>     its own dry run.
> - **Next in the queue** (one independent kernel thread a day): CO-22 could share today; then CO-44, CO-43, CO-02
>   v2, CO-26 (see the 11-23 night update below).
