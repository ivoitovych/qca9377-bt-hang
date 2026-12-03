# Review request: "Bluetooth: MGMT: Report a timed out command as MGMT_STATUS_TIMEOUT" and its BlueZ test

**Self-contained:** everything needed is below. No other document has to be read.

**What we ask:**
- your verdict on the kernel patch and on the BlueZ test, separately: send as is, send after the changes you name, or
  do not send;
- any correction you think is right, however small, including disagreement with a choice we made;
- where you checked something yourself, say what and against which tree.

This is one focused round on one patch and its test. An earlier round (2026-11-23, five reviewers) found no
correctness defect in the diff and asked for message, trailer and testing changes; §6 lists them and what was done.

## 1. The problem

When a Bluetooth controller stops answering, management (MGMT) commands that wait for an HCI command fail with
**Authentication Failed (0x05)**, although no authentication took place. Examples: Set Powered, Add UUID, Remove UUID,
Set Device Class.

**Seen on a laptop** with a QCA9377 USB controller (USB ID 13d3:3503) that had stopped answering after a runtime
resume. The kernel timed out a Write Class of Device sent during Remove UUID:
- btmon: `Remove UUID (0x0011) ... Status: Authentication Failed (0x05)`;
- bluetoothd: `Failed to remove UUID: Authentication Failed (0x05)`.

**The same misleading text in public user reports**, each next to an HCI command timeout:
- two distribution forums in 2025: "Failed to add UUID: Authentication Failed (0x05)" with "Opcode 0x0c24 failed:
  -110" (Write Class of Device);
- two GitHub issues in 2026: "Failed to set mode: Authentication Failed (0x05)" with a "tx timeout";
- a 2024 linux-bluetooth thread about a QCA6390;
- a 2022 BlueZ patch whose author writes that Set Powered "returns Authentication Failed because disconnection takes
  too long".

None of those reports was diagnosed as a status-mapping problem.

## 2. The cause

In `net/bluetooth/mgmt.c`, `mgmt_errno_status()` turns an errno from the synchronous command path into an MGMT status.
It maps `-ETIMEDOUT` to `MGMT_STATUS_AUTH_FAILED`. The mapping came in with commit `161510ccf91c` ("Bluetooth:
hci_sync: Make use of hci_cmd_sync_queue set 1", 2021). Neither that commit nor its review thread gives a reason for
the value.

The same file's `mgmt_status_table[]` maps the HCI timeout statuses, which `bt_to_errno()` turns into `ETIMEDOUT`, to
`MGMT_STATUS_TIMEOUT`. So the pairing path already reports a controller timeout as 0x08, and only the errno path says
0x05.

BlueZ's own documentation (`doc/btmon-mgmt.rst`) defines the two statuses:
- 0x05: "Pairing or authentication procedure failed";
- 0x08: a timeout.

## 3. The kernel patch (complete)

```
Subject: [PATCH] Bluetooth: MGMT: Report a timed out command as
 MGMT_STATUS_TIMEOUT

When the controller stops answering, MGMT commands such as Set Powered,
Add UUID, Remove UUID or Set Device Class fail with Authentication
Failed although no authentication took place. On a QCA9377 that had
stopped answering, a Write Class of Device timed out during Remove
UUID; btmon showed "Remove UUID
(0x0011) ... Status: Authentication Failed (0x05)" and bluetoothd
logged "Failed to remove UUID: Authentication Failed (0x05)".

The synchronous command path returns -ETIMEDOUT when the controller
does not answer, and mgmt_errno_status() maps -ETIMEDOUT to
MGMT_STATUS_AUTH_FAILED. Map it to MGMT_STATUS_TIMEOUT instead,
matching mgmt_status_table[], which already maps the HCI timeout
statuses that bt_to_errno() turns into ETIMEDOUT to
MGMT_STATUS_TIMEOUT.

MGMT commands that fail with -ETIMEDOUT now complete with Timeout
(0x08) instead of Authentication Failed (0x05). Pairing results take
HCI statuses through mgmt_status_table[] and are unchanged.

This was reproduced in QEMU with a new mgmt-tester case whose emulated
controller drops Write Class of Device: Authentication Failed without
this patch, Timeout with it.

Fixes: 161510ccf91c ("Bluetooth: hci_sync: Make use of hci_cmd_sync_queue set 1")
---
<testing note: see §5; it will name the trees and the testers of the send day>

 net/bluetooth/mgmt.c | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

--- a/net/bluetooth/mgmt.c
+++ b/net/bluetooth/mgmt.c
@@ static u8 mgmt_errno_status(int err)
 	case -EBUSY:
 		return MGMT_STATUS_BUSY;
 	case -ETIMEDOUT:
-		return MGMT_STATUS_AUTH_FAILED;
+		return MGMT_STATUS_TIMEOUT;
 	case -ENOMEM:
 		return MGMT_STATUS_NO_RESOURCES;
```

The sender adds his own `Signed-off-by` on the send day; it is absent here on purpose.

## 4. The BlueZ test (complete)

Sent as its own mail to linux-bluetooth on the same day as the kernel patch, after the kernel patch shows on lore. Its
body names the kernel fix. BlueZ commit messages carry no `Signed-off-by` (BlueZ's `HACKING`).

```
Subject: [PATCH BlueZ] mgmt-tester: Add Set Device Class timeout test

The emulated controller drops Write Class of Device, so the kernel's
HCI command times out and Set Device Class shall complete with Timeout
(0x08). The hook completes a test condition, so the test cannot pass
unless the command was sent and dropped.

Without the kernel fix "Bluetooth: MGMT: Report a timed out command as
MGMT_STATUS_TIMEOUT" the command completes with Authentication Failed
(0x05), which is what mgmt_errno_status() returns for -ETIMEDOUT.
---
 tools/mgmt-tester.c | 40 ++++++++++++++++++++++++++++++++++++++++

+static const struct generic_data set_dev_class_timeout_test_1 = {
+	.setup_settings = settings_powered,
+	.send_opcode = MGMT_OP_SET_DEV_CLASS,
+	.send_param = set_dev_class_valid_param,
+	.send_len = sizeof(set_dev_class_valid_param),
+	.expect_status = MGMT_STATUS_TIMEOUT,
+	.expect_param = set_dev_class_zero_rsp,
+	.expect_len = sizeof(set_dev_class_zero_rsp),
+};
...
+static bool hook_drop_cmd(const void *data, uint16_t len, void *user_data)
+{
+	struct test_data *test_data = user_data;
+
+	tester_print("Dropping HCI command, no response from emulator");
+	test_condition_complete(test_data);
+
+	return false;
+}
+
+static void test_set_dev_class_timeout(const void *test_data)
+{
+	struct test_data *data = tester_get_data();
+
+	/* The controller never answers Write Class of Device, so the
+	 * kernel's HCI command times out and the MGMT command shall
+	 * complete with Timeout rather than Authentication Failed.
+	 * The condition makes sure the command was actually dropped.
+	 */
+	test_add_condition(data);
+	hciemu_add_hook(data->hciemu, HCIEMU_HOOK_PRE_CMD,
+					BT_HCI_CMD_WRITE_CLASS_OF_DEV,
+					hook_drop_cmd, data);
+
+	test_command_generic(test_data);
+}
...
+	test_bredrle_full("Set Device Class - Timeout 1",
+				&set_dev_class_timeout_test_1,
+				NULL, test_set_dev_class_timeout, 5);
```

The case's timeout is 5 s; the kernel's HCI command timeout is 2 s.

## 5. Testing

**Method** (QEMU; BlueZ's `doc/tester.config` with KASAN and lockdep):
- one base image and one patched image per tree, each carrying only this patch;
- the new case 3 times on each side;
- then all eleven testers that the Bluetooth kernel CI runs (l2cap, iso, bnep, mgmt, rfcomm, sco, ioctl, mesh, smp,
  userchan, 6lowpan), in full on both sides; the cases after known tester hangs are run separately, one per guest;
- a comparison of KASAN, lockdep, WARN and hung-task reports between the two sides.

Only differences between base and patched count: current testers fail many cases on older kernels on both sides.

**Result of 2026-11-27** (bluetooth-next `f57f78086ab5`, v7.4-rc4, 7.3.6, 6.18.65, 6.12.119, 6.6.163, 6.1.193):
- the new case: 0 of 3 on base on every tree; 3 of 3 patched on every tree;
- every other case: the same verdict on both sides, on every tree and tester, including the 68 cases after the known
  hangs;
- no KASAN, lockdep, WARN or hung-task report is new with the patch;
- the list's CI run locally on the exact files: every build and test check passes. CheckPatch, VerifySignedoff and
  GitLint fail only on the missing Signed-off-by. VerifyFixes fails on the same missing line, because its "empty lines
  surround" rule matches while `Fixes:` ends the message.

**Result on the tips of 2026-12-03:** bluetooth-next `738af1958d2e`, v7.4-rc5, 7.3.7, 6.18.66, 6.12.120, 6.6.163 and
6.1.193; BlueZ master `736384fcdc45`.
- **Regeneration:** the kernel patch and the BlueZ test regenerate on the tips with their patch-ids unchanged
  (`63e2170f…` and `21bec9e9…`). `git apply --check` passes on all seven trees, with offsets of 1–2 lines on the
  older stable lines.
- **The new case:** 0 of 3 on base, 3 of 3 patched, on every tree.
- **Everything else:** all eleven testers in full on both sides of every tree. Of 151 log pairs, none differs in any
  case except the new one. The cases after the known tester hangs (the same on both sides as on 11-27) were run one
  per guest, 74 pairs, 0 differences.
- **Reports:**
  - KASAN, lockdep, WARN and hung-task counts are identical file by file, with one exception. One unpatched
    bluetooth-next rfcomm-tester run had a lockdep report (`rfcomm_mutex`, `hci_cb_list_lock`, `hdev->lock`).
  - Its patched twin was clean, and four reruns on each side were clean. That is an intermittent report in RFCOMM/HCI
    code the patch does not touch.
- **The list's CI locally:** every build and test check passes, mgmt-tester gives 529/529 on base and 530/530
  patched, and mesh-tester 10/10. CheckPatch, VerifySignedoff and GitLint fail only on the missing Signed-off-by. The
  BlueZ test passes all nine of its checks.

**The testing note below `---`**, proposed for the send day (it names the tips; regenerate on the send day's tips):

```
Tested in QEMU with BlueZ's doc/tester.config plus KASAN and lockdep, and a
new mgmt-tester case, "Set Device Class - Timeout 1", sent to BlueZ
separately: its emulated controller drops Write Class of Device. Without
this patch the case gets Authentication Failed in 3 of 3 runs, and with
this patch alone it passes 3 of 3, on bluetooth-next 738af1958d2e,
v7.4-rc5, 7.3.7, 6.18.66, 6.12.120, 6.6.163 and 6.1.193. In the eleven
testers of the Bluetooth kernel CI, run in full on both sides, no other
case changed on any of these kernels, and the patch added no KASAN,
lockdep or WARN report.
```

**Not tested:**
- on the laptop where the problem was seen (the fix changes only the status value, and the timeout itself was
  observed there);
- user space beyond the survey in §7.

## 6. What the round of 2026-11-23 asked, and what was done

| request (reviewers) | done |
|---|---|
| Shorten the message: lead with the misleading user-visible error; move the user-visible change above `---`; cut a paragraph on LE connections; cut "the two HCI statuses" (another posting may map a third) | done |
| Cut "if it was deliberate, please say" (three of five) | done |
| `Link:` to the 2022 BlueZ patch: drop unless verified (nobody could open it on lore's web) | dropped |
| `Cc: stable`: three for, two against. The closest precedent (bluetooth-next `7eac806143005`, "MGMT: Return RFKILLED …", 2026-11-02) has `Fixes:` and no stable tag | none; the maintainer can add it |
| Subject: one reviewer offered "Bluetooth: MGMT: Report command timeouts correctly" | the current subject is kept; the sender chooses |
| When to send the BlueZ test: the same day after the kernel mail (three), or after the kernel fix is accepted (one) | the same day, after the kernel mail's lore link. Precedent: the maintainer applied the RFKILLED kernel fix minutes before its test |
| The tester numbers were stale (`mgmt.c` had changed by +294/−83 since the base) | rerun on 2026-11-23 and 2026-11-27; again today (§5) |
| Re-run the checks on the exact bytes sent, after the Signed-off-by is added | on the send day |

## 7. Who sees the change

**bluetoothd:**
- Mode and power replies branch only on RFKILLED. Any other status becomes D-Bus `org.bluez.Error.Failed` with the
  status text, so the error name is unchanged and its text goes from "Authentication Failed" to "Timeout".
- The bonding code does branch on `AUTH_FAILED` (a PIN retry, a disconnect, a "key missing" error name). Those paths
  take their status from the pairing path, which is unchanged by this patch.
- `shared/mgmt.c` already produces `MGMT_STATUS_TIMEOUT` itself when the kernel does not reply in time.

**mgmt-tester:** seven `AUTH_FAILED` expectations, all on pairing rejects (unchanged), and the new case.

**Other programs checked:** Qt's bluetoothmanagement.cpp, python-btsocket, bleno, the Android HAL, paypal/gatt and the
Rust btmgmt crate. None branches on 0x05 for these commands; at most a decoded name changes. This is a sample, not a
proof.

## 8. Questions for you

1. Is the diff right, and complete? Is there any other place where a controller timeout surfaces as 0x05 through the
   errno path?
2. Does the message state the user-visible change accurately, and is anything in it wrong or over-claimed?
3. Is the BlueZ test sound: does it prove the command was sent and dropped, and is a 5 s case timeout right against
   the 2 s HCI timeout?
4. Is the same-day BlueZ mail right, given that until the kernel fix is in bluetooth-next the new case fails in every
   other kernel patch's mgmt-tester run?
5. Anything else you would change before it is sent.
