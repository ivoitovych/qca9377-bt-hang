#!/bin/bash
# rollback.sh — undo install-for-test.sh: remove the two staged firmware files (the packaged linux-firmware files
# were never touched, so the next cold boot loads them again). The port guard is kept unless --remove-guard is
# given. Nothing is reloaded; the change takes effect at the next cold boot.
set -u
[[ $(id -u) == 0 ]] || { echo "rollback: run as root" >&2; exit 2; }
for f in /lib/firmware/updates/qca/rampatch_usb_00000302.bin /lib/firmware/updates/qca/nvm_usb_00000302.bin; do
	[[ -e "$f" ]] && { sha256sum "$f"; rm -f "$f" && echo "removed $f"; }
done
rmdir /lib/firmware/updates/qca 2>/dev/null
if [[ "${1:-}" == --remove-guard ]]; then
	rm -f /etc/udev/rules.d/10-bt-port-guard.rules && udevadm control --reload && echo "port guard removed"
fi
echo "Rolled back. The packaged firmware loads at the next COLD boot."
