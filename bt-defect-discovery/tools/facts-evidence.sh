#!/bin/bash
# facts-evidence.sh — re-derive the `read`, `doc` and `ext` rows of ../FACTS.md.
#
#   facts-evidence.sh BLUEZ_GIT KERNEL_GIT PIPEWIRE_GIT WIREPLUMBER_GIT
#
# Each argument is a git directory (bare or not) that holds the revision named
# below. For every fact it prints the command, its output (trimmed here, not by
# a pipe outside) and its exit status. It changes nothing.
# A missing revision is reported as such and counted; the script then exits 1.
set -u
[ $# -eq 4 ] || { sed -n '2,9p' "$0"; exit 2; }
BZ=$1; K=$2; PW=$3; WP=$4
BZR=1adfe662e; KR=cf357cfc02; PWR=20128216d; WPR=c6a331d2
bad=0
for pair in "$BZ $BZR" "$K $KR" "$PW $PWR" "$WP $WPR"; do
    set -- $pair
    git -C "$1" rev-parse -q --verify "$2^{commit}" >/dev/null 2>&1 \
        || { echo "MISSING: revision $2 in $1"; bad=1; }
done
[ $bad -eq 0 ] || exit 1
n=0
run() {  # run ID 'command'  — the command is printed as run, with the tree names
    local id=$1 cmd=$2 out rc
    out=$(BZ=$BZ K=$K PW=$PW WP=$WP BZR=$BZR KR=$KR PWR=$PWR WPR=$WPR bash -c "$cmd" 2>&1); rc=$?
    n=$((n+1))
    printf '%s\n  $ %s\n' "$id" "$cmd"
    printf '%s\n' "$out" | cut -c1-200 | sed 's/^/  | /'
    printf '  exit %s\n\n' "$rc"
    [ $rc -eq 0 ] || bad=1
}
run F-001 'git -C $BZ show $BZR:doc/mgmt-protocol.rst | sed -n "/^Stop Discovery\$/,/^Confirm Name\$/p" | grep -E "generates a Command|^:(Rejected|Invalid|Busy|Not|Failed)"'
run F-002 'git -C $BZ show $BZR:doc/mgmt-protocol.rst | grep -n -B2 -A2 "come and go multiple"'
run F-003 'git -C $BZ show $BZR:doc/mgmt-protocol.rst | sed -n "/^Set Powered\$/,/^Set Discoverable\$/p;/^Set Device Class\$/,/^Set Local Name\$/p" | grep -E -A1 "^Set (Powered|Device Class)\$|generates a Command" | grep -v -E "^(--|\`+)\$"'
run F-004 'git -C $BZ show $BZR:src/shared/mgmt.c | grep -n -A12 "^static bool can_write_data" | grep -n -E "pending_list|return"'
run F-005 'git -C $BZ show $BZR:src/shared/mgmt.c | sed -n "/^static void request_complete/,/^}/p" | grep -n -E "queue_remove_if|match_request|Unable to find|no opcode"'
run F-007 'git -C $BZ log -1 --format="%h %cs %s" 9015ae322; git -C $BZ log -1 --format="%h %cs %s" 86dfa8e3b'
run F-011 'git -C $BZ show $BZR:src/shared/mgmt.c | grep -n -B4 -A2 "request->callback(MGMT_STATUS_TIMEOUT, 0, NULL,"'
run F-012 'git -C $K show $KR:net/bluetooth/mgmt_util.c | sed -n "/^int mgmt_cmd_complete/,/^}/p" | grep -n -A9 "err = sock_queue_rcv_skb(sk, skb);"'
run F-085 'git -C $PW show $PWR:test/bluezenv/test_streaming.py | grep -n -A2 "BUG!: the bcast test is sometimes flaky"'
run F-020 'git -C $K show $KR:net/bluetooth/hci_core.c | sed -n "/^static void hci_cmd_timeout/,/^}/p" | grep -n -E "bt_dev_err|ETIMEDOUT|hdev->reset|cmd_cnt|queue_work"; git -C $K show $KR:include/net/bluetooth/hci.h | grep -n -E "define HCI_N?CMD_TIMEOUT"'
run F-021 'git -C $K show $KR:net/bluetooth/hci_core.c | sed -n "/^static void hci_ncmd_timeout/,/^}/p" | grep -n -E "ncmd = 0|hci_reset_dev"'
run F-022 'git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^static u8 mgmt_errno_status/,/^}/p" | grep -n -A1 "ETIMEDOUT"; git -C $K show $KR:net/bluetooth/mgmt.c | grep -n -E "MGMT_STATUS_TIMEOUT,.*(Connection Timeout|Host Timeout|LMP Response)"'
run F-023 'git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^static int stop_discovery(/,/^}/p" | grep -n -B1 -A3 "hci_discovery_active"; git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^void mgmt_cleanup/,/^}/p"'
run F-024 'git -C $K log -1 --format="%h %cs %s" 60b10121db; git -C $K log -1 --format=%b 60b10121db | grep -n -E "back to DISCOVERY_FINDING|can still complete afterwards"'
run F-025 'git -C $K show $KR:net/bluetooth/hci_event.c | sed -n "/^static u8 hci_cc_inquiry_cancel/,/^}/p" | grep -n -B3 -A3 "COMMAND_DISALLOWED"'
run F-026 'git -C $K log -1 --format="%h %cs %s" 5548fb51aa'
run F-060 'git -C $BZ show $BZR:emulator/hciemu.h | grep -n -E "HCIEMU_HOOK_|typedef bool \(\*hciemu_hook_func_t\)"'
run F-061 'git -C $BZ show $BZR:emulator/btdev.c | grep -n -A3 -E "run_hooks\(btdev, BTDEV_HOOK_(PRE|POST)_(CMD|EVT)" | grep -v "^--$" | sed -n "1,26p"'
run F-062 'git -C $BZ show $BZR:tools/mgmt-tester.c | grep -n -B6 "usleep(250000)" | grep -n -E "static bool|usleep"; echo "sleep calls in emulator/btdev.c and emulator/hciemu.c: $(git -C $BZ grep -h -E "usleep|sleep\(" $BZR -- emulator/btdev.c emulator/hciemu.c | wc -l)"'
run F-063 'git -C $BZ show $BZR:emulator/hciemu.h | grep -n "scan_enable"'
run F-064 'git -C $BZ show $BZR:tools/mgmt-tester.c | grep -n -E "^struct generic_data \{|hciemu_add_hook\(" | sed -n "1,4p"; git -C $BZ log -1 --format="%h %cs %s" 49a70562f'
run F-065 'git -C $BZ log -1 --format="%h %cs %s" a7e9a42a7; git -C $BZ log -1 --format=%b a7e9a42a7 | grep -n -E "tester +tests|mgmt-tester|l2cap-tester|iso-tester"'
run F-066 'git -C $BZ show $BZR:doc/test-functional.rst | grep -n -E "started lazily|not xfail"; git -C $BZ ls-tree -r --name-only $BZR test/functional | grep -c "/test_.*\.py$"'
run F-067 'git -C $K show $KR:drivers/usb/gadget/udc/dummy_hcd.c | grep -n -i "isochronous"'
run F-008 'git -C $BZ show $BZR:src/shared/mgmt.c | sed -n "/^unsigned int mgmt_send_nowait/,/^}/p" | grep -n -E "send_request|pending_list"; git -C $BZ show $BZR:src/shared/mgmt.c | sed -n "/^static bool can_write_data/,/^}/p" | grep -n -E "reply_queue|jump the queue"; git -C $BZ show $BZR:tools/mgmt-tester.c | grep -n -E "mgmt_send_nowait|\.force_power_off = true"'
run F-009 'git -C $K show $KR:net/bluetooth/mgmt_util.c | sed -n "/^int mgmt_cmd_complete/,/^}/p" | grep -n -E "sock_queue_rcv_skb|create_monitor_ctrl_event|HCI_CHANNEL_MONITOR"; git -C $K show $KR:net/bluetooth/mgmt_util.c | sed -n "/^int mgmt_cmd_status/,/^}/p" | grep -n -E "sock_queue_rcv_skb|HCI_CHANNEL_MONITOR"'
run F-010 'git -C $BZ show $BZR:doc/btmon-mgmt.rst | sed -n "/Diagnostic Meaning/,/Invalid Parameters/p" | grep -n -A2 -E "^   \* - 0x0[358]"'
run F-027 'git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^static void mgmt_class_complete/,/^}/p" | grep -n -A1 "mgmt_cmd_complete"; git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^static int set_dev_class(/,/^}/p" | grep -n -E "mgmt_cmd_status|mgmt_cmd_complete|mgmt_class_complete"'
run F-028 'git -C $K show $KR:net/bluetooth/hci_sync.c | sed -n "/^struct sk_buff \*__hci_cmd_sync_sk/,/^}/p" | grep -n -E "wait_event_interruptible_timeout|bt_to_errno|HCI_REQ_CANCELED|default:|ETIMEDOUT"; git -C $K show $KR:net/bluetooth/hci_core.c | sed -n "/^static void hci_cmd_timeout/,/^}/p" | grep -n -E "req_skb|hci_cmd_sync_cancel_sync|hdev->reset"'
run F-029 'git -C $K show $KR:net/bluetooth/lib.c | sed -n "/^int bt_to_errno/,/^}/p" | grep -n -A1 -E "case 0x05:|case 0x08:|case 0x10:"; git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^static u8 mgmt_status(int err)/,/^}/p" | grep -n -E "err < 0|mgmt_errno_status|mgmt_status_table"; git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^static u8 mgmt_errno_status/,/^}/p" | grep -c EACCES || true'
run F-030 'git -C $K show $KR:net/bluetooth/hci_sync.c | sed -n "/^int hci_stop_discovery_sync/,/^}/p" | grep -n -E "HCI_INQUIRY|HCI_OP_INQUIRY_CANCEL|hci_scan_disable_sync"'
run F-031 'git -C $K show $KR:net/bluetooth/af_bluetooth.c | sed -n "/^static int bt_sock_create/,/^}/p" | grep -n -A1 "init_net"'
run F-068 'git -C $BZ log -1 --format=%b 49a70562f | grep -n -E "96d006ae6445|LE Set Scan Enable \(disable\) was sent|scan timeout itself"; git -C $BZ show $BZR:tools/mgmt-tester.c | grep -n -A2 "Simultaneous discovery: with HCI_QUIRK_SIMULTANEOUS_DISCOVERY"'
run F-069 'git -C $BZ show $BZR:tools/test-runner.c | grep -n -E "id=fsdev-root,path=/,readonly=on|id=fsdev-coverage,path=%s,readonly=off|rootfstype=hostfs|\"hostfs=/\"|argv, \"ro\"|writable for coverage"'
run F-070 'git -C $BZ show $BZR:emulator/btdev.h | sed -n "/^enum btdev_type/,/};/p" | grep -c BTDEV_TYPE_; git -C $BZ show $BZR:emulator/hciemu.h | sed -n "/^enum hciemu_type/,/};/p" | grep -c HCIEMU_TYPE_'
run F-083 'git -C $PW show $PWR:test/bluezenv/test_streaming.py | sed -n "/def _record_thread/,/def pw_record_wait_signal/p" | grep -n -E "anything nonzero|exactness|underruns|any\(list\(block\)\)"'
run F-084 'git -C $PW show $PWR:test/bluezenv/test_streaming.py | grep -n -E "Only one switch|gets no reply from BlueZ"; git -C $PW show $PWR:test/bluezenv/test_streaming.py | sed -n "/    def shutdown/,/^    def /p" | grep -n -E "proc.wait|raise RuntimeError"'
run F-080 'git -C $PW show $PWR:test/bluezenv/test_streaming.py | grep -n -E "^def test_|assert host1.pipewire.pw_record_wait_signal"'
run F-081 'git -C $PW show $PWR:test/bluezenv/test_streaming.py | sed -n "/^def test_pipewire_bluez_restart/,/^bap_ucast_host/p" | grep -c -E "assert|wait_signal"; git -C $PW show $PWR:test/bluezenv/test_streaming.py | grep -c xfail; git -C $PW log -1 --format="%h %cs %s" 094cdbfb7; git -C $PW log -1 --format=%b 094cdbfb7 | grep -n -i xfail'
run F-082 'git -C $WP show $WPR:src/config/wireplumber.conf.d.examples/bluetooth.conf | grep -n "autoswitch"; git -C $WP show $WPR:src/scripts/device/autoswitch-bluetooth-profile.lua | grep -n "Settings.get_int"'
run F-013 'git -C $K show $KR:net/bluetooth/mgmt_util.c | sed -n "/^static struct sk_buff \*create_monitor_ctrl_event/,/^}/p" | grep -n -A2 "GFP_ATOMIC"; git -C $K show $KR:net/bluetooth/mgmt_util.c | sed -n "/^int mgmt_cmd_complete/,/^}/p" | grep -n -A4 "if (mskb) {"; git -C $K show $KR:net/bluetooth/hci_sock.c | sed -n "/^static void __hci_send_to_channel/,/^}/p" | grep -n -A5 "nskb = hci_skb_clone"'
run F-014 'git -C $K show $KR:net/bluetooth/hci_sock.c | grep -n -E "^static void send_monitor_control_replay|send_monitor_control_replay\(sk\);|put_unaligned_le32\(hci_pi\(sk\)->cookie"; git -C $K show $KR:net/bluetooth/hci_sock.c | sed -n "/^static int hci_sock_getsockopt_old/,/^}/p;/^static int hci_sock_getsockopt(/,/^}/p" | grep -n -E "case [A-Z_]+:"'
run F-027 'git -C $K show $KR:net/bluetooth/mgmt.c | sed -n "/^static int set_dev_class(/,/^}/p" | grep -n -E "MGMT_STATUS_|hdev_is_powered|mgmt_cmd_complete\(sk"'
run F-071 'git -C $BZ show $BZR:emulator/hciemu.h | grep -n -o -E "hciemu_get_[a-z_]+\("; git -C $BZ show $BZR:emulator/btdev.h | grep -n -o -E "btdev_get_[a-z_]+\("'
run F-072 'git -C $BZ show $BZR:tools/mgmt-tester.c | wc -l'
run F-015 'git -C $BZ show $BZR:src/shared/mgmt.c | sed -n "/^static bool can_read_data/,/^}/p" | grep -n -E "DBG\(mgmt|request_complete\(mgmt"'
run F-072 'git -C $BZ show $BZR:tools/mgmt-tester.c | grep -n "^int main"; git -C $BZ show $BZR:tools/mgmt-tester.c | wc -c'
run F-015 'git -C $BZ show $BZR:tools/mgmt-tester.c | grep -n -B1 "mgmt_set_debug(data->mgmt, print_debug"'
run F-073 'git -C $BZ show $BZR:Makefile.tools | grep -n -E "tools_mgmt_tester_SOURCES|tools/mgmt-tester tools/gap-tester"'
echo "$n commands run; $([ $bad -eq 0 ] && echo all exit 0 || echo SOME NON-ZERO)"
exit $bad
