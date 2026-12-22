# CO-02 v2 on bluetooth-next `738af1958d2e` (2026-12-03): readiness, and a finding about v1

The series: patch 1 plus the **non-sleeping** patch 2 from `../review-fixes-20261115/patches/alt-2of2/`.

**Apply and checks:**
- Both apply with `git am` (every hunk offset by 38 lines, no fuzz). `mails/` holds `format-patch --base` output
  (base-commit `738af1958d2e`).
- **checkpatch `--strict`:**
  - patch 2's message had one line of about 95 columns, which earlier checks missed; it is rewrapped in `mails/`
    (the tree is identical);
  - now only the missing Signed-off-by remains (`checkpatch.txt`).
- **The list's CI locally, base versus base plus the series (`ci-compare.txt`):**
  - every build and test check passes on both sides, and all eleven testers give identical verdicts;
  - CheckPatch, VerifySignedoff and GitLint fail only on the missing Signed-off-by;
  - **gitlint also flags patch 2's `Cc: stable … # see patch description, needs "…"` trailer at 124 characters
    (limit 80).** The trailer form is the operator's decision, but it has to be shorter.
- `mails/v2-0000-cover-letter.patch` is the bare template. The cover text is
  `../review-fixes-20261115/msg/cover-alt.txt`. Its line "The l2cap-tester was not run" is now out of date:
  l2cap-tester ran, 152/152 on both sides.

## QEMU (4 CPUs, KASAN and lockdep, 3 runs each; `run-table.txt`)

| tester | base | v2 |
|---|---|---|
| sco-tester, the 35 posted cases | 31 pass | 33 pass |
| sco-tester, the 33 cases of the v2 test alone | 31 | **33 of 33** |
| l2cap-tester | 152/152 | 152/152 |
| mgmt-tester | 529/529 in 2 of 4 runs | 529/529 in 3 of 4 runs |
| iso-tester | 213/213 in 2 of 3 runs | 213/213 in 2 of 3 runs |

- **The two cases v2 fixes:** "Reconnect During Disconnect" and "Connect Twice" fail on base and pass with v2.
- **The two v2 failures** of the 35 are the "Other Voice" cases. They test the separate mismatch patch and fail on
  base too.
- **The mgmt and iso non-passes** are single stalls or timeouts on both sides, during host load of about 11 (host
  starvation, not kernel behaviour).
- **Kernel reports:** none in the new-base runs except an OOM kill of `btmon` in the 256 MB guests, on both sides.

## Does v2's patch 2 close the race v1's patch 3 closed? Yes.

- **Debug-delay reproducer** on the new base: base fails the two "Connect Over Closed Incoming Link" cases and the
  parked-worker case, 3 of 3. v1 (1–3) and v2 (1–2) both fix them, with identical verdicts in all 44 cases.
- **A small behaviour difference to decide** (the operator's rule: a fix must not take away what works today):
  - if the disconnect worker is parked *before* it reads the holder count, v1 lets the second connect succeed on the
    live link, while v2 returns `ECONNABORTED`;
  - the user-visible effect is a retry where v1 had none.

## Finding: v1, as sent on 2026-10-27, can deadlock on trees without `f99caa0d2467`

- **Measured on the old base `da3cc02587c6`**, with the lock-cycle debug reproducer:

  | kernel | outcome |
  |---|---|
  | the withdrawn sleeping 2/2 | hangs, 3 of 3 |
  | **v1 as sent** (its patch 3 also sleeps) | **hangs, 3 of 3** |
  | base alone | no hang, 3 of 3 |
  | the non-sleeping 2/2 | no hang in 2 runs; the third was cut off by a starved guest after the case had passed |

  The v1 log shows lockdep's "possible circular locking dependency" between `cmd_sync_work_lock` and `hdev->lock`
  (`hci_cmd_sync_clear()` / `add_ext_adv_params_complete()`), then both workers waiting on `cmd_sync_work_lock`.
  Checked on copy in the run log.
- **Why today's tip does not hang:** Zheng Shuhao's `f99caa0d2467` ("Bluetooth: hci_sync: invoke destroy callbacks
  outside lock", 2026-11-21) removed the cycle. It is in bluetooth-next and bluetooth master, but **not** in 7.3.y,
  6.18.y or 6.12.y (searched by subject on today's tips, 2026-12-03).
- **Consequence:** v1 carries `Cc: stable` and is still `new` on patchwork. Applied as sent to a tree without
  `f99caa0d2467` (every stable line today), it can deadlock, at least with the debug delay that widens the window.
  How likely that is without the delay is not measured.
- **This is a reason to post v2 (or to say on the v1 thread that v1 should not be applied).** That is the operator's
  decision.

## The BlueZ test

- v1's sco-tester patch no longer applies to BlueZ master (the tester series `e37f17751` moved it to the
  mainloop).
- The port of 2026-11-14 (`../send-v2-20261114/bluez/v2-0001`) applies and builds.
- **The split for the send:**
  - `v2-0001` (3 cases) goes with v2 and passes 33/33 on v2 alone;
  - `v2-0002` (the two Other Voice cases) waits for the mismatch patch.
- BlueZ's checkpatch and the bot's BlueZ checks were not run on these.

## CO-30 (RFC) on the non-sleeping patch 2

- **Base:** `738af1958d2e` + v2 + the RFC.
- The PipeWire-style retry goes from fail 3/3 to pass 3/3.
- "Close Then Connect Transparent": the second socket gets its own link in 22 of 30 runs with the RFC, against 0 on
  v2 alone. The older "27 of 30" came from a series with the mismatch patch, so it does not carry over.

Raw logs and the bot-CI logs are kept privately with SHA256SUMS.

## Counts behind the statements above (added 2026-12-22 from the 12-03 work's own README)

Debug-delay reproducer, 44 cases, 3 runs per kernel, base `738af1958d2e`: late park: base 37 pass / 7 fail, v1 patches 1-3 42 / 2, v2 patches 1-2 42 / 2 (identical verdicts in every case). Early park (the worker parked before it reads the holder count; debug-only): base 35 / 7 (one run with a stalled guest), v1 37 / 5, v2 40 / 2. v1 fails three cases v2 passes in 3 of 3 runs because those cases expect -ECONNABORTED and v1 lets the connect succeed on the live link. Whether such a socket stays connected was not checked. Old base `da3cc02587c6`: sleeping 2/2 and v1 as sent hang 3 of 3, the non-sleeping 2/2 does not (one run cut off at 250 s by a starved guest after the case passed), base does not.

CO-30 RFC on v2, 46 cases, 3 runs: all cases v2 alone 33 pass / 13 fail (two runs; the third a stalled guest), v2 + RFC 41, 41, 42 pass; second socket gets its own link 0 of 20 against 22 of 30; retry case fail 3/3 against pass 3/3. The earlier "27 of 30" belongs to the sleeping 2/2 with the mismatch patch and does not transfer.

The planned 3 GB l2cap-tester run was not made (the guest still had 256 MB). Local commits: `cd596c26d166` (1/2), `94b0407cf1b9` (2/2), `06ca711dd1bc` (RFC).
