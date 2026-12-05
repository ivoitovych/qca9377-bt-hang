# CO-44: the complete record, a final review, and a research task on `Cc: stable` (2026-12-05)

**Self-contained.** Everything needed is in this document; nothing else has to be read. It has two parts:

- **Part A — review.** The whole of CO-44: the bug, where it came from, how it was found, the fix and its logic, the
  test, every measurement, every review round and what it changed, and the two patches exactly as they would be sent.
  We ask for your verdict on each patch.
- **Part B — research.** Whether the kernel patch should carry `Cc: stable@vger.kernel.org`. We do not want an
  opinion here; we want a decision based on evidence: the rules, the practice of this subsystem's contributors and
  maintainers, and the record of what actually happened to comparable patches, including patches that did not apply
  cleanly to the stable branches. Part B gives you a verified starting dataset and asks specific questions.

**How to answer.** For every claim you make, say whether you checked it yourself (and against what: a tree and commit,
a lore URL, a file) or took it from this document. Disagree with us, with earlier reviewers, or with the framing of a
question wherever you think we are wrong. Small corrections are welcome.

---

# Part A — CO-44: "Bluetooth: MGMT: Report a timed out command as MGMT_STATUS_TIMEOUT"

## A1. The problem

When a Bluetooth controller stops answering, MGMT commands that wait for an HCI command fail with **Authentication
Failed (0x05)**, although no authentication took place. Examples: Set Powered, Add UUID, Remove UUID, Set Device Class.

**Seen on a laptop** (QCA9377 USB controller, USB ID `13d3:3503`, Ubuntu kernel 7.0.0-42) on 2026-11-12 at 18:03.
The controller had stopped answering after a runtime resume. The kernel timed out a Write Class of Device sent during
Remove UUID:
- btmon: `Remove UUID (0x0011) ... Status: Authentication Failed (0x05)`;
- bluetoothd, three times: `Failed to remove UUID: Authentication Failed (0x05)`.

The controller's failure itself is a separate problem, investigated separately. This patch is about the wrong status:
a user or a developer reading "Authentication Failed" looks for a pairing or key problem that does not exist.

**The same misleading text in public reports,** each next to an HCI command timeout, none diagnosed as a
status-mapping problem:
- two distribution forum posts (2025): "Failed to add UUID: Authentication Failed (0x05)" with "Opcode 0x0c24 failed:
  -110" (0x0c24 is Write Class of Device; -110 is -ETIMEDOUT);
- two GitHub issues (2026): "Failed to set mode: Authentication Failed (0x05)" with a "tx timeout";
- a linux-bluetooth thread about a QCA6390 (2024-04-04);
- a 2022 BlueZ patch whose author writes that Set Powered "returns Authentication Failed because disconnection takes
  too long".

## A2. Where the bug came from

- **The commit:** `161510ccf91c` ("Bluetooth: hci_sync: Make use of hci_cmd_sync_queue set 1", Luiz Augusto von
  Dentz, 2021-10-27, merged for **v5.17-rc1**). It introduced `mgmt_errno_status()`, the table that turns an errno
  from the synchronous command path into an MGMT status, with `-ETIMEDOUT` → `MGMT_STATUS_AUTH_FAILED` from its
  first line.
- **Why that value:** no reason is given. The entry is present from the series' first RFC (2021-05-27) and unchanged
  through v8. Nobody commented on it; the only related review comment was about using errno values at all.
- **Later changes to the function** left the entry alone. In mainline since then: `c0bb764fc082` (Shuai Zhang,
  2026-10-14: `-ECANCELED` → CANCELLED) and `7eac80614300` (Tobias Wilken, 2026-11-02: `-ERFKILL` → RFKILLED). Part
  B uses both.
- **Which kernels have the bug:** v5.17 and later. `git grep mgmt_errno_status v5.16 -- net/bluetooth/mgmt.c` finds
  nothing, and v5.17 has it. The supported stable branches that have it: 7.3, 6.18, 6.12, 6.6 and 6.1
  (`git merge-base --is-ancestor 161510ccf91c v6.1` is true). 5.15 and 5.10 are unaffected.
- **Competing patches:** none on lore (its git archive, since 2021-05) or patchwork.

## A3. How the wrong status arises

1. An MGMT command queued on the synchronous command path (`hci_cmd_sync_queue()`) sends an HCI command and waits.
2. If the controller does not answer, the wait fails with **-ETIMEDOUT**. There are two routes: the waiter's own
   expiry in `__hci_cmd_sync_sk()`, or `hci_cmd_timeout()` (2 s, `HCI_CMD_TIMEOUT`) cancelling with `ETIMEDOUT`.
3. A controller that *does* answer with HCI status 0x08 (Connection Timeout) or 0x10 (Connection Accept Timeout,
   "Host Timeout") also becomes -ETIMEDOUT: `bt_to_errno()` turns exactly those two into `ETIMEDOUT`.
4. The command's completion calls `mgmt_status(err)`. A negative value goes to `mgmt_errno_status()`, which says
   `MGMT_STATUS_AUTH_FAILED` (0x05). A positive HCI status goes to `mgmt_status_table[]`, which maps 0x08 and 0x10 to
   `MGMT_STATUS_TIMEOUT` (0x08).

**So the file disagrees with itself:** the same HCI timeout is "Timeout" through the table and "Authentication
Failed" through the errno route. The pairing path reports a timed-out connection as Timeout already
(`hci_conn_failed(conn, bt_status(err))`, and `bt_status(-ETIMEDOUT)` is 0x08).

**BlueZ's documentation** (`doc/btmon-mgmt.rst`) defines 0x05 as "Pairing or authentication procedure failed" and
0x08 as a timeout.

## A4. The fix, and what it does not change

**The fix:** one line in `mgmt_errno_status()`, `-ETIMEDOUT` → `MGMT_STATUS_TIMEOUT`.

**Why there:** it is the only errno-to-status map in `net/bluetooth`. Fixing it there corrects every caller at once;
per-command fixes in Set Powered, Add/Remove UUID and Set Device Class would duplicate the policy and miss others.

**What changes:** every MGMT command whose failure reaches `mgmt_errno_status()` as -ETIMEDOUT now reports 0x08
instead of 0x05. That includes the HCI 0x08 and 0x10 answers converted by `bt_to_errno()`, which now agree with the
table.

**What does not change:**
- **The direct mapping of HCI status codes in `mgmt_status_table[]`.** Pairing results take a `u8` HCI status into
  that table (`pairing_complete_cb()`, `le_pairing_complete_cb()`, `mgmt_connect_failed()`, the PIN and
  user-confirm completions). A real HCI Authentication Failure (0x05) becomes `-EACCES` in `bt_to_errno()`, not
  -ETIMEDOUT, so the patch cannot relabel a real authentication failure.
- **`pair_device()`'s own hand-mapped errors** (Busy, Rejected, Not Supported, Connect Failed).
- **Other HCI timeouts** that `bt_to_errno()` does not turn into ETIMEDOUT: LMP Response Timeout (0x22, `ENOSYS`) and
  Advertising Timeout (0x3c, `EHOSTDOWN`) already come out as `MGMT_STATUS_FAILED` and stay so.

**Decided against, with reasons:**
- **A `-EACCES` case as well:** `bt_to_errno()` maps both Authentication Failure (0x05) and Pairing Not Allowed
  (0x18) to EACCES, and the table maps those to `AUTH_FAILED` and `REJECTED`. No single `-EACCES` value is right, so
  CO-44 stays one line.
- **A `Link:` to a lore report:** none of the reviewers could open the candidates on lore's web pages, so it was
  dropped.

**One existing test case changes status, with the same verdict:** mgmt-tester "Get Conn Info - Power off". Its Read
RSSI times out during the power-off; the reply goes from 0x05 to 0x08. The case expects 0x0f and is declared
`fail_tolerant`, so it logs the mismatch and passes on both sides. The new value is the more accurate of the two.

## A5. Who sees the change

**bluetoothd:**
- Mode and power replies branch only on `MGMT_STATUS_RFKILLED` (`set_mode_complete()` in `src/adapter.c`). Every
  other status becomes D-Bus `org.bluez.Error.Failed` with the status text. So the error *name* is unchanged and its
  *text* goes from "Authentication Failed" to "Timeout".
- The bonding code branches on `MGMT_STATUS_AUTH_FAILED` (a PIN retry in `bonding_attempt_complete()`;
  `device_bonding_complete()`). It also branches on `MGMT_STATUS_TIMEOUT` in `new_authentication_return()`
  (`src/device.c`), mapping it to `org.bluez.Error.AuthenticationTimeout`. That function's two callers both answer a
  pending bonding request, whose status comes from the pairing callbacks through the unchanged table. So none of
  these paths changes.
- `src/shared/mgmt.c` produces `MGMT_STATUS_TIMEOUT` itself when a request with a userspace timeout expires.

**mgmt-tester:** seven `AUTH_FAILED` expectations, all on pairing rejects (unchanged); the new case.

**Other programs checked:** Qt's `bluetoothmanagement.cpp`, python-btsocket, bleno, the Android HAL, paypal/gatt and
the Rust btmgmt crate. None branches on 0x05 for these commands; at most a decoded name changes. This is a sample, not
a proof.

## A6. The regression test

A new mgmt-tester case, "Set Device Class - Timeout 1". The emulated controller does not answer Write Class of Device:
a `HCIEMU_HOOK_PRE_CMD` hook returns false, so `handler_callback()` in `emulator/btdev.c` returns before
`default_cmd()`, and no Command Status or Command Complete is sent.

The case is sound because:
- **It needs two conditions:** the drop, and the MGMT reply. The hook completes its condition once, through the
  existing `expect_hci_command_done`, and keeps dropping every later Write Class of Device. That field's only user,
  `command_hci_callback()`, is installed only when `.expect_hci_command` is set, and this case leaves it unset.
- **The reply must be exact:** status `MGMT_STATUS_TIMEOUT` and three zero bytes of class.
  `mgmt_class_complete()` returns `hdev->dev_class` with the error, and the class never changed.
  `command_generic_callback()` fails the case on any other status, length or content.
- **It cannot pass on a timeout made in user space:** `mgmt_send()` passes timeout 0, and BlueZ's own timeout reply
  carries zero bytes, not three.
- **A failed hook install fails the case at once** (`hciemu_add_hook() < 0`, as the in-tree caller at
  `mgmt-tester.c:12990` does). On the one path that check misses (`hciemu_add_hook()` returns 0 when there is no
  btdev), the open condition still fails the case.
- **Timing:** 5 s case timeout, against the kernel's 2 s HCI timeout. The tester's timer starts at "init", before
  pre-setup, so the real margin is 3 s minus setup. The measured cases take 2.04 to 2.09 s on every tree.

**Sending:** a separate `[PATCH BlueZ]` mail, the same day as the kernel mail. Below `---` it gives the kernel patch's
lore link and asks the maintainer to apply it only once the fix is in bluetooth-next. Applied earlier, the case
would fail in every other kernel patch's CI run, because that CI runs BlueZ master's mgmt-tester. Precedent: the
RFKILLED fix and its mgmt-tester case were sent the same day, and the maintainer applied the kernel fix minutes
before the test.

## A7. How it was developed and reviewed

| date | step |
|---|---|
| 2026-11-12 | The laptop incident; bluetoothd logs the wrong status. |
| 2026-11-13 | Cause traced; first patch and test; QEMU A/B on bluetooth-next `da3cc0258`: mgmt-tester 526+1 → 527. Prior-art search (no competing patch, six user reports). Four outside reviews, then a fifth: all agree on the fix and on `Fixes: 161510ccf91c`. The `-EACCES` question was traced and rejected (A4). |
| 2026-11-14 | Send package with checks and `git send-email` dry runs; the test now asserts that the hook saw the command. |
| 2026-11-23 | Review round of five. The message was shortened to lead with the user-visible error; "if it was deliberate, please say" was cut; the `Link:` was dropped; `Cc: stable` split three for, two against, and was left out; same-day BlueZ mail agreed. Retested on bluetooth-next `cf357cfc025e` and 7.3.5 to 6.1.192. |
| 2026-11-27 | Retested on seven trees (bluetooth-next `f57f78086ab5`, v7.4-rc4, 7.3.6 to 6.1.193): 0/3 → 3/3 on each; all eleven CI testers unchanged otherwise. |
| 2026-12-03 | Retested on the day's seven tips (below); focused review request written. |
| 2026-12-04 | Focused round 1, five reviewers; then each read the other four answers (a cross-review). Diff approved by all five. The message was narrowed and the test hardened (below); retested with the final test. |

**What round 1 and its cross-review changed** (each finding was checked against the source before acting):
- **The message:**
  - "can fail with";
  - "MGMT commands that report -ETIMEDOUT through mgmt_errno_status() …";
  - "The direct mapping of HCI status codes in mgmt_status_table[] is unchanged." This replaces a sentence about
    pairing results that claimed more than had been checked. "Direct" matters, because HCI 0x08 and 0x10 do change
    once converted to an errno.
  - The btmon quote rewrapped, and "The wrong status reproduces in QEMU …".
- **The testing note:**
  - "doc/tester.config, which enables KASAN and lockdep": the file already sets `CONFIG_KASAN`, `CONFIG_LOCKDEP` and
    `CONFIG_PROVE_LOCKING`, so the earlier "plus" was wrong;
  - hung-task named; "to be submitted to BlueZ separately"; the BlueZ revision named.
- **The test:**
  - The drop is counted once. Before, two dropped commands could have met both conditions and passed the case without
    reading the reply. No such resend exists today, but a regression test must not depend on that.
  - A self-removing hook was rejected, because a controller that answers a second command is a different fault.
  - The hook's return is checked, and the dependency note was added.
- **Not changed, by agreement:** the diff, the subject, `Fixes:`, the 5 s timeout, the three-byte reply check.
- **Left open:** `Cc: stable`. One of the five would add it; four would leave it to the maintainer. **That is Part B.**
- **A separate defect a reviewer found:** `unpair_device_complete()` passes a raw negative errno to the `u8 status` of
  `cmd_complete()`. It is registered on its own and is not part of CO-44.

## A8. Testing

**Method** (QEMU, BlueZ's `doc/tester.config`, which enables KASAN and lockdep, plus a hung-task fragment):
- one base image and one patched image per tree, differing only by this patch;
- the new case 3 times on each side;
- the testers the Bluetooth kernel CI runs (l2cap, iso, bnep, mgmt, rfcomm, sco, ioctl, mesh, smp, userchan,
  6lowpan) in full on both sides, with the cases after known tester hangs run one per guest;
- KASAN, lockdep, WARN and hung-task reports compared between the sides.

Only differences between base and patched count, because current testers fail some cases on older kernels on both
sides.

**2026-12-04, the final test** (BlueZ master `736384fcdc45`, test patch-id `bbaee42142c92930`):

| tree | commit | the new case, base | patched |
|---|---|---|---|
| bluetooth-next | `add478b0177d` | 0/3, Authentication Failed (0x05) | 3/3, Timeout (0x08) |
| v7.4-rc5 | `fe6ff8d5d675` | 0/3, 0x05 | 3/3, 0x08 |
| 7.3.7 | `c75c928bb4af` | 0/3, 0x05 | 3/3, 0x08 |
| 6.18.66 | `2c7bb1d0212c` | 0/3, 0x05 | 3/3, 0x08 |
| 6.12.120 | `fa3ff5a9ce6f` | 0/3, 0x05 | 3/3, 0x08 |
| 6.6.163 | `e2bb30811e06` | 0/3, 0x05 | 3/3, 0x08 |
| 6.1.193 | `1ca1436ccc68` | 0/3, 0x05 | 3/3, 0x08 |

- **Every base run** logs `Set Dev Class (0x000e): Authentication Failed (0x05)`, then `Unexpected status got
  Authentication Failed (0x05) expected Timeout (0x08)`. **Every patched run** logs `Set Dev Class (0x000e): Timeout
  (0x08)` and passes.
- **bluetooth-next:** all eleven testers in full on both sides. Only the new case differs (mgmt-tester 529/530 →
  530/530).
- **The other six trees:** mgmt-tester and mesh-tester in full. Only the new case differs. The pass counts by tree
  are 524 → 525 on mainline, 521 → 522 on 7.3, 512 → 513 on 6.18, 479 → 480 on 6.12, 476 → 477 on 6.6 and 469 → 470
  on 6.1. mesh-tester gives the same result on both sides of every tree.
- **Report scan:** identical on both sides. The one non-clean line, a WARNING with lockdep in 6.1.193's mgmt-tester
  run, is on both sides.

**2026-12-03, the same kernel diff with the round-1 test, on the same six non-next commits plus bluetooth-next
`738af1958d2e`:**
- All eleven testers ran in full on both sides of every tree. Of 151 log pairs (77 full-tester pairs and 74 cases
  after known hangs), none differs except in the new case.
- One unpatched bluetooth-next rfcomm-tester run had a lockdep report (`rfcomm_mutex`, `hci_cb_list_lock`,
  `hdev->lock`). Its patched twin and four reruns on each side were clean. It is intermittent, in code the patch does
  not touch, and it is registered separately.

**Applying:** the diff applies to all seven trees with `git apply --check`, with offsets of 1 to 2 lines on the stable
lines. It also applies to 6.6.163 and 6.1.193 after the RFKILLED backport and its prerequisite now queued for them
(Part B, B3).

**The list's CI, run locally:**
- **The kernel patch:** every build and test check passes. CheckPatch, VerifySignedoff and GitLint fail only for the
  missing Signed-off-by, which the sender adds.
- **The BlueZ test:** all nine checks pass on its exact bytes. The bot skips MakeCheck for `tools/mgmt-tester.c`, so
  `make check` was run separately: 44 tests, 43 PASS, 1 SKIP.

**Not tested:** on the laptop itself. The fix changes only a status value, and the timeout was observed there.

## A9. The two patches, exactly as they would be sent

The kernel patch gets its sender's Signed-off-by on the send day; the BlueZ patch gets the kernel mail's lore link in
place of `@KERNEL_PATCH_LINK@`. Kernel patch-id `63e2170f7cdfb1da7cdae5a0a8a8ef870fdab87a` (unchanged since 11-13).

### The kernel patch

```
From c5e5dffe8ecabec8f6ef6a7a7b94d0de821e88e5 Mon Sep 17 00:00:00 2001
From: Iaroslav Voitovych <yaroslav.voytovych@gmail.com>
Date: Fri, 13 Nov 2026 04:19:58 +0100
Subject: [PATCH] Bluetooth: MGMT: Report a timed out command as
 MGMT_STATUS_TIMEOUT

When the controller stops answering, MGMT commands such as Set Powered,
Add UUID, Remove UUID or Set Device Class can fail with Authentication
Failed although no authentication took place. On a QCA9377 that had
stopped answering, Write Class of Device timed out during Remove UUID.
btmon reported Authentication Failed (0x05) for Remove UUID (0x0011),
and bluetoothd logged "Failed to remove UUID: Authentication Failed
(0x05)".

The synchronous command path returns -ETIMEDOUT when the controller
does not answer, and mgmt_errno_status() maps -ETIMEDOUT to
MGMT_STATUS_AUTH_FAILED. Map it to MGMT_STATUS_TIMEOUT instead,
matching mgmt_status_table[], which already maps the HCI timeout
statuses that bt_to_errno() turns into ETIMEDOUT to
MGMT_STATUS_TIMEOUT.

MGMT commands that report -ETIMEDOUT through mgmt_errno_status() now
complete with Timeout (0x08) instead of Authentication Failed (0x05).
The direct mapping of HCI status codes in mgmt_status_table[] is
unchanged.

The wrong status reproduces in QEMU with a new mgmt-tester case whose
emulated controller drops Write Class of Device: Authentication Failed
without this patch, Timeout with it.

Fixes: 161510ccf91c ("Bluetooth: hci_sync: Make use of hci_cmd_sync_queue set 1")
---
Tested in QEMU with BlueZ's doc/tester.config, which enables KASAN and
lockdep, and a new mgmt-tester case, "Set Device Class - Timeout 1", to
be submitted to BlueZ separately: its emulated controller does not
answer Write Class of Device. Without this patch the case gets
Authentication Failed in 3 of 3 runs, and with this patch alone it
passes 3 of 3, on bluetooth-next add478b0177d, v7.4-rc5, 7.3.7, 6.18.66,
6.12.120, 6.6.163 and 6.1.193 (BlueZ master 736384fcdc45). All eleven
testers of the Bluetooth kernel CI were run on both sides on each of
these kernels: no other case changed its verdict, and the patch added
no KASAN, lockdep, WARN or hung-task report.

 net/bluetooth/mgmt.c | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

diff --git a/net/bluetooth/mgmt.c b/net/bluetooth/mgmt.c
index 24bab42e28ef..a0e2fc78f438 100644
--- a/net/bluetooth/mgmt.c
+++ b/net/bluetooth/mgmt.c
@@ -295,7 +295,7 @@ static u8 mgmt_errno_status(int err)
 	case -EBUSY:
 		return MGMT_STATUS_BUSY;
 	case -ETIMEDOUT:
-		return MGMT_STATUS_AUTH_FAILED;
+		return MGMT_STATUS_TIMEOUT;
 	case -ENOMEM:
 		return MGMT_STATUS_NO_RESOURCES;
 	case -EISCONN:

base-commit: add478b0177d15583d5859bbc7037a811d4cb8b2
-- 
2.43.0

```

### The BlueZ test

Test patch-id `bbaee42142c92930e8155475d0de75007ee24700`, the one every 2026-12-04 result ran with.

```
From c60456dccb58f618159f24ba462f5253ef6f5e23 Mon Sep 17 00:00:00 2001
From: Iaroslav Voitovych <yaroslav.voytovych@gmail.com>
Date: Fri, 13 Nov 2026 05:07:23 +0100
Subject: [PATCH BlueZ] mgmt-tester: Add Set Device Class timeout test

The emulated controller does not answer Write Class of Device, so the
kernel's HCI command times out and Set Device Class shall complete with
Timeout (0x08). The hook drops every Write Class of Device but
completes its condition only once, so the case passes only if a command
was dropped and the MGMT reply carried Timeout.

Without the kernel fix "Bluetooth: MGMT: Report a timed out command as
MGMT_STATUS_TIMEOUT" the command completes with Authentication Failed
(0x05), which is what mgmt_errno_status() returns for -ETIMEDOUT.
---
This test depends on the kernel patch "Bluetooth: MGMT: Report a timed
out command as MGMT_STATUS_TIMEOUT":
@KERNEL_PATCH_LINK@

It fails on kernels without that fix. Please apply it once the fix is
in the bluetooth-next tree the kernel CI uses.

 tools/mgmt-tester.c | 48 +++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 48 insertions(+)

diff --git a/tools/mgmt-tester.c b/tools/mgmt-tester.c
index 18dbd3f89..3835c3f31 100644
--- a/tools/mgmt-tester.c
+++ b/tools/mgmt-tester.c
@@ -2501,6 +2501,16 @@ static const struct generic_data set_dev_class_invalid_param_test_1 = {
 	.expect_status = MGMT_STATUS_INVALID_PARAMS,
 };
 
+static const struct generic_data set_dev_class_timeout_test_1 = {
+	.setup_settings = settings_powered,
+	.send_opcode = MGMT_OP_SET_DEV_CLASS,
+	.send_param = set_dev_class_valid_param,
+	.send_len = sizeof(set_dev_class_valid_param),
+	.expect_status = MGMT_STATUS_TIMEOUT,
+	.expect_param = set_dev_class_zero_rsp,
+	.expect_len = sizeof(set_dev_class_zero_rsp),
+};
+
 static const char add_spp_uuid_param[] = {
 			0xfb, 0x34, 0x9b, 0x5f, 0x80, 0x00, 0x00, 0x80,
 			0x00, 0x10, 0x00, 0x00, 0x01, 0x11, 0x00, 0x00,
@@ -12777,6 +12787,41 @@ static bool hook_delay_cmd(const void *data, uint16_t len, void *user_data)
 	return true;
 }
 
+static bool hook_drop_cmd(const void *data, uint16_t len, void *user_data)
+{
+	struct test_data *test_data = user_data;
+
+	tester_print("Dropping HCI command, no response from emulator");
+	if (!test_data->expect_hci_command_done) {
+		test_data->expect_hci_command_done = true;
+		test_condition_complete(test_data);
+	}
+
+	return false;
+}
+
+static void test_set_dev_class_timeout(const void *test_data)
+{
+	struct test_data *data = tester_get_data();
+
+	/* The controller does not answer Write Class of Device (every one
+	 * is dropped; the condition completes on the first), so the
+	 * kernel's HCI command times out and the MGMT command shall
+	 * complete with Timeout rather than Authentication Failed.
+	 * The condition makes sure a command was actually dropped.
+	 */
+	test_add_condition(data);
+	if (hciemu_add_hook(data->hciemu, HCIEMU_HOOK_PRE_CMD,
+					BT_HCI_CMD_WRITE_CLASS_OF_DEV,
+					hook_drop_cmd, data) < 0) {
+		tester_warn("Failed to add HCI command hook");
+		tester_test_failed();
+		return;
+	}
+
+	test_command_generic(test_data);
+}
+
 static void test_add_remove_device_nowait(const void *test_data)
 {
 	struct test_data *data = tester_get_data();
@@ -15000,6 +15045,9 @@ int main(int argc, char *argv[])
 	test_bredrle("Set Device Class - Invalid parameters 1",
 				&set_dev_class_invalid_param_test_1,
 				NULL, test_command_generic);
+	test_bredrle_full("Set Device Class - Timeout 1",
+				&set_dev_class_timeout_test_1,
+				NULL, test_set_dev_class_timeout, 5);
 
 	test_bredrle("Add UUID - UUID-16 1",
 				&add_uuid16_test_1,

base-commit: 736384fcdc45dc343c8109317510f4e2a31bd7fb
-- 
2.43.0

```

### Part A questions

1. Your verdict on the kernel patch, and on the BlueZ test, separately.
2. Anything in A1 to A8 that is wrong, overstated, or missing.
3. Anything a maintainer would bounce in either mail.

---

# Part B — research task: should the kernel patch carry `Cc: stable`?

## B1. The question, and why it is a research question

The patch is packaged **without** `Cc: stable@vger.kernel.org`. Across three review rounds, reviewers split:
- 11-13: two for, one for leaving it to the maintainers, one for leaving it out and saying below `---` that a
  user-visible status changes;
- 11-23: three for, two against;
- 12-04: one for, four for leaving it to the maintainer.

The arguments on each side were reasonable, and none was checked against the record. **We want the decision to rest
on evidence: what the rules say, and what this subsystem's people actually do.**

**The sender's framing**, to be tested rather than assumed:
- **A trade-off.** One contributor may see `Cc: stable` as needless responsibility and complexity. Another sees it
  as saving later work: one well-prepared tag instead of several later threads asking for backports.
- **The sender's leaning:** a well-prepared `Cc: stable` is better than a number of later threads, **if** we can say
  what "well-prepared" means for this patch, and if the practice confirms it.
- **Part 2 of the task:** what happens when a tagged patch does not apply cleanly to a stable branch, and what that
  ends up costing the author and the stable team.

**Two corrections to that framing, from what we found so far.** Verify them; do not take them from us.
1. **The tag does not promise that the patch applies everywhere.** The rules (B2) say a tagged patch "will be
   applied to the stable tree without anything else needing to be done", and offer annotations for known
   prerequisites or adjustments. They do not describe what happens when it fails to apply. The stable list shows the
   practice: a "FAILED: patch … failed to apply to X-stable tree" mail to the author, and sometimes a backport in
   reply (B3). How often a backport follows, and what happens when none does, is the open question of part 2.
2. **The choice is not between "tag" and "no stable".** A fix with only `Fixes:` is often selected anyway by the
   stable team's tools. The closest precedent shows exactly that (B3). So the real choices are:
   - **(a)** tag it ourselves, possibly with annotations;
   - **(b)** leave it to the maintainer, who may add the tag when applying;
   - **(c)** leave it to automatic selection from `Fixes:`;
   - **(d)** ask the stable list ourselves after it is merged (Option 2).

## B2. What the rules say

Quoted from `Documentation/process/stable-kernel-rules.rst` at v7.4-rc5 (please check the current text yourself):

- **Criteria:** "It or an equivalent fix must already exist in Linux mainline"; "It must be obviously correct and
  tested"; "It cannot be bigger than 100 lines, with context"; "It must either fix a real bug that bothers people or
  just add a device ID". It also lists exclusions: no "theoretical race condition" without an explanation, and no
  "trivial" fixes without benefit for users.
- **Three options:** (1) the tag in the sign-off area when submitting for mainline, "**strongly** preferred"; (2)
  asking the stable team to pick a mainlined commit; (3) sending an adjusted backport, with `commit <sha1> upstream.`.
- **On versions:** tagging with a version "is unnecessary if the stable team can derive the appropriate versions from
  Fixes: tags".
- **Annotations on the tag:** prerequisites (`# 3.3.x: a1f84a3: …`), versions (`# 3.3.x`), a delay (`# after
  -rc3`), and known problems (`# see patch description, needs adjustments for <= 6.3`).
- **An opt-out from automatic selection:** `Cc: <stable+noautosel@kernel.org> # reason`.
- **Not in the document:** a rule on fixes that change a value user space can see, and the FAILED-to-apply procedure.

## B3. Facts we verified about CO-44 and its closest precedents

**CO-44 against the criteria:**
- **Size:** 1 line.
- **Tested:** on the five affected stable lines (7.3.7, 6.18.66, 6.12.120, 6.6.163, 6.1.193) and on mainline and
  bluetooth-next (A8).
- **Affected branches:** 7.3, 6.18, 6.12, 6.6, 6.1; not 5.15 or 5.10 (A2). `Fixes: 161510ccf91c` lets the stable
  tools derive this.
- **Applies:** with `git apply --check` on all five as released, offsets of 1 to 2 lines.
- **"Bothers people":** the user reports in A1, none diagnosed. Whether a wrong status code counts is for you to
  judge against precedent.
- **User-visible change:** 0x05 → 0x08 for the affected commands. In bluetoothd only the error text changes (A5).

**The closest precedent: the same function, a user-visible status, `Fixes:` and no stable tag.** `7eac80614300`,
"Bluetooth: MGMT: Return RFKILLED for Set Powered on a blocked controller":
- author Tobias Wilken; applied by Luiz Augusto von Dentz; mainline v7.4-rc. `Fixes: cf75ad8b41d2`, no `Cc: stable`.
- **It changes a status bluetoothd branches on:** Failed (0x03) → RFKilled (0x12), turning
  `org.bluez.Error.Failed` into `org.bluez.Error.Blocked`.
- **It reached every affected stable branch anyway:**
  - in released stable trees: 7.3.y (`4ff26acdf4f6`), 6.18.y (`69d6648ce1ae`) and 6.12.y (`573ff320c7dd`), each
    signed off by Sasha Levin, i.e. selected by the stable team's tools, not tagged;
  - on the stable list for review: `[PATCH 7.3 0205/1005]`, `[PATCH 6.18 184/990]`, `[PATCH 6.12 160/816]` (all
    2026-11-25), then `[PATCH 6.6 0122/1167]` and `[PATCH 6.1 0088/1059]` (2026-12-04). 6.6 and 6.1 are in review
    as this is written.
- **It did not apply alone.** Each backport is preceded by `c0bb764fc082` (the ECANCELED change, which had neither
  tag), carried as `Stable-dep-of: 7eac80614300`. So the stable team pulled in a prerequisite rather than sending a
  FAILED mail. That is a part-2 data point: what decides between "pull the prerequisite" and "FAILED, please
  backport"?

**What that means for CO-44's own context:** on 6.6 and 6.1 those two backports change the lines around CO-44's hunk.
We applied the two queued mails, as sent to the stable list, to `net/bluetooth/mgmt.c` of 6.6.163 and 6.1.193, then
CO-44 with `git apply --check`. CO-44 applies on both, with or without them: "Hunk #1 succeeded at 297 (offset 2
lines)".

**Other precedents in this subsystem (from our earlier notes; verify):**
- **With `Cc: stable`:**
  - `86ef0f58bdec` "Bluetooth: MGMT: Fix status of pending commands flushed on power off" (2026-09, ours). It changes
    a user-visible status from 0x00 to 0x0f and reached 7.2.y, 6.18.y and 6.12.y.
  - `4728474344793` "Bluetooth: MGMT: Fix runtime config status opcode" (2026-11).
  - `96570ffcca0b8` "Bluetooth: Fix mgmt handling of power on failures" (2013), which introduced a new status for
    user space.
- **Without it, in this function:** RFKILLED (above) and ECANCELED (`c0bb764fc082`, neither tag).

**A Bluetooth stable regression, for the risk side:** the stable list carries "[regression 6.12.y] After backport of
980084de4d9b ("Bluetooth: btusb: Add ASUS USB-BT540 for Realtek 8761CU") bluethooth not anymore working on 0b05:1bef"
(2026-10/11). A backport can break users; please weigh how that case arose, and whether it bears on a one-line status
fix.

## B4. A starting dataset (verified by us; please check and extend)

The raw tables are public in the project repository, `contributions/CO-44-mgmt-timeout-reported-as-auth-failed/
stable-research-20261205/`, with the scripts that made them. Summaries follow.

### B4.1 Every Bluetooth commit merged for mainline 7.2 and 7.3, and where it went

**Method.** We took every non-merge commit in `v7.1..v7.3` touching `net/bluetooth`, `drivers/bluetooth` or
`include/net/bluetooth`: 304 commits. For each one we recorded:
- whether it carries `Cc: stable@vger.kernel.org` ("tag");
- its `Fixes:` targets;
- for each stable branch, whether the bug is in it (a `Fixes:` target is an ancestor of the branch's base release:
  v6.18, v6.12, v6.6, v6.1);
- whether a commit in the branch up to its latest release (6.18.66, 6.12.120, 6.6.163, 6.1.193) names it as its
  upstream (`commit <sha> upstream.` or `[ Upstream commit <sha> ]`), and who signed that backport off.

**The commits by kind:** 80 have both the tag and `Fixes:`; 115 have `Fixes:` only; 4 have the tag only; 105 have
neither.

**How many reached the branches that have the bug:**

| route | 6.18 | 6.12 | 6.6 | 6.1 | all four |
|---|---|---|---|---|---|
| tag + `Fixes:` | 74 of 74 | 66 of 66 | 56 of 56 | 49 of 50 | **245 of 246 (99.6 %)** |
| `Fixes:` only | 90 of 97 | 76 of 81 | 47 of 59 | 34 of 43 | **247 of 280 (88 %)** |

**Who signed the backports off:**
- **Tagged fixes:** Greg Kroah-Hartman alone signed most of them, which is the tag route. Sasha Levin's sign-off
  appears on 2, 9, 11 and 12 of them on 6.18, 6.12, 6.6 and 6.1.
- **`Fixes:`-only fixes:** every backport except one carries Sasha Levin's sign-off, i.e. the stable team's
  selection.
- **The 4 tag-only commits** (no `Fixes:`) reached all four branches, except one that missed 6.1.

**Read with care:**
- **Not every miss is a refusal.** Commits merged late in the 7.3 cycle may still be on their way, untagged ones
  later than tagged ones.
- **The gap is largest on the oldest branches,** 80 % on 6.6 and 79 % on 6.1. That is where a fix needs adjustment
  most often.
- **"Affected" depends on `Fixes:`.** It cannot see a bug whose `Fixes:` names the wrong commit.

### B4.2 The affected fixes that did not reach a branch (as of the releases above)

| commit | merged | tag | missing on | subject |
|---|---|---|---|---|
| `8ed67535fdff` | 09-28 | yes | 6.1 | hci_sync: Fix inquiry cache use-after-free |
| `8879e3e0a84a` | 09-15 | no | 6.18, 6.12, 6.6, 6.1 | btmtksdio, btmtkuart: validate WMT event length before struct access |
| `296e7f3c5071` | 09-15 | no | 6.6 | ISO: set BT_LISTEN before requesting a BIG sync |
| `4e93c65f8782` | 09-15 | no | 6.12, 6.6, 6.1 | hci_qca: Do not write to the serial port after it is closed |
| `d236517c264e` | 09-15 | no | 6.6 | coredump: Quiesce dump work on unregister |
| `4b837ebd0ea2` | 09-15 | no | 6.12 | btintel_pcie: validate TX skb length in send_sync |
| `c93922dd316b` | 09-08 | no | 6.6 | btusb: Fix leaked runtime PM reference in btusb_reset |
| `e486a891c412` | 09-08 | no | 6.6 | btusb: mediatek: Fix leaked runtime PM reference in reset |
| `56c2b5831d39` | 08-31 | no | 6.1 | L2CAP: fix out-of-bounds write in l2cap_ecred_connect |
| `a086c0892969` | 08-31 | no | 6.1 | btintel: validate version TLV value lengths |
| `59c3ee19ca88` | 08-24 | no | 6.6 | btmtk: Do not report success when subsys reset fails |
| `b0c0b3794011` | 08-07 | no | 6.6, 6.1 | btmtksdio: fix usage_count leak when autosuspend_delay is negative |
| `2b66c83ff175` | 08-07 | no | 6.18 | L2CAP: use proto_lock for l2cap_data to fix l2cap_disconn_ind |
| `2c1e4e00613d` | 07-28 | no | 6.1 | hci_sync: fix hci_conn_del() use in hci_le_create_conn_sync |
| `af24e338bf5d` | 07-28 | no | 6.18 | ISO: fix race of kfree vs kref_get_unless_zero |
| `ce57442a3792` | 07-28 | no | 6.6, 6.1 | ISO: fix leaking sk after socket release |
| `0786469ee242` | 07-28 | no | 6.6 | ISO: fix CONNECTED -> CLOSED transition on shutdown/release |
| **`c1cec2bbbeb5`** | **07-13** | **no** | **6.18, 6.12, 6.6, 6.1** | **mgmt: Translate HCI reason in Device Disconnected event** |
| `9c36951474d8` | 07-06 | no | 6.18 | btintel_pcie: Refactor FLR to use device_reprobe() |
| `e43b33bf8d67` | 06-11 | no | 6.18 | btintel_pcie: Load IOSF debug regs by controller variant |
| `cfb192390bb8` | 06-11 | no | 6.18, 6.12, 6.6, 6.1 | btusb: fix wakeup irq devres lifetime |

("merged" is the commit date in mainline, 2026.)

**`c1cec2bbbeb5` is the counter-example to RFKILLED (B3), and the closest analogue to CO-44 in this table.**
- It is an MGMT fix that changes a value user space sees: the Device Disconnected reason was a raw HCI error (0x15,
  "Reserved", and bluetoothd logged "Unknown disconnection value: 21"); it becomes `MGMT_DEV_DISCONN_REMOTE`.
- It has two `Fixes:` lines and no tag, and the same maintainer applied it (2026-07-13).
- It has not reached 7.3.7, 6.18.66, 6.12.120, 6.6.163 or 6.1.193, and our stable-list archive (from 2026-10-24) has
  no mail about it.
- **Please find out why:** never selected; selected and then dropped, with or without a review objection; or blocked
  by a dependency (it exports `hci_to_mgmt_reason()`). Earlier stable-list epochs, and the AUTOSEL mails of July to
  October, should say.

### B4.3 Tagged Bluetooth fixes that failed to apply, and what followed (stable list, 2026-10-24 to 12-05)

**Every one of the 11 Bluetooth patches that drew a FAILED mail in this window carried `Cc: stable`; 10 also had
`Fixes:`.** That fits the FAILED mail being part of the tag route. Whether untagged, selected patches also get one
is question 11.

| mainline | tag annotation | FAILED for | what followed (as new mails, not replies) |
|---|---|---|---|
| `ee43bade37c4` hci_serdev: serialize flush with transmit work | `# needs adjustments for <= 7.4` | 7.3, 6.18, 6.12, 6.6, 6.1 (12-02) | nothing yet |
| `f50b32aa233d` L2CAP: Only accept LE responses to outstanding requests | `# 5.7.x: a518b9a9ef6e` prerequisite, `# 5.7.x` | 7.3 to 5.10, 7 branches (11-25) | Sasha Levin's backports the same day; all queued 12-04 |
| `1f2ac56137c5` L2CAP: Keep recvmsg from resuming a closed channel | `# needs adjustments for 5.15` | 5.15, 5.10 (11-25) | 5.15: Sasha Levin, same day. 5.10: nothing yet |
| `868c886f45f7` btusb: fix use-after-free in force_poll_sync | none | 6.18, 6.12, 6.6, 6.1 (11-25) | the author's backports the same day; queued 12-04 |
| `56ed6b127a27` hci_sync: pause advertising for the scan address update | none | 6.12, 6.6, 6.1 (11-10) | the author's backports the next day; queued 11-13 to 11-19 |
| `a518b9a9ef6e` L2CAP: Only accept connection responses to outstanding requests | none | 7.3 to 5.10, 7 branches (11-07) | the author's backports, from the same day to four days later (several versions for 5.15 and 5.10); queued 11-13 to 11-19 |
| `6320736af7dc` L2CAP: Reject signalling responses in invalid states | none | 7.3 to 5.10, 7 branches (11-07) | the author's backports, from the same day to four days later; queued 11-13 to 11-19 |
| `64aabf94eccc` selftest: Pin module for selftest debugfs file operations | none | 6.18 to 5.10, 6 branches (11-07) | no separate backport mail; queued 11-13 to 11-19 |
| `2a3e2287877b` hci_debugfs: Pin module for debugfs file operations | none | 5.15, 5.10 (11-07) | Sasha Levin, three days later; queued 11-19 |
| `1430308fc9d4` btusb: Add device ID for Realtek RTL8761BUE | none (a device ID, no `Fixes:`) | 6.1, 5.15, 5.10 (11-07) | Sasha Levin, three days later; queued 11-19 |
| `df5e35f1663a` btusb: drop BROKEN_EXT_SCAN quirk for 0bda:a728 | none | 7.3, 6.18 (11-07) | Sasha Levin, five days later; queued 11-18 |

**What this table suggests, to be tested:**
- **A FAILED mail is common for L2CAP and core changes,** even with annotations: the three annotated patches all drew
  FAILED mails for the branches their annotations named.
- **Most were resolved within days,** by the author or by the stable team.
- **No FAILED mail in this window got a reply in-thread.** Backports came as new mails.
- **Two are open.** `ee43bade37c4` (12-02) has nothing yet on any branch, and `1f2ac56137c5` has nothing for 5.10.
  What happens to those is part 2's question.

**The method** (repeatable):
1. Subjects matching `FAILED: patch "[PATCH] Bluetooth: …" failed to apply to X-stable tree` in lore's `stable/2`
   archive.
2. For each, later mails whose subject contains the patch title and names the branch.
3. The stable team's own review series (`[PATCH X NNN/MMM]`) for "queued".
4. The mainline commit matched by subject, excluding merges.

## B5. The research questions

Please extend the dataset in B4 where you can, and answer with evidence: commit IDs, lore links, counts. Say how you
sampled. "Some", "often" and "usually" need a number behind them.

**Part 1 — practice and reasoning**

1. **Selection without the tag.** Among Bluetooth fixes with `Fixes:` and no stable tag, how many reach the affected
   stable branches, by which route (signed by Greg Kroah-Hartman, or by Sasha Levin, i.e. selected), and how long
   after mainline? How does that compare with tagged fixes? Is there a class of fixes the selection skips?
2. **The maintainer.** Does the Bluetooth maintainer add `Cc: stable` when applying someone else's fix? For what kinds
   of fixes? Has he removed one, objected to one, or asked for one? Look at his replies on linux-bluetooth when a
   patch carries or lacks the tag.
3. **The contributors.** Who tags, and who does not? Regular contributors and first-time contributors; company and
   individual. Do the same authors tag consistently?
4. **Status-code and other user-visible changes.** Find fixes (Bluetooth first, then networking or other subsystems
   if Bluetooth has too few) that change a value user space sees: an error code, a status, a returned field. Were
   they tagged? Did they reach stable? Did anyone object on the stable list, or report a regression caused by such a
   backport? Is a corrected status treated as a fix or as a behaviour change?
5. **Ignored and rejected.** Tagged patches that were never applied to mainline, or that the stable team or a
   reviewer refused ("NAK", "not stable material", "this is not a bug fix"). What were the reasons? Does any apply to
   CO-44?
6. **"Bothers people".** How is that criterion applied in practice to fixes whose effect is a misleading message,
   not a crash or a hang? Give examples either way.
7. **The cost of the tag to the author.** Count the threads that followed tagged Bluetooth fixes: FAILED mails,
   questions from the stable team, backport requests, regression reports. Do the same for untagged fixes that were
   selected. Which route produced more follow-up work, and for whom?

**Part 2 — when the patch does not apply cleanly**

8. **What happens.** For tagged patches that failed to apply to a stable branch, what followed: a FAILED mail, the
   author's backport (Option 3) and how soon, prerequisites pulled in (`Stable-dep-of:`), or nothing, leaving the
   branch without the fix? Give counts for Bluetooth, and for a wider sample if Bluetooth's is small.
9. **Who decides between "pull the prerequisite" and "FAILED"?** The RFKILLED case pulled one in (B3). Is that the
   tools, the stable maintainers' judgment, or the patch's annotations?
10. **Annotations.** How often do tagged patches carry `# <version>`, prerequisite or "needs adjustments" notes, and
    does that change the outcome?
11. **Untagged but selected, and failing to apply:** does the selection send FAILED mails too, or does it drop the
    patch silently?

**The definition we need**

12. **"Well-prepared `Cc: stable`" for a patch like CO-44.** Propose a checklist, grounded in what you found. For
    example: the affected versions are derivable from `Fixes:`; the patch applies to each, or the exceptions are
    annotated; it is tested on each; the user-visible change is stated in the message; the author is ready to answer a
    FAILED mail with a backport. Which items matter in practice, and which are ours alone?
13. **Does CO-44 meet it?** Use the facts in A8 and B3: it applies to every affected branch, including 6.6 and 6.1
    with the RFKILLED backport queued, and it was tested on every one.

**The decision**

14. **Your recommendation,** with your confidence and what would change it. The choices are (a) to (d) in B1. Give
    the exact trailer text if you recommend the tag, including any annotation.
15. **What the message or the note below `---` should then say,** if anything, about stable or about the
    user-visible change.

## B6. Limits of what we checked

- **Our kernel clone is shallow before v7.0,** so the sample in B4 covers commits merged for 7.2 and 7.3 only. Older
  backports into 6.1 to 6.18 are visible, because those branches' histories are complete.
- **Our stable-list archive** is lore's `stable/2` epoch. Older FAILED mails are in earlier epochs.
- **The sample is one subsystem over two releases.** It shows Bluetooth's practice. It is not a statistical estimate
  for the kernel.
- **We did not read the linux-bluetooth threads** for the maintainer's replies about stable tags (question 2). That is
  part of the task.

---

# Answer format

**Part A:**
- **Kernel patch:** your verdict (send as is / send after changes / do not send), with each change you want.
- **BlueZ test:** the same.

**Part B:** answers to the questions in B5, in order, then your recommendation (question 14).

**For every number:** say how it was obtained, so we can repeat it.
