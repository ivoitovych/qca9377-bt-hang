# CO-44, first focused round: findings, checks and changes (2026-12-04)

The request was `reviews/2026-12-03T0500Z-co44-focused-review-request.md`. Five outside reviewers answered (1, 2, 3,
6 and 7); their answers are stored verbatim in the private research checkout. Each finding was checked here against
the trees named below. A reviewer's claim counts as an opinion until it is checked.

## Verdicts

| | R1 | R2 | R3 | R6 | R7 |
|---|---|---|---|---|---|
| Kernel diff | send as is | approved | approved | right and complete | correct and complete |
| Kernel message | as is | two narrowings | three small edits | two cosmetic fixes | narrow two claims |
| BlueZ test | as is | after making the hook one-shot | after a hook-return check | as is | after making the hook one-shot |
| Same-day BlueZ mail | yes, with "apply after the kernel fix" | yes, with a dependency note | yes, with a dependency note | yes | yes, with a deferral request |

**No reviewer found a defect in the one-line kernel diff.** All five say they read `mgmt_errno_status()` in a
public kernel tree. None could fetch bluetooth-next `738af1958d2e` itself; they used mainline, v7.4-rc5 or the
mirror's branch tip. R6 lists three ways `-ETIMEDOUT` arrives: an unanswered command, `hci_cmd_timeout()`
cancelling with `ETIMEDOUT`, and HCI 0x08 or 0x10 through `bt_to_errno()`. That is the same as ours.

## Findings and checks

| # | Finding (reviewers) | Check here | Action |
|---|---|---|---|
| 1 | **The test's drop hook can complete its condition twice** if Write Class of Device is sent twice before the reply. `test_condition_complete()` only decrements a shared counter, so a premature pass is possible (R2, R7; R3 optional; R6: no resend found, would leave it) | Confirmed in `tools/mgmt-tester.c`. No resend was seen in our runs. | **Fixed:** the hook deletes itself before completing the condition (R7's form): `hciemu_del_hook()`, then `return false` still drops the current command. Safe, because `run_hooks()` (`emulator/btdev.c:344-352`) reads the handler before calling it and does not touch the hook afterwards. R2 preferred a flag that keeps dropping every command; deleting needs no new `struct test_data` field, and a second Write Class of Device that gets an answer cannot make the test pass, since the MGMT reply must still carry Timeout. |
| 2 | **`hciemu_add_hook()`'s return is unchecked** (R2, R3) | Confirmed: it returns `int`, with 0 a valid index and negative on failure (`emulator/hciemu.c:769`). No false pass is possible today: the condition would stay open and the case would fail. | **Fixed:** `< 0` leads to `tester_warn()` and `tester_test_failed()`. |
| 3 | The message's pairing sentence is broader than what was checked: `pair_device()` maps some errors itself (R2, R3, R7) | Agreed. | **Changed** to "The mapping of HCI status codes, including authentication failures reported by the controller, is unchanged." |
| 4 | "MGMT commands that fail with -ETIMEDOUT" reads as every handler (R2); "fail" should be "can fail" (R7) | Agreed. | **Changed:** "can fail", and "MGMT commands that report -ETIMEDOUT through this mapping". |
| 5 | The btmon quotation is split awkwardly across lines (R3, R6) | Agreed. | **Rewrapped** in R3's wording. |
| 6 | "doc/tester.config plus KASAN and lockdep" is wrong: that file already enables them (R6) | **Confirmed:** `doc/tester.config` at BlueZ `736384fcdc45` sets `CONFIG_KASAN`, `CONFIG_LOCKDEP` and `CONFIG_PROVE_LOCKING` (lines 63-71). | **Changed** to "which enables KASAN and lockdep". |
| 7 | "This was reproduced" has a loose antecedent (R6) | Agreed. | **Changed** to "The wrong status reproduces in QEMU …". |
| 8 | Testing note: add hung-task (R2); "to be submitted separately" (R7); name the BlueZ revision (R7) | Agreed; hung-task counts were compared on 12-03. | **Changed.** The note's numbers come from the re-run with the revised test. |
| 9 | Clarify "529/529 base, 530/530 patched" (R3, R7) | The local list-CI run uses BlueZ master, which lacks our case: 529/529 on **both** sides. 530 is our own A/B run with the new case on the patched side. | The 12-03 evidence README already says so; it is now stated in this page. |
| 10 | The 5 s case timeout also covers pre-setup and the power-on setup, so the margin is 3 s minus setup (R6) | **Confirmed** in `src/shared/tester.c` at `736384fcdc45`. The per-case timer is armed at "init", before `pre_setup_func()` (lines 550-561). It is re-armed only for teardown (`teardown_timeout_start()`, lines 481-492). In-tree precedents use 3 s and 8 s (R6, not checked here). | 5 s kept; a too-tight value can only give a false failure, never a false pass. |
| 11 | The bug starts in v5.17: v5.16 has no `mgmt_errno_status()`, so 5.15.y is unaffected (R6) | **Confirmed:** `git grep` finds no `mgmt_errno_status` in `net/bluetooth/mgmt.c` at v5.16, and 2 lines at v5.17. | Recorded for the stable question: every affected LTS (6.1 and later) was tested. |
| 12 | §7 gap: bluetoothd turns `MGMT_STATUS_TIMEOUT` into `org.bluez.Error.AuthenticationTimeout` (R6) | **Confirmed** in `src/device.c:3529` at `736384fcdc45`. Its two callers (lines 3570 and 7796) both answer a pending bonding request, whose status comes from the pairing callbacks through the unchanged HCI table. | Added to the user-space survey. No change to the patch. |
| 13 | Separate defect: `unpair_device_complete()` passes the raw `err` to the `u8 status` of `cmd_complete()` (R6) | **Confirmed by reading** `mgmt.c:3296-3306` and `mgmt_util.h:39` on bluetooth-next `738af1958d2e`. Reachability is R6's reading (only `-ECANCELED`). | **Registered as BT-30** (`docs/issues.md`). Not part of CO-44. |
| 14 | `Cc: stable`: R1 would add it; R2, R3, R6 and R7 agree with leaving it to the maintainer | The request's own position (§ decisions): the closest precedent, `7eac806143005`, has `Fixes:` and no stable tag. | Unchanged: no `Cc: stable`; the maintainer can add it. It stays the operator's decision at send time. |
| 15 | BlueZ mail: same day, but ask that it be applied only after the kernel fix is in bluetooth-next (all) | Agreed. Merging it first would fail the case in every other kernel patch's CI run. | **Added** below `---`, with the kernel lore link. |

## What changed in the package

- **The kernel diff:** byte-identical, patch-id `63e2170f…`.
- **The kernel message:** findings 3–8.
- **The BlueZ test:** findings 1, 2 and 15.
- **Re-measurement:** the revised test is re-run base against patched, and the testing note names exactly the trees
  run. That is the next step, in progress.
- **The next round** reads only what moved: the message diff and the test diff.
