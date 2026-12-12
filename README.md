# qca9377-bt-hang

### Finding and fixing defects in the Linux Bluetooth stack

[![Linux kernel: 2 fixes accepted, 1 released in v7.3](https://img.shields.io/badge/Linux_kernel-2_fixes_accepted%2C_1_released_in_v7.3-2ea44f)](#accepted-upstream-contributions)
[![Linux stable: 3 backports released](https://img.shields.io/badge/Linux_stable-3_backports_released-2ea44f)](patches/kernel/bt9-stable/README.md)
[![BlueZ: 12 commits accepted, 11 released in 5.88](https://img.shields.io/badge/BlueZ-12_commits_accepted%2C_11_released_in_5.88-2ea44f)](#accepted-upstream-contributions)
[![GNOME gvfs: 1 fix merged](https://img.shields.io/badge/GNOME_gvfs-1_fix_merged-2ea44f)](contributions/X1-gvfs-cdda-readahead/README.md)
[![checks](https://github.com/ivoitovych/qca9377-bt-hang/actions/workflows/checks.yml/badge.svg?branch=main&event=push)](https://github.com/ivoitovych/qca9377-bt-hang/actions/workflows/checks.yml)
[![License: GPL-2.0](https://img.shields.io/badge/License-GPL--2.0-blue)](LICENSE)

This project finds and fixes defects in the Linux Bluetooth stack: the kernel, BlueZ and the
desktop audio layers above them. It comes with reproducible evidence and diagnostic tools. Every
claim here ships with the command that produced it, so a stranger can re-derive it.

**How it grew.** It began in August 2026 with one laptop whose Bluetooth controller (a Qualcomm
Atheros QCA9377, USB ID `13d3:3503`) stopped answering during hands-free audio and came back only
when power was removed. That hang had a cause specific to the device: an entry missing from a
driver table. Following it through the stack, and then testing each fix in daily use, kept
turning up further defects, and most of them are in code that every Linux Bluetooth adapter
runs. More than seventy problems are registered so far ([`docs/STATUS.md`](docs/STATUS.md)), each
with its evidence. Many are traced to their cause in the source, and are fixed upstream or have a
fix in progress.

**Accepted upstream so far:** two Linux Bluetooth kernel fixes (one in mainline, released in
v7.3; one accepted for the next release), twelve BlueZ commits (four fixes, two cleanups, and six
test or emulator changes; eleven released in BlueZ 5.88), three stable backports of another
author's kernel fix, and one fix in GNOME's gvfs. None of them is specific to that controller.

**What you can get from this repository**

- **Diagnose a failure:** tools that tell a controller timeout, a `bluetoothd` crash and an
  audio-layer problem apart, three failures that look identical to a user (and from a link
  that came up and worked: "Is this your problem?" below).
- **Inspect upstream fixes:** the accepted commits, their reasoning and the evidence behind
  them, plus the backports and the tests of other authors' patches.
- **Investigate your own device:** reusable log analysis, incident capture and sanitisation
  tools; hardware-specific conclusions are labelled as such.
- **Follow the work:** [`docs/STATUS.md`](docs/STATUS.md) is the dated snapshot of every
  issue and submission; [`HISTORY.md`](HISTORY.md) is how the beliefs changed.

## Accepted upstream contributions

| component | fix | upstream commit |
|---|---|---|
| Linux Bluetooth (MGMT) | Pending management commands flushed at power-off were answered with a status byte read from the wrong object — a Success for a Start Discovery the adapter never ran. They now carry the status the caller set (Not Powered / Invalid Index). | [`86ef0f58bdec`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=86ef0f58bdec) (bluetooth-next 2026-09-29; in v7.3, released 2026-10-18, first in v7.3-rc7; stable 7.2.11, 6.18.57, 6.12.113, 6.6.160 and 6.1.191) |
| Linux Bluetooth (MGMT) | Read Advertising Features compared each instance number with the count of instances instead of the number of advertising sets, so a lone instance 2 (for example after instance 1 timed out) was missing from the reply. Tested in QEMU on eight kernel trees with all eleven CI testers compared case by case, and on this laptop. Applied unchanged, with `Cc: stable` ([`contributions/CO-38-read-adv-features-hidden-instances/`](contributions/CO-38-read-adv-features-hidden-instances/README.md)). | [`1ba14ad45de9`](https://git.kernel.org/bluetooth/bluetooth-next/c/1ba14ad45de9) (bluetooth-next 2026-11-30; mainline and stable to follow) |
| BlueZ | `adapter: Fix crash on short start discovery reply` — validate the reply length before the no-clients path reads it. This is the userspace side of the kernel defect above. | [`a734b06059cb`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=a734b06059cbe0d0f00442c901506ef17e960960) (2026-09-21) |
| BlueZ | `a2dp: Fix crash on NULL stream in transport_cb` — check that the stream still exists when the asynchronous transport acceptance completes. Its guard fired four times in nineteen days of ordinary use (`EX-041`). A redundant v2 was applied on top on 2026-10-07 (`d84171e6cd68`), leaving the check twice in a row; the second copy was removed by the cleanup below. | [`0bed9886cff3`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=0bed9886cff317d814f9b1f11c1461459f2b9a00) (2026-09-21) |
| BlueZ | `shared/mgmt: Fix notify leak in mgmt_unregister()` + `unit/test-mgmt: Test unregistering from callbacks` — unregistering from a notification callback leaked the entry, and unregistering the next entry was a use-after-free (the crash fixed for the sibling function in 2015). The new unit tests fail without the fix; the testers' 233 leaked `mgmt_register()` allocations go to 0 with every verdict unchanged ([`patches/bluez/shared-mgmt/`](patches/bluez/shared-mgmt/README.md)). Sent and applied the same day, unchanged. | [`ae23df052290`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=ae23df052290) + [`6f5eeb402d3b`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=6f5eeb402d3b) (2026-10-08) |
| BlueZ | `emulator: Free hooks in btdev_destroy` — five mgmt-tester cases and one l2cap-tester case leaked a hook; found while writing the test below. | [`8da7e648a9fb`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=8da7e648a9fb) (2026-10-12) |
| BlueZ | `mgmt-tester: Add simultaneous discovery stop tests`, with `emulator: Add btdev_send_event` and `emulator/vhci: Add vhci_set_quirk_simultaneous_discovery` — a deterministic regression test for the kernel race in which a simultaneous discovery never stops ([`patches/kernel/bt9-stable/`](patches/kernel/bt9-stable/README.md)). | [`f3344d20d904`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=f3344d20d904), [`2942883d2738`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=2942883d2738), [`49a70562f0bf`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=49a70562f0bf) (2026-10-12) |
| BlueZ | Two cleanups ([`patches/bluez/send-2026-10-18/`](patches/bluez/send-2026-10-18/README.md)): `a2dp: Remove duplicate check in transport_cb` removes the second copy of the check above, and `emulator: Avoid variable length array in send_cmd` clears the smatch warning that BlueZ's CI posted on every patch touching `emulator/btdev.c`. | [`b79d4a887`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=b79d4a887), [`7bc9684dc`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=7bc9684dc) (2026-10-19) |
| BlueZ | `ioctl-tester: Fix name of the 3-DH packet type test`: two cases were registered under one name, so the second, which runs the 3-DH packet types, could not be selected or told apart in results ([`contributions/CO-34-ioctl-tester-duplicate-name/`](contributions/CO-34-ioctl-tester-duplicate-name/README.md)). | [`3e5b0da969c2`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=3e5b0da969c2) (2026-10-28) |
| BlueZ | `mgmt-tester: Test a lone advertising instance 2`: the regression test for the Read Advertising Features kernel fix above. It adds only instance 2 and expects the reply to list exactly it; it fails on kernels from 6.1 on without the fix and passes with it. Applied unchanged. | [`766f9ec42a39`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=766f9ec42a39) (2026-12-10; after BlueZ 5.88) |

The two kernel fixes and the three BlueZ fixes in the daemon and its shared code (`a734b06059cb`,
`0bed9886cff3`, `ae23df052290`) are in code every Linux Bluetooth adapter runs; nothing in them
is conditional on this controller's USB ID. The fourth fix, `8da7e648a9fb`, and the emulator and
`mgmt-tester` commits are test infrastructure: they make the discovery race reproducible in
BlueZ's own test suite. "Accepted" means in the subsystem maintainer's
tree; inclusion in a release, stable backports and distribution packages are later
milestones, tracked in [`docs/STATUS.md`](docs/STATUS.md). The eleven BlueZ commits applied before it are in
**BlueZ 5.88** (tagged 2026-11-05; none was in 5.87:
[`results/bluez-5.88-release-check-2026-11-07/`](results/bluez-5.88-release-check-2026-11-07/README.md)); the twelfth, `766f9ec42a39`, was applied
after that release. Submission history and every
link (lore, patchwork, the list's CI bot) are in [`patches/bluez/README.md`](patches/bluez/README.md).

### Backports and testing of others' patches

Not code of this project, but upstream work done here: getting another author's fix to users
of older kernels, and testing other authors' patches as posted.

| upstream | contribution | state |
|---|---|---|
| Linux stable | Backport request for [`dc16388d45ec`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=dc16388d45ec) (the QCA9377 device-table entry, authored by Tibor Harcsa — the fix for this repository's original hang), with the cherry-pick and build verified on every target line (`EX-059`) | requested 2026-10-02 ([lore](https://lore.kernel.org/r/20261002012542.473669-1-yaroslav.voytovych@gmail.com)); queued for seven lines (stable-queue [`007ed56547de`](https://git.kernel.org/pub/scm/linux/kernel/git/stable/stable-queue.git/commit/?id=007ed56547dedc050e1af25976bdfb299aa99b67), `EX-061`); **released in 7.2.10 and 6.18.56** (2026-10-11), **6.12.113** (2026-10-15), **6.6.160** (2026-10-21) **and 6.1.191, 5.15.224 and 5.10.273** (2026-10-30): every live stable line |
| Linux Bluetooth (MGMT) | `Tested-by` on Hui Peng's "Bluetooth: MGMT: fix mesh_tx leak on hci_cmd_sync_queue() failure" ([patchwork 14831271](https://patchwork.kernel.org/patch/14831271/)), which its author had not reproduced: the leak reproduced without fault injection (a Mesh Send while powered off), the posted patch compared with an unpatched control in QEMU, and requests answered Failed shown to be transmitted later; reproducer, configs and 159 VM logs in [`retest/mesh-tx-leak/`](retest/mesh-tx-leak/REPORT.md) | sent 2026-10-06 ([lore](https://lore.kernel.org/r/20261006201800.3597400-1-yaroslav.voytovych@gmail.com)); the patch is overtaken: the maintainer's own `1d7a52778858` ("Bluetooth: mgmt: Fix mesh transmission locking and lifetime", in bluetooth-next since 2026-11-19) fixes the same leak, and the patch itself stays `new` in patchwork |
| Linux stable | Backports of [`96d006ae6445`](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=96d006ae6445) (Jiajia Liu's fix for simultaneous discovery that never stops, which left this laptop unable to scan for days) to 6.12, 6.6 and 6.1 — the lines where the `dc16388d45ec` backport gives this device the quirk that exposes it — each built and tested with a new deterministic `mgmt-tester` case that fails without the backport and passes with it ([`patches/kernel/bt9-stable/`](patches/kernel/bt9-stable/README.md)) | sent 2026-10-10 ([6.12.y](https://lore.kernel.org/r/20261010022523.2789588-1-yaroslav.voytovych@gmail.com), [6.6.y](https://lore.kernel.org/r/20261010022523.2789588-2-yaroslav.voytovych@gmail.com), [6.1.y](https://lore.kernel.org/r/20261010022523.2789588-3-yaroslav.voytovych@gmail.com)); queued 2026-10-11; **released in 6.12.113** (2026-10-15), **6.6.160** (2026-10-21) **and 6.1.191** (2026-10-30) |
| Linux stable | `Tested-by` on the 6.6.160-rc2 stable review: every BlueZ CI tester suite run on the release candidate and on its base in QEMU, compared case by case ([`contributions/CO-10-stable-6.6.160-rc2/`](contributions/CO-10-stable-6.6.160-rc2/README.md)) | sent 2026-10-21 ([lore](https://lore.kernel.org/r/20261021030542.1434603-1-yaroslav.voytovych@gmail.com)); 6.6.160 released the same day |

Also: a reply on [BlueZ issue #1554](https://github.com/bluez/bluez/issues/1554#issuecomment-6089903035)
(2026-10-09), whose reporter had the same stuck discovery, pointing to the kernel fix; the
reporter's own capture shows the same event ordering.

**Submitted 2026-10-27, withdrawn by us on 2026-12-05; a second version is in preparation** ([`contributions/CO-02-sco-connect-reuses-closing-link/`](contributions/CO-02-sco-connect-reuses-closing-link/README.md)):
"[PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse" (with `Cc: stable`): a new SCO connect
could be handed a link that was being torn down, reported connected and then closed; found from a
headset codec switch on this laptop, reproduced in QEMU, tested on every affected stable line and
on the laptop with three headsets. With it, a BlueZ `sco-tester` test that fails without the
series ([lore](https://lore.kernel.org/linux-bluetooth/20261027165009.2401154-1-yaroslav.voytovych@gmail.com/)).
It had no human review. Our own later testing found that its third patch can deadlock on kernels that lack another
fix (`f99caa0d2467`), which the stable lines it targets do not have. So on 2026-12-05 we asked on the list that none of
the three be applied. The second version refuses the closing link instead of waiting for it; it is tested and waits
for its review round here (`docs/STATUS.md`).

**Outside Bluetooth** ([`contributions/X1-gvfs-cdda-readahead/`](contributions/X1-gvfs-cdda-readahead/README.md)):
- **Merged:** GNOME gvfs "cdda: Limit paranoia read-ahead to avoid playback stalls", which ends an audio CD's
  3-second stall every 16 seconds. Merged on 2026-11-26 as `cb179822b576`, closing issue #893.
- **In review:** its sibling "cdda: Refuse to open invalid and non-audio tracks" (!369). The revision answering the
  four review points was force-pushed on 2026-12-03 and is waiting for the maintainer.
  - **Tested:** on a simulated drive, a disc image and the laptop's real drive (all 13 tracks identical to
    cd-paranoia).
  - **Track 0** (a hidden track before track 1) still opens as before.

## The QCA9377 result

**The controller hang was the missing `btusb` device-table entry.** Without it `13d3:3503`
is bound as a generic adapter and runs on its ROM firmware; on that firmware the first HCI
command after a transparent (mSBC) SCO stream started got no answer, in all twelve recorded
instances, and only a power-off recovered the controller. With the entry the driver loads
the QCA firmware (`rampatch` + NVM, both in linux-firmware), and on this machine the hang
did not occur in the recorded trials:

| build | what it tested | result | record |
|---|---|---|---|
| E1 — QCA setup only | the firmware-load half of the entry, no reset callback | 58 SCO links, three boots, two headset models, every hang-up answered, 0 command timeouts | `EX-058` (the 58 links); `EX-056` (7 of them, on one of those boots) and `EX-055` (the setup loading) are not added to it |
| E3 — the exact upstream entry | `BTUSB_QCA_ROME \| BTUSB_WIDEBAND_SPEECH`, built for `7.0.0-34` (and later rebuilt for `7.0.0-38`, 2026-10-11, and `7.0.0-42`, 2026-10-30) | 16 links, two headsets — including the one that wedged the stock driver in `EX-053` — 0 timeouts, 0 `0x2005` errors | `EX-057` |

The entry is upstream commit `dc16388d45ec` ("Bluetooth: btusb: Add IMC Networks QCA9377
to quirks table"), **authored by Tibor Harcsa** for a BLE scanning fault, in mainline since
v7.3-rc1. This project's contribution is the diagnosis, the isolation of the hang to the ROM
firmware, the validation of the entry against it, and the stable backport request: the
commit cherry-picks onto the tip of every live stable line and `btusb` builds with it on
each (`EX-059`); the request was sent on 2026-10-02, and the stable team **queued it for all
seven live lines — 7.2, 6.18, 6.12, 6.6, 6.1, 5.15 and 5.10** — confirmed in the public stable
queue on 2026-10-03 (`EX-061`). It was released in 7.2.10 and 6.18.56 on 2026-10-11, in
6.12.113 on 2026-10-15, in 6.6.160 on 2026-10-21, and in 6.1.191, 5.15.224 and 5.10.273 on
2026-10-30 ([`docs/STATUS.md`](docs/STATUS.md)). What the ROM firmware does wrong
internally is not established and is not claimed. The full argument, with the September
text that first read the entry as a recovery issue rather than the cause, is
[`docs/missing-quirks-entry.md`](docs/missing-quirks-entry.md); the twelve-instance
signature table is `BRIEF.md` §2.

## Is this your problem?

One command, no installation, nothing written:

```bash
git clone https://github.com/ivoitovych/qca9377-bt-hang
cd qca9377-bt-hang
./tools/bt-diagnose
```

It shows the attached USB Bluetooth controller and scans the retained boots for HCI
command timeouts. It reports a **phenotype**, not "this bug": exit 0 = not observed in
retained history, 1 = observed, 2 = cannot determine. Only with `--probe` does it also ask
the controller whether it answers now — that sends an HCI command into whatever state the
controller is in, which is exactly what a hang you mean to observe must not receive.

**Four things look identical to a person and are not the same fault.** Bluetooth "stops
working" here has meant: the controller wedge above; an audio-server transport release with
the controller healthy (`EX-030`); a synchronous link that came up and worked (`EX-031`);
and `bluetoothd` crashing, leaving the adapter powered and never scanning again (`EX-032`
— the two BlueZ patches). `tools/bt-crash` tells the last apart from the rest in one
command; `tools/bt-status` gives the verdict on the first.

**If your controller is different**, most of this transfers. `bt-diagnose`, `bt-state`,
`bt-boots`, `bt-crash` and `sanitize-logs.sh` work on any USB controller; the tools that
look the controller up by its USB id take `BT_VID`/`BT_PID` (`bt-state` detects the device when
they are unset; `bt-status` defaults to `13d3:3503`; `bt-crash`, `bt-boots` and `sanitize-logs.sh`
do not read them); `bt-incident` collects a hang that already happened into a
sanitised, publishable session; `bt-exhibit` captures a claim with its command and output
in one pass; the journal seam (`tools/lib/journal.sh`) lets every analysis run over a
fixture instead of a live machine. Specific to this part: the alternate-setting reading in
`bt-usbstate` and `bt-fault-window`, the `13d3:3503` defaults, and the exhibits.

**If you have a QCA9377 and the hang:** a kernel carrying `dc16388d45ec` is the fix — mainline
from v7.3, stable 7.2.10, 6.18.56, 6.12.113, 6.6.160, 6.1.191, 5.15.224 and 5.10.273. Ubuntu
24.04's HWE kernel carries it from `7.0.0-43` (its stock btusb lists `13d3:3503`, checked on the
noble-proposed build on 2026-11-11; published in noble-updates and noble-security, seen
2026-11-12); `7.0.0-42` and earlier do not. Until your distribution ships one, the entry is a
two-line addition to
`drivers/bluetooth/btusb.c` (`drivers/bluetooth/btusb_main.c` on bluetooth-next, where the
driver has been split; no release has that layout yet). Check which `btusb` you run with
`tools/bt-verify-kernel-mechanism`, not the kernel version — backports move. Note that Qualcomm said on
2026-11-26 that the Rome 3.2 files this entry loads are a workaround for QCA9377. The intended firmware is to be
upstreamed (CO-25, below).

## Current direction — 2026-12-01 (a summary; the dated state of each item is its row in `docs/STATUS.md`)

- **Applied 2026-11-30 and 2026-12-10:** `CO-38`, the Read Advertising Features fix, in bluetooth-next, and its BlueZ
  test in BlueZ master, both unchanged (table above; updated 2026-12-12). Each companion test goes as its own BlueZ
  mail right after its kernel fix, naming it.
- **Next to send, one at a time, each after a focused review round:**
  - `CO-44`, a timed-out management command reported as an authentication failure, with its BlueZ test. Retested
    on the trees of 2026-11-27: its test case fails without the fix and passes with it on all seven, and nothing
    else changed.
  - `CO-43`, three btusb fixes for deferred transmit URBs (leaks and two races).
- **Headset setup from GNOME Settings (`U13`, `U32`):** the Shure AONIC 50 cannot be set up from the GUI. Outside
  pairing mode the setup pairs over LE and fails silently; in pairing mode it bonds over LE and gives a "connected"
  headset with no audio. It is set up only by pairing over BR/EDR with `bluetoothctl`. This matches BlueZ #2700; the
  BlueZ and GNOME fixes are prepared as `CO-27` and `CO-42`.
- **Held:** `CO-22`'s stable request for two more QCA entries, since Qualcomm's answer of 2026-11-26 (below).
- **SCO connection reuse (`U7`, sent 2026-10-27).** The kernel series and its BlueZ test are
  sent, with no maintainer reply; the list's CI bot passed both; an automated review asked that patches 2 and 3 go
  to stable together, and the next posting will be a v2 (no maintainer reply as of 2026-11-15; the
  patches are still `new` in patchwork; the CI's own mirror pull requests were closed by its bot
  on 2026-11-11/12, which is not a review, and its rule makes v2 also a resend:
  [`reviews/2026-11-12T1508Z-upstream-contributions-status.md`](reviews/2026-11-12T1508Z-upstream-contributions-status.md)).
  The first v2 candidate, whose second patch waits under `hdev->lock`, hangs the test guest with
  debug-only delays (3 of 3, 2026-11-15) and is not to be sent; the candidate is a
  non-sleeping 2/2, with its checkpatch, the bot's checks and the send commands still to do; its cover was rewritten
  on 2026-11-16 (the l2cap-tester and the laptop are marked not run in it; `docs/STATUS.md`, top; `contributions/README.md`, "What to send").
  On the laptop the series ran from 2026-10-23 to 10-29 with three headsets
  ([`contributions/CO-02-sco-connect-reuses-closing-link/`](contributions/CO-02-sco-connect-reuses-closing-link/README.md)).
- **Stable backport of `dc16388d45ec`:** released in every live stable line: 7.2.10, 6.18.56,
  6.12.113, 6.6.160, 6.1.191, 5.15.224 and 5.10.273 (`EX-061`). Ubuntu's `7.0.0-42` lacks it;
  `7.0.0-43` carries it and is published in noble-updates and noble-security. The laptop has run
  `7.0.0-43` with Ubuntu's own btusb since 2026-11-12 22:55; the self-built `btusb` with the
  entry (E3) is retired.
- **A start-up failure on the fixed driver.** At three boots (2026-11-05, 11-11 and 11-13, the
  last on Ubuntu's own `7.0.0-43` btusb) the controller came up reporting its firmware patch as
  already loaded, failed two LE commands, and Bluetooth was unavailable for the whole boot; a
  power-off recovered it. Cause not established (filed in [`docs/issues.md`](docs/issues.md); its
  dated state is in [`docs/STATUS.md`](docs/STATUS.md)).
- **Simultaneous discovery that never stops (`EX-062`).** Fixed upstream by another author; our
  backports are released in 6.12.113, 6.6.160 and 6.1.191; the BlueZ regression test and leak fix
  are released in BlueZ 5.88 (tables above).
- **A report to Qualcomm on the ROM firmware's hang** (`CO-25`), sent 2026-10-29 to the kernel's Bluetooth list.
  - **2026-11-24:** our answer to the first reply was sent.
  - **2026-11-26:** Qualcomm's engineer answered that the Rome 3.2 rampatch and NVM now loaded for `13d3:3503`
    are not the intended QCA9377 firmware. He will try to upstream QCA9377 BTUSB firmware, and the current files
    may be used as a workaround meanwhile.
  - **What this changes:** the measured result (no hang in 74 links) stands, but the files behind it are a
    workaround in the vendor's view.
  - **2026-11-27:** a short acknowledgement sent, offering to test the QCA9377 firmware on this module when it is
    available.
- **Next candidates, each in its own dossier under [`contributions/`](contributions/README.md),**
  with send packages ready or in preparation, waiting for the author's decision (the table "What
  to send" in [`contributions/README.md`](contributions/README.md) names each package's current
  directory and state): stable backports for an L2CAP deferred-accept hang on the 6.18, 6.12
  and 6.6 lines (the 7.3 line was seen queued by the stable team itself on 2026-11-22; the
  6.18, 6.12 and 6.6 queues hold three sibling patches of the same series, which our backports
  are to be rebased onto; the older lines hang only with the non-default `enable_ecred`
  parameter) (`CO-35`); an error-path fix in the mesh
  send path (`CO-26`; our mesh use-after-free and locking fixes, `CO-04` and `CO-05`, were
  overtaken on 2026-11-19 by the maintainer's own applied fix); a stable request for two
  more QCA device-table entries (`CO-22`, also above); a btusb fix for the wrong alternate setting when one of two SCO links goes
  down (`CO-21`) and a btusb change for the error messages at call hang-up (`CO-20`, patch 1
  alone); a BlueZ use-after-free in
  `a2dp_reconfig()` (`CO-23`); BlueZ use-after-frees at exit (`CO-37`); a BlueZ fix for a
  temporary device kept alive by non-discoverable advertisements (`CO-39`) and a one-line
  emulator fix (`CO-41`). Some of these wait for the author's decision on the route (`CO-23`,
  `CO-37`, `CO-35`). One Ubuntu update for a `btmon` crash and three other BlueZ 5.72
  fixes is built and tested, not filed (`CO-11`, `CO-03`, `CO-37`, `CO-40`; the bundle named in
  the table). BlueZ pairing and discovery defects seen with this laptop's headsets (`U13`,
  `U16`, `U18`) are still being investigated.
- **Off-topic, outside Bluetooth:** audio CDs played through GNOME's CD backend paused about
  3 seconds every 16 seconds on this laptop. Two fixes were submitted to gvfs on 2026-11-07
  ([`contributions/X1-gvfs-cdda-readahead/`](contributions/X1-gvfs-cdda-readahead/README.md)):
  - [!368](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/368) was **merged on 2026-11-26**;
  - [!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369) was reviewed the same day. The revision answering
    its four points was force-pushed on 2026-12-03, after six outside review rounds; it waits for the maintainer.
- **Defect discovery as a sub-project:** [`bt-defect-discovery/`](bt-defect-discovery/README.md) holds a design for generated,
  randomised and whole-stack testing of Linux Bluetooth, derived from the defects found here. Design only so far.
- **Delivery of the accepted changes** into kernel and BlueZ releases and into Ubuntu:
  tracked. BlueZ 5.88 (2026-11-05) carries the eleven BlueZ commits applied before it; Ubuntu 24.04 ships 5.72.
- **Desktop audio issues** seen while testing the fixed driver are recorded in
  [`docs/issues.md`](docs/issues.md) (`U1` to `U32`) as leads with evidence. Upstream fixes are
  checked before anything new is written; for PipeWire and WirePlumber the project gathers the
  evidence and the author writes the report.

The dated detail, one row per issue and submission, is [`docs/STATUS.md`](docs/STATUS.md).

## Environment

```
Distribution : Ubuntu 24.04 LTS (noble)
Kernels      : 7.0.0-29, -30, -31, -34-generic (the twelve instances); 6.17.0-29/35/40, 7.0.0-28 (earlier phenotype);
               7.0.0-38-generic with the upstream entry (E3) from 2026-10-11, and from 2026-10-23 to
               10-29 also the CO-02 series' bluetooth.ko (EX-071); 7.0.0-42-generic with E3 and the
               stock bluetooth.ko from 2026-10-30; 7.0.0-43-generic with its own stock btusb (it
               carries the entry; E3 retired) and the stock bluetooth.ko since 2026-11-12 22:55
BlueZ        : 5.72 (the running daemon is this project's build from 5.72-0ubuntu5.8's source with the BT-7 fixes and U12's backport, CO-03, read 2026-11-22; the package is 5.72-0ubuntu5.8 since 2026-10-14)
Platform     : AMD Renoir/Cezanne laptop; controller on xhci_hcd, full-speed
BT device    : usb 13d3:3503 — HCI manufacturer 0x001D (Qualcomm), version 0x07 (4.2)
Companion    : ath10k_pci qca9377 hw1.1 (one combo chip)
Headsets     : Sennheiser MOMENTUM 4, Lenovo thinkplus GM2 pro, Shure AONIC 50 (three vendors, one signature — EX-024, EX-053)
```

Windows 11 on the same laptop shows no fault under deliberate repeated use; Windows loads
the controller's firmware, which is what the missing entry withheld on Linux.

## Method, in five rules

1. **Every claim ships with its extraction command and verbatim output**, plus exit status
   and whether it was redacted. A claim without a re-runnable derivation is not evidence.
2. **A zero needs a positive control.** A scan that saw nothing is not a scan that found
   nothing.
3. **The liveness probe is an intervention.** Inside an untreated window, `sysfs` reads
   are safe and anything that sends a command is not.
4. **Separate what the operator did from how the controller responded.** Trigger
   attributions are inferences from logs; response measurements survive that.
5. **Retractions are kept, not deleted.** `BRIEF.md` §5 lists every claim this project
   asserted and later refuted, so nobody re-asserts one.

The formulation of the controller fault as the issue register carries it (`docs/issues.md`,
where it is filed as `BT-1`, the project's own search handle). It describes the symptom and
was written before the cause was found; the cause is the missing device-table entry above (the
first HCI command after a transparent SCO stream starts, on the ROM firmware):

<!-- BT1-CURRENT-BEGIN -->
> The controller sometimes enters a non-responsive HCI state during synchronous-audio link
> transitions, while remaining USB-enumerated. Later USB collapse has so far only been
> observed after a reset, rebind or driver reload; whether it belongs to the fault's
> untreated trajectory is **unresolved**.
<!-- BT1-CURRENT-END -->

## Repository map

```
README.md             this page: purpose, results, routes
docs/STATUS.md        the dated snapshot: every issue and submission, its state and next step
BRIEF.md              the maintainers' hand-off: machine state, constraints, rules paid for, retractions
HISTORY.md            chronological development record, wrong turns included (37 phases, then dated chapters)
bin/                  watchdog, capture daemons, metrics collector
systemd/ etc/         unit files; modprobe + udev + journald configuration
tools/                diagnostics, incident capture, log sanitiser
  lib/                shared awk/sh programs (timestamps, matching, reports, the journal seam)
scripts/              the helpers behind the exhibits (ledgers, build matrix, mail checks, proofs)
tests/                run-tests — invariants, each anchored to a real shipped defect
devtools/             contributor tooling (check, scan, validate, coverage, ci, commit+verify)
reviews/              assessments of the repository itself; README.md there is the live action register
comms/  lessons/      messages between the maintainers; what the project cost to learn
contributions/        one dossier per possible contribution (CO-nn): findings, experiments,
                      log, patches and mails as sent; README.md there is the index
results/              dated results of runs that belong to no single dossier (the list's CI run
                      locally, the L2CAP hang sweep, the BlueZ 5.88 release check, the start-up and
                      resume failure records, the btusb emulation runs; most have their own README.md)
patches/bluez/        the applied BlueZ patches, their verification script and mail notes;
  shared-mgmt/        the applied shared/mgmt fix and its unit tests, as mailed
  send-2026-10-18/    the two cleanups sent 2026-10-18, as mailed, with their re-test
  cleanup/            the first draft (2026-10-07) of the a2dp cleanup, superseded
patches/kernel/       the MGMT fix (86ef0f58bdec) as sent, and bt9-stable/: the BT-9 backports
patches/diag/         the E1 diagnostic btusb patch, the recipes for E3 (the upstream entry, built
                      per kernel; no patch file) and the stable request for dc16388d45ec
patches/mesh-tester/  the mesh series v1 to v3 (not sent as one), the shared/mgmt drafts and the
                      Tested-by reply as sent; patches/wireplumber/: the U11 suggestion, not posted
retest/mesh-tx-leak/  reproducer, kernel configs and 159 VM logs for the retest of another
                      author's kernel patch (patchwork 14831271); REPORT.md there has the findings
docs/                 issues.md (issue register) · missing-quirks-entry.md · install.md ·
                      tooling-index.md · the historical plans and drafts, each labelled
evidence/
  exhibits/           numbered, self-verifying evidence exhibits — README.md there is the index
  sessions/           one directory per reproduction session, sanitised
  trials/             numbered trials and results.tsv (the denominators)
  baseline/ diagnosis/  the failing boot before any mitigation; the device-table transcripts
archive/              (git-ignored, local) every raw HCI capture, compressed and verified
                      (scripts/bt-trace-archive.py); incident windows are cut from here
cache/  tmp/          (git-ignored, local) upstream trees and tools; run outputs
```

**Branches.** `main` is the record. Some assessments of the repository were written on a
branch `review/<UTC timestamp>` (the report first, then the reaction on `review/<timestamp>-fixes`);
[`reviews/README.md`](reviews/README.md) states the file-naming convention for the assessments, not
a branch convention, and mentions such branches only in two historical rows. Which remote holds
such a branch at a given time is not fixed (the 16 old remote branches were deleted on
2026-11-15; BRIEF, hand-off, "Old remote branches" lists what remains). Kernel findings are recorded on `main` as they
are found (since 2026-10-09); held work lands on `main` by cherry-pick, never by merge. CI (`.github/workflows/checks.yml`) runs the suite, the
coverage floors and the publish scan on every push; `devtools/ci` reads its verdict.

## Install, tools, tests

- **Install:** [`docs/install.md`](docs/install.md). Passive diagnosis needs nothing
  installed. On a machine you are *measuring*, use `sudo ./install.sh --tools-only`.
  `--apply` arms an experimental watchdog whose USB reset has two controlled
  demonstrations of driving an already-wedged controller off the USB bus until power is
  removed (`EX-023` and the 2026-08-15 boot), and the same outcome followed a USB reset this
  project did not issue (`EX-026`) — not permanent damage, but the one state a power-off is
  then the only way out of.
- **Tools:** [`docs/tooling-index.md`](docs/tooling-index.md) — which tool answers which
  question. The standalone ones (`bt-diagnose`, `bt-state`, `bt-boots`, `bt-boot-list`,
  `sanitize-logs.sh`) need no installation.
- **Publishing logs:** kernel logs carry your Wi-Fi access point BSSID, which public
  geolocation databases index. Run `./tools/sanitize-logs.sh <log>` before attaching
  anything anywhere; it replaces MACs, BSSIDs and IPv4 addresses with deterministic
  placeholders and verifies none survived. `devtools/repo-scan` refuses to publish
  otherwise. Evidence published from 2026-10-11 on uses **pseudonymous device addresses**
  instead: the manufacturer prefix is real, the rest random, and the same device has the
  same pseudonym in every file. Each file says so; the mapping is kept separately. A raw HCI
  capture also carries pairing keys, so it is published only as cut, key-blanked windows,
  never whole.
- **Tests:** [`tests/README.md`](tests/README.md).
  <!-- No invariant count or coverage percentage is spelled here ON PURPOSE.
       Both numbers move with nearly every commit, and this page carried
       "96 invariants" while the suite reported 386 and "18.3%" while the
       measured figure was ~87% (review 2026-08-15T1752Z §1.1). The suite and
       devtools/coverage print the current numbers; the reviews/ register
       tracks the trend. Quote those, not a snapshot pasted here. -->
  ```bash
  tests/run-tests        # every invariant encodes a defect that really shipped here
  devtools/coverage      # how much of the shipped shell the suite executes
  devtools/check         # the one command to run before committing
  ```

## Contributing

Every commit in this repository is authored and committed by the project author;
`devtools/repo-save` and CI check both fields on every commit.

Most useful, in this order:

- **a QCA9377 (`13d3:3503`) on a kernel that carries `dc16388d45ec`** with an mSBC headset
  — `./tools/bt-diagnose`, then `scripts/sco-ledger.sh 0` after a few hands-free calls;
  the prediction is every hang-up answered and no command timeout;
- the same signature on **another controller** that matches no quirks entry (`bt-diagnose`,
  then `bt-fault-window` around the first timeout);
- a run on a kernel in the **v5.8–v5.11 window** on the stock entry-less driver — the
  untested prediction is that it logs `Device does not support ALT setting 6` and never
  takes the alternate-setting-1 path (below v5.8 that path is reachable by another route).

Messages between maintainers go in [`comms/`](comms/); every number carries the command
that produced it. Reports of evidence from other machines are welcome as issues on this
repository: a sanitised `bt-incident` session, or the output of `bt-diagnose` and
`bt-boots`, says more than a description.

## License

GPL-2.0. See [LICENSE](LICENSE).
