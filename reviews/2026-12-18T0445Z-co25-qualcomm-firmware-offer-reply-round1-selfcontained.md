# Qualcomm offered firmware for our Bluetooth controller: what to answer, and how to test it (review round 1)

Written 2026-12-18 04:45 UTC. Self-contained: everything needed is in this page. Nothing described here has been
sent, installed or run.

## What we ask of you

A Qualcomm engineer answered a public report of ours by offering new firmware for the laptop's Bluetooth
controller. His mail is eleven days old and unanswered. We ask you to judge three things:

1. the reply we propose to send now (section 6), sentence by sentence;
2. whether to reply before testing or after (section 7);
3. the test plan and its safety measures (section 5).

Treat every statement here as a claim to check, not as settled. Disagreement is welcome. The answer format is at
the end.

## 1. Background

- **The machine.** A laptop with a Qualcomm QCA9377 combined Wi-Fi and Bluetooth module, USB ID `13d3:3503` (IMC
  Networks), Ubuntu 24.04, kernel 7.0.0-44. Its Bluetooth controller reports ROM version `0x00000302`, build `0x111`.
- **The defect.** Until August 2026 the Linux driver `btusb` had no entry for this USB ID, so the controller ran its
  ROM firmware. In twelve recorded failures, the first HCI command sent after a wideband voice link (mSBC over SCO)
  came up got no reply; every later command timed out; only removing power recovered the controller.
- **The fix that exists.** Upstream commit `dc16388d45ec` ("Bluetooth: btusb: Add IMC Networks QCA9377 to quirks
  table", by another author) gives this ID the flag `BTUSB_QCA_ROME`. btusb then downloads two firmware files at
  start: `qca/rampatch_usb_00000302.bin` and `qca/nvm_usb_00000302.bin` (the "Rome 3.2" files of the linux-firmware
  collection). With them, 74 voice links (50 mSBC, 24 CVSD) on the same laptop and three headset models had no
  command timeout. Later, on the distribution's stock kernel with the same files: 20 more mSBC links, none failed.
- **What is not known.** What the ROM firmware does wrong. Our measurement does not separate the rampatch from the
  NVM, nor the firmware from the flag's other effects in the driver.

## 2. The public thread so far

All on the linux-bluetooth mailing list, subject "[REPORT] btusb: QCA9377 13d3:3503 on ROM firmware: HCI hang
during mSBC SCO". Quoted in full where short.

**2026-10-29, our report.** The defect and the numbers above, with two questions: is the hang known for this ROM,
and is there a list of USB IDs that need this set-up.

**2026-10-29, Zijun Hu (Qualcomm):**

> QCA9377 is not ROME(QCA6174A), btusb driver does not support it,
> linux-firmware repo also does not have firmware it.
>
> See table @qca_devices_table for supported controllers from ROME.

**2026-11-24, our reply.** It explained that this controller reports ROM `0x302`, which btusb's own table calls
"Rome 3.2", so btusb loads the Rome 3.2 files, and asked three questions. The first: "Are the Rome 3.2 rampatch and
NVM the intended files for the Bluetooth controller of a QCA9377 module that reports ROM 0x302? […] If no, what
should 13d3:3503 load instead?"

**2026-11-26, Zijun Hu,** under that first question (the other two were left without an answer):

> no, let me try to up-stream QCA9377 BTUSB firmware, you may override
> the one loaded currently by QCA9377 as WAR
> we will think about how to support it.

**2026-11-27, our acknowledgement:**

> Thank you. The Rome 3.2 rampatch and NVM are not the intended files
> for this chip.
>
> When the QCA9377 firmware is available for testing, I can test it on
> this module (13d3:3503, ROM 0x302 build 0x111) with the test that
> showed the hang: mSBC calls with headsets, counting HCI command
> timeouts after each SCO link comes up.

**2026-12-07, Zijun Hu** (the list in copy):

> https://github.com/zijuhu/qca_btfw/commit/70b73075914a433208b0786f461cfe745cd98831
>
> you may try with above QCA9377 BTUSB firmware
>
> thank you.

This last mail is the one to answer.

## 3. What the offered commit is (read on 2026-12-08)

- **The commit:** "Bluetooth: btusb: Add firmware for Qualcomm QCA9377", dated 2026-12-07, signed off by Zijun Hu at
  his Qualcomm address, firmware version string `BTFM.TF.1.5-00081-QCATFSWPZ-2`. It adds two files,
  `qca/rampatch_usb_00000302_0023.bin` and `qca/nvm_usb_00000302_0023.bin`, and an entry in the collection's index.
- **Where it lives:** a personal GitHub repository that is a copy of the linux-firmware collection plus this commit.
  The repository was created the same day; the account has no name or company; the commit is not cryptographically
  signed.
- **What vouches for it:** the link arrived in a mail that passed DKIM verification for Qualcomm's mail domains.
- **Not yet in the official linux-firmware collection:** no such file there and no merge request naming QCA9377
  when we looked.
- **The two files, fetched as data only:**

  | File | Bytes | SHA-256 |
  |---|---|---|
  | `rampatch_usb_00000302_0023.bin` | 65,124 | `4edc4b30c76ef925fe0a5a48c54e2d090d9ac7c1b9aa241777340ed71b189551` |
  | `nvm_usb_00000302_0023.bin` | 2,002 | `be348f5b742e8790e6c786b851b64e00c76e7c90f407f4122eee1d083d2d7090` |

- **What is in them, read as bytes:**
  - The rampatch has the same header layout as the Rome 3.2 one. At the offset where btusb reads the version it
    gives ROM `0x302` and patch version `0x3e8`, **the same number as the file in use today.** So the kernel's log
    line "QCA: patch rome 0x302 build 0x3e8" will not tell the two apart.
  - The NVM has the same 31 tags as today's NVM; 15 carry other values, in what look like radio calibration and
    power tables. That fits tuning for a different board.
  - No USB descriptor patterns and no strings naming host-side functions. Three new strings in the rampatch concern
    the controller's own command buffers ("USB: No Buffer For CMD!", "USB recover From No Buffer!") and repeated
    downloads ("USB: Patch and NVM already downloaded!"). Whether they relate to our hang is a guess the test could
    settle.

## 4. Would the kernel load these files as they are? No

The driver builds the NVM file name like this (Linux `drivers/bluetooth/btusb.c`, current development tree):

```c
	fw_subdir = qca_get_fw_subdirectory(ver);
	board_id = qca_extract_board_id(ver);
	...
	else
		len = snprintf(fwname, max_size, "qca/nvm_usb_%08x",
			       rom_version);
	if (variant)
		len += snprintf(fwname + len, max_size - len, "%s", variant);
	if (board_id)
		len += snprintf(fwname + len, max_size - len, "_%04x", board_id);
	len += snprintf(fwname + len, max_size - len, ".bin");
```

and the rampatch name always as `"qca/rampatch_usb_%08x.bin"`, with no board suffix in any case.

- On this laptop the kernel log shows requests for `qca/rampatch_usb_00000302.bin` and
  `qca/nvm_usb_00000302.bin` (boot of 2026-12-05). So this controller reports no board id.
- Therefore a kernel of today never asks for either `_0023` file on this machine. To test them, they have to be
  placed under the two plain names. The kernel searches `/lib/firmware/updates/` first, so the packaged files need
  not be touched.
- **Two things only Qualcomm can say:** whether loading them under the plain names is what he intends ("you may
  override the one loaded currently"), and whether an NVM made for board `0x0023` suits a module that reports no
  board id.

## 5. The test plan, with its safety measures

Nothing below is done. Each step needs the owner's word; the laptop is in daily use.

1. **Stage.** A script checks both SHA-256 values, copies the two files to
   `/lib/firmware/updates/qca/rampatch_usb_00000302.bin` and `…/nvm_usb_00000302.bin`, and installs a udev rule
   (next point). Nothing is reloaded except udev's rules.
2. **A guard against a changed USB identity.** The firmware runs on the controller's processor, not on the host's.
   The one host-side risk we could name is a controller that comes back as a different USB device. A udev rule on
   the controller's fixed internal port refuses and logs anything that is not `13d3:3503` with Bluetooth-class
   interfaces. Its limit: a driver that binds before udev acts has a few milliseconds.
3. **Cold boot.** Power off, wait 30 s, power on. (On this machine, reloading the driver is known to kill even a
   healthy controller until power is removed, so no reload is ever done.)
4. **Check after the boot:** the files the kernel loaded, identified by their hashes (the version number in the log
   is the same for old and new); no line from the guard; the port still shows `13d3:3503`.
5. **Use.** Normal use with the headsets for some days. The machine counts voice links and command timeouts,
   wideband and narrowband separately. Compare with 50 + 20 mSBC links without a timeout on the Rome 3.2 files.
6. **Rollback** at any sign of trouble: remove the two files and the rule, cold boot.
7. **Report** the result on the thread.

Known limits of this test: one module, three headsets; it can show "no timeout in N links", not the absence of the
defect; a difference in radio behaviour from the other board's NVM (range, drop-outs) would be noticed only
informally.

## 6. The reply we propose to send now

To Zijun Hu, the list and the thread's other recipients in copy, as a reply to his mail of 2026-12-07.

```
On Mon, 7 Dec 2026 at 20:25 +0800, Zijun Hu wrote:
> https://github.com/zijuhu/qca_btfw/commit/70b73075914a433208b0786f461cfe745cd98831
>
> you may try with above QCA9377 BTUSB firmware

Thank you, and sorry for the late answer. I have the two files and
will test them on this module (13d3:3503) and report here.

Two questions before I do, so that I test what you intend:

1. File names. On this controller btusb requests
   qca/rampatch_usb_00000302.bin and qca/nvm_usb_00000302.bin: it
   reports no board id, so btusb_generate_qca_nvm_name() adds no
   suffix, and the rampatch name never has one. The commit adds
   rampatch_usb_00000302_0023.bin and nvm_usb_00000302_0023.bin. For
   the test I would install them under the two names btusb requests.
   Is that what you intend?

2. Is the NVM for board 0x0023 the right one for this module, which
   reports no board id?

One observation: at the offset btusb reads, the new rampatch has the
same patch version, 0x3e8, as the Rome 3.2 one, so the "QCA: patch
rome 0x302 build 0x3e8" line is the same for both. I will identify
the loaded files by their SHA-256.

Iaroslav
```

## 7. The choice: when to reply

| | Option | For | Against |
|---|---|---|---|
| A | Send the reply above now; test when he has answered, or after a few days without an answer | he hears from us at last; the two questions may save a test of the wrong thing | two questions to a busy engineer who answered the last three in one line |
| B | Test first under the plain names, then report results and ask the two questions | he gets data, not questions; no further waiting on him | another week or two of silence; if the files are not meant for this board the test says little |
| C | Send only the first two sentences now (thanks, will test and report), test, then report with the questions | shortest; no burden on him now | the test may run on files he did not mean for this board |

Our reading is A, with the test started after about three working days even without an answer, saying in the
report that the files were loaded under the plain names. We are not certain; B is defensible.

## 8. Questions for you

1. Is any sentence of the reply wrong, unclear, or likely to be misread by a firmware engineer? Is anything in it
   noise that he does not need?
2. A, B or C, and why? Would you ask both questions, one, or none?
3. Is our reading of the file-name code right: can today's btusb ever request a `_0023` file for a controller that
   reports no board id?
4. Is the "same patch version 0x3e8" observation worth one paragraph in the mail, or better kept for the report of
   the result?
5. The test plan: is a step missing, unsafe or pointless? Is the USB-identity guard worth its complexity for
   firmware that arrived this way, or is there a simpler or stronger measure?
6. Provenance: is "a link in a DKIM-verified mail from the vendor's domain, to an unsigned commit in a new personal
   repository" enough to load the files on a machine in daily use? What would you want checked first?
7. Anything we did not ask.

## 9. Answer format

- A verdict on the reply: send as is / send with these changes (give the changed sentences) / do not send.
- Your choice of A, B or C with one or two sentences of reasoning.
- Findings numbered, each marked: defect, risk, or suggestion; and how sure you are.
- Say what you checked yourself and what you took from this page.
