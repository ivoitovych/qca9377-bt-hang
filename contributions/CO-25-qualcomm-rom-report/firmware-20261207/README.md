# QCA9377 firmware offered by Qualcomm (2026-12-07): verification and a staged test

**Nothing is installed.** The test needs the operator's word and a cold boot of the laptop.

## What arrived

- **The mail.** On 2026-12-07 at 20:25:27 +0800, Zijun Hu replied on the CO-25 thread (linux-bluetooth archive
  commit `e7189eab`) with a link and "you may try with above QCA9377 BTUSB firmware".
  - The link: https://github.com/zijuhu/qca_btfw/commit/70b73075914a433208b0786f461cfe745cd98831.
  - The mail passed DKIM for `qualcomm.com` and `oss.qualcomm.com`.
- **The commit.** "Bluetooth: btusb: Add firmware for Qualcomm QCA9377", 2026-12-07 12:10 UTC.
  - Signed-off-by: Zijun Hu, at his Qualcomm address.
  - Firmware version `BTFM.TF.1.5-00081-QCATFSWPZ-2`.
  - It adds `qca/rampatch_usb_00000302_0023.bin`, `qca/nvm_usb_00000302_0023.bin` and a WHENCE entry.

## Provenance (read 2026-12-08)

- **The commit is unsigned** (GitHub: `verified=false`, `unsigned`).
- **The account is anonymous.** `zijuhu` was created 2026-01-05, with no name or company. The repository was created
  2026-12-07 at 09:38 UTC. The commit email is not linked to the account.
- **What vouches for it:** a DKIM-verified mail from Qualcomm's mail system carries the link.
- **The repository is a copy of linux-firmware plus these files.** Its `rampatch_usb_00000302.bin` and
  `nvm_usb_00000302.bin` are byte-identical to the laptop's installed linux-firmware
  (`20240318.git3b128b60.0ubuntu3.1`) copies: the same SHA-256 and git blob ids.
- **Not in linux-firmware yet.** gitlab.com/kernel-firmware/linux-firmware has no such file (HTTP 404) and no merge
  request mentioning QCA9377. Zijun Hu wrote on 11-26: "let me try to up-stream QCA9377 BTUSB firmware".

## The files (downloaded 2026-12-08 as data only, never executed)

Fetched with `gh api` at the exact commit (`tmp/qca9377-fw-verify/scripts/fetch.sh`). Each git blob id equals the
one GitHub's API reported.

| file | bytes | SHA-256 |
|---|---|---|
| `rampatch_usb_00000302_0023.bin` | 65,124 | `4edc4b30c76ef925fe0a5a48c54e2d090d9ac7c1b9aa241777340ed71b189551` |
| `nvm_usb_00000302_0023.bin` | 2,002 | `be348f5b742e8790e6c786b851b64e00c76e7c90f407f4122eee1d083d2d7090` |

## What is in them (`tmp/qca9377-fw-verify/scripts/analyse.py`, read as data)

- **The rampatch.** It has the TLV header layout of the current one. At btusb's version offset (Rome 3.2: offset 16)
  it reads ROM `0x302` and `patch_version` 0x3e8 (1000), **the same number as the current file**. So the kernel's
  "QCA: patch rome 0x302 build 0x3e8" line will not tell the two apart; the file hashes must.
- **The NVM.** The same 31 tags as the current NVM, 15 of them with other values: radio calibration and power tables
  (0x23, 0x24, 0x29, 0x2c, 0x40, 0x54, 0x5b and others). That fits a different board's RF tuning.
- **Searched for:**
  - USB descriptors: none in either file (no device descriptor). No HID (03) or mass-storage (08) interface
    pattern; one meaningless class-0x99 byte pattern that occurs by chance in code.
  - Strings: the new readable strings are the controller's own log messages. None names a host-side function.
- **Three strings worth knowing for the test:**
  - `USB: No Buffer For CMD!` and `USB recover From No Buffer!` concern the controller running out of command
    buffers. BT-1's signature is a command that gets no answer once a voice stream runs.
  - `USB: Patch and NVM already downloaded!` matters because BT-16 was a controller that came up "already patched".
  - That these change BT-1 or BT-16 is an inference for the test to settle.

## Would this kernel load them as they are? No.

- **The laptop requests `qca/rampatch_usb_00000302.bin` and `qca/nvm_usb_00000302.bin`** (`kern.log.1`, boot of
  2026-12-05 13:05:55). In `btusb.c` (Ubuntu 7.0.0-44, lines 3625-3628 and 3697-3705):
  - the NVM name gets `_%04x` only when the controller reports a board id, and this one reports none;
  - the rampatch name never gets one.
- **So the `_0023` files must be placed under those names** for a test. `/lib/firmware/updates/qca/` comes first in
  the kernel's search order, and the initramfs carries no Bluetooth firmware (checked with `lsinitramfs`).
- **Open question for Qualcomm:** whether board 0x0023's NVM suits this module (IMC, `13d3:3503`), which reports no
  board id.

## Can controller firmware attack the host? The guard

The firmware runs on the controller's own processor, never on the host's.

| route | possible? | guard |
|---|---|---|
| **A different USB identity** (BadUSB-style): re-enumerating as a keyboard or a mass-storage device | Not known whether this chip's patch RAM can change its USB descriptors. Linux auto-runs nothing; the desktop may auto-mount storage. | `bt-port-guard.rules`: on the fixed internal port `3-3`, anything that is not `13d3:3503`, and any interface that is not class `e0`, is refused (`authorized=0`) and logged at CRIT. Limit: a driver that binds before udev acts has a few milliseconds. usbguard closes that window but is a larger change (it blocks every new USB device until a rule allows it). |
| **Malformed HCI events or data** aimed at host Bluetooth bugs | possible in principle; such host bugs exist | no practical guard beyond a current kernel. The test boot is observed: kernel log, KASAN-free stock kernel, the HCI capture. |
| **DMA into host memory** | not over USB (unlike PCIe or Thunderbolt) | none needed |
| **Radio-side misbehaviour** | affects Bluetooth traffic, not the host | the test watches links and pairing |

## The test (on the operator's word)

1. **Stage:** `sudo contributions/CO-25-qualcomm-rom-report/firmware-20261207/install-for-test.sh`. It checks both
   SHA-256 values, installs the two files under the requested names and the port guard, and reloads udev rules
   only. Nothing else is reloaded.
2. **Cold boot:** power off, wait 30 s, power on.
3. **After the boot:**
   - check that the loaded files are the new ones: the "using rampatch/NVM file" lines plus the files' hashes;
   - check that no `bt-port-guard` line appears in `journalctl -t bt-port-guard`;
   - check that `3-3` is still `13d3:3503` with two class-e0 interfaces.
4. **Use the headsets as usual for some days.** The trial machinery counts links; mSBC and CVSD are counted
   separately. Compare with the 50 mSBC and 24 CVSD links on the Rome 3.2 files (BRIEF §0) and with the 20 mSBC links
   of 11-26 to 12-05 on stock `7.0.0-44`.
5. **Rollback at any sign of trouble:** `sudo …/rollback.sh`, then a cold boot. The packaged files were never
   touched.
6. **The result goes back to Zijun Hu on the thread,** in the operator's words.
