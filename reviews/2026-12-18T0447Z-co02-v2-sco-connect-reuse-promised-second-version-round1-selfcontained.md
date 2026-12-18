# A kernel fix for reused, closing SCO connections, second version: focused review, round 1 (2026-12-18)

Written 2026-12-18 04:47 UTC. **Self-contained:** everything needed is below, including both kernel patches and the
test in full. No other document has to be read. Nothing here has been sent.

**Why this round, and why now.** The first version of this fix was posted to the linux-bluetooth list on 2026-10-27
and withdrawn by us on the list on 2026-12-05, with a second version promised. That promise is thirteen days old.
The text from "1. Context" onward was written on 2026-12-08 against that day's kernel tree and has not been shown to
any reviewer before; it is unchanged below. The section "0. State on 2026-12-18" says what has moved since and what
we did and did not check again.

**What we ask:**
- your verdict on each of the three patches, separately: **send as is**, **send after the changes you name**, or **do
  not send**;
- any correction, however small, and any disagreement with a choice we made or with an argument below;
- whether anything in section 0 changes the argument of section 3;
- where you checked something yourself, say what and against which tree.

The one question that decides this round is in §3: does refusing, rather than waiting, still close the race that v1's
patch 3 closed? We have a measurement, not a proof, and we ask for the argument.

## 0. State on 2026-12-18

- **The tree moved.** Everything below names bluetooth-next `37d36a7c7d90` (2026-12-08). Today's tip is
  `eaf13bbb92d9` (2026-12-17).
- **Both kernel patches still apply to today's tip** with `git am`, without a three-way merge, and change only
  `net/bluetooth/hci_conn.c` (35 lines added, 4 removed). Checked today.
- **Not done on today's tip:** no build, no test run. Every test result in section 7 is from `37d36a7c7d90` or
  older trees, as that section says. Line numbers in section 3.1 are those of `37d36a7c7d90`.
- **The BlueZ test** was last checked to apply on BlueZ master `96e805a6b6bb` (2026-12-08). Not checked today.
- **Commits since `37d36a7c7d90` that touch the same files or the same ground.** We have read their messages, not
  analysed them against the argument of section 3. Please say if one of them matters.

  | Commit | Subject | Why it might matter |
  |---|---|---|
  | `2f6a5b3abac7` | Bluetooth: SCO: avoid deadlock in sco_conn_free() | moves the SCO connection's timeout work from `struct sco_conn` into the socket's private data and changes where it is cancelled in `sco_conn_del()`, `sco_sock_kill()` and `sco_sock_close()`; `net/bluetooth/sco.c` only. Its `Fixes:` names `e6720779ae61`, the commit our 2/2 also names |
  | `c8c78a8f82bd` | Bluetooth: hci_conn: fix use-after-free in le_conn_timeout() | changes `hci_conn_del()` and the LE connection timeout in `hci_conn.c`, `hci_sync.c`, `hci_event.c`, `hci_core.h`; an LE path, but the same file and the same teardown function |
  | `a87c215af868` | Bluetooth: hci_conn: Introduce HCI_QUIRK_BROKEN_HCI_TRANSPORT_UNIT_SIZE | touches `hci_conn.c` |
  | `029fb4b08860` | Bluetooth: hci_event: Fix not emitting Device Connected event | changes when the "device connected" management event is sent for ACL and LE links (`hci_event.c`, `hci_core.h`, `mgmt.c`) |
  | `c9fdb9f077d1` | Bluetooth: hci_event: Ignore BR/EDR-only events for non-ACL links | event handling by link type |

- **Before any send** we would rebuild and rerun the tests of section 7 on the tip of that day. If you think a
  review is pointless before that rerun, say so.

## 1. Context

**The defect.** `hci_connect_sco()` looks up an existing SCO connection to the same device and reuses it. It sends
Setup Synchronous Connection only when that connection is `BT_OPEN` or `BT_CLOSED`. A connection that is being torn
down is neither: `hci_abort_conn()` sets `abort_reason` and queues the Disconnect, but the state stays `BT_CONNECTED`
until the Disconnection Complete event. A new `connect()` in that interval gets the old connection, is reported
connected without any setup, and is then closed with `ECONNABORTED` when the old link's Disconnection Complete arrives.
PipeWire hits this when it closes and reconnects a SCO socket during an HFP codec change; the headset stays silent. Since
`e6720779ae61` ("Bluetooth: SCO: Use kref to track lifetime of sco_conn", v6.13) the closed socket is detached at once,
so the new socket takes its place instead of getting `EBUSY`.

**A second defect, in the same function.** Connecting a second SCO socket to a device whose link is in use correctly
fails with `EBUSY`, but it also disconnects the first socket's working link: the reused connection is returned without
a hold for the caller, and the drop on the `EBUSY` path consumes the first socket's hold.

**v1.** Sent on 2026-10-27 as "[PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse", with `Cc: stable` on all
three patches:
1. hold a reused SCO connection for its caller (the second defect);
2. refuse a connection whose `abort_reason` is set, with `-ECONNABORTED`;
3. after the caller's hold is taken, wait for a running disconnect worker with `cancel_delayed_work_sync()` and check
   `abort_reason` again. This closes a race that patch 2 alone leaves open (§3).

No human reply came on the list.

**Why v1 was withdrawn (2026-12-05).** Patch 3 waits while `hdev->lock` is held, and its message said that wait is
safe. It is not, on trees without `f99caa0d2467` ("Bluetooth: hci_sync: invoke destroy callbacks outside lock"):
- `sco_connect()` holds `hdev->lock` and waits for a running `hci_conn_timeout()`;
- the worker's `hci_abort_conn()` can block on `hdev->cmd_sync_work_lock`;
- during controller removal, `hci_cmd_sync_clear()` holds that mutex while it calls destroy callbacks such as
  `add_ext_adv_params_complete()`, which takes `hdev->lock`.

With debug-only delays that widen the window, v1 hung in 3 of 3 runs on bluetooth-next `da3cc02587c6` (which predates
`f99caa0d2467`), at the 100-second limit. The base kernel with the same delays completed 3 of 3. No hang was observed
without the delays, and how likely it is without them was not measured. Lockdep printed a report on every kernel of that
comparison, the base included, so the hang is the evidence, not lockdep.

`f99caa0d2467` is in bluetooth-next and in mainline (merged after v7.4-rc5). It is not in 7.3.y or 6.18.y (checked at
7.3.7 and 6.18.66). v1's patch 3 carries `Fixes: e6720779ae61`, so of the stable lines it could be backported to
7.3.y and 6.18.y only: exactly the trees without the fix. A reply on v1's thread asked that none of the three patches
be applied and announced a v2.

## 2. What v2 does

Two kernel patches, on bluetooth-next `37d36a7c7d90` (2026-12-08), plus the BlueZ sco-tester test sent separately.

- **1/2, "hold a reused SCO connection for its caller":** the same code as v1's patch 1 (`git patch-id`
  `87b77ca498af…` for both). When the SCO connection
  already has a link, take a hold for the caller and drop the extra ACL hold that `hci_connect_acl()` took. A
  connection without a link still goes through `hci_conn_link()`, which takes the caller's hold.
- **2/2, "don't reuse an aborting SCO connection":** v1's patches 2 and 3 folded into one, so that no commit leaves
  the race open. Two checks:
  - at the lookup, a found connection whose `abort_reason` is set is refused with `-ECONNABORTED`;
  - after the caller's hold is taken, the connection is refused with `-ECONNABORTED` if `abort_reason` is set **or its
    disconnect work is running** (`work_busy() & WORK_BUSY_RUNNING`). It does not wait, so nothing sleeps under
    `hdev->lock`.
  - `abort_reason` is read with `READ_ONCE()` in both checks and written with `WRITE_ONCE()` in `hci_abort_conn()`.

**Regenerated on 2026-12-08.** The 12-03 version of 2/2 no longer applied: its hunk in `hci_abort_conn()` has as
trailing context a comment that `2e9a9a7bfe4f` ("Bluetooth: hci_conn: Don't leak hci_conn when dequeuing its create
command", applied 2026-12-04) reworded. `git am -3` merges both patches with no real conflict. The added and removed
lines are identical: `git patch-id` without context (`-U0`) is the same before and after (1/2 `56dd869a2620…`, 2/2
`5c4b9daf6c2c…`).

**Does `2e9a9a7bfe4f` change what v2 relies on?** Read on the tip; we think not, for SCO:
- the test-then-set of `abort_reason` in `hci_abort_conn()` is unchanged (§3.1), and the write still comes before the
  cancel and before the abort work is queued;
- the early return that commit removed was never taken for SCO: `hci_cancel_connect_sync()` (hci_sync.c:8183-8194)
  handles only ACL, LE and CIS links and returns `-ENOENT` for anything else;
- `hci_conn_timeout()`, `hci_conn_hold()` and `hci_conn_drop()` are untouched.

## 3. The central question: does refusing close the race v1's patch 3 closed?

### 3.1 The code involved (bluetooth-next `37d36a7c7d90`, line numbers of that tree)

The disconnect worker, `hci_conn_timeout()` in `net/bluetooth/hci_conn.c`. It runs on `hdev->workqueue` without
`hdev->lock`:

```
  629  static void hci_conn_timeout(struct work_struct *work)
  630  {
  631  	struct hci_conn *conn = container_of(work, struct hci_conn,
  632  					     disc_work.work);
  633  	int refcnt = atomic_read(&conn->refcnt);
  ...
  646  	if (refcnt > 0)
  647  		return;
  648
  649  	hci_abort_conn(conn, hci_proto_disconn_ind(conn));
  650  }
```

`hci_abort_conn()`, same file (2/2 turns line 3378 into `WRITE_ONCE(conn->abort_reason, reason);`):

```
 3365  int hci_abort_conn(struct hci_conn *conn, u8 reason)
 ...
 3373  	if (conn->abort_reason)
 3374  		return 0;
 ...
 3378  	conn->abort_reason = reason;
 ...
 3385  	hci_cancel_connect_sync(hdev, conn);
 ...
 3391  	err = hci_cmd_sync_run_once(hdev, abort_conn_sync, hci_conn_get(conn),
 3392  				    abort_conn_destroy);
```

Hold and drop, `include/net/bluetooth/hci_core.h`. The hold only cancels pending work; it does not wait for running
work. The drop queues the work only when the count reaches zero (for SCO with no delay):

```
 1785  static inline struct hci_conn *hci_conn_hold(struct hci_conn *conn)
 ...
 1789  	atomic_inc(&conn->refcnt);
 1790  	cancel_delayed_work(&conn->disc_work);
 ...
 1795  static inline void hci_conn_drop(struct hci_conn *conn)
 ...
 1799  	if (atomic_dec_and_test(&conn->refcnt)) {
 ...
 1820  		cancel_delayed_work(&conn->disc_work);
 1821  		queue_delayed_work(conn->hdev->workqueue,
 1822  				   &conn->disc_work, timeo);
```

The caller: `sco_connect()` in `net/bluetooth/sco.c` takes `hdev->lock` at line 347, calls `hci_connect_sco()` at 363
and releases the lock at 416.

`hci_connect_sco()` after both patches (assembled from the two diffs in §8 for reading; the diffs are what counts):

```
	sco = hci_conn_hash_lookup_ba(hdev, type, dst);
	if (!sco) {
		sco = hci_conn_add_unset(hdev, type, dst, 0, HCI_ROLE_MASTER);
		if (IS_ERR(sco)) {
			hci_conn_drop(acl);
			return sco;
		}
	} else if (READ_ONCE(sco->abort_reason)) {		/* check 1 */
		hci_conn_drop(acl);
		return ERR_PTR(-ECONNABORTED);
	}

	if (sco->link) {					/* 1/2 */
		hci_conn_drop(acl);
		hci_conn_hold(sco);
	} else {
		link = hci_conn_link(acl, sco);			/* takes the hold */
		if (!link) {
			hci_conn_drop(acl);
			hci_conn_drop(sco);
			return ERR_PTR(-ENOLINK);
		}
	}

	if ((work_busy(&sco->disc_work.work) & WORK_BUSY_RUNNING) ||
	    READ_ONCE(sco->abort_reason)) {			/* check 2 */
		hci_conn_drop(sco);
		return ERR_PTR(-ECONNABORTED);
	}

	sco->setting = setting;
```

The workqueue side, `kernel/workqueue.c` at the same tree:
- `process_one_work()` (3384) adds the worker to `pool->busy_hash` under `pool->lock` (3412), clears the pending bit
  (3456), drops the lock (3461), calls the work function (3495), takes `pool->lock` again (3530) and removes the worker
  from `busy_hash` (3545);
- `work_busy()` (6595-6615) reports `WORK_BUSY_RUNNING` if `find_worker_executing_work()` finds the work in
  `busy_hash`, under `pool->lock` (6607-6610);
- `__cancel_work()` (4694), which `cancel_delayed_work()` uses, calls `work_grab_pending()` (4700), which keeps trying
  until it owns the pending bit, so a pending instance is removed when it returns.

### 3.2 The interleavings

Worker steps: **W0** the work starts (added to `busy_hash`); **W1** reads the count (633); **W2** returns if it is
above zero (646); **W3** `hci_abort_conn()` tests `abort_reason` (3373); **W4** sets it (3378); **W5** the work function
returns and the worker leaves `busy_hash` (3545).

Connect steps, all under `hdev->lock`: **C1** lookup and check 1; **C2** the caller's hold (`atomic_inc` and
`cancel_delayed_work()`); **C3** check 2.

| where the connect's hold (C2) lands | base | v1 (waits) | v2 (refuses) |
|---|---|---|---|
| work still pending, not started | the hold cancels it; connect succeeds on the live link | the same | the same: C3 finds no running work and no `abort_reason` |
| after W0, before W1 (§4) | the worker sees the hold and returns; connect succeeds | waits for the worker, finds no `abort_reason`, succeeds | C3 sees the work running and refuses with `-ECONNABORTED`; succeeds only if the worker has already finished |
| **after W1, before W4 (the race)** | connect is reported connected; the worker then aborts; the socket is closed with `ECONNABORTED` | waits, then finds `abort_reason`: `-ECONNABORTED` | C3 sees the work running, or, if the worker has finished, finds `abort_reason`: `-ECONNABORTED` |
| after W4 | the main defect: connected without setup, closed later | v1's patch 2 refuses at C1 | check 1 refuses at C1 |

Check 1 alone cannot catch the third row: at C1 the worker has seen no holder but `abort_reason` is still zero.

### 3.3 The argument as we see it (please check it, do not take it)

For the third row, v2 needs this: **when C3 runs, either the worker is still between W0 and W5, and `work_busy()`
reports it running, or it has passed W5, and its `abort_reason` write is visible.** We rely on four points:
1. **No new instance after the hold.** Nobody can queue the work while the caller's hold is taken, because
   `hci_conn_drop()` queues it only when the count reaches zero (hci_core.h:1799, 1820-1822). This assumes no other
   path drops a hold it does not own.
2. **No pending instance survives C2.** `cancel_delayed_work()` in the hold removes a pending instance
   (`work_grab_pending()` keeps trying until it owns the pending bit). So any instance that reads the count as zero has
   already passed W0 when C2 completes.
3. **`work_busy()` sees the running worker.** It looks in `busy_hash` under `pool->lock`, the lock under which the
   worker enters and leaves `busy_hash`.
4. **Visibility.** If `work_busy()` finds the worker gone, the worker took and released `pool->lock` after W4 (at
   3530), and `work_busy()` took the same lock afterwards. So the `READ_ONCE(sco->abort_reason)` after it sees the
   value written at W4.

The argument does not depend on whether the worker's `atomic_read()` at W1 sees the connect's `atomic_inc()`: if the
worker reads zero, it is past W1 and is seen at C3 by point 3 or 4. The ordering of those two accesses only decides
whether the worker refuses for nothing in the second row (§4).

**Where we are unsure:**
- **`work_busy()`'s own documentation** (workqueue.c:6588-6590): "There is no synchronization around this function and
  the test result is unreliable and only useful as advisory hints or for debugging." Our reading is that this warns
  about a result going stale after the call returns, which the hold prevents here. A maintainer may still reject using
  it for correctness. We found no other user in `net/bluetooth/`; we did not survey the rest of the tree.
- **`get_work_pool()` returning NULL.** `work_busy()` reports nothing for a work whose data names no pool. We believe a
  work that has run keeps its pool ID through `__cancel_work()` (4707), but we have not checked every path.
- **The stable lines.** Points 2 to 4 were read on bluetooth-next only. The workqueue code of 6.18.y and 7.3.y, the
  trees 2/2's `Fixes:` reaches, was not read for this.
- **Other plain readers of `abort_reason`** (for example hci_conn.c:1533 and `hci_abort_conn()`'s own test at 3373)
  stay plain reads. 2/2 marks only the two new reads and the one write.

### 3.4 The measurement, and its limits

**The debug change** (never to be posted): a module parameter makes `hci_conn_timeout()` sleep, for SCO and eSCO
connections only, **after** it has seen no holder and **before** `hci_abort_conn()`, that is between W2 and W3. That is
the third row of the table.

**The cases** (research cases in sco-tester, not posted): the remote device sets up an eSCO link, the host accepts it
and closes the accepted socket, so nothing holds the link. The worker parks for 300 ms. 50 ms later the host connects a
new socket to the same device. The case passes if that `connect()` fails with `ECONNABORTED` and a retry after the
old link's Disconnection Complete gets a link of its own. Three cases use this scenario: "eSCO CVSD - Connect Over
Closed Incoming Link", "eSCO CVSD - Connect Transparent Over Closed Incoming Link" (transparent voice for the new
socket) and "LKV1 Connect Over Parked Worker".

**Results on bluetooth-next `37d36a7c7d90` (2026-12-08), 44 cases, 3 runs each side:**

| | base + debug change | v2 + debug change |
|---|---|---|
| the three cases above | fail, 3 of 3 | pass, 3 of 3 |
| "Connect Twice", "Reconnect During Disconnect" (the posted test) | fail, 3 of 3 | pass, 3 of 3 |
| total | 37 of 44 in runs 1 and 2; run 3 stopped early (12 not run, 1 timed out) after these cases had failed | 42 of 44 in every run |

The two cases v2 fails are the "Other Voice" cases, which test a separate patch and fail on base too. On base,
`connect()` returns 0 and the socket is closed later with `ECONNABORTED`; with v2 it returns `-ECONNABORTED`.

On bluetooth-next `738af1958d2e` (2026-12-03), v1 (all three patches) and v2 gave identical verdicts in all 44 cases,
3 of 3 runs each.

**What this does not show:**
- the park holds the worker at one point only. It does not exercise C3 landing after W5, the `work_busy()` questions
  above, or memory ordering;
- the scenario was reproduced for a link set up by the remote device only;
- it is QEMU with the emulated controller, not hardware.

**So the measurement is not a proof.** We ask for your argument that the third row is closed in every interleaving,
or for an interleaving in which it is not.

## 4. The one behaviour difference: a refusal where v1 had none

If a `connect()` takes its hold after the disconnect worker has started but before it reads the count (the second row
of the table), the worker sees the hold and leaves the link up. The base kernel and v1 let that `connect()` succeed on
the live link. v2 sees the worker running and returns `-ECONNABORTED`. The caller sees one `ECONNABORTED` where a
connect would have worked, and connecting again succeeds (PipeWire already retries `ECONNABORTED` at once).

Without the debug delay the interval is microseconds. It was observed only with a debug-only 300 ms park placed before
the count is read: 3 of 3 runs, `connect()` returned 0 on base and v1, `-ECONNABORTED` on v2. Whether the socket
accepted that way on base and v1 stays connected was **not checked**, so we do not know for certain that base "works"
there.

The sender holds himself to a rule: a fix must not take away behaviour that works today. **Does this count?** Is it
acceptable as it is, should the cover letter mention it, or should v2 be changed (and how, without sleeping under
`hdev->lock`)?

## 5. One sentence in 2/2's message that holds only on some trees

2/2's message says:

```
The second check does not wait for the work: hci_connect_sco()
runs under hdev->lock, and the work reaches hci_abort_conn(),
which takes hdev->cmd_sync_work_lock. hci_cmd_sync_clear() holds
that mutex while it calls the destroy callbacks of queued entries,
of which add_ext_adv_params_complete() and add_adv_complete() take
hdev->lock, so a wait could deadlock with a controller being
unregistered.
```

On the tip that is no longer so: since `f99caa0d2467`, `hci_cmd_sync_clear()` moves the entries to a local list
under the mutex and calls the destroy callbacks after releasing it (hci_sync.c:694-700). The sentence is still true of
7.3.y and 6.18.y, which lack that commit. The code is not affected. Our proposal, in the form the v1 withdrawal note
used:

```
The second check does not wait for the work: hci_connect_sco()
runs under hdev->lock, and the work reaches hci_abort_conn(),
which takes hdev->cmd_sync_work_lock. On kernels without commit
f99caa0d2467 ("Bluetooth: hci_sync: invoke destroy callbacks
outside lock"), hci_cmd_sync_clear() holds that mutex while it
calls the destroy callbacks of queued entries, of which
add_ext_adv_params_complete() and add_adv_complete() take
hdev->lock, so a wait could deadlock with a controller being
unregistered.
```

Please give your own wording if you prefer another, or say if the sentence should go.

## 6. The stable trailer of 2/2

The two variants differ in one line of 2/2 only. 1/2 is the same in both: `Fixes: 8a5b0135d4a5` and
`Cc: stable@vger.kernel.org # 6.6.x`.
- **(a)** `Cc: stable@vger.kernel.org`
- **(b)** `Cc: stable@vger.kernel.org # 6.13.x`

2/2 has `Fixes: e6720779ae61` (v6.13), and its message says it depends on 1/2 and must not be backported without it.
`Documentation/process/stable-kernel-rules.rst` at the tip, lines 100-109 and 111-122:

```
  Note that for a patch series, you do not have to list as prerequisites the
  patches present in the series itself. For example, if you have the following
  patch series::

    patch1
    patch2

  where patch2 depends on patch1, you do not have to list patch1 as
  prerequisite of patch2 if you have already marked patch1 for stable
  inclusion.

* Point out kernel version prerequisites::

    Cc: <stable@vger.kernel.org> # 3.3.x

  The tag has the meaning of::

    git cherry-pick <this commit>

  For each "-stable" tree starting with the specified version.

  Note, such tagging is unnecessary if the stable team can derive the
  appropriate versions from Fixes: tags.
```

So by these rules (a) is enough. (b) states the version where it could be derived. An earlier, longer trailer that
explained the dependency in a comment failed the list's gitlint line limit (80); both variants now pass. By our
reading, 1/2 applies alone to 6.6.y and 6.12.y, and 2/2 is for 6.18.y and 7.3.y.

## 7. Testing, with its limits

All in QEMU, 4 CPUs, with KASAN and lockdep, and BlueZ's emulated controller.

**On bluetooth-next `37d36a7c7d90` (2026-12-08), 3 runs each side:**

| tester | base | v2 |
|---|---|---|
| sco-tester with the posted test (33 cases) | 31 of 33, 3 of 3 runs | **33 of 33**, 3 of 3 runs |
| l2cap-tester (152) | 152 of 152 | 152 of 152, no case differs |
| debug-delay reproducer (44) | §3.4 | §3.4 |

- The two cases that pass only with v2 are "Reconnect During Disconnect" and "Connect Twice".
- **Builds and checks:** W=1 on `net/bluetooth/` gives no warning on either side. checkpatch `--strict` reports only
  the missing Signed-off-by (the sender adds it on the send day). The list's gitlint passes.
- **Kernel reports:** none in the 18 logs: no lockdep, KASAN, BUG, WARNING or hung task. The only call traces are the
  OOM killer stopping `btmon` in the 256 MB guests, on both sides alike.
- The run with the lock-cycle debug change passes on both sides, as expected on a tree that has `f99caa0d2467`.

**On bluetooth-next `738af1958d2e` (2026-12-03), the same code:**
- mgmt-tester 529 of 529 in 3 of 4 runs with v2 (2 of 4 on base); iso-tester 213 of 213 in 2 of 3 runs on both
  sides. The other runs stalled or timed out once each, on both sides, while the host was heavily loaded.
- The list's CI, run locally on base and on base plus the series: every build and test check passes on both sides, and
  all eleven testers give the same verdicts. CheckPatch, VerifySignedoff and GitLint fail only on the missing
  Signed-off-by.
- **The lock-cycle reproducer on the old base `da3cc02587c6`** (without `f99caa0d2467`), 3 runs each: v1 hung 3 of 3;
  base completed 3 of 3; v2's non-sleeping 2/2 did not hang in 2 runs, and the third was cut off by a starved guest
  after the case had passed.

**The BlueZ test:** applies to BlueZ master `96e805a6b6bb` with the same patch-id as on `736384fcdc45`, its stated base.
The list bot's BlueZ checks pass on a test copy (CheckPatch, GitLint, the builds, IncrementalBuild, ScanBuild);
CheckSmatch's header note is the same on base.

**Not run:**
- on the 12-08 tip: mgmt-tester, iso-tester and the list's full CI;
- the BlueZ test's TestFunctional and unit checks;
- **v2 on hardware.** v1 ran on the laptop where the bug was found (October); v2 did not;
- any stable tree. 2/2 is meant for 6.18.y and 7.3.y and was neither applied nor tested there.

## 8. The patches, as they would be sent

The mail headers (From, To, Cc, Date) are removed; subject, message, trailers and diff are as in the files. The
sender adds his Signed-off-by on the send day. A cover letter goes with the series; it is not part of this review
and will be refreshed for the send-day tip.

### 8.1 Kernel 1/2 (variant a; identical in variant b)

```
Subject: [PATCH v2 1/2] Bluetooth: hci_conn: hold a reused SCO connection for
 its caller

Connecting a second SCO socket to a device whose link is already
in use correctly fails with EBUSY, but also disconnects the first
socket's working link.

hci_connect_sco() must return a connection with a hold owned by
its caller. sco_connect() drops that hold when it no longer needs
it, including when sco_chan_add() fails.

For a new link, hci_conn_link() takes the required SCO hold.
Since commit 06149746e720 ("Bluetooth: hci_conn: Add support for
linking multiple hcon"), a connection whose link already exists
is returned without one: hci_connect_sco() hands the reused SCO
connection back without a caller hold, while keeping the extra
ACL hold that hci_connect_acl() took for the link.

Commit 8a5b0135d4a5 ("Bluetooth: SCO: fix race conditions in
sco_sock_connect()") added the drop on sco_chan_add() failure.
When the second socket gets EBUSY, that drop consumes the first
socket's hold. hci_conn_timeout() then finds no holder and
disconnects the link.

When the SCO connection already has a link, take a hold for the
caller and drop the extra ACL hold, which the existing link
already owns. Keep the hci_conn_link() path for connections that
do not yet have a link.

This follows the ownership correction made for CIS by
commit e06d549fcd4a ("Bluetooth: hci_conn: fix CIS hold ownership
on reuse"). The second connect() still fails with EBUSY, but no
longer disconnects the first socket's link.

Fixes: 8a5b0135d4a5 ("Bluetooth: SCO: fix race conditions in sco_sock_connect()")
Cc: stable@vger.kernel.org # 6.6.x
---
 net/bluetooth/hci_conn.c | 17 +++++++++++++----
 1 file changed, 13 insertions(+), 4 deletions(-)

diff --git a/net/bluetooth/hci_conn.c b/net/bluetooth/hci_conn.c
index efeeb78585c4..cd8427ec3342 100644
--- a/net/bluetooth/hci_conn.c
+++ b/net/bluetooth/hci_conn.c
@@ -1956,11 +1956,20 @@ struct hci_conn *hci_connect_sco(struct hci_dev *hdev, int type, bdaddr_t *dst,
 		}
 	}
 
-	link = hci_conn_link(acl, sco);
-	if (!link) {
+	if (sco->link) {
+		/* The existing link already owns the hold on the ACL, and the
+		 * caller needs its own hold on the SCO connection, which
+		 * hci_conn_link() only takes for a new link.
+		 */
 		hci_conn_drop(acl);
-		hci_conn_drop(sco);
-		return ERR_PTR(-ENOLINK);
+		hci_conn_hold(sco);
+	} else {
+		link = hci_conn_link(acl, sco);
+		if (!link) {
+			hci_conn_drop(acl);
+			hci_conn_drop(sco);
+			return ERR_PTR(-ENOLINK);
+		}
 	}
 
 	sco->setting = setting;
-- 
2.43.0
```

### 8.2 Kernel 2/2 (variant a; variant b differs only in the `Cc:` line, §6)

```
Subject: [PATCH v2 2/2] Bluetooth: hci_conn: don't reuse an aborting SCO
 connection

A new SCO socket can report a successful connect() to a link that
is already being disconnected. No new link is established, and the
socket is closed with ECONNABORTED when the old link's
Disconnection Complete arrives. PipeWire hits this when it closes
and reconnects a SCO socket during an HFP codec change.

hci_connect_sco() looks up an existing connection by type and
address. It sends Setup Synchronous Connection only when that
connection is BT_OPEN or BT_CLOSED.

An aborting connection is neither: hci_abort_conn() sets
abort_reason and queues the Disconnect, but leaves the state
BT_CONNECTED until the Disconnection Complete. A new connect in
that interval therefore reuses the old connection without sending
a setup command.

Before commit e6720779ae61 ("Bluetooth: SCO: Use kref to track
lifetime of sco_conn"), the closed socket stayed attached in
BT_DISCONN until that event, so sco_chan_add() rejected the new
socket with EBUSY. Since that commit, the closed socket is
detached at once, and the new socket takes its place: sco_connect()
reports it connected, and the Disconnection Complete then closes
it with ECONNABORTED.

Reject a connection whose abort_reason is set with -ECONNABORTED.
The caller learns at once, with the error the socket would
otherwise get later, and can connect again once the old link is
gone.

Checking abort_reason at the lookup alone leaves a race with a
disconnect worker that is already running. hci_conn_hold() uses
cancel_delayed_work(), which does not wait for running work, and
hci_conn_timeout() reads refcnt without hdev->lock and, after
seeing no holder, calls hci_abort_conn(), which sets abort_reason.
A connect() can check abort_reason and take its hold between those
two steps. This applies both to a connection whose link exists and
to one the remote device set up, which gets its link from
hci_conn_link() here. So the check is repeated after the caller's
hold is taken:

- at the lookup, where the ACL hold that hci_connect_acl() took is
  dropped;
- after the caller's hold is taken, where the caller's hold is
  dropped, and where a connection whose disconnect work is running
  counts as aborting.

The second check does not wait for the work: hci_connect_sco()
runs under hdev->lock, and the work reaches hci_abort_conn(),
which takes hdev->cmd_sync_work_lock. hci_cmd_sync_clear() holds
that mutex while it calls the destroy callbacks of queued entries,
of which add_ext_adv_params_complete() and add_adv_complete() take
hdev->lock, so a wait could deadlock with a controller being
unregistered. work_busy() only reads the work's state. Once the
hold is taken nothing can queue the work again, because that
happens only when the last hold is dropped, so a work that is not
running has either not started and cannot start, or has finished,
and then abort_reason is set. A connection refused because its
work was running but saw a holder is refused for nothing, and the
caller can connect again. If the connection had no link before,
the link hci_conn_link() just made stays with the aborting
connection and is released with its ACL hold by hci_conn_del(), as
for any linked SCO connection.

hci_connect_sco() runs under hdev->lock, but hci_conn_timeout()
sets abort_reason through hci_abort_conn() without it. Use
READ_ONCE() for both checks and WRITE_ONCE() for that write.

A connect() that comes before the work has started at all cancels
it with its hold and keeps the live link; that case is not changed
here.

This patch depends on the previous patch of the series and must
not be backported without it.

Fixes: e6720779ae61 ("Bluetooth: SCO: Use kref to track lifetime of sco_conn")
Cc: stable@vger.kernel.org
---
 net/bluetooth/hci_conn.c | 24 +++++++++++++++++++++++-
 1 file changed, 23 insertions(+), 1 deletion(-)

diff --git a/net/bluetooth/hci_conn.c b/net/bluetooth/hci_conn.c
index cd8427ec3342..179b94299d72 100644
--- a/net/bluetooth/hci_conn.c
+++ b/net/bluetooth/hci_conn.c
@@ -1954,6 +1954,14 @@ struct hci_conn *hci_connect_sco(struct hci_dev *hdev, int type, bdaddr_t *dst,
 			hci_conn_drop(acl);
 			return sco;
 		}
+	} else if (READ_ONCE(sco->abort_reason)) {
+		/* The connection is being disconnected and stays BT_CONNECTED
+		 * until the Disconnection Complete event, so no setup would
+		 * be sent for it and it would be closed under the new socket
+		 * as soon as the event arrives.
+		 */
+		hci_conn_drop(acl);
+		return ERR_PTR(-ECONNABORTED);
 	}
 
 	if (sco->link) {
@@ -1972,6 +1980,20 @@ struct hci_conn *hci_connect_sco(struct hci_dev *hdev, int type, bdaddr_t *dst,
 		}
 	}
 
+	/* Taking the hold cannot stop a hci_conn_timeout() that is already
+	 * running: it may have seen no holder and be about to abort the
+	 * connection. Do not wait for it, which would sleep under hdev->lock:
+	 * treat a connection whose disconnect work is running as aborting.
+	 * With the hold taken nothing can queue that work again, so a work
+	 * that is not running has either not started and cannot start, or has
+	 * finished and set abort_reason.
+	 */
+	if ((work_busy(&sco->disc_work.work) & WORK_BUSY_RUNNING) ||
+	    READ_ONCE(sco->abort_reason)) {
+		hci_conn_drop(sco);
+		return ERR_PTR(-ECONNABORTED);
+	}
+
 	sco->setting = setting;
 	sco->codec = *codec;
 
@@ -3384,7 +3406,7 @@ int hci_abort_conn(struct hci_conn *conn, u8 reason)
 
 	bt_dev_dbg(hdev, "handle 0x%2.2x reason 0x%2.2x", conn->handle, reason);
 
-	conn->abort_reason = reason;
+	WRITE_ONCE(conn->abort_reason, reason);
 
 	/* Cancel the connect attempt. If the create command was still queued
 	 * and got dequeued, nothing reached the controller, but the connection
-- 
2.43.0
```

### 8.3 The BlueZ test

Sent to linux-bluetooth as its own mail, after the kernel series is on the list. `KERNEL-V2-LINK` is filled in with
the kernel series' lore link on the send day. **One change for this page only:** the last line of the notes holds the
lore link of v1's BlueZ test, which is replaced here by `<v1 lore link>`. Everything else is as in the file.

```
Subject: [PATCH BlueZ v2] tools/sco-tester: Add SCO reconnect tests

Add three tests where a second socket connects to the peer of a SCO
link:

- "eSCO CVSD - Reconnect After Disconnect": the first link is gone when
  the second socket connects. It shall get a link of its own: connect()
  in progress, its own Setup Synchronous Connection and Synchronous
  Connection Complete, and the link stays up.

- "eSCO CVSD - Reconnect During Disconnect": the emulator processes the
  Disconnect of the first link as usual, but the Disconnection Complete
  event is held back until the second connect() has returned. The
  connect() shall fail with ECONNABORTED or EBUSY, or the second socket
  shall get a link of its own as above once the event is delivered. A
  socket reported connected without a link fails the test.

- "eSCO CVSD - Connect Twice": connect() on a second socket while the
  link is up shall fail with EBUSY and leave the link alone: no
  Disconnect, the first socket still connected. Closing both sockets
  shall disconnect the SCO link and then the ACL link.

For a new link the tests check its own Setup Synchronous Connection
and Synchronous Connection Complete as well as the socket, so a link
of its own is told apart from reuse of the old connection even when
the controller reuses the same handle.

The test data is now allocated with calloc(), so that the state the
new tests add starts zeroed.
---

Notes:
    v2: rebased onto BlueZ master 736384fcdc45. The tests check the same
    as in v1; the watches and timers use tester_io_add_watch(),
    timeout_add() and tester_remove_source() since the sco-tester moved
    to the mainloop (e37f17751). The setup macro's malloc() -> calloc(),
    already in v1, is now named in the message.

    "Reconnect During Disconnect" and "Connect Twice" fail on current
    bluetooth-next and pass with the kernel series "[PATCH v2 0/2]
    Bluetooth: hci_conn: fix SCO connection reuse" (KERNEL-V2-LINK).
    Please apply this after that series is in bluetooth-next; until then
    the two cases fail there.

    v1: <v1 lore link>

 tools/sco-tester.c | 571 ++++++++++++++++++++++++++++++++++++++++++++-
 1 file changed, 570 insertions(+), 1 deletion(-)

diff --git a/tools/sco-tester.c b/tools/sco-tester.c
index 3604e10f0..823a9b004 100644
--- a/tools/sco-tester.c
+++ b/tools/sco-tester.c
@@ -27,6 +27,8 @@
 #include "monitor/bt.h"
 #include "emulator/bthost.h"
 #include "emulator/hciemu.h"
+#include "emulator/vhci.h"
+#include "emulator/btdev.h"
 
 #include "src/shared/tester.h"
 #include "src/shared/timeout.h"
@@ -52,6 +54,27 @@ struct test_data {
 	uint16_t acl_handle;
 	uint16_t handle;
 	struct tx_tstamp_data tx_ts;
+
+	/* State of the reconnect tests */
+	int sk2;
+	unsigned int io2_id;
+	unsigned int timer_id;
+	bool done;
+	bool disc_held;
+	bool disc_released;
+	bool closing;
+	bool sco_gone;
+	struct bt_hci_evt_disconnect_complete held_evt;
+	unsigned int sync_complete;
+	unsigned int setup_cmds;
+	unsigned int disc_cmds;
+};
+
+enum reconnect_mode {
+	RECONNECT_NONE,
+	RECONNECT_AFTER,	/* Connect again once the first link is gone */
+	RECONNECT_DURING,	/* ... while the completion is held */
+	CONNECT_TWICE,		/* Connect again while the first link is up */
 };
 
 struct sco_client_data {
@@ -80,6 +103,9 @@ struct sco_client_data {
 
 	/* Defer setup when accepting SCO connections */
 	bool defer;
+
+	/* A second socket connects to the same peer, see the modes above */
+	enum reconnect_mode reconnect;
 };
 
 static void print_debug(const char *str, void *user_data)
@@ -252,6 +278,36 @@ static void test_pre_setup(const void *test_data)
 static void test_post_teardown(const void *test_data)
 {
 	struct test_data *data = tester_get_data();
+	const struct sco_client_data *scodata = data->test_data;
+
+	/*
+	 * The reconnect tests own their first socket (its watch does not
+	 * close it), so a test that timed out may have left it open.
+	 */
+	if (scodata && scodata->reconnect && data->sk >= 0) {
+		if (data->io_id) {
+			tester_remove_source(data->io_id);
+			data->io_id = 0;
+		}
+
+		close(data->sk);
+		data->sk = -1;
+	}
+
+	if (data->timer_id) {
+		tester_remove_source(data->timer_id);
+		data->timer_id = 0;
+	}
+
+	if (data->io2_id) {
+		tester_remove_source(data->io2_id);
+		data->io2_id = 0;
+	}
+
+	if (data->sk2 >= 0) {
+		close(data->sk2);
+		data->sk2 = -1;
+	}
 
 	hciemu_unref(data->hciemu);
 	data->hciemu = NULL;
@@ -271,13 +327,14 @@ static void test_data_free(void *test_data)
 					_disable_sco_flowctl, _timeout) \
 	do { \
 		struct test_data *user; \
-		user = malloc(sizeof(struct test_data)); \
+		user = calloc(1, sizeof(struct test_data)); \
 		if (!user) \
 			break; \
 		user->hciemu_type = HCIEMU_TYPE_BREDRLE; \
 		user->io_id = 0; \
 		user->err_io_id = 0; \
 		user->sk = -1; \
+		user->sk2 = -1; \
 		user->test_data = data; \
 		user->step = 0; \
 		user->disable_esco = _disable_esco; \
@@ -331,6 +388,18 @@ static const struct sco_client_data connect_failure_reset = {
 	.expect_err = ECONNRESET
 };
 
+static const struct sco_client_data reconnect_after = {
+	.reconnect = RECONNECT_AFTER,
+};
+
+static const struct sco_client_data reconnect_during = {
+	.reconnect = RECONNECT_DURING,
+};
+
+static const struct sco_client_data connect_twice = {
+	.reconnect = CONNECT_TWICE,
+};
+
 const uint8_t data[] = {0, 1, 2, 3, 4, 5, 6, 7, 8};
 
 static const struct sco_client_data connect_recv_success = {
@@ -1313,6 +1382,494 @@ static void test_connect_acl_disc(const void *test_data)
 	test_connect(test_data);
 }
 
+#define RECONNECT_DELAY_MS	100	/* host handles the last event */
+#define RECONNECT_QUIET_MS	500	/* nothing more shall happen */
+#define RECONNECT_LINK_MS	3000	/* a link or a disconnect shall come */
+#define RECONNECT_ACL_MS	5000	/* the idle ACL link shall go */
+
+static void reconnect_end(struct test_data *data, bool ok)
+{
+	if (data->done)
+		return;
+
+	data->done = true;
+
+	/* The first socket is still open if the test ended early */
+	if (data->io_id) {
+		tester_remove_source(data->io_id);
+		data->io_id = 0;
+	}
+
+	if (data->sk >= 0) {
+		close(data->sk);
+		data->sk = -1;
+	}
+
+	if (!ok)
+		tester_warn("Setup commands %u, Disconnect commands %u, "
+				"Synchronous Connection Complete %u",
+				data->setup_cmds, data->disc_cmds,
+				data->sync_complete);
+
+	if (ok)
+		tester_test_passed();
+	else
+		tester_test_failed();
+}
+
+static int sock_error(int sk)
+{
+	int err = 0;
+	socklen_t len = sizeof(err);
+
+	if (getsockopt(sk, SOL_SOCKET, SO_ERROR, &err, &len) < 0)
+		return errno;
+
+	return err;
+}
+
+static short sock_poll(int sk)
+{
+	struct pollfd pfd = { .fd = sk, .events = POLLOUT };
+
+	if (poll(&pfd, 1, 0) < 0)
+		return -1;
+
+	return pfd.revents;
+}
+
+static bool sock_connected(int sk, const char *name)
+{
+	short revents = sock_poll(sk);
+	int err = sock_error(sk);
+
+	if (!err && revents > 0 && (revents & POLLOUT) &&
+				!(revents & (POLLERR | POLLHUP)))
+		return true;
+
+	tester_warn("The %s socket is not connected: %s (%d), poll 0x%04x",
+					name, strerror(err), err, revents);
+	return false;
+}
+
+static bool io_connected(uint32_t cond, int sk, const char *name)
+{
+	if ((cond & TESTER_IO_OUT) &&
+			!(cond & (TESTER_IO_ERR | TESTER_IO_HUP)))
+		return sock_connected(sk, name);
+
+	tester_warn("The %s socket failed: condition 0x%x, %s", name, cond,
+						strerror(sock_error(sk)));
+	return false;
+}
+
+static void reconnect_arm(struct test_data *data, unsigned int ms,
+							timeout_func_t func)
+{
+	if (data->timer_id)
+		tester_remove_source(data->timer_id);
+
+	data->timer_id = timeout_add(ms, func, NULL, NULL);
+}
+
+static bool reconnect_deadline(void *user_data)
+{
+	struct test_data *data = tester_get_data();
+
+	data->timer_id = 0;
+
+	tester_warn("Timed out waiting for the next link event");
+	reconnect_end(data, false);
+
+	return false;
+}
+
+static bool hook_reconnect_sync(const void *buf, uint16_t len, void *user_data)
+{
+	struct test_data *data = tester_get_data();
+	const struct bt_hci_evt_sync_conn_complete *evt = buf;
+
+	if (len < sizeof(*evt) || data->done)
+		return true;
+
+	if (evt->status) {
+		tester_print("Synchronous Connection Complete failed: "
+					"status 0x%02x", evt->status);
+		return true;
+	}
+
+	data->sync_complete++;
+	if (data->sync_complete == 1)
+		data->handle = le16_to_cpu(evt->handle);
+
+	tester_print("Synchronous Connection Complete #%u: handle %u, "
+			"status 0x%02x", data->sync_complete,
+			le16_to_cpu(evt->handle), evt->status);
+
+	return true;
+}
+
+static bool hook_reconnect_acl(const void *buf, uint16_t len, void *user_data)
+{
+	struct test_data *data = tester_get_data();
+	const struct bt_hci_evt_conn_complete *evt = buf;
+
+	if (len >= sizeof(*evt) && !evt->status)
+		data->acl_handle = le16_to_cpu(evt->handle);
+
+	return true;
+}
+
+static void hook_reconnect_cmd(uint16_t opcode, const void *buf, uint8_t len,
+							void *user_data)
+{
+	struct test_data *data = user_data;
+	const struct sco_client_data *scodata = data->test_data;
+	const struct bt_hci_cmd_disconnect *cmd = buf;
+
+	if (opcode == BT_HCI_CMD_SETUP_SYNC_CONN ||
+			opcode == BT_HCI_CMD_ENHANCED_SETUP_SYNC_CONN) {
+		data->setup_cmds++;
+		tester_print("Setup Synchronous Connection #%u",
+							data->setup_cmds);
+	}
+
+	if (opcode != BT_HCI_CMD_DISCONNECT || len < sizeof(*cmd) ||
+			data->sync_complete < 1 ||
+			le16_to_cpu(cmd->handle) != data->handle)
+		return;
+
+	data->disc_cmds++;
+	tester_print("Disconnect for the first link, handle %u",
+							data->handle);
+
+	if (scodata->reconnect == CONNECT_TWICE && !data->closing) {
+		tester_warn("The first link is disconnected while its socket "
+				"is open");
+		reconnect_end(data, false);
+	}
+}
+
+static bool reconnect_connect2(void *user_data);
+
+static bool hook_reconnect_disc(const void *buf, uint16_t len, void *user_data)
+{
+	struct test_data *data = tester_get_data();
+	const struct sco_client_data *scodata = data->test_data;
+	const struct bt_hci_evt_disconnect_complete *evt = buf;
+
+	if (len < sizeof(*evt) || data->done)
+		return true;
+
+	tester_print("Disconnection Complete: handle %u, reason 0x%02x",
+				le16_to_cpu(evt->handle), evt->reason);
+
+	if (le16_to_cpu(evt->handle) == data->acl_handle) {
+		/* The ACL link, once nothing needs it, after the SCO link */
+		if (scodata->reconnect == CONNECT_TWICE && data->closing)
+			reconnect_end(data, data->disc_cmds == 1 &&
+						data->sco_gone && !evt->status);
+		return true;
+	}
+
+	if (le16_to_cpu(evt->handle) != data->handle)
+		return true;
+
+	if (scodata->reconnect == CONNECT_TWICE && data->closing)
+		data->sco_gone = !evt->status;
+
+	if (data->disc_released)
+		return true;
+
+	if (scodata->reconnect == RECONNECT_DURING) {
+		/*
+		 * The emulator has torn the link down; only the event to
+		 * the host is held back.
+		 */
+		data->held_evt = *evt;
+		data->disc_held = true;
+		reconnect_arm(data, 0, reconnect_connect2);
+		tester_print("Holding back the Disconnection Complete");
+		return false;
+	}
+
+	if (scodata->reconnect == RECONNECT_AFTER) {
+		data->disc_released = true;
+		reconnect_arm(data, RECONNECT_DELAY_MS, reconnect_connect2);
+	}
+
+	return true;
+}
+
+static void reconnect_release(struct test_data *data)
+{
+	struct btdev *btdev = vhci_get_btdev(hciemu_get_vhci(data->hciemu));
+
+	data->disc_released = true;
+
+	tester_print("Delivering the held Disconnection Complete");
+	if (btdev_send_event(btdev, BT_HCI_EVT_DISCONNECT_COMPLETE,
+				&data->held_evt, sizeof(data->held_evt))) {
+		tester_warn("Failed to deliver the Disconnection Complete");
+		reconnect_end(data, false);
+	}
+}
+
+static bool reconnect_quiet(void *user_data)
+{
+	struct test_data *data = tester_get_data();
+	const struct sco_client_data *scodata = data->test_data;
+
+	data->timer_id = 0;
+
+	if (scodata->reconnect == CONNECT_TWICE) {
+		if (!sock_connected(data->sk, "first") || data->disc_cmds) {
+			reconnect_end(data, false);
+			return false;
+		}
+
+		/*
+		 * Both sockets closed: the SCO link and then the ACL link
+		 * shall go.
+		 */
+		tester_print("First link still up, closing both sockets");
+		data->closing = true;
+		close(data->sk2);
+		data->sk2 = -1;
+		close(data->sk);
+		data->sk = -1;
+		reconnect_arm(data, RECONNECT_ACL_MS, reconnect_deadline);
+		return false;
+	}
+
+	/* The connect was refused: no link of its own */
+	if (data->setup_cmds != 1 || data->sync_complete != 1 ||
+						data->disc_cmds != 1) {
+		tester_warn("Unexpected commands after the refused connect");
+		reconnect_end(data, false);
+		return false;
+	}
+
+	reconnect_end(data, true);
+	return false;
+}
+
+static bool reconnect_stable(void *user_data)
+{
+	struct test_data *data = tester_get_data();
+
+	data->timer_id = 0;
+
+	reconnect_end(data, sock_connected(data->sk2, "second") &&
+						data->disc_cmds == 1);
+	return false;
+}
+
+static bool reconnect_linked(struct tester_io *io, uint32_t cond,
+							void *user_data)
+{
+	struct test_data *data = tester_get_data();
+
+	data->io2_id = 0;
+
+	if (!io_connected(cond, data->sk2, "second")) {
+		reconnect_end(data, false);
+		return false;
+	}
+
+	/*
+	 * The first link is gone, so the controller reuses its handle: the
+	 * second link is told apart by its own setup and its own completion,
+	 * after the Disconnection Complete of the first.
+	 */
+	if (data->setup_cmds != 2 || data->sync_complete != 2 ||
+						data->disc_cmds != 1) {
+		tester_warn("Second socket connected without a link of its "
+				"own");
+		reconnect_end(data, false);
+		return false;
+	}
+
+	if (!data->disc_released) {
+		tester_warn("Second link before the first one is gone");
+		reconnect_end(data, false);
+		return false;
+	}
+
+	/* The second link shall stay up */
+	reconnect_arm(data, RECONNECT_QUIET_MS, reconnect_stable);
+	return false;
+}
+
+static bool reconnect_connect2(void *user_data)
+{
+	struct test_data *data = tester_get_data();
+	const struct sco_client_data *scodata = data->test_data;
+	const uint8_t *client_bdaddr;
+	struct sockaddr_sco addr;
+	struct tester_io *io;
+	int ret, err;
+
+	data->timer_id = 0;
+
+	if (data->done)
+		return false;
+
+	if (data->sync_complete != 1 || data->setup_cmds != 1) {
+		tester_warn("The first link was not set up as expected");
+		reconnect_end(data, false);
+		return false;
+	}
+
+	if (scodata->reconnect == RECONNECT_DURING &&
+			(!data->disc_held || data->disc_cmds != 1)) {
+		tester_warn("The Disconnection Complete was not held");
+		reconnect_end(data, false);
+		return false;
+	}
+
+	client_bdaddr = hciemu_get_client_bdaddr(data->hciemu);
+	data->sk2 = create_sco_sock(data);
+	if (!client_bdaddr || data->sk2 < 0) {
+		reconnect_end(data, false);
+		return false;
+	}
+
+	memset(&addr, 0, sizeof(addr));
+	addr.sco_family = AF_BLUETOOTH;
+	bacpy(&addr.sco_bdaddr, (void *) client_bdaddr);
+
+	ret = connect(data->sk2, (struct sockaddr *) &addr, sizeof(addr));
+	err = ret < 0 ? errno : 0;
+
+	tester_print("Second connect() returned %d (%s)", ret, strerror(err));
+
+	if (scodata->reconnect == CONNECT_TWICE) {
+		if (ret >= 0 || err != EBUSY) {
+			tester_warn("Expected EBUSY from the second connect()");
+			reconnect_end(data, false);
+			return false;
+		}
+
+		reconnect_arm(data, RECONNECT_QUIET_MS, reconnect_quiet);
+		return false;
+	}
+
+	if (scodata->reconnect == RECONNECT_DURING &&
+				(err == ECONNABORTED || err == EBUSY)) {
+		/* Refused: the caller can connect again later */
+		reconnect_release(data);
+		reconnect_arm(data, RECONNECT_QUIET_MS, reconnect_quiet);
+		return false;
+	}
+
+	if (ret >= 0) {
+		tester_warn("Connected at once, without a link of its own");
+		reconnect_end(data, false);
+		return false;
+	}
+
+	if (err != EINPROGRESS) {
+		tester_warn("Unexpected connect() error: %s", strerror(err));
+		reconnect_end(data, false);
+		return false;
+	}
+
+	/* Connecting: the new link shall come, after the first one is gone */
+	io = tester_io_new(data->sk2);
+	tester_io_set_close_on_unref(io, false);
+	data->io2_id = tester_io_add_watch(io,
+				TESTER_IO_OUT | TESTER_IO_ERR | TESTER_IO_HUP,
+				reconnect_linked, NULL);
+	tester_io_unref(io);
+
+	reconnect_arm(data, RECONNECT_LINK_MS, reconnect_deadline);
+
+	if (scodata->reconnect == RECONNECT_DURING)
+		reconnect_release(data);
+
+	return false;
+}
+
+static bool reconnect_first_connected(struct tester_io *io, uint32_t cond,
+							void *user_data)
+{
+	struct test_data *data = tester_get_data();
+	const struct sco_client_data *scodata = data->test_data;
+
+	data->io_id = 0;
+
+	if (!io_connected(cond, data->sk, "first")) {
+		reconnect_end(data, false);
+		return false;
+	}
+
+	if (data->sync_complete != 1 || data->setup_cmds != 1) {
+		tester_warn("The first link was not set up as expected");
+		reconnect_end(data, false);
+		return false;
+	}
+
+	if (scodata->reconnect == CONNECT_TWICE) {
+		tester_print("First socket connected");
+		reconnect_connect2(NULL);
+		return false;
+	}
+
+	tester_print("First socket connected, closing it");
+	close(data->sk);
+	data->sk = -1;
+
+	/* The Disconnection Complete is the next step */
+	reconnect_arm(data, RECONNECT_LINK_MS, reconnect_deadline);
+
+	return false;
+}
+
+static void test_reconnect(const void *test_data)
+{
+	struct test_data *data = tester_get_data();
+	struct tester_io *io;
+	int sk;
+
+	hciemu_add_hook(data->hciemu, HCIEMU_HOOK_POST_EVT,
+					BT_HCI_EVT_CONN_COMPLETE,
+					hook_reconnect_acl, NULL);
+	hciemu_add_hook(data->hciemu, HCIEMU_HOOK_POST_EVT,
+					BT_HCI_EVT_SYNC_CONN_COMPLETE,
+					hook_reconnect_sync, NULL);
+	hciemu_add_hook(data->hciemu, HCIEMU_HOOK_POST_EVT,
+					BT_HCI_EVT_DISCONNECT_COMPLETE,
+					hook_reconnect_disc, NULL);
+	hciemu_add_central_post_command_hook(data->hciemu,
+					hook_reconnect_cmd, data);
+
+	sk = create_sco_sock(data);
+	if (sk < 0) {
+		tester_test_failed();
+		return;
+	}
+
+	if (connect_sco_sock(data, sk) < 0) {
+		close(sk);
+		tester_test_failed();
+		return;
+	}
+
+	data->sk = sk;
+
+	io = tester_io_new(sk);
+	tester_io_set_close_on_unref(io, false);
+
+	data->io_id = tester_io_add_watch(io,
+				TESTER_IO_OUT | TESTER_IO_ERR | TESTER_IO_HUP,
+				reconnect_first_connected, NULL);
+
+	tester_io_unref(io);
+
+	tester_print("Connect in progress");
+}
+
 static void test_sco_ethtool_get_ts_info(const void *test_data)
 {
 	struct test_data *data = tester_get_data();
@@ -1530,6 +2087,18 @@ int main(int argc, char *argv[])
 					&connect_failure_reset, setup_powered,
 					test_connect_acl_disc);
 
+	test_sco_full("eSCO CVSD - Reconnect After Disconnect",
+					&reconnect_after, setup_powered,
+					test_reconnect, false, false, false, 5);
+
+	test_sco_full("eSCO CVSD - Reconnect During Disconnect",
+					&reconnect_during, setup_powered,
+					test_reconnect, false, false, false, 5);
+
+	test_sco_full("eSCO CVSD - Connect Twice",
+					&connect_twice, setup_powered,
+					test_reconnect, false, false, false, 8);
+
 	test_sco_11("SCO CVSD 1.1 - Success", &connect_success, setup_powered,
 							test_connect);
 

base-commit: 736384fcdc45dc343c8109317510f4e2a31bd7fb
-- 
2.43.0
```

## 9. Questions for you

1. **Your verdict** on 1/2, on 2/2 and on the BlueZ test, separately: send as is, send after the changes you name, or
   do not send. Please disagree with anything here you think is wrong.
2. **The central question (§3).** Does 2/2 close the third row of the table, a worker that has read no holder but has
   not yet set `abort_reason`, in every interleaving? Please give the argument, or an interleaving in which a
   `connect()` is still reported connected on an aborting connection.
3. **`work_busy()`.** Is relying on `WORK_BUSY_RUNNING` sound here, given its documentation ("unreliable and only useful
   as advisory hints or for debugging") and given `get_work_pool()`? Would a Bluetooth or workqueue maintainer accept
   it? If not, what would you use instead without sleeping under `hdev->lock`: a flag set by `hci_conn_timeout()`, a
   re-check under a lock the worker also takes, or another design?
4. **Ordering.** Are `READ_ONCE()`/`WRITE_ONCE()` on `abort_reason`, plus the `pool->lock` ordering inside
   `work_busy()`, enough? Should the other plain readers of `abort_reason` change too, here or in a separate patch?
5. **The stable lines.** Does the argument hold on the workqueue code of 6.18.y and 7.3.y, where 2/2 would be
   backported? We did not check.
6. **Hold accounting on the refusal paths.** Check 1 drops the ACL hold. Check 2 drops the caller's SCO hold, which for a
   connection without a link is the hold `hci_conn_link()` took, and leaves the new link with the aborting connection
   for `hci_conn_del()` to release. Is every count right?
7. **The behaviour difference (§4).** Does one `ECONNABORTED` where base and v1 would succeed count as taking away
   behaviour that works today? Accept, mention in the cover letter, or change v2?
8. **The sentence in §5.** Is our rewording right? Give yours, or say the sentence should go.
9. **The stable trailer (§6):** (a) or (b), and why. Is 1/2's `# 6.6.x` right?
10. **Testing (§7).** Is it enough for what the messages and the cover letter claim? What would you run before
    sending, for example a stress run without debug delays, KCSAN, or a stable tree?
11. **The BlueZ test.** Is it sound? In particular, "Reconnect During Disconnect" accepts `ECONNABORTED`, `EBUSY` or a
    link of its own: is that the right set?
12. **Anything else** a maintainer would bounce, or that you would change.

## 10. Answer format

**Part A, verdicts:**
- **Kernel 1/2:** send as is / send after changes / do not send, with each change you want.
- **Kernel 2/2:** the same.
- **BlueZ test:** the same.

**Part B:** answers to the questions in §9, in order and numbered. If you skip one, say so.

**For every claim you check:** say how you checked it and against which tree or commit, so we can repeat it. Mark
what you took from this document without checking.

## Trees, if you check yourself

- **Kernel, as the text below is written:** bluetooth-next `37d36a7c7d904fe7f4151c575ddebe2111a7cad1` (2026-12-08).
  **Today's tip:** `eaf13bbb92d9` (2026-12-17); the patches apply there unchanged (section 0). Both are mirrored at
  `github.com/bluez/bluetooth-next`. Files: `net/bluetooth/hci_conn.c` (`hci_connect_sco()`, `hci_conn_link()`,
  `hci_conn_timeout()`, `hci_abort_conn()`), `include/net/bluetooth/hci_core.h` (`hci_conn_hold()`,
  `hci_conn_drop()`), `net/bluetooth/sco.c` (`sco_connect()`), `net/bluetooth/hci_sync.c` (`hci_cmd_sync_clear()`,
  `hci_cancel_connect_sync()`), `kernel/workqueue.c` (`process_one_work()`, `work_busy()`, `__cancel_work()`).
- **The old base of the deadlock runs:** bluetooth-next `da3cc02587c6` (without `f99caa0d2467`).
- **BlueZ:** master `736384fcdc45dc343c8109317510f4e2a31bd7fb` (the test's stated base); it also applies to
  `96e805a6b6bb`.
