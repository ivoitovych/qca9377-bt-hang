# CO-02 v2: the send candidate regenerated on bluetooth-next `37d36a7c7d90` (2026-12-08), nothing sent

It supersedes `../v2-send-candidate-20261203/` for sending; that directory's README still explains the variants, the
trailers and what is left for the operator.

## Why it was regenerated

On bluetooth-next `37d36a7c7d904fe7f4151c575ddebe2111a7cad1` (fetched 2026-12-08 04:44 UTC), the 12-03 patch 2/2 no
longer applied.
- **The failing hunk:** in `hci_abort_conn()`, the change of `conn->abort_reason = reason` to `WRITE_ONCE(...)`.
- **The cause:** its trailing context is a comment that `2e9a9a7bfe4f` ("Bluetooth: hci_conn: Don't leak hci_conn
  when dequeuing its create command", applied 2026-12-04) reworded.
- **The regeneration:** `git am -3` merges both patches with no real conflict. The mails here were exported from that
  tree with `git format-patch -v2 --base=37d36a7c7d90`.

## The code is the same

| patch | patch-id 12-03 | patch-id now | patch-id without context (`-U0`), both |
|---|---|---|---|
| 1/2 | `87b77ca498af…` | `87b77ca498af…` | `56dd869a2620…` |
| 2/2 (a and b) | `085c8dbd4aa3…` | `8f20ab13546d…` | `5c4b9daf6c2c…` |

2/2's full patch-id changed only because it hashes the two reworded context lines. The 39 added and removed lines are
identical. The BlueZ test (`../v2-send-candidate-20261203/bluez/`) applies to BlueZ master `96e805a6b6bb` with the
same patch-id, `3873a240f670…`.

## Does 2e9a9a7bfe4f change what v2 relies on? No, for SCO

Read on the tip; line numbers are the tip's.
- **The `abort_reason` handshake is unchanged.** It is still test-then-set: `if (conn->abort_reason)` at
  hci_conn.c:3373, `conn->abort_reason = reason;` at 3378. The write still comes before the cancel and before the work
  is queued.
- **The early return the commit removed was never taken for SCO.** `hci_cancel_connect_sync()` (hci_sync.c:8183-8194,
  the same on `738af1958d2e`) handles only ACL, LE and CIS links and returns `-ENOENT` for anything else (8192-8193). So
  a SCO abort already went on to `hci_cmd_sync_run_once(… abort_conn_sync …)` (3391).
- **The window v2 closes is still there.** `hci_conn_timeout()` (629-650) is untouched: it reads the count without
  `hdev->lock` (633, 646) and calls `hci_abort_conn()` (649). The commit's own message describes this window.
- **Hold and drop are unchanged.** `hci_conn_hold()` only cancels `disc_work` (hci_core.h:1790). `hci_conn_drop()`
  queues it only at zero (1799, 1820-1822). `hci_connect_sco()` still runs under `hdev->lock` (sco.c:347 to 416).
- **The other commits since `738af1958d2e` in these files don't touch v2's paths:** `b238288b7cfd`, `39af9c5c20a6`,
  `aba6e9caf4d1` and `add478b0177d`.

## Re-tested on the tip (QEMU, 4 CPUs, KASAN and lockdep, 3 runs each)

| tester | base | v2 |
|---|---|---|
| sco-tester with v2's own test (33 cases) | 31/33 ×3 | **33/33 ×3** |
| l2cap-tester (152) | 152/152 ×3 | 152/152 ×3, no case differs |
| debug-delay reproducer (44) | fails the Closed-Incoming-Link cases and the parked-worker case ×3 | **42/2 ×3**; the 2 are the Other Voice cases of the separate mismatch patch |

- **The lock-cycle case passes on both,** as expected on a base with `f99caa0d2467`. The hang reproduced only on the
  old base.
- **Checks:** W=1 on `net/bluetooth/` gives 0 warnings on both. checkpatch `--strict` reports only the missing
  Signed-off-by. The bot's gitlint passes.
- **No kernel report** in any of the 18 logs: no lockdep, KASAN, BUG, WARNING or hung task. Every call trace is the OOM
  killer stopping `btmon` in the 256 MB guests, on both sides alike.
- The logs are kept outside the repository, in the work area named co02-v2-regen-20261208, with SHA256SUMS.

## For the review round (not changed here)

- **One sentence in 2/2's message is true only of trees without `f99caa0d2467`:** that `hci_cmd_sync_clear()`
  "holds that mutex while it calls the destroy callbacks". On the tip, hci_sync.c:694 runs them without the lock.
  The code is unaffected, and the stable lines lack `f99caa0d2467`, so the sentence still describes them. It should
  say which trees it means.
- **The filled cover** (`../v2-send-candidate-20261203/msg/cover-v2.txt`) still names base `738af1958d2e` and BlueZ
  `736384fcdc45`, in lines 21-22 and 65.
- **Not run on this tip:** mgmt-tester, iso-tester and the list's full CI.
