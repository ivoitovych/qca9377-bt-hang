# CO-02 v1: a "do not apply" note on its thread — the agreed text, round 4 (2026-12-05)

**Self-contained.** Everything needed is below; no other document has to be read.

**Where this stands:**
- **Round 1:** six reviewers agreed to send the note now, as one reply to the cover letter, to the list and the six
  original recipients, without waiting for v2. They found two factual errors and several overstatements.
- **Cross-review 1:** each reviewer read the other five, which settled most of the remaining wording.
- **Round 3:** four approved the text as is, and two asked for one clause.
- **Cross-review 3:** all six agreed on the form of that clause. Five said no further round is needed; the sixth is
  satisfied either way.

Section 0 lists every change and why. The note in section 5 is the agreed text; its dry run is in section 5 too. This
page also carries every correction the reviewers asked for in the supporting record (sections 0, 2, 3 and 4). In
earlier rounds those were noted but not yet applied.

**What we ask, briefly:**
1. Is the note in section 5 still what you approved? If not, name the difference.
2. Is anything in the corrected record (sections 0 to 4) still wrong?

**Settled, reopen only for a new reason:**
- **No `stable@vger.kernel.org`:** four to two after cross-review 1, and both "yes" reviewers called it optional.
- **No `hci_conn_del()` sentence in the mail:** five to one; it is kept for the v2 cover.
- **The clause** "On kernels without f99caa0d2467, hci_cmd_sync_clear() holds that mutex …, which takes
  hdev->lock": all six in cross-review 3.

For every claim you check yourself, say against what (a tree and commit, a lore link, a file). Disagree with us
wherever you think we are wrong. We will run as many rounds as it takes for every reviewer to be satisfied.

## 0. What round 1 found, and what changed

Each point was checked here before acting: Linus's master fetched at `28a23309c8e4` (2026-12-04), bluetooth-next at
`da3cc02587c6` and `738af1958d2e`, stable at 7.3.7 and 6.18.66, and v1's cover read from the lore archive.

| # | finding (reviewers) | check | change |
|---|---|---|---|
| 1 | **`f99caa0d2467` is already in mainline** (R1, R2, R7). The note said "mainline … does not have that commit yet" | **Confirmed:** `git merge-base --is-ancestor f99caa0d2467 28a23309c8e4` is true; it came in with the Bluetooth fixes merge `0a0ed7e313b8` (2026-12-01), after v7.4-rc5. We had checked only the rc5 tag | The note now says it is in bluetooth-next and mainline (merged after v7.4-rc5), and names 7.3.y and 6.18.y as the exposed trees |
| 2 | "The stable trees this series is tagged for" names no tree, and patch 1's `# 6.6.x` does not apply to patch 3 (R1, R3, R7) | Patch 3's `Fixes: e6720779ae61` is in 6.13 and later. v1's own cover named 6.18.y and 7.2.y for patches 2 and 3 | The note names 7.3.y and 6.18.y, "as of 7.3.7 and 6.18.66". *(Corrected in round 4: this row said the note also states that `f99caa0d2467` has no `Cc: stable`; the final note does not.)* |
| 3 | "bluetooth-next no longer hangs" reads as if the maintainer's tree used to hang, and our 12-03 runs were not an isolated test of `f99caa0d2467` (R3, R6, R7, R8) | Agreed. The code change itself shows the cycle is removed | The note says the commit "removes that lock cycle" |
| 4 | Say that the hang was never seen without the delays (R1, R2, R6; R3 thinks "debug-only delays" suffices) | Majority, and the fact is ours | Added: "I have not seen the hang without those delays." |
| 5 | "A v2 follows" and "v2 folds" commit to a design not yet reviewed (R2, R6, R7) | Agreed | "I will send a v2", "I plan to fold" |
| 6 | Patch 3's message cites `hci_conn_del()`'s wait as precedent; a maintainer will ask why that one is safe (R1, R6) | **Confirmed:** in `hci_unregister_dev()` (`hci_core.c`, da3cc02587c6) `hci_cmd_sync_clear()` runs before `hci_dev_do_close()`, and `hci_dev_close_sync()` takes `hdev->lock` (`hci_sync.c:6087`) and flushes the connections (`:6099`) after it | One sentence added to the details. *Superseded by row 16: removed again; kept for the v2 cover* |
| 7 | "calls cancel_delayed_work_sync() on a running hci_conn_timeout()" is inexact: it is called unconditionally and waits if the worker runs (R3) | Agreed | Reworded |
| 8 | **Our trace named the wrong helper:** `hci_abort_conn()` calls `hci_cmd_sync_run_once()`, not `hci_cmd_sync_queue_once()` (R1, R2, R3, R6, R7, R8) | **Confirmed:** `hci_conn.c:3343` at da3cc02587c6 | Corrected in section 2. The note never named the helper |
| 9 | `da3cc02587c6` is dated 2026-11-12, not 2026-11-15 (R1) | Its commit date is 2026-11-12; 11-15 was when the trace was made | Section 2 says both |
| 10 | Our "v1 applied as sent is safe on bluetooth-next" is broader than the evidence (R2, R8) | Agreed: the evidence is that this cycle is gone | Section 3 reworded |
| 11 | Lockdep's silence is weaker evidence than we presented: it does track this wait, but disables itself at its first report, which was the pre-existing inversion (R6) | Agreed | Section 2 reworded; we claim nothing from lockdep either way |
| 12 | Line numbers "do not match" `da3cc02587c6` (R8) | **Not confirmed:** R1, R3 and R6 found 871, 684, 686, 9248 and 9259 matching, and `git grep` here gives `hci_conn.c:3343` for the `run_once` call. R8 later withdrew the objection: its web viewer's displayed positions were not the file's line numbers. How the viewer arrived at them is not known. *(Corrected in round 4: this row guessed "another revision", and the round-3 page guessed "blank lines dropped"; removing all blank lines gives 537, 693 and 7319, so that guess was wrong too, as R1, R6 and R7 counted)* | Unchanged |
| 13 | "The details, for anyone interested" can go (R2) | Kept: the order of request, outcome, then details is the operator's, and the others agree with it | Unchanged |

**The cross-review (each reviewer read the other five) changed four more things:**

| # | finding | change |
|---|---|---|
| 14 | Withdraw all three patches in so many words, so that patch 1 is not read as still on offer (R2, R7, R8) | "Please do not apply any of the three patches in this series." |
| 15 | Own the wrong safety claim (R2, R3, R7, R8) | "I was wrong to say in 3/3 that the wait is safe under hdev->lock." |
| 16 | Drop the `hci_conn_del()` sentence from the mail (R1, its proposer, and R3, R6, R7, R8; R2 would keep one short sentence) | Removed. It stays in this record and goes into the v2 cover if asked |
| 17 | Report the runs as observed, not as "hung" (R1, R2, R7, R8) | "all three v1 runs … reached the 100-second limit without completing; all three base runs … completed" |

**Round 3 and its cross-review changed one clause:**

| # | finding | change |
|---|---|---|
| 18 | Read alone, "which hci_cmd_sync_clear() holds" describes current bluetooth-next and mainline, where it is no longer true (R6, R7 in round 3; R1 too after cross-review) | **Agreed by all six:** "The worker's hci_abort_conn() can block on cmd_sync_work_lock. On kernels without f99caa0d2467, hci_cmd_sync_clear() holds that mutex during controller removal while invoking destroy callbacks such as add_ext_adv_params_complete(), which takes hdev->lock." |
| 19 | Which form: "Before f99caa0d2467 … held" (R3, R7) puts 7.3.y and 6.18.y in the past, though they still hold the mutex today (R6). Meanwhile "without f99caa0d2467, … holds … while callbacks … take hdev->lock" could read as if the callback stopped taking the lock (R1) | The conditional present with "which takes hdev->lock" as its own clause (R2, R8) answers both |
| 20 | Anchor the test commit (R1, R2, R6; R3 harmless; R7 and R8 not needed) | "bluetooth-next da3cc02587c6, which predates f99caa0d2467" |
| 21 | Keep "the 100-second limit" (R1); R6's "a" was optional | "the" |

**Two disputes settled from the trees:**
- **The line numbers are right.** `git grep` at `da3cc02587c6` gives `hci_sync.c:684` and `:871` for the
  `cmd_sync_work_lock` acquisitions and `mgmt.c:9248` / `:9259` for `add_ext_adv_params_complete()` and its lock.
  R8 withdrew its objection: its web viewer's displayed positions were not the file's line numbers, by a mechanism
  nobody reproduced. *(Corrected in round 4: the round-3 page said they matched a copy with the blank lines dropped.
  Removing all blank lines gives 537, 693 and 7319, so that was wrong.)*
- **Patch 1's `# 6.6.x` stands.** 6.6.y carries `adb90cd0f9f7` ("Bluetooth: SCO: fix race conditions in
  sco_sock_connect()"), the backport of `8a5b0135d4a5`, so R1's objection from `v6.6.99` is answered (R6, R7).

**Rejected, with the reason:** "Please do not backport the wait ahead of f99caa0d2467" (R1, round 1). It could be read
as permission to take v1 after that commit, and the request is to take none of it (R2, R6, R8).

**For v2, not for this mail:**
- v2 must show that refusing, rather than waiting, still closes the race patch 3 closed: a worker that has seen no
  holder but has not yet set `abort_reason` (R8);
- whether the v1 runs on the current tip are lockdep-clean (R6).

**`stable@vger.kernel.org`: not in Cc.**
- **Round 1 split three to three.** For: R2, R3, R7 (the patches went to stable, and backport safety is the reason).
  Against: R1, R6, R8.
- **After the cross-review it is four to two against.** R2 and R3 changed to no; R8 changed to yes. Both remaining
  "yes" reviewers call it optional. Round 3 and its cross-review kept it out.
- **The reasons:**
  - the stable team acts on mainline commits, and none of v1 is in any tree;
  - the cover letter, which this is a reply to, never went to stable. (Patches 1 to 3 did. *Corrected in round 4:
    this said the whole thread never went to stable.*)
  - the stable hazard is stated in the text, for the people who would apply the series.
- **Sending mechanics:** `git send-email --suppress-cc=all` with explicit `--to` and `--cc`, so no trailer adds
  stable back. A dry run checks the recipient list first.

## 1. The series

**"[PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse"**, sent 2026-10-27 17:50 +0100 to linux-bluetooth.
- **Recipients, as archived on lore** (the cover's own headers): To `linux-bluetooth@vger.kernel.org`; Cc Marcel
  Holtmann `<marcel@holtmann.org>`, Luiz Augusto von Dentz `<luiz.dentz@gmail.com>`, Cen Zhang `<zzzccc427@gmail.com>`,
  Aldo Ariel Panzardo `<qwe.aldo@gmail.com>`, Hitalo Souza `<enghitalo@gmail.com>`, Pauli Virtanen `<pav@iki.fi>`.
  `stable@vger.kernel.org` was on patches 1 to 3, not on the cover. The note goes to the same list and six people.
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
under hdev->lock. For a SCO connection, hci_conn_timeout() does not take that lock". The second statement is true, but
it does not make the wait safe, so the first is wrong. *(Corrected in round 4: this said "That statement is true".)*
The lock cycle, traced by file:line on 2026-11-15 on bluetooth-next `da3cc02587c6` (a commit of
2026-11-12):

1. `connect()` holds `hdev->lock` and waits for the running `disc_work` (`hci_conn_timeout()`).
2. `hci_conn_timeout()` → `hci_abort_conn()`. For SCO, `hci_cancel_connect_sync()` returns `-ENOENT` without taking
   the lock, so `hci_abort_conn()` goes on to `hci_cmd_sync_run_once()` (`hci_conn.c:3343`) →
   `hci_cmd_sync_lookup_entry()`, which takes `cmd_sync_work_lock` (`hci_sync.c:871`). That happens before
   `hci_cmd_sync_run()`'s `HCI_RUNNING` test, so unregistering does not avoid it. *(Round 1 corrected the helper: the
   first version of this page said `hci_cmd_sync_queue_once()`.)*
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
- **No lockdep evidence either way.** Lockdep reported a two-lock inversion (`cmd_sync_work_lock` against
  `hdev->lock`, through `add_ext_adv_params_complete()` and `mgmt_set_powered_complete()`) on every kernel, base
  included; that is the inversion `f99caa0d2467` fixes. Lockdep does track a wait on a work item, but it switches
  itself off after its first report, so its silence about the SCO chain proves nothing.
- **What establishes the cycle:** the source, step by step as above. The instrumented runs support that diagnosis:
  v1's timeouts against base's completions, and the withdrawn first v2's trace. A timeout alone does not prove its
  cause. *(Corrected in round 4: this said "The deadlock here is shown by the hang only".)*
- **No run hit the window without the debug delays.** How likely it is in the field is not known.

## 3. What fixes the cycle, and where it is

`f99caa0d2467` ("Bluetooth: hci_sync: invoke destroy callbacks outside lock", Zheng Shuhao, 2026-11-21; message
verbatim in section 7) runs the destroy callbacks after releasing `cmd_sync_work_lock`. That changes step 3: the
callbacks no longer run under the mutex. Step 4's callback still takes `hdev->lock`, but nothing in the cycle now holds
`cmd_sync_work_lock` while waiting for it, so the cycle is broken. *(Corrected in round 4: this said the commit
"removes step 4".)* On the
bluetooth-next tip of 12-03 (`738af1958d2e`), v1 with the same debug kernel completed all 44 cases in 3 of 3 runs; we
read that as this commit removing the cycle, not as a separate measurement of it.

| tree | has `e6720779ae61` (patches 2 and 3 fix it) | has `f99caa0d2467` |
|---|---|---|
| bluetooth-next (`738af1958d2e`) | yes | yes |
| mainline master (`28a23309c8e4`, 2026-12-04) | yes | **yes**, through the merge `0a0ed7e313b8` of 2026-12-01 |
| mainline v7.4-rc5 (2026-11-29) | yes | no |
| 7.3.y (7.3.7), 6.18.y (6.18.66) | yes | **no** |
| 6.12.y, 6.6.y, 6.1.y | no | no |

**So:** on a tree with `f99caa0d2467`, this cycle is gone. That is not evidence that no other deadlock involves the
same wait, and we do not claim it. v1's patches 2 and 3 would reach 7.3.y and 6.18.y, which lack `f99caa0d2467`, and
that commit has `Fixes:` but no `Cc: stable`, so whether and when stable takes it is open.

## 4. What we intend to do next

The note says "I will send a v2" and "I plan to fold". The v2 candidate exists (patch 1 plus a folded 2/2 that refuses
instead of waiting), built and tested on bluetooth-next `738af1958d2e`. It needs its own review round before it is
sent, with the two points listed for v2 in section 0; this note is not meant to wait for that. *(Corrected in round 4:
this said "three points".)*

## 5. The note, exactly as it would be sent

(`git send-email --in-reply-to`, the sender's identity, the seven recipients in section 1 given explicitly.)

**Its order is deliberate,** for a maintainer who reads a hundred mails a day:
1. the request and the outcome ("do not apply", "I will send a v2");
2. what happened in one paragraph: found while reworking, where it matters and where it does not, and what v2 does;
3. only then the technical details, for a reader who wants them.

**Not yet posted:** the lore archive, refreshed 2026-12-05 about 07:25 +0100, shows only v1's cover and the CI bot's
reply on the thread.

**Dry run** (`git send-email --dry-run --confirm=never --suppress-cc=all`, 2026-12-05 07:26 +0100), `Result: OK`:

```
RCPT TO:<linux-bluetooth@vger.kernel.org>
RCPT TO:<marcel@holtmann.org>
RCPT TO:<luiz.dentz@gmail.com>
RCPT TO:<zzzccc427@gmail.com>
RCPT TO:<qwe.aldo@gmail.com>
RCPT TO:<enghitalo@gmail.com>
RCPT TO:<pav@iki.fi>
To: linux-bluetooth@vger.kernel.org
Cc: Marcel Holtmann, Luiz Augusto von Dentz, Cen Zhang, Aldo Ariel Panzardo, Hitalo Souza, Pauli Virtanen
Subject: Re: [PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse
In-Reply-To: <20261027165009.2401154-1-yaroslav.voytovych@gmail.com>
References: <20261027165009.2401154-1-yaroslav.voytovych@gmail.com>
```

The agreed text (headers as in the file; the body is what goes out):

```
Subject: Re: [PATCH 0/3] Bluetooth: hci_conn: fix SCO connection reuse
In-Reply-To: <20261027165009.2401154-1-yaroslav.voytovych@gmail.com>

Please do not apply any of the three patches in this series. I will
send a v2.

While reworking the series into v2, I found that the wait added by
patch 3/3 can deadlock when the controller is removed at the same
time. f99caa0d2467 ("Bluetooth: hci_sync: invoke destroy callbacks
outside lock") breaks that lock cycle and is in bluetooth-next and in
mainline (merged after v7.4-rc5), but 7.3.y and 6.18.y, as of 7.3.7
and 6.18.66, still lack it. I plan to fold 2/3 and 3/3 into one patch
that does not wait.

The details, for anyone interested: I was wrong to say in 3/3 that
the wait is safe under hdev->lock. The call
cancel_delayed_work_sync(&sco->disc_work) can wait for a running
hci_conn_timeout() while sco_connect() holds hdev->lock. The worker's
hci_abort_conn() can block on cmd_sync_work_lock. On kernels without
f99caa0d2467, hci_cmd_sync_clear() holds that mutex during controller
removal while invoking destroy callbacks such as
add_ext_adv_params_complete(), which takes hdev->lock.

With debug-only delays that widen the window, all three v1 runs on
bluetooth-next da3cc02587c6, which predates f99caa0d2467, reached the
100-second limit without completing; all three base runs with the
same delays completed. I have not seen the hang without those delays.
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
