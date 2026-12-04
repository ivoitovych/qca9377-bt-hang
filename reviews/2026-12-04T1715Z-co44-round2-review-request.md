# CO-44, focused review round 2: the revised message and test (2026-12-04)

**What I ask:** your verdict on each of the two patches below (send as is / send after changes / do not send), and any
correction, however small. Disagree with the earlier reviewers or with me wherever you think we are wrong. Please
say what you checked yourself, against which tree, and what you took from this document.

## Context, in brief

- **The fix.** `mgmt_errno_status()` in `net/bluetooth/mgmt.c` maps `-ETIMEDOUT` to `MGMT_STATUS_AUTH_FAILED`
  (0x05). So when the controller stops answering, MGMT commands such as Set Powered, Add UUID, Remove UUID or Set
  Device Class report Authentication Failed. The kernel patch changes that one line to `MGMT_STATUS_TIMEOUT` (0x08),
  the status `mgmt_status_table[]` already uses for HCI 0x08 and 0x10, the two statuses `bt_to_errno()` turns into
  `ETIMEDOUT`. `Fixes: 161510ccf91c` (v5.17; v5.16 has no `mgmt_errno_status()`).
- **The test.** A new mgmt-tester case, "Set Device Class - Timeout 1". Its emulated controller does not answer
  Write Class of Device, and the case expects Timeout with the three-byte zero class.
- **Round 1.** Five outside reviewers approved the diff unchanged and asked for wording fixes and test hardening. A
  cross-review settled where they disagreed. Nothing in the diff changed; patch-id `63e2170f7cdfb1da` as before.

## What changed since round 1, and why

| | change | why |
|---|---|---|
| K1 | "can fail with Authentication Failed" | Not every timeout reaches this mapper. |
| K2 | "MGMT commands that report -ETIMEDOUT through mgmt_errno_status() now complete with Timeout (0x08) …" | "fail with -ETIMEDOUT" read as every MGMT handler. |
| K3 | "The direct mapping of HCI status codes in mgmt_status_table[] is unchanged." replaces "Pairing results take HCI statuses through mgmt_status_table[] and are unchanged." | `pair_device()` maps some errors by hand, so the old sentence claimed more than had been checked. "Direct" matters: HCI 0x08 and 0x10 *do* change once `bt_to_errno()` has made them an errno. |
| K4 | btmon quote rewrapped; "The wrong status reproduces in QEMU …" | A short line, and a loose antecedent. |
| N1 | Testing note: "doc/tester.config, which enables KASAN and lockdep" (was "plus KASAN and lockdep") | `doc/tester.config` at BlueZ `736384fcdc45` already sets `CONFIG_KASAN`, `CONFIG_LOCKDEP` and `CONFIG_PROVE_LOCKING`. |
| N2 | Testing note: hung-task named; "to be submitted to BlueZ separately"; BlueZ revision named | The kernel mail goes first, and hung-task reports were compared. |
| B1 | `hook_drop_cmd()` completes its condition once, through the existing `expect_hci_command_done`, and keeps dropping every Write Class of Device | `test_condition_complete()` only counts down a shared counter. Two dropped commands could have met both conditions and passed the case without reading the MGMT reply. The flag's only user, `command_hci_callback()`, is installed only when `.expect_hci_command` is set; this case leaves it unset. A one-shot hook that removes itself was considered and rejected: a controller that answers a second Write Class of Device is a different fault. |
| B2 | `hciemu_add_hook() < 0` fails the case at once | The same form as the in-tree caller at `mgmt-tester.c:12990`. It is not complete: `hciemu_add_hook()` returns 0 when there is no btdev. In that case the open condition still fails the case. |
| B3 | Commit message: the hook drops every command and completes once. Below `---`: the kernel dependency, with a request to apply the test after the fix is in bluetooth-next | All five reviewers asked for the dependency note. |

Not changed, by the round's agreement: the diff, the subject, `Fixes:`, no `Cc: stable`, the 5 s case timeout (the
tester's timer starts at "init", before pre-setup, so the margin is 3 s minus setup), the three-byte reply check.

## Re-measured on 2026-12-04 with this exact test (patch-id `bbaee42142c92930`)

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
  (0x08)` and passes, in 2.04 to 2.09 s as the tester reports it.
- **bluetooth-next:** all eleven testers in full on both sides. Only the new case differs (mgmt-tester 529/530 →
  530/530).
- **The other six trees:** mgmt-tester and mesh-tester in full. Only the new case differs.
- **2026-12-03:** the same kernel diff ran all eleven testers on these same six commits, plus bluetooth-next
  `738af1958d2e`, with the round-1 test. Nothing else changed. The other testers do not depend on the test's
  revision. Of the 151 log pairs, 77 were full-tester pairs and 74 were cases after known tester hangs.
- **Report scan:** KASAN, lockdep, WARN and hung-task reports are identical on both sides. The one non-clean line, in
  6.1.193's mgmt-tester run, is on both sides.
- **The list's nine CI checks** pass on the test's exact bytes. MakeCheck is skipped by the bot for this file; `make
  check` was run separately: 44 tests, 43 PASS, 1 SKIP.

The testing note below therefore claims all eleven testers on all seven kernels: 12-04 on bluetooth-next, 12-03 on
the others with the same kernel diff. **Question Q1:** is that a fair statement for a maintainer, or should the note
name the two dates?

## Specific questions

- **Q1:** as above.
- **Q2:** K3. Is "The direct mapping of HCI status codes in mgmt_status_table[] is unchanged." clear to a reader who
  has not seen this review, or does "direct" need a word more?
- **Q3:** B1. Is reusing `expect_hci_command_done` in a hook acceptable BlueZ style, or would the maintainer prefer a
  dedicated field?
- **Q4:** anything in either patch that a maintainer would bounce.

## The kernel patch, as it would be sent (Signed-off-by added on the send day)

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

## The BlueZ patch, as it would be sent (the lore link filled in on the send day)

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

## Trees, if you check yourself

- **Kernel:** bluetooth-next `add478b0177d15583d5859bbc7037a811d4cb8b2`, mirrored at
  `github.com/bluez/bluetooth-next`. The changed line is in `mgmt_errno_status()`, `net/bluetooth/mgmt.c`.
- **BlueZ:** `736384fcdc45dc343c8109317510f4e2a31bd7fb`: `tools/mgmt-tester.c` (`test_condition_complete()`,
  `command_hci_callback()`, `test_command_generic()`), `emulator/hciemu.c` (`hciemu_add_hook()`) and
  `emulator/btdev.c` (`run_hooks()`).
