#!/bin/bash
# The "do not apply" note for CO-02 v1, as one reply to the v1 cover letter.
# Usage: send.sh --dry-run   (sends nothing; prints the headers and the RCPT TO list)
#        send.sh --send      (the operator's own step: asks before sending)
# Recipients: the v1 cover's own To/Cc, read from the lore archive (2026-12-05): the list and six people.
# No stable@ (outside review, rounds 1 to 3). --suppress-cc=all so that nothing is added from the body;
# every recipient is given explicitly below.
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
case "${1:-}" in
    --dry-run) mode=(--dry-run --confirm=never) ;;
    --send)    mode=(--confirm=always) ;;
    *) echo "usage: $0 --dry-run | --send" >&2; exit 2 ;;
esac
exec git -C /root/exp/qca9377-bt-hang send-email "${mode[@]}" \
    --suppress-cc=all \
    --to 'linux-bluetooth@vger.kernel.org' \
    --cc 'Marcel Holtmann <marcel@holtmann.org>' \
    --cc 'Luiz Augusto von Dentz <luiz.dentz@gmail.com>' \
    --cc 'Cen Zhang <zzzccc427@gmail.com>' \
    --cc 'Aldo Ariel Panzardo <qwe.aldo@gmail.com>' \
    --cc 'Hitalo Souza <enghitalo@gmail.com>' \
    --cc 'Pauli Virtanen <pav@iki.fi>' \
    --in-reply-to '<20261027165009.2401154-1-yaroslav.voytovych@gmail.com>' \
    "$here/note.txt"
