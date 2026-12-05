# CO-02 v1: a "do not apply" note on its thread — review request (2026-12-05)

**Self-contained.** Everything needed is below; no other document has to be read.

**What we ask:**
1. Should this note be sent now? Send as is / send after the changes you name / do not send (and what instead).
2. Is every statement in it true and supported by the evidence below? Point out anything overstated, unclear, or
   that a maintainer would read differently from what we mean.
3. To whom, and in which thread: a reply to the cover letter, or to patch 3/3; the list only, or every original
   recipient; `stable@vger.kernel.org` or not.
4. Anything else you would change.

For every claim you check yourself, say against what (a tree and commit, a lore link, a file). Disagree with us
wherever you think we are wrong. We will run as many rounds as it takes for every reviewer to be satisfied.

## 1. The series

**"[PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse"**, sent 2026-10-27 17:50 +0100 to linux-bluetooth.
- **Recipients:** Marcel Holtmann, Luiz Augusto von Dentz, Cen Zhang, Aldo Ariel Panzardo, Hitalo Souza and Pauli
  Virtanen; `stable@vger.kernel.org` on patches 1 to 3 through their trailers, not on the cover.
- **The cover:** Message-ID `<20261027165009.2401154-1-yaroslav.voytovych@gmail.com>`. The patches are `-2`, `-3` and
  `-4` of the same series; patchwork 14919266 to 14919268.

| patch | subject | trailers |
|---|---|---|
| 1/3 | Bluetooth: hci_conn: hold a reused SCO connection for its caller | `Fixes: 8a5b0135d4a5`, `Cc: stable@vger.kernel.org # 6.6.x` |
| 2/3 | Bluetooth: hci_conn: don't reuse an aborting SCO connection | `Fixes: e6720779ae61`, `Cc: stable@vger.kernel.org` |
| 3/3 | Bluetooth: hci_conn: synchronize with SCO disconnect work before reuse | `Fixes: e6720779ae61`, `Cc: stable@vger.kernel.org` |

**What happened since:**
- No human reply. All four mails are still `new` in patchwork (last read 2026-11-22).
- **2026-10-29:** an automated review service marked patch 2 `fail`, severity high. Alone it leaves the race that
  patch 3 closes, so it asked to fold 3 into 2 or to keep them together for stable. That review is on the service's
  site only, not mailed.
- **2026-11-12:** the list's CI bot closed the series' pull request in a sweep. On the BlueZ test's thread it said
  that a series never applied after two weeks "must be resent … so that it is picked up again".
- **The kernel series still applies** to bluetooth-next as of 11-12.

## 2. The defect in patch 3

Patch 3 (verbatim in section 6) adds, after taking the hold on a reused SCO connection:

```c
	cancel_delayed_work_sync(&sco->disc_work);
	if (sco->abort_reason) {
		hci_conn_drop(sco);
		return ERR_PTR(-ECONNABORTED);
	}
```

The caller, `sco_connect()` → `hci_connect_sco()`, holds `hdev->lock` there. The message argues: "The wait is safe
under hdev->lock. For a SCO connection, hci_conn_timeout() does not take that lock". That statement is true, but it is
not enough. The lock cycle, traced by file:line on bluetooth-next `da3cc02587c6` (2026-11-15):

1. `connect()` holds `hdev->lock` and waits for the running `disc_work` (`hci_conn_timeout()`).
2. `hci_conn_timeout()` → `hci_abort_conn()` → `hci_cmd_sync_queue_once()` → `hci_cmd_sync_lookup_entry()` takes
   `cmd_sync_work_lock` (`hci_sync.c:871`), before any `HCI_RUNNING` test, so unregistering does not avoid it.
3. `hci_unregister_dev()` → `hci_cmd_sync_clear()` holds `cmd_sync_work_lock` (`hci_sync.c:684`) and calls each
   queued entry's destroy callback with `-ECANCELED` (`:686`).
4. `add_ext_adv_params_complete()` (`mgmt.c:9248`), queued for an Add Extended Advertising Parameters command, takes
   `hdev->lock` (`:9259`) without testing for `-ECANCELED`. So it waits for step 1.

**The window is narrow.** `hci_devcd_shutdown()` takes and releases `hdev->lock` just before `hci_cmd_sync_clear()`.
So the `connect()` must take the lock after that, and `disc_work` must be past its holder check but not yet at the
mutex.

**Measured** (QEMU, 4 CPUs, KASAN and lockdep). Debug-only delays, not part of any patch, stand in for the scheduling
windows. The test case takes an advertising entry, a connect over a closing link, and a controller removal. Three runs
each, with a 100 s guest limit:

| kernel (bluetooth-next `da3cc02587c6` + the same debug delays) | result |
|---|---|
| base | completed, 3 of 3 |
| **v1 (patches 1 to 3, as sent)** | **hung, 3 of 3** (no result line; guest killed at the limit) |
| v2 candidate (1 + a folded 2/2 that does not wait) | completed in 2 of 3 runs; the third was cut off by host starvation after the case had passed |
| the withdrawn first v2 (its 2/2 also waits under the lock) | hung, 3 of 3. Its trace ends with "destroy add_ext_adv_params_complete ... holding cmd_sync_work_lock", then "lookup_entry: taking cmd_sync_work_lock", and nothing after |

**What the evidence is not:**
- **Lockdep did not report this SCO chain.** It reported a two-lock inversion (`cmd_sync_work_lock` against
  `hdev->lock`, through `add_ext_adv_params_complete()` and `mgmt_set_powered_complete()`) on every kernel, base
  included. That is the inversion `f99caa0d2467` fixes. The deadlock here is shown by the hang only.
- **No run hit the window without the debug delays.** How likely it is in the field is not known.

## 3. What fixes the cycle, and where it is

`f99caa0d2467` ("Bluetooth: hci_sync: invoke destroy callbacks outside lock", Zheng Shuhao, 2026-11-21; message
verbatim in section 7) runs the destroy callbacks after releasing `cmd_sync_work_lock`, which removes step 4. On the
bluetooth-next tip of 12-03 (`738af1958d2e`), v1 with the same debug kernel completed all 44 cases in 3 of 3 runs; we
read that as this commit removing the cycle, not as a separate measurement of it.

| tree | has `e6720779ae61` (patches 2 and 3 fix it) | has `f99caa0d2467` |
|---|---|---|
| bluetooth-next | yes | yes |
| mainline v7.4-rc5 | yes | **no** |
| 7.3.y (7.3.7), 6.18.y (6.18.66) | yes | **no** |
| 6.12.y, 6.6.y, 6.1.y | no | no |

**So v1 applied as sent** is safe on bluetooth-next today. It is exposed wherever it would land without
`f99caa0d2467`: mainline before that commit is merged, and the 7.3.y and 6.18.y backports its stable tags ask for.
`f99caa0d2467` has `Fixes:` but no `Cc: stable`, so whether stable picks it up, and when, is open.

## 4. What we intend to do next

The note says "A v2 follows". The v2 candidate exists (patch 1 plus a folded 2/2 that refuses instead of waiting),
built and tested on bluetooth-next `738af1958d2e`. It needs its own review round before it is sent; this note is not
meant to wait for that.

## 5. The note, exactly as it would be sent

(`git send-email --in-reply-to`, the sender's identity; recipients per your answer to question 3.)

**Its order is deliberate,** for a maintainer who reads a hundred mails a day:
1. the request and the outcome ("do not apply", "a v2 follows");
2. what happened in one paragraph: found while reworking, where it matters and where it does not, and what v2 does;
3. only then the technical details, for a reader who wants them.

Tell us if the first paragraph alone does not tell a maintainer enough to act on.

```
Subject: Re: [PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse
In-Reply-To: <20261027165009.2401154-1-yaroslav.voytovych@gmail.com>

Please do not apply this series as sent. A v2 follows.

While reworking the series into v2, I found that the wait added by
patch 3/3 can deadlock when the controller is removed at the same
time. bluetooth-next no longer hangs since f99caa0d2467 ("Bluetooth:
hci_sync: invoke destroy callbacks outside lock"), but mainline and
the stable trees this series is tagged for do not have that commit
yet. v2 folds 2/3 and 3/3 into one patch that does not wait.

The details, for anyone interested: patch 3/3 calls
cancel_delayed_work_sync() on a running hci_conn_timeout() while
holding hdev->lock, and its message says that this wait is safe. It
is not. The worker's hci_abort_conn() can block on cmd_sync_work_lock,
which hci_cmd_sync_clear() holds during controller removal while
destroy callbacks such as add_ext_adv_params_complete() take
hdev->lock. With debug-only delays that widen the window, the series
hung in 3 of 3 runs on bluetooth-next da3cc02587c6; the base kernel
with the same delays did not hang.
```

## 6. Patch 3/3, exactly as sent on 2026-10-27

```
From 748559b2d64ac9778040e74fc37557b19ea76dab Mon Sep 17 00:00:00 2001
From: Iaroslav Voitovych <yaroslav.voytovych@gmail.com>
Date: Thu, 22 Oct 2026 13:49:56 +0200
Subject: [PATCH 3/3] Bluetooth: hci_conn: synchronize with SCO disconnect work
 before reuse

Checking abort_reason before reusing a SCO connection does not
close the race with a disconnect worker that is already running:
connect() can still report success just before that worker aborts
the connection.

hci_conn_hold() uses cancel_delayed_work(), which cancels pending
work but does not wait for work already running.
hci_conn_timeout() reads refcnt without hdev->lock and, after
seeing no holder, calls hci_abort_conn(), which sets abort_reason.

A new connect() can check abort_reason and take its hold between
those two steps. It then gets a connection that the worker is
about to abort, and the Disconnection Complete closes the new
socket with ECONNABORTED. This applies both to a connection whose
link exists and to one the remote device set up, which gets its
link from hci_conn_link() here.

After taking the hold, wait for a running hci_conn_timeout() with
cancel_delayed_work_sync() and check abort_reason again. If the
worker has aborted the connection, drop the caller's hold and
return -ECONNABORTED.

The wait is safe under hdev->lock. For a SCO connection,
hci_conn_timeout() does not take that lock: hci_proto_disconn_ind()
returns a constant, and hci_abort_conn() only queues the
Disconnect. hci_conn_del() already waits for disc_work with
hdev->lock held. For a new connection the work has never been
queued, so nothing is waited for.

Once the wait returns, the work has finished and cannot be queued
again while the caller's hold is taken, so the second check does
not race with it. If the connection had no link before, the link
hci_conn_link() just made stays with the aborting connection and
is released with its ACL hold by hci_conn_del(), as for any linked
SCO connection.

A connect() that comes before the work has started at all still
cancels it with its hold and keeps the live link, as it does
without this patch; that case is not changed here.

Reproduced by delaying hci_conn_timeout() after it has seen no
holder (a debug-only change, not part of this patch), for a link
set up by the host and for one set up by the remote device:
without this patch connect() returns 0 and the socket is then
closed with ECONNABORTED; with it, connect() fails with
-ECONNABORTED.

Fixes: e6720779ae61 ("Bluetooth: SCO: Use kref to track lifetime of sco_conn")
Cc: stable@vger.kernel.org
Signed-off-by: Iaroslav Voitovych <yaroslav.voytovych@gmail.com>
---
 net/bluetooth/hci_conn.c | 11 +++++++++++
 1 file changed, 11 insertions(+)

diff --git a/net/bluetooth/hci_conn.c b/net/bluetooth/hci_conn.c
index 6b92fd0177857..c1c8d2b29e3c0 100644
--- a/net/bluetooth/hci_conn.c
+++ b/net/bluetooth/hci_conn.c
@@ -1935,6 +1935,17 @@ struct hci_conn *hci_connect_sco(struct hci_dev *hdev, int type, bdaddr_t *dst,
 		}
 	}
 
+	/* Taking the hold cannot stop a hci_conn_timeout() that is already
+	 * running: it may have seen no holder and be about to abort the
+	 * connection. It does not take hdev->lock, so wait for it and check
+	 * abort_reason again.
+	 */
+	cancel_delayed_work_sync(&sco->disc_work);
+	if (sco->abort_reason) {
+		hci_conn_drop(sco);
+		return ERR_PTR(-ECONNABORTED);
+	}
+
 	sco->setting = setting;
 	sco->codec = *codec;
 
-- 
2.43.0

```

## 7. `f99caa0d2467`, its message

```
commit f99caa0d2467c1b7f467a8acb8fc8dd006e48a8f
Author: Zheng Shuhao <viennaoffh@gmail.com>
Date:   Sat, 21 Nov 2026 20:01:20 +0800

Bluetooth: hci_sync: invoke destroy callbacks outside lock

hci_cmd_sync_clear() cancels queued command-sync entries while holding
cmd_sync_work_lock. Cancellation invokes entry->destroy(), and
add_ext_adv_params_complete() takes hdev->lock. In the opposite direction,
le_conn_complete_evt() holds hdev->lock while hci_update_passive_scan()
queues work and acquires cmd_sync_work_lock. This creates the circular
locking dependency reported by lockdep during controller teardown.

Detach the queued entries to a local list under cmd_sync_work_lock, then
run the cancellation callbacks after releasing the mutex. This keeps
queue updates serialized without invoking callbacks under the mutex.

Testing:
- Lockdep-enabled QEMU baseline: reproducer completed twice and emitted
  the circular-locking warning once.
- Patched QEMU kernel: reproducer completed five times with no such
  warning.
- Bluetooth ECDH and SMP self-tests passed in both kernels.
- Both kernels built; baseline build logged a timestamp clock-skew
  warning. checkpatch.pl --strict reported no errors or warnings.

Fixes: 1c66bee492a5 ("Bluetooth: Fix race condition in hci_cmd_sync_clear")
Reported-by: syzbot+fc55a609cd9deea4ea37@syzkaller.appspotmail.com
Link: https://syzkaller.appspot.com/bug?extid=fc55a609cd9deea4ea37
Signed-off-by: Zheng Shuhao <viennaoffh@gmail.com>
Signed-off-by: Luiz Augusto von Dentz <luiz.von.dentz@intel.com>
```
