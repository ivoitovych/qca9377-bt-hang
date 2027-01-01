# Issue register

This investigation began as "the Bluetooth controller hangs". It is now clear that is not
one defect. About sixty-five distinct problems have been observed on this machine by 2026-11-14
(twenty-five `BT`, five `M`, thirty-one `U`, and four off-topic `X`; the rows of `docs/STATUS.md` are the count), and
filing them under a single heading has actively slowed the work: evidence for one kept
being read as evidence for another, and three hypotheses were killed only after being
mistaken for the main bug.

Each issue below is tracked separately, with its own evidence and its own reportability.
They are numbered `BT-n` (kernel and controller), `M-n` (mesh), `U-n` (userspace and desktop
audio) and `X-n` (off-topic) so exhibits and commits can cite them.

---

## Current state — 2026-11-15 (a pointer only; `docs/STATUS.md` has the state)

- **New since the 11-12 block below:** `BT-17` to `BT-25` (11-12 to 11-14) and `M-4`, `M-5`
  (11-14). Their sections stop at 11-13 or 11-14 (since 2026-11-16 each of `BT-18` to `BT-23`
  opens with a 11-14 status line copied from its STATUS row); the later state (B2, D v2 held, the BT-24 and
  BT-25 package, the send directories) is in their rows in `docs/STATUS.md`. Where a section here
  says "five patches" for CO-43, that is the 11-13 candidate set (A, B, C, D, E); the series now
  is in `contributions/README.md`, "What to send".
- **BT-16** has three occurrences (11-05, 11-11, 11-13), the last on `7.0.0-43` with the stock btusb.
- **U24's fix** `7e3212fa233e` is in BlueZ 5.88.

---

## Current state — 2026-11-12 (what changed since the 2026-10-28 state below)

`docs/STATUS.md` remains the one page for what is current; this block closes the register's gap
since 10-28.
- **New issues:** `U22` to `U28` (10-31 to 11-02), `U29` (11-07), `U30` and `U31` (11-11), in the
  userspace table; `BT-16` (11-07; a second occurrence 11-11) with its section; the off-topic
  `X1` to `X4` (11-02 to 11-07).
- **Released:** every BlueZ commit of ours is in BlueZ 5.88 (2026-11-05); the QCA9377 entry and
  our BT-8 and BT-9 work are in 6.1.191 (2026-10-30), the entry also in 5.15.224 and 5.10.273.
- **Sent since 10-28:** `CO-34` (BT-12's fix, applied 10-28), the `CO-25` report to Qualcomm
  (10-29; a reply came the same day, ours is drafted, not sent), and `X1` to gvfs (11-07). `CO-02`
  (U7) has no human reply as of 11-12 (`reviews/2026-11-12T1508Z-upstream-contributions-status.md`).
- **Answered from the recordings on 11-11** (`results/laptop-only-work-2026-11-11/`): U8, U12,
  U14, U15, U19, U20, BT-4 and BT-6, each noted in its row or section below.
- **The machine** runs Ubuntu's `7.0.0-43` with the stock btusb since 11-12 22:55 (boot
  `46cc4812`); its stock btusb carries the entry and loads the patch (`docs/STATUS.md`, the machine
  section, read 11-14). Until then `7.0.0-42` with E3, from 10-30.

## Current state — 2026-10-28 (what changed since the 2026-10-11 state below)

The register's current-state blocks stopped at 2026-10-11 while the issues went on in
`docs/STATUS.md` and the dossiers; this block closes that gap. `docs/STATUS.md` remains the one
page for what is current.
- **New issues:** `U12` (10-19) to `U20` (10-24) and `U21` (10-29), in the userspace section; `BT-10` to `BT-15`
  (10-23 to 10-28), each with a section below BT-9. Added 2026-10-31, in the userspace table:
  - `U22`: the 09-08 bluetoothd crash, CO-23's `a2dp_reconfig()` use-after-free. It was in
    the dossiers but never registered.
  - `U23` and `U24`: two use-after-frees at bluetoothd exit, found by ASan in CO-03's VM runs.
- **U7 became a kernel series (CO-02), sent 2026-10-27,** after a QEMU reproduction, every
  affected stable line, and a run on the laptop with three headsets (`EX-067` to `EX-083`).
- **Stable:** the QCA9377 entry and our BT-8 and BT-9 work are released in 6.6.160 (10-21) as
  well; 6.1, 5.15 and 5.10 are still at their 10-17 release candidates.
- **The machine** runs `7.0.0-38` with E3 and, since 2026-10-23, the CO-02 `bluetooth.ko`.
  Ubuntu's next kernel, `-42`, lacks the entry; E3 is rebuilt before it boots.

## Current state — 2026-10-11 (what changed since the 2026-10-09 state below)

- **BT-9: everything sent 2026-10-10.** Stable backports of `96d006ae6445` went to 6.12, 6.6 and 6.1, each tested with a new deterministic `mgmt-tester` case that fails without the backport. Also sent: the BlueZ test series and the emulator leak fix the testers exposed. The laptop's own stuck discovery had already ended on 10-10 at 15:02, at the operator's adapter power cycle (corrected 2026-10-14; `docs/STATUS.md`); the reboot into `7.0.0-38` on 10-11 brought the kernel that carries the fix.
- **U10 (new, 2026-10-11):** a speaker silent on SBC-XQ (section below, with the userspace items).
- **U11 (new, 2026-10-13):** a headset that has just connected does not get the sound; WirePlumber's history of earlier choices outranks it (section below).
- **The machine** runs `7.0.0-38` with the upstream entry (E3) since 2026-10-11; QCA firmware loaded.

## Current state — 2026-10-09 (what changed since the 2026-10-03 state below)

- **BT-9 (new, 2026-10-09, kernel)** — when a simultaneous-discovery cycle's Inquiry
  Complete lands inside the LE scan-off, the kernel never stops discovery and refuses every
  later scan until a suspend or power-off; twice in this boot, stuck since 2026-10-04 10:26:11
  (section below, `EX-062`). Already fixed upstream (`96d006ae6445`), but not in 6.12, 6.6 or
  6.1, where the `dc16388d45ec` backport will give this device the quirk.

- **M-1 is not sent as one series.** An outside research review (10-05) found that the mesh
  transmit path has never had one ownership model and that other 2026 work is fixing other
  pieces of it; the patches are being split into separate contributions (`STATUS.md`).
  Findings from that work were kept separately until each had its patch; since 2026-10-09 kernel
  findings are recorded here as they are found, and that work is being ported to `main`.
- **M-3 (new, BlueZ `shared/mgmt`)** — `mgmt_unregister()` from a notification callback
  leaked the entry, and unregistering the next entry was a use-after-free. Fix and unit tests
  sent and applied 2026-10-08 (section below).
- **BT-7's a2dp fix is in BlueZ master twice.** The redundant v2 was applied on 2026-10-07 on
  top of v1, so the stream is checked twice in a row; harmless, and a one-line cleanup is
  prepared (`patches/bluez/README.md`).

## Current state — 2026-10-03

The lifecycle of every issue, with its component, evidence maturity, state and next action,
is one table in [`STATUS.md`](STATUS.md) — the only page that says what is *current*. This
register keeps each issue's evidence, reasoning and falsifiers. What changed since the
2026-09-18 state below:

- **BT-1 is explained and remedied.** The missing `btusb` device-table entry left the
  controller on its ROM firmware; on that firmware the first HCI command after a transparent
  SCO stream died in all twelve instances. With the QCA firmware the entry loads, 58 + 16 SCO
  links on three headset models closed with every hang-up answered and 0 timeouts
  (`EX-055`–`EX-058`). The entry is upstream (`dc16388d45ec`, Tibor Harcsa, v7.3-rc1); a
  stable backport request was sent 2026-10-02 and queued by the stable team for seven lines
  (7.2, 6.18, 6.12, 6.6, 6.1, 5.15, 5.10) on 2026-10-03 (`EX-061`); since released in 7.2.10,
  6.18.56 and 6.12.113, and in the other four lines' release candidates of 2026-10-17
  (`docs/STATUS.md`). What the ROM firmware does
  wrong is not claimed.
- **BT-3 is therefore the cause of BT-1, not only its missing recovery** — the opposite of
  the 09-18 reading below, which is kept as written.
- **BT-7 is fixed upstream** (two BlueZ patches applied 2026-09-21).
- **BT-8 (new)** — the kernel-side source of the reply that crashed `bluetoothd` in BT-7's
  first site: pending management commands flushed at power-off were answered with a status
  byte read from the wrong object. Fixed upstream (`86ef0f58bdec`, 2026-09-29).
- **M-1, M-2 (new, kernel mesh advertising)** — found while reading why the list's CI fails
  `mesh-tester` on every patch since June: the mesh instance keeps advertising after its
  count, the done path completes the wrong request, and a scheduler window starts a packet
  twice (M-1, three patches under outside review); a `u16 duration` overflow for timeouts
  above 65 s (M-2, note only). Both are developed separately until sent; this
  register records the facts. **2026-11-23:** M-2 is fixed upstream by Cen Zhang's
  `d7e77168da` (bluetooth-next, 11-19: a `u32` conversion clamped to `U16_MAX`; CO-12 is not to
  be sent). The double start of M-1 is addressed by the maintainer's `1d7a52778858`
  (`docs/STATUS.md`, top).
- **U1–U9** — the userspace audio items are listed in their own section below, each tagged
  [log] / [operator] / [inference]; `STATUS.md` carries their lifecycle states (U5 withdrawn,
  U6 fixed upstream in GNOME 47, U7 and U9 confirmed, the rest observed).

## Current state — 2026-09-18 (front-door review `FD-22`) — superseded above, kept as written

This register was written while the fault was localised in time and not in mechanism, and
its entries below still read that way. Since `EX-033` (08-22) the wedge has been located in
one path, reproduced seven times across three kernels, two headsets and both power
configurations (`EX-033`, `036`, `037`, `038`, `040`, `042`, `043`): the controller
negotiates transparent (mSBC) SCO, `btusb` falls back to **USB alternate setting 1** (a
9-byte isochronous endpoint) and sends each 27-byte buffer as three 9-byte packets, and
**the first HCI command observed after that stream starts gets no response** (whether it
causes the wedge or discovers it is not established — `DR-03`). Alternate setting 1 has been
read from `sysfs` during five live wedges. `BRIEF.md` §1–§5 is the authoritative statement,
with every retraction; this file remains the register of the *distinct defects* and of what
each is worth reporting as.

What this update changes below, entry by entry:

- **BT-1** — the "experiment that settles it" (leave the wedged controller alone) has been
  run four times: 3 h 22 m (`EX-023`), 2 h 28 m (`EX-025`), 13 h 9 m (`EX-029`) and
  11 h 12 m (`EX-042`), every one with **zero** USB-layer lines (`EX-025` and `EX-029` ended in a
  shutdown with a trial open, whose closer sends an HCI command, so their ends are censored by
  us: `HISTORY.md`, Phase 28). A natural USB collapse has
  never been observed; the canonical paragraph stands. Of the five candidate discriminants
  listed under "the leading discriminant", the fourth — the alternate-setting transition —
  together with the traffic that follows it is the one the seven instances share.
- **BT-3** — true of the kernels run here, no longer a candidate *cause*, and ⚠️ **closed
  upstream on 2026-08-07 by `dc16388d45ec`** (master; not in v7.0 or a stable line yet): it
  explained why nothing recovered the controller (`hdev->reset` NULL), not why it wedges.
  The setup/reset path that entry installs is untested here; `docs/missing-quirks-entry.md`
  keeps the argument whole.
- **BT-5** — superseded: `EX-043` shows the same link streaming for 9.65 s unharmed until a
  command is sent. The near-silence in `EX-009` was an idle link, not a precursor.
- **BT-7** (new) — the two `bluetoothd` crashes of `EX-032`, resolved to source and fixed
  in `patches/bluez/`; reportable now, and the only entry here with runtime evidence that
  its fix works.

## Evidence model

*Dated note, 2026-11-16: the two rules below stand. The causal graph and the `EX-016`/`EX-021`
paragraphs are the model of 2026-09: since then the cause of BT-1 is known (the missing
`13d3:3503` entry, fixed by `dc16388d45ec`), and BT-1's own section says the two-stage model is
no longer established, only stage 1 is (below, "The two-stage model is no longer established").
Read the graph as history; `docs/STATUS.md` has the current state.*

Two rules govern how anything here is read. Both were bought with mistakes.

**1. An event missing from one capture path is not evidence the controller did not do it.**

There are two independent HCI capture paths (`bt-trace` via btmon, `bt-capture` decode-free),
which gives three distinct states rather than the naive two:

| | Reading |
|---|---|
| **both paths saw it** | strongly corroborated |
| **one path saw it** | *evidence* the event occurred, and a discrepancy requiring instrumentation accounting — it does **not** by itself say which observer is right |
| **neither path saw it** | possibly absent — subject to what coverage each path actually had |

The asymmetry is the point: **agreement raises confidence in the event; disagreement tells
you something about the measurement system, not which observer to believe.** Either path can
in principle omit, duplicate, misdecode or mis-frame. In the `EX-010`/`EX-011` case btmon was
identified as the losing observer only because of *additional* structure — a restart in its
own log, the chronology, an intact second path, and finally a deterministic reproducer — not
because one path showing an event settles it.

Before redundancy existed, absence in the capture silently became absence in the inferred
history. `tools/bt-capdiff` exists to make the middle row visible, and on its first run it
was the middle row that exposed the btmon crash trigger.

**2. The liveness probe is an intervention, not an observation.**

`hciconfig <dev> name` — used by `bt-state` and by `bt-health-snapshot` on a timer — injects
an HCI command/response exchange into the controller under study, and is *proven* to
deterministically abort an active btmon capture (`EX-011`). Something that demonstrably
perturbs one observer cannot be assumed inert toward the subject.

There is **no evidence** the probe contributes to BT-1, and it is not a suspect. It is
recorded so the question stays answerable: every trial now logs probe count, btmon abort
count, and the interval from the last probe to the first HCI timeout. If fatal transitions
ever cluster shortly after probes, that appears in a column. If they fall at arbitrary
distances across thousands of probes, that is negative evidence against an observer effect —
worth exactly as much.

The causal graph therefore carries one more antecedent, with its question mark intact:

```
   monitoring probe  --?-->  controller state  -->  synchronous-audio transition
                                                          |
                                                          v
                                                   HCI non-response          <-- STAGE 1, established
                                                          |
                                    +---------------------+---------------------+
                                    |                                           |
                              our reset / rebind                        left alone
                                    |                                           |
                                    v                                           v
                        observable USB errors --> device gone        still enumerated, USB layer
                                                                     SILENT, then WE ended it
                              (every case so far)                        (n = 2, both censored)
```

The right-hand branch has been walked twice — `EX-016` (72 min, ended by our `install.sh`
reloading btusb) and `EX-021` (30 m 36 s, ended by an operator rfkill toggle) — and never
to its end, so the arrow below it is missing on purpose. Whether one exists is the open
question in BT-1.

**`EX-021` is the sharpest instance and adds a timing that the graph cannot draw.** The
controller sat in the right-hand branch for 30 m 36 s with **not one bus-level line**, and
the USB collapse began **12.8 s after the operator's rfkill power-off attempt** — the
first thing to touch the device in that entire window. Across fifteen windows, a USB
collapse has never once begun before something touched the controller. That is not proof
of causation; it is the complete absence of the counterexample that would refute it.

### The six levels (0–5) a timestamp has to survive

Each level below was reached by getting the one before it wrong, in this repository, on
real data. (The section long said "five levels" while its own table held six rows —
level 0 was added last and sits beneath the rest; the heading now counts what the table
counts. Review 2026-08-15T1752Z §1.3.) They are listed because the failures are not obvious in advance and each one
produced a confident, clean-looking, wrong number.

| Level | Question | How it was failed here |
|---|---|---|
| **1 — timestamp** | what happened, when? | day-of-month arithmetic; gaps spanning a reboot |
| **2 — provenance** | *why does this timestamp exist?* | udev- and timer-driven probes indistinguishable in one unit |
| **3 — independence** | could the measured phenomenon have caused it to exist? | probes fired by the controller's own failure events (`EX-012`) |
| **4 — exposure geometry** | are **both** boundaries of the denominator independent? | an outcome-triggered *closing* probe still lets the event pick its own interval |
| **5 — sampling unit** | are these N independent events, or N records from fewer events? | 8 `tx timeout` lines counted as 8 failures; they were 7 incidents |
| **0 — recognition** | does the filter match the event at all? | `command tx timeout` found 8 of 173 real timeouts; the kernel names the opcode (`EX-015`) |

Level 0 was added last and sits beneath the rest, because it is the one that fails
silently in the safe-looking direction: a filter that matches nothing yields a clean zero,
and a zero reads as *nothing happened* rather than as *nothing was looked at*. It was
caught only because two independently-sourced axes of the same record contradicted each
other — see `HISTORY.md`, Phase 24.


The goal is not software that usually produces the right statistic. It is software that
says **"I cannot justify this statistic from the provenance of the available data, so I
will not print it."** `bt-phase` does that: it refuses when its probe set cannot be
timer-driven, rather than reporting a number that would look better than the data
deserves. `tests/run-tests` asserts each level with a fixture built so the old behaviour
fails it, and `devtools/repo-validate` runs them — because a comment claiming an invariant
cannot be executed, and this repository has already shipped one that was false.

**Independence matters for submission.** A small, deterministic, well-evidenced bug is far
more likely to be fixed than a large intermittent one, and bundling them means the weakest
member sets the pace for all. `BT-2` and `BT-4` are reportable *today*; `BT-1` is not.
*(Written 2026-09-18. Since then: BT-1's cause was found and fixed upstream, BT-2 turned out to
be fixed by the same entry, and BT-4 matches upstream fixes; neither is reported separately. Each
issue's section and `docs/STATUS.md` give the current state.)*

---

## BT-1 — Controller stops answering HCI, and may or may not then leave the USB bus

**Status since 2026-10-03: cause found and fixed upstream.** The missing device-table entry left
the controller on its ROM firmware; `dc16388d45ec` (Tibor Harcsa) fixes it, and it is released in
every live stable line (`docs/STATUS.md`; `BRIEF.md` §0). What the ROM firmware does wrong is not
known. The rest of this section is the reading before E1/E3, kept as written.
**Status (as written before 2026-10-03):** under investigation — the original bug, and the hardest. **Located** in the
transparent-SCO alternate-setting path since `EX-033`; see "Current state" above and
`BRIEF.md` §1. Mechanism open.
**Reportable:** ❌ not yet — a kernel-side report should come with a patch, or it asks the
maintainers to do the investigation (`bug-report.md`). The reproduction shape is exact: alt 1,
stream, issue a command.

The controller stops answering HCI commands. It has often been observed to stop answering
USB control transfers and leave the bus some time later, after which a cold power-off
recovers it.

> **Untested assumption, flagged rather than removed.** Everywhere this project says *"a
> warm reboot does not drop the M.2 power rail and will not recover it"* — the protocol's
> step 0, `bt-mode`, `install.sh`, `EX-005`, `docs/related-reports.md`, and
> `docs/investigation.md` §8 (which states it with a ✅, under that file's
> historical-chronology banner) — that is hardware
> reasoning which entered the documentation as fact. No exhibit supports it. On 2026-08-13
> the controller recovered across a shutdown that reached `reboot.target`, though an
> unlogged power-off in the 98 s gap is not excluded (`EX-017`), and firmware time cannot
> tell the two apart (`EX-019`). No field in the journal witnesses the rail, so this can
> only be settled by a deliberate trial: hang the controller, warm-reboot without touching
> the power, look. That trial is **secondary** — it would consume a hang that the stage-2
> question needs first.
> **Later evidence, noted 2026-11-12:** `EX-028` is that comparison from one stage-2 state: a
> `reboot.target` left the controller unenumerable and a `poweroff.target` eleven minutes later
> brought it back in 1.020 s; `EX-034` saw a reboot fail from stage 1 too (after the recovery
> ladder). So for those states a warm reboot did not recover it; `EX-017` remains the one recovery
> across `reboot.target`, with a power-off in its gap not excluded.

**Current formulation — everything the evidence earns, and nothing more:**

<!-- BT1-CURRENT-BEGIN -->
> The controller sometimes enters a non-responsive HCI state during synchronous-audio link
> transitions, while remaining USB-enumerated. Later USB collapse has so far only been
> observed after a reset, rebind or driver reload; whether it belongs to the fault's
> untreated trajectory is **unresolved**.
<!-- BT1-CURRENT-END -->

That is deliberately a statement about *when and where*, not *why*. The failure is now
well localised in time and in subsystem behaviour, and not at all in mechanism. Anything
phrased as a mechanism is currently a hypothesis, and the register above is the place to
find out which ones have already died.

### ⚠️ The two-stage model is no longer established — only stage 1 is

This section previously opened *"45–66 s later it stops answering USB control transfers"*
as settled fact. It is not. Every observation behind that figure contained one of our own
resets between the HCI timeout and the USB collapse. The watchdog was designed to recover
the controller, so it fired on exactly the boots that progressed, and it fired *first*.

The first observation with no intervention of any kind (`EX-016`, stock kernel, watchdog
off, probes off, stock power management) showed **no progression at all for 4331.99 s —
one hour twelve minutes** — and ended only because `install.sh` reloaded btusb. The only
USB-layer line in the entire window is our own driver unload.

Then the whole retained journal was checked (`EX-018`/`EX-020`, about 3.3 million kernel
lines, 22 boots). The historical classifier reported 14 stage-1 boots, zero uncensored USB
losses, nine resets and five shutdowns. A later review found that “our reset” was inferred
from absence of a recognized preceding bus error rather than positive provenance. That 9/5
breakdown is therefore pending re-capture under the positive/kernel/unknown reset categories.
No curated exhibit currently establishes an uncensored USB loss, but the whole-journal
zero must not be cited as mechanically re-verified until that re-capture is done.
<!-- REVIEWED-KEEP 2026-08-15T1752Z §1.3: the paragraph above deliberately
     refuses to cite this register's own headline zero as re-verified until the
     reset-provenance re-capture lands. Do not "tidy" the hedge away. -->

Worse, the 45–66 s figure is visibly an artefact of the instrument. The short windows
cluster at 29–121 s because that is the watchdog's reaction time; the two boots where
nothing fired promptly ran **1 h 12 m** and **6 h 26 m**, enumerated and error-free
throughout. The watchdog exists to reset a failed controller, so it fires on exactly the
boots that progress, and it fires first. Averaging what follows measures our software.

So the causal picture has two live readings:

| | sequence |
|---|---|
| what was assumed | audio transition → HCI dies → 45–66 s → USB dies |
| equally consistent | audio transition → HCI dies → stays enumerated → **our reset** → USB dies |

`n=1` and right-censored, so natural progression is **not excluded** — the device may
leave the bus on its own after some interval longer than 72 minutes. What *is* excluded is
continuing to quote 45–66 s as the fault's natural trajectory.

**The four alternatives now open**, none of them eliminated:

- **A** — a reset recovers stage 1 safely if issued at the right moment;
- **B** — a reset sometimes recovers it but leaves controller state unstable;
- **C** — a reset actively pushes the controller from HCI-only failure into USB failure;
- **D** — stage 2 happens naturally anyway, and the reset timing in earlier runs was
  coincidental.

`EX-016` raises **C** substantially relative to where it stood, without proving it. It
also re-reads `EX-004` — *"an early reset recovers, then it dies again 132 s later"* —
which was filed as *the reset is not durable* and is equally consistent with *the reset
changed the trajectory*.

**The experiment that settles it** requires no new instrumentation and no new build: cold
boot into experiment mode, use the machine normally, and when BT-1 occurs **do nothing** —
no `hciconfig`, no rfkill toggle, no btusb reload, no reinstall, no mode change. Record
whether the device leaves the bus on its own, and at what interval; if the operator gives
up first, that observation is right-censored at whatever duration they tolerated. A
handful of such boots answers a question the project had considered closed for months.
`bt-stage2` reports the accumulating record, classified by what ended each window.

**The leading discriminant** — not "the remaining candidate", which is too strong — is the
request and link parameters together with the surrounding SCO state. At least five
logically distinct possibilities still live in that region:

1. the HCI request parameters themselves;
2. the negotiated SCO/eSCO link properties;
3. the ordering and timing of setup, traffic and teardown;
4. the USB interface alternate-setting transition;
5. controller state established earlier that only becomes observable during SCO operations.

Comparing the fatal runs against the survived ones must therefore compare the whole event
window, not the parameter fields — `bt-sco --window` exists for exactly that. With two
fatal and three survived observations, a parameter difference will be found whether or not
it matters, and a parameter almost never varies alone: mSBC rather than CVSD implies eSCO
rather than SCO, implies a different packet type, a different alternate setting, a
different isochronous packet size and a different teardown.

What is established:
- At onset the USB transport is **healthy** — every URB completing status 0, first error
  31.4 s later (`EX-008`). That rules out USB transport failure as the **immediate cause of
  the first HCI timeout** — stated narrowly on purpose. It does not exonerate every USB-side
  state transition involved in SCO: the alternate-setting switch btusb performs for
  isochronous bandwidth is a configuration action, not ordinary traffic, and could still
  place the controller into the state in which it later stops answering.
- Both instrumented failures involve **SCO link handling** and the USB alternate-setting
  switch btusb performs for isochronous bandwidth — setup unanswered in one case
  (`EX-006`), teardown unanswered in the other (`EX-009`). The constant is the path, not
  the opcode.
- An early reset recovers the controller but not durably (`EX-004`); once timeouts begin,
  nothing recovers it (`EX-005`). Both are observations about resets, and both are now
  ambiguous in the direction described above.
- With no intervention, the controller remained enumerated and free of any USB-level error
  for 4331.99 s after HCI went silent (`EX-016`). Right-censored by us.

Still unknown: whether a reset at +0 s helps *or harms*, whether stage 2 occurs at all
without intervention, whether firmware download prevents the fault, and what makes a given
SCO operation fatal when others succeed.

---

## BT-2 — Opening the Bluetooth panel causes a permanent 16.0 s HCI command desync

**Status:** characterised; **covered upstream by `dc16388d45ec`**, whose message says that
without the entry "BLE scanning fails with HCI unexpected event opcode 0x2005 errors"
(`git show -s dc16388d45ec`). On E3: none in either `-38` boot
(`journalctl -k -b 0 --grep "unexpected event for opcode 0x2005"` and `-b -1`: "No entries",
2026-10-17).
**Reportable:** no longer separately (2026-10-17). It was rated "yes, independently, the easiest thing
here to report" before the upstream commit was found to name it.

Opening the GNOME Bluetooth settings panel is followed within 0.06–10 s by
`unexpected event for opcode 0x2005` (`HCI_LE_Set_Random_Address`), which then repeats at
an **exact 16.0 s cadence** for as long as the panel stays open — runs of 228, 487 and 2480
observed. Reproducible in seconds, on every boot examined (`EX-002`).

**It is not the cause of BT-1.** Cross-tabulated over 34 boots: 8 boots carried it and
never hung, 2 hung without it (`EX-003`). Both false positives and false negatives. It is a
companion symptom of the same controller, and must be reported as its own defect rather
than as evidence for BT-1.

Why it is worth reporting alone: a maintainer can reproduce it in five seconds. Nobody can
reproduce "it hangs after several hours".

---

## BT-3 — `13d3:3503` was absent from the btusb quirks table (added upstream 2026-08-07)

**Update 2026-09-19 (`DR-01`):** upstream commit `dc16388d45ec`, "Bluetooth: btusb: Add IMC
Networks QCA9377 to quirks table" (Tibor Harcsa; authored 2026-06-29, committed 2026-08-07),
adds `{ USB_DEVICE(0x13d3, 0x3503), .driver_info = BTUSB_QCA_ROME | BTUSB_WIDEBAND_SPEECH }`.
Its stated reason is a **BLE scanning failure**, not this fault. Present in master; absent
from `v7.0` (the running kernel's base) and from `linux-6.6.y` and `linux-6.12.y` as of
2026-09-19. Its descriptor dump lists alternate settings 1–5 (9/17/25/33/49 bytes), no 6 —
the same device shape observed here. A kernel carrying it runs `btusb_setup_qca()` and has
a reset callback; **neither has been tested on this machine**. Everything below describes
the kernels that were run.

**Status (2026-10-28): superseded into BT-1, and the missing entry IS the cause.** E1 (the
entry's firmware setup alone) and E3 (the exact upstream entry, `dc16388d45ec`) ran 74 SCO links
with 0 timeouts (`EX-055` to `EX-058`; BT-1; `BRIEF.md` §3), and the stable backport of the
entry was requested on 2026-10-02 and is released (`docs/STATUS.md`). The two paragraphs below
are the reading of 2026-09-18 to 2026-09-25, kept as written; they were not updated when E1/E3
settled it, which left this section contradicting BT-1 until 2026-10-28.

*As written before E1/E3:* confirmed in upstream source and shipped binary (`EX-001`). **Since 2026-09-18
read as a consequence for recovery, not a candidate cause** — the wedge is located
elsewhere (see "Current state"), and this entry explains why no software recovers it.
**Reportable:** ⚠️ the patch is trivial and is **not proposed**: the reset it installs
drove the already-wedged device off the USB bus, recoverable only by removing power, in two controlled tests (`EX-023`, the 2026-08-15 boot).

The device is matched by no quirks entry, so it receives neither `hdev->reset` nor
`btusb_setup_qca()`. Its immediate ID neighbours `3491/3496/3501` carry
`BTUSB_QCA_ROME | BTUSB_WIDEBAND_SPEECH`; `3502/3503/3504` carry nothing.

This may be the cause of BT-1, or an unrelated omission that happens to be true. Adding the
ID is a three-line patch, but submitting it as a *fix* requires showing it fixes something
— which is what the A/B/C/D ladder exists to establish. See `docs/fix-proposal.md`.

Note the gap could also be deliberate: a silicon revision, a firmware architecture change,
or a vendor reason for omitting exactly those three IDs. Absence is suggestive, not proof.

<!-- REVIEWED-KEEP 2026-08-15T1752Z §1.3: BT-3 argues BOTH directions — the
     deliberate-omission alternative above and the unmeasured-sign caution
     below. Edits that trim either half turn this register entry into
     advocacy for the patch. -->

### ⚠️ The expected DIRECTION of this patch is no longer clear

The quirk installs `hdev->reset`, which `hci_cmd_timeout()` calls on the **first** timeout.
The reasoning was: timeout happens → no reset callback → the controller eventually
disappears → therefore the missing callback is why it disappears.

`EX-016` breaks the last step. The controller that nobody reset did **not** disappear — it
stayed enumerated and error-free for 72 minutes, and the collapse followed our reset in
every case where a collapse was seen at all. If resetting a stage-1 QCA9377 is itself
capable of driving it off the bus, then supplying the missing callback would make the
kernel do automatically, on the first timeout, what we currently do by hand.

That is **not** a claim that the patch is harmful. Alternative **A** — a reset recovers
stage 1 safely when issued promptly, and our late hand-issued resets were simply too late —
remains fully alive, and `EX-004` (an early reset *did* recover the controller) is direct
support for it. The honest position is that the sign of the effect is unmeasured.

What this changes in practice:

- BT-3 stays a **real and interesting driver difference**, worth documenting either way.
- It is no longer described as the *likely fix* for BT-1.
- Build **B** (quirk added) must therefore be judged on more than "did it hang?" — it has
  to record whether the automatic reset recovers the controller, and whether boots under B
  reach USB absence *more* often than boots under stock-with-no-intervention.
- The stage-2 natural-history question is a **prerequisite** for reading the B result at
  all: without knowing what untreated stage 1 does, there is no baseline against which an
  automatic reset can be scored as recovery or as harm.

---

## BT-4 — `btmon` aborts repeatedly while capturing (bluez 5.72)

**Status 2026-11-12:** matched to two upstream `btmon` fixes; the Ubuntu stable-update package
carrying both is ready to file (`CO-11` (a), `contributions/CO-11-small-btmon-and-flaky-test/`);
a further overflow with both fixes is `U28`. 15 `btmon` restarts since 2026-10-23 11:04
(11-11, `results/laptop-only-work-2026-11-11/`). The text below is the reading of August, kept.
**Status (2026-08-12):** ⬆️ **escalated 2026-08-12 — this blocked the investigation, it is not cosmetic.**
Mitigated by an independent capture; still not diagnosed.
**Reportable:** ✅ yes, to BlueZ — and it is entirely separate from the controller.

**Why the priority changed.** 67 aborts in a single boot. When the SCO request parameters
became the only remaining candidate for what distinguishes a fatal synchronous setup from a
survived one, the captures containing them were gone — partly to these crashes, partly to a
retention setting that was not in effect (see `changes-applied.md`). A bug in the measuring
instrument outranks a bug of equal size elsewhere, because it removes the ability to
investigate anything else.

**Mitigation, not a fix.** `bin/bt-capture` now records the same stream independently: it
reads raw frames from the kernel's HCI monitor socket and writes btsnoop **without decoding
them**, so a decoder bug cannot end the capture. btmon still runs alongside it for live
decoding.

**✅ Minimal reproducer found** (`EX-011`), which was the blocker on reporting this:

```console
$ hciconfig hci0 name     # one abort, every time
```

Triangulated: `hciconfig hci0` (ioctl only, no HCI command) does **not** abort it, and
`bluetoothctl show` (same query via MGMT) does **not** abort it. The trigger is a
command/response exchange on a **raw HCI socket** observed by the monitor — not a specific
opcode, and not merely opening the socket.

Found by `tools/bt-capdiff` comparing the two capture paths: the decode-free capture had
retained the exchange that btmon lost one second before each of its restarts. That is the
measurement-redundancy argument paying off — a discrepancy between independent capture
paths was an instrumentation finding, exactly as intended.

**Still needed before filing:** a backtrace from the aborting process, and a check against
current BlueZ (5.72 is not the latest).

### Two separate facts, which must not be merged in the report

| | |
|---|---|
| **The defect** | a raw-HCI command/response exchange reproducibly aborts an active btmon capture. One command, deterministic. This is the BlueZ-facing bug. |
| **The rate here** | 67–85 aborts per boot, because *this project's* health probe fires the trigger on a timer. This is a property of the environment, not of the defect. |

Filing "btmon crashes 80 times during normal Bluetooth operation" would have been a badly
characterised report — a reader would reasonably infer that ordinary desktop use produces
that rate. It does not. What produces it is a monitoring loop that happens to invoke the
trigger repeatedly.

### ⚠️ This project's own probes are the main cause of the crash rate

`bt-state` on every invocation, and `bt-health-snapshot` on a timer, use
`hciconfig <dev> name` as a liveness check — so the monitoring has been continuously
crashing the capture it depends on. That accounts for the bulk of the 67–85 aborts per boot.

The probe is nevertheless **kept**. It is a genuine end-to-end test: it sends a command and
waits for the controller to answer, which is exactly what detecting a wedged controller
requires. An MGMT-based probe would avoid the crash but could report "alive" from cached
daemon state while HCI is wedged — trading a capture bug for a false negative in the thing
the watchdog exists to detect.

That trade is only acceptable because `bt-capture` is now crash-immune. Before it existed,
this was a genuine self-inflicted wound.

**Treat it as a known, temporary measurement perturbation — not the final architecture.**
The trade today is: *measure controller health, knowingly sacrifice btmon continuity, retain
independent raw evidence anyway.* The ideal is a controller round-trip liveness test that
destroys neither capture path. Whether one exists is a separate problem, and it does not
block BT-1. Until then the perturbation is recorded per trial rather than assumed away.

`btmon -w` aborts with a core dump during capture, frequently enough that the capture
rotates on crash rather than on size. Files average ~2 MB against a 128 MB rotation
threshold. Each abort loses roughly one second of capture, logged as a gap.

This is a userspace tool bug in a *diagnostic* tool, which makes it worse than it sounds:
it degrades the evidence available for every other Bluetooth bug. It also caused a real
loss here — the aggressive rotation pruned away the pairing sequence of a session under
active investigation before retention was raised.

*(An earlier trailing paragraph repeated the "still needed before filing" list from
above and pointed at the reproducer as "below" when it is above — two generations of
this section imperfectly merged; removed, review 2026-08-15T1752Z §1.3. The filing
blockers are stated once, under "Minimal reproducer found".)*

---

## BT-5 — SCO link established, then carries almost no data

**Status:** **superseded 2026-09-18.** `EX-043` shows the same kind of link streaming 910
frames over 9.65 s with no command in flight (command-path health unmeasured); the silence recorded here was an
idle link, not a precursor. Kept for the record.
**Reportable:** ❌ no.

In the failure of 2026-08-12 06:26, the SCO link came up cleanly (`handle 0x0003`, USB
alternate setting switched) and then carried **11 packets in ~30 ms and nothing for the
following 7 seconds**, before the disconnect that wedged the controller (`EX-009`). SCO at
8 kHz should carry hundreds of packets per second.

Whether this silence is a precursor to the failure or simply an idle voice channel is not
established. It is recorded because it is the kind of detail that looks meaningless until a
second instance makes it a pattern.

---

## BT-6 — Controller delivers ACL data for a connection handle the host does not know

**Status 2026-11-14: not once.** 15 such lines from 2026-08-12 to 08-19 (`journal-archive-grep.py`,
11-11), the last on 08-19: none in the 64 archived boots to 10-23 nor in boot 0 (CO-23 `investigation-2026-10-28.md`; until 11-14 this said "none since 10-12", for which no grep output is kept); CO-23 (10-28) counted
12 instants in August and read it as a benign race, data arriving after a disconnect at power-off
(`contributions/CO-23-one-off-events/`). The "observed once" below was written from one boot.
**Status (as first written):** observed once.
**Reportable:** ❌ no — a benign race (data after a disconnect at power-off); only a log-level
change could be offered, not worth sending without a user complaint (CO-23 event 2). Until
2026-11-14 this said "a single occurrence with no mechanism and no second instance".

```
2026-08-12T08:27:36.996046  hci0 evt 2
2026-08-12T08:27:36.996084  Bluetooth: hci0: ACL packet for unknown connection handle 1
```

**Superseded 2026-11-14 by CO-23's verdict:** not a host/controller state disagreement and not
related to BT-1 or BT-2. All 12 distinct instants fall 17 to 32 ms after the host marked the
connection closed (`BT_CLOSED`) while `bluetooth.service` was stopping (adapter power-off; in 10 of 12 the
project's watchdog had started the stop, all on 08-12): the
data frame was queued after the Disconnection Complete (`hci_rx_work()` handles `rx_q` in order;
events and ACL data arrive on separate USB endpoints). The three paragraphs below are the first
reading, kept as written.

The controller sent ACL data on handle 1 while the host had no such connection. That is a
host/controller **state disagreement**, and it is a different signature from the `0x2005`
desync in BT-2 — that one is a command/event mismatch, this is a data channel the host has
no record of.

Recorded rather than investigated. It may be noise, it may be a symptom of BT-1, or it may
be a third independent state-tracking defect. Deciding which needs a second instance, and
this register exists partly so a second instance is recognised as such instead of being
read as new.

Worth noting the family resemblance without leaning on it: BT-2 and BT-6 are both the host
and the controller disagreeing about state, and BT-1's failures both occur during SCO link
transitions, which are state changes. Whether that is one underlying fault or three
unrelated ones is exactly what is not yet known.

---

## BT-7 — `bluetoothd` dereferences NULL twice, at two sites, on this controller

**Status 2026-09-22: fixed upstream.** Both patches applied to BlueZ master on 2026-09-21 —
[`a734b0605`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=a734b06059cbe0d0f00442c901506ef17e960960)
(adapter) and
[`0bed9886c`](https://git.kernel.org/pub/scm/bluetooth/bluez.git/commit/?id=0bed9886cff317d814f9b1f11c1461459f2b9a00)
(a2dp); released in BlueZ 5.88 (2026-11-05; "no release tag" until then). Links to the mails, patchwork entries and the
bot's pull requests: `patches/bluez/README.md`, status table.

**Status (history):** resolved to source and fixed — `patches/bluez/0001` (`src/adapter.c`,
`start_discovery_complete()` reads the reply above its own length check) and `0002`
(`profiles/audio/a2dp.c`, `transport_cb()` passes a NULL `setup->stream` on). Crash sites
named from the stripped distro binary and confirmed against a retained core
(`reviews/2026-08-23T2340Z-ex032-crash-sites-resolved.md`); both defects present in BlueZ
master `c73fa2f9a`.
**Reportable:** ✅ **yes — the patches are the report** (BlueZ takes patches by mail and
needs no bug filed). `0002`'s guard has fired four times in 19 days of use (`EX-041`);
`0001`'s premise was logged five times with clients present and its guard has not fired; the 08-14 crash itself is reconstructed from the daemon log (`EX-041`, correction of 09-18).

Found only because this register separates the failure modes: a `bluetoothd` crash leaves
the adapter powered and never scanning again (`EX-032`), which to a user is "Bluetooth
stopped working" exactly as the controller wedge is. `tools/bt-crash` tells them apart.
Neither patch touches the controller fault; the wedge has occurred with both installed.

---

## BT-8 — Pending management commands flushed at power-off are answered with the wrong status

**Status 2026-10-03: fixed upstream.** `Bluetooth: MGMT: Fix status of pending commands
flushed on power off` is
[`86ef0f58bdec`](https://github.com/bluez/bluetooth-next/commit/86ef0f58bdecdedb3a1240971c56d71b7e4ce3fc)
on `bluetooth-next` (applied 2026-09-29 as sent; `Cc: stable`); released in v7.3 (2026-10-18)
and in stable 7.2.11, 6.18.57, 6.12.113, 6.6.160 and 6.1.191 (`docs/STATUS.md`).

**What it is.** `cmd_complete_rsp()` falls through to `cmd_status_rsp(cmd, data)` for a
pending command without a completion callback, and that reads `data` as a `u8 *` — since
`f53e1c9c726d` the callers pass a `struct cmd_lookup`, so the status sent is the first byte
of the lookup's socket pointer, not the status the caller set. In `mgmt_index_removed()` and
`__mgmt_power_off()` that byte is `0x00`: Success, for a command the adapter never ran.

**How it was found.** This is the kernel-side source of the reply in BT-7's first site: a
Start Discovery pending when the adapter powered off was answered with Command Status
`0x00` and no parameters, and `bluetoothd` 5.72 crashed on the zero-length success
(`EX-032`, `EX-041`). BlueZ patch `0001` guards the daemon; this fix makes the kernel say
Not Powered. Reproduced and tested with a virtual controller (`hci_vhci`): power off held in
`Write Scan Enable` while a Start Discovery is submitted — status `0x00` before, `0x0f`
(Not Powered) after. Developed and reviewed separately until sent; ported to
`main` on 2026-10-09: the patch, its review record and the reproducer in `patches/kernel/`,
`EX-044`, `EX-049`, `EX-050`, `tools/bt-ctrl-window`.

**Reportable:** ✅ sent 2026-09-24 and applied. Not specific to this controller.

---

## M-3 — `mgmt_unregister()` from a notification callback leaks, or frees the next node

**Status 2026-11-05 (added 2026-11-16 from the `docs/STATUS.md` row `M-3`): released in BlueZ 5.88** (tagged 2026-11-05; both commits in it; nothing left to do).

**Status 2026-10-08: accepted.** Sent 05:41 +0200 (`patches/bluez/shared-mgmt/`, patchwork
14873331 / 14873330). Applied to BlueZ master the same day by Luiz Augusto von Dentz as
`ae23df052290` and `6f5eeb402d3b`. `git range-diff` against the sent commits shows both
identical (`=`). He then converted `unit/test-mgmt` to the tester framework (`866b0b8b1`);
the six unregister cases and their expected counts are unchanged there.

**What it is.** In BlueZ `src/shared/mgmt.c`, `mgmt_unregister()` took the entry off
`notify_list` with `queue_remove_if()` even while `process_notify()` was walking the list,
and only marked it removed; the walk's cleanup frees removed entries still on the list, so
this one leaked and its destroy callback never ran. Unregistering the *next* entry freed the
queue node `queue_foreach()` had already saved — a use-after-free, the same crash
`872729a91632` fixed for `mgmt_unregister_index()` in 2015.

**How it was found.** In the mesh work, the testers run under ASan report leaked
`mgmt_register()` allocations: 228 in mgmt-tester, 3 in mesh-tester, 2 in userchan-tester, all
0 with the fix, every tester verdict unchanged. A unit reproducer in `unit/test-mgmt` fails
without the fix (leak, use-after-free, wrong return value) and passes with it.

**Reportable:** ✅ sent 2026-10-08. `bluetoothd` does not reach the use-after-free (it
unregisters by index or all); the in-tree callers that leak are the testers. Not specific to
this controller.

---

## M-4 — mesh sends pending at controller removal are leaked, with their socket reference

**Status 2026-11-23: very likely fixed upstream by another author.** The maintainer's
`1d7a52778858` (bluetooth-next, 11-19) flushes the mesh transmissions left at close and at index
removal. Not yet confirmed with our kmemleak harness on the tip (CO-14).

**Status 2026-11-14: reproduced in emulation; a fix written; checked on copy; mgmt-tester only
in part.** `contributions/CO-14-mesh-at-device-removal/` (from the work area
`<work area>/lane1-btusb-20261114/task4/`).

**What it is** (bluetooth-next `da3cc02587c6`, source reading): a Mesh Send that has not started
sits on `hdev->mesh_pending`. When the controller is removed, `hci_cmd_sync_clear()` frees only
the transmission whose start is queued (`hci_core.c:2805`), and `mgmt_index_removed()` only
cancels `mesh_send_done` (`mgmt.c:9925`). `mgmt_cleanup()` would free the rest when the mgmt
socket closes, but it walks `hci_dev_list` (`mgmt.c:11106`), and `hci_unregister_dev()` has
already taken the controller off it (`hci_core.c:2789`). Each pending request holds a reference to
its socket (`mgmt_util.c:426`, released only at `:436`), so the socket is pinned too.

**How it was found and measured** (QEMU, BlueZ's `btvirt` in the guest, kmemleak): queue three
mesh sends per controller, remove the controller mid-backlog (end `btvirt`), close the mgmt
socket, scan. 10 boots, 40 removals, 120 sends: 93 never completed on the tip, 92 with CO-04;
kmemleak found 86 leaked `mgmt_mesh_tx` objects and 22 (tip) / 23 (CO-04) leaked sockets, in every
boot. kmemleak under-reports in some boots, so the never-completed count is the upper bound.
`close()` returns at once (nothing blocks). With every send completing first, or none sent, no
kernel leaks (the harness's controls).

**The fix** (on CO-04; applies to the tip alone too): free the pending sends in
`mgmt_index_removed()` after the done work is cancelled, under `hdev->lock` as its caller already
holds, completing them silently as `mgmt_cleanup()` does. Same 10-boot run: 0 mesh objects, 0
sockets. mesh-tester unchanged (8 of 10 on every kernel, 9 runs); mgmt-tester only in part
("Remove" 30/32 on CO-04, 31/32 with the fix; "Suspend" 9/9 on both; the full run, ~75 min per
kernel, still to do before a send).

**Reportable:** after the regression runs and a check on copy, as CO-14's patch. Not specific to
this controller.

---

## M-5 — lockdep: `cmd_sync_work_lock` and `unregister_lock` taken in both orders at unregister

**Status 2026-11-14: observed (2 of 35 boots on the tip); removed by CO-04.**

**What it is:** `hci_cmd_sync_clear()` runs the destroy callbacks of the queued cmd_sync entries
while holding `hdev->cmd_sync_work_lock`. `mesh_send_done_sync()`'s destroy callback is
`mesh_next()`, which calls `hci_cmd_sync_submit()`, which takes `hdev->unregister_lock`.
`set_powered()` takes them the other way round (`unregister_lock`, then `cmd_sync_work_lock` in
`hci_cmd_sync_submit()`). lockdep reports a possible circular dependency.

**Evidence:** an unregister sweep in QEMU (KASAN, lockdep, 4 CPUs), 35 boots per kernel: tip 2
(boots 17 and 28), tip + CO-05 2, tip + CO-04 0, tip + both 0; every other set 0 on every kernel
(`contributions/CO-04-mesh-test-14888791/send-20261114/circular-count.txt`). Checked on copy: the
report in `lockdep-base-UnregSweep-plain-17.log` ("WARNING: possible circular locking dependency
detected", `hci_cmd_sync_submit` taking `unregister_lock` while `hci_cmd_sync_clear` holds
`cmd_sync_work_lock`), and the counts in two base and two CO-04 logs. A separate natural-timing
sweep (40 boots) never hit it: the window needs a done step still queued at removal.

**Reportable:** CO-04 removes the destroy callback; its notes below the `---` name the finding.

---

## BT-9 — Simultaneous discovery can end without the kernel ever stopping it; every later scan is refused Busy

**Status 2026-11-16 (the state of 10-09 follows): done.** Our backports are released in 6.12.113, 6.6.160 and 6.1.191, and the BlueZ emulator leak fix and the BlueZ test series are released in BlueZ 5.88 (`docs/STATUS.md`; the **Since** paragraph below). Nothing is owed.

**Status 2026-10-09: already fixed upstream; missing from the 6.12, 6.6 and 6.1 stable
lines, which the `dc16388d45ec` backport is about to expose.** `EX-062`.

**Upstream.** Jiajia Liu found the same race on an Intel AX201 and fixed it: "Bluetooth:
hci_event: fix simultaneous discovery stuck in FINDING", mainline `96d006ae6445`
(2026-06-02, applied by Luiz Augusto von Dentz; `Fixes: 8ffde2a73f2c`, v6.1-rc1). The fix
sets `DISCOVERY_STOPPED` in the scan-off's Command Complete handler when inquiry has already
finished. It is in v7.2-rc1 and later, v7.1.5+ and v6.18.40+, and in Ubuntu's
`7.0.0-38` (changelog, "upstream stable patchset 2026-08-20"); it is **not** in v6.12.112,
v6.6.158, v6.1.189 or v7.0.14, which all have the racy code (checked with `git grep` at those
tags, 2026-10-09). 5.10 and 5.15 predate the race. In 6.12, 6.6 and 6.1 the upstream patch
does not apply as is (`hci_test_quirk()` does not exist there). The laptop's `7.0.0-34` has
the race; `-38` has the fix but not the 13d3:3503 entry. The same race is visible in the
capture attached to BlueZ issue #1554 (2025-09, open); a reply pointing to the fix was posted
there on 2026-10-09 (`docs/STATUS.md`).

**Why it matters here.** `dc16388d45ec`, whose stable backport this project requested, gives
13d3:3503 the quirk on 6.12, 6.6 and 6.1, where the fix is missing. On those lines the race is
already possible for adapters whose drivers set the quirk (among them Intel and Realtek),
whenever they run combined BR/EDR and LE discovery and the Inquiry Complete lands inside the
scan-off; how often that happens depends on timing (here: 2 cycles in about 14,700).

**Backport and test, 2026-10-10** ([`patches/kernel/bt9-stable/`](../patches/kernel/bt9-stable/README.md)):
`96d006ae6445` backported to v6.12.112, v6.6.158 and v6.1.189 (one adaptation: the quirk test).
A new `mgmt-tester` case forces the race deterministically in qemu, through the emulator and the
kernel's existing `quirk_simultaneous_discovery` debugfs switch: it fails with Busy on all three
lines and on bluetooth-next with the fix reverted, and passes with the fix and with each
backport; the normal-order control passes everywhere. **Stable request sent 2026-10-10 04:25
+0200** (three mails); the BlueZ emulator leak fix and the BlueZ test series sent to
linux-bluetooth 05:18 +0200, each its own submission (`docs/STATUS.md`). **Next:** replies.
**Since:** the backports are released in 6.12.113 (10-15), 6.6.160 (10-21) and 6.1.191 (10-30);
the BlueZ commits are released in BlueZ 5.88 (11-05). Nothing is owed (`docs/STATUS.md`).

**What it is.** With `HCI_QUIRK_SIMULTANEOUS_DISCOVERY`, a BR/EDR+LE discovery runs LE active
scanning and a 10.24 s Inquiry together, and arms the `le_scan_disable` timer for the same
10.24 s. Two paths end the cycle, and each one leaves `DISCOVERY_STOPPED` to the other in one
case:
- `le_scan_disable()` (`net/bluetooth/hci_sync.c`) queues the LE scan-off and, while
  `HCI_INQUIRY` is still set, returns without stopping: "BR/EDR inquiry will stop discovery
  when finished";
- `hci_inquiry_complete_evt()` (`net/bluetooth/hci_event.c`) does not stop while `HCI_LE_SCAN`
  is set — and that flag is cleared only by the scan-off's Command Complete.

When the Inquiry Complete arrives between the timer's scan-off command and that command's
Command Complete, neither path stops discovery. `start_discovery_internal()`
(`net/bluetooth/mgmt.c`) then answers every Start Discovery with Busy, without sending any HCI
command, until a system suspend or an adapter power-off resets the state. Restarting
`bluetoothd` does not clear it.

**How it was found.** On 2026-10-09 the Settings Bluetooth page showed no scanning spinner —
until now always a sign of a dead controller. The controller was healthy; the kernel had
refused every scan since 2026-10-04 10:26:11, where the timer's scan-off (10:26:11.625144)
went out 0.55 ms before the Inquiry Complete (.625697) and 2.6 ms before its own Command
Complete (.627698). The boot's traces show one earlier case, 2026-10-01 03:51:27, stuck for
8 h 18 min until a suspend cleared it, unnoticed. A call was up during the second cycle, not
the first, so it is not required. GNOME Settings and Chrome both kept getting "Operation
already in progress".

**Why only now.** The quirk comes with `BTUSB_QCA_ROME`, which `dc16388d45ec` gives this
device — build E3 on this laptop. Without it the device ran interleaved discovery, where the
timer starts the Inquiry instead of racing it. The race itself is in core code and applies to
every adapter that sets the quirk.

**Reportable:** no new report — fixed upstream; the contribution is the stable backport. Not
specific to this controller.

---

*BT-10 to BT-13 were registered in `docs/STATUS.md` and their dossiers from 2026-10-23 on, but
not here; these sections were added on 2026-10-28. Each points at where its evidence is.*

## BT-10 — l2cap-tester "L2CAP Ext-Flowctl Server - Accept 2 Close 1" hangs on every released kernel

**Status 2026-10-28: fixed upstream, fix identified, not in any stable line; send package ready
for review.** The case (deferred ECRED accept with two channels, the first accepted and closed
before the second) never finishes on 7.3, 7.2.12, 6.18.58, 6.12.114, 6.6.160 and Ubuntu
7.0.0-38's code, and passes on bluetooth-next (`results/bt10-l2cap-hang-2026-10-23/`). It is a
self-deadlock: with the hung-task detector on, v7.3 and v6.1.190 show the tester's task holding
its socket's lock from `l2cap_sock_recvmsg()` and waiting for the same lock in
`l2cap_sock_teardown_cb()` (taken nested, so lockdep is silent). The path dates from
`9aa9d9473f15` (v6.3; backported to 6.1.22, 5.15.105 and 5.10.177; corrected 2026-11-01, this
said v5.7, whose `15f02b9105625` only collects the CIDs): v6.1.190, v5.15.223 and v5.10.272 hang too once ECRED is enabled
(`enable_ecred=1`; off by default before v6.2). The fix is Pauli Virtanen's `32d86e048d8ef`
("L2CAP: hold conn->lock for __l2cap_ecred_conn_rsp_defer") with its helpers `608e0b7a675b2`, in
mainline since the 7.4 merge window, without `Cc: stable`; on 7.2.13, and on v7.3 with BT-15's
fix, the pair turns the hang into a pass and the full l2cap-tester runs 111/111
(`contributions/CO-35-l2cap-ecred-defer-hang-stable/`).
**Reportable:** the CO-35 send package (an option-2 request for 7.3.y and 7.2.y, backport series
for 6.18.y, 6.12.y and 6.6.y): an outside review, then the operator's decision. **2026-11-02:** 7.2.y
has ended (7.2.15), so the request is for 7.3.y only (the package then was `send-20261102/`, superseded; since 2026-11-16 the package to send is `review-fixes-20261114/` in the CO-35 dossier, `contributions/README.md`, "What to send"); nothing sent as of 11-16. 6.1.y, 5.15.y
and 5.10.y: the pair does not apply; no fix yet (open). Not specific to this controller.

## BT-11 — KASAN use-after-free in `iso_conn_hold_unless_zero` on Ubuntu 7.0.0-38's code

**Status 2026-10-28: resolved for Ubuntu by `7.0.0-42`.** iso-tester "ISO Defer Close - Success"
reads a freed `iso_conn` on `-38`'s code (reproduced 2026-10-23 and again 2026-10-28). `-38` lacks
three of Pauli Virtanen's ISO fixes (`0786469ee2429`, `aa9f7cb2bd3a2`, `fdfde532ab1ca`); `-42`
(then pending; installed 10-28, running since 10-30) carries them (`scripts/commit-in-tree.py`, with a positive control). 7.2.12 runs iso-tester
141/141 clean; 6.12.114 shows no such report, but four timeouts, a lockdep "possible recursive
locking" warning and a stall, not analysed (`docs/STATUS.md`). The laptop's controller has no ISO.
**Reportable:** nothing for Ubuntu; for 6.12.y only if that observation proves a defect.

## BT-12 — ioctl-tester registers two cases under one name

**Status: fixed upstream by our patch** — sent and applied 2026-10-28 as `3e5b0da969c2`, released
in BlueZ 5.88 (`docs/STATUS.md`). *(10-28, before the send: "patch ready to send",
`contributions/CO-34-ioctl-tester-duplicate-name/`.)*
"Set Pkt Type - 2-DH" is registered twice in BlueZ `tools/ioctl-tester.c` (l.918 and l.921), the
second running the 3-DH test; found when `scripts/compare-tester-verdicts.py` refused the pair.
**Reportable:** the one-line patch is the report; the operator's decision.

## BT-13 — `hci_connect_sco()`'s `-ENOLINK` path drops a hold the caller never got

**Status 2026-11-23: another author's patch is posted.** Wentao Liang's "Bluetooth: delete the
new SCO link if linking it fails" (patchwork 14942649, 2026-11-04, `Cc: stable`) fixes this
branch. It is `new` and not applied, it drew a list objection to how it was made, and it
conflicts textually with CO-02 v2 1/2 (`docs/STATUS.md`, BT-13).

**Status 2026-10-28: confirmed in source, not reproduced; a cold path.** A new connection starts at
`refcnt` 0, so a failed link allocation leaves it at −1, with no `disc_work` queued and still in
the connection hash (bluetooth-next `hci_conn.c` around l.1914; since `06149746e720`). Found in the
Sashiko-rule review of CO-02 (`contributions/CO-02-sco-connect-reuses-closing-link/log.md`, 2026-10-27).
**Reportable:** after CO-02 lands: a fault-injection reproducer, then a separate patch.

---

## BT-14 — Linux 6.12.114: every `getsockopt()` on an L2CAP socket fails with EOPNOTSUPP

**Status 2026-10-28: cause found in source; seen in l2cap-tester under QEMU; not yet seen on a
6.12.114 machine.** 6.12.114 took two of mainline's three getsockopt_iter commits as
"Stable-dep-of" `ca2c4c264986` ("Bluetooth: L2CAP: access chan->conn safely in get/setsockopt"):
`41fbf726915b0` (= `67fab22a7adc`, the `getsockopt_iter` field in `include/linux/net.h`) and
`22ebe6ab0b679` (= `bf01627cc04b`, L2CAP converted to `.getsockopt_iter`), but not
`5bd0dec150f56` ("net: call getsockopt_iter if available", the `net/socket.c` dispatch). In
v6.12.114, `git grep getsockopt_iter -- net include` finds only `include/linux/net.h:218` and
`net/bluetooth/l2cap_sock.c:2070`: nothing calls it, and L2CAP no longer sets `.getsockopt`.
Found by the CO-35 backport runs: on plain v6.12.114 every L2CAP `getsockopt` in l2cap-tester
returns `Operation not supported (95)`, 78 of 111 cases fail
(`contributions/CO-35-l2cap-ecred-defer-hang-stable/experiments/results-backports-2026-10-28.md`). bluetoothd reads L2CAP
options with `getsockopt()` (security level, MTUs), so a 6.12.114 system is likely affected
beyond the tester. 6.18.59 and 6.6.160 have no `getsockopt_iter` at all (unaffected); 6.1 and
older not checked. `5bd0dec150f56` applies to v6.12.114 (`git apply --check`: hunks 2 and 3 at
offset −4); not yet built or run.
**Already reported and queued (checked 2026-10-28, after an outside reviewer pointed to it):**
patchwork 14907537, "[6.12.y] net: call getsockopt_iter if available", Emanuele Ghidoli,
2026-10-22, a clean cherry-pick of `5bd0dec150f56` with the same diagnosis; Sasha Levin replied
"Queued for 6.12, thanks." on 2026-10-23 (`scripts/patchwork-state.py --files 14907537`; raw
JSON `tmp/patchwork/patch-14907537.json`). Nothing for us to send. Watch: the next 6.12.y
release carries it; then 6.12's l2cap-tester totals become meaningful for CO-35. Ubuntu's
noble kernels (`-38`, `-42`) are not on 6.12.y.

## BT-15 — Linux 7.3: l2cap-tester stalls in its SCI cases

**Status 2026-10-28: cause found; fixed in mainline, not in 7.3.y.** On plain v7.3 under QEMU
the whole l2cap-tester stalls at "L2CAP LE Client - SCI Fast Mode" (it times out, the kernel logs
"Invalid response length for 0x20a3", the teardown never ends), with or without CO-35's pair.
v7.3 has the SCI feature `2f8784cfe8a9` ("Bluetooth: Add support for Shorter Connection Interval
(SCI) feature", from v7.3-rc1) but not its fix `5874f8d03268` ("Bluetooth: Fix the LE Read
Connection Interval response layout"; mainline, `Fixes:` tag, no `Cc: stable`, not in queue-7.3
at 20:47 UTC). With it applied the SCI cases pass and the whole suite passes 111/111
(`contributions/CO-35-l2cap-ecred-defer-hang-stable/experiments/results-7.3-and-older-2026-10-28.md`). The same stall is what
ended CO-35's first bisect, whose runs ran the whole suite. Ubuntu `7.0.0-42` is not affected (its
`hci.h` has no `0x20a3`).
**Reportable:** probably nothing: the `Fixes:` tag should bring it into 7.3.y through the stable
team's own selection (an inference). Watch queue-7.3 after 7.4-rc1; an option-2 request only if
7.3.y releases go without it. CO-35's request states the fact.

## BT-16 — At three boots the controller came up "already patched", failed LE commands, and Bluetooth was unavailable for the whole boot

**Status 2026-11-13: observed three times (boots `7323fc85`, 11-05, `5e459fa0`, 11-11, and `680c448c`, 11-13 on `7.0.0-43` with the stock btusb); cause not established.**
Found while checking two shutdown verdicts of "HANG"
([`evidence/trials/E3/hang-verdicts-check-2026-11-07/`](../evidence/trials/E3/hang-verdicts-check-2026-11-07/README.md)).

- **When:** boot `7323fc85`, 2026-11-05 19:33:05 to 11-06 15:47:16 (~20 h), `7.0.0-42` with E3. The
  boot before ended with a clean power-off on 11-04 13:53:31; the machine was off about 30 h.
- **Kernel** (`journalctl -b -1 -k`, 19:33:05–07): no `using rampatch file` and no `QCA: patch rome`
  line; `unexpected cc 0x2007 length: 1 < 2`, `Opcode 0x2007 failed: -38`; **`usb 3-3: USB
  disconnect, device number 2`**; re-enumerated as device 4; `using NVM file:
  qca/nvm_usb_00000302.bin`, still no rampatch line; `unexpected cc 0x202f length: 1 < 9`,
  `Opcode 0x202f failed: -38`. Every other boot since 10-23 logs the rampatch and `patch rome
  0x302 build 0x3e8` with no disconnect (`boot-setup-scan-output.txt` there).
- **Source:** `btusb_setup_qca()` downloads the rampatch only when the controller's status lacks
  `QCA_PATCH_UPDATED` (`drivers/bluetooth/btusb.c:3783`, Ubuntu `7.0.0-42`). So the controller
  reported its patch **already loaded**, at both enumerations, after a power-off.
- **Userspace:** the HCI capture of that boot (`hci-20261105-193308.btsnoop`) is 11,599 bytes for
  20 h (others: 64 MB per 15–20 min); `btmon -r` shows `New Index … hci0` at 19:33:08, then
  bluetoothd's `Read Controller Index List` at 19:33:17 → **`Controllers: 0`**, and nothing more
  but one `hciconfig` open at 19:38. Bluetooth was unavailable for the whole boot.
- **At the end:** GNOME Settings' Bluetooth panel opened 15:45:46; 19 kernel rfkill lines
  `name hci0 blocked 0` from 15:45:49 to 15:46:14 with `gsd-rfkill` "change all" events; power-off
  15:46:57. Consistent with the operator trying to switch Bluetooth on (not confirmed).
- **Not BT-1:** no SCO link, no command timeout. The trial closer called it a "HANG" only because
  the installed (pre-2026-09-19) closer probes after bluetoothd has powered the adapter off at
  shutdown; the current passive closer would not flag this boot at all (no timeout).

**2026-11-11 (journal, sysfs and capture reads; `results/laptop-only-work-2026-11-11/bt16-and-trials/`):** none on the boots of 11-06, 11-10 and 11-11. 1 of 11 E3 boots, 1 of 14 boots loading the patch; two E3 boots have no logged start. The first enumeration ran the setup to its end and downloaded nothing, so both status bits were set. The 29 h 38 min off before it is the longest of any patch-loading boot, but 74 s, 4 min and 13 min off did not keep the patch, so plain retention in S5 is unlikely. The start-up `USB disconnect` also occurs on stock boots `54b5b306` and `e9399c8c`, between the Wi-Fi function's enabling and its firmware line, as here. The capture starts 3 s too late; the status byte and `patch_version` are in no record. E3 plus one log line that records them is built, not installed (`tmp/bt16-diag/`).

**2026-11-12, second occurrence (journal, sysfs, debugfs listing and capture reads only; controller not touched):** boot `5e459fa0`, 2026-11-11 18:58:33, `7.0.0-42` with E3 (out-of-tree btusb loaded), the first boot after a clean power-off (boot `e68d6d90` ended 11-11 10:52:16; off about 8 h 06 min, so a long off-time is not required).
- **Kernel** (`journalctl -b 0 -k`): `usb 3-3` 13d3:3503 enumerated as device 2 at 18:58:33; `usb 3-3: USB disconnect, device number 2` at 18:58:34, between ath10k's chip line and its firmware line, as on 11-05; re-enumerated as device 4; `using NVM file: qca/nvm_usb_00000302.bin`; **no `using rampatch file` and no `QCA: patch rome` line**; `unexpected cc 0x202f length: 1 < 9`, `Opcode 0x202f failed: -38` at 18:58:35. Difference from 11-05: no `0x2007` failure line this time.
- **Userspace:** capture `hci-20261111-185837.btsnoop`: `New Index … hci0` 18:58:37, one `bluetoothctl` MGMT open/close 18:58:38–46, bluetoothd 18:58:46 `Read Controller Index List` → **`Controllers: 0`**, then nothing; 11,347 bytes after 20.5 h (11,636 after the operator's attempts). bluetoothd: `read_index_list_complete() Number of controllers: 0` 18:58:46.
- **debugfs:** `/sys/kernel/debug/bluetooth/hci0/` holds only `dut_mode` and `force_poll_sync`; consistent with initialization stopping before the common debugfs entries are created (inference).
- **rfkill:** `hci0` soft 0, hard 0 (not blocked).
- **The operator's attempts (2026-11-12):** GNOME Settings' Bluetooth panel showed "Bluetooth Turned Off" with its switch off; the quick-settings tile stayed off. About 50 `name hci0 blocked 0` kernel lines 15:36:24–15:36:42 and one at 15:42:51, each with `gsd-rfkill`: `GTask cc_rfkill_glib_send_change_all_event … finalized without ever returning (using g_task_return_*())`. Nothing reached the controller. Screenshots kept locally (`tmp/bt16-diag/1.png`, `2.png`; the first shows a network name, so neither is published).
- **Candidate defects and contributions from this incident (none traced in source yet; each needs the source read and the upstream state checked before it becomes a row or a CO):**
  1. *btusb / controller:* after a power-off the controller reports its patch already loaded and `btusb_setup_qca()` trusts the status bits, so no rampatch is sent. Possible kernel change: check `patch_version` against the rampatch file before skipping. Premature until the status byte is recorded (log-line module).
  2. *btusb, diagnostics:* nothing logs the ROM version, patch version or status byte. The log line itself may be upstreamable as a `bt_dev_dbg`/`bt_dev_info`.
  3. *hci core:* one failing optional LE command (`0x202f`, a status-only reply) ends initialization; the device stays registered (`hci0`, rfkill, `New Index` in the monitor) but never reaches mgmt, and the kernel logs no "setup failed" line. Candidates: say so in the log; tolerate failure of optional init commands; check whether a status-only Command Complete is reported as "unexpected length" instead of the controller's error status.
  4. *start-up USB disconnect* of 13d3:3503 between ath10k's chip and firmware lines (11-05, 11-11, and stock boots `54b5b306`, `e9399c8c`): a possible trigger of the inconsistent state; investigation, not yet a defect.
  5. *GNOME Settings (gnome-control-center / gnome-bluetooth):* "Bluetooth Turned Off" with a working-looking switch when rfkill `hci0` exists but bluetoothd has no adapter; should say no adapter is available.
  6. *GNOME Shell quick settings:* the Bluetooth tile toggles silently with no adapter; same root as 5.
  7. *gnome-settings-daemon gsd-rfkill:* `cc_rfkill_glib_send_change_all_event` GTask finalized without a return on every click; a code fix candidate (check upstream first).
  8. *This project's monitoring:* nothing alerted the operator for 20 h; the health tools could flag "hci0 present, Controllers: 0" at boot. The E3 trial for this boot needs its row (and the installed closer may mislabel it "HANG" at shutdown, as on 11-05).
  Not checked before the power-off: whether the index was unconfigured or still in setup (the read-only unconfigured-index query was not run; it needs the operator's word).
- **Not done (operator's call, deferred to a power-off):** the read-only unconfigured-index check; the log-line module. Recovery as on 11-05: full power-off.

**2026-11-13, third occurrence (journal and file reads only; [`results/bt16-third-2026-11-13/`](../results/bt16-third-2026-11-13/README.md)):** boot `680c448c`, 10:41:33, `7.0.0-43` with the **stock** btusb (no module in `updates/`), after a normal power-off and about 4 min 46 s off.
- Kernel: no rampatch line; `USB disconnect, device number 2` at 10:41:33.939; `Opcode 0x200f failed: -71` during it; re-enumerated as device 4; NVM loaded; `unexpected cc 0x202f length: 1 < 9`, `Opcode 0x202f failed: -38`.
- bluetoothd: `Number of controllers: 0`. The operator powered off after a minute. The next boot (`af3f9840`, 11:24, about 41 min off) loaded the rampatch normally.
- New against 11-05 and 11-11: the out-of-tree E3 module is not a condition (stock `-43`), and a short off-time can keep the "already patched" state, so the off-time does not decide it. 3 occurrences now.

**Falsifiers / next:** whether it recurs (scan each new boot: rampatch line present, no
`usb 3-3: USB disconnect` at start-up); whether the laptop powers USB in S5 (a controller keeping
RAM through power-off would explain "already patched"); whether bluetoothd's empty list means the
index was still in setup or was registered unconfigured (`btmgmt info`, the unconfigured index
list, on a recurrence, read-only). **Reportable:** not yet; three occurrences (11-13), no mechanism.

---

## BT-17 — With the patch loaded, an idle controller ignored its next command, was reset off the USB bus, and stayed off until a power-off

**Status 2026-11-12: observed once (boot `08956069`, 2026-11-12 18:03); cause not established.**
Evidence, with every command and its output: [`results/incident-2026-11-12-1803/`](../results/incident-2026-11-12-1803/README.md). That directory has eight focused log excerpts (kernel, userspace, HCI capture decode; addresses replaced). The full journals of the three boots (text and export format) and every capture are kept locally in the git-ignored `archive/incidents/20261112-bt17-controller-off-bus/` (with `SHA256SUMS`).

- **What:** boot `08956069`, `7.0.0-42` with E3, the first boot after a 7.5 min power-off.
  - Start-up was normal (`QCA: patch rome 0x302 build 0x3e8`, no start-up disconnect), so this is **not BT-16**.
  - The controller then sat idle for 161.98 s, with no ACL or SCO link.
  - At the operator's login (18:03:08) bluetoothd removed the greeter's profile UUIDs. The kernel's `Write Class of Device` (`0x0c24`) got **no event of any kind** (capture: last event #120 at 18:00:26.845).
  - `command 0x0c24 tx timeout` at 18:03:10.87.
  - USB resets from 18:03:14.12 failed with `-71`, and the device disconnected at 18:03:16.18. Re-enumeration failed, ending in `unable to enumerate USB device` (18:03:19).
  - The 18:07 **reboot** did not bring it back: in boot `b314ca88` the device is not on the bus (`error -71` at enumeration), while the card's Wi-Fi works.
- **Like BT-1 in shape, unlike it in conditions.** As in BT-1, the first command after a change got no reply, the controller left the bus after a reset, and only a power-off recovers it (BRIEF §0). Unlike BT-1:
  - the patch was loaded (BT-1's cause was the ROM firmware, fixed by `dc16388d45ec`);
  - no SCO stream existed;
  - the change was 162 s of idle.

  It is the first timeout in nine E3 trials and 74 E1/E3 links (`evidence/trials/results.tsv`, E3 #9). So the device-table fix does not cover it, and it gets its own row.
- **The reset path (source, Ubuntu `7.0.0-42`):**
  - `hci_cmd_timeout()` calls `hdev->reset` on the **first** timeout (`net/bluetooth/hci_core.c:1477`).
  - `BTUSB_QCA_ROME` sets `hdev->reset = btusb_qca_reset` (`drivers/bluetooth/btusb.c:4406`).
  - Without a reset GPIO that becomes `btusb_reset()`: `usb_queue_reset_device()` (`btusb.c:1034-1051`).
  - `Failed usb_autopm_get_interface: -16` at 18:03:16.18 shows the path was entered.
  - **Not established:** what issued the first USB reset at 18:03:14.12. `Resetting usb device.` is not in the journal.
  - If it was the kernel's own reset, the same entry that fixed BT-1 also makes the kernel apply, automatically, the action that drove a wedged controller here off the bus in two controlled tests (`EX-023`, the 2026-08-15 boot). That is an inference to test, not a finding.
- **Candidates (not traced, not rows):**
  1. Whether runtime autosuspend was involved. `CONFIG_BT_HCIBTUSB_AUTOSUSPEND=y` and no override is installed (`/etc/modprobe.d/btusb-qca9377.conf.disabled`). The 162 s idle and the first command after it fit a failed resume, but btusb debug output was off, so no record shows whether the device was suspended. The earlier "autosuspend mitigation" claim for BT-1 is retracted (BRIEF §5); that retraction is about ROM firmware and does not decide this case.
  2. The reset-on-first-timeout policy for ROME controllers without a reset GPIO.
  3. The kernel's mgmt status `0x05` "Authentication Failed" for a command that timed out (`-ETIMEDOUT` mapping; check in source).
  4. *This project's trial tool:* `usb_lost` counts every USB disconnect on the machine (E3 #6: 82, all on ports `3-2`/`4-2`, none on `3-3`).
- **Falsifiers / next:**
  - Recurrence on `7.0.0-43` (its stock btusb carries the entry; E3 is not used there).
  - Whether a recurrence follows an idle period again.
  - Whether `power/runtime_status` of the controller's USB device reads `suspended` during idle (a sysfs read, safe).
  - Whether the first reset carries `Resetting usb device.` with btusb debug on.
- **Recovery:** full power-off. **Reportable:** not yet; one occurrence.
- **2026-11-12 22:57, after the power-off** (boot `46cc4812`, `7.0.0-43`, stock btusb, off ~8.4 min since 22:46:44):
  - The controller is back: `QCA: patch rome 0x302 build 0x3e8`, `hci0`, bluetoothd `Number of controllers: 1`.
  - The loaded btusb srcversion is `4B2BD2C14BA4918C28E7208`, equal to `modinfo -F srcversion` of `-43`'s stock `btusb.ko.zst`, and there is no out-of-tree taint line.
  - **The idle controller is runtime-suspended.** `/sys/bus/usb/devices/3-3/power/`: `control auto`, `autosuspend_delay_ms 2000`, `runtime_status suspended`, `runtime_suspended_time 145431` of ~158,500 ms.
  - So every idle period suspends it, and the first command after one resumes it. That fits candidate 1 and is not proof: the same was presumably true on every earlier E3 boot (same Kconfig, no override). Next: whether a recurrence again follows a suspend, which needs btusb debug or a runtime-PM trace.
- **2026-11-13, read from the archived full kernel log (btusb debug was on, from `bt-dyndbg`; the earlier "debug off" line above is wrong):**
  - **The controller was runtime-suspended when the command was sent, and it never resumed.** btusb's `intf %p` prints (`btusb_suspend()`/`btusb_resume()`) show a device suspend at 18:00:28.857, 2.011 s after the last answer, and no `btusb_resume()` before the disconnect at 18:03:16. Monotonic times: suspended 160.83 s; command sent at 178.731; first USB reset at 184.023, 5.291 s later.
  - Excerpts: `results/incident-2026-11-12-1803/excerpt-boot-1-btusb-suspend-cycles.txt` and `excerpt-boot-2-btusb-suspend-cycles.txt`, written by `results/incident-2026-11-12-1803/tools/suspend-cycles.py` (not under `tools/`; corrected 2026-11-16). The boot before (`7e87eae0`, same setup) resumed 8 times, including after suspends of 2,950 s and 4,250 s.
  - **Source reading (hypotheses, not findings):**
    - H1: the first reset is the USB core's reset-resume. `finish_port_resume()` retries a failed post-resume GET_STATUS (5,000 ms timeout) as a reset-resume, since `persist` is 1. That would explain why btusb's `Resetting usb device.` (`bt_dev_err`) never appears.
    - H2: `hci_cmd_timeout()` → `btusb_reset()` waited 5.3 s in `usb_autopm_get_interface()` behind that resume, then got `-EBUSY` (`rpm_resume()`'s parent check), so the command credit came back only at 186.083.
  - **Candidate H3:** mainline `dcaf83ead130` sets `BTUSB_WAKEUP_BROKEN` (no runtime suspend with remote wakeup armed) for MT7922/MT7925 on Ryzen root hubs. It describes the same symptom: unresponsive, resetting the root hub does not help, only a power cycle recovers. This laptop is a Ryzen 7 5825U, and the controller is a direct child of the SoC root hub (`1022:1639`). It is not traced as ours yet.
  - `mgmt_errno_status()` maps `-ETIMEDOUT` to `MGMT_STATUS_AUTH_FAILED` (`mgmt.c:299`): candidate 3 is confirmed in source.
  - Outside source review requested: `reviews/2026-11-13T0003Z-bt17-source-investigation-task.md`.
- **2026-11-13, the outside reviews** (five answers, `reviews/2026-11-13T02*`–`T04*-bt17-source-investigation-reviewer-*-verbatim.md`, each with our checks in its header):
  - **H2 holds**, by all five. The log alone proves it: no `cmd_cnt` line between 18:03:08.8 and 18:03:16.2 although three commands were queued on the ordered HCI workqueue (sixth review).
  - **H1 is the best fit**, by all five. With the xHCI driver's own 40 ms resume drive and the port reset (60 ms) and its recovery (50 ms) that precede the `reset full-speed` line, the fixed waits come to 5,200 ms of the 5,291 ms; about 91 ms is left for scheduling. Open: who started the resume (host or a remote wakeup), and which branch issued the reset.
  - **H3 is a candidate for an A/B test, not a finding**, by all five.
  - **Corrections to our brief:**
    - frame #122 never reached the hardware: `BTUSB_SUSPENDING` was still set, so btusb parked it on the deferred anchor;
    - the capture proves only core send attempts (the monitor copy precedes the `HCI_RUNNING` test);
    - a missing `btusb_resume()` print alone does not prove a failed resume; the failed reset-resume and the disconnect do.
  - **New, verified:** a queued xHCI fix matches the tail of our log (BT-22).
- **2026-11-13, reproduced in emulation** (`results/bt17-emulation-2026-11-13/`):
  - Setup: real btusb (bluetooth-next `da3cc0258`) in a QEMU guest, bound through usbip to an emulated `13d3:3503` (QCA ROME path, full speed, remote wakeup). It stops answering at a chosen resume: GET_STATUS held, then `-71` after the host gives up.
  - **The laptop's sequence comes out step by step, with the USB core debug lines the laptop lacked:**
    - `usb auto-resume`, `finish resume`, `tx timeout` at +2.05 s;
    - MGMT status `0x05` for the class write;
    - `retry with reset-resume`, first `reset full-speed` at +5.38 s (laptop: +5.29 s);
    - four resets, `gone after usb resume?`, `USB disconnect` at +7.43 s (laptop: +7.35 s);
    - `Failed usb_autopm_get_interface: -16` 2 ms later; no `Resetting usb device.`
  - So H1 and H2 hold for this kernel's code when a device stops answering after a host-initiated runtime resume. What made the real controller stop answering is not addressed by this; it needs a recurrence on the laptop.
  - **Found with it:** BT-18, BT-19, BT-20 (btusb) and BT-21 (MGMT); BT-23 reproduced with a widened window; patch candidates in CO-43 (five) and CO-44.

---

## BT-18 — After a successful runtime reset-resume, btusb is never resumed and Bluetooth stays dead

**Status 2026-11-14 (added 2026-11-16 from the `docs/STATUS.md` row `BT-18`): CO-43 D v2 (the reset queued only inside a runtime resume, PM reference held) ran 18 of 18 in the runtime matrix, but it is HELD: it breaks the system-resume rebind (`needs_binding`); the linux-usb question is drafted. The system path was judged by reading only.**

**Status 2026-11-13: reproduced in emulation; fix candidate CO-43 D; not seen on the laptop (there the reset-resume failed).**
- **What:** when a runtime resume fails and USB persist is on, the USB core resets the device. btusb has no `reset_resume` callback, so `usb_resume_interface()` only marks its interfaces for rebinding (`no reset_resume for driver btusb?`). The core rebinds marked interfaces only after a system resume (`usb_resume_complete()`) or a `usb_reset_device()`, not after a runtime resume (`drivers/usb/core/driver.c`, bluetooth-next `da3cc0258`).
- **Effect:** btusb stays bound and is never resumed. `BTUSB_SUSPENDING` stays set and the suspend count is off by one, so every URB is parked on the deferred anchor. The controller answers USB requests, yet Bluetooth is dead until unplug or reboot.
- **Reproduced** (`close-recover` scenario):
  - the resume is started by powering hci0 off (`btusb_close()` takes a PM reference), the device answers again after the reset-resume;
  - the next power-on fails: HCI Reset `0x0c03` `-110` twice, never sent, MGMT status `0x05`;
  - when the resume is started by a command instead, btusb's own reset from the command timeout rebinds it by accident (BT-19).
- **Fix candidate:** CO-43 D, a `reset_resume` that resumes and queues a reset, so the core rebinds btusb and the controller is set up again.
- **D is not to be sent as a fix (outside reviews, 2026-11-13).**
  - **It lets more devices autosuspend:** it opens `autosuspend_check()`'s gate for devices with the reset-resume quirk.
  - **It restarts traffic before the rebinding.**
  - **It still costs two resets.**
  - **Its queued reset can be lost.** The reset work does nothing if `usb_lock_device_for_reset()` fails, for example because the device has autosuspended meanwhile, and D holds no PM reference. And with the callback present, the core no longer marks the interface for rebinding.
  - **Next:** the question goes to linux-usb as a USB core one first, with D as the btusb fallback (`reviews/2026-11-13T1600Z-bt17-patches-reviews-checks-and-plan.md`).

## BT-19 — `btusb_reset()` blocks the HCI workqueue behind a failing resume, and resets a reset-resumed device again

**Status 2026-11-14 (added 2026-11-16 from the `docs/STATUS.md` row `BT-19`): B left a wedged controller dead (6 of 6); B2 removes the block (5.380 s to 0.002 s) and keeps that reset (3 of 3), but needs D, so it is HELD with D v2 (`results/co43-b2-and-runtime-d-2026-11-14/`).**

**Status 2026-11-13: in the laptop's log (H2) and reproduced in emulation; fix candidate CO-43 B.**
- **What:**
  - `hci_cmd_timeout()` calls `hdev->reset` on the ordered `hdev->workqueue` before it restores the credit. `btusb_reset()` first calls `usb_autopm_get_interface()`, which waits for the resume in progress.
  - The command that timed out never reached the controller (still on the deferred anchor).
- **Effect:**
  - the HCI workqueue (cmd, RX, TX work) is blocked 5.3 s on the laptop, 5.4 s in emulation;
  - when the reset-resume succeeds, the waiting reset then resets the device once more (`Resetting usb device.` after the rebinding).
- **Fix candidate:** CO-43 B. Don't reset while `BTUSB_SUSPENDING` is set and the interface is not runtime-active; if it is active although btusb was not resumed (BT-18 without D), reset as before.
- **B is on hold (outside reviews, 2026-11-13).**
  - **Its exception never fires:** our own `ab-recover-1.log` shows it.
  - **It can skip a needed reset.** `tx_in_flight` drops when the USB transfer completes, not at the HCI answer. So a controller can get a command, never answer it, and autosuspend before the timeout fires. B then skips its reset. In BT-17 the command never left; that is not true of every case B's test admits.
  - **The rewrite** waits for the BT-18 decision, and it must tell a deferred command from one that was sent.
  - **Shown in emulation (`dropcmd-wedge`, `results/bt17-emulation-2026-11-13/`).** A controller that got the command and stays silent until a USB reset:
    - recovers unpatched, 3/3;
    - stays dead with B, 6/6, and also after a 60 s settle.

    The power cycle's HCI Resets cannot trigger another reset, because the command timer is not armed while `HCI_RESET` is set (`hci_core.c:4351-4353`).

## BT-20 — `btusb_waker()` swallows a failed resume

**Status 2026-11-14 (added 2026-11-16 from the `docs/STATUS.md` row `BT-20`): CO-43 A has a send package, ready, nothing sent: `A-review-fixes-20261114/` under `send-20261113/` in the CO-43 dossier (it replaces `A/`).**

**Status 2026-11-13: in source; shown in emulation; fix candidate CO-43 A.**
- **What:** the waker returns on a failed `usb_autopm_get_interface()` without a message (bluetooth-next `btusb_main.c:2656`, from `7bee549e197c`, 2009). At the default log level the only trace of a failed resume is the HCI timeout two seconds later, which points at the controller.
- **Fix candidate:** CO-43 A, log the error (except `-EACCES`, a system sleep transition).

## BT-21 — MGMT reports a command timeout as "Authentication Failed"

**Status 2026-11-14 (added 2026-11-16 from the `docs/STATUS.md` row `BT-21`): CO-44 has a send package, ready; the dry runs were OK on 11-14; nothing sent.**

**Status 2026-11-13: in the laptop's log (bluetoothd: "Failed to remove UUID: Authentication Failed (0x05)") and reproduced; fix candidate CO-44.**
- **What:** `mgmt_errno_status()` maps `-ETIMEDOUT` to `MGMT_STATUS_AUTH_FAILED`, since `161510ccf91c` (2021-10-27), with no stated reason. `MGMT_STATUS_TIMEOUT` (0x08) exists.
- **Reproduced:** a new mgmt-tester case, whose emulated controller never answers Write Class of Device, fails on bluetooth-next with 0x05 and passes with the one-line fix. The other 526 mgmt-tester cases, l2cap-tester (144) and smp-tester (8) are unchanged (the logs with their SHA256SUMS were in a work area directory `bt17-mgmt-timeout/` deleted on 2026-11-14; CO-44's package carries the results).
- **Audit:** pairing paths use the HCI status table, not this function, so they are unaffected. bluetoothd only logs the text for the sync-queued commands; nothing in BlueZ depends on 0x05 for a timeout.
- **Wider than the first entry said** (added 2026-12-07, prompted by the defect-discovery owner's review findings; checked in `cache/linux-bt-next/net/bluetooth/lib.c`):
  - The host-side timeout is not the only case: a controller that ANSWERS with HCI 0x08 (Connection Timeout) or
    0x10 (Connection Accept Timeout) is also affected. `bt_to_errno()` turns exactly those two into `ETIMEDOUT`,
    so on the errno path they too come out as Authentication Failed.
  - CO-44's one-line fix covers them. Its complete record (`reviews/2026-12-05T0300Z-…`, lines 65-86) and its
    kernel message ("statuses that bt_to_errno() turns into ETIMEDOUT") already say so; only this entry lagged.

## BT-22 — xHCI: ep0 maxpacket update on a slot left Enabled (another author's fix, queued)

**Status 2026-11-13 (the `docs/STATUS.md` row `BT-22` gives the same state; not re-read upstream since): in the laptop's log (the BT-17 tail); fixed by another author, queued by the xHCI maintainer on 2026-11-09; not ours.**
- **What:** after an Address Device transaction error the slot is left Enabled. `xhci_check_ep0_maxpacket()` then issues Evaluate Context on it (`WARN: invalid context state for evaluate context command`, harmless) and corrupts the input context, so the next Address Device is refused with Parameter Error (`completion code 0x11`).
- **The fix:** "[PATCH] usb: xhci: Fix ep0 maxpacket update on enabled slots", Michal Pecio, 2026-11-09, `<20261109112846.04bfeb0f.michal.pecio@gmail.com>`; "Added to queue" by Mathias Nyman the same day.
- **On the laptop:** the code it fixes is in v7.0 and in Ubuntu's `-42` (no hunk there). Our log has the sequence for the full-speed device at 18:03:15.65–15.97. It made the reset retries fail in a messier way; it did not cause the loss: the device had already failed a descriptor read, and the next boot's fresh xHCI could not read it either.
- **Next:** watch for it in mainline and stable; an Ubuntu backport candidate.

## BT-23 — btusb: a URB can be parked on the deferred anchor after the resume that would send it

**Status 2026-11-14 (added 2026-11-16 from the `docs/STATUS.md` row `BT-23`): CO-43 E has a send package, ready; the dry run was OK on 11-14; nothing sent. It goes first: the rest of the series applies on top of it.** **Corrected 2026-11-23:** E is now 2/3 of `contributions/CO-43-btusb-runtime-resume-failure/series-20261123/`, after the leak fix; the 11-14 package is superseded.

**Status 2026-11-13: race from source (seventh review), reproduced in emulation with the window widened by a debug-only delay; fix candidate CO-43 E; not BT-17.**
- **Reproduced:** `bt23` scenario, with a 400 ms delay after the decision (debug-only module parameter) and a resume forced meanwhile (`power/control=on`):
  - unpatched: btusb's resume ran, the command was parked after it, and the class write timed out after 2.02 s with MGMT 0x05, 3 of 3;
  - with E: answered after the 0.40 s delay, 2 of 2;
  - 20 healthy cycles on the E kernel: 20 of 20, latency unchanged.
- Without the delay the window is a few instructions wide. How often it occurs on real hardware is unknown.
- **What:** `submit_or_queue_tx_urb()` reads `BTUSB_SUSPENDING` under `txlock`, releases the lock, and only then anchors the URB on `deferred`. `btusb_resume()` drains `deferred` and clears the flag under `txlock`. A resume completing in between leaves the URB parked while the device is active, until the next suspend/resume cycle.
- **Fix candidate:** CO-43 E, "Bluetooth: btusb: Anchor a deferred URB under txlock": the anchoring moves into the decision's critical section. The lock order is unchanged: `btusb_resume()` already takes the anchor's lock inside `txlock`.

## BT-24 — btusb: a URB deferred during a failed resume is parked after the scuttle

**Status 2026-11-14: reproduced in emulation and fixed** (STATUS `BT-24`):
- first reproduced on the B2 tree;
- on E it is reached with test-only fault injection standing in for B2's timing window: the
  deferred anchor is left non-empty 3 of 3 without the fix and empty 3 of 3 with it;
- the fix is 3/3 of `contributions/CO-43-btusb-runtime-resume-failure/series-20261123/` (2026-11-23; patch 1 of the superseded `contributions/CO-43-btusb-runtime-resume-failure/send-bt24-bt25-20261114/` before), which drains the anchor
  under `txlock`; evidence in `results/co43-d2-series-bt24-bt25-2026-11-14/` and the package's
  `CHECKS.md`;
- the text below is the 11-13 state.

**Status 2026-11-13: race from source (an outside review of the CO-43 patches, reviewer 7); not reproduced; no fix yet; not BT-17.**
- **What:** on its `failed:` path (an interrupt or bulk URB could not be submitted), `btusb_resume()` (bluetooth-next `da3cc0258`, `btusb_main.c:5075-5080`):
  - calls `usb_scuttle_anchored_urbs(&data->deferred)` without `txlock`;
  - then clears `BTUSB_SUSPENDING` under `txlock`.

  A sender that takes `txlock` in between still sees the flag and anchors its URB on `deferred`. Nothing sends it until the next resume, and an HCI command in it times out.
- **Relation to BT-23:** the same kind of window, on the failure path. CO-43 E closes BT-23's window (successful resume) but not this one.
- **See also BT-25,** on the same scuttle.
- **Next:** an emulator test, a deferred send racing a failed receive-URB submission at resume (`reviews/2026-11-13T1600Z-bt17-patches-reviews-checks-and-plan.md`, finding 17). Then the fix: scuttle under `txlock`, or clear the flag first. The scuttle frees URBs, so which of the two fits is to be decided.

## BT-25 — btusb: discarding deferred URBs appears to leak their skb and setup packet

**Status 2026-11-14: fixed** by patch 2 of `contributions/CO-43-btusb-runtime-resume-failure/send-bt24-bt25-20261114/` (2026-11-23: now 1/3 of `contributions/CO-43-btusb-runtime-resume-failure/series-20261123/`, the leak fix first; the old package is superseded)
(STATUS `BT-25`):
- kmemleak, 3 runs per case, E alone against E with the two patches: 3/3/1, 2/1/2, 5/3/4 and
  2/2/2 leaked objects against 0 in every run;
- the cases are a failed resume with a deferred command, a failed submission in
  `play_deferred()`, a dead device closed, and a dead device powered off;
- the text below is the 11-13 state.

**Status 2026-11-13: confirmed by kmemleak in emulation on the close/disconnect path; from source on the other three sites; not BT-17.**
- **The test:** `results/bt17-emulation-2026-11-13/`, `*-h-kml-*` logs.
  - Healthy controls show 0 unreferenced objects.
  - Dead-device runs leak 1 to 9 objects each: 8-byte setup packets from `alloc_ctrl_urb()`, and skbs from `hci_cmd_sync_alloc()`.
  - One run matched an outside reviewer's prediction of three of each.
- **First suspected from source (ours),** then asked of outside reviewers (`reviews/2026-11-13T1740Z-bt17-open-work-for-outside-reviewers.md`, T3).
- **What a deferred URB owns:** its skb (`urb->context`) and, for an HCI command, its setup packet (`alloc_ctrl_urb()`, bluetooth-next `da3cc0258` `btusb_main.c:2294-2327`). Both are freed only in `btusb_tx_complete()` (`:2072-2101`), and the setup packet also in `play_deferred()`'s cleanup loop (`:5012-5016`).
- **Where they are dropped:**
  - `usb_scuttle_anchored_urbs()` (`drivers/usb/core/urb.c:995-1013`) only unanchors the URBs and drops the anchor's reference. No completion runs.
  - The two scuttles of `deferred` therefore appear to free neither: in `btusb_close()` (`:2238`) and in `btusb_resume()`'s `failed:` path (`:5076`).
  - `play_deferred()`'s cleanup loop frees the setup packet but not the skb.
  - `play_deferred()`'s submit-failure branch does the same (`:4997-5005`; found by an outside reviewer, reviewer 2, and checked).
- **Prior fix, merged:** `19cfe912c37b` "Bluetooth: btusb: Fix memory leak in play_deferred" (Jeffy Chen, 2017, Reviewed-by Oliver Neukum; checked in `cache/linux`). It fixed the URB reference leak and added today's submit-failure branch and cleanup loop. Both free the URB and the setup packet but not the skb, so the skb half of BT-25 dates from that commit at those two sites, and from `7bee549e197c` at the two scuttles. (Corrected 2026-11-13: our prior-art search had called the 2017 work unmerged; outside reviewer 7 cited the merged commit.) An earlier RFC of that series drew the objection *"We cannot silently drop one part of a transmission."* (prior art §4). Whether the fix should report the dropped commands to the HCI layer is open: reviewer 7 advises against an unconditional `hci_cmd_sync_cancel()`, because it acts on the current request, not on the dropped one.
- **Confirmed from the source by two outside reviewers** (reviewers 1 and 2 of the open-work document).
- **When it would happen:** hci0 closed while commands are deferred on a suspended device, or a failed resume with deferred data. Both are rare; each costs at most a few small allocations.
- **Next (the 11-13 plan; done 2026-11-14, see the status block above):** a kmemleak run in emulation that closes hci0 with a command deferred; then a fix together with BT-24 (drain under `txlock`, free with `dev_kfree_skb_any()`).

## BT-26 — 6.1.193: KASAN use-after-free in `hci_connect_le_scan_cleanup` (iso-tester)

**Status 2026-11-23: found, not analysed.** It showed in the current-tips runs of CO-38 and CO-44, in QEMU with
KASAN and lockdep. BlueZ master iso-tester on stable 6.1.193 (`1ca1436ccc68`) reports "BUG: KASAN:
use-after-free in hci_connect_le_scan_cleanup". The report is the same on base and on both patched images, so it
belongs to the line, not to our patches (`contributions/CO-38-read-adv-features-hidden-instances/send-20261123/evidence/tips-20261123/report-diff.txt`).
- **Raw logs:** private backup, `2026-11-23-test-runs/kernel-queue-runs.tar.zst`, `tips2/runs/6.1-*-iso-full.log`.
- **Next:**
  - the case that triggers it (from the log);
  - whether mainline and 6.6+ have a fix 6.1 lacks: a backport candidate, as with BT-9.

## BT-27 — 6.1.193: KASAN use-after-free in `sco_chan_del` (sco-tester)

**Status 2026-11-23: found, not analysed.** Same run set as BT-26. sco-tester on 6.1.193 reports "BUG: KASAN:
use-after-free in sco_chan_del", identically on base and both patched images. This may touch the SCO paths of
CO-02.
- **Next:** the case; whether an upstream fix exists for 6.1 (a backport candidate); whether it relates to CO-02.

## BT-28 — 6.12.119: iso-tester hangs in "ISO Broadcaster Receiver Defer Get BASE - Success", with recursive-locking lockdep

**Status 2026-11-23: found; probably BT-11's 6.12 observation.** In the same run set, iso-tester on 6.12.119
(`e2e4b92c2b2a`) hangs in that case on base and both patched images. The hung-task detector reports the hang,
and lockdep reports "possible recursive locking detected". BT-11 recorded an iso-tester stall with a
recursive-locking warning on 6.12.114, not analysed.
- **Next:** the lock chain from the log, and whether a mainline ISO fix is missing in 6.12.y.

**Also seen in the same runs, already known:**
- **CO-35's L2CAP deferred-accept hang** ("L2CAP Ext-Flowctl Server - Accept 2 Close 1"): on 6.18.65, 6.12.119
  and 6.6.163 with and without our patches. 7.3.6 now carries the fix pair. Older lines: CO-35's backports.
- **6.1's lockdep warning in `discov_off`:** on 6.1.193, as on 6.1.192 earlier the same day.

## BT-29 — ISO broadcast: a user-supplied BIS number is not range-checked before it becomes an advertising instance

**Status 2026-11-25: from source, not reproduced; found by outside reviewers 2 and 3 of CO-38's clean round, and
checked here.**
- **What:** for an ISO broadcast source, `qos_set_bis()` picks a free advertising set in 1 to
  `le_num_of_adv_sets - 1` only when `qos->bcast.bis` is unset (`hci_conn.c:1722`, bluetooth-next
  `f57f78086ab5`).
- **A value set by user space** is passed on: `hci_start_per_adv_sync()` → `hci_add_per_instance()` →
  `hci_add_adv_instance()`, which accepts up to `le_num_of_adv_sets + 1`, the slot the mesh code uses.
- **No check in between:** `check_bcast_qos()` (`iso.c:2078-2122`) checks packing, framing, the IO QoS,
  encryption, options, skip, the timeouts, CTE type and MSE, but not `bis`.
- **Possible effect (unverified):** a broadcast that takes the mesh slot, or a number the controller does not
  have.
- **Not part of CO-38:** both predicates in `read_adv_features()` hide that slot alike.
- **Next:** reproduce with iso-tester (a broadcast source with an explicit BIS of `le_num_of_adv_sets + 1`).
  Then decide whether it is a bug, and fix it separately.

## BT-30 — MGMT Unpair Device: a negative errno is passed where a status byte is expected

**Status 2026-12-04: from source, not reproduced.** Found by outside reviewer 6 of CO-44's first focused round, and
checked here on bluetooth-next `738af1958d2e`.
- **What:** `unpair_device_complete()` (`mgmt.c:3296-3306`) calls `cmd->cmd_complete(cmd, err)` with the raw `int`
  error. The callback's parameter is `u8 status` (`mgmt_util.h:39`; Unpair Device uses `addr_cmd_complete`), so a
  negative errno is truncated into a meaningless status byte.
- **Reachable?** Only for a non-zero `err`. By the reviewer's reading `unpair_device_sync()` always returns 0, so
  only a cancelled entry (`-ECANCELED`) gets there. The reply would then carry status 0x83 instead of an MGMT
  status. Not verified here.
- **Fix candidate:** `cmd->cmd_complete(cmd, mgmt_status(err))`. Other completions pass `mgmt_status(err)`; check
  them all at the same time.
- **Not part of CO-44.**
- **Next:** reproduce with mgmt-tester (cancel a pending Unpair Device, for example by powering off), then decide.

---

## BT-31 — BlueZ master: a peer's profiles are connected while `Device1.Connected` stays false

**Status 2026-12-15: seen once in ten emulator runs, not investigated.** Found while reproducing U36 against
upstream master `7ee714ce5` (`results/u36-emulator-2026-12-15/`, `runs/raw-master-pageback-9-anomaly.log`).
- **What:** a bonded, trusted peer ended the link and connected back 1.4 s later. On host0 the peer's A2DP and
  AVRCP came up (a2dp-sink connected at +1447.5 ms), but bluetoothd logged no `connected_callback()` for the
  new link, logged "Authorization request for non-connected device!?" twice, and `Device1.Connected` was
  still false 15 s later.
- **Rate, 2026-12-15** (`results/u36-emulator-2026-12-15/`, step 3): 2 anomalies in 80 runs with BlueZ master on
  host0 (1 of 60 at the 1.4 s delay, 1 of 10 at 0.2 s, 0 of 10 at 5 s), 0 in 60 runs with 5.72. Too few to say
  the BlueZ version matters; the guest kernel (7.2) is the same in all of them.
- **What the two runs share:** `Auth Complete` for the new link arrives before the host has read the peer's
  features; no Remote Name Request follows; the capture has no `MGMT Event: Device Connected`.
- **Checked 2026-12-15 in the raw log:** the capture itself has no `MGMT Event: Device Connected` for the new
  link, and no Remote Name Request before it as in the normal runs, so the cause is below bluetoothd (the
  first reading here, that bluetoothd lost the event, is withdrawn). In terms of U36, the profiles came back
  in this run too. Upstream's `9d498bc8f` (2026-10-30, "adapter: Don't cancel
  requests of a new link on stale disconnection") touches the same ordering.
- **Next:** provoke it on purpose (a peer that authenticates at once); read the kernel's connection setup for
  this order of events; look for an
  upstream report (GitHub issue 2485 describes A2DP working while the device shows disconnected).

---

**Seen again 2026-12-16, in upstream's own functional-test framework** (`results/u36-emulator-2026-12-15/`,
step 8; no fixture of ours on the peer's side): one of thirty runs of a test in which a bonded peer connects on its
own 15 s after a Disconnect ended with the audio profile connected and `Device1.Connected` false. The daemon's log
has "Authorization request for non-connected device!?" twice and no connected callback for that link. No monitor
trace is recorded there, so the management event's absence is read from the log, not seen. The build carried a
U36 prototype, whose hold had ended 4.3 s earlier; nothing of it was active. Consequence met in practice: a test
that asserts `Connected` after a peer's connection is unreliable on master at about this rate.

**Fixed upstream, found 2026-12-18:** kernel commit `029fb4b08860` ("Bluetooth: hci_event: Fix not emitting Device
Connected event", by the Bluetooth maintainer, dated 2026-12-03, in bluetooth-next) describes this defect: a remote
that connects and asks for authentication early, a security event arriving before the remote features are read, the
connection marked connected, and the management event never sent; it quotes the same daemon line and names BlueZ
issue #2485. It sends the event whenever an ACL or LE connection reaches the connected state. Our emulator guests ran
kernel 7.2, which does not have it. **Not checked:** that our reproducer stops showing the defect on a kernel with
this commit; whether it is queued for stable. So this entry changes from "new" to "fixed upstream, to verify, and a
backport question for Ubuntu 24.04".

**Verified in the emulator, 2026-12-18** (`results/u36-emulator-2026-12-15/README.md`, step 9): on two guest kernels
that differ only by `029fb4b08860`, the reproducer shows the defect in 37 of 100 runs before the fix and in 0 of 100
after; a test in upstream's own framework fails 3 of 30 before and 0 of 30 after; no kernel warning appeared and the
event is never sent twice. **Where the fix is (read 2026-12-18):** only in the Bluetooth development tree; not in
mainline, not in any stable line. The commit it names as the origin, `7967dc8f797f` (November 2024), is in every
stable line from 6.12 on. **State: fixed upstream by its maintainer, verified here; waiting for mainline, then a
stable request for the lines that have `7967dc8f797f`, and the Ubuntu 24.04 question.** Not done: a check that the
laptop's kernel has `7967dc8f797f`; any run on hardware.

## U1–U31 — userspace problems seen during the E1/E3 tests (2026-09-26 →)

| id | one line | state (`STATUS.md`) |
|---|---|---|
| U1 | first codec/profile line unselectable in handsfree mode (GNOME Settings) | observed |
| U2 | volume display/route oddities after a profile switch | observed; **the microphone gain values explained 2026-11-01** from the archived capture: 0.00 is the headset's own 0 (U15), 0.27 and 0.08 are laptop-side `+VGM: 4` and `+VGM: 1` (`contributions/research-2026-11-01/`) |
| U3 | profile priority comparison (WirePlumber, design) | observed, not a defect |
| U4 | GNOME codec row shows a profile/route mismatch | observed, lead weakened |
| U5 | handsfree picks CVSD over mSBC | withdrawn by the operator; the open case (no saved choice) answered from source 2026-11-01: every path picks the best codec (CO-24, `contributions/research-2026-11-01/`) |
| U6 | input meter reads the headset monitor | confirmed; fixed upstream in GNOME 47 (6 commits, apply to 46.7; no Ubuntu SRU). **2026-11-01:** 46.7 does re-target the meter (journal 10-24 08:04:59, 10-29 04:46:01), and Ubuntu's 2-second WirePlumber patch (U19) then destroys it, so on Ubuntu the GNOME fix alone would not help (CO-07 merged with CO-32) |
| U7 | PipeWire skips the SCO setup after a codec switch under an active link | confirmed on one device |
| U8 | earbuds silent in mSBC; `corrupted SCO packet` | observed. **2026-11-01:** no fault on the host side of the HCI boundary (the capture cannot see USB framing, the controller or the air; the same-earbuds E3 test decides). The laptop sent valid mSBC carrying the test sounds, and the microphone stream was complete. Every `corrupted SCO packet` line of the session came at link teardown, none during a call (CO-20's teardown effect). The earbuds' side stays open (`contributions/research-2026-11-01/`). **2026-11-11:** the earbuds receive 100 % CRC-valid mSBC with signal, so the silence is on their side (`results/laptop-only-work-2026-11-11/recordings-mining/`) |
| U9 | no reconnect after rfkill off/on (BlueZ policy) | confirmed, by design |
| U10 | Tronsmart T8 silent on SBC-XQ, audible on SBC (2026-10-11) | observed; the deciding question is open. **2026-11-01:** the captures are in `archive/hci-capture/hci-20261010-230942` and `-004736` (not `archive/bt-trace`); every SBC-XQ test sound was single-channel, so "silent" cannot tell none from one-sided; a fourth test at 01:40:19; the decisive test is designed (CO-08) |
| U11 | a newly connected headset does not become the output (2026-10-13) | confirmed in the log and the source; by design |
| U12 | a microphone opened while A2DP is starting loses A2DP; only Handsfree remains (2026-10-19; again 2026-10-31 and 2026-11-13, the last with the Abort answered) | confirmed in the capture, the logs and the source; fixed upstream in BlueZ 5.80. **2026-11-11:** nine occurrences in the journal, seven not recorded before, three after 11-02 (`results/laptop-only-work-2026-11-11/recordings-mining/`); the remedy is CO-03's backport |
| U13 | a headset known only from its LE advertising cannot be set up: every click pairs over LE, the headset refuses, GNOME shows nothing (2026-10-21) | confirmed in the capture, the log and the source; not fixed upstream |
| U14 | a Bluetooth headset is forced into Handsfree while an application records from any microphone, and a manual return to A2DP is undone when the recording ends (2026-10-21) | confirmed in the log and the source (WirePlumber 0.4.17); fixed upstream by the 0.5 rewrite. **2026-11-11:** 87 automatic switches in the journal, 85 within 3 s of a Chrome input stream (`results/laptop-only-work-2026-11-11/recordings-mining/`) |
| U15 | the MOMENTUM 4 says "mute on" at every hands-free start: it reports a microphone gain of 0 at connect, and PipeWire sends that 0 back as `+VGM: 0` (2026-10-23) | mechanism confirmed in the log, the capture and the state; no upstream quirk entry for this headset. **2026-11-11: the microphone sends digital silence** from 10-20 on, every recorded link to 11-09 (at most 1.7 % signal frames on links of 5 s or more), against 99 to 100 % up to 10-19; the first `AT+VGM=00` is at 10-19 20:17:32; that the far end of a call hears nothing is inferred (`results/laptop-only-work-2026-11-11/`) |
| U16 | after a failed Connect from GNOME Settings, its device search stops for good: the "searching" spinner is gone and no new device appears until Bluetooth is switched off and on (2026-10-23; same pattern 2026-10-11) | confirmed in the bluetoothd debug log, the system bus record and the source (BlueZ 5.72); not fixed in BlueZ master, no duplicate found |
| U17 | after an HFP codec switch whose SCO connect is refused (the CO-02 kernel), the headset is silent for 5 s: PipeWire's retries are immediate and all fail, and only WirePlumber's 5 s idle-suspend of the failed node starts the audio again (2026-10-24) | confirmed in the logs, the HCI capture and the source; not fixed in PipeWire or WirePlumber master, no duplicate found |
| U18 | a headset paired over LE shows "Connected" in GNOME Settings with no audio: Connect resolves its BR/EDR services, then answers success without connecting any, because a connected LE service (GAP, Battery) counts as "one connected" (2026-10-24, Shure AONIC 50) | confirmed in the bluetoothd debug log, the system bus record, the HCI capture and the source (BlueZ 5.72; master the same) |
| U19 | after a headset leaves Handsfree for A2DP, GNOME Settings' Sound panel shows the laptop's microphone as the input but its level meter stays dead: the meter's new stream is destroyed by Ubuntu's 2-second Bluetooth-transition patch in WirePlumber, and the panel never retries (2026-10-24, Shure AONIC 50, twice) | confirmed in the journal, the audio policy log and the source; Ubuntu-only (LP #2122640's patch), upstream WirePlumber not affected. **2026-11-11:** 325 events in the journal, all from GNOME Settings (`results/laptop-only-work-2026-11-11/recordings-mining/`) |
| U20 | in Handsfree the Shure AONIC 50's input volume slider has no effect on the signal: PipeWire sends `+VGM` 15…0 because the headset announced remote volume control, and the level does not change (2026-10-24) | observed by the operator, the `+VGM` commands confirmed in the HCI capture. **2026-11-11, measured in the recording:** the gain steps 15 to 1 do not change the signal, and `+VGM: 0` makes it exactly zero until `+VGM: 4` (10-24 08:04:28 to 08:04:43) (`results/laptop-only-work-2026-11-11/recordings-mining/`) |
| U21 | after forgetting and re-pairing the Shure AONIC 50 it comes up in Handsfree, and GNOME Settings' Sound panel shows **no codec/profile row at all** (not only an unusable first line, as in U1); a disconnect and reconnect gives the same (2026-10-29 ~04:38–04:48) | observed by the operator (screenshot: Output and Input "Handsfree - Shure AONIC 50", no row below); why Handsfree: explained by the logs (below, STATUS); why no row: not known. **Second occurrence 2026-11-16 00:15** (STATUS): no application was recording, and WirePlumber restored its stored `default-profile` entry for the Shure ("Found default profile headset-head-unit-msbc"). So a forgotten device's saved profile surviving the forget is now **observed**: defect (a), WirePlumber state. The row was missing although the card offered five A2DP and three hands-free profiles: defect (b), the same symptom as U4. **Third occurrence 2026-12-17 03:36** (the Shure paired again and connected a minute after the MOMENTUM 4 was disconnected): the card came up in Handsfree (mSBC) at once, while bluetoothd had A2DP connected at the same moment (03:36:05.9); no program changed a profile or a default device that night (the session's protocol log has no such command). **Where the stored choice came from, read in that log:** on 2026-12-14 at 18:28:44 GNOME Settings itself sent the change of the Shure's card to `headset-head-unit-msbc` (one action in its Sound panel), and WirePlumber wrote its `default-profile` file one second later; nothing has changed it since. So a single choice in the Sound panel pins the headset to Handsfree across disconnects, forgetting and re-pairing, and nothing on screen says so. This time the sound did not go to the headset either (U11, its block of the same date): the two together gave "microphone on the headset, sound from the laptop's speakers" (the owner's screenshot of the Sound panel, 03:36:38: Output "Speakers", Input "Handsfree - Shure AONIC 50") |
| U22 | bluetoothd crashed with a bad `free()` on 2026-09-08 10:23:43, when a codec switch arrived while an AVDTP Close was pending: `a2dp_reconfig()` writes to the setup after `avdtp_close()`/`avdtp_abort()` freed it (registered 2026-10-31; investigated as CO-23 event 1, 2026-10-28) | confirmed in the daemon's debug log and the binary; reproduced under ASan on BlueZ master `82667d713949`; not fixed upstream; our fix ready (CO-23) |
| U23 | at bluetoothd exit with an A2DP media endpoint registered, `clear_endpoint()` (`profiles/audio/media.c:300`) reads an `a2dp_sep` that `a2dp_unregister_sep()` already freed (2026-10-31) | ASan report in QEMU guests, 3 of 10 runs of T311 on 5.72 and 2 of 10 runs of T310 on 5.72 with the CO-03 backport (the **reproduction** counts, `contributions/CO-03-bluez-u12-backport/backport/runs/asan-exit-reports.txt`; the Ubuntu-built ASan binaries reported nothing; the later **fix-test** counts, 10 of 10 failing to 0 of 10, are a different experiment, CO-37, and are not comparable to these two; corrected 2026-11-16); **present on master, fix series ready (CO-37, 2026-11-01)**; 2026-11-02: the duplicate `MediaEndpoint1.Release` the series exposed is fixed by a sixth mail (a `released` flag; CO-37 `log.md`); not seen on the laptop, whose build has no ASan |
| U24 | at bluetoothd exit, `discovery_cleanup()` → `invalidate_rssi_and_tx_power()` calls `device_set_rssi_with_delta()` (`src/device.c:6167`) on a device already freed by its D-Bus interface removal (2026-10-31) | ASan report in QEMU guests, twice on 5.72 at the teardown of PipeWire's `test_pipewire_a2dp`; **fixed upstream by `7e3212fa233e`** (in BlueZ 5.88; corrected 2026-11-15, this said "not released"), 5.72 backport ready (CO-37, patch 3 of the Ubuntu bundle); not seen on the laptop |
| U25 | while running: an A2DP endpoint removed while another D-Bus client holds its transport; that client's `Release` then makes `a2dp_sep_unlock()` unregister the removed SEP, which frees the transport under the caller, and the suspend path calls `a2dp_sep_unlock(NULL)` (2026-11-01) | ASan SEGV `a2dp.c:3566` in QEMU guests on master `14bd6ab65`: every run of all four `Release` variants with CO-37's fixes applied (6 or 7 runs each), and of three of the four without them (the fourth hits U23's read first); `a2dp.c:3254` on 5.72, 5/5 in both variants run; **not fixed upstream**; not in CO-37's series; a local a2dp proposal clears it (CO-37 `work/review-20261101/`); not seen on the laptop. **2026-11-01 evening:** that timer proposal is rejected (it leaks the removed SEP and keeps U26); see CO-37 `log.md` |
| U26 | while running: an A2DP endpoint removed while another D-Bus client holds its transport, then the adapter removed, then the endpoint's own client leaves the bus about 1 s later: bluetoothd reads the A2DP server that the adapter removal freed (2026-11-01) | ASan `heap-use-after-free` in `a2dp_remove_sep` (`a2dp.c:3042` on master `14bd6ab65`; the freed object allocated by `a2dp_server_register`, freed by `unload_drivers` from `adapter_remove`), reached from the bus-exit watch; QEMU guests, 10/10 test calls on master, on master with CO-37's fixes, and with the timer proposal; not with either alternative being measured; the counts are in `contributions/CO-37-bluez-media-endpoint-exit-uaf/log.md` (the run directories `u25-settle-20261101/runs/q1-*` were in a work area deleted on 2026-11-14; corrected 2026-11-16); **not fixed upstream**; not seen on the laptop |
| U27 | **5.72 only:** an A2DP endpoint removed while another D-Bus client holds its transport, then the stream goes idle (the peer disconnects, or the power-off at SIGTERM): bluetoothd reads freed memory in `clear_endpoint()` (`media.c:300`, the signature of CO-03's original report) (2026-11-02) | ASan `heap-use-after-free` in QEMU guests: 2 of 2 and 3 of 3 runs on 5.72, on 5.72 with the CO-37 backport, and with the Release flag added; master leaks in this case instead of crashing (the settling runs); **the CO-37 5.72 backport does not cover it**; not fixed; not seen on the laptop (CO-37 `log.md`, 2026-11-02) |
| U28 | btmon with **both** upstream `print_packet()` fixes (`fdbfe0018f6f`, `dca0f10fd560`) can still write past `line[]`: the clamp lets the text fill the buffer to its last byte, then the colour reset (`COLOR_OFF`, with colour on) and the `" %s"` extra text are written with unbounded `sprintf()` (2026-11-02) | **from source** (BlueZ master `monitor/packet.c:885-919`); an outside reviewer reproduced it under AddressSanitizer in an extracted copy of the 5.72 function, not in the package; reachable only when the text fills `line[]`, i.e. widths of 2048 columns or more (`LINE_MAX`); our replay at 3000/5000 columns did not reach it (no colour off a terminal, shorter records); not reproduced with the real binary yet; present on master (CO-11 follow-up F-82) |
| U29 | a headset that no longer accepts the laptop's key: Connect fails as "br-connection-unknown"; after a Forget, the headset is "Not set up" and every click is refused "Pairing Not Allowed" outside pairing mode; GNOME shows nothing either time (MOMENTUM 4, 2026-11-07) | confirmed in the capture, the logs and the source (gnome-bluetooth 46.0 `bluetooth-settings-widget.c:944`, `//FIXME show an error?`; the same on master); the headset's refusals are correct; why it dropped the key (between 11-04 13:06 and 11-06 15:52) is not known; the row was kept alive for three minutes by the headset's own *non-discoverable* advertisements (BlueZ 5.72 `device_update_last_seen()` before the discoverable check); a row staying ≤ 30 s after a switch-off is BlueZ's `TemporaryTimeout` (doubtful as a defect); "br-connection-unknown" traced 11-07: the kernel refuses the A2DP channel with `ECONNREFUSED`, which 5.72's A2DP turns into `-EAGAIN`; **fixed upstream by `a6ac17f0e393`** (5.78), a backport candidate |
| U30 | PipeWire sends HFP gains outside 0 to 15 at link setup (`+VGM: 127`, `+VGS: 119` and others, 2026-10-19 and 10-23) | journal, 2026-11-11; first trace only: 127 equals `SPA_BT_VOLUME_A2DP_MAX` (inferred); `results/laptop-only-work-2026-11-11/recordings-mining/results/pw_out_of_range_gain.txt` |
| U31 | `gsd-media-keys` assertion failures in `gvc_mixer_ui_device_get_id` after "Failed to match stream id" (10-22 to 10-23, the MOMENTUM 4) | journal, 2026-11-11; `gvc-mixer-control.c:1389-1400`; no user-visible effect recorded |

The entries below appear in the order they were written (U6 before U5, U9 before U8).

*Note, 2026-11-16: `U21` to `U28`, `U30` and `U31` (and the mesh issues `M-1` and `M-2`) have a row in
the table above and in `docs/STATUS.md` but no section of their own in this file. Their evidence
is in the dossiers the rows name (`CO-23` for U22; `CO-37` for U23 to U27; `CO-11` for U28;
`CO-12` for M-2; the `results/laptop-only-work-2026-11-11/recordings-mining/` files for U30 and
U31) and, for U21, in `evidence/sessions/20261116-002107-shure-paired-in-handsfree-no-codec-row/`.*

**Status:** leads, not findings. Each item mixes what was **measured** with what the operator
**reported** from the UI or by ear; every statement below carries its source:
**[log]** — read from `wpctl`/`pw-cli`, the kernel log or sysfs at the time;
**[operator]** — the operator's account, not independently confirmed;
**[inference]** — reasoning from the two, to be tested.
**Reportable:** only after the [operator] parts are confirmed — to PipeWire/WirePlumber or
GNOME Settings, **not** as kernel or controller defects: the SCO links of that session were
all set up and hung up cleanly **[log]** (`EX-056`).

**Automatic record since 2026-09-26 23:02:** `scripts/bt-audio-policy.py` logs every change of
profile vs routes (`MATCH`/`MISMATCH`), default sink/source, volumes/mute and capture
streams to the journal (`journalctl -u bt-audio-policy`) — the [log] side of U1–U5 now
accumulates from ordinary use; the operator marks a UI moment with `bt-mark`.
Snapshot commands (as the desktop user): `wpctl status`; `wpctl inspect @DEFAULT_AUDIO_SOURCE@`;
`pw-cli enum-params <device-id> EnumProfile` and `… Profile`. PipeWire 1.0.5, WirePlumber
0.4.17, GNOME Settings 46.7, BlueZ 5.72 (Ubuntu 24.04 packages, `dpkg-query`; corrected
2026-09-26 — an earlier line said WirePlumber 1.0.5). Headset: `MOMENTUM 4` as the node name **[log]**
(Sennheiser **[operator]**).

- **U1 — the plain "Headset Head Unit (HSP/HFP)" entry.**
  **[log]** PipeWire offers a generic `headset-head-unit` profile (index 3) beside
  `headset-head-unit-cvsd` (260) and `-msbc` (261); at 22:07 the kernel log shows five SCO
  links torn down and set up again within 20 s, all answered.
  **[operator]** selected for output it gives no sound; selected from the input side it does
  not stick and falls back to a codec-specific entry.
  **[inference]** the generic entry is an automatic choice that resolves to CVSD/mSBC, offered
  by the UI as if selectable. **To confirm:** the minute of one output-side attempt, then
  whether any `opcode 0x0428` appears at that minute.
- **U2 — "mute on" after switching to handsfree.**
  **[log]** at 22:04 the headset's handsfree source was at volume **0.00**; at a later check
  the same evening (after 22:07, exact time not recorded) it read 0.27.
  **[operator]** the headset announced "mute on".
  **[inference]** HFP carries source volume to the headset as microphone gain, and gain 0 is
  announced as mute. **To confirm:** the RFCOMM `AT+VGM` value in the capture at the switch.
  **[log] 22:55:59:** source volume **0.08** (`wpctl get-volume`), **not muted** (no
  `[MUTED]`; route `mute` false), route linear volume 0.000482 — so the volume moved
  0.00 → 0.27 → 0.08 over the evening **with no recorded user action** for the last two.
  **[screenshot]** the panel draws a crossed microphone at that level — it reads as muted
  while the stream is not. **[inference]** something other than the user sets it —
  possibly the headset reporting its microphone gain over HFP (`+VGM`); the capture can say.
- **U3 — calls use the laptop's internal microphone.**
  **[log]** at 22:04 WirePlumber's *configured* default source was the internal analog input,
  and Chrome played to the headset in handsfree mode while its input stream read the internal
  microphone (`SN6140 Analog`). Later the configured default was the headset input
  (`bluez_input…`, codec `msbc`), and a GNOME Settings capture stream was active from the
  headset source — so choosing it in the UI rewrites the saved default, and the headset
  source carries a live stream.
  **[operator]** the headset microphone picks up sound (level meter moving).
  **[inference]** a default-policy problem, not a broken microphone: the saved choice
  outranks the newly connected headset. Not measured: whether the stream carries sound rather
  than silence (that needs a short recording — only with the operator's consent).
  **Proposed report (operator's position, 2026-09-26):** selecting a handsfree device should
  make its microphone the input too — that is what the user is choosing, and what phones do;
  keeping the laptop's internal microphone is counterintuitive, whatever the reason for it.
  **[log]** the headset source carries `priority.session` 2010 and the internal microphone
  (`alsa_input…analog-stereo`) 2009 (`wpctl inspect`, 2026-09-26) — the headset ranks higher,
  yet the saved *configured* default wins. **Before filing:** search
  WirePlumber's tracker for the existing discussion and any setting (the behaviour may be
  deliberate), and confirm the [operator] part above with a measured recording; target
  WirePlumber, with GNOME Settings as a possible second party (it writes the saved default).
- **U4 — the Codec ("Configuration") dropdown disappears from GNOME Settings.**
  **[log]** at 22:04:36 PipeWire offered all eight profiles for the device (off, three
  handsfree, four A2DP), all available, active `headset-head-unit-cvsd`.
  **[operator]** at that moment the dropdown was missing, and it returns after switching the
  output device away and back.
  **[inference]** GNOME Settings does not refresh its profile list; the data was there.
  **Second capture, 22:55:59.** **[screenshot]** (`tmp/ui-screenshots/2026-09-26T2255-…png`,
  local, sha256 `b08cab16…`): output and input both "Handsfree — MOMENTUM 4", **no
  Configuration row**, input slider at the far left with a crossed microphone icon.
  **[log]** at that moment: all eight profiles offered and available; active profile
  `headset-head-unit-msbc` (index **261**), `save` true; but both active **routes**
  (`headset-hf-input`, `headset-hf-output`, `pw-cli enum-params <dev> Route`) report
  `profile` **3** — the plain `headset-head-unit` entry — with `profiles` [3, 260, 261].
  **[inference]** the panel may hide the Configuration row when the active profile (261)
  differs from the profile its active port claims (3); the same mismatch may be why the plain
  entry "does not stick" (U1). Sharper than "does not refresh", still to be confirmed in the
  panel's source (libgnome-volume-control / the PulseAudio-compatibility layer).
  ⚠️ **Weakened, 23:10:** `bt-audio-policy.py` shows the same kind of mismatch in **A2DP** mode
  too (active `a2dp-sink#10`, route claims #2) — routes appear to name the base profile of a
  codec variant as a rule. So the mismatch is probably PipeWire's normal representation, not
  the cause; U4 stays "panel does not refresh" until the recorder shows a state that differs
  at the moments the dropdown is missing (mark them with `bt-mark`).
  **2026-10-21, a new trigger (Shure AONIC 50):** **[operator]** 07:14, no Configuration row
  for the Shure. **[log]** Since 06:48:03 every profile change was WirePlumber's own (`U14`'s
  auto-switch and its "restores": 06:48:03, 06:49:37, 07:00:09, 07:08:17), each
  `setting profile 3 codec:257` (the plain `headset-head-unit` index with mSBC as a codec
  parameter); earlier, after the operator picked the mSBC entry in GNOME Settings itself, the row
  showed "mSBC". Consistent with the panel not refreshing when the profile is changed behind it
  (`cc_profile_combo_box_set_device()` returns early for an unchanged device, GNOME 46.7
  `cc-profile-combo-box.c:96`, `CO-17`); not yet shown that this is the only cause.
  **2026-11-13, during U12's third occurrence: the refresh explanation does not cover it.**
  - **[operator]** 14:33 (screenshot shown in the session, not saved as a file): output "Handsfree - MOMENTUM 4", no Configuration row.
  - **[state]** The card offers three hands-free profiles, all available, with
    `headset-head-unit-msbc` active (`EX-092`). So a codec choice existed.
  - **[log]** WirePlumber's switch to that profile was at 14:19:53.481 (`EX-090`).
  - **[state]** The running GNOME Settings process (pid 56051, `gnome-control-center bluetooth`)
    started at 14:21:11 (`ps -o lstart`). That is after the switch, so this panel never saw a
    profile change behind it.
  - **[inference]** Something else hides the row. Candidates: the card has no A2DP profile at
    all, or the active route names the base profile (3) while profile 261 is active. Neither is
    traced in the panel's source.
  - Raw: `archive/incidents/20261113-a2dp-lost-third/`.
  **2026-11-16 00:16, the Shure again (U21's second occurrence, STATUS):** no Configuration row.
  - **[state]** The card offered all five A2DP profiles and three hands-free ones, all available, so
    "the card has no A2DP profile" is ruled out for this case.
  - **[state]** The active route names the base profile again (`bt-audio-policy.py`: MISMATCH,
    active 261, route 3).
  - **[state]** The GNOME Settings process predates the device; the device was new to it, and
    its profile went off → `headset-head-unit-msbc` within 6 ms at connect.
  - **Still open:** the route's base profile versus a missed update at connect. Next: read
    libgnome-volume-control's row logic against this state.
- **U6 — GNOME Settings' input level meter shows nothing for the internal microphone.**
  **[operator]** 23:10: internal microphone selected in the panel, loud sounds, the input
  level indicator does not move; with the headset's handsfree microphone it does.
  **[log]** 23:10:17 (`bt-audio-policy.py --once`): the headset in A2DP (no microphone); the
  *actual* default source is the internal microphone (volume 0.53, not muted) while the
  *configured* one is still the headset input, which does not exist in A2DP; the **only**
  capture stream GNOME Settings holds reads **"monitor of MOMENTUM 4"** — the headset's
  output monitor, not the internal microphone. ALSA mixer (`amixer -c 1 contents`): `Capture
  Switch` on, `Capture Volume` 80/80, `Internal Mic Boost` 3/3.
  **[inference]** the meter is attached to the wrong node: after the switch the panel keeps
  a stream on the headset's monitor and never opens one on the new default source, so it
  cannot show the internal microphone. Not measured: that the internal microphone carries
  sound (needs a short recording, only with consent).
  **[source, 2026-10-03]** located upstream: in GNOME Settings 46.7 the input meter's stream
  is re-targeted from gvc's active-input signal only while the slider holds no stream
  (`panels/sound/cc-sound-panel.c`, `input_device_update_cb`), so once it held the headset's
  handsfree source it is never moved to the internal microphone; and the single capture
  stream the recorder saw is most plausibly the *output* meter on the headset's sink monitor,
  with the input meter holding nothing. Fixed upstream by the 2024-03-07 series
  `215289935`, `a74bc5a84`, `bf6f72278`, `afec106a8`, `3aeb837cb` plus `0da10f03a` (all
  `panels/sound/`, first release 47.0; 46.7 and 47.0 ship the same gvc); not in any Ubuntu
  24.04 revision through `1:46.7-0ubuntu0.24.04.6`. Full check with commands:
  [`userspace-upstream-check-2026-10-03.md`](userspace-upstream-check-2026-10-03.md). Next: one
  recorder reading with the panel open (one capture stream predicted on 46.7, two on 47),
  then a Launchpad SRU request quoting the six commits.
- **U5 — switching to handsfree picks the lowest-quality codec** *(first impression;
  withdrawn by the operator the same evening — see the correction below)*.
  **[log]** PipeWire ranks the handsfree profiles `headset-head-unit` 1, `-cvsd` 2, `-msbc` 3
  (`EnumProfile` priorities). At 22:04:36 the active profile was `headset-head-unit-cvsd`
  with `save` **false**; at a later reading, after the operator chose mSBC, it was
  `headset-head-unit-msbc` with `save` **true**. CVSD is narrowband (8 kHz) and mSBC
  wideband (16 kHz) by the HFP specification.
  **[operator]** selecting handsfree in the UI lands on CVSD, and the sound is very poor.
  ⚠️ **Operator's correction, 22:28 the same evening:** after switching handsfree ↔ headset
  several more times, *"it seems like the better codec is being selected"* — the operator
  withdrew the first impression and asked for it to be recorded, as the reason reports need
  logs. **[log]** 22:21–22:26: 15 SCO links, 10 mSBC (`evt 5`) and 5 CVSD (`evt 4`) — the log
  cannot tell automatic choices from explicit picks; active afterwards: `-msbc`, `save` true.
  **[log] the mechanism** — WirePlumber's state (`~/.local/state/wireplumber/`, read-only):
  `policy-bluetooth` keeps a per-device `saved-headset-profile`, and `default-profile` the
  device's profile; for this headset both read `headset-head-unit-msbc` at 22:28 (other
  paired devices: `-msbc` for most, `-cvsd` for one, `a2dp-sink` for several). A handsfree
  switch restores the profile last used on that device.
  **[inference] revised:** not "handsfree picks the worst codec" but "handsfree picks what
  was last used on this device"; the CVSD at 22:04 was presumably that device's saved choice
  at the time (the files keep no history). **Open, and the only reportable part:** what the
  policy picks for a device with **no** saved profile — needs a device never switched to
  handsfree before, or its saved entry removed (operator's decision: it changes saved
  preferences), then one switch and the log.

- **U7 — after an HFP codec switch made while a SCO link is up, no new SCO link is set up
  (silence in the new codec).** Found 2026-09-29 with Lenovo `联想thinkplus-GM2 pro` earbuds
  under E1; the operator's report was "Test sound does not play".
  **[log]** the sound stream exists and is routed: `bt-audio-policy` logs
  `playback-node[gnome-control-center]: Mono target=- role=Test` and
  `playback[gnome-control-center]: 联想thinkplus-GM2 pro` at 02:30:40, :47, 02:31:03, :14, :38.
  **[log]** the HCI capture (`scripts/capture-window.sh <capture> "2026-09-29 02:30:40"
  "2026-09-29 02:31:45" 'RFCOMM|[+]BCS|Synchronous|Disconnect'`), three codec switches in a row:

  | time | switch | SCO up at the time? | RFCOMM | HCI |
  |---|---|---|---|---|
  | 02:30:44.995 | mSBC → CVSD | **yes** (mSBC handle 19) | `+BCS: 1` → `AT+BCS=1` → `OK` → `+CIEV: 2,1` → `+VGS`/`+VGM` (twice, 1.5 s apart) | **`Disconnect` of handle 19, then no `Setup Synchronous Connection` at all** |
  | 02:30:59.743 | CVSD → mSBC | no | `+BCS: 2` → `AT+BCS=2` → `OK` → `+CIEV: 2,1` | `Setup Synchronous Connection` 30 ms after `OK` → eSCO **Transparent**, handle 20 |
  | 02:31:12.238 | mSBC → CVSD | **yes** (handle 20) | as the first | **`Disconnect`, then nothing** |

  and the reference switch at 02:27:32 (mSBC → CVSD with **no** SCO up, the previous link having
  ended at 02:26:55): `+BCS: 1` → `AT+BCS=1` → `OK` → `+CIEV: 2,1` → `Setup Synchronous
  Connection` at +30 ms → eSCO **CVSD** handle 18, 171 s of audio.
  **[log]** the kernel's SCO socket debug is off (`sco.c` has no `=p` in
  `dynamic_debug/control`), so the absence of a `connect()` attempt is read from the HCI
  capture, not the kernel log. **[operator]** the mono test sound was heard in CVSD at ~02:27:3x
  (link 18 up) and not at 02:30:47 / 02:31:14 / 02:31:38 (no link).
  **[inference]** PipeWire 1.0.5's native HFP backend sets the new SCO up as part of the codec
  switch (30 ms after the headset's `OK`), and skips that step when the switch had to tear an
  existing SCO down first — the disconnect and the negotiation overlap (`Disconnect` completes
  between `+BCS:` and `AT+BCS=`). A later acquire by a stream does not recover it: the test
  stream and the panel's meter both linked and no setup followed. **Not a controller or kernel
  defect**: no HCI command was issued for it to fail.
  ⚠️ **Corrected 2026-10-21:** the sentence above is wrong about the kernel. The kernel is what
  issues no command. `hci_connect_sco()` hands a new connect the old eSCO connection while its
  Disconnect is pending (that connection stays `BT_CONNECTED` until the Disconnection Complete),
  sends no setup, and `sco_connect()` marks the new socket connected at once; the completion then
  closes it with `ECONNABORTED`, and PipeWire 1.0.5 does not retry. Source reading by four outside
  reviewers, checked here: `reviews/2026-10-21T0033Z-source-investigation-reviewers-2-4.md`, RV1;
  the work: `contributions/CO-02-sco-connect-reuses-closing-link/`. Still to be shown by a
  reproducer. **To confirm:** with the Sound panel
  closed (its meter keeps the SCO up), switch codec by `pactl set-card-profile` once with the
  SCO idle and once while a stream plays; and read PipeWire master's `backend-native.c` codec
  switch path (`rfcomm_hfp_ag_set_codec` and what follows `AT+BCS`) for a fix after 1.0.5.
  Reportable to PipeWire once confirmed, with this capture excerpt.
  **[log] 2026-10-01, E3 boot, MOMENTUM 4:** two mSBC → CVSD switches made with the mSBC link
  up (00:54:45, 00:55:27) both got their CVSD link within 0.2 s (`sco-ledger.sh 0`). So the
  skipped setup is **not** universal; on the earbuds the headset's `AT+BCS=` reply arrived
  after the old link's `Disconnect` had completed — the MOMENTUM's ordering at those two
  switches is the comparison to read next (`capture-window.sh`). Device-dependent timing in
  PipeWire's switch path, still a PipeWire matter.
  **[log] 2026-10-03 — the comparison, read from the retained captures (`EX-060`,
  `scripts/sco-switch-windows.sh`).** The "`Disconnect` completes between `+BCS:` and
  `AT+BCS=`" above was the *Command Status* of the Disconnect; the *Disconnection Complete
  event*, which is when the old link is actually gone, comes much later on the earbuds:

  | switch | `Disconnect` status | headset `AT+BCS=` | AG `OK` | old link's Disconnection Complete | `Setup Synchronous Connection` |
  |---|---|---|---|---|---|
  | earbuds 02:30:44.996 | +2 ms | **+16 ms** | +17 ms | **+177 ms** (handle 19) | none |
  | earbuds 02:31:12.238 | +3 ms | **+30 ms** | +30 ms | **+205 ms** (handle 20) | none |
  | MOMENTUM 00:54:45.331 | +5 ms | +67 ms | +67 ms | **+39 ms** (handle 3) | +91 ms (24 ms after `OK`) |
  | MOMENTUM 00:55:27.444 | +5 ms | +75 ms | +75 ms | **+46 ms** (handle 7) | +101 ms (26 ms after `OK`) |

  So the one thing that separates failure from success is whether the old link's
  Disconnection Complete has arrived **before** the headset answers: the MOMENTUM takes
  ~70 ms to reply and its link is gone in ~40 ms; the earbuds reply in 16–30 ms and their link
  takes ~200 ms to go. PipeWire's new node is acquired, and its SCO `connect()` issued, about
  25–30 ms after `OK` in the working cases — on the earbuds that moment falls **inside** the
  old link's teardown, and no `Setup Synchronous Connection` ever follows.
  **[inference]** the earlier reading "PipeWire skips the setup" was wrong in mechanism: PipeWire
  does the same thing every time (free the old transport, create the new one, let the first
  acquiring node call `connect()`); what differs is that on the earbuds that `connect()` is
  issued for a peer whose previous SCO link is still being torn down, and nothing retries once
  the teardown completes. PipeWire master (`702a11de5`, 2026-09-28) keeps the same design; no
  commit since 1.0.5 addresses it, and the nearest tracker item (#5467, fixed 2026-09-30) is a
  different mechanism ([`userspace-upstream-check-2026-10-03.md`](userspace-upstream-check-2026-10-03.md)
  §U7). Reportable to PipeWire now, with this table and the exhibit: a connect issued during
  the previous link's teardown is never retried. How the host handles a SCO connect that
  overlaps the previous link's teardown is examined separately before anything is said about it.
- **U9 — after Bluetooth off → on, the headset is not reconnected.** Marked by the operator
  01:02:31 ("the headset is on my head, why not connect to it?").
  **[log]** 01:00:03 rfkill soft-block (`RFKILL event … soft 1`), the MOMENTUM disconnected
  with `reason 21`, `plugins/policy.c:disconnect_cb() reason 21`; 01:00:06 unblock and `Set
  Powered`; no connection attempt by anyone in the next 2.5 min (`bluetoothd` log,
  `bt-audio-policy`: no device). **[log]** BlueZ 5.72 `plugins/policy.c:743` reconnects only
  for `MGMT_DEV_DISCONN_TIMEOUT` and `LOCAL_HOST_SUSPEND` (link loss and system suspend); a
  disconnect caused by the local adapter being switched off is not one of them, and nothing in
  BlueZ or the desktop connects known audio devices when the adapter comes back.
  **[inference]** a policy gap, not a fault: phones reconnect the last audio device when
  Bluetooth is re-enabled; BlueZ leaves it to the headset, which did not page us. Possible
  suggestion to BlueZ (policy plugin: on power-on, attempt the devices that were connected at
  power-off) — check the tracker first for a prior decision.
- **U4/U1, operator marks 2026-10-01:** 00:25:51 "the Configuration line disappears for a
  moment when you change the selection" — consistent with U4's mechanism (the row is hidden
  while the combo row's device object is swapped, then re-evaluated). 00:59:41 "three lines in
  the dropbox, the first not selectable" — U1 as shipped in PipeWire 1.0.5 (the codecless entry;
  removed upstream in 1.2). Both [operator], both explained by the source already read.
- **U8 — mSBC on the Lenovo earbuds: link up, data flowing, nothing audible** *(lead)*.
  **[log]** at 02:30:40 and 02:31:03 the test stream was linked to the earbuds' sink while an
  mSBC (Transparent) eSCO link was up and carrying host TX (`len 27 mtu 9` buffers: 5,761 on
  link 02:30:27, 4,211 on 02:30:59) and RX; the kernel logged `corrupted SCO packet` ×6 during
  the earbuds' mSBC links and once at teardown of handle 20; the same message appeared on the
  first E1 boot with the MOMENTUM (21:53:23, an mSBC link) and not on the last stock boot (whose
  mSBC links lived under 10 s). **[operator]** nothing heard in mSBC; CVSD (when its link exists)
  audible. **[inference]** either the earbuds do not decode what this host sends over alt 1
  (framing / the 3×9-byte split), or the corrupted-packet path drops the RX side; the two are
  separable by whether the *microphone* side works in mSBC. **To confirm:** the MOMENTUM's test
  sound in mSBC on this boot (if audible there, U8 is earbud-specific); then E3 with both.
  **[operator] 2026-10-01, E3 boot, MOMENTUM 4:** "all checked modes are audible now, in both
  headset and handsfree modes" (A2DP; handsfree mSBC and CVSD) — the only exception being U1's
  unselectable first line. **[log]** the same session: 7 SCO links (2 mSBC, 5 CVSD), 7 hang-ups
  answered, 0 timeouts, and no `0x2005` or `tx timeout` on the boot; no `corrupted SCO packet`
  during the MOMENTUM session — one appeared later that boot during a Shure mSBC link
  (03:01:19, `EX-057`), so the message is not earbud-specific either.
  So mSBC audio on this host is fine with the MOMENTUM under the exact upstream entry; U8 is
  earbud-specific unless the earbuds also go silent on E3 (as of 10-01 that was the next test;
  it was answered by the 11-11 recordings, the dated state below).
  **State 2026-11-16 (from `docs/STATUS.md` and the CO-18 row of `contributions/README.md`):**
  the recordings mined on 11-11 show the earbuds receiving 100 % CRC-valid mSBC with signal, so the
  silence is on their side; CO-18 was dropped as a kernel item (research 2026-11-01); the
  `corrupted SCO packet` lines are CO-20's teardown effect. U8 stays open on the earbuds' side: a
  10 s test sound in handsfree mSBC, written when E3 still ran (E3 is retired).
- **U10 — Tronsmart T8 silent on SBC-XQ, audible on plain SBC** *(observed, 2026-10-11)*.

  **What was seen and sent:**
  - **[operator]** 2026-10-11 around 00:35: choosing SBC-XQ in GNOME Settings silences the speaker, and switching back to SBC brings sound back.
  - **[log]** BlueZ's cached endpoint record for the T8 lists three SBC endpoints and no other codec. Each takes every channel mode, Dual Channel included, at bitpool 2 to 53.
  - **[log]** Both configurations are accepted and stream: Set Configuration, Open and Start are all answered with accept.
    - Plain SBC: 48 kHz joint stereo at bitpool 53, 119-byte frames, 357 kb/s.
    - SBC-XQ: 48 kHz Dual Channel at bitpool 39, 168-byte frames, 504 kb/s.

    So the speaker neither refuses the configuration nor fails to start the stream.
  - **[log]** `scripts/sbc-frame-levels.py` reads each SBC frame's scale factors in the captures. A frame with all of them zero is encoded silence.
    - Real signal was sent only during the Settings test sounds. On SBC-XQ that includes 00:34:43 to 00:34:47, 00:35:04 to 00:35:08 and 00:38:51 to 00:38:54 (858 Dual Channel frames).
    - Chrome's playback carried only encoded silence, both on SBC (00:40:19 to 00:50:20) and on SBC-XQ (00:51:56 to 00:52:29).

    So Chrome's audio never reached the link. Only the test sounds can decide the question.

  **Why SBC-XQ is offered at all:**
  - **[log]** The speaker advertises Dual Channel and bitpool 53, and PipeWire builds SBC-XQ from exactly those two. BlueZ passes the capabilities through, and the desktop shows what PipeWire offers.
  - **[log]** This is not new to the project. `EX-030` (2026-08-17), an A2DP dropout on the same speaker, has bluetoothd configuring the `sbc_xq` endpoint.

  **Readings:**
  - **[inference]** If the SBC-XQ test sounds were silent, the speaker accepts a configuration it cannot play. Either Dual Channel or 504 kb/s is the limit; a forum report of a Windows driver going silent above about 354 kb/s (relayed by an outside reviewer, not checked here) points at the rate.
  - **[inference]** Bluetooth audio has no feedback path, so the host cannot notice either way. PipeWire's per-device quirk list (`no-features = [ sbc-xq ]` in `bluez-hardware.conf`) is how such devices are handled today.
  - An outside reviewer's investigation (2026-10-11) proposed the same decoder limit. Its claim that the T8 offers AAC is not supported by this unit's cached record.

  **Next:**
  1. The operator plays only the Settings test sound on each mode, with a `bt-mark` after each.
  2. Separate Dual Channel from the bitrate: Dual at a low bitpool, joint stereo at a high one.
  3. Read PipeWire's decision path: when it offers SBC-XQ, who added it and why, and how the quirk entries came in.

  **Evidence:** HCI captures `bt-20261011-001745` to `bt-20261011-004946`, kept in `archive/bt-trace/` (git-ignored; real addresses inside).

  **State 2026-11-16:** unchanged; the `docs/STATUS.md` row `U10` still waits for the operator's test sound per mode; the Next list above is still the plan. Its dossier is `contributions/CO-08-pipewire-u10-sbc-xq/` (the decisive test is the operator's 10-minute marked A-B-A-B test).

- **U11 — a headset that has just connected does not get the sound** *(confirmed in the log and the source, 2026-10-13; by design)*.

  **What happened:**
  - **[operator]** Shortly before 01:07 on 2026-10-13, the operator switched the MOMENTUM 4 off and the Shure AONIC 50 on. The AONIC 50 connected, but the sound stayed on the laptop. GNOME Settings showed it connected, not selected.
  - **[operator] The position:** connecting a headset means you want the sound there. You should not need to remember settings for it. Anything else is counterintuitive, whatever its reason. The operator has met this many times, and it is an annoyance every time.

  **[log] The timeline,** from WirePlumber's own debug log in the desktop user's journal (WirePlumber 0.4.17). Node names are written with the device name in place of the address.
  - **00:53:44:** the MOMENTUM 4 connects. At 00:53:48 it gets `a2dp-sink`. From 00:54:26 every stream gets `default target picked: bluez_output.<MOMENTUM 4>.1`.
  - **01:01:00.89:** the MOMENTUM 4 disconnects. From 01:01:00.686 the picks read `default target picked: alsa_output.pci-0000_03_00.6.analog-stereo (52)`, the laptop's own output.
  - **01:01:56:** the AONIC 50 connects. It drops at 01:01:58 and connects again at 01:02:04.26.
  - **01:02:04.79:** `Setting profile a2dp-sink on bluez_card.<AONIC 50>` (LDAC), and the node `bluez_output.<AONIC 50>.1` is created. So the Bluetooth side worked: the output existed.
  - **01:02:09 to 01:06:58:** every stream picks the laptop's output: GNOME Settings at 01:02:09 and 01:02:10, Mutter at 01:02:52, Chrome at 01:03:30 and 01:06:53.
  - **No explicit choice was made tonight.** This boot's journal holds a single `SET_DEFAULT_SINK`: GNOME Settings choosing the MOMENTUM 4 on 10-11 at 16:31:06, 3 s after Settings opened. It has no stream move at all. WirePlumber's state file `~/.local/state/wireplumber/default-nodes` was last written on 10-11 at 16:31:07.

  **[source] The rule.** WirePlumber 0.4.17, `modules/module-default-nodes.c`, `find_best_media_class_node()`. Each available output scores its `priority.session`, plus a bonus:
  - **+340,000** (`20000 * (N_PREV_CONFIGS + 1)`) if it is the configured default;
  - otherwise **+(16 − i) × 20,000** if it is at position *i* in the stack of earlier choices (`N_PREV_CONFIGS` 16).

  A newly connected output gets nothing for being new.

  **[log] The stack in the state file:** the configured default and position 0 are the MOMENTUM 4; position 1 is the laptop's output; position 2 is another Bluetooth output; position 3 is the AONIC 50; seven more follow.
  - With the MOMENTUM 4 gone, the laptop's output scores +300,000 and the AONIC 50 +260,000.
  - Session priorities are in the low thousands: U3 measured the two sources at 2010 and 2009. The two sinks were not measured tonight. A 40,000 gap decides either way.
  - **Positive control, in the same log:** the MOMENTUM 4 did become the output at 00:54, because it was the configured default.

  **Whose decision.** WirePlumber's, made on purpose.
  - Commit `7a1b48b7` (Pauli Virtanen, 2022-07-11), "prioritize previous configured defaults", gives the reason: "The node priorities are difficult to configure for users, and are not necessarily meaningful for them."
  - Master (local tree of 2026-09-25, `src/scripts/default-nodes/state-default-nodes.lua`) keeps the rule and makes it stricter: "the position in the stack alone decides; priority.session is deliberately left out so that it cannot override the user's history". The setting `node.restore-default-targets` turns the whole history off; it does not make a new device win.
  - **What the operator expected exists, but is off.** PipeWire's PulseAudio-compatible `module-switch-on-connect` (Pauli Virtanen, 2021-07-23; in 1.0.5) sets every newly connected non-internal output or input as the configured default. Ubuntu ships it commented out: `/usr/share/pipewire/pipewire-pulse.conf` line 65. Its own description calls it a compatibility module, needed "only when some applications try to manage the default sinks/sources themselves".

  **Readings:**
  - **[inference]** The laptop's output ranks above the AONIC 50 because it was chosen after the AONIC 50's last choice. When that happened, and whether by hand, is before this boot and not on record.
  - **[inference]** This is U3's rule (the microphone side), now on the output side, with the source and the numbers. U3's proposed report (2026-09-26) is the same position: choosing or connecting a headset should move the sound to it.
  - **Side observation [log]:** the AONIC 50 connected, dropped after 3 s, and connected again (01:01:56, 01:01:58, 01:02:04). Not read further.

  **Not recorded:** `bt-audio-policy` and `bt-ui-atspi` have been down since the 10-11 reboot. So there is no per-change policy line, and the UI clicks are not on record. WirePlumber's debug log carries the decisions.

  **Update, 2026-10-13, after the outside research** (checked claim by claim in `reviews/2026-10-13T0200Z-u11-outside-research.md`):
  - **[log]** At 01:11:04 GNOME Settings set the AONIC 50 as the output (`SET_DEFAULT_SINK tag:30`). It is now at the top of the stack, so the next MOMENTUM 4 to AONIC 50 change will not repeat U11. A reproduction starts by copying the state file.
  - **[source]** A fallback is not saved as a choice. In 0.4.17 the stack changes only when a client writes `default.configured.audio.*`. WirePlumber's own fallback writes `default.audio.sink`, which leaves the stack alone. So the laptop's place above the AONIC 50 comes from an earlier explicit write. What the stack lacks is "this device was just connected".
  - **[log]** When that earlier write happened cannot be found: `SET_DEFAULT_SINK` has been logged only since the 10-11 reboot, and the 60 archived boots have none. The last archived boot has 4,517 audio-stack lines and no `protocol-pulse` lines, which is the control.
  - **[source] The upstream record** (official tracker, quotes in `reviews/2026-10-13T0200Z-u11-outside-research-web-sources.md`):
    - #352 (2022, closed as intended): a maintainer said "wireplumber prefers to stick to your selection", and "We have changed this behaviour back and forth in the past because some people want it this way and some others don't."
    - #1005, MR !902 and `481ecff`, then #1036: in 0.5.18, "When the current default goes away, it falls back to the most recent one in that list that's still available."
    - #914 is open, with no maintainer comment: a panel selection "permanently overrides" priorities.
    - #83, #221, #463, #629 and #840 complain the other way, about unwanted automatic switches.
  - KDE's "switch on connect by default" (bug 392103) ended RESOLVED WONTFIX in 2025.
  - **[log] BlueZ side, read while drafting** (`journalctl -u bluetooth.service --since "2026-10-13 00:53:00" --until "2026-10-13 01:03:00" -g <both addresses>`):
    - The AONIC 50 was already connected before 00:53. It disconnected at 00:54:08.852 with reason 3 (remote), i.e. switched off after the MOMENTUM 4 connected at 00:53:44. WirePlumber's `Setting profile a2dp-sink on bluez_card.<AONIC 50>` at 00:54:08.359 belongs to that disconnect.
    - At 01:01:58.979 the new link dropped with reason 2 (local host), logged twice.
    - At 01:02:03.395, `connect_profiles() … (all), client :1.347`: a D-Bus client asked for the connection that succeeded at 01:02:04.26. Which client (a click in GNOME's Bluetooth menu, or automatic) is not recorded.
  - **Draft suggestion** (opt-in "a newly connected device becomes the default"; not posted): `patches/wireplumber/2026-10-13-suggestion-default-follows-new-device.md`.

  **Next:**
  1. ~~Search WirePlumber's tracker.~~ Done (above). A proposal has to be opt-in, and has to say how it avoids the unwanted-switch cases.
  2. Decide the proposal with the operator, for example: a device that connects ranks first until the user chooses something else after it.
  3. Whether to enable `module-switch-on-connect` on this laptop is the operator's choice. It would make every new non-internal device take over, inputs included.

  **Evidence:** the desktop user's journal for this boot (WirePlumber at debug level), kept by `bt-journal-backup`; the state file read on 2026-10-13. Extraction:
  - `journalctl _UID=1000 --since "2026-10-13 00:40" --until "2026-10-13 01:08" -o short-iso-precise`, then grep for `default target picked`, `Setting profile` and `Connected=`;
  - `journalctl _UID=1000 -b --grep "SET_DEFAULT_SINK|SET_DEFAULT_SOURCE|MOVE_SINK_INPUT"`: one line;
  - `journalctl _UID=1000 -b --grep "changed 'default.configured.audio.sink'"`: one line;
  - `git show 0.4.17:modules/module-default-nodes.c` and `git show -s 7a1b48b7` in a WirePlumber tree.

  - **2026-12-17 03:36, again, and this time the whole history is read.** The Shure connected (A2DP and AVRCP
    up at bluetoothd by 03:36:06) and the sound stayed on the laptop's speakers, while the microphone went to
    the headset. WirePlumber's stored list of earlier output choices was, in order: the MOMENTUM 4, the
    laptop's speakers, the Shure. These are exactly the three choices GNOME Settings sent on 2026-12-14 at
    18:29:11, 18:28:50 and 18:28:44, newest first (the session's protocol log, `SET_DEFAULT_SINK`). The
    MOMENTUM 4 had been disconnected at 03:35:19, so the next entry, the speakers, outranked the headset that
    had just connected. The stored default microphone, by contrast, was the Shure's own, and its card came up
    in Handsfree (U21, third occurrence), so the input followed the headset and the output did not. No
    program sent any change that night. Each part follows its design; the result is a freshly paired headset
    with its microphone in use and the sound elsewhere, with no sign on screen of why, or of the three
    choices made 57 hours earlier that decide it. Raw state and logs are kept on the machine
    (`archive/incidents/20261217-shure-mic-on-headset-output-on-speakers.*`).
- **U12 — an application opening the microphone while A2DP is starting loses A2DP until the headset reconnects; only Handsfree remains** *(confirmed in the HCI capture, the logs and the source, 2026-10-19; fixed upstream in BlueZ 5.80, not in Ubuntu 24.04)*.

  **Two counts, kept apart (added 2026-11-16):** this section records the three occurrences that were examined in the capture and the logs (10-19, 10-31, 11-13). The 11-11 mining of the journal (`results/laptop-only-work-2026-11-11/recordings-mining/`, `docs/STATUS.md` row `U12`) found nine occurrences in the journal, seven of them not recorded before, three after 11-02; those were not examined one by one.

  **What happened** (local time):
  - **[operator]** At 19:43 GNOME Settings offered only "Handsfree - MOMENTUM 4" as output; the headphones (A2DP) entry was gone. The screenshot is kept with the raw evidence.
  - **[log] The chain** (`EX-064`): at 19:33:58.577 Google Chrome opens a playback stream, and at .636 bluetoothd resumes the MOMENTUM 4's A2DP transport for it, sending AVDTP Start (`EX-063`). At .674 Chrome opens a microphone stream. At .676 WirePlumber switches the headset from `a2dp-sink` to `headset-head-unit-msbc`, and at .678 it releases the A2DP transport while the Start is pending. bluetoothd's `a2dp_cancel()` aborts the setup: AVDTP Abort at .678, 42 ms after the Start.
  - **[log] Over the air** (`EX-063`): the headset accepts the Start at .831, which bluetoothd drops ("Transaction label doesn't match"), and never answers the Abort. At 19:34:00.963 the Abort times out, and bluetoothd closes the A2DP signalling channel and two more: A2DP and AVRCP are gone, HFP stays connected.
  - **[log]** At 19:34:07.109, the microphone stream gone, WirePlumber logs "Failed to restore profile". Nothing reconnected A2DP: at 19:50 PipeWire and bluetoothd still had the headset in Handsfree only.
  - **[log] Not the controller:** the mSBC eSCO link set up at 19:33:58.815 completed with Success at 19:33:59.028, two more followed at 19:40:56 and 19:41:11, and the kernel log has no error and no command timeout from 18:00 on. The HCI trace is continuous across the failure (`gaps.log`: size rotations only).

  **Second occurrence, 2026-10-31** (local time; same headset, same chain, `EX-084`, `EX-085`, `EX-087`, `EX-088`):
  - **[operator]** At about 14:50 GNOME Settings again offered only "Handsfree - MOMENTUM 4" as output (screenshot in this session); the card itself offered no A2DP profile, only `off` and the three hands-free profiles (`scripts/pw-card-routes.py` on the saved graph).
  - **[log]** At 13:42:16.187 WirePlumber starts acquiring the A2DP transport for a Google Chrome playback stream; at .274 it switches the card to `headset-head-unit-msbc` and releases the transport while the acquire is pending (`EX-087`). bluetoothd cancels the setup (`Start: Operation canceled (125)`), drops the headset's late answer (`Transaction label doesn't match`), and at 18.961 the Abort times out: A2DP disconnected (`EX-085`).
  - **[capture] Over the air** (`EX-084`): Start (label 8) at 16.187828, Abort (label 9) at 16.275333, 87.5 ms later; the headset's only answer is Start accepted (label 8, `82 07`) at 16.444751; nothing for the Abort until bluetoothd closes three L2CAP channels at 18.962. An mSBC eSCO link completes with Success at 16.464811 meanwhile.
  - **[log]** No A2DP state change in bluetoothd's log from 13:42:19 to 14:55 (`EX-088`; the same filter matched at 13:42:18 in `EX-085`): 72 minutes and counting on Handsfree only.
  - Raw: `archive/incidents/20261031-momentum-headphones-missing/` (the HCI capture, both journal cuts, the PipeWire graph at 14:5x).

  **Third recorded occurrence, 2026-11-13** (local time; boot `af3f9840`, `7.0.0-43`, the same headset; `EX-089` to `EX-095`):
  - **[operator]** At 14:26 GNOME Settings offered only "Handsfree - MOMENTUM 4" as output (screenshot kept locally). The card offered no A2DP profile, only `off` and the three hands-free profiles (`EX-092`, graph saved 14:30).
  - **[log] The same trigger** (`EX-090`):
    - 14:19:53.437: Google Chrome opens a playback stream.
    - .478: Chrome opens a recording stream.
    - .481: WirePlumber switches `a2dp-sink` → `headset-head-unit-msbc`.
    - 14:20:28: the recording ends, and WirePlumber logs "Failed to restore profile".
  - **[log] bluetoothd** (`EX-089`):
    - .445: Acquire.
    - .482: the request is withdrawn, and `a2dp_cancel()` aborts the setup (stream `OPEN -> ABORTING`).
    - .509: "ABORT request succeeded".
    - Then, at once, `a2dp-sink` goes to disconnected, AVRCP follows, and the AVDTP session is closed (.536).
  - **[capture] New against 10-19 and 10-31** (`EX-091`):
    - **no AVDTP Start went out** before the Abort (.482304);
    - **the headset accepted the Abort** 27 ms later (.509065);
    - bluetoothd still closed the A2DP channels.
    - So the headset's silence is not needed. In 5.72 the Abort itself ends the A2DP session, whether it is answered or not, as `a14d59725`'s message says ("forcing AVDTP state transition to IDLE, and A2DP profile disconnects"). On the earlier dates the unanswered Abort only delayed the same end by its 2 s timeout.
    - Why no Start had been sent in the 37 ms after the Acquire is not traced.
  - **[log] Not the controller:**
    - the mSBC eSCO link completed with Success at .700386 (`EX-091`);
    - no HCI command timeout.
    - The kernel's only error lines from 14:00 are four `SCO packet for unknown connection handle 8` (14:21:02.691 to 14:21:05.123). They came after the host disconnected that link at 14:21:02.673 (`EX-094`, `EX-095`): the late-data race seen under U15 (handle 4) and on 10-13, the SCO counterpart of BT-6. They are not part of this incident.
    - `EX-093` is kept but superseded by `EX-094`: its claim of a clean log was written before the output was read.
  - **Restored at 15:13:00, 53 minutes later, without a reconnect.** The operator left the
    choice of step to us; we picked the gentlest: one D-Bus `ConnectProfile` call for the A2DP
    sink (`0000110b`) on the connected headset. The adapter power cycle was ruled out because
    powering on resumes an idle controller, BT-17's path.
    - bluetoothd opened AVDTP signalling and transport.
    - `a2dp-sink` was connected at .485 and streaming at .543 (Chrome was playing); AVRCP followed (`EX-096`).
    - WirePlumber set `a2dp-sink` by itself at .400. The card offered all eight profiles again (`EX-097`).
    - So the controller, the link and the headset were fine throughout: only bluetoothd's A2DP
      session was gone, and nothing in the stack tried to bring it back.
    - That the policy plugin does not reconnect A2DP after a local abort is a reading of the
      log, not yet of the source.
    - State snapshots before (14:36) and after (15:13) are in the raw archive.
  - **The remedy is the one already prepared:** CO-03's bluetoothd with `a14d59725`, which waits for a pending Start instead of aborting. It is awaiting the operator's decision to install.
  - Raw (local): `archive/incidents/20261113-a2dp-lost-third/`. It holds the screenshot, the PipeWire graph of 14:30, and the journal cuts. The HCI capture stays at `/var/log/bt-health/trace/bt-20261113-112428.btsnoop` until the archive copies it.

  **[source] The cause.** In BlueZ 5.72's `profiles/audio/transport.c`, a `Release()` during a pending `Acquire()` reaches `transport_a2dp_cancel()`, which calls `a2dp_cancel()`: an AVDTP Abort. Upstream `a14d59725` (Pauli Virtanen, 2024-11-02, "transport: don't disconnect A2DP if canceling Acquire() with Release()", first in 5.80) describes the result: "forcing AVDTP state transition to IDLE, and A2DP profile disconnects". Its fix answers the Acquire with an error, waits for the Start to complete, then suspends. Here the headset's silence made the disconnect certain, through the 2 s timeout.
  - The running bluetoothd is this project's build (`20-patched-bluetoothd.conf`, `/usr/local/libexec/bluetooth/bluetoothd`, built 2026-08-25 from 5.72-0ubuntu5.5's source with the two BT-7 fixes). Its `transport.c` keeps the old path (line 487, no `cancel_resume`).
  - Ubuntu's changelog through 5.72-0ubuntu5.8 (`/usr/share/doc/bluez/changelog.Debian.gz`) has no entry for it.
  - **[source] WirePlumber's part is by design:** 0.4.17 moves a Bluetooth headset to its headset profile while an application records, and restores the earlier profile afterwards. The switch only produces the Release at the moment a Start is pending.

  **Next** (the contribution is a backport request; the 10-19 plan, with its state as of 2026-11-16 from the `docs/STATUS.md` row `U12` and `BRIEF.md` §0):
  1. Build our bluetoothd from 5.72-0ubuntu5.8's source, which also brings the October security fixes the running build lacks (STATUS, the machine's warnings), with the BT-7 fixes and `a14d59725`. **Done 2026-10-31:** `5.72-0ubuntu5.9~co03.1`, tested in VMs (the trigger lost A2DP 70 of 70 before and 0 of 70 after; `contributions/CO-03-bluez-u12-backport/backport/`). It has been staged on disk since 2026-11-13 and runs after the next bluetoothd start.
  2. The operator installs it and repeats the trigger: an application opening the microphone just as A2DP starts. **Still open:** the test with the MOMENTUM 4 is the operator's.
  3. A Launchpad bug for Ubuntu 24.04 with the tested patch, on the operator's word. **Not filed;** the one Ubuntu `5.72-0ubuntu5.9` bundle is in `contributions/ubuntu-bluez-5.72-0ubuntu5.9-bundle/`.

  **Evidence:** `EX-063`, `EX-064`; second occurrence `EX-084`, `EX-085`, `EX-087`, `EX-088` (`EX-086` is a failed extraction, kept); third occurrence `EX-089` to `EX-095` (`EX-093` superseded by `EX-094`), the recovery `EX-096`, `EX-097`. Raw and unfiltered, on this machine only: `archive/incidents/20261019-a2dp-lost/`, which holds the day's HCI and USB captures, every journal file, the live state at 19:50 and the configuration (README there).

- **U13 — a headset that bluetoothd knows only from its LE advertising cannot be set up from GNOME Settings: every click pairs over LE, the headset refuses, and nothing is shown** *(confirmed in the HCI capture, the log and the source, 2026-10-21; not fixed upstream)*.

  **What happened** (local time, 2026-10-21):
  - **[operator]** The Shure AONIC 50 (a public address with Shure's prefix, `00:0E:DD`) was listed in GNOME Settings' Bluetooth panel as "Not set up". Each click turned "Not set up" into a spinner for a fraction of a second, then back. About a dozen clicks.
  - **[log] Thirteen pairing attempts, 06:20:39 to 06:23:10, all over LE:** `grep -c "Requesting bonding for <the Shure>"` on the day's bluetoothd journal → 13. Each is `adapter_bonding_attempt() … type 1` (LE public), then `pair_device_complete() Authentication Failed (0x05)` and `device_bonding_failed() status 5`, in about 0.2 s.
  - **[capture] The headset refuses LE pairing outright** (`scripts/capture-window.sh` on `bt-20261021-013411.btsnoop`, 06:20:38 to 06:20:40): `MGMT Command: Pair Device … LE Address`, `LE Create Connection`, `LE Enhanced Connection Complete: Success`, our `SMP: Pairing Request` (Bonding, MITM, SC) at 06:20:39.599, the headset's **`SMP: Pairing Failed … Reason: Pairing not supported (0x05)`** at .820, `Pair Device … Status: Authentication Failed (0x05)`, Disconnect. In the saved window 06:20:30 to 06:21:10: 9 Pairing Requests, 9 "Pairing not supported".
  - **[capture] Its advertising hides its BR/EDR side:** the AONIC 50 sends connectable `ADV_IND` with **`Flags: 0x00`** and its name; the scan response carries TX power and Shure's company data. For comparison, the MOMENTUM 4 in the same second sends `Flags: 0x18` (Simultaneous LE and BR/EDR, Controller and Host).
  - **[state] bluetoothd knew it as LE only:** its storage `info` file (read about 06:25) said `AddressType=public`, `SupportedTechnologies=LE;`, no `[LinkKey]`; `busctl get-property … Device1` gave no `Class` (that comes only from a BR/EDR inquiry), `Paired false`. The device directory was created at 06:20; the entry expired at 06:30:41.
  - **[log] The earlier pairing was already gone before 2026-10-20:** the AONIC 50 worked over BR/EDR on 2026-10-13 (`U11`). Its two removals on 2026-10-20 (08:48:53, 17:32:41) are each 30 s after it was last seen, the temporary-device expiry of an unpaired entry. When the bond was lost is not on record here.

  **[source] Why every click goes to LE** (BlueZ 5.72, the running base; same in master):
  - `Pair()` (`src/device.c:3032-3037`): with neither bearer bonded, the bearer is `select_conn_bearer()`, which returns the LE address type when the device is known on LE only (`:2510-2511`).
  - The BR/EDR side is learnt from LE advertising only through the Flags: `if (bdaddr_type != BDADDR_BREDR && eir_data.flags && !(eir_data.flags & EIR_BREDR_UNSUP)) device_set_bredr_support(dev)` (`src/adapter.c:7277-7279`). **A Flags field of `0x00` counts as no Flags at all**, because `eir_data` cannot tell the two apart. Yet `0x00` has the "BR/EDR Not Supported" bit clear, i.e. the headset does not deny BR/EDR. Master still reads it this way (`src/adapter.c:7696-7697` at upstream `master`; last changed by Philipp Dunkel, 2026-07-17, to public addresses only; the `flags &&` test from Luiz Augusto von Dentz, 2016).
  - `PreferredBearer` (Luiz Augusto von Dentz, 2025-02-26, first in BlueZ 5.80) does not help: master exposes it only for a device known on both bearers (`device_prefer_bearer_str()`, `src/device.c:391-393`).
  - Listing a device whose Flags say "not discoverable" is by design: with a discovery filter set, 5.72 treats every report as discoverable (`device_is_discoverable()`, `src/adapter.c:7141-7142`); GNOME's `Discoverable` filter field makes the adapter discoverable while scanning, it does not filter results.

  **Three parts, three owners** (the dossiers: BlueZ `contributions/CO-27-le-only-pairing-u13/`; GNOME `contributions/CO-42-gnome-bluetooth-silent-pairing-failure/`; the headset's firmware has none):
  1. **The headset** advertises connectable LE with Flags `0x00` under its public BR/EDR address, and answers LE pairing with "Pairing not supported". Shure's firmware.
  2. **BlueZ** reads Flags `0x00` as no information, so it never learns the BR/EDR side from the advertising, and it has no fallback when LE pairing is refused as not supported. A patch candidate: track whether the Flags field was present, and treat a present Flags without "BR/EDR Not Supported" as BR/EDR support (then `select_conn_bearer()` prefers BR/EDR for equal times, `:2513-2516`). The risk to weigh: LE-only devices that send Flags `0x00`.
  3. **GNOME Settings** shows no error for a failed `Pair()`: the row returns to "Not set up" with nothing said. **Read in source 2026-11-07 (`U29`):** gnome-bluetooth 46.0 `lib/bluetooth-settings-widget.c:944-951` logs a failed setup and shows nothing (`//FIXME show an error?`); the same on master.

  **Workaround, confirmed 06:40:** the operator put the headset into its pairing mode (off, then a long press: "Bluetooth pairing mode"). At 06:40:14 bluetoothd learnt its BR/EDR services; at 06:40:44 the click paired over BR/EDR (`adapter_bonding_attempt() … type 0`, `new_link_key_callback() … type 4`, `bonding_attempt_complete() … type 0 status 0x0`); HFP, A2DP and AVRCP connected at 06:40:45 to :46. Before that, at 06:37:49, the headset itself connected over BR/EDR and dropped after 4 s (reason 3), and three more clicks at 06:38:03 to 06:39:10 still went over LE and failed: the list showed it before its pairing mode was on. **[operator]** It was listed, and clickable to no effect, while not in pairing mode: what a user does not expect.

  **Evidence:** raw and unfiltered, on this machine only: `archive/incidents/20261021-shure-le-pair/` (the bluetoothd journal 06:00 to 06:40, the whole journal 06:15 to 06:40, the decoded capture 06:20:30 to 06:21:10, a copy of the capture file, BlueZ's cache entry, `SHA256SUMS`; saved by `tmp/incident-20261021-shure/save-raw.sh`; the `info` file had expired by then, its content is quoted above). Dossier: `contributions/CO-27-le-only-pairing-u13/`.

- **U14 — a Bluetooth headset is forced into Handsfree while an application on WirePlumber's list records from any microphone, the laptop's own included; a manual return to A2DP is undone when the recording ends, and the wrong profile is saved for next time** *(confirmed in the log and the source, 2026-10-21; WirePlumber 0.4.17, Ubuntu 24.04; fixed upstream by the 0.5 rewrite)*.

  **What happened** (local time, 2026-10-21, the Shure AONIC 50 just paired, see `U13`; Chrome's dictation input open the whole time):
  - **[log] Handsfree 85 ms after connecting, for a recording from the laptop's microphone.** `Google Chrome input` had been open since 06:35:20, linked to the built-in microphone (`link Google Chrome input <-> alsa_input.pci-0000_03_00.6.analog-stereo`). At 06:40:45.955 WirePlumber set `a2dp-sink`; at 06:40:46.040 `Setting profile of 'Shure AONIC 50' from: a2dp-sink to: headset-head-unit-msbc`.
  - **[operator] The hiss came with the Sound page:** at 06:40:59 GNOME Settings' Sound panel opened its input meter (`restore values from Input/Audio:application.id:org.gnome.VolumeControl`), which runs the Handsfree source and so the SCO link; its background noise was audible from that moment, and the panel showed Handsfree, mono, with no codec row. (The meter on the headset source is `U6`; the missing codec row belongs with `U4`; the Handsfree line without a codec, silent in the sound test, is `U1`.)
  - **[operator]** A2DP chosen by hand: LDAC, stereo, clean; SBC clean; Handsfree mSBC and CVSD audible (CVSD clearly worse); the hiss present only while in Handsfree.
  - **[log] A manual choice undone:** at 06:45:36, with the headset in Handsfree, Chrome's input appeared again: `Current profile has input route, not switching`. At 06:47:41 the operator chose A2DP. Chrome's dictation ended; at 06:48:03.637 `Setting saved headset profile to: a2dp-sink`, then `Restoring profile of 'Shure AONIC 50' from: a2dp-sink to: headset-head-unit-msbc`. **[operator]** "the background noise reappeared … no matter I switched manually to headset before it".
  - **[log] And again:** 06:48:28.949 `Current profile has input route, not switching`; 06:49:37.115 `Restoring profile … from: headset-head-unit-msbc to: headset-head-unit-msbc`. While dictation runs with the headset in Handsfree, it stays in Handsfree.
  - **[state] The wrong profile persists:** `~/.local/state/wireplumber/policy-bluetooth` (`use-persistent-storage = true`) holds `a2dp-sink` as the saved headset profile of three other headsets, a profile without a microphone: their next call would "switch" to it.

  **[source] Why** (`/usr/share/wireplumber/scripts/policy-bluetooth.lua`, 0.4.17; config `policy.lua.d/10-default-policy.lua`: `media-role.use-headset-profile = true`, `media-role.applications` lists `"Google Chrome input"`, `"Firefox"` and others):
  1. `checkStreamStatus()` asks only whether the stream is from a listed application (or has `media.role` Communication) and whether the **default sink** is Bluetooth; it never asks whether the stream records from the Bluetooth source. Any listed recording forces the headset into Handsfree.
  2. `switchProfile()` calls `saveLastProfile(device, cur_profile_name)`, which marks the device switched, **before** `if hasProfileInputRoute(device, index) then … "not switching"`. A recording that starts while the headset is already in Handsfree records Handsfree as the profile to restore, without switching.
  3. `restoreProfile()`, 2 s after the last such stream ends, saves the **current** profile as the headset profile (`saveHeadsetProfile`, persisted) and restores the recorded one, so a manual A2DP choice made in between is both reverted and stored as the "headset profile".

  **Upstream:** WirePlumber master (`src/scripts/device/autoswitch-bluetooth-profile.lua`, 0.5 series, cached at `fcc8d79`, 2026-10-16) switches only when a capture stream is linked to the Bluetooth loopback source, records the profile on every change, discards a saved headset profile without a headset input route, restores only from a headset profile, and cancels a pending restore on an explicit headset choice ("Explicit headset (pactl/settings) must not be reverted by a restore timer armed when the previous capture stream closed."). Not in Ubuntu 24.04 (0.4.17).

  **Workaround [inference, the operator's choice]:** a user override that empties `media-role.applications` or sets `media-role.use-headset-profile = false` (then a call needs the profile chosen by hand); and clearing the three wrong `a2dp-sink` entries in the state file.

  **Evidence:** raw and unfiltered, on this machine only: `archive/incidents/20261021-shure-autoswitch/` (the WirePlumber, bluetoothd and full journals 06:30 to 06:55, the state files, the installed script and config, `SHA256SUMS`; saved by `tmp/incident-20261021-shure/save-raw-autoswitch.sh`).

- **U15 — the MOMENTUM 4 says "mute on" at every hands-free start and "mute off" when it ends, with nothing muted on the desktop** *(mechanism confirmed in the log, the HCI capture and the saved state, 2026-10-23; PipeWire 1.0.5 / WirePlumber 0.4.17; whether the microphone is really silenced in a call is not yet checked)*.

  **What happened** (local time, 2026-10-23; the operator wearing the MOMENTUM 4, dictating into a transcription input; "many times already"):
  - **[operator]** "mute on" in the headset when dictation starts, "mute off" when it ends; no mute set for the headset or the Handsfree profile in the settings. A manual switch to Handsfree also gave "mute on"; dictation started after that gave nothing.
  - **[log] Each "mute on" is a hands-free start.** WirePlumber switched the headset from `a2dp-sink` to `headset-head-unit-msbc` at 02:26:18, 02:32:03, 02:35:33 and 02:57:30 (dictation, `U14`'s automatic switch) and back at 02:27:11, 02:32:54, 02:37:04 and 02:57:38; at 02:58:49 `Current profile has input route, not switching` (the manual Handsfree already set).
  - **[capture] The laptop tells the headset its microphone gain is 0.** About 23 ms after each eSCO link came up (02:26:18.545, 02:32:03.757, 02:35:33.212, 02:57:30.666, and 02:58:22.338 for the manual switch) the laptop sent `+VGS: 9` and `+VGM: 0` on the HFP RFCOMM channel, and both again 1.5 s later (`EX-066`).
  - **[state]** `~/.local/state/wireplumber/default-routes` holds `channelVolumes=0.0` for both of the MOMENTUM's hands-free inputs (`headset-hf-input`, `bluetooth-hf-input`); `wpctl status` shows its source at `vol: 0.00`, not muted.
  - **[log] The zero comes from the headset.** At every hands-free connect the MOMENTUM itself reports `AT+VGS=09` (or `12`) and `AT+VGM=00`, and PipeWire logs `volume changed 0`: 32 of 32 connects the journal holds (2026-10-19 to 2026-10-23), never another microphone gain; the Shure AONIC 50 reports `AT+VGM=15` (`EX-065`).

  **[source] Why** (PipeWire master `662fe053a`, `spa/plugins/bluez5/backend-native.c`; 1.0.5's copy not yet compared): the gateway takes a headset's `AT+VGM=<n>` as the microphone volume (`rfcomm_emit_volume_changed(…, SPA_BT_VOLUME_ID_RX, gain)`, l.1380–1383) unless the device lacks the `hw-volume-mic` feature (`broken_mic_hw_volume`, set from the quirk table at l.3584); WirePlumber saves the route volume; at a hands-free start `rfcomm_ag_set_volume()` sends the volume as `+VGM: <n>` when it is marked active (l.3119–3137, called at l.3249–3250 and 3280–3281). The MOMENTUM reports 0 and announces a received `+VGM: 0` as mute. **[inference]** With the quirk the report is ignored; whether the microphone volume then stays inactive, so that no `+VGM` is sent at all, is not traced yet. Upstream has a per-device switch for such headsets: `bluez-hardware.conf` lists one, `{ name = "Air 1 Plus", no-features = [ hw-volume-mic ] }` (`9d38d375d`, 2021: "Some headsets emit AT+VGM even though +VGM commands do not actually adjust the recording volume"); no MOMENTUM 4 entry on master (`662fe053a`, 2026-09-04). Same mechanism as `U2`'s unexplained saved microphone volume.

  **[source] The second send is deliberate.** `sco_ready()` (this said `sco_start_source()` until 2026-10-31) calls `rfcomm_ag_sync_volume()` at once and again after 1.5 s (l.2791–2807, `d82b3d647`, 2022-06-16, in 1.0.5): some headsets change their HFP volume during A2DP without reporting it, and some take the first `+VGS` after a connect only partly (Sennheiser HD-250BT). The reasoning is about the speaker volume; the microphone gain is resent with it. One `+VGM: 0` is enough for the announcement, so dropping the repeat would not fix U15. `sco_set_volume_cb()` skips a value the headset already has (l.3168); the connect-time sync does not.

  **[source] How a headset's microphone volume is detected.** HFP's supported-features bit 4 (`SPA_BT_HFP_HF_FEATURE_REMOTE_VOLUME_CONTROL`, `defs.h:275`) covers the speaker and the microphone together; there is no microphone-only bit. Both PipeWire and PulseAudio treat a headset's own `AT+VGM` report as the sign that its microphone gain works (PipeWire: `volumes[id].active` is set only by a report, l.676–684; PulseAudio `!528`, 2021: "these `AT+VG[MS]` commands are also used to determine support for it"). Without a report, the volume is applied in software and no `+VGM` is sent. Headsets that report a gain that does nothing are known since PipeWire issue `#678` (2021-02-05, still open: "on none of the headsets does the VGM value actually affect the volume of the recorded audio"); the quirk table is the answer upstream chose. The MOMENTUM reports a gain of 0, which the protocol allows (0–15), so the detection takes it at its word. **[state]** The Tronsmart T8 speaker (`U10`) also advertises Hands-Free (UUID `0x111e`; class `0x240404`: Audio/Video, wearable headset; BlueZ's stored record, read 2026-10-23); it made no hands-free connection in the journal since 2026-10-19, so whether it reports a microphone gain is not known.

  **2026-10-31: "mute on" at the END of a dictation** (local time; the operator, about a minute later: "mute on" in the headset "when I stopped dictation"; boot `e672b454`, `-42` + E3; raw in `archive/incidents/20261031-momentum-mute-on-at-stop/`: a copy of the live capture `hci-20261030-200531.btsnoop` taken at 03:01, `journal-0254-0259.txt` from `journalctl -b 0 --since "2026-10-31 02:54:30" --until "2026-10-31 02:59:20" -o short-precise`, and `capture-window-0254-0259.txt` from `scripts/capture-window.sh <copy> "2026-10-31 02:54:40" "2026-10-31 02:59:20" 'RFCOMM\|[+]BCS\|[+]CIEV\|VG[SM]\|Synchronous\|Air mode\|Disconnect\|Setup Synchronous\|Accept Synchronous'`):
  - **[log] Dictation start, 02:54:51.77: the browser records from the laptop's own microphone, and the headset is switched to hands-free anyway (`U14`).** `CREATE_RECORD_STREAM … source-name:(null)`, then `link Google Chrome input <-> alsa_input.pci-0000_03_00.6.analog-stereo`; in the same millisecond `Setting profile of 'MOMENTUM 4' from: a2dp-sink to: headset-head-unit-msbc`. The browser's playback stream was linked to the hands-free sink and stayed corked.
  - **[capture] No audio link for the four minutes of dictation.** The first `Setup Synchronous Connection` after 02:54:40 is at 02:58:54.882, so there was no `+VGM` and nothing announced at the start. The headset's microphone was never used, and for those four minutes its playback was held in the hands-free profile.
  - **[log] Dictation stop, 02:58:54.573:** `[Google Chrome input] CORK_RECORD_STREAM … cork:yes`, then `DELETE_STREAM`. At 02:58:54.639 the browser opened a new playback stream (`CREATE_PLAYBACK_STREAM`, mono), linked to the hands-free sink still in place (`link Google Chrome <-> bluez_output.<addr>.1`); `+CIEV: 2,1` followed at 02:58:54.648.
  - **[capture] The short link that announced "mute on".** `Setup Synchronous Connection` at 02:58:54.882; `Synchronous Connect Complete` at 02:58:55.054 (eSCO, Air mode Transparent, handle 4); `+VGS: 11` and `+VGM: 0` at 02:58:55.067, and both again at 02:58:56.567. At 02:58:56.575 `Restoring profile of 'MOMENTUM 4' from: headset-head-unit-msbc to: a2dp-sink`, `+CIEV: 2,0` and `Disconnect` of handle 4 (`Disconnect Complete` at 02:58:56.587). The link lasted 1.7 s, and the profile was restored 2.0 s after the recording ended.
  - **[log]** After the link was gone the kernel logged `Bluetooth: hci0: SCO packet for unknown connection handle 4` three times at 02:58:56.61 and once at 02:59:15.45.
  - **[inference]** This time "mute on" came from playback, not recording: a sound the browser played in the 2 s between the end of the recording and WirePlumber's switch back opened a hands-free link, and that link carried `+VGM: 0`. Fixing U15 (no `+VGM: 0`) would stop the announcement. Fixing `U14` (no switch to hands-free while the recording uses another microphone) would have kept the headset in A2DP for the whole dictation.

  **2026-10-31 03:33, "mute on" twice at the end of the next dictation** (the operator: "'mute on' twice this time at about 3:33:30"; same folder: `hci-20261031-031927.btsnoop` copied at 03:35, `journal-0329-0334.txt` from `journalctl -b 0 --since "2026-10-31 03:29:50" --until "2026-10-31 03:34:00" -o short-precise`; the window read with `scripts/capture-window.sh <copy> "2026-10-31 03:29:50" "2026-10-31 03:33:40" 'Synchronous Conn|[+]CIEV|VG[SM]|Disconnect'`):
  - **[log]** The same pattern: the dictation started at 03:30:00.078 on the laptop's microphone (`link Google Chrome input <-> alsa_input.pci-0000_03_00.6.analog-stereo`), with the headset switched to `headset-head-unit-msbc` at 03:30:00.080; it stopped at 03:33:21.920 (`CORK_RECORD_STREAM … cork:yes`, `DELETE_STREAM`); at 03:33:22.020 the browser opened a playback stream on the hands-free sink.
  - **[capture] The first "mute on", with the link up:** `+CIEV: 2,1` at 03:33:22.037; `Setup Synchronous Connection` at 03:33:22.272; `Synchronous Connect Complete` (eSCO, Transparent, handle 5) at 03:33:22.456; `+VGS: 11` and `+VGM: 0` at 03:33:22.469.
  - **[capture] The second "mute on", after the link was gone:** WirePlumber restored `a2dp-sink` at 03:33:23.923; `+CIEV: 2,0` and `Disconnect` of handle 5 at 03:33:23.925; `Disconnect Complete` at 03:33:23.931. Then **`+VGS: 11` and `+VGM: 0` again at 03:33:23.969, 38 ms after the link was closed** and 1.500 s after the first pair. The link had lasted 1.475 s, under the 1.5 s resend delay. (At 02:58 the link lasted 1.7 s, so both pairs arrived while it was up, and the operator heard one announcement.)
  - **[source] Why the resend outlives the link** (PipeWire master `662fe053a`, `spa/plugins/bluez5/backend-native.c`; the 1.0.5 tag has the same calls at l.904, 1565–1566 and 1971–1982; Ubuntu's `1.0.5-1ubuntu3.3` patches not checked): `sco_ready()`, when the link is ready, arms a 1.5 s timer (`rfcomm_ag_sync_volume(…, true)` → `volume_sync_start_timer()`, l.3255–3271). `volume_sync_stop_timer()` is called only when a codec selection `AT+BCS` arrives (l.1236) and from the timer's own handler (l.3246). Releasing the hands-free link (`sco_release_cb()` → `sco_destroy_cb()`, l.2852–2894) does not stop it. The handler checks only that `rfcomm->transport` exists (l.3248) and sends `+VGS`/`+VGM` again. So a hands-free link released less than 1.5 s after it became ready is followed by a second `+VGM: 0` after it has closed.
  - **[log] Not only here, and not only this headset.** `scripts/hfp-late-vgm-scan.py` over every boot in the journal (2026-10-22 to 2026-10-31): 91 hands-free links, 11 released within 3 s, 3 with the resend after the release: at a MOMENTUM 4 connect (2026-10-22 20:25, 1.081 s after `released`), at the end of a dictation with the Lenovo thinkplus GM2 pro (2026-10-23 23:53, 72 ms after), and 03:33 above. The evidence package for an upstream PipeWire report, which the operator writes and files under PipeWire's rules, is `contributions/CO-36-pipewire-hfp-volume-resend-after-release/`.

  **Open:** is the microphone really silenced while "mute on" (a test call or a recording through the MOMENTUM; if so, the other side of every call hears nothing)? Does `+VGM: 15` give "mute off"?
  **2026-11-11, from the recordings** (`results/laptop-only-work-2026-11-11/recordings-mining/results/sco_summary_all.txt`): the microphone data is digital silence on every recorded link from 10-20 to 11-09 (at most 1.7 % signal frames on links of 5 s or longer, up to 7.2 % on links under 2 s), against 99 to 100 % up to 10-19; the first `AT+VGM=00` is at 10-19 20:17:32. So the first question is answered for the recordings; whether the far end of a real call hears nothing is inferred, no test call was recorded. The second stays open.

  **Fix options [the operator's choice]:** a local quirk override (WirePlumber's `bluez5.hardware-database` property with the stock table plus `{ name = "MOMENTUM 4", no-features = [ hw-volume-mic ] }`), which stops the stored 0 (and, to be checked, the `+VGM`); a one-off volume reset (undone at the next connect, when the headset reports 0 again); then the same one-line entry upstream in PipeWire. **PipeWire's contributor rules** (the contributor-rules file in its tree, read 2026-10-23): no tool-written merge request descriptions, commit messages, issue text or replies to reviewers, and no automated posting; the operator writes and submits it, and evidence gathered with tools (verbatim logs) may be attached. This project gathers the evidence only.

  **Evidence:** `EX-065`, `EX-066`; raw on this machine only: `archive/incidents/20261023-momentum-mic-gain-zero/` (the user journal around the connect and the sessions, every gain line the journal holds, the state files, `wpctl status`, the captures' gain packets, `SHA256SUMS`; saved by `tmp/incident-20261023-momentum/save.sh`).

- **U16 — after a failed Connect from GNOME Settings, its device search stops for good** *(confirmed in the bluetoothd debug log, the system bus record and the source, 2026-10-23; BlueZ 5.72, this project's build; GNOME Settings 46.7; not fixed in BlueZ master `a0580dad5`, no duplicate found)*.

  **What happened** (local time, 2026-10-23; the Lenovo `联想thinkplus-GM2 pro` earbuds were connected to another device, a phone, so they could not answer):
  - **[operator]** 21:53:32 a click on the earbuds in the Bluetooth panel: a spinner, then nothing; at 21:54:28 no "searching" spinner in the panel any more; Bluetooth off at 21:54:59 and on at 21:55:17 brought the search back.
  - **[log] The connect and the stop are sent together** (`journalctl -u bluetooth`, debug on): 21:53:32.744031 `stop_discovery() sender :1.207` (GNOME Settings), at once `connect_profiles() …/dev_<earbuds> (all), client :1.207`, and MGMT command `0x0007` (Set Connectable) is sent at .744300. **No `0x0024` (Stop Discovery) is sent yet**: BlueZ's `shared/mgmt.c` sends one command at a time, and the kernel answers Set Connectable only after the connection attempt ends.
  - **[log] Five seconds later the connect fails, and the client restarts its search into the gap:** 21:53:37.873568 `connect_failed_callback() … status 4` (Page Timeout); `resume_discovery()`, `trigger_start_discovery()`; at .883635 `set_discovery_filter() sender :1.207`, at .884120 `start_discovery() sender :1.207`. Set Connectable completes at .894140.
  - **[log] Then the stale stop lands and removes the client:** .903192 MGMT `0x0024` sent, .906124 complete, `stop_discovery_complete() status 0x00`, `discovery_remove() owner :1.207`, `discovering_callback() hci0 type 7 discovering 0`. No discovery until the power cycle: 21:55:18.290614 `start_discovery() sender :1.207`, `discovering 1` at .308847.
  - **[log] The same exchange on 2026-10-11 00:26:54, same earbuds** (the system bus monitor of `bt-ui-capture`, `system-bus.log` lines 70600–70630; that monitor was not running at 21:53 on 10-23): `StopDiscovery` and `Device1.Connect` sent 20 µs apart; `Connect` → `org.bluez.Error.Failed "br-connection-page-timeout"` 5.15 s later; `SetDiscoveryFilter` → ok; **`StartDiscovery` → `org.bluez.Error.InProgress`**; then the pending **`StopDiscovery` → `org.bluez.Error.InProgress`** as well, 22 ms later.

  **[source] Why** (BlueZ 5.72, `src/adapter.c`):
  1. `discovery_stop()` (l.2423) leaves the client in `discovery_list` while its MGMT Stop Discovery is pending (`adapter->client = client`, `-EINPROGRESS`, l.2453–2459).
  2. A `StartDiscovery` from that client in the meantime finds itself still listed and is refused (`get_discovery_client()` → `btd_error_busy()`, l.2512–2519; D-Bus `org.bluez.Error.InProgress`).
  3. When the stale stop completes, `stop_discovery_complete()` (l.2145) removes the client (`discovery_remove()`, l.2153–2155) and marks the adapter not discovering. The client's new request is gone and nothing restarts it.
  4. The window is as long as the MGMT command ahead of the stop takes: here the 5 s of a paging attempt to a headset that does not answer. A connect to a reachable device ends in well under a second, which is why this is rare.

  **[inference] Three owners, to be confirmed:** BlueZ (a start from the client whose stop is still pending could cancel or follow the stop, instead of being refused and then dropped); GNOME Settings / gnome-bluetooth (it does not wait for the `StopDiscovery` reply before `Connect`, does not retry an `InProgress` start, and shows no message); the kernel only in holding Set Connectable for the length of the page, which is its documented serialisation, not a defect.

  **Workaround:** Bluetooth off and on in the panel.

  **Upstream check, 2026-10-24: not fixed, no duplicate found.**
  - **BlueZ master `a0580dad5` (2026-10-23) has the same logic.** `discovery_remove`, `discovery_complete`, `stop_discovery_complete`, `discovery_stop`, `start_discovery` and `stop_discovery` are textually identical to 5.72's (`tmp/u16-dup-check/cmp.sh`). In master: `start_discovery()` `if (is_discovering) return btd_error_busy(msg);` l.2562; `discovery_stop()` `return -EINPROGRESS;` l.2503; a second `StopDiscovery` while one is pending is refused at l.2944 (`if (client->msg)`), which is the `InProgress` reply seen on 2026-10-11.
  - **The nearest earlier fix is a different trigger:** `8486b4cd2` (Luiz Augusto von Dentz, 2020-05-28, "adapter: Fix not removing client from discovery list") removes the client when a *start* fails; it is in 5.72. The 2020 list thread it answered: https://www.spinics.net/lists/linux-bluetooth/msg85293.html.
  - **Trackers (web search, read only):** BlueZ issue #1554 (this project's report; InProgress on restart, a kernel simultaneous-discovery race, no Connect involved) and #343 (the kernel rejects the stop) are related, not the same; client-side InProgress reports (bluer #47, bleak #1036, Home Assistant #76186 and #76544) are different. No hit on GNOME's GitLab, Launchpad or lore for this sequence [inference: by web search only].
  - **gnome-bluetooth 46.2 (the 46.x line Ubuntu 24.04 ships; master the same):** `lib/bluetooth-settings-widget.c:1049` and `:1077-1080` turn setup mode off just before `setup_device`/`connect_service`; `lib/bluetooth-client.c:1241-1250` turns that into an `adapter1_call_stop_discovery` without waiting for its reply; after the connect, setup mode on → `SetDiscoveryFilter` + `StartDiscovery` (`~1197-1210`); `start_discovery_cb` (`~1165-1182`) only logs an error with `g_debug`, sets `discovery_started = FALSE` and does not retry.

  **Patch candidates:** BlueZ: drop the client from `discovery_list` as soon as its stop is queued, or let a start from a client whose stop is pending cancel or follow that stop. gnome-bluetooth: wait for the `StopDiscovery` reply before `Connect`, or retry a start refused `InProgress`.

  **Next:** a reproducer on the laptop (the operator: earbuds off in their closed case, the panel searching, a click on them, is the spinner still there 10 s later?) and in the emulator (a connect to an absent address while discovering); then the BlueZ patch.

  **Evidence:** raw on this machine only: `archive/incidents/20261024-earbuds-discovery-and-sco-gap/` (`journal-bluetoothd-2152-2156.txt`, `system-bus-20261011-002654.txt`, `system-bus-discovery-calls.txt`, `capture-connect-2153.txt`, the user journal 21:52–21:59, `SHA256SUMS`; saved by `tmp/incident-20261024-earbuds/save.sh`; real addresses inside).

- **U17 — after an HFP codec switch whose SCO connect is refused, the headset is silent for 5 s** *(confirmed in the logs, the HCI capture and the source, 2026-10-24; on the CO-02 kernel; PipeWire 1.0.5 / WirePlumber 0.4.17; not fixed in PipeWire master `73974598f` or WirePlumber master `ce5d858`, no duplicate found)*.

  **What happened** (local time; the Lenovo earbuds, A2DP → Handsfree, YouTube playing):
  - **[operator]** 2026-10-24 06:12:22 mSBC → CVSD: "No sound. Oh, sound appeared at 6:12:31." 06:12:47 CVSD → mSBC: "Big delay. The sound returned in mSBC. About three seconds of delay." A third refusal on 2026-10-23 at 22:00:33 (mSBC → CVSD) with no stream playing: the next link came with the test sound, `Setup Synchronous Connection` at 22:00:46.198849.
  - **[capture] The headset answers before the old link is gone, which is `U7`'s ordering** (`scripts/sco-switch-windows.sh` on `hci-20261023-233436.btsnoop`):

    | switch | AG `+BCS:` + Disconnect | headset `AT+BCS=` | old link's Disconnect Complete (after `+BCS:`) | new `Setup Synchronous Connection` | new link up |
    |---|---|---|---|---|---|
    | 06:12:22 mSBC → CVSD | .298580 / .298592 (handle 5) | .324563 | .491861 (+193 ms) | 06:12:27.350650 | .386887, CVSD, handle 6 |
    | 06:12:47 CVSD → mSBC | .690751 / .690774 (handle 6) | .714559 | .886915 (+196 ms) | 06:12:52.743599 | .786897, Transparent, handle 7 |

  - **[log] The kernel refuses the connect, PipeWire retries at once, and the node fails** (`scripts/user-journal.sh`, WirePlumber debug): 06:12:22.340902 `sco_do_connect, codec=1`; .340952 `connect(): Software caused connection abort. Remaining retry:1`, .340996 `Remaining retry:0`, .341032 `connect(): Software caused connection abort` — three attempts in 130 µs, all 151 ms before the old link's Disconnection Complete; `state changed 0 -> -1`, `Failure in Bluetooth audio transport`; pipewire: `bluez_output… running -> error (Received error event)`.
  - **[log] The audio comes back only through the idle timer:** 06:12:27.344984 WirePlumber `was idle for a while; suspending ...` for both nodes; `error -> suspended`; .350496 `sco_acquire_cb`, `sco_do_connect`; .399865 `ready`, `acquire complete`. The same at 06:12:47.735 → 06:12:52.739 → link at .786897. **5.004 s each time.**
  - **[log] History:** the journal (from 2026-10-20) holds only these three refused connects (22:00:33, 06:12:22, 06:12:47), all on the boot with the CO-02 module (`journal-user-abort-history.txt`).

  **[source] Why:**
  1. PipeWire's `sco_do_connect()` (`spa/plugins/bluez5/backend-native.c`, master `662fe053a` l.2677–2688) retries a connect that fails with `ECONNABORTED` twice, **immediately**, with no wait. The retry was added for this very situation: `d439b7cdd` (Huang-Huang Bao, 2021-03-22), "When I enforing HFP codec switching between HFP profiles, it has a chance of being aborted by ECONNABORTED. Seems a retry is sufficient for work around it."
  2. On failure the transport goes to error and the node to `error`. WirePlumber 0.4.17 `suspend-node.lua` starts its idle timer on `idle` **or `error`** (`session.suspend-timeout-seconds`, default 5) and then sends `Suspend`; the suspended node is started again by the stream still linked to it, which acquires and connects afresh, by then after the old link is gone.
  3. Before the CO-02 series the kernel did not refuse: it handed the connect the closing link and reported success with no link behind it (`U7`, `EX-060`), and no link followed at all: on 2026-09-29 new test sounds started 3, 2 and 26 s after the failed switches stayed silent, and the next codec change ended the first silence (corrected 2026-10-26: this said "silence until the stream was restarted by hand", which the record does not show). The series turns that into a refusal, and PipeWire's existing recovery turns the refusal into a 5 s gap. Shorter needs one of: a retry in PipeWire that waits for the old link's teardown (it knows it has just closed it), or a kernel that queues the new connect until the Disconnection Complete instead of refusing.

  **Why it matters for CO-02:** the cover letter must say that on the earbuds the user gets the audio back after about 5 s rather than never; the maintainers may prefer the kernel to wait. To be weighed before the series is sent.
  **Done:** the cover letter sent on 2026-10-27 says it, and offers the deferral as a question
  (`CO-30`); the PipeWire side is `CO-31`.

  **Upstream check, 2026-10-24: not fixed, no duplicate found.**
  - **PipeWire master `73974598f` still retries at once:** `sco_do_connect()` has the same `for (int retry = 2;;)` loop with `continue` on `ECONNABORTED` and no wait; 1.0.5 has it at `backend-native.c:1447`. `git log -S ECONNABORTED -- spa/plugins/bluez5` gives only `d439b7cdd` (above) and `5a22d0bfc` (Pauli Virtanen, 2021-01-04, "bluez5: delay SCO transport releases in case they get reacquired").
  - **PipeWire already knows the error means "too soon after the previous close"**, and handles it for a different case only. Master `spa/plugins/bluez5/bluez5-dbus.c:275-283`: "SCO socket connect may fail with ECONNABORTED if it is done too soon after previous close. To avoid this in cases where nodes are toggled between stopped/started rapidly, postpone release until the transport has remained unused for a time." (`TRANSPORT_RELEASE_TIMEOUT_MSEC 1000`). A codec switch frees the old transport and creates a new one, so that delay does not apply. The same error for the same cause is therefore not new with the CO-02 series: the series makes the kernel return it in one more case, on the first `connect()`.
  - **No commit since 1.0.5 touches the retry or the codec-switch timing** (about 90 commits to `backend-native.c`, judged by subject). The #5467 fix (`d80b80602`, `b7246d0d5`, September 2026) concerns error counting on A2DP↔HFP switches, a different path (`userspace-upstream-check-2026-10-03.md`).
  - **WirePlumber master `ce5d858` still suspends `error` nodes on the timer:** `src/scripts/node/suspend-node.lua:131` `if new_state == "idle" or new_state == "error" then`. Its only error recovery (`monitorNodeError`, `439143e`, 2026-10-19) is for ALSA.
  - **Trackers:** PipeWire's GitLab refused automated reads (an "Access Denied" bot check), so it was searched through a web search only: #1817 (ETIMEDOUT), #2783, #2896 and #1827 are different. PulseAudio MR !622 "bluetooth: Try to reconnect SCO" is the same scenario in PulseAudio (a connect right after a disconnect occasionally fails), related. No kernel patch or thread on a SCO connect arriving while the previous SCO to the same peer is disconnecting [inference: by web search only].

  **Next:** PipeWire's tracker read by the operator in a browser (the bot check blocks tools); a PipeWire change that waits for the old link, or retries `ECONNABORTED` after a short delay instead of at once, is the operator's to write and submit, with verbatim logs attached (`pipewire-contribution-rules`); the kernel side in `hci_connect_sco()`: whether waiting for the Disconnection Complete is feasible; then the same switch on the MOMENTUM 4 as the control (it answers after its old link is gone, so no refusal is expected).

  **Control, the Shure AONIC 50 on the same boot (2026-10-24, `sco-switch-windows.sh` on `hci-20261024-062043.btsnoop`):** mSBC → CVSD at 06:36:44 and CVSD → mSBC at 06:37:03; the old link's Disconnection Complete came **before** the headset's `AT+BCS=` (.394622 vs .424559; .384621 vs .426581), and `Setup Synchronous Connection` followed the AG's `OK` by 31 ms and 23 ms (links up at .548701 CVSD and 06:37:03.530667 Transparent); no refusal in the journal. **[operator]** "Switches fast." The third headset to take the fresh path.

  **Evidence:** raw on this machine only: `archive/incidents/20261024-earbuds-discovery-and-sco-gap/` (`capture-switches-0611-0613.txt`, `capture-switch-2200.txt`, `journal-user-0607-0614.txt`, `journal-user-2200.txt`, `journal-user-abort-history.txt`, `wireplumber-suspend-node.lua.txt`, `SHA256SUMS`; saved by `tmp/incident-20261024-earbuds/save.sh`; real addresses inside); the Shure control in `archive/incidents/20261024-shure-le-connected-no-audio/capture-switches-0636-0637.txt`.

- **U18 — a headset paired over LE shows "Connected" in GNOME Settings, with no audio and no entry in the sound settings** *(confirmed in the bluetoothd debug log, the system bus record, the HCI capture and the source, 2026-10-24; BlueZ 5.72, this project's build; the same code in master `a0580dad5`; no duplicate found, BlueZ #2037 possibly the same)*. A sequel of `U13`: the same first step (a device known on LE only is paired over LE), this time with the headset in its pairing mode, where it accepts LE pairing.

  **What happened** (local time, 2026-10-24; the Shure AONIC 50 in its pairing mode):
  - **[operator]** 06:27:29 a click on the Shure in the Bluetooth panel; the panel said "Connected" (06:28:12), the headset announced nothing ("usually Shure is staying connected"); the Sound panel had no Shure (06:28:46, 06:30:19), the sound stayed on the laptop's speakers. Connection off and on in the device page: "connected" again, still no sound, no Shure in the Sound panel. Forget at 06:30:48; a long press into pairing mode; at 06:31:53 the Shure listed as "Not set up"; one click, "connected" announced by the headset, LDAC.
  - **[log] Paired over LE** (`journalctl -u bluetooth`, debug on): 06:27:33.589223 `adapter_bonding_attempt() … type 1` (LE public); `LE Create Connection` at .723590 (capture); SMP Pairing Request with `LinkKey` in both key distributions, the headset's Pairing Response keeps `LinkKey` (.083718); LE encryption at 06:27:35.388; `new_link_key_callback() … type 7` (a BR/EDR key derived from the LE pairing) and `bonding_attempt_complete() … type 1 status 0x0` at 06:27:35.49; GATT `gap-profile` and `batt-profile` **connected** at .665.
  - **[log] Connect looks up the audio services, then connects none:** system bus: `Device1.Pair` → ok at 06:27:35.672060; `Device1.Connect` at .672332. bluetoothd: `connect_profiles() … (all), client :1.292`, `Resolving services` at .672424; the capture: BR/EDR `Create Connection` at .672596, `Connect Complete` 06:27:36.849665, an SDP search answered with Audio Sink (`0x110b`), A/V Remote Control, Remote Control Target, **Handsfree (`0x111e`)** and two Serial Port records by .983568. bluetoothd: `device_svc_resolved() … err 0` at 06:27:37.026961; **`Connect` → method return at 06:27:37.027484**; the next bluetoothd line is GNOME's `set_discovery_filter()` at .029043 — no second `connect_profiles()`, no HFP or A2DP connect. The SDP channel closed at 06:27:39.2 and the idle BR/EDR link was dropped at 06:27:41.376 (`Disconnect`, reason "Remote User Terminated"; `dev_disconnected() … reason 2`). The LE link stayed: GNOME's "Connected".
  - **[capture] The off/on toggle worked on LE only:** off: LE `Disconnect` 06:29:35.199976; on: `LE Create Connection` 06:29:55.822138, `gap-profile`/`batt-profile` connected at 06:29:56.37; no BR/EDR connection.
  - **[log] The working pairing went over BR/EDR:** after the Forget, the headset in pairing mode was found by inquiry (`a2dp_sink_probe()` and Hands-Free probes at 06:31:44.94, from its BR/EDR data), so the click paired with `type 0` (06:32:01.841094), `new_link_key_callback() … type 4`, then HFP connected at 06:32:03.449 and A2DP at .753.

  **[source] Why** (BlueZ 5.72 `src/device.c`; master `a0580dad5` the same, `dev_connect()` at l.2892–2912):
  1. After the SDP search, `browse_request_complete()` (l.2756) calls `dev_connect()` again for the pending `Connect` (l.2810–2811).
  2. `dev_connect()` (l.2523): with the BR/EDR link up, "Check if services have been resolved and there is at least one connected before switching to connect LE": `if (dev->bredr_state.svc_resolved && find_service_with_state(dev->services, BTD_SERVICE_STATE_CONNECTED)) bdaddr_type = dev->bdaddr_type;` (l.2529–2537). `find_service_with_state()` searches **all** the device's services. The LE GATT services `gap-profile` and `batt-profile` were connected, so the check passes and the bearer becomes the device's LE address type although no BR/EDR service is connected.
  3. Then `if (dev->le_state.connected) return dbus_message_new_method_return(msg);` (l.2548–2549): success, nothing connected.
  **[inference]** The branch is read from the absence of a second `connect_profiles()` debug line, which the BR/EDR path prints first (l.2414); the other routes to the same return need the BR/EDR link down or unknown, and the capture shows it up from 06:27:36.85 to 06:27:41.38.

  **Owners:** BlueZ (the check should ask for a connected *BR/EDR* service, or `Connect` should not report success with no BR/EDR profile connected when the device offers audio); `U13`'s LE-first pairing choice (the Flags `0x00` reading) is what put the headset on LE in the first place. GNOME shows "Connected" because BlueZ's `Connected` is true for the LE link; it has no way to see that the audio is missing.

  **Workaround:** Forget, then pair again with the headset in pairing mode and the panel searching, so that it is found over BR/EDR first (worked at 06:32:01).

  **Upstream check, 2026-10-24: not fixed, no duplicate found.**
  - **Origin of the check:** `aa0b1a0c1` (Luiz Augusto von Dentz, 2016-08-12, "core/device: Fix not connecting services properly"): "Device.Connect shall check if the service discovery is pending or no service have been connected yet before switching to LE otherwise these services may never be connected." Its case is a BR/EDR device whose BR/EDR services are not connected yet; connected LE services were not considered.
  - **Master `a0580dad5` keeps it** (`src/device.c:2901-2911`, then `if (dev->le_state.connected) return dbus_message_new_method_return(msg);` at l.2925), and the same pattern a second time in `device_connect_profiles` (l.2855-2860: no pending profile, services refreshed, any connected service → success). `find_service_with_state()` (l.367) has no bearer argument. Later changes to this region (`03240630b` PreferredBearer, `6d8260cf6`, `1c2ec2990` and others) do not change the check (judged by reading the current code; not every diff read).
  - **PreferredBearer does not avoid it:** it is applied in `select_conn_bearer()` (l.2915), which `dev_connect()` reaches only when the BR/EDR link is down; here the SDP link is up when `dev_connect()` runs again [inference from the code].
  - **The fix has what it needs:** profiles declare their bearer (`src/profile.h:15-17`, `BTD_PROFILE_BEARER_ANY/LE/BREDR`), GAP and Battery as LE (`profiles/gap/gas.c:353`, `profiles/battery/battery.c:329`), A2DP and AVRCP as BR/EDR (`profiles/audio/a2dp.c:3852`, `:3872`, `avrcp.c:4915`, `:4999`), and `device_remove_pending_services()` already filters by it (`device.c:8560-8563`).
  - **Trackers (web search, read only):** BlueZ #2037 (a Sony WH-1000XM6, `Connected: yes` and `LE.Connected: yes` with no audio card; closed as stale 2026-10-01, no root cause) is possibly this bug, unconfirmed; #2700 (a neckband paired over LE only, then "br-connection-key-missing") is related, a different failure. lore returned 403; Launchpad and GNOME's GitLab not searched.

  **Patch candidate:** count only services whose profile bearer is not LE in the two checks (`dev_connect()` and `device_connect_profiles()`), e.g. a bearer argument for `find_service_with_state()`; a test in the emulator (a dual-mode device with a connected LE GATT service, then `Connect`); together with `U13`'s Flags patch. #2037 is worth a comment from the operator once the patch exists.

  **Evidence:** raw on this machine only: `archive/incidents/20261024-shure-le-connected-no-audio/` (`journal-bluetoothd-0626-0633.txt`, `system-bus-pair-connect-062733.txt`, `capture-pair-062733.txt`, `capture-toggle-0629.txt`, `capture-pair-063201.txt`, the user journal 06:26–06:38, `SHA256SUMS`; saved by `tmp/incident-20261024-shure/save.sh`; real addresses inside).

- **U19 — after a headset leaves Handsfree for A2DP, the Sound panel's input meter stays dead on the laptop's microphone** *(observed by the operator; confirmed in the user journal, the audio policy log and the source, 2026-10-24; caused by Ubuntu's patch `lp-2122640-bluetooth-audio-glitch.patch` in WirePlumber 0.4.17-1ubuntu4.1, not in upstream WirePlumber; GNOME Settings 46.7-0ubuntu0.24.04.6, PipeWire 1.0.5)*.

  **What happened** (local time, 2026-10-24; the Shure AONIC 50; GNOME Settings' Sound panel open):
  - **[operator]** After the switch from Hands-free to Headset (A2DP) the Input section showed the laptop's internal microphone, but its level meter did not move while the operator spoke or made loud sounds; mute and unmute changed nothing. Back in Hands-free the meter worked on the Shure's microphone; choosing the internal microphone by hand while in Hands-free made its meter work, and it followed the input volume. Back to Headset: dead again ("It appears a bug … Once again").
  - **[log] The panel opens no capture on the new default source** (`journalctl -u bt-audio-policy`; `capture[GNOME Settings]` lists the sources the panel's streams record from):
    - 08:04:59 GNOME Settings' capture `Shure AONIC 50` → none; `default audio.source` `Shure AONIC 50` → `bluez_input.<the Shure>.0` → the laptop's microphone (`Family 17h/19h HD Audio Controller Analog Stereo`); profile `headset-head-unit-msbc` → `a2dp-sink`; 08:05:00 capture → `monitor of Shure AONIC 50` only (the output meter). No capture on the laptop's microphone. (The middle value is the recorder's: `scripts/bt-audio-policy.py:71-74` prints a node's raw name once the node is gone; the default itself did not pass through a removed node.)
    - 08:07:07 (in Hands-free, the input picked by hand): capture → `Family …; Family …; monitor of Shure AONIC 50`: the meter is attached.
    - 08:08:42 the same as 08:04:59.
  - **[log] The opposite direction works:** 08:03:51–52, A2DP → Hands-free, default source the laptop's microphone → `Shure AONIC 50`, capture none → `Shure AONIC 50; monitor of Shure AONIC 50`: the meter followed the new default.
  - **[log] The panel does open the meter; WirePlumber destroys it** (`archive/…/journal-user-0755-0812.txt`, lines 28294–29305):
    - 08:04:59.044924 `Bluetooth device removed, preventing non-Bluetooth devices from linking for 2 seconds`;
    - 08:04:59.051861 `[GNOME Settings] CREATE_RECORD_STREAM tag:478 … source-name:53` (53 is the laptop's microphone, the index the hand pick at 08:07 used);
    - 08:04:59.734–.753 `... target not found, reconnect:false` / `... destroy node`;
    - 08:04:59.754620 `[GNOME Settings]: ERROR … tag:478 error:25 (Input/output error)`.
    - 08:08:42 the same (window .030108, the meter as tag 1173, destroyed from .051).

  **[source] Why** (installed `/usr/share/wireplumber/scripts/policy-node.lua`, 0.4.17-1ubuntu4.1):
  1. When a Bluetooth node is removed, Ubuntu's patch disables linking of non-Bluetooth targets for 2 s (l.1024–1042; changelog: "Prevent bluetooth profile switch to output some sound on another device during the transition (LP: #2122640)").
  2. A new stream whose target is not Bluetooth gets `skip_this_target = true` (l.755–760): no link, nothing logged.
  3. `si_flags[si.id].was_handled = true` is still set (l.822), although nothing was linked.
  4. The level bar opens its stream with `PA_STREAM_DONT_MOVE` (GNOME Settings 46.7 `panels/sound/cc-level-bar.c:197`), which pipewire-pulse makes "don't reconnect"; at the next rescan "dont-reconnect and was already linked" drops the target (l.766–768), and the stream is told "target not found" and destroyed (l.789–816).
  5. GNOME Settings does not retry: the level bar sets no state or failure callback (`cc-level-bar.c:187-188`); it re-attaches only when the default source changes again (`cc-sound-panel.c:151-169`, `191-209`), which after a switch to A2DP it does not.
  The opposite switch works because the new target is the Bluetooth source, which the patch lets through; the hand pick works because no Bluetooth removal falls in its 2 s.
  **[inference]** Any stream opened with "don't move" to a non-Bluetooth device within 2 s of a Bluetooth node's removal is lost the same way (other level meters, some recorders).

  **Owner:** Ubuntu's WirePlumber package (`d/p/lp-2122640-bluetooth-audio-glitch.patch`, Antoine Lassagne, 2025-09-11; LP #2122640, Fix Released for Noble). Upstream WirePlumber is not affected: its master (`src/scripts/linking/rescan.lua`) only pauses the rescan triggers and never marks an unlinked stream as handled [read in master; MR 655, which the patch is said to rewrite, could not be fetched].

  **Impact:** the panel names a working microphone as the input and shows no signal from it, so a user concludes that the microphone is broken. Whether an application recording at that moment gets the laptop's microphone was not tested.

  **Patch candidate (an Ubuntu SRU):** set `was_handled` only when a link was made:
  ```lua
  if skip_this_target == false then
    createLink (si, si_target, can_passthrough, exclusive)
    si_flags[si.id].was_handled = true
  end
  ```
  so that the rescan at the end of the 2 s links the meter [inference, not run]. Optional, GNOME side: the level bar could retry when its stream fails (unchanged on gnome-control-center main).

  **Upstream check, 2026-10-24:** Noble has nothing newer than 0.4.17-1ubuntu4.1; LP #2122640's comments report no such regression; no Launchpad or GNOME report matches. Related, not the same: gnome-control-center #1550 (the panel not refreshed when devices change elsewhere), WirePlumber #682 (a 0.5.4 crash at a profile switch).

  **Again, 2026-10-26 [operator]:** Hands-free → Headset with the Shure's microphone as the input: the meter froze at the level it showed at the switch (05:34:04, 05:36:16). At 05:32:25 the input was already the internal microphone before the switch, and the meter kept working. This agrees with the traced cause: only a meter stream attached to the Bluetooth source is destroyed when that source goes. Not yet read in the journal for these times.

  **Next:** a test on the laptop (the patched line in a user override of `policy-node.lua`, then the Hands-free → A2DP switch; the operator's decision); whether a recording application loses its stream the same way; then a Launchpad report with the patch, the operator's.

  **Evidence:** raw on this machine only: `archive/incidents/20261024-shure-mic-meter-and-vgm/` (`audio-policy-0755-0812.txt`, `atspi-0755-0812.txt`, the user and bluetoothd journals 07:55–08:12, `SHA256SUMS`; saved by `tmp/incident-20261024-shure-mic/save.sh`; real addresses inside).

- **U20 — the Shure AONIC 50's microphone ignores the input volume in Hands-free** *(observed by the operator, the commands confirmed in the HCI capture, 2026-10-24; PipeWire 1.0.5; the headset's behaviour inferred)*. Related to `U15` (the MOMENTUM 4's microphone gain of 0 at connect): the same hardware-volume path.

  **What happened:**
  - **[operator]** In Hands-free the Input volume slider of the Shure was moved over its whole range; the level meter showed "exactly the same" whatever the level. At 0 the panel showed the muted sign; unmuting brought the meter back.
  - **[log]** `node[Shure AONIC 50 Audio/Source] volume` 0.87 → 0.36 → 1.0 → 0.07 → 1.0 → 0.0 → 0.25, 08:04:05–08:04:43 (`journalctl -u bt-audio-policy`).
  - **[capture] Every move went to the headset as hardware gain:** `+VGM: 13` with the link setup (08:03:51.928), then `+VGM: 12` … `5` (08:04:05.27–.67), `6` … `15` (08:04:08.50–.71), `14` … `1` (08:04:16.57–17.06), `2` … `15` (08:04:24.96–25.09), `14` … `0` (08:04:27.89–28.06), `4` (08:04:43.00) (`scripts/capture-window.sh … 'VGM|VGS|…'`).
  - **[capture] The headset asks for it:** at the service level connection, 06:32:03.463558, the Shure sent `AT+BRSF=955` (binary `11 1011 1011`: bit 4, "remote volume control", is set) and `AT+VGM=15` at .719573.
  - **[inference]** PipeWire applies no software gain when the headset takes the gain, so the meter shows what the headset sends; with the gain from 15 to 0 the meter did not change, so the Shure does not apply `+VGM` to its microphone. Not ruled out: an automatic gain in the headset that hides it.

  **Owners:** the headset's firmware (it announces remote volume control and ignores the microphone gain); on the laptop, PipeWire's per-device quirk table (`bluez-hardware.conf`) is the place for such a headset (software gain for the Handsfree source). Under PipeWire's rules a report or entry is the operator's to write.

  **Workaround:** set the recording level in the application.

  **Upstream check, 2026-10-24: no quirk entry for this headset, no report found.**
  - **[source] PipeWire 1.0.5** (master `73974598f` the same logic): `AT+BRSF` bit 4 sets `has_volume` for speaker and microphone together (`spa/plugins/bluez5/backend-native.c:793`; master l.1124); the headset's own `AT+VGM=n` makes the microphone gain active (l.1047–1063 → 401–403), unless the device has the quirk that clears `hw-volume-mic` (`broken_mic_hw_volume`, l.1049, set at l.2271–2277, which logs "microphone HW volume disabled by quirk"); a slider move becomes `+VGM: n` (l.1887–1908, 1854–1885); with the gain active the software volume of the mono source is 1.0 (`bluez5-device.c:2363–2369`).
  - **[log]** WirePlumber at the connect (06:32:01–03): `device quirks:00000000`, `hw-volume-profiles:000000fc` (Handsfree included); no "disabled by quirk" line (`scripts/user-journal.sh --since "2026-10-24 06:31:50" --until "2026-10-24 06:32:15" -g "quirks:|hw-volume-profiles|AT\+VGM|disabled by quirk"`).
  - **The table:** the installed `/usr/share/spa-0.2/bluez5/bluez-hardware.conf` has one `hw-volume-mic` entry, `{ name = "Air 1 Plus", no-features = [ hw-volume-mic ] },` (l.30), none for Shure or `00:0e:dd`; master the same. That entry came with `9d38d375d` (2021): "Some headsets emit AT+VGM even though +VGM commands do not actually adjust the recording volume" — this case.
  - **Trackers (PipeWire GitLab, read only):** no issue names the AONIC 50; #678 (open, "Adjusting Bluetooth microphone hardware volume": "on none of the headsets does the VGM value actually affect the volume of the recorded audio") is the same class, where the quirk came from.
  - **Candidate entry** (the operator's to submit, under PipeWire's rules): `{ name = "Shure AONIC 50", no-features = [ hw-volume-mic ] },` — matched on the BlueZ `Name`; with it the slider becomes software gain [inference from the code, not run]. A local test is possible through WirePlumber 0.4.17's `bluez5.hardware-database` property, which replaces the whole table (the copy must keep the adapter section: this laptop's adapter has quirk `00000004`). The test would also rule out an automatic gain in the headset.
  - **Speaker side:** the Shure also reported `AT+VGS=06`, so the Handsfree output volume is hardware volume too; whether it honours `+VGS` needs a listening test.

  **Evidence:** as `U19` (`capture-vgm-0803-0804.txt`, `capture-slc-063203.txt`, `audio-policy-0755-0812.txt`).

- **U29 — a headset that no longer accepts the laptop's key: Connect fails as "br-connection-unknown"; after Forget, setting it up outside pairing mode fails, and GNOME says nothing** *(observed by the operator 2026-11-07 about 11:16–11:19; read in the bluetoothd journal, the desktop journal, the HCI capture and the source; the MOMENTUM 4; BlueZ 5.72, GNOME Settings 46.7, gnome-bluetooth 46.0)*. The GNOME half is `U13`'s silent failure, now found in source.

  **Owners** (added 2026-11-16; dossiers in `contributions/README.md`): the headset (it dropped the key, why unknown, and its refusals are correct); BlueZ, for the "unknown" name (`CO-40-ubuntu-bluez-a2dp-connection-refused-backport/`, `a6ac17f0e393` as a 5.72 backport), the temporary row kept by non-discoverable reports (`CO-39-bluez-temporary-device-kept-by-non-discoverable-reports/`) and the emulator's ignored reason (`CO-41-bluez-emulator-io-cap-negative-reply-reason/`); GNOME, for showing nothing (`CO-42-gnome-bluetooth-silent-pairing-failure/`).

  **What happened:**
  - **[operator]** The MOMENTUM 4 was listed in the Bluetooth panel as "Not set up"; clicking it changed nothing, and it seemed the headset was not in pairing mode. Switched off, it stayed listed. Switched on in pairing mode, it connected and played the test sound.
  - **[operator, asked 2026-11-07]** Whether the headset was paired with another device or reset between 11-04 and 11-06, and whether the operator clicked Forget at 09:41: **not remembered; both unknown for good.** The Lenovo earbuds: switched off by the operator within about a minute before the pairing attempts (the exact time not remembered). **[log]** This matches: the earbuds' link was ended from their side at 11:17:02.19 (`dev_disconnected() … reason 3`), exactly 60 s before the first click (11:18:02.48), and bluetoothd logged nothing more from them (its last line in the collection is 11:21:42; collected 11:32). Unrelated to the headset's failure.
  - **[log] The headset dropped the laptop's key between 11-04 and 11-06.** The last link that worked: A2DP connected 2026-11-04 08:08:42, ended by the headset 13:05:58. The next contact, 2026-11-06 15:52:47: `bonding_attempt_complete() … status 0x5`, and so at every connect after it. The laptop's key did not change (no `new_link_key_callback()` for the headset since 2026-10-20). In between the laptop was off (11-04 13:53 → 11-05 19:33), then without Bluetooth for a whole boot (`BT-16`, to 11-06 15:47). Why the headset dropped the key is not known.
  - **[capture] The refusal:** 2026-11-07 09:38:54.099 Link Key Request → Link Key Request Reply (the stored key) → 09:38:54.162 `Auth Complete` "Authentication Failure (0x05)"; again at .272 → .337.
  - **[log] What the user was told:** 09:38:53, 09:40:12 and 09:41:21, Connect from the desktop (`connect_profiles() … (all), client :1.87`): Hands-free "Connection refused (111)", A2DP `-11`; GNOME Shell 09:41:21.772 `Failed to connect device "MOMENTUM 4": GDBus.Error:org.bluez.Error.Failed: br-connection-unknown`. **[inference]** The name comes from A2DP's `-11` (EAGAIN), the last profile to fail, which `btd_error_bredr_conn_from_errno()` has no case for (5.72 `src/error.c`, `default:`); the authentication failure itself is not passed on. **[log + source] Traced 2026-11-07** (an outside reviewer found the upstream fix; checked here, `reviews/2026-11-07T1341Z-u29-source-investigation-reviewer-2-verbatim.md`): AVDTP's socket got `ECONNREFUSED` at every attempt (`avdtp_connect_cb() connect to <headset>: Connection refused (111)`, 09:38:54.442, 09:39:38.40, 09:40:13.83, 09:41:21.77; once `ECONNRESET`, 09:40:27). The kernel chose it: `l2cap_security_cfm()` arms the 100 ms `L2CAP_DISC_TIMEOUT` for a `BT_CONNECT` channel whose security failed, and `l2cap_chan_timeout()` closes it with `ECONNREFUSED` (`7.0.0-42` `l2cap_core.c:7697-7701`, l.430-432; Auth Complete failure 09:38:54.337, refusal .442). A2DP's `error_to_errno()` (running tree `profiles/audio/a2dp.c:307-317`) turns it into `-EAGAIN`. **Fixed upstream by `a6ac17f0e393`** ("a2dp: Fix connection error message", Frédéric Danis, 2024-08-21, first in 5.78; one `case ECONNREFUSED:`), whose message describes this case (a peer that removed the pairing, HFP and A2DP both supported); with it the reply would be `br-connection-refused`. A backport candidate for 5.72; it still would not say "key". **[experiment] Tested 2026-11-07 in QEMU** (two guests on emulated controllers, `co03-noble-vm:1`; the laptop's tree, `profiles/audio/a2dp.c` SHA-256 `53a7125948f2ba8df2e07c14075acd798c28671a14b9701c6d2c890b0fe03a36`, built unchanged and with `a6ac17f0e393` applied by `git am`, unedited):
    - **Setup.** The peer is paired and trusted. The key in host0's kernel is then replaced, so the emulated controller answers `Auth Complete` 0x05. An SDP channel holds the ACL up without authentication, as at 09:38. A D-Bus client calls `Device1.Connect()`.
    - **Without the fix:** `br-connection-unknown` 10/10.
    - **With the fix:** `br-connection-refused` 10/10.
    - Every run logged `avdtp_connect_cb() … Connection refused (111)`. The profile line reads `Resource temporarily unavailable (11)` without the fix and `Connection refused (111)` with it.
    - **Control.** With no ACL held, authentication fails during link setup and gives `Permission denied (13)` and `br-connection-unknown` on both builds (5/5 each). The fix changes nothing on that path.
    - **Not reproduced:** Hands-free failing first (the emulated peer offered A2DP only), a real headset dropping its key, and the laptop's kernel (the guest runs the image's CI kernel).
    - Scripts, result tables and checksums: `results/u29-emulator-2026-11-07/` §1; the raw runs were in a work area directory that is not in the tree.
  - **[log] The headset was removed from the laptop at 09:41:42.75:** `btd_device_set_temporary() temporary 1`, removal from the accept list, then at the disconnect (09:41:44.81) "Removing temporary device" and `Unpair Device` (mgmt `0x001b`). That is BlueZ's `RemoveDevice` path. The Bluetooth panel was open 09:41:26–09:41:46 (`app-gnome-gnome\x2dbluetooth\x2dpanel-475925.scope`). **[inference]** A Forget in the panel; who clicked it is not recorded.
  - **[capture] 11:16:09, the headset connected by itself:** Accept Connection Request (.509), three Link Key Requests (11:16:11.018, 12.620, 13.818), each answered with a Negative Reply (the laptop has no key now). No IO Capability exchange followed; the headset disconnected at 11:16:14.275, "Remote User Terminated Connection (0x13)". That connection created the device in BlueZ (`device_create()` 11:16:10.138), unpaired, which is the "Not set up" row.
  - **[capture] 11:18:02 – 11:18:51, ten clicks, ten refusals:** each `Pair Device` paged the headset, sent Authentication Requested, gave a Negative Reply to the Link Key Request, and answered the IO Capability Request ("DisplayYesNo", "Dedicated Bonding - MITM required"). About 50 ms later the headset ended it: `Simple Pairing Complete` and `Auth Complete` "Pairing Not Allowed (0x18)" (first at 11:18:03.132). BlueZ: `pair_device_complete() Rejected (0x0b)`; GNOME Settings: `Setting up /org/bluez/hci0/dev_… failed: GDBus.Error:org.bluez.Error.AuthenticationRejected: Authentication Rejected`, ten times, nothing on screen.
  - **[capture] How the 09:38 link came up** (checked 2026-11-07 for the sixth outside reviewer's §3.1, `reviews/2026-11-07T1415Z-u29-source-investigation-reviewer-6-verbatim.md`):
    - The laptop paged the headset: `Create Connection` 09:38:53.670, `Connect Complete` 09:38:54.015 with encryption disabled.
    - An SDP channel (PSM 1) was connected at .072, at SDP security, so the ACL was up without authentication.
    - HFP and then A2DP each sent `Authentication Requested` on that connected ACL (.094, .267). Each got `Auth Complete` 0x05 (.162, .337), and no L2CAP request for PSM 3 or 25 was sent before it.
    - So the kernel's 100 ms timer gave `ECONNREFUSED`. Had the ACL been created for the profile itself, with authentication during setup, the error would have been `EACCES` (13).
    - The HCI status reaches no socket on this path, so no errno fix can say "key". `a6ac17f0e393` only turns "unknown" into "refused".
    - Saying "key" needs a device-level signal from `MGMT_EV_AUTH_FAILED` (the reviewer's §3.3; the maintainer's unmerged 2021 agent-API proposal, patchwork series 505973).
    - Master's `Device1.Disconnected` reason `org.bluez.Reason.Authentication` (`53db78000`, 5.83) would not fire for 0x05: the kernel sets `HCI_CONN_AUTH_FAILURE` only for 0x06 (`hci_event.c:3500-3501`).
  - **[log] Each failed click also restarted the timer:** ten `btd_device_set_temporary() temporary 0` / `temporary 1` pairs from 11:18:02.48 to 11:18:51.19 (`pair_device()` clears the timer, and the failure re-arms it). The decisive 11:16:44 to 11:18:02 window had only the advertisements. The two other temporary devices in the log were removed 30.48 s and 30.65 s after their last report.
  - **[source] The emulator cannot say "Pairing Not Allowed":** `emulator/btdev.c` `cmd_io_cap_negative_reply()` (master l.3395-3407) completes SSP with `BT_HCI_ERR_AUTH_FAILURE` and ignores the reason given. So an emulated refusal reaches `AuthenticationFailed`, not `AuthenticationRejected`. This is a one-line upstream emulator fix candidate (the reviewer's §6.2).
  - **[log] 11:18:57.36, the click with the headset in pairing mode:** new key 11:18:58.578, `pair_device_complete() Success`, A2DP streaming 11:19:03, GNOME Settings' test sound 11:19:07.

  **The operator's two impressions, checked 2026-11-07** (`PRESENCE.md` in the evidence folder):
  - **"Not in pairing mode, so it should not be offered": supported by the capture.** Until 11:18:52 the headset was not discoverable: its LE advertisements carry flags `0x18`, with neither discoverable bit, and it answered none of nine BR/EDR inquiry rounds (11:16:16 – 11:18:39). At 11:18:52 it answered one with its full service list (pairing mode). BlueZ made no row from those advertisements (5.72 `src/adapter.c` `device_is_discoverable()`; the first one, 11:16:06.81, created nothing). The row came from the headset's own connection at 11:16:09. **[source]** After that, each non-discoverable advertisement kept the row: `btd_adapter_device_found()` calls `device_update_last_seen()` for an existing device *before* the check that drops a non-discoverable report, and that restarts the 30 s temporary-device timer (`src/device.c`). So for three minutes the panel offered "Not set up" for a headset whose own broadcasts said it could not be set up, and every click failed. "It should be absent" is one possible remedy; another is telling the user to put it in pairing mode. Which one fits BlueZ and GNOME is not settled. **[experiment] Reproduced 2026-11-07 in QEMU** (the laptop's tree, emulated controllers, `results/u29-emulator-2026-11-07/` §2):
    - **Setup.** An unpaired peer connects over BR/EDR, then drops the link. It then advertises with flags 0x18 every 10 s for 120 s.
    - **Result.** The device object stayed 153.9 s and 153.7 s after the disconnect, and went about 30 s after the last report that reached bluetoothd (30.4 s, 30.2 s).
    - **Control.** With no advertising, the device went 30.7 to 30.8 s after the disconnect (3/3).
    - **RSSI.** It never changed under plain or GNOME-style `{Discoverable: true}` discovery.
    - **Early removal.** In 2 of 9 such runs the object went while the peer still advertised: only about one beat in three reached the scanner. So the lifetime follows reports received, not advertising sent.
  - **"Switched off, it stayed listed": true, and expected.** The headset was silent from 11:18:29.74 to 11:18:49.11 (19.4 s) while the laptop was scanning (8 reports from other devices, an inquiry round ended 11:18:39.74), which fits the switch-off. BlueZ drops an unpaired device 30 s after it was last seen (`TemporaryTimeout`, the default here), and the disconnect at 11:18:31.47 restarted that timer (`device_remove_connection()` → `device_update_last_seen()`), so the row could not have gone before about 11:19:01.5. The panel gives no sign that a row is based on an old sighting. Recorded as **doubtful as a defect**, so a repeat can be measured against it: a row still there more than 30 s after a switch-off, with the laptop scanning, would be one.

  **[source] Why GNOME shows nothing:** gnome-bluetooth 46.0 `lib/bluetooth-settings-widget.c:944-951` (master `de5582b4`, l.934–941): a failed setup turns the row's spinner off; in the error branch the message is commented out (`//FIXME show an error?`), and only `g_warning()` is left. The `AuthenticationFailed` and `AuthenticationCanceled` branches are empty FIXMEs. `U13` (the Shure, refused over LE) went through the *other* one: its three `pair_device_complete()` lines read `Authentication Failed (0x05)` (`archive/incidents/20261021-shure-le-pair/journal-bluetooth-0600-0640.txt:4899`, `5008`, `5097`), which BlueZ returns as `AuthenticationFailed`. That is the empty FIXME branch, so U13 left no "Setting up" warning at all (none in `journal-all-0615-0640.txt`). Corrected 2026-11-07; an earlier line here said "the same branch". **Ubuntu's package changes neither file** (read 2026-11-07: `46.0-1ubuntu1`, installed, carries two patches, both upstream backports, `de707f59` "lib: Don't trigger discovering if adapter is unpowered" in `lib/bluetooth-client.c` and its test `3d45205c` in `tests/integration-test.py`; the `.debian.tar.xz` from Launchpad, SHA-256 `4661cc83…` as in its `.dsc`, kept in `cache/gnome-bluetooth3-46.0-1ubuntu1/`).

  **Not defects:** the headset refusing to pair outside pairing mode (as it should), and the laptop's Negative Reply after the Forget.

  **Owners:** gnome-bluetooth (show the failure; for `AuthenticationRejected` the useful text is "put the device in pairing mode"); BlueZ (a Connect that fails because the peer rejects the stored key could say so: `src/error.c` already has a key-missing name for `EBADE`) [inference]. The kernel reports this rejection as `ECONNREFUSED`, the same as any refused channel, so a key-specific name would need the bonding status (master `00969bdb17ea` does that for `MGMT_STATUS_AUTH_FAILED` on another path; whether it reaches this one is not checked).

  **Impact:** the panel never says that the headset no longer knows the laptop, or that it has to be put in pairing mode. The user sees "unknown" errors, then clicks that do nothing.

  **Next:** for the silent setup failure, not a new report: gnome-bluetooth #18 ("Show error when pairing or connecting fails", open since 2009) already covers it, and MR !137 is the open fix (it covers `U13`'s branch, not this case's). The operator's contribution would be evidence on #18 or !137, tested on master 11-07 (`results/u29-gnome-pairing-feedback-2026-11-07/`): with !137 applied, `AuthenticationFailed` and `AuthenticationCanceled` show a toast, and `AuthenticationRejected`, this case, still shows nothing. Also with !137: a device removed during pairing gives a GLib CRITICAL (6/6 runs, none on master), and a deliberate Cancel can show a "failed" toast; `a6ac17f0e393` as a 5.72 backport candidate (with an emulator test); the row-lifetime experiment: done 11-07, reproduced (`results/u29-emulator-2026-11-07/`). Candidates from the sixth reviewer: a BlueZ report for the row kept by non-discoverable reports (no existing report found; a guard before `device_update_last_seen()` sketched in its §1.6), the one-line emulator fix for the IO Capability Negative Reply reason, and, for a "peer rejected our key" signal, first evaluating master's `Device1.Disconnected` reason (`53db78000`, 5.83; transient, and not raised for 0x05) before resuming the 2021 agent-API thread (the second reviewer, 11-07). A candidate patch exists, local only (`results/u29-lifetime-patch-2026-11-07/`, master `a80671987` and a 5.72 port, `src/adapter.c` +15 −2): a non-discoverable report no longer refreshes a temporary, unconnected device. In QEMU it removes the U29 row 30 s after the disconnect, and leaves discoverable, filtered, paired, pairing and connected devices as before (108 runs plus 5 reruns; `make check` 35/35; checkpatch clean). Open before any send: the no-Flags case changes the same way, the pairing arm did not exercise reports, BlueZ CI not yet run.

  **Evidence:** sanitised from 11:15:30, `evidence/sessions/20261107-113143-momentum4-not-set-up/` (the headset is `AA:BB:CC:00:00:01`, the other headset `AA:BB:CC:00:00:07`). Raw: bluetoothd journal (`journalctl -o short-iso-precise _COMM=bluetoothd --since … --until … --grep …`, windows 2026-11-04 08:00 → 11-06 15:50, 11-06 15:50 → 11-07 09:38:50, 09:41:30 → 09:43:05), the desktop journal (`scripts/user-journal.sh --since "2026-11-07 09:41:00" --until "2026-11-07 09:41:50"`, and 11:15:30 → 11:19:10 with `-g 'gnome-shell|control-center|…'`), the captures `hci-20261106-165649` (09:38:53–09:38:55) and `hci-20261107-110649` (11:16:09–11:16:15, 11:18:02–11:18:06) read with `scripts/capture-window.sh`. Those decodes show the link key, so none is kept.

- **U32 — in pairing mode the Shure AONIC 50 accepts the LE pairing that GNOME Settings starts, and the result is a headset shown as "Connected" and "Paired" that has no audio at all; GNOME Settings offers no way to pair it over BR/EDR, and says nothing** *(observed by the operator 2026-11-30 about 01:34–01:43, read in the HCI capture the same night; BlueZ 5.72 (the CO-03 staged build), GNOME Settings 46, kernel 7.0.0-44; linked to `U13`)*.

  **Why it matters more than U13 did.** In `U13` (2026-10-21) every LE attempt failed and the GUI route worked once the headset had connected over BR/EDR by itself. Here the GUI route *succeeds* into a dead end: a bond over the wrong transport, a "Connected" row, no entry in Sound, and no hint of why. **[operator]** A user without a terminal cannot set the headset up, and nothing on screen tells them what to do. Severity for daily use: the headset is unusable from the GUI.

  **What happened** (local time, 2026-11-30; capture `bt-20261129-212103.btsnoop`, decoded with `btmon -T -r`):
  - **01:29:52** Bluetooth powered on (it had been powered off at 21:42:26 the evening before). The other headset reconnected with its stored key.
  - **01:34:03–01:34:05 [capture]** the Shure itself connected over BR/EDR and asked for a link key; the laptop had none (three Link Key Request Negative Replies), and the headset disconnected (reason 0x13). The laptop's BR/EDR bond with it was already gone; when it was lost is not on record here.
  - **01:34:24 and 01:34:33 [capture]** two clicks in Settings, headset not in pairing mode: `MGMT Pair Device` over LE, our `SMP Pairing Request`, the headset's `Pairing Failed: Pairing not supported (0x05)`, `Pair Device … Authentication Failed (0x05)`. This is `U13` again, silent as before.
  - **01:40:54 [capture]** the headset in pairing mode; the click again goes over LE (`LE Create Connection`). This time the headset **answers the SMP Pairing Request**:
    - ours: DisplayYesNo, `Bonding, MITM, SC, CT2`, initiator keys `EncKey Sign LinkKey`, responder keys `EncKey IdKey Sign LinkKey`;
    - its: NoInputNoOutput, `Bonding, No MITM, SC, CT2`, initiator keys `EncKey LinkKey`, responder keys `EncKey IdKey LinkKey`.

    Both sides agreed to derive a BR/EDR link key from the LE key (cross-transport key derivation, the `LinkKey` bit with CT2).
  - **01:41:09 [operator, capture]** the "allow pairing?" dialog, answered yes (`MGMT User Confirmation Reply`); LE encryption on; **01:41:10.202** `Pair Device … Status: Success` — bonded over LE.
  - **01:41:11–01:41:17 [capture]** bluetoothd opened a BR/EDR connection, ran SDP (PSM 1: 13 Service Search Attribute exchanges, the last for PnP Information, all answered), closed the channel at 01:41:15.76 and disconnected the link itself at 01:41:17.92 (HCI `Disconnect`, reason 0x13; `Disconnection Complete` 0x16, local host). **No AVDTP (PSM 25) and no RFCOMM connection was attempted:** no audio profile was ever connected. (Corrected the same night: a first reading told the operator that the headset had kept the BR/EDR channel "authorization pending"; that was the normal pending answer to the SDP channel, which then opened.)
  - **01:42:46 [operator screenshot]** Settings: Shure AONIC 50, Connection on, Paired Yes, **Type Unknown** (no Class of Device, which only a BR/EDR inquiry or connection supplies to the panel). **01:43:11** Sound: only the laptop's own output. **[state] 01:43:48** `wpctl status`: no Bluetooth device at all; WirePlumber's default sink and source are still configured to the Shure's earlier BR/EDR nodes.
  - **[capture] The classic side was never discovered:** in the capture from 01:29:52 to 01:43, the Shure appears 30 times in LE advertising reports and 33 times in MGMT Device Found/Connected events, and never in a BR/EDR inquiry result, though GNOME's discovery ran inquiry every 16 s.

  **[source, from U13, not re-read tonight] Why the click goes to LE:** `Pair()` picks the bearer with `select_conn_bearer()`, which returns LE for a device known on LE only; a Flags field of `0x00` in its advertising is read as no Flags, so its BR/EDR side is never learnt from advertising; `PreferredBearer` (5.80) applies only to devices known on both bearers.

  **Not yet known:**
  - whether bluetoothd stored a BR/EDR link key derived by CTKD (reading the device's storage needs the operator: it holds keys), and whether the headset kept one;
  - why bluetoothd connected no BR/EDR profile after the SDP. Our reading: a bond made over LE triggers BR/EDR service discovery but not a profile connection; BlueZ source not yet read for this path;
  - whether the panel's Connection switch, or `bluetoothctl connect`, would bring up A2DP/HFP on the derived key;
  - why the headset accepted LE pairing tonight and refused it on 10-21 outside pairing mode (on 10-21 three clicks in or near pairing mode also went to LE and failed; firmware change not checked).

  **Workaround, confirmed 01:52 (run on the operator's word, headset in pairing mode; `tmp/pair-check-20261130/pair-bredr.sh`, log `pair-bredr-015215.log` next to it):**
  1. `bluetoothctl remove`, which dropped the LE-only bond;
  2. `menu scan`, `transport bredr`, `scan on`, which found it at once over BR/EDR as `AddressType public`, `Class 0x240404`, Handsfree, Headset, Audio Sink;
  3. `pair`, `trust`, `connect`: Paired, Bonded, Trusted, Connected, ServicesResolved.

  **[state]** `wpctl status`: `Shure AONIC 50 [bluez5]` device and sink, the default sink. **[operator]** Settings: "Connected". A BR/EDR-only discovery makes bluetoothd know the device on BR/EDR only, so `Pair()` picks BR/EDR. There is no GUI equivalent.

  **Upstream:** BlueZ #2700 (2026-10-22, open, no reply when read 2026-10-28; not re-read tonight) reports a dual-mode headset paired over LE because BlueZ knows only its LE side, and asks whether BlueZ should prefer BR/EDR for classic audio peers. U32 is that situation on this hardware, with a capture. It is evidence for #2700 rather than a new report; whether to add it there is the operator's call.

  **Owners:** BlueZ (bearer choice for a dual-mode device that advertises Flags `0x00`; and after an LE bond with a derived BR/EDR key, connect the BR/EDR audio profiles or let the user choose) — `CO-27`; GNOME Settings / gnome-bluetooth (no error, no way to choose the transport, "Connected" with no audio) — `CO-42`; Shure's firmware (advertising Flags `0x00` under its public BR/EDR address).

  **Evidence:** raw, on this machine only (the capture carries the pairing exchange): `archive/incidents/20261130-shure-le-bond/` — the capture file as of 01:43, the full decode, the event extract 01:29:50 → 01:43, `SHA256SUMS`; saved by `tmp/pair-check-20261130/save-raw.sh`. The operator's two screenshots (01:42:46 Bluetooth device page, 01:43:11 Sound page) are in the session, not in the repository (they show the address).

  **Second occurrence, 2026-12-01 (local time), and why the workaround is not reliable** (captures
  `bt-20261201-001448`, `-044845`, `-045207`, decoded in `tmp/pair-check-20261201/`; the operator's three screenshots
  04:40–04:41 in the session):
  1. **00:23:29–00:23:37:** two `MGMT Unpair Device` and `Remove Device`, i.e. Forget Device in Settings, removed the
     BR/EDR bond made on 11-30. Who clicked is not on record.
  2. **04:37:58 and 04:38:06:** the headset in pairing mode now **was** heard over BR/EDR too (two Extended Inquiry
     Results with its name). The 11-30 night never saw that.
  3. **04:38:11:** the click in Settings still went over LE (`LE Create Connection`, SMP as on 11-30, Pair Device
     Success 04:38:13). bluetoothd ran SDP over BR/EDR, disconnected at 04:38:18, and connected no profile. Settings
     showed "Connected", Paired, **Type Headset** (the Class was known this time) and a Sound Settings button, but Sound
     listed only the laptop's speakers. `Device1`: Connected true, **ServicesResolved false**.

     So knowing the BR/EDR side does not help: the bearer follows whichever transport was heard last. [inferred from
     the capture; BlueZ's `select_conn_bearer()` compares last-seen times, from U13's source reading]
  4. **04:46:54 (operator's go):** the `bluetoothctl` workaround removed the LE bond. The 20 s BR/EDR scan did not find
     the headset, whose pairing mode had ended.
  5. **04:48:44, pairing mode again:** BR/EDR scan found it, but `pair` went over **LE** again (`LE Create Connection`
     04:49:28; SDP; local disconnect 04:49:54). GNOME Settings was open and scanning LE every 16 s.
  6. **04:52:06, Settings closed:** the same again (LE connect 04:52:50). The capture shows why: the "BR/EDR-only"
     discovery ran as **`Start Discovery` address type 0x07** (BR/EDR + LE), interleaved, three times. Another
     discovery client (not identified; gnome-shell's Bluetooth menu is a candidate) made bluetoothd merge the filters.
     bluetoothd heard an LE advertisement at 04:52:50.850 and paired over LE.
  7. **05:05:17:** a management-level pairing forced to BR/EDR (`btmgmt pair -c 3 -t 0`) after removing the LE bond:
     **no output, killed by its 45 s timeout (rc 124)**. Whether it sent Pair Device at all is not known (not read in
     the capture yet). **State at 05:06: the Shure is not paired with the laptop.** **05:09:57:** btmgmt fed through its shell did send it: `Pairing with … (BR/EDR) failed. status 0x0b (Rejected)`; a following `connect` gave `auth failed … 0x0b (Rejected)` three times and `br-connection-unknown`. Cause of the rejection not yet read (log `tmp/pair-check-20261201/pair-bredr-mgmt2-050957.log`; capture of that minute not decoded). Still unpaired.
  - **[operator]** The headset had not been in pairing mode at 05:09.
  - **05:11:50, in pairing mode:** `btmgmt` reported **"Paired with … (BR/EDR)"**. bluetoothd then showed `Paired: no`,
    and its `connect` got `auth failed … 0x0b (Rejected)` with `br-connection-unknown`.
  - **05:12:51:** bluetoothd's own `pair` was `AuthenticationRejected`.
  - **Reading [inferred, not checked in the capture]:** the kernel-level pairing left a key in the headset that
    bluetoothd did not keep, so later authentication is refused, as in U29.
  - **Checked in the captures 2026-12-03** (`bt-20261201-050517`, `bt-20261201-051030`; decoded with
    `tmp/pair-check-20261201/decode-file.sh`, text git-ignored):
    - **05:10:00 and 05:10:32–33:** `Pair Device` over BR/EDR. The headset answered `Simple Pairing Complete:
      Pairing Not Allowed (0x18)` each time: it was not in pairing mode, as the operator said.
    - **05:10:45:** when `bluetoothctl` closed its management socket, the adapter's **Bondable was switched off**
      (`MGMT Set Bondable: Disabled`, from the other management socket; that bluetoothd sent it is inferred).
    - **05:11:53, the "Paired" attempt:** with Bondable off, the laptop's IO Capability Reply asked for **"No Bonding –
      MITM not required"**. The headset asked for "General Bonding". Pairing succeeded, but the new link key came with
      **`Store hint: No`**, so bluetoothd was told not to keep it. `Pair Device` reported Success.
    - **So the key-mismatch reading is now supported by the capture on the laptop's side.** The laptop discarded the
      key, and the headset, which asked for bonding, most likely kept it [inferred]. That explains `Paired: no` and the
      later rejections.
    - **For the next attempt:** pair only while something keeps the adapter bondable (bluetoothd's own `pair` from a
      `bluetoothctl` session that stays open). Do not use `btmgmt` after the client has closed.
  - **CO-27 written 2026-12-03** (`contributions/CO-27-le-only-pairing-u13/patch-20261203/`, not sent): four BlueZ
    commits on master `736384fcd` for mechanism (a).
    - BR/EDR support is inferred from a Flags field that is present without "BR/EDR Not Supported", even when it is
      0x00, under a public address.
    - A once-only fallback to LE when that inferred BR/EDR does not answer the page, so a truly LE-only device that
      advertises 0x00 still connects.
    - Measured in QEMU on emulated controllers: `Pair()` on a device advertising 0x00 goes over BR/EDR (base: LE, fail
      3/3; patched: pass 3/3). The LE-only cases pass on base and with all four commits, and fail 3/3 with the first
      two alone.
    - Mechanism (b), the bearer heard last, is untouched. No real headset test yet.
  - **Next:** a fresh pairing mode, then one clean pair with nothing else scanning. Read captures
    `bt-20261201-05*` first.
  - **State at 05:13:** unpaired.

  **What this changes:**
  - **The 11-30 workaround** (BR/EDR-only discovery, then `pair`) worked by luck. It fails whenever any other client
    scans LE at the same time, because `bluetoothctl`'s transport filter is merged away.
  - **On BlueZ 5.72** neither GNOME Settings nor `bluetoothctl` can force BR/EDR. Untested routes: `btmgmt pair -t 0`
    run interactively, so that it does not hang; stopping all other discovery clients; BlueZ ≥ 5.80's
    `PreferredBearer`, which works only once the device is known on both bearers.
  - **Forget Device is a trap for this headset:** it destroys the only working bond.
  - **Fix status:** `CO-27` (BlueZ) has the analysis and a candidate approach, not a written patch. The approach:
    count a present Flags field without "BR/EDR Not Supported" as BR/EDR support, and prefer BR/EDR for an audio
    device; or fall back to BR/EDR when LE pairing gives no BR/EDR profile. BlueZ #2700 asks the same question
    upstream.

- **U33 — GNOME Settings' Sound panel opens the Output Device list with the wrong row highlighted: the current
  device is not marked, the first row is** *(operator's screenshot 2026-12-02 00:31; Settings 46.7-0ubuntu0.24.04.6,
  GTK 4.14.5+ds-0ubuntu0.10)*.
  - **What he saw:** with "Headset - Tronsmart T8" as the output device, the open list highlights "Speakers - Family
    17h/19h HD Audio Controller" (the first row). No row carries a check mark. The selection itself is right: the
    button shows the headset.
  - **The widget:** Settings 46.7 builds the list with GTK 4's deprecated `GtkComboBox`
    (`panels/sound/cc-device-combo-box.c:21-34`, cell renderers in `cc-device-combo-box.ui`). It marks the active
    device with `gtk_combo_box_set_active_iter()` (`:117`).
  - **The mechanism** (GTK 4.14.5 `gtk/deprecated/gtktreepopover.c`, read on GNOME's GitHub mirror):
    - the popup marks the active row only with the `GTK_STATE_FLAG_SELECTED` state, with no check mark;
    - the same state follows the pointer and keyboard focus: `enter_cb()` and `enter_focus_cb()` both call
      `gtk_tree_popover_set_active_item()`, which moves `SELECTED` to the entered row.
    - So whatever row gets focus or the pointer when the list opens takes the only marker, and the current device
      loses it.
  - **Not verified:** that focus lands on the first row at popup. That is in `gtkpopover.c`, not read. The pointer was
    on the button, above the list, which makes focus the likely cause. [inferred]
  - **Upstream:** Settings replaced the widget with `AdwComboRow` (`cc-device-combo-row.c`, renamed in `5502d3667`,
    first in 49.alpha). Its list marks the selected row separately from the hover and focus highlight. [GtkDropDown
    behaviour from GTK's documentation, not tested here]
  - **Status:** observed once; cause read in source; fixed upstream only by the widget change in GNOME 49, which is
    not a backport candidate for 24.04. **Severity low:** it misleads, but loses no setting. **Next:** reproduce
    with keyboard and mouse (open with Space, open with a click, pointer away from the list), then decide whether a
    GTK 4 report on the deprecated widget is worth filing.
  - **Seen again 2026-12-09 19:54** (screenshot, the U34 occurrence below): the output device was "Handsfree -
    联想thinkplus-GM2 pro", and the open list highlighted the first row, "Speakers - Family 17h/19h HD Audio
    Controller". Same widget, same symptom; nothing new about the cause.

- **U34 — after a reconnect, the earbuds and bluetoothd set up A2DP at the same moment; bluetoothd's own setup fails
  on the stream the earbuds configured, drops their media channel, and A2DP is gone until the next connection: only
  "Handsfree" is offered** *(reported 2026-12-09 about 19:53 with a screenshot of GNOME Settings' Sound panel; found
  in the journal a second time, 2026-12-08 12:25:23, unreported; Lenovo `联想thinkplus-GM2 pro` earbuds; kernel
  7.0.0-44; the running bluetoothd is CO-03's build, SHA-256 `59d2ea79…a2453` read from `/proc/<pid>/exe` at 19:58)*.
  - **What was seen:** the earbuds connected, and the Output Device list offered only "Handsfree - 联想thinkplus-GM2
    pro" and the laptop's speakers; no headphones (A2DP) entry.
  - **[pw-dump, 19:55]** The card offered no A2DP profile at all: `off`, `headset-head-unit`, `-cvsd`, `-msbc`; active
    `headset-head-unit-msbc`. So the panel showed the card's real state, as in `U12`'s second occurrence
    (`scripts/user-pw-dump.sh`, `scripts/pw-card-routes.py`). Chrome was playing to the earbuds.
  - **[bluetoothd debug log]** The earbuds connected at 19:51:56 with A2DP working (`a2dp-sink … connected` at
    19:51:57.31). Their side ended the link at 19:52:34 (reason 3), and they reconnected at 19:52:54.95:
    - 19:52:55.75: the earbuds open the AVDTP signalling channel. From 19:52:56.11 they run their own setup: Discover,
      then Get All Capabilities for each of the laptop's 14 endpoints.
    - 19:52:56.886: bluetoothd starts its own setup on the same channel: a Discover (`setup_ref`, `avdtp_ref`). No
      debug line names its caller. [not identified]
    - 19:52:58.109: the earbuds' Set Configuration on the laptop's `sbc_xq` endpoint (stream IDLE → CONFIGURED).
      19:52:58.186: their Open, accepted.
    - 19:52:58.228: their answer to the laptop's Discover arrives, together with their L2CAP request for the media
      channel (PSM 25). bluetoothd's own setup now runs `a2dp_config()` for another endpoint, finds the earbuds'
      stream in the AVDTP session, tries to close it to reconfigure, and fails: `a2dp_config() avdtp_close failed`
      (19:52:58.236).
    - 19:52:58.291: the earbuds' media channel is accepted for the failed setup: `transport_cb() bt_io_accept: setup …
      has no stream`. The channel is dropped, the setup freed, and GLib logs `Invalid file descriptor` with a
      backtrace.
    - 19:52:58.886: the policy plugin's A2DP connect is refused: `a2dp-sink profile connect failed … Device or
      resource busy`.
    - 19:52:59.887: one second later the AVDTP session is torn down (`connection_lost()`; the stream CONFIGURED →
      IDLE, the sink CONNECTING → DISCONNECTED). Hands-free and AVRCP stay connected. Nothing retries A2DP.
  - **[HCI capture]** The same sequence on the air: the earbuds' Discover at 19:52:56.114 and their Get All
    Capabilities from 19:52:56.425; the laptop's Discover sent at 19:52:56.886 and answered only at 19:52:58.228,
    after the earbuds' Set Configuration (58.109) and Open (58.186), in the same instant as their media-channel
    Connection Request (`archive/incidents/20261209-earbuds-a2dp-setup-collision/air-20261209-195254-195301.txt`).
  - **[source, BlueZ 5.72 as built here]**
    - `profiles/audio/a2dp.c:3043-3063`: in `a2dp_config()`, with the chosen local endpoint IDLE, any other stream of
      the session is taken as one to reconfigure, and `avdtp_close()` is called on it.
    - `profiles/audio/avdtp.c:3690-3691`: `avdtp_close()` refuses a stream below OPEN. The earbuds' stream was
      CONFIGURED, its Open accepted but its media channel not yet connected. So the laptop's setup fails, and with it
      the setup that the earbuds' media channel then arrives for.
    - `a2dp.c:2472-2475` is the guard that logs "has no stream". It is BT-7's patch `0bed9886c`: before it, this path
      crashed bluetoothd. `EX-041` counted four firings of this guard (2026-08-26, three on 2026-09-02) without
      tracing what made the stream NULL. **All four came with this collision** (the archive search below).
    - **A second, smaller defect:** in `transport_cb()`'s `drop` path (`a2dp.c:2491-2493`) `setup_unref()` comes
      first, and when that frees the setup, `setup_free()` (`:210-213`) shuts the same channel down. The following
      `g_io_channel_shutdown(io, …)` then acts on a closed descriptor, hence `Invalid file descriptor`. Harmless here
      (EBADF), but it is a close of a descriptor number that is no longer the channel's.
  - **Upstream (BlueZ master `7059c22db`, fetched 2026-12-09):**
    - The same `a2dp_config()` path is unchanged (`a2dp.c:3352-3368`), and so is the `drop` order (`:2769-2771`).
    - A neighbouring collision was fixed today: `8d20a6266` (Benoît Perrin, "audio: Fix service stuck connecting when
      stream is released", GitHub #2989: Open against Open, Sony earbuds, BlueZ 5.85). It completes the sink service
      with `-EAGAIN` when its stream goes back to IDLE, so the policy plugin can retry. It does not change
      `a2dp_config()`. Whether that retry would have restored A2DP here is not tested.
    - No patch for the close-below-OPEN step found yet. [patchwork and the list not searched]
    - A neighbour on the list, 2026-12-04, not applied as of 12-12: Jakob Stender Guldberg, "avdtp: Fix rejected Close
      dropping A2DP" (linux-bluetooth archive commit `6431766e0`). There the headset rejects a Close that was
      sent (OnePlus Buds Pro 4, a codec change). Here the Close is never sent. He mentions a further `a2dp.c` change
      of his that is not in the patch; not seen.
  - **Not U12:** no application opened the microphone, and there was no Abort from a `Release()`. The running build
    already has U12's fix (`a14d59725`, CO-03).
  - **Second occurrence, 2026-12-08 12:25:21-24, the same earbuds:** the same lines in the same order. A2DP was gone
    too. The next connection, 16:07 that day, had A2DP and played (`a2dp-sink … connected`, `SINK_STATE_PLAYING`).
  - **How often:** 2 of the 23 ACL connections of these earbuds in the journal (which starts 2026-11-30; the first is
    12-02).
  - **[the archived boots, 2026-12-09]** `scripts/journal-archive-grep.py 'has no stream|avdtp_close failed'` over
    every `boot-*.export.zst`: 15 lines in 5 boots.
    - **Each of `EX-041`'s four "has no stream" lines comes after an `avdtp_close failed` in the same second:**
      2026-08-26 09:46:24; 2026-09-02 15:38:58, 15:47:14-15 and 19:28:35. So BT-7's a2dp crash, which `0bed9886c`
      turned into a logged drop, was this collision. The collision itself was never fixed.
    - **Six more `avdtp_close failed` lines with no media channel after them:** 2026-08-18 18:46:05 and 22:15:00,
      08-19 15:25:44, 09-02 15:45:51, 09-14 16:42:17, 10-21 00:37:08 and 06:14:48. Which headsets, and whether
      A2DP was lost each time, are not read. [the lines only]
    - **In all:** 12 occurrences from 2026-08-18 to 12-09, counting the two in the live journal. Not every
    connection is a reconnect with both sides starting a setup, so this is not a rate of the race. [counted from
    `connected_callback()` lines]
  - **Recovery:** a new connection of the earbuds (back into the case and out again) restored A2DP once (12-08 16:07).
    Restoring without a reconnect, by `ConnectProfile` for the A2DP sink as for `U12` (`EX-096`), is not tried.
    That is a live action on the laptop.
  - **Raw evidence:** `archive/incidents/20261209-earbuds-a2dp-setup-collision/` (git-ignored, real addresses):
    - bluetoothd and kernel logs for both windows, and the 12-08 16:07 recovery;
    - the desktop user's journal;
    - both HCI captures, the btmon cuts and the pw-dump;
    - `SHA256SUMS`, written by `tmp/a2dp-collision-20261209/collect.sh`.
  - **Severity medium:** music and video lose stereo quality until the earbuds reconnect; nothing crashes, and calls
    work.
  - **Status:** observed twice, and 12 times in the logs since 2026-08-18; mechanism read in the log, on the air and in
    source; not reproduced; not fixed upstream.
  - **Next:**
    1. For the ten archived occurrences, read which headset each was and whether A2DP was lost.
    2. A reproducer in the emulator: a peer that sends Set Configuration and Open while the local Discover is
       outstanding. CO-03's test fixture already gives a sink a headset's timing.
    3. Test whether `8d20a6266` alone recovers it.
    4. A BlueZ patch: a local setup that adopts a stream the remote has configured, instead of closing it below
       OPEN; and the `drop` order.
    5. Then the report, with the patch.

- **U35 — a Bluetooth headset's battery level reaches the desktop, but no low-battery warning is ever raised: the
  Shure AONIC 50 announced "battery low" in the ear while the laptop showed nothing** *(reported 2026-12-11 about
  01:50; Ubuntu 24.04: UPower 1.90.3-1, gnome-settings-daemon 46.0, GNOME Settings 46.7, gnome-shell 46.0,
  WirePlumber 0.4.17, PipeWire 1.0.5; the owner's comparison: Android shows a connected headset's battery level)*.
  - **[user journal] The level arrives, by the standard hands-free indicator:** at 01:48:47.54 WirePlumber logged
    `RFCOMM << AT+BIEV=2,2` (HF indicator 2, battery level, from HFP 1.7), then "battery level: 2%" and "updating
    battery", through its BlueZ battery provider.
  - **[bluetoothd debug log] BlueZ takes it:** `provided_battery_property_changed_cb() … percentage = 2`, then
    `btd_battery_update()` (01:48:47.54), so `org.bluez.Battery1.Percentage` holds 2.
  - **[`upower -d`, 01:53] UPower has it:** device `headset_dev_…`, model "Shure AONIC 50", kind headset,
    `power supply: no`, `percentage: 2%`, **`warning-level: none`**, icon `battery-missing-symbolic`, no `state`
    line.
  - **Not a one-off reading:** the journal holds a whole discharge. On 2026-12-10 the level fell from 20 % (02:29)
    to 4 % (08:39), one step every 20 to 35 minutes; after a charge it fell from 9 % (21:02) to 2 % (01:48).
    UPower's warning level was never anything but none [`upower -d` read once; the steps from bluetoothd's log].
  - **[source, UPower 1.90.3 `a9fb6d5`] Why no warning is raised:**
    - `src/up-daemon.c:700-701`, `up_daemon_compute_warning_level()`: `if (state !=
      UP_DEVICE_STATE_DISCHARGING) return UP_DEVICE_LEVEL_NONE;`. The percentage is never looked at for a device
      in any other state.
    - `src/linux/up-device-bluez.c:215` and `:237-241`: the BlueZ backend sets `power-supply` FALSE, `is-present`
      and `percentage`, and **never a state**. So every Bluetooth peripheral stays in state unknown, and its warning
      level is none at any percentage. For Bluetooth devices the thresholds below that line (10 % for mice and
      keyboards; the configured low and critical percentages otherwise) are unreachable.
    - **Upstream master** (`c5bf6a4`, 2026-12-10) is the same: the state test is at `up-daemon.c:830`, and the
      BlueZ backend still sets no state. [an upstream issue not searched: the GitLab web pages refuse this machine]
  - **What the desktop shows:**
    - GNOME Settings 46.7 lists every UPower device that is not the laptop's own battery under Power → "Devices"
      (`panels/power/cc-power-panel.c:238-241`, `add_device()`). So the headset's 2 % is shown there, one panel deep,
      where nobody looks while listening. [from source; not looked at on screen]
    - A low-battery notification for a peripheral depends on UPower's warning level, which never changes here. So
      none can come. [gnome-settings-daemon's power plugin not read]
    - Whether gnome-shell 46 shows a headset's level anywhere (top bar, Bluetooth menu) is not read.
  - **So the lower layers work, and the gap is in UPower's policy and in what the desktop shows:**
    - **headset → hands-free indicator → WirePlumber → BlueZ → UPower:** the level is delivered, every step logged;
    - **UPower:** never turns a level into a warning for a Bluetooth device;
    - **the desktop:** shows the level only in Settings → Power, and has no warning to show.
  - **A fix is not simply "set the state to discharging":** on 2026-12-10 between 18:41 and 18:51 the same headset
    reported 2 % rising to 12 %, while charging and connected. A hands-free battery indicator carries no charging
    flag, so a backend that called it discharging would warn during a charge. Options to weigh: compute a
    peripheral's warning from the percentage when its state is unknown (as already done for mice and keyboards
    when discharging), or infer charging from a rising level.
  - **Facts for a fix (read 2026-12-11):**
    - **No layer here can carry "charging":**
      - The HFP battery indicator (`AT+BIEV=2,n`) is a level from 0 to 100 only.
      - Apple's `AT+IPHONEACCEV` has a dock-state key besides its 0-9 level, and PipeWire 1.0.5 ignores it
        (`spa/plugins/bluez5/backend-native.c`, `process_iphoneaccev_indicator()`, `case …_KEY_DOCK_STATE: break;`).
      - Of `AT+XEVENT=BATTERY,level,nlevels,…,…` PipeWire reads the first two fields only. [what the last two mean
        is not read]
      - BlueZ 5.72's `Battery1` and `BatteryProvider1` have `Percentage` and `Source` only.
      - BlueZ master added an optional, experimental `Charging` property, absent while the state is unknown
        (`e977e8042`, 2026-08-21, "battery: Add component battery objects"). Neither UPower master nor PipeWire 1.0.5
        uses it.
    - **No layer smooths the level:**
      - PipeWire passes each report on.
      - BlueZ drops only a value equal to the last one (`src/battery.c:234`).
      - UPower stores what it gets.
      - The warning thresholds have no hysteresis: a level moving between 10 and 11 would move the warning level
        between low and none each time, if the state test let it through.
    - **This headset's own reports are clean:**
      - 39 readings from 2026-12-09 to 12-11, every step exactly 1 %.
      - Two reversals of direction, both real: the charge starting at 18:41 (2 → 3, then +1 a minute) and ending by
        18:58 (12 → 11).
      - No value went back and forth.
      - The Lenovo earbuds reported once (80 %), and another device once (90 %): coarser steps, no history yet.
    - **Design points for the patch:**
      - Use a reported charging state where one exists.
      - Otherwise infer the direction from the level, with a hysteresis of a step or two, so that noise in a
        device's measurement cannot flap the state or the warning.
      - Let a sustained movement against the reported state override it, so that one rule serves devices that
        report charging, devices that do not, and devices that report it wrongly, without a list of models.
      - (The owner's design, 2026-12-11.)
  - **Raw evidence:** `archive/incidents/20261211-headset-battery-no-warning/` (git-ignored): `upower -d`, the
    battery lines of bluetoothd and of the user journal since 2026-12-09, the versions, `SHA256SUMS` (written by
    `tmp/headset-battery-20261211/collect.sh`).
  - **Severity low to medium:** nothing breaks, but the headset dies in the middle of use without the desktop having
    said anything, although it knew the level.
  - **Status:** observed; the path read in logs and UPower's source; not reproduced in a VM; not fixed upstream.
  - **Next:**
    1. Read gnome-settings-daemon 46's power plugin (which warning levels and kinds notify) and gnome-shell 46's
       Bluetooth and power indicators.
    2. Search UPower's issues for this.
    3. A UPower patch with a test in its test suite (a BlueZ device in state unknown at 2 %).
    4. Then the report, with the patch.

---

- **U36 — a headset disconnected by hand is connected again about two seconds later: the Sennheiser MOMENTUM 4,
  disconnected in GNOME Settings so that the Shure could be used** *(reported 2026-12-14 about 23:40; kernel
  7.0.0-44, BlueZ 5.72 as built here, GNOME Settings 46.7)*.
  - **What the owner did and saw.** He wanted the Shure. The quick settings showed the Sennheiser connected, so
    he opened Settings' Bluetooth panel, opened the Sennheiser and pressed Disconnect. It was connected again at
    once, against his will. His reading: the headset may reconnect by itself when it loses the link, but a
    disconnect he asked for must hold.
  - **[bluetoothd debug log] The host disconnected, as asked.** 23:38:50.785 AVRCP, then A2DP and the hands-free
    profile go `connected -> disconnecting`; 23:38:51.359 `dev_disconnected() … reason 3` and `plugins/policy.c:disconnect_cb() reason 3`
    (**corrected 2026-12-15:** this first said reason 3 is a disconnect by the local host. It is
    `MGMT_DEV_DISCONN_REMOTE`; the local host is 2. The headset ended the link, see the capture below.) BlueZ's reconnect policy acts only on a link
    loss or a suspend (the check at the top of `disconnect_cb()`, upstream tree), so it did nothing here.
  - **[kernel log] The headset asked to connect again, and the laptop accepted.** 23:38:52.717, 1.36 s after the
    link went down: an event for the headset's address, then HCI command `0x0409`, Accept Connection Request.
    The laptop sent no Create Connection in between.
  - **[bluetoothd debug log] Everything came back.** 23:38:53.461 `connected_callback()`; 23:38:55.148
    `ext_confirm() incoming connect`, `authorized to connect to Hands-Free Voice gateway`; A2DP by 23:38:56.4; the
    kernel registered the headset's AVRCP input device at 23:38:55.925.
  - **The second attempt, eight minutes later, held.** The owner switched the same headset's Connection off
    again at 23:47:03 (his four screenshots, 23:46:20 to 23:47:35, kept with the raw logs). The laptop did
    the same as before: profiles closed from 23:47:03.461, link down at 23:47:04.118 with reason 3. This
    time the headset did not ask again: no connection event follows in the next minute, while the panel's
    scan keeps finding it (23:47:17, :33, :49, 23:48:05). So the difference between the two attempts is in
    what the headset did, not in what the laptop did. Why it came back once and not twice is not known; one
    difference seen in the log: the audio stream was playing at the first disconnect (`STREAMING -> CLOSING`)
    and idle at the second (`OPEN -> CLOSING`). One case each, so this is a lead, not a cause.
  - **The third attempt, with music playing on purpose, came back again.** The owner reconnected the headset
    (23:49:08), played music, returned to the panel and disconnected at 23:58:10. Log: `STREAMING ->
    CLOSING` at 23:58:10.685, link down at 23:58:10.938 with reason 3, `connected_callback()` at
    23:58:12.698 (1.76 s later), then "incoming connect" for the hands-free profile, AVDTP and AVCTP, A2DP
    connected at 23:58:13.834. Three attempts now: playing, back; idle, stays away; playing, back. The
    lead holds in all three: the MOMENTUM 4 comes back when the link is cut while it is playing.
  - **Also in the window:** the Bluetooth panel had started discovery at 23:38:45 (the panel does so while it is
    open). Whether that plays a part is not known; a bonded device can page the laptop without it.
  - **[HCI capture, read 2026-12-15] The laptop never cut the link; the headset did, all three times.**
    `scripts/capture-window.sh` on the desktop captures of the three windows:
    - The laptop sends L2CAP Disconnection Requests for the headset's channels (first at 23:38:50.785) and
      no `HCI Disconnect` command at all.
    - `Disconnect Complete … Reason: Remote User Terminated Connection (0x13)` at 23:38:51.359, 23:47:04.118
      and 23:58:10.938: the headset ends the link itself (in the first case 0.25 s after its last channel
      was closed).
    - With music playing: `Connect Request` from the headset 1.36 s later (23:38:52.717) and 1.46 s later
      (23:58:12.394), each answered at once with `Accept Connection Request`, `Connect Complete … Success`.
    - With the stream idle (23:47): no Connect Request in the 16 s read after the link went down.
  - **[source, read 2026-12-15] BlueZ already refuses a device it is disconnecting, but only until the link
    is down.** Upstream tree at `ab9274479`; the two pieces are in 5.72 as well (`git grep` on the tag).
    - `Device1.Disconnect` → `dev_disconnect()` → `device_request_disconnect()` (`src/device.c`): it closes
      every service, then starts a 2 s timer (`DISCONNECT_TIMER`), and only when that fires does
      `disconnect_all()` cut the link. That is why the capture shows no HCI Disconnect: the headset was
      faster than the timer.
    - While that timer runs, `adapter_authorize()` (`src/adapter.c`) refuses every incoming service:
      "Authorization request while disconnecting" (`ac1e243a7`, 2015, "core: Fix accepting connections
      while disconnecting").
    - But `device_remove_connection()` removes the timer when the link goes down. So once the headset has
      dropped the link itself, nothing is left that says "the user disconnected this device", and its new
      connection is authorized like any other: for a trusted device, without asking
      (`process_auth_queue()`). In the log the hands-free connection is authorized 0.24 ms after it is
      announced (23:38:55.148567 to .148807), which is that path.
    - **A stated design choice stands next to it.** `728d50c20` (2017, "device: Don't disable auto-connect
      for trusted devices"): "Trusted shall indicate if the device is allowed connect in any circumstance,
      even if the user has called device.Disconnect." Its code concerns LE devices found by passive
      scanning, and the documentation says so ("For non-trusted devices connected over LE bearer calling
      this method will disable incoming connections until Connect method is called again"). For a
      BR/EDR headset the documentation promises only that the profiles and the link are closed.
    - The kernel accepts the headset's request because the device is not blocked and the adapter is
      connectable (its handler is read below).
  - **The owner's remarks, 2026-12-15, and what was checked.**
    - *"The music was not playing in both cases": no window was playing anything he could see.* The log's
      "playing" is the A2DP stream's state (`STREAMING`, `SINK_STATE_PLAYING`), not audible sound. A read of
      the desktop's streams at 00:22 (`scripts/user-audio-streams.sh`) shows one: Google Chrome's "Playback",
      `state=running`, linked to the headset's output. A browser tab can hold such a stream open while it
      plays nothing. So the three attempts differ by "a stream was started" (attempts 1 and 3) against "the
      stream was open and idle" (attempt 2); whether anything was audible is not known, and the capture was
      not read for the stream's content. His other thought, that the headset's own spoken "connection lost"
      plays a part, cannot be seen from the laptop.
    - *"A user who pressed Disconnect is not waiting for a reconnect in the next seconds", so a short refusal
      window would be safe.* The 2015 commit has the same intent in its own words ("If the device is being
      disconnected locally any profile connection shall be rejected since the ACL link will be dropped"); its
      window just ends when the link does. Measured from the button, the headset's link request came 1.9 s
      later and its first service 4.4 s later (attempt 1), so a window that helps has to last longer than
      BlueZ's 2 s and has to outlive the link's end.
    - *Who decided, and for which device?* Both commits are Luiz Augusto von Dentz's, BlueZ's maintainer then
      and now. The history of the switch: `83400b100` (Johan Hedberg, 2013) let Connect and Disconnect control
      automatic connection, `d9ccc2223` (2014) fixed it, and `728d50c20` (2017) exempted trusted devices. None
      of the three messages names a device or a report. The 2017 change is two lines of code and three of
      documentation, and it touches only devices that reconnect through passive scanning, which is LE.
  - **[list, read 2026-12-15] The same complaint was raised in 2020, and the maintainer answered it.**
    "Auto-connect after disconnection from user on trusted devices", linux-bluetooth, three mails
    (fetched as the thread's mbox once the owner had changed network):
    - Yun-hao Chung (Google), 2020-04-21: BlueZ does not disable auto-connect for trusted devices on
      `device.Disconnect`, so "users can't disconnect from peripherals unless they untrust the device";
      he names the 2017 change and asks why it was needed and how a trusted device should be disconnected.
    - Luiz Augusto von Dentz, the same day: as he recalls it, the daemon could not really tell when
      auto-connect had been disabled and did not keep that across a restart; rather than persist one more
      setting "it was simpler to just use the trust, or block, properties", which are persisted. And:
      "maybe we can make disconnect auto block the device and then connect to unblock automatically but I
      think that having the application set the block property is probably clearer".
    - Chung thanked him on 04-22. No patch followed in the thread.
    So the 2017 change is a simplification of state-keeping, not a workaround for a device, and the
    maintainer's stated way to keep a device away is for the application to set `Blocked`. The thread is
    about auto-connect, as the commit is; nobody in it mentions a classic device paging back.
  - **[gnome-bluetooth 46.0, read 2026-12-15; installed: 46.0-1ubuntu1] GNOME trusts what it pairs and only
    calls Disconnect.** `lib/bluetooth-settings-widget.c` sets `Trusted` at pairing and for any paired
    device found untrusted (`bluetooth_client_set_trusted(…, TRUE)`, four call sites); the Connection
    switch goes through `bluetooth_client_connect_service()`, which calls `Device1.Connect` or
    `Device1.Disconnect` (`lib/bluetooth-client.c`). `Blocked` is not used in either file.
  - **[kernel, read 2026-12-15] The kernel has exactly one per-device refusal.**
    `hci_conn_request_evt()` (`net/bluetooth/hci_event.c`) rejects a request from a device on the reject
    list, which is what `Blocked` fills, and otherwise accepts when the adapter is connectable or the
    device is on the accept list.
  - **What follows for a fix.** By the maintainer's 2020 answer the request would go to the desktop: set
    `Blocked` when the user switches a device off. But `Blocked` is more than the user asked for: it is
    persistent, so the headset would also stay away when it is next switched on, until someone unblocks
    it. What the owner expects is narrower: the device stays away now, for this disconnect. Nothing
    offers that today: the 2015 refusal ends with the link, and `Blocked` never ends by itself. That gap
    is the thing to put to the maintainers.
  - **Where a fix could belong (not decided).**
    - *BlueZ:* remember a user's Disconnect past the link's end, and refuse that device's services until
      the user connects it again or for a time. This runs against the 2017 statement above, so it is a
      question for the maintainers before it is a patch. A refusal of services alone would also leave the
      link the kernel has already accepted.
    - *The desktop:* GNOME marks the headsets it pairs as trusted, which is what makes "in any
      circumstance" apply (read in its source, above).
    - *The headset:* reconnecting after a link it ended itself, when it was playing, is its own choice.
  - **The owner's reasoning on the fix, 2026-12-15 (a proposal to test, not a decision).**
    - A device may take a disconnect for an accident and try to come back, so a user's own Disconnect should
      be followed by a short time in which that device's reconnection is refused: his estimate 2 to 3 s.
    - Putting that in each application (Settings, and every other program that controls connections) repeats
      the same code; it belongs in one central place.
    - *Checked against what is known:* the central place exists, BlueZ's refusal of 2015; it only has to
      outlast the link. A hold of seconds needs nothing persisted, which was the maintainer's stated reason
      for the 2017 change. The length is not settled by 2 to 3 s: measured from the button, the headset's
      link request came after 1.9 s and 1.75 s, but its services, which is where BlueZ refuses, after 2.25 s
      (attempt 3) and 4.4 s (attempt 1); and whether the headset tries again after a refusal is not known.
      A `Device1.Connect` by the user inside the hold should end it.
  - **Six outside research answers, 2026-12-15** (`reviews/2026-12-15T0300Z-u36-research-findings-and-checks.md`,
    thirteen of their findings checked here). What changed:
    - **The headset appears to act against the Hands-Free Profile.** HFP 1.10 §4.2.2: after an explicit
      release of the service connection "both devices (AG and HF) shall wait for an explicit user action"
      before re-establishing it; reconnection is allowed after a link supervision timeout. The laptop's side
      released it on the user's request, and the headset opened it again without one. Its own manual gives
      "No connection" and standby for a disconnect from the device's Bluetooth menu, and automatic
      reconnection only at switch-on and after leaving range.
    - **All profiles after the reconnection were opened by the headset** (`incoming connect` for hands-free,
      AVDTP twice, AVCTP, in attempt 1's log).
    - **Corrections to the above.** The revision called upstream, `ab9274479`, is a local test branch's
      commit; the source read was upstream as of `ae69dcddd`, and master (`7ee714ce5`) was read for this
      block. The 2017 change cannot affect a BR/EDR device at all (`device_set_auto_connect()` returns unless
      the device has LE). gnome-bluetooth sets `Trusted` on a paired device when a service authorization
      arrives, so untrusting is no workaround. `disconnect_all()` clears the timer before it asks for the
      link to be cut: a second gap in the 2015 refusal.
    - **Current master differs where it matters for a fix.** `f3f03d728` (2026-07-16): on any ACL from a
      bonded BR/EDR device `plugins/policy.c` starts a 2 s timer and then connects the profiles itself, so
      refusing incoming services alone cannot work there. The bearer interface has its own Disconnect and
      timer outside the 2015 refusal, and its documentation promises a hold for non-trusted devices that the
      code does not make for BR/EDR.
    - **The same complaint elsewhere:** Launchpad #1877785 (2020, a Logitech audio adapter, the same
      switch); no trace in it.
    - **The owner's proposal** keeps its two principles (remember the disconnect past the link's end; one
      central place). Its 2 to 3 s is not supported: nobody has seen what the headset does when refused.
    - **Open between the reviewers:** refuse at the kernel's reject list or end the accepted link in
      bluetoothd; a timed hold, a quiet period, or an explicit option on Disconnect; and whether a
      different teardown (a host-side HCI Disconnect, or AVDTP Suspend before Close) removes the need.
    - **Experiments proposed, none run, all waiting for the owner's word:** which voice prompt the headset
      speaks; the same from `bluetoothctl` with the system bus recorded; started against suspended stream,
      ten times each; a host-side HCI Disconnect; refusing the page and recording the retries; the Shure.
  - **Reproduced in the emulator, 2026-12-15** (`results/u36-emulator-2026-12-15/`). Two QEMU guests with
    emulated controllers; host0 runs unmodified BlueZ 5.72-0ubuntu5.8, host1 a fixture that ends the link
    itself when its channels are closed and connects back 1.4 s later. After `Device1.Disconnect` the device
    was connected again in **10 of 10** runs (link down with reason 3, `Connect Request` 1.41 s later,
    accepted, A2DP up 10 ms after it, no agent asked, the 2015 refusal never logged); in the control, where
    the fixture stays away, 0 of 3. So the daemon's side does not depend on this headset or this laptop.
    Limits: no hands-free profile in the harness, no stream playing, only the default delay; the fixture
    reconnects through its own daemon.
  - **Experiments B to E on the laptop, 2026-12-15 03:41 to 03:54, on the owner's word**
    (`results/u36-laptop-probe-2026-12-15/`: the probe, one line per run, the reading of the capture).
    - *B, no GNOME:* `Device1.Disconnect` from `busctl` gives the same result as the Settings switch.
    - *C, the stream decides:* with a silent stream started the headset came back **5 of 5** (1.3 to 2.4 s
      after the call); with the stream idle **0 of 5**. Nothing was audible; it is the started transport.
    - *D, a host-side link disconnect does not stop it:* when the laptop sent `HCI Disconnect` itself (reason
      "remote user terminated"), the headset still came back, **3 of 3**. (Corrected after review: this
      first said "a different teardown is not the fix"; only this one variant was tested.)
    - *E, refused:* with a temporary block the kernel rejected the page. The headset paged **three times,
      2.5 s apart, the last 6.2 to 7.6 s after the link went down, and then stopped** (three runs; silent
      for up to 113 s after). A refusal of 10 s after the link's end would have covered every page seen;
      2 to 3 s would have ended before the second. Both are readings of the schedule, not tested by
      lifting the refusal then.
    - *Suspend, then disconnect: one case, found in the logs after review.* In the first idle run the
      stream had been started and was suspended 1.77 s before the disconnect; the headset stayed away.
      In the other four idle runs it had never been started. If this holds, a small change in the audio
      disconnect path might spare this headset the hold; to be tested.
    - Not done: which voice prompt it speaks (A), the Shure (F).
  - **The emulator's second step, 2026-12-15** (`results/u36-emulator-2026-12-15/`): against upstream master
    `7ee714ce5` the page-back is accepted as on 5.72 (profiles back 10 of 10; `Device1.Connected` back 9 of
    10, the tenth is BT-31). And when the peer brings
    back only the link, master's bluetoothd connects the profiles itself, 5 of 5 ("Starting 2 second grace
    period", then its own A2DP and AVRCP connections), where 5.72 leaves the link idle, 5 of 5.
  - **The cross-review after the experiments, 2026-12-15** (`reviews/2026-12-15T0600Z-u36-cross-review-findings-and-checks.md`): all
    six say the matter is ready for a question on the list, not for a patch, and with no mechanism or number
    chosen in it. Seven statements of ours said more than the runs showed and are corrected. Checked in
    source: a block set from inside the daemon is not echoed back to it; the daemon cannot count rejected
    pages, so a quiet period restarted by each of them cannot be built on the reject list, a fixed time
    can. Open and to be measured: suspend then disconnect; a 10 s refusal actually lifted; accept the
    returning link and drop it; the Shure. A second version of the probe has these modes and is not run.
  - **Second batch on the laptop, 2026-12-15 23:28 to 23:48, on the owner's word**
    (`results/u36-laptop-probe-2026-12-15/`, second half).
    - *Suspend, then disconnect:* the headset came back when the disconnect followed the suspend by 0.04,
      0.11 and 0.55 s, and stayed away at 0.63, 1.07, 1.07, 2.11 and 2.14 s (and 1.77 s the night before).
      With the stream never suspended, 4 of 4 back. So it returns when the disconnect comes within about
      0.6 s of a streaming transport; a suspend alone is not a remedy, it needs a wait that is this
      firmware's. (Worded more exactly 2026-12-16: the interval runs from the suspend to the first profile
      going `disconnecting` in the daemon's log; the link itself ends some tenths of a second later, and
      that moment was not what was measured. This line first said "when the link ends within".)
    - *A refusal of exactly 10 s, then lifted:* the headset stayed away for the two minutes watched after
      it, **3 of 3**. It paged three times in each run again, this time 1.3 s apart (2.5 s the night
      before): six runs, always three pages, so a count and not a time.
    - *Accept the returning link and end it at once:* the headset came back once or twice and then stayed
      away, **3 of 3**; no loop. So both ways of refusing stop this headset.
    - One run was spoiled by dictation (the microphone switches the card to the call profile, the A2DP
      stream never starts); the headset did not return in it either.
  - **The owner on the route, 2026-12-15:** not a question to the list, as all six reviewers advised, but
    finished work: "We should propose a readily available, readily applicable solution, or maybe a few of
    them, and only then we come to the maintainers"; the research, the experiments and the testing are our
    homework, and the maintainer receives "the completed work, and not a task". Next therefore: build the
    candidate fixes against upstream in the emulator, with their tests, and measure them.
  - **The reviewers on that route, 2026-12-15 night** (`reviews/2026-12-15T2300Z-u36-route-reviews-findings-and-checks.md`): all six
    withdraw "ask first". Kept from their qualifications: one solution, the alternatives as results in
    the cover letter; "complete", not "final" (a deliberate reconnect from the headset and an automatic
    one are the same page, so that part is a policy choice); a short mail with the evidence behind it; RFC
    for a finished patch that changes what a call means; further work only where its result could change
    what is sent. The experiments they still called open were run the same evening (above). Both ways of
    refusing stop this headset, so the two candidates (A: a fixed-time entry on the kernel's reject list;
    B: let the link return and end it) are compared on nine criteria fixed beforehand in that page.
    Prototype A is being built against upstream master in the emulator.
  - **Prototype A in the emulator, 2026-12-16** (`results/u36-emulator-2026-12-15/`, step 4; the patch in
    `prototype-a/`): one commit on upstream master, about 100 lines in `src/device.c` and `src/bearer.c`. On
    an explicit Disconnect bluetoothd puts the device's BR/EDR address on the kernel's reject list, without
    the `Blocked` property, for 10 s counted from the link's end. Eight tests, five runs each, all as
    expected: three pages 1.3 s or 2.5 s apart all rejected and the device never shown connected; a page
    after the hold accepted; `Connect` during the hold works at once; a real `Blocked` set during the hold
    survives it; the host's own 2 s path; a daemon restart; and the control on unmodified master connects
    again. Upstream's own bearer and A2DP tests give the same verdicts with and without it. Open: a hard
    kill of the daemon during a hold; outgoing connections by the daemon itself to a held address; other
    management clients seeing the events. A prototype for measuring, not yet a patch for sending.
  - **Prototype B, three more checks on A, and the comparison, 2026-12-16** (the same folder, step 5).
    *A correction first:* the block above says the eight tests were "all as expected", among them "a daemon
    restart". In that test the page after the restart was accepted, but the connection was lost again 2 to
    4 s later in 5 of 5 runs (the test's own media endpoint is gone after a restart: a reading, not checked),
    and the kernel's entry was cleared by the new daemon's start-up, not by the old daemon's exit, whose
    unblock never reached the kernel. Both were in the run's data; the record left them out.
    *A, further:* after a hard kill the new daemon clears the entry at start (3 of 3); other management
    clients see the hold as a block and an unblock (3 of 3). **Corrected 2026-12-16:** this block first said
    "the kernel's list refuses only incoming pages, so the daemon's own connections are not hindered (3 of
    3)". The three runs show only that an outgoing *link* comes up to a held address; the `Connect` itself
    failed in all three, and by the kernel's source (`l2cap_connect_cfm()`) no channel is set up on a link to
    a listed address. So during a hold every outgoing connection that does not release it first (the three
    D-Bus connect calls do) fails: a cost of A, to be measured directly.
    *B* (let the link return and end it; a flag, a refusal of services, the policy timer gated): no profile
    connected and no run ended connected in 45 runs, but the peer came back about six times in 10 s, each
    time as a real link, `Connected` showed true for milliseconds on some of them, and 2 of 230 accepted
    links were not ended because the management event was missing (BT-31); in one of those the link stayed
    up 9.8 s, past the end of the hold.
    *On the nine criteria fixed beforehand,* A is the one to take forward (our reading): the desktop never
    shows the device connected and nothing depends on an event that can be missing. Its cost is an entry in
    the kernel that the `Blocked` property does not show, seen by other management clients as a block, and
    left in place while no daemon runs: the part to put plainly to the maintainer. Open before upstream
    form: an adapter power cycle during a hold; a device connected only over LE; the removal path; the test
    in upstream's own tools; one run with the real headset, on the owner's word; a second headset.
  - **What a hold does to outgoing connections, and A's open cases, 2026-12-16** (the same folder, step 6).
    Measured with a plain client socket opened 3 s after Disconnect. The link always comes up. On unmodified
    master the socket connects in milliseconds. With A and the policy plugin off it fails after 4.2 s, with no
    channel request ever sent, exactly as for a device blocked today: the kernel reading of the correction
    above, now observed. With A on master as it is, the socket connects 2.2 to 2.7 s late, when master's
    policy timer starts its own profile connection (and the run ends with the device connected: on master any
    link to a bonded device leads to that, hold or no hold). The three D-Bus connect calls release the hold
    and work at once (`ConnectProfile` now run too). Releasing the hold when a locally started link is seen
    does not save the first attempt. *Open cases:* the kernel's entry survives an adapter power cycle and is
    lifted at the timeout without error; a removal lifts it at once; a device connected only over LE gets the
    hold without error. *Limits:* a peer still paging when the hold ends gets in (the virtual peer did, 0.25 s
    after the end, in 2 of 3 power-cycle runs); in the LE-only case host0 itself started a BR/EDR connection
    0.3 s after Disconnect, and no control on unmodified master was run, so its origin is open.
  - **The LE-only case explained, and the reproducer in upstream's test form, 2026-12-16** (the same folder,
    step 7). The outgoing BR/EDR connection of the block above is made on unmodified master too, a moment
    after the test's pairing and whatever Disconnect does (most likely the daemon's reverse service
    discovery; a reading): not the prototype's doing. It also means that case was LE-only for a few hundred
    milliseconds only. On a link the host itself makes during a hold, the waiting channel goes out as soon
    as the peer asks for one, and prototype A refuses nothing there. *The test:* one file for upstream's
    `test/functional/`, neutral about the fix: after Disconnect the peer ends the link and connects again;
    10 s later the device must not be connected. It fails 5 of 5 on unmodified master and passes 5 of 5 with
    either prototype; a `Connect` by the user 3 s after the call passes on all three. Limits: its check sits
    close to the prototypes' own release time; the peer returns once; a first draft.
  - **The test hardened, 2026-12-16** (the same folder, step 8): three tries by the peer and the check at 8 s;
    a peer that comes back 15 s after the Disconnect must still be let in; a `Connect` by the user. Ten runs
    per build: the first test fails 10 of 10 on unmodified master and passes 10 of 10 with either prototype;
    the other two pass everywhere but once, and that once is BT-31 (its own log line is there), not a
    prototype. So an assertion on `Connected` after a peer's connection is unreliable on master by itself.
  - **Not known yet.** Whether the Shure and the other headsets do the same; how often and how long the
    MOMENTUM 4 would retry if refused; what other systems do with the same headset; whether anything was
    audible in the started stream; the 2017 patch's own list posting (the thread links a copy on another
    archive, not fetched).
  - **Why it is a defect and not only the headset's habit:** the desktop offered "Disconnect", carried it out,
    and then accepted the same device back two seconds later without asking. The user cannot switch headsets
    this way. Not U9, where nothing reconnects after a power cycle.
  - **Raw, on this machine only:** `archive/incidents/20261214-headset-reconnects-after-disconnect/` (bluetoothd's
    journal 23:21 to 23:41; the whole journal 23:36 to 23:41).
  - **Next:** a reproducer in the emulator (a peer that drops the link after its channels close and pages
    back); then a question to the BlueZ maintainers, with this evidence and the 2020 thread, before any
    patch: a hold that lasts for the disconnect the user asked for, between the 2015 refusal and `Blocked`.

## X1 — Off-topic: an audio CD in Totem stops every 16 s (not Bluetooth)

**Tag: off-topic** — outside this project's Bluetooth scope; registered because the operator met it
on the laptop and it looks like a defect of Ubuntu 24.04's standard CD playback chain. Off-topic
issues take the prefix `X`; they get the same evidence rules but no contribution work unless the
operator asks.

| | |
|---|---|
| Seen | 2026-11-02 19:36–19:37 (and earlier the same evening), the operator: "regular" interruptions, "impossible to listen" |
| Setup | ASUS SDRW-08D2S-U external USB DVD writer (0e8d:1887, `usb-storage`); Totem 43.0-2ubuntu4 opened from Nautilus; the CD browsed through `gvfsd-cdda` (gvfs-backends 1.54.4-0ubuntu1~24.04.4); GStreamer 1.24.2; PipeWire 1.0.5; output a Bluetooth speaker (A2DP, SBC) |
| Measured | four `UNDERFLOW`s on Totem's own playback stream, 16.32 / 15.62 / 16.34 s apart, at 14.8 / 31.1 / 46.7 / 63.0 s of audio; the stream's buffer target 0.11–0.16 s; no error on the Bluetooth output; the drive never runtime-suspended; no kernel read error during playback |
| Ruled out | Bluetooth discovery (off in this run), the drive's USB autosuspend, kernel I/O errors |
| Inferred | the disc is read in bursts and the drive idles between them; the next read arrives later than the tiny stream buffer can absorb; no layer (gvfsd-cdda, GIO, Totem/GStreamer, the stream) reads ahead enough. Which one should is not established |
| Root cause (run 2, 19:52–19:55, traced) | **found, measured and from source:** `gvfsd-cdda` (gvfs 1.54.4, `gvfsbackendcdda.c:707`) answers each read with a synchronous `cdio_paranoia_read()`; when libcdio-paranoia's block of `CACHEMODEL_SECTORS` = 1,200 sectors (= 16.0 s of audio; `p_block.h:34`, `paranoia.c:2626`) is used up, that one read blocks while the next 16 s are read (48 reads × 25 sectors, 3.0–3.3 s with spin-up after a 13 s idle). Totem pulls through `giosrc` with no read-ahead, so its request blocks ~3 s and the 0.1 s stream buffer underflows: 11 of 11 underflows at the burst starts |
| State | **submitted 2026-11-07** (row below). *As of 11-02:* root cause found (gvfs CD backend + paranoia block size + no player-side buffering); not reported anywhere; upstream not yet searched |
| Next | the same track through GStreamer's own CD source, bypassing gvfsd-cdda; a passive USB capture of the drive's reads during Totem playback; the same to the laptop's speakers. Workaround meanwhile: rip the CD to files and play those |
| Evidence | [`evidence/off-topic/X1-cd-playback-underflow-every-16s.md`](../evidence/off-topic/X1-cd-playback-underflow-every-16s.md) (extraction command and exact output); recorder `tmp/cd-gaps/` (local) |
| **Submitted 2026-11-07** | gvfs issue [#893](https://gitlab.gnome.org/GNOME/gvfs/-/work_items/893), MR [!368](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/368) (150-sector cache model). The invalid-track defect found on the way went as [#894](https://gitlab.gnome.org/GNOME/gvfs/-/work_items/894) / [!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369). Record: `contributions/X1-gvfs-cdda-readahead/REVIEW-ACTIONS.md`; current state: `docs/STATUS.md` |

## X2 — Off-topic: gvfs cdda leaks a GError on four failure paths

Found during the X1 reviews (R7, G19; `do_unmount` added 2026-11-07). Source only, gvfs master
`2d30ce9b`: `g_vfs_job_failed_from_error()` takes a `const GError *` and stores a copy
(`daemon/gvfsjob.c:272-281`), so a caller that does not free its own error leaks it.
`daemon/gvfsbackendcdda.c` allocates with `g_error_new()` and never frees at
`do_unmount` `:426-432` (busy, files open) and `do_query_info` `:917-919` ("No such file"),
`:924-926` ("File doesn't exist"), `:931-933` (not an audio track). The other sites in the file
free theirs (`:306-308`, `:320-322`, `:338-341`, `:351-354`, `:401-403`). !369 fixes the
`do_open_for_read` site only. A few bytes per failed request; no user-visible effect.
**State:** registered, not reported. **Fix:** `g_vfs_job_failed()` directly (no GError), as
!369 does, or `g_error_free()` after each call; one small MR, after !368/!369 are answered.

## X3 — Off-topic: gvfs cdda lists and describes tracks as if numbered from 1

Found during the X1 reviews (H4, H26). Source, gvfs master `2d30ce9b`, `daemon/gvfsbackendcdda.c`:
`do_enumerate` lists `Track n.wav` for `n = 1 … drive->tracks` (`:958`), a count, not the disc's
track numbers; `do_query_info` refuses `track_num > drive->tracks` (`:922`); metadata is looked
up as list element `track_num - 1` (`:854`), while `fetch_metadata` fills that list from the
disc's first track (`:189-192`). On a disc whose tracks are numbered 2–4, the listing would show
Track 1–3 (not 2–4), query_info would refuse Track 4, and Track 3's title and duration would
come from track 4. Direct open of Track 4 works on master and after !369 (bounded by the real
first/last numbers; MR 2's simulated-drive table). **Not seen on hardware:** no such disc here;
inferred from source. **State:** registered, not reported. **Fix:** use
`cdio_get_first_track_num()`/`cdio_get_last_track_num()` in enumerate and query_info and
index metadata from the first track; a separate issue and MR.

## X4 — Off-topic: gvfs cdda ignores a failed seek and returns another sector's audio

Found during the X1 reviews (R7, F33). Source, gvfs master `2d30ce9b`,
`daemon/gvfsbackendcdda.c:714`: `do_read` calls `cdio_paranoia_seek()` and discards its result,
then sets `sector_cursor` and reads. R7's fault injection (a failing seek at sector 1801)
returned job success with bytes of another sector (REVIEW-ACTIONS F33: "job error 0, matches
sector 1801: 0"); reviewer-run, not repeated here. **State:** registered, not reported; not seen
in normal use. **Fix:** treat a failed seek as a read error; check first what
`cdio_paranoia_seek()` returns on failure in libcdio-paranoia (R7 notes that a successful seek
returns the previous cursor), then a test like MR 2's simulated drive.

## X5 — Off-topic: gvfs cdda gives 0 s durations to tracks numbered above the disc's track count

Found 2026-12-02 while testing the !369 revision of that day with the backend's real `fetch_metadata()` on a
simulated drive (`contributions/X1-gvfs-cdda-readahead/revision-369-20261202/`, README "Finding while testing",
`results/tables.md`, `results/*/libcdio-sec-count.txt`).
- **Seen:** on a disc numbered 5 to 7 (tracks of 10, 20 and 30 s), `xattr::org.gnome.audio.duration` is 0 for
  tracks 5 and 6, and right for 7, on master and on every revision. On the 1.54.4 code (Ubuntu 24.04) the last track
  is also 0.
- **Cause:** `fetch_metadata()` takes durations from libcdio's `cdio_get_track_sec_count()`, which accepts only
  numbers from 1 to the track count. Checked in libcdio 2.1.0 and 2.2.0.
- **Not caused by !369:** the same result in all four sources.
- **Effect:** the duration attribute only; file sizes and reading are right.
- **Not seen on hardware:** no disc numbered above 1 here. IEC 60908:1999, clause 17.5.1, allows such discs
  (continued numbering across a multi-disc program).
- **State:** registered, not reported.
- **Fix:** in `fetch_metadata()`, compute the duration from `cdio_get_track_lba()` of the track and of the next
  one. It would be a separate issue and merge request, after !369. Whether libcdio's function should accept real
  track numbers is a separate question for libcdio.

## X6 — Off-topic: gvfs cdda offers no access to hidden track one audio (HTOA)

Registered 2026-12-02 from the real-world disc research for !369
(`reviews/2026-12-02T0002Z-gvfs-369-real-world-discs-findings-and-checks.md`).
- **The audio:** some commercial and home-burned discs hide a recording in the pregap before track 1, for example
  Blur, *Think Tank*.
- **The library's convention:** libcdio-paranoia addresses that pregap as track 0 (`toc.c`, checked).
- **gvfs before !369:** it never lists it. A typed `gio cat` of `Track 0.wav` probably returns it. That is inferred
  from the source and not tried on such a disc.
- **gvfs with !369:** Track 0 is refused like any number outside the TOC.
- **Other desktop layers:** KDE `audiocd:/`, GStreamer and VLC offer no such track either; rippers do.
- **A real feature would need:**
  - a length floor, since pregaps of 32–37 frames are common and silent;
  - a check that the drive returns audio;
  - a type check that does not trust the pregap blindly, since CD-i Ready discs put data there;
  - a name that does not read as the first song.
- **2026-12-03: a patch exists** (`contributions/X6-gvfs-hidden-track-one-audio/`, on top of !369, not posted):
  - Track 0 is listed and queryable only when `has_pregap()` holds, the first track is audio, and the pregap is at
    least 5 s (a judgment, one `#define`);
  - data-first discs are not listed;
  - measured on BIN/CUE images: 5 s and 60 s pregaps are listed, 2–4 s are not, and every open is byte-identical to
    the image;
  - the name stays `Track 0.wav` (open to review);
  - silence detection and a real disc are not done;
  - the data-first case found a separate hang (X8).
- **Settling test:** on a known HTOA disc or a K3b-burned CD-R, compare `cd-paranoia 0`, master's `gio cat` of
  Track 0, and the revision's.
- **State:** registered; an idea, not reported.
- **Added 2026-12-02 (!369 round 3):** with a data first track that starts above sector 0, !369 (like master) opens
  Track 0 over a data pregap.
  - **Proposed and deferred:** a first-track audio check in `has_pregap()`.
  - **Proper test:** a BIN/CUE image with a data first track and a non-empty pregap. Does libcdio-paranoia return
    audio, data or a read failure, and does the first track's flag classify the pregap?

**Addendum to X5 (2026-12-02, !369 rounds 3–4):** from libcdio 2.3.0 on (commit `a790e8c2`, 2025-09-04), the track
whose number equals the track count is taken as the last track and runs to the lead-out.
- **Example:** on a 2–4 disc of equal tracks, track 3 gets double length.
- **Still the same:** numbers above the count still give 0 s.
- **Source:** read in the source by two outside reviewers; not measured here.
- Our duration rows used libcdio 2.2.0 (Ubuntu 26.04) and 2.1.0 (24.04).

**2026-12-03: measured and fixed (not filed).** On BIN/CUE images, libcdio master and Ubuntu 24.04's 2.1.0 give 0
sectors for every track of a disc numbered 11–13 or 5–7. On a 2–4 disc, master gives 750, 3750, 0 (the doubled
middle track is the addendum's effect, now measured) and 2.1.0 gives 750, 1500, 0. Not fixed upstream (libcdio master
`09b62abc0e3c`, no issue or PR). A patch with a regression test is in `contributions/X5-X7-libcdio-track-numbering/`
(`make check`: the new test fails without the fix and passes with it; nothing else changes).

**2026-12-03, the gvfs side** (`contributions/X5-X7-libcdio-track-numbering/gvfs/`): a gvfs patch (B) takes each
duration from the same first and last sectors as the file size, so gvfs no longer depends on
`cdio_get_track_sec_count()`.
- **Measured** on BIN/CUE images, with the backend's own functions under libcdio master and Ubuntu 24.04's libraries:
  - on master and with !369, B gives the right duration for every listed track of discs numbered 1–3, 11–13, 5–7 and
    2–4, data-first, and CD Extra;
  - !369 alone shows 0 s for those numbered above 1. That is this defect, visible once !369 lists the real numbers.
- **Found on the way:**
  - master hands a disc numbered 2–4 its neighbour's duration (`g_list_nth_data (tracks, track_num - 1)`), and
    !369's index fix removes it;
  - the last audio track of a simulated CD Extra disc reports 182 s instead of 30 s (the session gap), and B fixes
    that too.
- **Limits:** no real disc, no `gio` or D-Bus run, gvfs CI not run.
- B applies with or after !369 in either order without conflict. Not posted.

## X7 — Off-topic: libcdio-paranoia's `FixupTOC()` tests track formats by table index

Registered 2026-12-02 from !369 round 3 (an outside reviewer's source reading; not checked here yet).
- **The defect:** `FixupTOC()` calls `cdio_get_track_format(j+1)` with a table index, which assumes numbering from 1.
- **Effect:** on a CD-Extra disc numbered above 1, it would test the wrong tracks when it trims the last audio track
  to the first session's end.
- **Owner:** libcdio-paranoia, not gvfs.
- **State:** registered; to read in `lib/cdda_interface/common_interface.c` and test with a disc image.
- **2026-12-03: confirmed and fixed (not filed).** BIN/CUE images cannot reach this code (no last-session support in
  the image drivers), so a unit test compiles `common_interface.c` with fakes for the two libcdio calls: an audio,
  audio, data disc with a second session.
  - Numbered from 1: right.
  - Numbered from 11: `audio_last_sector` stays invalid (-45301 instead of 49999), on master `4ca4784e58bf` and on
    Ubuntu 24.04's source alike.
  - No upstream issue or PR.
  - Patch and test: `contributions/X5-X7-libcdio-track-numbering/`. `make check`: the new test fails without the fix
    and passes with it.
  - No real two-session disc was tested.

## X8 — Off-topic: gvfs cdda, opening `Track 0.wav` on a data-first disc numbered above 1 does not return

Registered 2026-12-03 (found while testing X6; measured on BIN/CUE images with the backend's own functions).
- **Symptom:** on a disc whose first track is data with a 60 s pregap and whose tracks are numbered from 11, opening
  `Track 0.wav` did not return within 40 s. That happened on GNOME master, on !369, and with the X6 patch alike, with
  both libcdio 2.1.0 and master.
- **Control:** the same disc numbered from 1 opens and returns sectors 0–4499.
- **Cause:** not yet traced. The pregap there belongs to the data track, and track 0 numbering above 1 may take
  libcdio-paranoia into an unbounded read [hypothesis].
- **Reachability:** a user would have to type the name: Track 0 is not listed on such a disc by master, !369 or X6.
- **Severity:** low (a typed name on a rare disc), but a hang. The drive stays busy, as in !369's original bug.
- **State:** registered; trace in the harness of `contributions/X6-gvfs-hidden-track-one-audio/`.
- **Traced the same day (gdb; `contributions/X8-libcdio-paranoia-data-first-spin/`):** a CPU spin in libcdio-paranoia,
  not gvfs.
  - `i_paranoia_firstlast()` (`p_block.c:344`) ends the readable span before a data first track at
    `cdda_track_lastsector(d, i - 1)`. That is track 0 when the disc is numbered from 1, and a missing track (error
    -401) when it is numbered from 11.
  - `i_read_c_block()` then retries an empty span forever.
  - The same spin hits GNOME master when the data first track itself is opened, whatever the numbering. !369 refuses
    data tracks, so that is one more case !369 removes.
- **Fix in the library, with a test:** `make check` FAIL → PASS. In the gvfs harness the Track 0 hang and the
  `df0_*` data-track opens are cured. A data-first disc with a pregap still spins when its data track is opened
  (master only). That needs `cdio_paranoia_read_limited()` to give up on an empty span, which is not done.

## X9 — Off-topic: the BlueZ CI bot tells submitters that an applied series "was never applied" and "must be resent"

Registered 2026-12-12, from a mail to us about CO-38's BlueZ test. Not a Bluetooth defect: it is in the project's
CI tooling, `github.com/bluez/action-ci` (read at `c7d077f185`, `main`, 2026-11-12).
- **What happened** (all UTC):
  - 2026-12-10 17:38:07: the test is committed to BlueZ master as `766f9ec42`, unchanged.
  - 2026-12-11 16:29:17: a run of BlueZ's `sync.yml` workflow starts, the last one for 16 hours.
  - 2026-12-11 16:40:12: patchwork's bot mails "applied".
  - 2026-12-12 08:22:19: the next run starts. 08:23:38: it closes pull request 2935. 08:23:40: it mails "This series was
    picked up by the CI more than 2 weeks ago and the pull request created for it is still open, which means the
    series was never applied to the tree … it must be resent".
- **Cause** [read in source]:
  - `cleanup_pr.py`, `update_pull_request()`: for a pull request made from a patchwork series it tests only
    `days_created > 14`, then closes it and sends that mail. It fetches the series from patchwork to address the
    mail, and never looks at the patches' state.
  - An applied series is normally closed without a mail by `sync_patchwork.py`, `cleanup_pullrequest()`: it closes
    every pull request whose series has no patch in state "new".
  - `sync.yml` runs the age-based cleanup **before** that sync. So when a patch is accepted after one run, and its
    pull request is past two weeks at the next, the cleanup gets there first.
  - The gap between runs makes this likely. The schedule is every 5 minutes, but GitHub started 3 runs between
    2026-12-10 17:00 and 12-12 10:00.
  - The mail itself is recent: added 2026-09-10 (`8ef6a7f4a1`, `720a435437`).
- **How often** (`tmp/ci-bot-false-resend-20261212/survey.py`: each such mail in the list archive from 2026-12-03,
  where the local copy starts, against patchwork and the BlueZ tree): 24 mails. That is the count of this window,
  not of the bot's whole history; the weeks before it were not surveyed (noted 2026-12-13).
  **Compared with the tree on 2026-12-13, the two bullets below undercount:** seven of the 24 mails were about
  changes that were in BlueZ master by commit date: 2935, 2926, and 2851, 2856, 2872, 2925 and six of the seven
  patches of 2930, applied from another version of their series (identical changed lines, or one line
  different for 2925). For six of the seven, patchwork still listed patches as new (`contributions/X9-bluez-ci-bot-resend-mail/test/tree-comparison-20261213.md`).
  - **1 wholly wrong:** ours.
  - **1 more wrong:** pull request 2926, a four-patch series. Its mail of 12-11 01:16 says the series was never
    applied. **Corrected 2026-12-13** (a round-2 reviewer's finding, checked in the tree): this said "partly wrong",
    with patches 1 and 2 in master. All four are in master, committed together on 2026-11-25 (`9de52c6b51c4`,
    `b0ffc6b9241f`, `2d690b7b42ed`, `79162c108911`). The pull request carried version 4 of the series. Patchwork's
    two notifications of 11-25 (read 2026-12-13 in the list archive) show it: the one for version 3 lists all four
    commits; the one for version 4 lists two and says "no matching commit" for patches 3 and 4. Those two differ
    from version 3 only in a comment's layout, so patchwork matched nothing to them
    and still has them as "new". (This first said they "were touched up when applied"; corrected the same day.) So that mail is wholly wrong too, and reading patchwork's state alone
    cannot catch it. The other 22 series are not yet checked against the tree in the same way.
  - 22 right about "not applied" when sent. One of them was applied a day later (`1dc8af9473a0`). Three are
    superseded today, because they were resent after the mail (corrected the same day: this said "already
    superseded").
- **Consequence:** a submitter who believes the mail resends an applied patch, which costs the maintainer time. A
  submitter of a partly applied series is not told which patches are still wanted.
- **Already reported?** No: `bluez/action-ci` has no issues at all, and none of its 11 pull requests is about this
  (2026-12-12). A search of the `bluez` organisation's issues for the mail's words found nothing on it.
- **Fix, to write:** in `update_pull_request()`, read each patch's state first (`pw.get_patch(id)['state']`; the
  series reply does not carry it):
  - none "new": close without the mail;
  - some accepted: name those still open;
  - all "new": today's mail.
  - Running the sync before the cleanup would also have avoided ours, but not the partly applied case.
- **Where to send it:** a pull request or an issue on `bluez/action-ci`. Its recent changes came as pull requests and
  were merged (Pauli Virtanen, Bastien Nocera). The repository states no licence.
- **How it was found:** by receiving it. Checking the replies to our mails on 2026-12-12 showed patchwork's "applied"
  and this mail, for the same patch, 16 hours apart.
- **Severity:** low.
- **State, 2026-12-12:** fixed on a local branch, tested, ready for review; nothing posted
  (`contributions/X9-bluez-ci-bot-resend-mail/`). One change from the sketch above: with no patch pending, the pull
  request is left to the sync instead of being closed here, because only the sync deletes its branch.
  - **Tested the same day with the whole bot in a container,** against stand-ins for GitHub, patchwork and the mail
    server, on all 24 series: the unmodified bot sends the 24 real mails again; the fixed one sends 22 identical
    ones, none for ours, and a list of the pending patches for pull request 2926, then taken as partly applied
    (`contributions/X9-bluez-ci-bot-resend-mail/test/replay/`).
  - **Reworked the same evening after the first review round** (one outside reviewer, "submit after changes";
    `reviews/2026-12-12T2300Z-x9-round1-reviewer-2-findings-and-checks.md`): an answer that cannot be read or judged
    waits for the next run, the series included; one mail text, which lists the patches patchwork still has as new
    and no longer says "never applied"; the unit test as a third commit. The replay passes again; round 2 is open.
  - **Round 2, 2026-12-13:** six outside reviewers, all "submit after changes". The main findings: the sync does not
    close the pull request left to it when no patch at all is new (an undefined name in `get_series_by_state()`,
    and an early return in `sync_patchwork.py`); a pending patch without a name would fail after the close; the
    2926 example above; the mail's plural and tense. The list of what is to do is in `BRIEF.md`'s hand-off of
    12-13. Not yet reworked.
  - **What the evidence shows and what it does not (added 2026-12-13).** Two of the 24 mails are shown to be
    wrong: ours and pull request 2926's. The other 22 series were "new" in patchwork and were not compared with
    the tree, and 2926 shows that "new" does not mean "not applied"; so two is a floor. The replay's patch
    states at mail time are reconstructed (from each commit's date, or from a later repost by the same
    submitter), not patchwork's state as it was. The bot's earlier closures, our CO-02 pull requests on 11-11/12
    among them, were of series that were not applied; nothing shows those mails were wrong. That all 20 unit
    tests pass with the type checks removed is one reviewer's report, not reproduced here.
  - **The scope question is open (2026-12-13).** Whether the sync's own defect is fixed in the same pull request
    is decided by the owner during the review rounds. The maintainer and, after reading remarks the owner made
    to them, all six reviewers recommend keeping it out and fixing it separately; three of the six had wanted
    one pull request before.
  - **Round 3 prepared, 2026-12-13: two patch sets in one review document** (`reviews/2026-12-13T0245Z-x9-round3-review-request.md`;
    round 2's findings and what was done: `reviews/2026-12-13T0230Z-x9-round2-findings-and-checks.md`).
    **A, the mail fix,** reworked: an answer that is not a series waits; names come from the series and are
    checked before the close; the mail says "When the CI checked, patchwork listed the following as new".
    **B, the sync fix,** new: a malformed answer is an error, an empty list is returned, and the cleanup runs
    with it. With only the two obvious lines fixed, an answer `200 {}` closes every series pull request; the
    replay shows all 24 closed, and B's first commit prevents it. Tests, all in containers: A 23 unit tests
    (`main` fails 21), B 13 (`main` fails 6), ten variants with one check removed all fail, and the replay's
    19 runs pass every check. Nothing posted.
  - **Round 3, 2026-12-13: five distinct answers** (a sixth text was a copy of another), findings and what was
    done in `reviews/2026-12-13T0400Z-x9-round3-findings-and-checks.md`. All five: two pull requests, A first.
    A needed small changes, now made: the mail is composed before the pull request is closed, so a series
    without what the mail needs waits instead of being closed without it; an answer must be about the series
    and the patch that were asked for; a null series name takes the first patch's. B's verdicts split: as it
    is, with each closure confirmed first, cut to two commits, or not sent now. B got what was certain (ids are
    checked; ten untrustworthy answers tested through the real path) and is held for the owner's decision. Its
    limit is now run in the replay: `200 []` with every patch new, and B closes all 24.
  - **The count of wrong mails, firmer:** at least seven of 24, each change public in the tree before its mail
    (a later pull request of the CI has the commit in its base; the shortest margin is 7 hours). "Another
    version was applied" holds for 2926 only. The nine patches with identical changes were mailed with 8 lines
    of context where the commits show 3; whether that is why patchwork missed them is not tested (`contributions/X9-bluez-ci-bot-resend-mail/test/tree-comparison-20261213.md`).
  - **Round 4 prepared:** `reviews/2026-12-13T0500Z-x9-round4-review-request.md`. Tests, all in containers: A 32 test
    methods (`main` fails 27), B 19 (`main` fails 11), 19 variants all failing, the replay's 23 runs passing
    every check. Nothing posted.
  - **Round 4, 2026-12-14: six answers with their own research** (findings and what was done in
    `reviews/2026-12-14T0500Z-x9-round4-findings-and-checks.md`). All six: two pull requests, A first; B not sent
    now and only offered in A's text. Four would submit A as it stood. Two found that the mail's fields were
    checked before the close but the message itself was still built after it, so text that the email library
    refuses in a header closed the pull request without its mail. Checked and true; now the whole message is
    composed before the close and sent after it. On B, none found a trace that the state it repairs ever
    occurred: the run that sent our mail processed 168 series, and patchwork lists 422 new patches today.
    Since `fa19384` (2026-09) a closed pull request is not made again, so a wrong closure is final; the
    comparable bot, by five reviewers' reading, reads a series again before closing its pull request.
  - **Evidence corrected again:** "public no later than" took the base GitHub reports for a pull request as
    the commit it was built on; they differ for two of the four used. It now takes the parent of the pull
    request's first commit, and every conclusion stands (`contributions/X9-bluez-ci-bot-resend-mail/test/tree-comparison-20261213.md`).
  - **The owner's preference, 2026-12-14: B is shown upstream as a draft pull request beside A** (first
    written here as his "direction"; opening either pull request is not decided, and round 5 asks the
    reviewers about the draft as well). His
    reason: finished work that has to be asked for costs the maintainer a round trip, and we may answer
    slowly; a draft shows the work without asking for a merge and leaves the maintainer free to comment, ask
    for changes or mark it ready. The six reviewers of round 4 had advised an offer in A's text instead; what
    was kept from their advice is in B's text (the state was not seen in production; a closure is final; the
    choice of confirming each closure or cutting B to its first commit is left to the maintainer). Which of
    the two is opened first is open.
  - **Round 5 prepared, both:** `reviews/2026-12-14T0530Z-x9-round5-review-request.md`. A has 38 test
    methods (`main` fails 31), 14 variants all failing; the replay's 23 runs pass every check with the new
    code. Nothing posted.
- **A neighbouring observation, not in the fix:** a pull request closed for age keeps its branch in `bluez/bluez`.
  `cleanup_pr.py` closes without deleting; only the sync deletes. Seen in the replay for all 23, and on GitHub the
  branches `1223785` (pull request 2935) and `1222368` (2926) existed on 2026-12-12. Whether upstream wants them kept
  is not known.

---

## X10 — Off-topic: gvfs cdda, `track_free()` does not free the track itself

Registered 2026-12-18 from two outside reviews of the !369 revision; read in gvfs master `926dd3cd`,
`daemon/gvfsbackendcdda.c`: `track_free()` frees `track->artist` and `track->title` and returns, while
`fetch_metadata()` allocates each track with `g_new0()` and `release_metadata()` frees the list with
`g_list_free_full (…, track_free)`. So one small structure per track leaks at every unmount or metadata release.
- **State:** confirmed by reading; not run under a leak checker; not reported. For a merge request of its own, after !369.

## X11 — Off-topic: gvfs cdda, a relative or from-end seek reports the wrong position

Registered 2026-12-18 from one outside review of the !369 revision; read in the same file: `do_seek_on_read()`
computes `new_offset` for `G_SEEK_CUR` and `G_SEEK_END`, stores it in the cursor, and then reports the *requested*
`offset` with `g_vfs_job_seek_read_set_offset (job, offset)`. For `G_SEEK_SET` the two are equal.
- **State:** confirmed by reading; effect on a client not tested; not reported. For a merge request of its own.

## X12 — Off-topic: libcdio, the CDDB disc id is wrong for a disc whose first track is above 1

Found 2026-12-19 by experiment while deciding what the libcdio pull request for X5 should say
(`contributions/X5-libcdio-track-sec-count-first-track/guard-study/cmp-cli.txt`). `cddb_discid()` in `src/cddb.c`
loops from track 1 to the track count. `cd-info` on BIN/CUE images of one audio layout prints `CDDB disc ID is
10000c03` for tracks 1 to 3 (the value computed by hand), `08000e03` for 2 to 4 and `00000e03` for 5 to 7.
- **State:** observed on libcdio main (`04eff54b`) in containers, sanitizer builds, no report from the checkers;
  no physical disc; not reported, no patch.

## X13 — Off-topic: libcdio `cd-info` drops the session and ISO 9660 lines when the first track is above 1

Found with X12. A loop in `src/cd-info.c` compares the first data track's number with the track count. On images
with two audio tracks and a data track, the lines "session #2 starts at track …" and "ISO 9660 …" print for
tracks 1 to 3 and are missing for 2 to 4 and 5 to 7.
- **State:** observed as X12; not reported, no patch.

## X14 — Off-topic: libcdio, the FreeBSD driver loses tracks of a disc whose first track is above 1

Found 2026-12-21 while running the X5 fix against the FreeBSD driver's code in a FreeBSD 15.1 guest, the
`ioctl()` answers supplied by the test program
(`contributions/X5-libcdio-track-sec-count-first-track/round9-checks/README.md`, section 7). The loop in
`read_toc_freebsd()` (`lib/driver/FreeBSD/freebsd.c`) runs the track number up to the track *count*: for a disc
numbered 2 to 4 it stops after track 3 and takes that entry's successor for the lead-out, so track 3 is reported
with 600 sectors instead of 150 with or without the X5 fix; for 5 to 7 it reads no entry at all.
- **Wider than the loop (2026-12-21, an outside reviewer, confirmed in the source):** the driver's track lookups
  (`freebsd.c` lines 720, 755, 780 at `643d9b5b`) also compare the track number with the track count. For a disc
  numbered 5 to 7 they refuse tracks 5 to 7, so the sector count is 0 for every track even with the X5 fix, which
  is what our run of the driver's code had shown.
- **State:** observed on libcdio main (`643d9b5b`) with supplied answers, not with a drive; the same pattern in the
  other drive back ends not examined; named in the X5 pull-request text as "not changed here"; no patch.

## X15 — Off-topic: libcdio, the cdrdao image driver adds signed values without a check

Found 2026-12-21 while checking where a track's start can become negative
(`reviews/2026-12-21T1637Z-gvfs-369-libcdio-round10-findings-and-final-texts.md`, section 4.2). In
`lib/driver/image/cdrdao.c` the `START` handling does `start_lba += lba` (line 1001 at `643d9b5b`) on signed
values. A crafted TOC file (a track of 477217:00:00 followed by `START 477217:00:00`) makes the sanitizer report
`signed integer overflow: 2147476500 + 2147476650` there, at open; without halting, the next track then has a
negative start and `cdio_get_track_sec_count()` answers 2147491396 for it.
- **State:** observed in a sanitizer build of libcdio main with our three commits; what a negative start leads to
  further on was not examined; named in the X5 pull-request text as "not changed here"; no patch.

## X16 — Off-topic: gvfs cdda, a track's duration is not taken from the sectors it is read from

Found 2026-12-27 by an outside reviewer of the !369 revision; the mechanism confirmed by reading
`fetch_metadata()` (`daemon/gvfsbackendcdda.c`, lines 209 to 218 of our revision). The duration shown for a track
is `cdio_get_track_sec_count()` / 75, and for the last track the lead-out minus its start; the bytes a client
reads come from libcdio-paranoia's first and last sector of the track. The two disagree:
- on a disc numbered above 1 while libcdio has X5 (durations of a later track, or 0);
- on an Enhanced CD (audio session, then a data session): the last audio track's count runs up to the data track,
  so it includes the gap between the sessions. The reviewer's image: a 4 s track shown as 156 s on master and on
  our revision alike. Not yet run by us; not seen on a physical disc.
- **The reviewer's remedy:** `set_info_for_track()` already receives the track's sectors since our commit 2;
  `(last - first + 1) / 75` there gave him right durations with an unfixed libcdio for discs numbered 1, 2 and 5
  and for the Enhanced CD image.
- **State:** registered; to be reproduced on the virtual drive, then a merge request of its own after !369.

## X17 — Off-topic: gvfs cdda, two object-lifetime slips in the mount path

Found 2026-12-27 by an outside reviewer, by reading; confirmed by reading (`daemon/gvfsbackendcdda.c` of our
revision): `do_mount()` calls `g_object_unref (gudev_device)` (line 333) on the result of
`g_udev_client_query_by_device_file()`, which may be NULL; and `gudev_client`, created at line 301, has its signal
handler disconnected (lines 245, 439) but is never released.
- **State:** read, not run; whether the first can happen in practice (a device file udev does not know) is not
  examined; no patch.

## X18 — Off-topic: libcdio, `cdio_lsn_to_lba()` adds 150 to a signed value without a check

Found 2026-12-27 by an outside reviewer (a sanitizer report, his run); confirmed by reading: `lib/driver/sector.c`
line 117 at `de2cb63a` returns `lsn + CDIO_PREGAP_SECTORS`, which overflows for a start within 150 of the largest
value. The FreeBSD driver passes 32-bit values from the drive through it, so on that path it comes before the
subtraction X5's third commit makes unsigned.
- **State:** read, not run by us; named in the X5 pull-request text as "not changed here"; no patch.

## X19 — Off-topic: libcdio's CD-TEXT decoder misnumbers strings on a disc numbered above 1 (first seen as a lost performer)

Found 2026-12-27 in the run that checked each track's own metadata with the real `gvfsd-cdda` on a CDemu virtual
drive (three audio tracks with their own TITLE and PERFORMER, numbered 1 to 3, 2 to 4 and 5 to 7). On the discs
numbered 2 to 4 and 5 to 7 the first track has its title and no artist; every other track has both; on the disc
numbered 1 to 3 all three have both. The same with libcdio main, with our X5 commits and with Ubuntu's 2.1.0, and
with our gvfs revision before and after its last change. The drive does send the string: the raw packs show it
after the end of the album artist, in a pack whose header names track 0.
- **Cause located the same day (a decoder experiment in a container, the drive's raw packs fed to the real
  `lib/driver/cdtext.c` of libcdio main `de2cb63a`):** `cdtext_data_init()` takes the track number from each
  pack's header and adds one at every end of string. After the disc's own string (track 0) it therefore numbers
  the next string 1, also when the disc's first track is 2 or 5; the first track number it has read from the
  block-size pack is not used for this. A string that starts and ends inside the pack that also holds the end of
  the disc's string is stored under track 1 (here the first track's performer); one that runs on into the next
  pack is put right by that pack's header (here the first track's title). With `cur_track` set to the first
  track number at that step, all three discs decode right and the disc numbered 1 to 3 is unchanged.
- **Wider than the first track's performer (2026-12-27, two outside reviewers with their own packs; repeated by
  us with the real decoder).** The rule the runs support: every string that *ends* in the pack in which the disc's
  own string ends is stored under 1, 2, 3 … instead of the first track number onward; a string that only starts
  there and ends in a later pack is right. So with short strings a title can be lost or moved as well, and a
  misnumbered string can overwrite a real track's entry. Cases for a disc numbered 2 to 4: album "Album", titles
  One/Two/Three, artists A1/A2/A3 gave track 2 no title and artist A2, track 3 "Two" and no artist; one-letter
  strings gave tracks 2 and 3 the next track's text and track 4 none. A sweep of 1,302 generated discs (disc
  string 0 to 30 bytes, track strings 1 to 14, first track 1, 2, 5): the original decoder is right on all 434
  numbered from 1 and wrong on 159 of 434 numbered from 2 and 159 of 434 from 5; a model of the rule matched its
  output on all. Two candidate one-statement fixes (ours and a reviewer's) are right on every case and every
  swept disc, identical to each other, and change nothing for discs numbered from 1; libcdio's Meson suite passes
  with either (56 tests there, none failing). Our encoder reproduces the drive's packs of the three test discs
  byte for byte.
- **Not checked:** CDemu's encoder source and the wording of the standard (the pack headers as sent agree with the
  real track numbers and with how the decoder treats every other pack, so the packing is taken to be right);
  several language blocks, double-byte text; libcdio's own CD-TEXT test with the change; a pressed disc.
- **State:** observed on the virtual drive and in the decoder experiment; two equivalent one-statement fix
  candidates, each run through libcdio's Meson suite without a failure (2026-12-27); a misnumbered string can
  land on any other track, not only a neighbour; a contribution of its own after X5.

## X20 — Off-topic: `gvfsd-fuse` crashes at start when no gvfs daemon of the session is running yet

Found 2026-12-27 while reading `Track 0.wav` through the FUSE path in a guest: started before any gvfs daemon of
the session, `gvfsd-fuse` ends with a segmentation fault (reported as a NULL bus connection in the volume
monitor); Ubuntu's own 1.54.4 binary does the same; started after a daemon, it works.
- **State:** observed in the guest, in a session started by hand; whether a normal desktop session can reach
  that order is not examined; no backtrace kept; no patch.

## X21 — Off-topic: libcdio, the Solaris driver takes the last track number for the track count

Found 2026-12-27 by an outside reviewer, by reading; confirmed by reading `lib/driver/solaris.c` at `df3f8427`:
`read_toc_solaris()` sets `gen.i_tracks = tochdr.cdth_trk1` (line 688), the *last track number*, and the driver
registers the generic track-count getter (line 1404), which returns that field. For a disc numbered 5 to 7 the
library would see first track 5 and a count of 7, so a last track of 11. `get_track_msf_solaris()` indexes its
table with `i_track - 1` (line 1102) while the table is filled relative to the first track.
- **Its index arithmetic run in a harness, 2026-12-30** (the way `read_toc_solaris()` fills its table, at
  `number - first`, and the way the driver reads it, at `number - 1`, copied into a small driver and linked with the
  real `track.c`; the ioctls replaced by a supplied table): three tracks of 300, 150 and 450 sectors numbered 2 to
  4 give 150, 0, 0 on libcdio main `80ee09c2` and 150, 0, 1050 with the X5 commits; numbered 5 to 7, 0, 0, 0 and
  0, 0, 1050. So the X5 fix changes the last track's count on this driver from 0 to another wrong value; the X5
  pull-request text says so. Tables: `contributions/X5-libcdio-track-sec-count-first-track/patch-r18-three-commits-on-80ee09c2/sol-main.txt`
  and `sol-tip.txt`.
- **State:** read, and its arithmetic run; nothing on a Solaris system or a drive; no patch.

## X22 — Off-topic: `cd-paranoia -Q` crashes on a disc whose two tracks have the same start

Found 2026-12-30 in the guest of the virtual-drive runs: Ubuntu's `cd-paranoia -Q` (libcdio-paranoia with libcdio
2.1.0) ends with a segmentation fault on each of four CDemu discs made from sheets in which two tracks have the
same start (so that one track has no length).
- **State:** seen four times in the guest; no backtrace, not tried with a newer libcdio, not examined.

## X23 — Off-topic: GLib, `g_ascii_string_to_unsigned()` accepts a leading vertical tab, and a sign after it

Found 2027-01-01 by an outside reviewer of the gvfs !369 revision, who ran it; repeated by us. The function is
documented to refuse leading whitespace and signs. It tests the first character with `g_ascii_isspace()`, which
does not count the vertical tab (0x0B), and then converts with the C library, which skips it; its sign check
looks at the first character only. So `"\v1"` gives 1, `"\v+1"` gives 1, `"\v-0"` gives 0. Of all single bytes
before `1` only 0x0B and the digits are accepted; the same on GLib 2.80.0, 2.88.0 and 2.91.0 (run in containers).
- **What it did to us:** with the gvfs revision of 2026-12-30, `Track \v1.wav` read the whole of track 1 on the
  13-track disc (54,503,010 bytes), through the real daemon on the virtual drive and through the FUSE path.
  Fixed in our commit by requiring the number to start with a digit.
- **State:** observed; GLib's source not read by us (the cause as the reviewer gave it); no report to GLib yet.

## X24 — Off-topic: gvfs cdda, a track name under any path is accepted

Noted 2027-01-01 by two outside reviewers (run in their harness; the same on master): `get_track_num_from_name()`
parses the basename, so `/x/y/Track 7.wav` and `/Track 7.wav/` are taken for track 7.
- **State:** their observation, not run by us; unchanged by !369 and listed in its limits; no patch.

## X25 — Note: old libcdio-paranoia releases and discs numbered above 1

gvfs's build accepts libcdio-paranoia from 0.78.2. Run 2027-01-01 in containers with a BIN/CUE image of three
audio tracks numbered 2 to 4: release 10.2+0.90 opens it and reports the sector ranges 0 to 449, 300 to 449 and
450 to 449; releases 0.93+1, 0.94+1 and 0.94+2 fail to open it; 2.0.0 is the first tested release that is right,
and Ubuntu 24.04's 2.0.1 and Fedora's 2.0.2 are right. Nothing to fix upstream (it is fixed); it limits what the
gvfs change can promise on a system with such an old library, and the !369 texts name the version tested.

## X10, measured 2026-12-21

The leak of X10 was measured in the real daemon under a leak checker: 72 bytes in 3 objects per mount of a
three-track disc, on upstream master, on our pushed commit and on the final revision alike
(`contributions/X1-gvfs-cdda-readahead/revision-369-20261218-final/e2e-virtual-drive/leak-checker-summary.txt`).

## On the wider claim

It is tempting — and this investigation supplies plenty of emotional support for it — to
conclude that Bluetooth on Linux is broadly unreliable in a way it is not on Windows or
Android. That belief is widely held. It should still be kept out of anything sent upstream,
for two reasons: it is not something this evidence establishes, and a maintainer reading it
will discount everything around it.

What the cross-platform comparison **does** support is narrower and much more useful:

- **Windows** drives this controller through the same silicon without failure, so hardware
  alone is not a sufficient explanation. It may still be a controller or firmware defect
  that only Linux's command sequence reaches.
- **Android runs the same Linux kernel** — the same `net/bluetooth` HCI core and the same
  `btusb` driver — but a completely different userspace stack (Fluoride, not BlueZ), and on
  most Android hardware SCO audio is routed over a dedicated PCM/I2S path to the codec
  rather than over HCI at all.

That second point is a genuine diagnostic clue rather than a complaint. If the platforms
that avoid this failure are also the platforms that avoid SCO-over-HCI/USB, and our own
evidence points at the SCO and isochronous path, those converge. It is worth stating in a
report; "Linux Bluetooth is unstable" is not.

*Dated note, 2026-11-16: this section was written before the cause was known. The cause is the
missing `13d3:3503` device-table entry: without it btusb skipped the QCA setup that loads the
firmware patch, and the ROM firmware hangs on the alternate-setting-1 SCO path (BT-1; fixed by
`dc16388d45ec`, in every live stable line, `docs/STATUS.md`). Windows loads that firmware
(`README.md`, Environment). So "a controller or firmware defect that only Linux's command
sequence reaches" is superseded for the unpatched case, and the Android comparison above is a
clue that was not tested, not a finding.*

---

## Why this class of bug goes unreported

Worth recording, because it explains why a defect that has apparently persisted for years
has so little written about it:

- **Rare per user.** A failure once a week is an annoyance, not a bug report.
- **Recovery destroys the evidence.** The only fix is a cold power-off, which is exactly
  what discards the volatile state and, without persistent logging configured in advance,
  the logs too.
- **The default logging is not sufficient to diagnose it.** Naming the command in flight at
  the moment of failure required kernel dynamic debug enabled from boot. Nothing in a
  default install would have shown it.
- **The instrumentation is more work than the bug seems to justify.** Reaching the point of
  being able to say anything precise took a watchdog, persistent metrics, HCI capture, USB
  capture, boot-spanning log analysis and roughly fifteen purpose-built tools.

None of that is an argument about Linux. It is an argument about *selection*: this class of
failure is filtered out of bug trackers by its own statistics, not by its rarity in the
field. That is a defensible point and worth making in a report — it explains why a
maintainer may never have seen it despite it being common.

*Dated note, 2026-11-16: written before the cause was known. For this fault the cause was one
missing device-table entry (`dc16388d45ec`), so the reason it was unreported is that a single USB
ID lacked an entry, not that the failure is statistically filtered out. "Despite it being common"
and "persisted for years" were never measured here, and "roughly fifteen tools" has long been
exceeded (`docs/tooling-index.md`). Read the section as the 09-2026 reasoning, not as a finding.*
