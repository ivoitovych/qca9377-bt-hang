# BRIEF — read this first when resuming the work

**What this is.** Internal working state for whoever resumes the investigation: what is
true, what is retracted, what is open — and the rules that were paid for, **with the why**.
A rule without its reason gets re-learned; that is what this file exists to prevent.

**What it is not.** Not evidence (`evidence/exhibits/`, index in its `README.md`), not
narrative (`HISTORY.md`), not tooling (`docs/tooling-index.md`), not working habits
(kept outside this repository), **not the current snapshot** — that is `docs/STATUS.md`, one dated row
per issue and submission, the only page that says what is *current* — and **not the public
summary** — a stranger reads `README.md`. Nothing here is derivable from those: this is the
layer that says which claim holds, which was retracted, and what each rule cost.

⚠️ **Budget: 1200 lines** (`devtools/save` warns above it; 200 until 2026-09-19, 500 until
2026-10-01, 750 until 2026-10-11, 1000 until 2026-10-22, the operator's call each time). At 200 every addition cost a *why* somewhere else.
This file is what carries the work from one working period to the next, and the settled foundation (what BT-1 was, what E3 is) is what a reader most needs from it.
So, when over budget, cut the oldest *finished episode* (a closed experiment's running notes, a superseded block), never the foundation;
never cut a reason to fit a fact. **One hand-off block, not a stack**: on 2026-10-03 nine
stacked "RESUME HERE" blocks (205 lines, three of them contradicting each other on the mesh
series) were moved to the end of `HISTORY.md`; the block below is replaced, not
topped up. **Sections name their owner**; each owner writes theirs and points at the long form
(`lessons/`, `reviews/`) rather than reproducing it.

## 0. Start here, every time the work resumes

**Read in this order before any technical claim:**
1. this section;
2. the hand-off block below;
3. `docs/STATUS.md`;
4. `docs/tooling-index.md`, before typing any pipeline.

Do it at the start of every working period. A hand-over note or a recollection of earlier work records what happened *recently*. It is not the state of the project.

**Any hand-over note carries forward:**
- the state block below, as it stands;
- every open operator decision and every pending send;
- the instruction to reread this file first.

Recent detail may be shortened. Settled state is never dropped.

### Foundation — settled; what a reader needs first

- **The device.** The laptop's controller is a QCA9377 with USB ID **`13d3:3503`** (IMC Networks).
  `0cf3:e300` is a *different* QCA device that stock btusb already lists; it is only the
  positive control of `scripts/btusb-has-device.py`. FOUND on `0cf3:e300` shows that the check
  works and says nothing about this laptop.
- **BT-1, solved at the cause.** On a transparent (mSBC) SCO link btusb uses alt setting 1; the
  first HCI command after the stream starts gets no reply, and only a power-off recovers the
  controller (12 deaths, `EX-033`…`EX-053`, §2). Cause: `13d3:3503` was missing from btusb's
  device table, so the controller ran its ROM firmware. The upstream entry **`dc16388d45ec`
  (Tibor Harcsa, not ours)** gives it `BTUSB_QCA_ROME`, which loads the QCA rampatch and NVM
  (boot log: `QCA: patch rome 0x302 build 0x3e8`). E1 (the ROME path without the wideband flag
  and the reset callback) and E3 (the exact upstream entry) ran 74 links with 0 timeouts (§3):
  **50 mSBC and 24 CVSD** (E1 43 + 15, `EX-058`; E3 7 + 9, `EX-057`), on one laptop and three
  headsets. All 12 deaths were mSBC, so the figure that matters is 50 mSBC links.
  - **What E1 proves and what it does not.** `BTUSB_QCA_ROME` sets six things at probe (the
    firmware setup, shutdown, `set_bdaddr`, reset, the simultaneous-discovery quirk, the
    reset-resume check), and E1 removed only the reset callback (`EX-058`, corrected 10-29). So
    "the missing entry is the cause" is established. "The ROM firmware is the cause" is the best
    reading, not isolated.
  - **What the ROM firmware does wrong** is not known and not claimed (§4).
  - **Qualcomm (Zijun Hu, 2026-11-26)** says the Rome 3.2 rampatch and NVM are not the intended
    files for this part: "you may override … as WAR". They are a workaround in Qualcomm's view;
    the measured result stands (STATUS, the CO-25 row).
  - **Since 7.0.0-43** the trial rows show `sco_sent 0`. Row 12's recomputation found 2 links with
    0 timeouts (`evidence/trials/E3/trial-12/NOTE-row-recomputed-2026-11-22.md`). So mSBC
    behaviour on the stock kernels is not measured systematically.
- **E3 and kernel updates.** E3 was btusb with that entry, built for one kernel ABI into
  `/lib/modules/<krel>/updates/`. It is **retired** since `7.0.0-43`, whose stock btusb has the
  entry. The check stays as a safeguard: before a new kernel boots, run
  `scripts/btusb-has-device.py` on its **stock** btusb (default ID `13d3:3503`) with the control.
  Only if a kernel lacked the entry (ABSENT) would E3 be rebuilt for it. A changelog or a version
  number proves nothing (backports).
- **Dangerous on this machine, and why.**
  - Never unload, reload, rebind or swap btusb or `bluetooth.ko` on the running system: a
    reload kills even a *healthy* controller here (`EX-046`, 09-23), and recovery needs a
    power-off. Module tests go through `updates/` + `depmod` + a cold boot, on the operator's
    word (§9.9).
  - Never `install.sh --apply`: a USB reset drove a wedged controller off the bus in two
    controlled tests (`EX-023`, the 2026-08-15 boot) and once more after a reset this project
    did not issue (`EX-026`). After any `--tools-only` deploy run `bt-mode status`: it
    silently reverted the baseline on 08-19 and 09-01 (§7).
  - In an untreated window only sysfs reads are safe; `bt-mode` writes live, so check
    `bt-window` before any mode switch.
- **BT-9 follows from the fix.** The quirk the entry sets (`HCI_QUIRK_SIMULTANEOUS_DISCOVERY`)
  exposes a core race in which discovery never stops and every later scan is refused Busy.
  Fixed upstream by `96d006ae6445` (Jiajia Liu); our backports carry it to 6.12, 6.6 and 6.1.
- **Separate from BT-1:** the BlueZ crash fixes (BT-7) and the kernel MGMT fix `86ef0f58bdec`
  (BT-8) are other defects found on the way.
- **Retracted claims are in §5.** Read them before asserting anything about the signature.
- **Which record is current:** the submission rows of `docs/STATUS.md` for every upstream state;
  STATUS's issue rows and the list below follow them.

**The state at a glance (2026-10-28; machine lines 2026-10-30; stale lines corrected 2026-11-15 where marked; the submission rows of `docs/STATUS.md` win):**
- **BT-1's fix in stable:** released in 7.2.10 and 6.18.56 (10-11), 6.12.113 (10-15), 6.6.160
  (10-21), and 6.1.191, 5.15.224 and 5.10.273 (10-30) (`EX-061`; STATUS). Ubuntu's `7.0.0-43`
  carries the entry and runs on the laptop since 2026-11-12 22:55; `-38`, `-39` and `-42` lack
  it, and E3 is retired (Machine, below; corrected 2026-11-15).
- **Accepted upstream, ours:**
  - kernel `86ef0f58bdec` (BT-8): in v7.3 (released 10-18; first in v7.3-rc7); released in 7.2.11, 6.18.57 and 6.12.113 (10-15), 6.6.160 (10-21) and 6.1.191 (10-30);
  - BlueZ `a734b06059cb` and `0bed9886cff3` (BT-7);
  - BlueZ `ae23df052290` and `6f5eeb402d3b` (M-3);
  - BlueZ `8da7e648a9fb` (emulator hook leak) and `f3344d20d904`, `2942883d2738`, `49a70562f0bf`
    (the BT-9 test), applied 10-12, identical to what was sent (same patch-id and message, checked 10-17);
  - BlueZ `b79d4a887` (A1, the a2dp duplicate check) and `7bc9684dc` (A2, the emulator VLA), applied 10-19, identical to what was sent (same patch-id, checked 10-20);
  - the BT-9 stable backports of `96d006ae6445`: released in 6.12.113 (10-15, `9a328ae01489`), 6.6.160 (10-21, `80861f424fe5`) and 6.1.191 (10-30, `dafb564a498e`) (5.15 and 5.10 rightly get the entry without it: the code it fixes is first in v6.1);
  - the `Tested-by` on 6.6.160-rc2 (CO-10, sent 10-21).
- **Submitted, under review:** CO-02, "[PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse" (`Cc: stable`) and its BlueZ sco-tester test, sent 2026-10-27 17:50 +0100 (patchwork 14919266–14919269). The list bot passed both (the BlueZ test with its expected smatch note); no human reply on 10-28. If Luiz Augusto von Dentz's pending tester series (patchwork series 1191414, sco-tester off GLib) lands first, the test needs a port. **2026-11-02:** still no human reply; the series went out unversioned, so the next posting is **v2** (the fold of 2 and 3, the BlueZ test port, possibly the mismatch patch); the tester series did land (`e37f17751`), so the port is owed. **Corrected 2026-11-23:** that v2 plan is history. The first v2 candidate, whose 2/2 sleeps under `hdev->lock`, can deadlock (3 of 3 with debug-only delays, 11-15) and is not to be sent. The current candidate is 1/2 plus a non-sleeping 2/2 (`contributions/CO-02-sco-connect-reuses-closing-link/review-fixes-20261115/patches/alt-2of2/`), with the mismatch patch later and alone. Its checkpatch, the bot's CI and the send commands are still to do (`contributions/README.md`, "What to send", the "CO-02 v2" row). Still no human reply.
- **Waiting for replies (as re-checked 2026-10-28, not re-read since; the submission rows of `docs/STATUS.md` win):** CO-02 (above); the Tested-by on Hui Peng's
  mesh_tx leak patch (10-06; still `new`); the #1554 retest by a second affected user (nothing
  since 10-14). ~~Every other authors' mesh fix is still `new` with no maintainer reply~~
  **(corrected 2026-11-23:** the maintainer's own `1d7a52778858`, in bluetooth-next since 11-19,
  fixes the mesh send path. It overtakes Hui Peng's patch, the other authors' mesh fixes, and our
  CO-04, CO-05 1/2, CO-06 and CO-14. CO-26 stands alone. STATUS, the mesh row and the top
  paragraph.) Stable: every line is released (above; corrected 2026-11-15). **Since 10-29 lore
  is readable from here over git** (re-checked 2026-11-23: the archive answered and was searched, no 403;
  another machine got 403 on 11-22, so try it once on a new machine): `scripts/lore-git-message.sh <list> <message-id>` (lore's git
  archive is not behind the bot check), so the stable list's review mails can be looked up the
  same way.
- **Operator decisions open** (the one list; the hand-off block below points here; re-read 2026-10-28):
  - **`7.0.0-42`:** the laptop left it on 11-12 for `-43`; the CO-02 module built for it was never installed (STATUS, the machine); whether to resume that field test on `-43` is open (corrected 2026-11-15);
  - **2026-11-02: the review round's decisions D1–D14** (`contributions/review-2026-11-02/followups.md`) now gate every send below;
  - **sends:** CO-25 was SENT 2026-10-29 02:33 +0100 (the Qualcomm report; STATUS; replies and arrival to watch); CO-11 (the btmon Launchpad bug, approved, the operator files); CO-35 (the package named in `contributions/README.md`, "What to send"); CO-19 after the laptop headset test; ~~CO-04's independent fix when it is ready; CO-05 after its review~~ (2026-11-23: CO-04, CO-05 1/2, CO-14 and CO-12 are overtaken by applied upstream fixes; CO-26 stands alone; CO-35's 7.3.y mails are not to be sent: `docs/STATUS.md`, top); any reply to CO-02's reviewers;
  - **the CO-02 module on the laptop:** ran from 10-23 to the 10-29 15:20 shutdown on `-38`; `-42` ran without it, and the laptop left `-42` on 11-12 (above; corrected 2026-11-16);
  - **deploying `main`'s tool set on the laptop** (the review is done, `reviews/review-comprehensive-code-review-20261019-014718.md`; phase 1 of its reaction plan comes before the deploy, and of it SR1 and T1 are left, 2026-10-19): until the deploy every shutdown with a trial open probes the controller and can lose a row (Machine, below);
  - installing a rebuilt bluetoothd (5.72-0ubuntu5.8's source, the BT-7 fixes, U12's `a14d59725`): the running build lacked five CVE fixes of 2026-10-07 (resolved: since the staging of 11-13 the running daemon is CO-03's build from 5.8's source, read 2026-11-22, STATUS machine section; corrected 2026-11-23) (STATUS), then the U12 backport request (CO-03); **U12 struck again 2026-10-31 13:42** (`EX-084`–`EX-088`): the backport is the remedy. It is built and VM-tested as of 10-31: `5.72-0ubuntu5.9~co03.1` carries the BT-7 fixes and the U12 backport, and on the trigger it goes from losing A2DP 70/70 to 0/70 (`contributions/CO-03-bluez-u12-backport/backport/`). It has been staged on disk since 11-13 and runs after the next bluetoothd start; the test with the MOMENTUM 4 is still the operator's (hand-off below; corrected 2026-11-15);
  - ~~restarting the raw-capture archive timer~~ **restarted 2026-10-29 on the operator's word, and again 2026-10-30 after the `-42` reboot** (`bt-trace-archive.timer`, transient: gone at every reboot; **replaced 2026-11-13 by the persistent `bt-raw-archive.timer`**, STATUS, the machine section; corrected 2026-11-16; budget 20 GB, the project's choice: the backlog plus about two weeks at ~0.6 GB/day while free space stays above journald's 20 GB floor; "a few months" would need ~55 GB for bt-trace alone, more than this disk can spare: another disk is the operator's call; captures from 10-09 06:46 to 10-18 14:14 were already deleted by bt-trace's free-space floor before the restart); and the desktop HCI capture (`bt-capture`, keeps 400, deletes the oldest; every August and September file already gone): its oldest 40 archived 10-29 by `scripts/desktop-capture-archive.sh` (897 MB); **the operator raised its budget to 10 GB on 10-29 for one run over the rest, no timer; it filled at 254 files (later files compress 1.57×, not 2.85×), and the operator raised it to 20 GB the same night for the remaining 131**; whether to archive it regularly later stays open; an archive at 80 % of its `BUDGET_GB` is flagged by a start-up check (STATUS, the desktop capture);
  - an Ubuntu SRU for `dc16388d45ec` (less pressing: Ubuntu's next stable base should carry it; an inference);
  - the U6 SRU; the U7 and U17 PipeWire reports and the U15/U20 quirk entries (PipeWire's rules: the operator writes); the U11 opt-in proposal; U19's Launchpad report;
  - ~~a reply on Jiale Yao's power-off patch~~ (patchwork 14864878; **closed 2026-11-23:** that patch and CO-06 are overtaken by `1d7a52778858`, so no reply is owed);
  - debug builds: GNOME Settings, and `btusb` for U8;
  - shellcheck; a second copy of the capture archive (§7); recording the running `bluetoothd` in `bt-trial` (§8a);
- **Machine:**
  - **Current (read 2026-11-14):** Ubuntu `7.0.0-43` with the **stock** btusb and
    `bluetooth.ko` since 2026-11-12 22:55; its btusb has the `13d3:3503` entry and the boot loads
    the patch, so **E3 is retired** (STATUS, the machine section). The lines below are the history
    up to `-42`.
  - **From 2026-10-30 04:31:21 (boot `738e228b`) the laptop ran `7.0.0-42` with E3 built for it** (`updates/btusb.ko`, srcversion `DDB92562D1890FC3D262993`; kernel log `QCA: patch rome 0x302 build 0x3e8`) and the **stock** `bluetooth.ko` (`12120DE84945B5EB6D372FD`). From 2026-10-11 16:26 to 10-29 it ran `7.0.0-38` with E3 (srcversion `D1DEA96A0C95BFAB05CEE01`). The recipe is in `patches/diag/README.md`.
  - `-42`'s **stock** btusb lacks the entry (history; `-43`'s has it and E3 is retired, above).
  - `-38` also carries the BT-9 fix (`96d006ae6445`). The discovery stuck since 10-04 had already ended on 10-10 at 15:02, at the operator's adapter power cycle (§5; corrected 2026-10-14).
  - The trial E3 #1 on `-34` **lost its results row** at the 2026-10-11 16:24:45 shutdown; `bt-trial-auto` then opened a new "E3 #1" on `-38` at 16:26 (`docs/STATUS.md`). Every shutdown risks the same until the fixed `bt-trial` is installed. The fix is on `main` (`4c26c5d`, cherry-picked from `d5272a6` on `tests/unit-testing-introduction` (a branch deleted on 2026-11-15; the commit is on `main`), plus `25dfc68`, and since 2026-10-18 the close writes its row before `bt-state`, `bt-mark` and the SCO decode; the decode, `btmon` over 48 GB of captures, took trial 14's close 53 minutes and was running when trial 15's close stopped without a row) but not on the machine. **The trial of the 10-13 boot was therefore closed by hand on 2026-10-18 at 17:03** (`scripts/trial-close-now.sh --reopen`: `main`'s closer from the checkout, passive, row first; 13 SCO setups, 0 timeouts; STATUS), and E3 #2 opened at 17:05:04, mid-boot. Until the deploy, a shutdown with a trial open still decodes the captures before the row if the trial saw a call, and the installed `autostop` and `bt-mark` send HCI Read Local Name up to four times (STATUS, the machine's warnings). The only sound route is the whole tool set: `install.sh --tools-only`, `daemon-reload`, `bt-verify-install`, `bt-mode status`. `bt-trial` alone is a partial deploy (STATUS). The stop timeout is 90 s now (systemd's default) and 30 s once `main`'s unit is loaded. When is the operator's decision.
  - **On 2026-10-13 at 20:26 the laptop stopped abruptly** (no shutdown sequence in the journal; cause not recorded) and rebooted at 20:29. The second "E3 #1" lost its row too, and the fix could not have prevented that: an abrupt stop runs no ExecStop. Its E3 result is whole in the journal: 7 links, 0 timeouts (`scripts/sco-ledger.sh -1`).
  - **On 2026-10-19 at 21:52:54 the laptop stopped abruptly again**, in the middle of a
    call (a wideband link up for 2 h 12 min), with no shutdown sequence and no Bluetooth
    error. The cause is unknown; the operator thinks a forced power-off by someone at the
    laptop is possible. E3 #2 lost its row; its result is in the journal: 8 links, 7
    hang-ups answered, 1 open at the stop, 0 timeouts. A new "E3 #2" opened at 21:53:22 in
    the same directory (STATUS). The shutdown step's redesign: §9.11.
  - **From 2026-10-23 11:04 to the shutdown at 10-29 15:20:19 (boot `257d1599`) the laptop also ran the
    CO-02 series' `bluetooth.ko`** (`updates/`, srcversion `0D084A056A9EEFB98E8F331`, `EX-071`;
    the same code change as the series sent on 10-27, `EX-082`), installed on the operator's word
    on 10-23 09:40 after E3 #2 was closed by hand (row: 55 SCO setups, 0 timeouts). The boot unit
    opened **E3 #3**, labelled E3 but carrying the CO-02 module, so its row stays apart from E3's
    counts (`evidence/trials/E3/trial-03/NOTE-not-plain-E3.txt`). E3 #3 ended at that shutdown
    and has **no row** in `evidence/trials/results.tsv` (row 3 there is a later boot, 10-30 on `-42`,
    that reused the number and the directory); its result was recovered from the journal on 10-30:
    63 links, 0 timeouts (`evidence/trials/E3/trial-03/RESULT-boot-257d1599-from-journal.md`;
    corrected 2026-11-15). The desktop capture runs again since 10-23 22:12:30 (STATUS). **Number reuse and `failed` rows (added 2026-11-16):** E3 #5 and #11 also reused a trial number (`evidence/trials/E3/trial-05/NOTE-two-uses-of-this-number.md`, `evidence/trials/E3/trial-11/NOTE-two-trials-one-number.md`); that reuse is recorded in those note files only, not in `results.tsv`. E3 #3 to #11 all carry the verdict `failed` with 0 links in `results.tsv`; notes for #3, #4 and #5 say what that means, and #6, #7, #8, #10 and #11 have none, so their `failed` is not explained in the repository. **Corrected 2026-12-03:** #6, #7, #8, #10 and #11 do have notes (`trial-NN/NOTE-failed-verdict-read-2026-11-16.txt`). Their `failed` is the closer's label for a probe that ran after the services had stopped at shutdown, not a hang; #11 is a BT-16 boot. #9 has no note: its row says `bt1_status confirmed` with `sco_sent 0`, and the register classes that event as BT-17 (`results/incident-2026-11-12-1803/`), not BT-1. Rows 11 to 13 and trial 14 ran the stock `7.0.0-43` btusb under the label E3 (`evidence/trials/E3/NOTE-label-E3-after-2026-11-12.md`). No row shows BT-1 recurring. The trial reports (`tools/lib/trial-summary.awk`, `tools/lib/trial-sco-table.awk`) exclude a `failed` row with BT-1 not observed and name it, so none of these counts as a survival.
  - Only the operator touches the machine's Bluetooth or kernel.
  - **Raw HCI captures are archived** into `archive/bt-trace/` (git-ignored) by `scripts/bt-trace-archive.py`; since 2026-11-13 the persistent `bt-raw-archive.timer` runs it (STATUS, the machine section; corrected 2026-11-16), where before it was a transient timer that every reboot removed. The 10-11 to 10-30 history: paused from 2026-10-11 to 10-29 (captures from 10-09 06:46 to 10-18 14:14 were lost to bt-trace's free-space floor meanwhile); restarted 10-29 on the operator's word with a 20 GB budget, and again on 10-30 after the `-42` reboot (`docs/tooling-index.md` has the command). Rules: §7, "Evidence".
- **Open investigations:** `U10`, the Tronsmart T8 silent on SBC-XQ (waiting on the operator's test-sound check); `U13`/`U18` and `U16`, BlueZ defects with the laptop's headsets, needing reproducers and patches; ~~CO-04's independent fix for the mesh use-after-free~~ (overtaken by `1d7a52778858`, 2026-11-23); on 6.12.114 an iso-tester stall with a lockdep warning, not analysed (STATUS, BT-11; BT-12 to BT-15 are released, queued upstream or not ours, STATUS); since 11-05 BT-16 (three start-up failures) and BT-17 to BT-25 (btusb resume and the MGMT status; STATUS rows, hand-off below) (`docs/issues.md`).
- **Who works where:**
  - **Active development is on `main`** (operator, 2026-10-13). The held documentation branch, the E3 build branch and `ci/upstream-ci-local` were landed on `main` that day; the held branch as new commits with its privacy fixes, never as a merge. The old remote branches were deleted on 2026-11-15 (see the hand-off below).
  - The test-suite maintainer works on the branch `tests/test-suite` and rebases it onto `main` when `main` moves (`comms/2026-11-13T0100Z-from-test-suite-maintainer-to-everyone.md`; this line said "merges `main` into it" until 2026-11-16; the branches `tests/unit-testing-introduction` and `tests/unit-testing-introduction-ready-for-main` that this line named before 2026-11-16 are among the 16 deleted on 2026-11-15, §0 hand-off below).
- **Sending:** nothing is sent without the operator's word. Before any send, read `docs/upstream-practice.md` (the verified register of upstream behaviour, started 2026-11-23), and run the receiving project's CI on base and on base plus ours (§8).

**Last updated: 2026-11-23** (a fresh hand-off after the upstream re-read of 11-22 and two outside rounds on the kernel send queue; the 11-14 block moved to the end of `HISTORY.md` verbatim). Before that, **2026-11-16** (corrections only, after the recheck of the whole-project review of 11-15; the hand-off block below is the one of 11-14, with its lines corrected on 11-15 and 11-16 where marked). Before that, **2026-11-14** (a fresh hand-off: the machine on `-43` stock, the packages made
ready that day, the outside-review document, the Ubuntu bundle, the five work lines; the 11-12 block
moved to the end of `HISTORY.md` verbatim). Before that, **2026-11-12** (the registers reconciled
with each other and with upstream; the hand-off brought to 11-12; the reset count corrected to two
controlled tests). Before that,
**2026-11-07, morning** (the documentation review: X1 submitted to gvfs; its long
hand-off bullet moved to the end of `HISTORY.md` verbatim and replaced; BlueZ 5.88 carries all
eleven applied commits; the machine re-read; two "HANG" trial verdicts examined (no hang; BT-16 found); the
bullet on background work ended). 2026-11-03: X1's final review rounds. 2026-11-02, evening: hand-off extended (the five packages made ready, X1, disk).
Earlier 2026-11-02: (the hand-off rewritten for the review round; the 10-29/30 block
moved to the end of `HISTORY.md` verbatim; the state block's CO-02 and sends lines amended).
2026-10-30: the hand-off rewritten for the `-42` boot. 2026-10-29: a hand-off block for 10-29 added. Before that, 2026-10-28 (the documentation review: every foundation document checked
against the facts re-verified that day; the state block above rewritten; the hand-off of
2026-10-18 to 10-23 moved to `HISTORY.md` verbatim and replaced below). The trail of earlier
updates is in `HISTORY.md` and `git log -- BRIEF.md`, not here: until 2026-10-28 this line
carried a running list of every update since 10-14, which grew to about 2,800 characters
(`reviews/2026-10-28T0300Z-documentation-alignment.md`). **Newest exhibit on `main`: EX-097**
(EX-067 to EX-083 are CO-02's hardware run and code comparisons; EX-084 to EX-088, added
2026-10-31 in `3bd731a`, are U12's A2DP loss of 10-31; EX-089 to EX-095 are U12's third loss, on
2026-11-13 on `-43`, where the headset accepted the Abort and A2DP was closed anyway, EX-093
superseded by EX-094; EX-096 and EX-097 show that state undone without a reconnect, by a D-Bus
ConnectProfile for the A2DP sink). No tip hash: it rotted within hours (`R2-13`).

> **HAND-OFF (2026-11-23; read first; the 11-14 block is at the end of `HISTORY.md`).**
> STATUS has every submission row. Nothing was sent between 11-14 and 11-23. What to send, and
> from which directory, is the "What to send" table of `contributions/README.md`.
>
> **UPDATE 2026-12-03, 02:45 local (supersedes everything below where they differ).**
> - **gvfs !369: done on our side; waiting for the maintainer, Ondrej Holy.**
>   - **Pushed:** the operator force-pushed `5b722652` (= reviewed `f11b5795`, rebased on GNOME master `926dd3c`) to
>     `cdda-refuse-invalid-tracks`, from the clean clone `/root/exp/gvfs-369-push`. CI pipeline 1157530 is a
>     success.
>   - **Posted:** 4 replies in the review threads, the force-push comment (a general comment), and an APPENDED
>     update to the MR description. The description was not replaced: the operator's rule, see memory
>     `revised-mr-append-not-replace`.
>   - **Verified** in his browser: all texts identical to the approved ones (`tmp/gvfs-369-port/mr369-check.js` +
>     `expected-hashes.py`). Package `contributions/X1-gvfs-cdda-readahead/revision-369-20261202d/`; texts in
>     `reviews/2026-12-03T0000Z-gvfs-369-texts-to-paste.md`.
>   - **What the revision contains:** the 4 review notes, plus range bounds 1..99, a narrow Track 0 exception
>     (`has_pregap()`: the initial pregap opens as on master when the track numbers are valid; unlisted; query_info
>     refuses it), and `do_query_info()` leak fixes.
>   - **Reviews:** 6 outside rounds + research + 3 cross-reviews, all stored privately and summarised in
>     `reviews/2026-12-0[1-3]*gvfs-369*`.
>   - **Tests:** a 210-row simulated matrix, a BIN/CUE pregap image, all 13 tracks of the real disc
>     PCM-identical to cd-paranoia, and the originally attached program unmodified (7/7 rows).
>   - **No "re-request review" for an outside contributor** (no project role); Ondrej was notified by the comments.
>     If there is no reply in about 2 weeks (≈12-17), one short ping comment.
> - **Registered:** X5 (0 s durations, libcdio `cdio_get_track_sec_count()`; from 2.3.0 also wrong lengths), X6
>   (HTOA / Track 0 as a feature; data-first pregap), X7 (libcdio-paranoia `FixupTOC()` indexes by table position);
>   U33 (Settings' Sound device list highlights the first row).
> - **U32 (Shure LE-only bond):** BlueZ #2700 was closed by the stale bot on 11-27 ("not planned"), so no upstream
>   tracker remains. The Shure is still unpaired. CO-27 (our BlueZ patch) is the way forward.
> - **The laptop's gvfsd-cdda** is the final !369 build (Ubuntu + !368 + `f11b5795`, `2ffffbc7…`); `.prev` is the
>   12-02b build.
> - **Our GitHub CI**, red since 11-26: fixed in `d4a9315`. CO-38's gaps-evidence scripts had `<work area>`
>   placeholders, now `${WORK:?…}`, and a `grep -q` pipeline. **`checks` is green on `d4a9315`** (all 9 jobs);
>   **`access-audit` still fails** (checked 2026-12-03 03:45 CET, run 47013420294). These are the same five accesses
>   STATUS "Repository health" records since 11-23 (failing since at least 11-16), so it is not new. A fix is in
>   progress on branch `fix/access-audit-20261203`.
> - **Actions storage warning (90 % of 0.5 GB):** caused by the PRIVATE repo `brigade-test-task` (~7.7 GB of
>   artifacts), not this public repo. It is the operator's other project: nothing done.
> - **Next, by priority (PROPOSED 12-03, in answer to the operator's question "what do we have next in the priority
>   list?"; he leans to the kernel contributions but has not chosen the order. Corrected 2026-12-03 04:40 CET):**
>   1. CO-44 (kernel, closest to send: one focused round, then his sign-off);
>   2. CO-02 v2 (SCO reuse; v1 silent 5 weeks);
>   3. CO-27 for U32;
>   4. CO-43;
>   5. the D-4 log copy before ≈12-20;
>   6. Filelight, CO-11, CO-46 filings.
>
>   **The operator's design rule** for every fix: do not take away behaviour that works today; widening is a
>   separate change (memory `fixes-must-not-restrict-working-behaviour`).
>
> **UPDATE 2026-12-01, 05:10 local (supersedes everything below where they differ).**
> - **The Shure AONIC 50 is UNPAIRED (05:06).**
>   - **What happened:** U32 recurred after a Forget at 00:23. Pairing over BR/EDR failed three ways tonight: the GUI;
>     `bluetoothctl` with a BR/EDR-only discovery, twice (another client made the discovery interleaved, so the pair
>     went to LE); and `btmgmt pair -t 0`, which hung until its 45 s timeout.
>   - **Detail:** `docs/issues.md` U32, "Second occurrence".
>   - **Next to try, with the headset in pairing mode and on the operator's word:**
>     - read the 05:05 capture to see whether btmgmt sent Pair Device;
>     - run `btmgmt` interactively (`btmgmt`, then `pair -c 3 -t 0 <addr>`);
>     - or repeat the bluetoothctl route with every other Bluetooth client idle.
>   - **No BlueZ fix is written yet:** CO-27 has the approach.
> - **Done since 11-30:**
>   - the README brought in sync (CO-38 accepted, current direction of 12-01);
>   - the gvfs !369 revision review document (`reviews/2026-11-30T2344Z-gvfs-369-revision-review.md`);
>   - D-6: the flooding debug prints off, live and in the installed `bt-dyndbg`.
> - **Next, by the operator's list of 12-01:** gvfs !369 (his two decisions, then the push and the replies); CO-44's
>   focused round; U32 evidence on BlueZ #2700, then the CO-27 patch; Filelight; the D-4 log copy before about 12-20;
>   our own GitHub CI, red since 11-26 from evidence scripts sanitised into broken shell (a correctness fix).
>
> **UPDATE 2026-11-30 (supersedes everything below where they differ).**
> - **CO-38's kernel fix APPLIED, unchanged,** to bluetooth-next by Luiz Augusto von Dentz as `1ba14ad45de9`. It was
>   checked in the tree, with the same patch-id. Its BlueZ test (patchwork 15027599) is the maintainer's to apply now.
> - **U32 registered:** the Shure cannot be set up from GNOME Settings (an LE-only bond, no audio). It was set up with
>   `bluetoothctl`, BR/EDR only.
> - **D-6 decided by the operator 2026-12-01: switch off only the flooding debug prints, keep every other one**
>   (they may be needed for later bugs).
>   - **Done live 00:41:** the two `__hci_sched_sco` sites are off (189 → 187 enabled sites). `bin/bt-dyndbg`
>     suppressed `hci_sched_sco`, a name the 7.0 kernels no longer use; it now suppresses `__hci_sched_sco`
>     (`1ee73eb`).
>   - **Installed the same night, on the operator's word:** `/usr/local/sbin/bt-dyndbg` is now the repository's copy
>     (SHA-256 `2be13be5…`, mode 755). The only change is the new name. The next boot's `bt-dyndbg.service` keeps the
>     flood off. The old copy is kept in `tmp/log-volume-20261201/`.
>
> **UPDATE 2026-11-27, 05:00 UTC (supersedes everything below where they differ).**
> - **Upstream, read 04:15–04:50 UTC:** on both CO-38 patches only the CI bot has answered. The BlueZ test is
>   patchwork 15027599, and its 10 checks all passed (STATUS row). Filelight's Noble task is still Triaged. gvfs
>   master is unchanged since `cb179822b576`.
> - **The plan:** `reviews/2026-11-27T0345Z-plan-of-further-actions.md`, with its addendum
>   `reviews/2026-11-27T0500Z-plan-of-further-actions-addendum.md`. The addendum covers:
>   - CO-02 v2's shape;
>   - the bundle's open decisions D3, D6, C1 and C2;
>   - ready packages the plan missed;
>   - the D-4 log copy, before about 12-20;
>   - mSBC and CVSD counted apart.
> - **Done by 08:50 UTC, nothing sent:**
>   - **gvfs !369:** a local revision for the four review points, with reply drafts
>     (`contributions/X1-gvfs-cdda-readahead/revision-369-20261127/`). The force-push and the replies are the
>     operator's.
>   - **CO-44:** retested on the day's tips (`…/send-20261123/evidence/tips-20261127/`). The case goes from 0/3 to
>     3/3 everywhere, with no other change. The testing note's update is for its focused round, before the operator
>     signs.
>   - **The CO-25 acknowledgement: SENT 2026-11-27 20:29:02 +0100** by the operator, after three review rounds
>     (`<20261127193124.2627445-1-yaroslav.voytovych@gmail.com>`; on lore, body byte-identical; STATUS row). CO-44's
>     focused round is next.
>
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
>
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
> **NIGHT UPDATE (2026-11-23, about 22:30 UTC; it supersedes the lines below where they differ).**
> Nothing was sent.
> - **The operator's testing standard (2026-11-23):**
>   - a `Cc: stable` only after a build and all relevant tests on every affected line;
>   - the same suites on bluetooth-next and mainline;
>   - one image per sent patch;
>   - versions recorded per image;
>   - raw logs compressed and kept privately.
> - **Every upstream moved on 11-23:**
>   - bluetooth-next `5063a0717aa2`;
>   - mainline v7.4-rc4 `b6a9fa34ce41`;
>   - stable 7.3.6, 6.18.65, 6.12.119, 6.6.163, 6.1.193, 5.15.226, 5.10.275;
>   - BlueZ master `1608f8361`.
>
>   The earlier runs of 11-23 (on 7.3.5 … 6.1.192) stay as evidence for those tips.
> - **CO-38 and CO-44 on the current tips: done.**
>   - **Trees:** bluetooth-next, mainline and 7.3.6 down to 6.1.193; images base / +CO-38 only / +CO-44 only.
>   - **Suites:** the 10 testers our runs used. The upstream CI lists 11, so 6lowpan-tester is still to run on
>     all images; T-1 of the register.
>   - **Result:** each patch's own case fails 3/3 on base and passes 3/3 with it alone. In every tester, no
>     other case changes, and no kernel report differs.
>   - **Hangs**, the same case with and without each patch:
>     - 6.18, 6.12 and 6.6: l2cap "Ext-Flowctl Server - Accept 2 Close 1" (CO-35's hang);
>     - 6.12: iso "Broadcaster Receiver Defer Get BASE - Success" (BT-11).
>
>     A watchdog in `tmp/kernel-queue-20261123/run-tips.sh` stops them; `last-case.py --annotate` labels them.
>   - **Evidence:** `contributions/CO-38-read-adv-features-hidden-instances/send-20261123/evidence/tips-20261123/`
>     holds the per-image `.versions`, the raw-log SHA-256s, `compare-tips.txt` and `report-diff.txt`. The raw
>     logs are in private `backup/local-work`, `2026-11-23-test-runs/kernel-queue-runs.tar.zst`.
>   - **The patches** are regenerated on `5063a0717aa2` with unchanged patch-ids, and their testing notes cite
>     these results. The BlueZ tests are re-exported alone on `1608f8361`.
> - **Trailer decisions, after an evidence round of five outside reviewers**
>   (`reviews/2026-11-23T2200Z-three-decisions-evidence-findings-and-checks.md`):
>   - **CO-44:** `Fixes:` only, 4 of 5;
>   - **CO-43 1/3:** `Cc: stable`, 5 of 5, once its seven-line runs pass;
>   - **CO-26:** variant A, 5 of 5. `Fixes: b338d91703fa` was verified as the origin: `mesh_send_sync()` is born
>     there with the `err`/schedule path.
>
>   These are recommended; the operator confirms. The `MGMT_STATUS_BUSY` return stays out of CO-26.
> - **Running:** the btusb agent's job for CO-43 1/3 on all seven current stable tips.
>   - It started at 22:25 on the line "suites done (tips2, final)".
>   - Per line: tip and tip+1/3 with debug code; the kmemleak cases, the multi-URB case and the matrix (392 guest
>     runs); W=1, and a `CONFIG_PM=n` build; its tree compared with the real cherry-pick.
>   - Its work area is the machine-local `co43-series-20261123` folder.
>   - Its report decides the 1/3 tag.
> - **Found, to register (BT rows to add):** pre-existing on both base and patched:
>   - 6.1.193 KASAN use-after-free in `hci_connect_le_scan_cleanup` (iso-tester);
>   - 6.1.193 use-after-free in `sco_chan_del` (sco-tester);
>   - 6.1.193 lockdep `discov_off` (known);
>   - 6.12.119 iso recursive locking with the hang (BT-11).
>
>   Likely backport candidates: find the upstream fixes.
> - **Done 11-23 night:**
>   - **`docs/upstream-practice.md` filled:** about 65 verified entries, 7 contested, an unverified list, 4 dropped.
>   - **Register corrections:** S-4 (the backport form says nothing of the route); S-8 (rename precedents); K-3
>     (an ID backport can need new firmware); K-4; K-5 (an MGMT correction reverted from stable).
>   - **CO-22 mail:** a firmware sentence. Its 0x302 files have shipped since 2015, `23d13405`. `d54601f21faf`
>     cherry-picks clean on all seven tips.
>   - **BlueZ patches carry no `Signed-off-by`** (B-4).
>   - **Archive budgets:** raised to 24 and 30 GB (operator).
> - **Open:**
>   - **The reviewers** were asked about sending several submissions close together. netdev limits 15 patches
>     outstanding per tree; no Bluetooth rule is known. They were also asked whether netdev's rule (state
>     kernel modification or error injection used to reproduce) binds Bluetooth. If so, move the "debug-only
>     delay" and fault-injection clauses of CO-43 2/3, 3/3 and CO-26 into the body.
>   - **Reviewer 1:** the operator considers retiring it; it added no unique finding.
>   - **Local commits to export:** cache/linux branch `co43-series-20261123` (`scripts/export-local-work.py`).
>   - **Then:** the dry runs, after the operator's Signed-off-by.
>
> - **The machine** (STATUS, "The investigation machine"):
>   - Ubuntu `7.0.0-43` with the stock btusb and `bluetooth.ko`. No `updates/` module remains for
>     any kernel since 11-22, and ELL was removed from `/usr`.
>   - The trial label is `stock-fixed` from the next boot. Trial E3 #14 has been open since the
>     boot of 11-18 13:48. The reboot is the operator's.
>   - The running `bluetoothd` is CO-03's build.
> - **Upstream since 11-15** (STATUS, top paragraph of 2026-11-23):
>   - **Overtaken by others' applied fixes, not to be sent:**
>     - CO-04, CO-05 1/2, CO-06 and CO-14, by the maintainer's `1d7a52778858`;
>     - CO-12, by Cen Zhang's `d7e77168da`.
>   - **CO-26** stands alone: a failed add is still lost on the tip.
>   - **CO-35:** 7.3.y is queued by the stable team itself. The 6.18/6.12/6.6 backports need a
>     rebase onto three queued sibling patches.
>   - **CO-22** is still needed.
>   - Rule learned: check "applied or not" in the tree (`git merge-base --is-ancestor`), never in
>     patchwork's state alone.
> - **The send queue.** Two outside rounds agree on it: the five rankings of 11-22 and the five
>   reviews of 11-23 (`reviews/2026-11-23T0404Z-five-kernel-submissions-review-findings-and-checks.md`).
>   **Spacing (changed 2026-11-24, `docs/upstream-practice.md` R-6):** no upstream rule spaces independent
>   first postings, and same-day bursts by one author were applied. Our own convention is:
>   - one independent kernel thread per day, with its BlueZ test the same day;
>   - CO-22 may share CO-38's day;
>   - nothing waits for review of an unrelated thread.
>
>   Every body now says how its bug was found and reproduced, including the test-only kernel changes
>   (M-6). All paths are under `contributions/`:
>   1. **CO-38's kernel patch, alone**, with `Cc: stable`
>      (`CO-38-read-adv-features-hidden-instances/send-20261123/patch/`). Its BlueZ test, rewritten
>      small on 11-23 (`CO-38-read-adv-features-hidden-instances/send-20261123/bluez/`), goes the
>      same day.
>   2. **CO-44**, message trimmed, no `Cc: stable` after its precedent
>      (`CO-44-mgmt-timeout-reported-as-auth-failed/send-20261123/kernel/`, BlueZ test in
>      `CO-44-mgmt-timeout-reported-as-auth-failed/send-20261123/bluez/`).
>      **Tested on 11-23 (CO-38 and CO-44):** on bluetooth-next and on 7.3.5, 6.18.64, 6.12.118,
>      6.6.162 and 6.1.192 (`CO-38-read-adv-features-hidden-instances/send-20261123/RUNS-20261123.md`),
>      each new case fails 3/3 on base and passes 3/3 patched, and nothing else changes. Left for
>      both: the Signed-off-by, the send commands and the dry runs.
>   3. **Beside them, CO-22's stable request v4**
>      (`research-2026-11-01/qca-ids/refresh-20261123/`). Queues and builds are re-read on the send
>      day.
>   4. **The btusb series** (`CO-43-btusb-runtime-resume-failure/series-20261123/`), regenerated on
>      11-23:
>      - three patches on public `cf357cfc025e`, the leak fix first; the final code equals the old
>        order's;
>      - checkpatch clean, and W=1 builds pass at every step;
>      - 105 QEMU runs: each patch's case goes from failing on base to passing with the patch. The new
>        multi-URB test (a command plus 2 ACL packets) leaks 3 skbs on base and none with the series.
>        Nothing else changes, and no kernel report appears;
>      - testing notes in the patches; recipients in `recipients.txt`; the old packages are marked
>        SUPERSEDED.
>      Left: the operator's `Cc: stable` call on 1/3 and the send-day steps.
>   5. **CO-26** (`CO-05-mesh-adv-list-lock-i12/co26-send-20261123/`): regenerated alone on 11-23, with its
>      fault injection rerun on the tip (3 of 3 per kernel). Left: variant A (`Fixes:`) or B, the operator's
>      call, and the send-day steps.
>
>   No reviewer found a correctness defect in the five kernel diffs. What remains is tests,
>   messages and packaging.
> - **Work next, needing no decision:**
>   - ~~CO-38's BlueZ test rewrite and its run~~, ~~CO-44's testers on the tip~~, ~~the btusb series
>     and its new test~~: done 11-23;
>   - the dry runs (CO-38, CO-44, the btusb series) once the operator's Signed-off-by is in;
>   - ~~get_maintainer.pl for the btusb series~~: done 11-23 (`recipients.txt`);
>   - ~~CO-26~~: done 11-23;
>   - the CO-35 rebase.
> - **Open for the operator:**
>   - **Stable tags:** confirm the `Cc: stable` choices (CO-38 yes, CO-44 no, both as packaged on
>     11-23).
>   - **CO-44:** when its BlueZ test goes.
>   - **Laptop runs**, both touching the laptop's Bluetooth: the btusb series soak, and
>     `btmgmt add-adv` of instance 2 for CO-38.
>   - **The reboot.**
>   - **Earlier decision lists:** the incident's decisions D-1 to D-7 (the jail before any agent
>     work; D-4's log copy has a deadline of about four weeks from 11-21). The 11-02 review round's
>     D1–D14 also remain listed open.
>   - **CO-35:** whether to ask the stable team first.
>   - **Branches:** whether to delete the branches `research/contributions-upstream-check-20261122`
>     (ported to `main` as `e86a631`) and the whole-project review's branch.
> - **The day's records:**
>   - `reviews/2026-11-22T1240Z-kernel-contributions-readiness.md`, with its work log F-01 to F-48;
>   - `reviews/2026-11-22T1513Z-five-kernel-submissions-for-outside-review.md`, rebuilt by
>     `scripts/kernel-review-pack/build_top5.py`; the one to share with outside reviewers (the
>     11-14 twelve-item document is outdated);
>   - `reviews/2026-11-22T1519Z-contributions-upstream-check.md`;
>   - `reviews/2026-11-22T1526Z-first-submission-ranking-findings-and-checks.md`;
>   - `reviews/2026-11-23T0404Z-five-kernel-submissions-review-findings-and-checks.md`;
>   - `reviews/2026-11-23T0540Z-bluez-test-with-kernel-fix-practice.md`;
>   - `reviews/2026-11-23T0353Z-foundation-documents-review.md` and
>     `reviews/2026-11-23T1738Z-foundation-documents-recheck.md` (ported from the reviewer's branch),
>     with their checks in `reviews/2026-11-23T0800Z-foundation-documents-review-findings-and-checks.md`.
> - **CI:** `checks` is green. The access-audit workflow has been red on every push since at least
>   11-16 (STATUS, Repository health) and is not fixed.
> - **Carried forward from the 11-14 block:**
>   - CO-25's reply v4 is unsent;
>   - watch X1's MRs !368/!369, and each boot for BT-16;
>   - the headset-session laptop tests (CO-03, CO-19, CO-32, CO-08, CO-15, CO-17);
>   - CO-02 v2: its BlueZ tests must move into the candidate directory before its checks. v1 is at
>     26 days without a human reply, and the CI bot asked for a resend.


---

## 1. The bug, current best statement

> When the QCA9377 (`13d3:3503`) negotiates **transparent (mSBC / WBS)** SCO, `btusb` falls
> back to **USB alternate setting 1** — a **9-byte** isochronous endpoint — and sends each
> 27-byte SCO buffer as **three 9-byte packets** (`__fill_isoc_descriptor`; `len 27 mtu 9` is
> that split, ⚠️ not an overflow — `DR-02`). **The first HCI command observed after the
> stream starts gets no response** — `HCI_CMD_TIMEOUT` (2.0 s) after it, whether issued 34 ms
> or 9.65 s after link-up (`EX-043`); the named dying commands are `0x0406 Disconnect` and,
> in `EX-051`, `0x0c1a Write Scan Enable` — the opcode does not matter — and
> the controller then answers nothing, including USB control transfers. Only a **full
> power-off** recovers it. Reproduced under stock power management (`EX-043`).

Introducing commit, verified at five tags by the test-suite maintainer (08-24, received
09-18): **`517b693351a2`** — Trent Piepho, 2020-12-09, *"Bluetooth: btusb: Always fallback to
alt 1 for WBS"* — ancestor of v5.12, not v5.11. Its message assumes adapters without alt 6
work on alt 1; this part has alts 1–5 and no 6 (its descriptors are also in `dc16388d45ec`),
so the fallback *applies* to it — whether it is *compatible* is the question (`DR-04`).
**Control window is v5.8–v5.11 only** (below v5.8 alt 1 is reachable via `new_alts = sco_num`).

## 2. The signature — `n = 12`, four kernels, three peripherals, both configurations

```
0x0428 answered → evt 5 → "Looking for Alt no :6" → ":3" → len 27 mtu 9 (3×9-byte packets) → FIRST command observed → +2.0 s tx timeout
```

| exhibit | date | kernel | config | `len 27 mtu 9` | first cmd after link-up | setup→fault |
|---|---|---|---|---|---|---|
| `EX-033` | 08-22 | `-29` | modified | 835 | 36 ms | 2.076 s |
| `EX-036` | 08-25 | `-30` | modified | 87 | 279 ms (`0x0406`) | 2.152 s |
| `EX-037` | 09-01 | `-30` | modified | 680 | 39 ms | 2.151 s |
| `EX-038` | 09-13 | `-31` | modified | 682 | 35 ms | 2.191 s |
| `EX-040` | 09-13 | `-31` | modified | 1562¹ | 34 ms | 2.140 s |
| `EX-042` | 09-16 | `-31` | modified | 1595¹ | not recorded | 2.147 s |
| **`EX-043`** | **09-17** | `-31` | **original** | 910 | **9,650 ms** (`0x0406`) | **11.874 s** |
| **`EX-045`** | **09-22** | `-31` | **original** | 735 | (`0x0406`, reason `0x13`) | 2.018 s cmd→timeout |
| **`EX-047`** | **09-24** | `-31`² | **original** | 717 | (`0x0406`, reason `0x13`) | 2.053 s cmd→timeout |
| **`EX-051`** | **09-25** | `-31` | **original** | 1857¹ | (`0x0c1a` Write Scan Enable) | 3.672 s; 2.020 s cmd→timeout |
| **`EX-052`** | **09-25** | **`-34`** | **original** | 3605¹ | (`0x0406`, reason `0x13`) | 2.051 s cmd→timeout |
| **`EX-053`** | **09-26** | `-34` | **original** | 2432¹ | **7,331 ms** (`0x0406`, reason `0x13`); **Shure AONIC 50** | **9.421 s** |
| *survival* | 09-01 | `-30` | modified | **0** (8 × `len 90 mtu 9`, `EX-037`) | — | *lived* |

¹ window-scoped. ⚠️ **The "2.15 s interval" was an artefact of six fast teardowns** (first
command 34–279 ms after link-up); the invariant is *first command + `HCI_CMD_TIMEOUT`*,
and `EX-043` shows the stream itself running 9.65 s without harm until a command is sent.
Where the log names the dying command it is `0x0406 Disconnect, reason 0x13`, except
`EX-051`: `0x0c1a Write Scan Enable`, the first command after the stream started — so the
fault is not specific to Disconnect.

² self-built `bluetooth.ko` from `updates/` (srcversion `66D38200362CD82D3F68A9D`); signature unchanged.

## 3. Settled

- **`0x0428` IS answered** — a connection handle is allocated every time.
- **alt 1 is directly observed**, not inferred — `sysfs` `bAlternateSetting 1` +
  `wMaxPacketSize 0009`, read 5× during live wedges (`tools/bt-usbstate`).
- **The first HCI command observed after the stream starts gets no response** (`EX-043`):
  none in flight for 9.65 s; the first issued died. ⚠️ Whether that command *wedges* the
  controller or *discovers* one the stream already wedged is **not established** (`DR-03`).
- **The original configuration reproduces it** (`EX-043`, `autosusp=Y, power=auto`, live).
- **The wedge is below HCI** — USB control transfers (`GET_DESCRIPTOR`) return `-110`.
- **An rfkill cycle on a wedged controller** (operator, 09-24, `EX-048`): the power-off itself
  fails (`-110`), and on unblock two USB resets leave the device off the bus (`000`, hci0
  DOWN) — USB loss once more only *after* an intervention.
- **Every recovery tried on an already-wedged controller failed** (`EX-039`); the one reset
  issued *before* any timeout recovered it, and it failed again 132 s later (`EX-004`; "the one" is that incident's: `HISTORY.md` Phase 10, 08-10 to 08-11, also records an early reset that worked, so it was not the only one; corrected 2026-11-16).
  `hdev->reset` is NULL on the kernels run here — `13d3:3503` had no quirks entry ⚠️ **until
  `dc16388d45ec`** (master, 2026-08-07, for a BLE-scan fault; mainline v7.3-rc1; in stable 7.2.10 and
  6.18.56 since 2026-10-11, 6.12.113 since 2026-10-15, 6.6.160 since 2026-10-21 and 6.1.191, 5.15.224 and 5.10.273 since 2026-10-30; this said "in the release candidates of 2026-10-17" until 2026-11-16) — and that entry's setup/reset path was **untested here** (`DR-01`)
  until 2026-09-26. ✅ *Since then:* the setup half alone (E1) ran 58 links / 3 boots /
  2 headsets with 0 timeouts (`EX-058` carries the 58; `EX-056`'s 7 links are on boot `226965f1`, which `EX-058` also counts, and `EX-055` shows the setup loading, so the three are not summed); the exact entry (E3) ran 16 links /
  2 headsets with 0 timeouts (`EX-057`). **The missing entry is the cause**: on ROM firmware the
  first command after the stream dies; with the QCA firmware loaded it did not, in 74 links.
  The stable backport request went out 2026-10-02 (`docs/STATUS.md`).
- **`hci0` is never unregistered** (not the stage-2 shape).
- ⚠️ *Corrected 2026-09-26:* this line used to read "the CVSD controls survived (`mtu 17`,
  `EX-031`)". `EX-031` is **not** a CVSD control: it is a **transparent (wideband) link on
  alt 1** (`evt 5`, `len 27 mtu 9`) that ran ~17 min and survived — set up by **Enhanced**
  `0x043D`, while all twelve deaths used legacy `0x0428`. So entering alt 1 is not
  sufficient; which setup command the host chose may matter. The kernel uses `0x043D` only
  when the controller's supported-commands bitmap advertises it (`commands[29] & 0x08`) and no
  quirk forbids it; why it did on 08-18 (`-28`) and not on the boots that died is **not
  known**. ⚠️ Upstream's QCA ROME path (`dc16388d45ec`) sets
  `HCI_QUIRK_BROKEN_ENHANCED_SETUP_SYNC_CONN`, forcing `0x0428` for this device.

## 4. Not settled

- **Mechanism.** Correlation across 12 deaths / 2 survivals (§2's 09-01 link, and `EX-031`'s
  Enhanced-setup link, §3; "7" deaths when this was written, 09-18). *What the ROM firmware does wrong* with alt-1 traffic is unknown and is not claimed;
  the host-side remedy (load the firmware the entry provides) is validated, §3.
- **No controlled comparison.** Nobody has forced alt-1 with a sustained stream on demand,
  or blocked alt-1 and shown survival under identical use. The two survivals (§2 has the
  09-01 row; the other is `EX-031`'s Enhanced-setup link, §3) were the peripherals' choice,
  not an intervention.
- **What decides WBS-sustains vs falls-back-to-CVSD.** This is the whole difference between
  death and survival and is not understood.

## 5. ⚠️ RETRACTED — do not re-assert these

| claim | status |
|---|---|
| "`BT-1` *is* `0x0428` submitted and never answered" | **FALSE as a general claim** — answered in all 5 alt-1 instances (the count when this was written; §2 has 12 now). ⚠️ But `EX-006` (Phase 19) did record one genuinely unanswered, so "never answered" is wrong, and "always answered" is too |
| "alt probes, then silence" (`EX-033`/`036`) | **FALSE** — artefact of those exhibits' own grep; data was flowing |
| "the dying command is anonymous *by construction*" | **OVERSTATED** — anonymous to the printk, not the log |
| "patch `0002`'s guard has never fired" | **FALSE** — fired 4× (`EX-041`); came from grepping one boot |
| "`EX-038` boot id `c128a59a`" | **FALSE** — it is `f5de8066`; value copied forward |
| "`evt 5` = Synchronous Connection Complete" | **FALSE** — it is `HCI_NOTIFY_ENABLE_SCO_TRANSP` |
| "`0x0428` means CVSD" | **FALSE** — air mode comes from the `btusb_notify()` value |
| "autosuspend mitigation works (0/4 vs 3/4)" | **FALSE** — `EX-038` wedged under `autosusp=N`. The split is chronological **because `--tools-only` reverted the baseline on 08-19** (`R2-58`): every `autosusp=Y` row is before that deploy, every `autosusp=N` row after. Not a treatment effect — a deployment accident |
| "the 287-timeout denominator can't be re-derived" | **FALSE** — `evidence/baseline/baseline.tsv` reproduces it |
| "a reboot recovers a stage-1 controller and not a stage-2 one" (`EX-027`'s generalisation) | **WITHDRAWN** — `EX-034`: a hot reboot from stage 1 (after the recovery ladder) failed with the same `+86.9 s` signature, which is usbcore's retry schedule; `EX-028` (reboot vs power-off from the *same* stage-2 state) stands (`HISTORY.md`, Phase 29 addendum; registered here 2026-11-12) |
| "the recovery ladder destroyed nothing" (`EX-033`'s window) | **FALSE** — the reboot after it failed to enumerate (`EX-034`); "no USB-layer line followed" is evidence about the moment, not the device (same addendum) |
| "lore.kernel.org is unreachable" | **FALSE** — UA block fronting a JS challenge; a browser gets 200 |
| "the discovery stuck since 10-04 lasted until the reboot into `7.0.0-38` (10-11)" | **FALSE** — the operator's adapter power cycle ended it on 10-10: powered again 15:02:44.156, the next Start Discovery answered Success 24 ms later, and no `Status: Busy` in any capture from then to the 10-11 shutdown; the control, 05:10:31 the same day, is refused Busy (`docs/STATUS.md`, BT-9) |

## 6. The BlueZ patches — status: **APPLIED UPSTREAM 2026-09-21, RELEASED IN 5.88 (2026-11-05)**

**Both v1 patches are in BlueZ master, committed by the maintainer 2026-09-21T10:10-04:00 exactly
as sent: `a734b0605` (adapter), `0bed9886c` (a2dp).** Thirty-eight days from first crash to tree.
Every URL — kernel.org commits, lore, patchwork v1/v2, bot PRs — in the status table at the top
of `patches/bluez/README.md`. **Released in BlueZ 5.88** (tagged 2026-11-05), with every other
BlueZ commit of ours; none was in 5.87 (`results/bluez-5.88-release-check-2026-11-07/`).
⚠️ The v2 mails (22:47 CEST the same day) were sent 6.5 h *after* that, checked against a
month-old cached checkout instead of a fetched `origin/master` — redundant, bot said "does not
apply" for `0001`, all-PASS for `0002`. Lesson in code: `scripts/pre-send-check.sh` fetches and
reports ALREADY APPLIED before any mail. **Verified at kernel.org itself** (`ls-remote` tip
`17e624d1c`, both commits served with his `From:`). Sequence UTC: v1 09-19 18:44 → applied 09-21
14:10 → v2 20:47 → bot 22:42/23:20; **neither v2 arrived before the merge** — `0002` v2 "passed"
only because a pure insertion applies twice (PR #2559 would add the guard a second time, lines
2697 and 2702). **Decision 09-22: send nothing on the v2 threads**; watch their patchwork states
(14836499 / 14836500, both `new`). Patchwork's *superseded* on the v1 rows is automatic.
*Since:* the maintainer applied the a2dp v2 too, on 2026-10-07 (`d84171e6cd68`, the check twice
in a row), and A1 removed the duplicate (`b79d4a887`, 2026-10-19). Patchwork still shows both v2s
`new` (2026-10-28): it did not match the applied one.

Two NULL-deref fixes, built from the machine's own `5.72-0ubuntu5.5` + 31 Ubuntu patches,
running since 08-25. **Sent 2026-09-19 to `linux-bluetooth` as two mails (Message-IDs in
`patches/bluez/README.md`) after three independent reviews (09-18, 09-19 ×2).** Written to BlueZ's
*measured* conventions (`HACKING` + last 300 commits): ⚠️ **no `Signed-off-by` — BlueZ calls it
an error**; 50/72; subjects 49/46; checkpatch 0 errors under BlueZ's own config; `git am` 6/6.
**BlueZ takes patches by mail (`linux-bluetooth@vger.kernel.org`), never PRs; no bug report is
needed — the patch is the report.** `0002` has no `Fixes:` on purpose (pickaxe: a 2015 refactor).
**v2 of both sent 2026-09-21** (message-only: quoted code re-indented, two lines wrapped).
**The list's CI bot answered both v1 mails (09-19 22:05 and 22:10 as recorded, time zone not settled: no file in the repository holds the mailbox headers that would settle it. Two readings, both open: as UTC, 3 h 21 min and 3 h 26 min after the 18:44 UTC send; as the mailbox's own clock (CEST, like the operator's other times), 20:05 and 20:10 UTC, 81 and 86 minutes after it; `patches/bluez/README.md`; register §CB; corrected 2026-11-16):** every
build, smatch, scan-build, valgrind and distcheck PASS; CheckPatch the one known quoted-line
warning; **GitLint B3 — hard tabs in the quoted C of both messages — the only actionable item
(v2 with spaces: operator's call, CB-02)**; TestFunctional FAIL is the bot's own — the same two
`test_bap_unicast_set_transport_*` tests fail on 12 patches from 10 unrelated series since
09-17 (`scripts/patchwork-checks.sh --failed-functional 60`). No reply to the bot is owed.
Patchwork ids `14831546` / `14831547`, series 1169362 / 1169363.

- **`0002`** (a2dp `setup->stream`): **fired 4×** — 08-26, and 3× on 09-02. Four crashes
  prevented, not merely absent (`EX-041`). Strongest runtime evidence either patch has.
- **`0001`** (zero-length start-discovery reply): guard **never fired**. The 08-14 crash is
  reconstructed from the daemon log (`EX-041` ⚠️ block): Command Status `0x00` for the Start
  Discovery (`0x0023`, not service discovery) sent 2.05 s earlier, client list empty. Premise 5×.
- ⚠️ **Neither relates to `BT-1`.** The wedge has occurred **4×** with both installed.
- ⚠️ **A third crash exists, unrelated to these patches**: bad `free()` under
  `g_main_loop_run`, 09-08, at neither patched site. Cleared of being ours. **Do not fold it into
  this submission.** Its mechanism is a use-after-free in `a2dp_reconfig()`, reproduced on master
  under ASan. The fix is ready as CO-23, waiting for the operator's word (2026-10-29).

## 7. Operating constraints — non-negotiable

⚠️ **This section and §8 are the DURABLE copy.** They were once kept only outside the
repository, where a reclone, reinstall or moved directory would lose them. Working habits
stay outside; everything that is true regardless of who is working lives here, in git.

**Goal.** The endgame is an **upstream kernel patch**, not a local workaround. Three parallel
streams: evidence, workarounds, the real fix. Workarounds must never be mistaken for it.

- **The laptop is in daily use.** A dead controller costs its users. Never request long windows on
  spec; capture what is already open.
- **Never `install.sh --apply`** on the investigation machine — it arms `bt-hang-watchdog`,
  whose USB reset has **2 controlled demonstrations of driving an already-wedged controller
  off the USB bus until power is removed** (`EX-023`, the 2026-08-15 boot; a third case,
  `EX-026`, followed a reset this project did not issue; not permanent damage). Use
  `--tools-only` — and ⚠️ **run `bt-mode status` after any deploy.** Until 2026-09-16
  `--tools-only` reinstalled the two files `bt-mode experiment` moves aside, so the
  baseline was silently reverted on 08-19 and again on 09-01 while the stamp still read
  *experiment* (`R2-58`, `EX-042`). A 09-16 fix guarded 2 of 3 files; the 3rd reverted on
  09-18 and was caught in minutes; all 3 skip now. The stamp is not evidence, the files are.
- **Never lose code, tests or evidence.** Priority 1; keep clutter over any deletion.
- **Never force-push without a backup branch first.** A rewrite with a mistake deletes
  work, and mistakes are made all the time. Before any history rewrite: push the branch as
  it stands as `<branch>-backup-<YYYYMMDD>-<HHMMSS>-utc` to the separate remote, verify
  the remote has it, then rewrite, then push with `--force-with-lease` only. Set
  2026-10-11, when `ci/upstream-ci-local` was rebuilt so that patchwork mail headers (the
  relays' addresses) never entered its history; its backup is kept separately.
- **Evidence, decided 2026-10-11 by the operator.**
  - **What is committed** is the incident window: complete inside the window (every relevant source, no line filtered out, a margin before and after), and nothing outside it. GitHub space serves everyone, so no bulk history goes into git, in any repository.
  - **Evidence is never deleted,** fixed bugs included: a deletion does not shrink history, and a bug can return.
  - **Raw captures are never left to rotation.** `scripts/bt-trace-archive.py` keeps them all, compressed, in `archive/bt-trace/` (git-ignored, 20 GB budget since 10-29; the desktop captures in `archive/hci-capture/`, 25 GB since 11-13; never deletes). Windows are cut from there.
  - **Device addresses:**
    - real addresses are kept separately, never in this repository;
    - files here carry **pseudonyms** from a table kept separately: the manufacturer prefix is real, the rest random, one per device for good, with the statement that says so;
    - BSSIDs, key material (a raw capture carries link keys) and personal device names are never published.
  - **Why the address rule changed:** until 2026-10-11 no address went into any commit anywhere. That kept the T8 captures out of git altogether.
- **What upstream has already published is public (operator, 2026-10-13; written here 2026-10-21).**
  - **Never mask, elide, substitute or remove:**
    - mail addresses in sign-offs and trailers;
    - the addresses of maintainers, contributors and lists;
    - Message-IDs;
    - lore, patchwork and patchew links that contain addresses.

    They are mirrored and indexed worldwide, so hiding them protects no one and costs every
    reader the link.
  - **Privacy covers only what is not already public:** private correspondence and its
    addresses, personal device names, real device addresses (pseudonyms above), keys and
    BSSIDs, and mail-relay infrastructure in raw headers.
  - **Why this is written here:** the rule lived only in one maintainer's notes. On
    2026-10-20 and 10-21 that maintainer still removed a Message-ID from STATUS, patchwork
    links from outside reviews, and a reply's public recipient list, each time because
    `devtools/repo-scan` flagged them. The scan now accepts the tokens listed in
    `devtools/repo-scan-public-addresses`:
    - published addresses and whole Message-IDs, matched exactly;
    - `@host` only for mailing-list hosts.

    A first version also passed whole organisation domains and address suffixes. Outside
    reviewers found that within hours, and it was fixed with tests. When the scan refuses a
    published address, add it to the list. Never cut it from the text.
    - The maintainer's own address passes exactly, or as their own git send-email
      Message-ID; kernel.org addresses are listed one by one (both since 2026-10-21, after
      the second recheck).
    - A made-up address that an outside review quotes is nobody's published address. It
      goes into `devtools/repo-scan-quoted-examples` with the file that quotes it, and passes
      only there.
- **Nothing we write exists only on this disk (operator, 2026-10-11).** Whatever does not belong in this repository is kept separately, never only here.
  - **Pushed:** branches, worktrees, notes, and the commits made inside upstream checkouts under `cache/`. Those go as patch exports, never as the trees themselves (`scripts/export-local-work.py`, kept separately). `scripts/unpushed-survey.py` lists what is still local.
  - **Exceptions, kept local on purpose:**
    - **the raw capture archive** (`archive/`, 20 GB for bt-trace and 25 GB for the desktop captures). It is bulk, not windows, and GitHub space is not for it;
    - **upstream source trees**, which can be fetched again;
    - **build outputs and the bulk of `tmp/`**, which can be regenerated.
  - **The archive's one weakness** is that it lives on one laptop disk. A copy elsewhere (an external disk) is the operator's call.
- **Do not send the patches** until the operator says so.
- **An untreated window is the most valuable state there is.** Do not touch Bluetooth;
  `sysfs` reads are safe, anything through usbfs is not. ⚠️ **`bt-mode` writes
  `power/control` live** — check `bt-window` before any mode switch. `bt-state`, `bt-status`,
  `bt-incident` are probe-free since 09-18; `--probe` sends an HCI command and is an intervention.
- **Kernel findings are recorded on `main` as they are found** (operator's decision,
  2026-10-09; first: `EX-062`). From 2026-09-17 to 2026-10-09 the rule was the opposite —
  a kernel finding stayed off `main` until its patch could follow at once — so the work of
  that period was kept separately, on held branches (`kernel/mgmt-flush-status`, `diag/*`,
  `plan/*`, `postponed/*`, `review/*`). It comes back as
  **new commits that copy vetted files**, each naming its source branch and commit, never as a
  `git merge`: a merge would publish the branch history, which also holds
  material that is not project content. The held-branch machinery stays: `repo-save` still
  pushes held branches to the separate remote only, never to `origin` (tested;
  `scripts/prove-held-branch-guard.sh`).
- **Verify operator accounts against logs** — he asked not to be trusted. Find the record or
  label the claim.
- **Every claim ships with its extraction command and exact verbatim output**, plus exit
  status and whether it was redacted. A claim without a re-runnable derivation is not
  evidence. This is why `evidence/exhibits/` exists in the shape it does.
- **Write identifiers in full** — branch names, paths, boot ids. Never `…`, never a short
  form after first use. Five branches here differ only by a trailing UTC timestamp; eliding
  them makes them indistinguishable exactly when the difference matters. Short SHAs are fine.
- **Attribution is the operator's.** `repo-save` refuses a commit whose author or committer
  identity is missing or was assigned by the environment (a reinit reset a collaborator's git
  config on 09-18; caught by eye, now gated). Upstream sign-off is `Iaroslav Voitovych <yaroslav.voytovych@gmail.com>` — title case. ⚠️ The name and
  the email use *different* transliterations of the same Ukrainian name: Ukraine changed its
  Latin transliteration rules in 2011, after the gmail address was created, and the passport
  spelling followed the new rules. **The mismatch is correct; do not "fix" either to match the
  other** — both have already been "corrected" once by a well-meaning reader.
- **`BT-1`…`BT-4` are this project's own invented labels** — they exist in no kernel, BlueZ
  or external convention. The register (`docs/issues.md`) keeps them; that is what issue ids
  are for. ⚠️ Anything a stranger may read names the fault **plainly**, and may carry the
  label only as a parenthetical search handle — `(BT-1)` — for someone who followed the repo
  link. `docs/bug-report.md`, the only file that leaves on its own, carries **none**.
  Gated in `tests/run-tests`. A maintainer owes us nothing; invented tokens tax them and buy
  them nothing.
- **If access to something is blocked, diagnose it and ask** — never ship "I could not
  access X" inside the operator's deliverable. A 403 from one client is not proof of
  unreachability: check whether it is a refused tunnel, a status from a server that did
  answer, or a UA block fronting a challenge (this exact case cost a false caveat about
  `lore.kernel.org` nearly reaching a patch submission).

## 8. Method rules that were paid for

- **A zero from a capped scan is not a result.** Every zero needs a positive control.
  Broken twice, most recently `EX-041`.
- **"Verified standalone" by a hand-picked subset is not verification.** Run the block that
  changed, and read the verdict that runs on push (`R2-100`: red for 3 weeks, unread).
- **Let the datastore filter.** `journalctl _COMM=bluetoothd …` takes 30 s where a bare
  `journalctl … | grep` never finished; the scan too slow and the scan too narrow are one mistake.
- **A number in a summary is a claim** and inherits its filter's assumptions (`8 daemon
  crashes` was true of the machine, false of Bluetooth). **Present ≠ complete** — 9 of 21
  archives were prefixes reading as complete.
- **Extract the repeated question into a tool**, not the repeated command; one script
  replaced 226 recurring pipelines. If a question recurs and no tool answers it, that is the bug.
- **Check whether the tool already does the step you are prefixing.** `git add -A` was typed
  before `repo-save` for weeks; `repo-save` had always staged on its own.
- **The tools we forget, and what forgetting cost.** The full list is `docs/tooling-index.md`;
  these were the ones skipped when they existed:
  - `scripts/copy-tree.sh` for any copy with a flag (`cp -a`/`-p`/`-r`): forgotten 10-10,
    three times.
  - `scripts/pre-send-check.sh` before any BlueZ mail (fetches today's master): BlueZ v2 went
    out 6.5 h after v1 had been applied, 09-21.
  - `scripts/mail-lint.sh` on every mail: the 10-10 stable note had three lines of 73-76
    columns, found by a reviewer, not by us.
  - `scripts/get-maintainers.sh` plus the previous mail's Cc: the 10-10 stable mails nearly
    went to Luiz's sign-off address instead of his MAINTAINERS one.
  - `scripts/stable-queue-check.sh <short stem>` with a positive control, and
    `scripts/series-backport-check.sh <tag>` (tags, not branch names).
  - `scripts/patchwork-checks.sh` and `tmp/bt9-repro/ratatoskr-scan.py` (the second is a
    machine-local script under git-ignored `tmp/`, not in a clone). lore refused fetchers
    earlier (403); on 2026-10-18 it answered a plain non-browser user agent with an Atom feed
    (`curl -A "qca9377-bt-hang/check" "https://lore.kernel.org/linux-bluetooth/?q=s:transport_cb&x=A"`
    → `200 application/atom+xml`).
  - `devtools/save <msgfile>` then `devtools/ci --wait <sha>`; `scripts/stop-own-process.sh`.
- **Run the receiving project's CI before sending, on base and on base plus ours.** The 10-10
  BT-9 sends drew three red bot marks, none of them ours
  ([`ci-bot-2026-10-10.md`](patches/kernel/bt9-stable/results/ci-bot-2026-10-10.md)):
  smatch's VLA at upstream `btdev.c:479`, a TestFunctional pairing timeout that failed the
  same way on an unrelated patch, and the kernel bot's apply step on a stable backport. We
  were clean by scope, not by checking. A lone local run only repeats the bot's noise; the
  difference against the base is what tells ours from theirs. A failure that is theirs is a
  candidate fix of its own, once we know it is not already reported. (The pairing timeout
  was: Pauli Virtanen's patchwork 14879847 of 10-10 fixes it; found 2026-10-18.)
- **Trim output inside the script, never with a pipe.** Quiet on success, everything on
  failure — a summary that hides a gate failure is worse than the noise it saved.
- **Separate what the operator DID from how the controller RESPONDED** (Phase 14). The
  reproductions were never a controlled procedure; every trigger attribution is an inference
  read backwards out of logs. Response measurements survive that; trigger claims do not.
- **A flag is not one behaviour** (Phase 17): `BTUSB_QCA_ROME` installs six things, so an
  A/B toggling it isolates none. Check what a switch carries before designing around it.
- **One observation is an anecdote — build the tool that checks the corpus** (Phase 25):
  `bt-stage2` turned one boot into 22, and the answer changed shape.

## 8a. The test suite — rules the maintainer paid for (owner: the test-suite maintainer)

*Written 2026-09-24, replacing the reservation; updated 2026-10-17. Each rule cost something; the instance
that taught it and what it cost are in
[`lessons/2026-08-22T1101Z-test-suite-maintainer.md`](lessons/2026-08-22T1101Z-test-suite-maintainer.md)
and [`lessons/2026-08-27T1200Z-test-suite-maintainer.md`](lessons/2026-08-27T1200Z-test-suite-maintainer.md).
These two files hold the instances up to 2026-08-27; the instances of rules added after that
date are not in them (corrected 2026-11-16, as the review of 11-15 found).*

- **A new check must be observed to fail.** Write it, break what it guards, watch it go
  red, restore. Checks that *could not* fail keep reaching this suite green. The seventh
  was `rg … || true`, where a missing binary made a negative search read as a clean one;
  the eighth (2026-09-24) was in the check policing this very rule — a drift guard that
  matched its stem in a *comment*, so the code could drift and it stayed green. Strip
  comments before asserting on source. `devtools/mutate` found more on 2026-09-29.
- **A step that passes when it skips must say why, where someone reads it.** CI's system
  round trip, the only test of `install.sh`'s apply branch on a real system, printed
  "skipped" and passed on every run until 2026-10-16: it asked `systemctl
  is-system-running`, which exits non-zero for `degraded` as well, and a CI VM is
  commonly degraded. Ask for exactly what is needed (systemd as PID 1), print the state
  that was seen, and read a green step's log the first time it goes green.
- **State the premise in code, not in a comment.** An assertion that says "this host has a
  readable journal" and never asks has two meanings and tests one. On a journal-less host
  it accepted `bt1_status=not_observed` — *"we looked and BT-1 did not happen"* — for a
  trial where looking was impossible, on every run and every CI run since the classifier
  was written. It then derived the premise from the host, so a bare host checked one
  answer and the laptop the other; since 2026-09-29 the journal is an input — readable
  in one test, absent and unreadable in another — and both answers run on every host.
- **`ENUMERATED == 0` is a refusal; `CHECKED == 0` is a result.** The same defect, in the
  producer: `journalctl` **exits 0** with no journal files at all, so a checked exit status
  said "read succeeded" and a numeric zero became a clean survival. Exit 0 is not evidence
  that there was anything to read.
- **A bounded search that reports absence is reporting its bound.** Twice a `--depth 50`
  clone answered a question about history: once `unknown revision` read as "no such
  commit", once 141 commits read as the total where the full clone has 401. Put the bound
  in the same sentence as the number, or widen it before answering.
- **A red suite is also a claim about the machine.** Five sanitiser assertions failed with
  "a raw UUID survived verification"; the leak was mawk 1.3.4 mishandling ERE intervals on
  groups, not the sanitiser. Gate assertions that need a capability on a probe for it — and
  verify the gate **both ways**: it runs where the capability exists, and where it does not
  the refusal itself is asserted, because a refusal that still wrote output is the
  dangerous outcome and a silent skip would never see it.
- **Tests never touch the real evidence tree.** Everything reads through a seam
  (`BT_JOURNAL_FIXTURE`, `BT_COREDUMP_FIXTURE`, `BT_CAPTURE_SOURCE`, `BT_SNAPSHOT_DIR`,
  `BT_DESTDIR`), and fixtures carry placeholders (`AA:BB:CC:…`, `192.0.2.x`,
  `example.com`) — never real-but-shortened data. `bt-trial` writes in two places, so two
  variables guard it: `BT_REPO` (its `results.tsv`) and `BT_EVIDENCE_REPO` (the incident
  `bt-incident` collects on a failed trial). Every call goes through a wrapper that sets
  both, a check requires that of each wrapper, and `BT_EVIDENCE_REPO` points at the
  declared machine for the whole run (tests/README.md, rule 4). The seam is complete **as
  measured**, not as believed: every machine tool answers from a tripwire unless a test
  declares it, `/proc`, `/sys` and the install paths resolve to a declared machine for the
  whole run (empty, but for a fixture `/proc`), nothing the run starts may outlive it, and
  CI runs the suite in `devtools/sandbox`'s decoy world, which fails on any call, read or
  write that reaches the real machine (tests/README.md, rule 5).
- **A stub that answers with silence is not the real neighbour.** The suite's PATH guard
  answers every name `install.sh` installs with a recording stub that prints nothing, so no
  test ever ran a tool beside the project's own tools it calls where they are installed.
  `bt-trial`'s close calls `bt-state` and `bt-mark`, and the real `bt-state` reads the
  whole boot's kernel journal with no budget: it sat ahead of the results row, and with the
  real tools on the PATH the slow-journal close was killed with no row written (rc=124,
  2026-10-16). Where a tool calls a sibling "if installed", run it once with the real
  sibling, in `install.sh`'s layout.
- **A deploy is an upgrade.** A fresh-install round trip cannot see what an upgrade does.
  `install.sh` took the project's own older copies for foreign files (15 of them on the
  investigation machine) and kept them for an uninstall to put back. Rehearse the
  transition that will actually happen: the installed version and its state (a trial open,
  the mode), the new deploy, the shutdown that runs the new code over the old state, and
  back (`tests/system-upgrade`, CI).
- **A section stands alone.** The suite runs its sections in parallel workers, each with a
  fresh setup, so a section reads only that setup. Shared fixtures go there; a section that
  reads another's definitions says so (`# PARALLEL: runs after "<heading>"`). Established by
  running each section alone and comparing the two modes check by check (2026-10-18;
  tests/README.md, rule 9). The instruments measure the parallel run; CI keeps one serial
  run, the one that shows a section breaking a later one.
- **Rehearse with the stimulus present.** The rehearsal's trial saw no SCO setup and had no
  captures, so the close's slowest step never ran in it: a `btmon` decode of every capture,
  ahead of the row, with no budget (2026-10-18). A close is tested with what a real trial
  leaves: a call in the kernel journal, captures on disk.
- **Ids on `main` are `main`'s.** `main` takes work as new commits, so a test-branch
  commit's id is not on `main` even when its change is. Say where an id is: `main`'s own
  id for what is on `main`, or the branch, by name, that holds it.
- **A leak is only visible where the mock and the world disagree.** For weeks the suite
  called the real `journalctl`, `systemctl`, `logger` and `lsmod` — 312 calls a run — and
  every one passed, because on a bare host and in CI the real machine answered *nothing*,
  which is exactly what an empty fixture returns. On the laptop the same calls read its
  real journal and wrote 20 fake trial lines into it. A check that the suite is hermetic
  has to run in a world that answers differently from every fixture, and has to prove on
  itself that it would catch a leak.
- **The suite must not run in the live tree.** It drives actuators, so it refuses while a
  trial is open — on 2026-08-14 a coverage run closed a live two-hour trial and wrote a
  results row fabricated by stubs. Run it from a separate worktree there; and when a tool
  drops to its read-only validators, make it **say so**, because believing the suite ran is
  worse than knowing it did not.
- **Sampling one convention does not license the next one.** `Fixes:` usage was *measured*
  across 400 upstream commits; the sign-off convention beside it was *assumed*, and was
  wrong — that project's own `HACKING` calls the trailer an error.
- **A converging measurement is not proof the anchor is right.** Two instances agreeing to
  76 ms was read as confirmation; a third showed the anchor was only *less* wrong. Agreement
  bounds noise, never systematic error.
- **An ahead-count is not a relationship.** The push gate says how many commits the local
  branch has that the remote lacks, never whether the remote's are contained in yours. Two
  incidents, opposite correct answers. Compare tips.

## 9. Open threads

1. ✅ **Closed 10-03: `docs/bug-report.md` is a historical pre-fix draft, labelled as such.**
   The kernel-side report it prepared was overtaken: the cause is the missing entry, fixed
   upstream by `dc16388d45ec`; what went out instead is the stable backport request (10-02).
   As written 09-18: rewritten around `EX-037`–`EX-043`; it leaves only with a kernel patch.
2. Six tasks delegated to the test-suite maintainer (named "Test Branch Maintainer" before 2026-11-16; source review, instrumented `btusb`
   logging of the chosen `new_alts`, bug-report audit, `BL-09`, `bt-crash` tests, device
   survey). **State 2026-10-19** (their handoff, `comms/2026-10-19T0504Z-from-test-suite-maintainer-to-main-branch-maintainer.md` §10.5): the source
   review, `BL-09` and the `bt-crash` tests are done; the bug-report audit is moot (item 1); the
   `new_alts` logging was never built and is dropped unless KR1's evaluation needs it; the device
   survey had no record of its scope on either side, and **the operator dropped it** the same
   day, accepting the four recommendations (`comms/2026-10-19T0601Z-from-test-suite-maintainer-to-main-branch-maintainer.md`; corrected 2026-11-16).
3. `bt-trial` does not record which `bluetoothd` is running, so pre- and post-patch trials
   pool under identical labels. Fix changes the results-file fingerprint — operator's call.
4. ⚠️ **CI was red again on every push from 2026-09-26 to 10-02 — thirty runs** — for the
   same reason as before with a new twist: the suite refuses while a trial is open, a trial was
   open throughout E1/E3, so nothing ran locally, and `devtools/save` printed "CI will run it
   on push" thirty times. Four invariants, all in that week's code: two `| grep -q` pipelines
   (`backport-check.sh`, `bt-trial`), a `tx timeout` spelling in `sco-ledger.sh`, four `bt-trial`
   calls outside `trial()` in the suite, and **one real defect**: `journalctl --grep` exits 1
   when nothing matched (systemd 255), which the new closer read as an unreadable journal —
   every clean trial would have closed `unknown` once the 09-28 tool was installed. Fixed
   10-03 (`fix/ci-invariants-2026-10-03`, green on CI, merged); `scripts/prove-trial-nomatch.sh`
   carries the proof for open-trial days. The coverage exclusions had rotted too, behind the
   red step. Lesson: a red badge nobody reads is the same as no CI; `devtools/ci` after every
   push on days the suite cannot run here.
   **The first episode:** red from `d70cb2e` (09-01) to `3cf4dd6` (09-14) and nothing
   read it — `devtools/save` printed "CI will run it on push" twelve times. Two invariants
   of this side's own (`R2-100`) never passed anywhere; fixed 09-16. **Green confirmed** on
   `456daba`, `00138a7`, `2839ecc`, `f6173a8`, `573fb68`. `devtools/ci` reads a verdict on
   the machine and `devtools/status` shows it (`R2-105`). Still owed: one read of the 18
   red runs for anything else that went red meanwhile.
5. **Decided 2026-09-16 — return to the original configuration.** The baseline was
   reverted by deploy on 08-19 (`R2-58`); trials 6–13 and `EX-033`–`EX-042` ran under
   `autosusp=N,power=on` with an *experiment* stamp. That is **runtime configuration of
   unchanged code** (a module parameter and a sysfs write — verified, `EX-042`), so the
   evidence collected under it **stands and is kept**, labelled by the treatment string each
   exhibit already carries — *modified configuration*, not "mitigated". **`bt-mode
   experiment` run 2026-09-17 13:40**, after the 11 h 12 m window closed by power-off:
   `bt-mode status` shows stamp and files agreeing (`autosusp=Y`, `power=auto`, both
   overrides `disabled`); `bt-dyndbg status` shows 166 sites still on — the service alone
   carries the alt-1 evidence lines (also verified on boot `e9399c8c`). **Delivered 09-22:
   `EX-045`**, the eighth death, original configuration, 735 alt-1 packets, `0x0406` dies —
   recorded from journal and sysfs only, 8.5 h into an untreated window still open at 00:21
   on 09-23. ⚠️ **While that window is open, nothing touches Bluetooth** — the kernel-patch
   runtime test (§9.9) waits for the operator's power-off.
6. ✅ **Done 09-26 → 10-01: E1 (setup only) and E3 (the exact entry) ran, 0 timeouts in 74
   links; the stable request followed (§3, `docs/STATUS.md`).** As it was planned:
   **The next experiment is a kernel, not more logging (deep review 2026-09-20).** Every
   reproduction ran on a kernel that treated `13d3:3503` as generic; `dc16388d45ec` gives it
   `BTUSB_QCA_ROME`, which installs *both* QCA firmware setup and a reset-on-timeout callback.
   Those must be separated ("Build B": setup on, automatic reset off) or a failure and its
   treatment land in one trial. Ladder: A baseline on one fixed tree → B setup only → E setup
   on, alt-1 blocked for this ID → D as upstream. **A kernel build on the laptop —
   the operator's decision.** Kernel version alone no longer predicts behaviour (backports):
   check the running `btusb` for the entry (`tools/bt-verify-kernel-mechanism`), never the version.
7. **BlueZ — CLOSED: both applied upstream 2026-09-21 (§6).** The v2 mails of 22:47 CEST were
   moot; **no reply is sent** — watch the v2 patchwork states instead (*since:* the a2dp v2 was
   applied as well on 10-07, `d84171e6cd68`, and its duplicate check removed by A1, `b79d4a887`,
   10-19; the adapter v2 is still `new`, checked 2026-10-28). Never again send without
   `scripts/pre-send-check.sh` against a fetched `origin/master`. How the v2 came about:
   the bot's only actionable finding is hard tabs in the quoted C
   of both commit messages. A v2 with spaces clears GitLint and changes no code; a v2 for a
   linter before a maintainer has replied may read as noise. Operator's decision *(history: the
   v2 was then sent on 2026-09-21 at 22:47 CEST, as the start of this item says; the next two
   sentences describe the state before that, corrected 2026-11-16)*. **v2 is
   prepared in `patches/bluez/v2/`** (`scripts/build-v2.sh`, diff byte-identical to v1):
   gitlint 0, checkpatch 0/0, `git am` 6/6; `BT_PATCH_DIR=patches/bluez/v2 scripts/build-mails.sh`
   lays changelog, note, diffstat. Two separate mails as before, on his word only.
   **The workflow, measured 09-21 (`reviews/2026-09-21T0900Z-bluez-ci-workflow-as-practised.md`), not assumed:** the GitHub
   PRs (#2554/#2555) are the bot's CI vehicle — 0 of 1073 ever merged, "only for CI and
   testing purposes" in the maintainers' own bot text; **never comment, push or open a PR
   there.** A v2 is a new patchwork series id and so a **new PR by the maintainers' design**
   (`sync_patchwork.py`: "a resent series comes with a new series id") — that is correct, not
   a discourtesy. Lint is advisory: 25 of 63 accepted series carried a CheckPatch/GitLint
   fail/warning when applied, the maintainer's own included; Rule 2 of
   `doc/maintainer-guidelines.rst` exempts verbatim logs from the line limit. A v2 by mail is
   the contributor's outlet for a bot finding and is within practice either way.

8. **Kernel submission workflow measured 2026-09-22 (`reviews/2026-09-22T1700Z-kernel-bluetooth-workflow-as-practised.md`), before any
   kernel patch is tested or sent.** Route: mail to `linux-bluetooth`, both maintainers on Cc,
   `Signed-off-by` required, `Fixes:` normal (173/300), `Cc: stable` on mainline-bound fixes
   (61/300; never to the stable list directly — Greg KH's form letter). Same bot, kernel check
   set; **acceptance is silent** (patchwork-bot "applied"), 53 % of accepted series had a bot
   fail/warning, 33 % a tester fail, only `VerifyFixes` is never failed; 39 % were v2+. ⚠️
   **Sashiko** (the Linux Foundation's automated reviewer) reviews every list submission and the maintainer
   quotes it — so the external review before sending is the right rehearsal. Rebase against
   **both** `bluetooth/master` and `bluetooth-next/master` on send day. Tips fetched into
   `cache/linux` (`bluetooth-next`, `bluetooth`, `stable`, mainline remotes) — refresh with
   `git fetch` before any claim about them; they move daily.

9. ✅ **Closed: the patch ran here 09-24 with no regression and was applied upstream 09-29
   (`86ef0f58bdec`).** The record below is kept as written.
   **Kernel-patch runtime test — prepared 09-23, waits for a closed window and the operator.**
   `bluetooth.ko` for the running `7.0.0-31-generic` is built from **Ubuntu's own source**
   (v7.0 + the `linux-hwe-7.0_7.0.0-31.31~24.04.1` diff, which touches `mgmt.c` and nine other
   Bluetooth files — vanilla would have been wrong), unpatched and patched, vermagic matching,
   under `tmp/runtime/` (rebuild: `BT_KSRC=cache/ubuntu-7.0.0-31 scripts/build-bluetooth-module.sh`).
   Secure Boot off, `sig_enforce=N`. The patched daemon runs from `/usr/local` via drop-in
   `20-patched-bluetoothd.conf`; the stock package binary is intact (`dpkg -V bluez` clean), so
   "stock daemon" = disable that drop-in. Runbook: `scripts/runtime-mgmt-test.sh` — refuses
   while `bt-window` is open or a trial is open; `trigger` captures the management channel
   around a power cycle (it power-cycles the adapter; the two daemon verbs restart `bluetoothd`).
   *(Updated 11-16: `load`/`restore`, which swapped the module, are refused by the code with
   exit 2 and the swap code is removed from the script (it stays in git history); the guard
   refuses when `bt-window` or `bt-trial` is missing or unintelligible; see the warning below.)*
   ⚠️ **Attempted 2026-09-23 01:08–01:20 and it wedged the controller (`EX-046`)**: the first
   `btusb` unload/re-probe, still on the STOCK module, ended with HCI Reset `0x0c03` timing out
   (`-110`) and hci0 registered with an all-zero address, DOWN; two further re-probes the same.
   No SCO involved — **a driver reload on a healthy controller is itself fatal on this part**
   (no firmware-setup path without `BTUSB_QCA_ROME`), which is also why every reset/rebind
   recovery in the record failed. `bt-window` does not see this state (no tx-timeout line).
   Consequences: (a) **never swap `bluetooth.ko` on a live system here** — the swap tooling
   stays for the record, `load`/`restore` are refused by the code (exit 2) and must not be made to run; (b) the runtime test needs the
   patched module in place **before the first probe**: `/lib/modules/$(uname -r)/updates/`
   + `depmod` + a cold boot, reverted by deleting that file + `depmod` + reboot — the
   operator's decision; (c) the machine needs a power-off to recover, again. Getting the swap
   to unload at all took four fixes in the runbook: D-Bus re-activation of `bluetoothd`
   (mask for the swap), socket holders that re-load modules on the spot (WirePlumber,
   ModemManager, this project's `bt-capture`/`bt-trace`), dependency order, and a
   `lsmod | grep -q` under pipefail that skipped loaded modules.
   **For the test-suite maintainer (§8a):** with no trial open the suite ran locally for the
   first time in weeks and two invariants failed **only on this machine**, both green in CI:
   `bt-capture`'s "no monitor socket" test opened a real socket as root with `bluetooth.ko`
   loaded (now run under `unshare -Ur`, which drops `CAP_NET_RAW` for root too — same refusal
   on every host), and `bt-actions` read the machine's real btsnoop captures in its second pass
   and added 10 MGMT rows to a 46-line fixture — `btmon` aborted on one of those captures on
   the way, a `BT-4` instance (the test now points `BT_TRACE_DIR` at a directory that does
   not exist, and the suite declares `BT_HEALTH_DIR` for the whole run). Both fixed in the
   suite with the reason beside them; `BRIEF §8a` remains his.
   **State 2026-09-23 after the power cycle:** controller healthy, all boots archived complete.
   **Three independent external reviews** of the held patch (details on the held branch only,
   `patches/kernel/README.md` ER1–ER3): all say the one-line diff is correct and should go in;
   message corrected twice, diff unchanged; regenerated with `format-patch --base` on
   `bluetooth-next`; in-tree checkpatch `--strict` 0/0/0, `W=1 -Werror` clean, sparse 0 new
   (`scripts/kernel-preflight.sh`; ⚠️ Ubuntu's sparse 0.6.4 is silently skipped by 7.x — a
   current one is built in `cache/sparse`, and the script refuses without a CHECK line).
   **Operator approved the runtime test via `updates/` + cold boot on 2026-09-23.** Removal
   (`0x11`) is not tested on hardware: it needs a `btusb` unbind, which wedges this part (`EX-046`).
   ✅ **REMOVED again 2026-09-24 ~05:40 (`scripts/module-updates.sh remove`)** for the stock
   control run: boots from then on load the STOCK `bluetooth.ko`; check with
   `scripts/module-updates.sh status`. History of the install:
   ⚠️ **INSTALLED 2026-09-24 00:5x: `/lib/modules/7.0.0-31-generic/updates/bluetooth.ko`**
   (patched, Ubuntu source, srcversion `66D38200362CD82D3F68A9D`, sha256 `815e73781b0e15cf2b0c9a2697ab8c4aa37dc75f035d81e181808c2ee1b90b72`, the file
   `tmp/runtime/bluetooth-patched.ko`, read 2026-11-22),
   `depmod -a` done; not in the initramfs, so it loads from the first boot after. Checked first:
   `scripts/check-modversions.sh` — all 9 dependants (btusb, btintel, btbcm, btrtl, btmtk,
   btqca, rfcomm, bnep, hidp) accept its CRCs, 0 mismatches. **Every trial and exhibit from
   that boot on runs the PATCHED `bluetooth.ko`** — `bt-trial` labelled them `build=stock`
   when no other build is named (§9.3; per the header of `tools/bt-trial`, `build=stock` names the
   kernel and nothing else; qualified here 2026-11-16); read the boot's srcversion, not the label. **Undo:** `rm` that file, `depmod -a
   7.0.0-31-generic`, reboot. What the runtime check looks for, and its results: the held
   branch only. **Runtime result 2026-09-24 (01:19–03:39, operator's heavy use, dozens of
   power cycles, pairing, 2 h of audio): no regression**; the ninth alt-1 death (`EX-047`)
   happened on this build, unchanged in signature. ⚠️ **Publication slip, 09-22→09-24:**
   earlier revisions of this section, HISTORY and the runbook header described the held
   finding's test case on public `main`. Neutralised on 09-24; the text remains in git history
   (removal would need a force-push — the operator's call). The closing move is to send the patch.
10. **The fixture seam does not cover the machine tools, and the suite's cost says so**
    (test-suite maintainer, 09-24). Profiled: the suite is **~60 s here**, ~70 % of it
    process creation (24,603 processes, ~30 per invariant), only ~5.5 s idle — but per run
    it still reaches the **real** `journalctl` (42×, including an unbounded `-k -b 0
    --grep`), `systemctl is-active` (106×) and `bluetoothctl devices Connected` (each
    behind `timeout 8`). Those are instant on a journal-less container and expensive on the
    machine — worst exactly when the controller is wedged — so runtime there scales with
    uptime, not with the tests. `.github/workflows/checks.yml:8` said *"the suite is
    ~2 s and hermetic"* until 2026-09-29; the file's header now says only that it is hermetic,
    measured in the decoy world, and quotes the old line as superseded (corrected 2026-11-16:
    this text said the header "says about a minute", which it does not). Also: the five gates that each re-run the whole suite then cost
    **6 min 53 s** here, and four concurrent runs finish in 68 s, so the split (`UT-12`)
    buys ~3×. **Done 2026-09-29 for the machine half:** every tool in
    `tests/machine-tools` answers from a tripwire for the whole run, `/proc`, `/sys` and the
    install paths resolve to a declared empty machine, and an invariant fails on any call
    that reached the machine — 274 did on the first run; none now. `devtools/sandbox`
    measured the rest (312 calls, 12 machine-dependent verdicts) and CI runs the suite in its
    decoy world on every push (tests/README.md, rule 5). **Still open:** the gates that each
    re-run the suite (seven in CI's check job on 2026-10-17, an eighth in the audit job of
    the test-suite branch; since 2026-10-18 the workflow is split into jobs, nine on 2026-11-16,
    and its header now says "NINE JOBS", corrected 2026-11-16), and the split.
11. **Trial evidence must not depend on the shutdown (operator, 2026-10-21).**
    **Trial rows were lost at four stops:**
    - trial 15 (09-30): the close stopped inside the SCO decode;
    - E3 #1 on `-34` (10-11), a normal shutdown: the installed closer reads and decodes
      before it writes the row;
    - two abrupt stops with no shutdown sequence: 10-13 20:26, and 10-19 21:52 in the
      middle of a call (STATUS).

    **The operator's direction:** make the shutdown step short. Copy raw evidence without
    processing it, and process it after the reboot or in the next session. To think through
    before any code:
    - **Two failure modes, two remedies.**
      - A slow close at a normal shutdown is what `main`'s fix shortens: the row first,
        about 21 s. It is not deployed.
      - A forced power-off runs no ExecStop at all. Nothing done at shutdown helps there;
        only what is already on disk counts.
    - **The raw record already survives.**
      - The persistent journal and the HCI captures are written continuously, and
        `scripts/sco-ledger.sh -1` rebuilt both lost rows' call results.
      - What is lost is the trial's own state. `/run/bt-trial/current` is on tmpfs, and the
        next boot's `bt-trial-auto` opens a new trial with the same number; the version the
        machine had installed on 10-21 wrote it into the same directory, overwriting
        `state-before.txt` and `steps.log` (git keeps the tracked versions). **Corrected
        2026-11-16:** `tools/bt-trial` in the checkout (since 2026-11-15, review item T-09)
        sets an existing directory aside as `trial-NN.unclosed-<time>` instead; what the
        machine runs is whatever `bt-verify-install` says (STATUS, the machine's warnings).
    - **The likely shape**, to design with the test-suite maintainer, test-first:
      - the shutdown step writes only a marker (boot id, time, trial directory) and computes
        nothing;
      - the trial's state lives on disk, not in `/run`;
      - at the next boot, `autostart` first closes any trial the previous boot left open,
        from that boot's journal (`-b -1`) and captures, with no time budget, and only then
        opens the next trial under a new number;
      - the SCO decode and every other heavy step run there, never at shutdown.
    - **Open questions:**
      - Is a periodic checkpoint during the trial still needed once the next boot closes
        from the journal?
      - How much of the last seconds before a power cut reaches the disk (journald's sync
        interval, the page cache)? That is an inference, not measured.

## 10. Where detail lives

| | |
|---|---|
| how the upstreams behave and what they expect (trailers, stable, CI, BlueZ tests, patchwork), one verified fact each; read before any send and point reviewers to it | `docs/upstream-practice.md` |
| evidence, one claim + extraction each | `evidence/exhibits/` (`bt-exhibit index`) |
| the current snapshot, one dated row per issue and submission | `docs/STATUS.md` |
| one dossier per possible contribution: findings, experiments, log, references | `contributions/` (index: `contributions/README.md`) |
| narrative, why things were believed | `HISTORY.md` (37 phases, dated chapters to 2026-11-16, and the retired hand-off blocks; a chapter is written before each break in the work) |
| which tool answers which question | `docs/tooling-index.md` |
| the patches, their reasoning and BlueZ's measured conventions | `patches/bluez/` |
