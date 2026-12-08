#!/bin/bash
# install-for-test.sh — stage the QCA9377 firmware Qualcomm offered (2026-12-07) for ONE test boot, with the
# USB port guard. RUN ONLY ON THE OPERATOR'S WORD, then cold-boot (power off, wait 30 s, power on).
#
# - The files are taken from the verified download (tmp/qca9377-fw-verify/download/) and refused unless their
#   SHA-256 matches the values recorded in README.md.
# - They go to /lib/firmware/updates/qca/ under the names this kernel requests (it reports no board id, so it
#   asks for qca/rampatch_usb_00000302.bin and qca/nvm_usb_00000302.bin). /lib/firmware/updates comes before
#   /lib/firmware in the kernel's search order; the packaged files are not touched. rollback.sh undoes it.
# - Nothing is reloaded: no module reload, no rebind (they kill this controller, EX-046). The new files take
#   effect only at the next boot.
set -u
[[ $(id -u) == 0 ]] || { echo "install-for-test: run as root" >&2; exit 2; }
SRC=/root/exp/qca9377-bt-hang/tmp/qca9377-fw-verify/download
HERE=$(dirname "$(readlink -f "$0")")
want_r=4edc4b30c76ef925fe0a5a48c54e2d090d9ac7c1b9aa241777340ed71b189551
want_n=be348f5b742e8790e6c786b851b64e00c76e7c90f407f4122eee1d083d2d7090
got_r=$(sha256sum "$SRC/rampatch_usb_00000302_0023.bin" | cut -d' ' -f1)
got_n=$(sha256sum "$SRC/nvm_usb_00000302_0023.bin" | cut -d' ' -f1)
[[ "$got_r" == "$want_r" && "$got_n" == "$want_n" ]] || { echo "install-for-test: SHA-256 mismatch, nothing installed" >&2; exit 1; }
[[ -e /lib/firmware/updates/qca/rampatch_usb_00000302.bin || -e /lib/firmware/updates/qca/nvm_usb_00000302.bin ]] \
	&& { echo "install-for-test: files already present in /lib/firmware/updates/qca/, nothing changed" >&2; exit 1; }
install -d -m 0755 /lib/firmware/updates/qca || exit 1
install -m 0644 "$SRC/rampatch_usb_00000302_0023.bin" /lib/firmware/updates/qca/rampatch_usb_00000302.bin || exit 1
install -m 0644 "$SRC/nvm_usb_00000302_0023.bin" /lib/firmware/updates/qca/nvm_usb_00000302.bin || exit 1
install -m 0644 "$HERE/bt-port-guard.rules" /etc/udev/rules.d/10-bt-port-guard.rules || exit 1
udevadm control --reload || exit 1
sha256sum /lib/firmware/updates/qca/rampatch_usb_00000302.bin /lib/firmware/updates/qca/nvm_usb_00000302.bin /etc/udev/rules.d/10-bt-port-guard.rules
echo "Staged. Now a COLD boot: power off, wait 30 s, power on. Then follow README.md, 'After the boot'."
