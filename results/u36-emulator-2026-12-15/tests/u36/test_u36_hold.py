# SPDX-License-Identifier: GPL-2.0-or-later
"""
U36 prototype A: hold off incoming BR/EDR connections after Disconnect().

Scenarios a to h of the step-4 brief. host0 = the bluetoothd under test
($U36_HOST0_BLUETOOTHD), host1 = the 5.72 headset fixture. Scenario via
the test name; U36_REPS runs each; results to $U36_RESULTS (one JSON line
per run) and raw-<scenario>-<rep>.log in the working directory.
All action times are ms after the Disconnect() call on host0; page times of
the headset are ms after host1's own link-down event (about 5 ms later).
"""

import json
import os
import re
import time
from pathlib import Path

import pytest

from pytest_bluezenv import Bluetoothctl, host_config

from .co03_plugins import A2DP_SINK_UUID, A2DP_SOURCE_UUID, MediaApp
from .test_u36_pageback import lines, ms
from .u36_plugins import BtmonLB, CoBluetoothd, Headset, Recorder

pytestmark = [pytest.mark.vm]


def hosts_for():
    h0 = [BtmonLB(), CoBluetoothd("U36_HOST0_BLUETOOTHD"), Bluetoothctl(),
          MediaApp((A2DP_SOURCE_UUID,)), Recorder()]
    h1 = [CoBluetoothd("U36_HOST1_BLUETOOTHD"), Bluetoothctl(),
          MediaApp((A2DP_SINK_UUID,)), Headset()]
    return host_config(h0, h1, mem="784M")

REPS = int(os.environ.get("U36_REPS", "1"))

SCEN = {
    "a": dict(pages=[1400, 2700, 4000], observe=30),
    "b": dict(pages=[1400, 3900, 6400], observe=30),
    "c": dict(pages=[12000], observe=22),
    "d": dict(pages=[], actions=[(3000, "connect")], observe=20),
    "e": dict(pages=[1400, 14000, 21000],
              actions=[(3000, "block"), (17000, "unblock")], observe=30),
    "f": dict(pages=[1400, 2700, 4000], observe=30),
    "g": dict(pages=None, end_link=False, observe=20),
    "h": dict(pages=[8000], actions=[(3000, "restart")], observe=20),
    # step 5
    "A1": dict(pages=[8000], actions=[(3000, "kill")], observe=20),
    "A2": dict(pages=[], actions=[(3000, "connect")], observe=15),
    "A3": dict(pages=[1400], observe=14),
    "i": dict(pages=[1400], link_only=True, observe=20),
    "j": dict(legacy=True, observe=15),
}

DOWN = re.compile(r"Device ([0-9A-F:]{17}) disconnected, reason (\d+)")
BT = {
    "conn_request": re.compile(r"HCI Event: Connect Request"),
    "accept": re.compile(r"HCI Command: Accept Connection Request"),
    "reject": re.compile(r"HCI Command: Reject Connection Request"),
    "mgmt_block": re.compile(r"MGMT Command: Block Device"),
    "mgmt_unblock": re.compile(r"MGMT Command: Unblock Device"),
    "create_conn": re.compile(r"HCI Command: Create Connection"),
    "conn_complete": re.compile(r"HCI Event: Connect Complete"),
    "ev_blocked": re.compile(r"MGMT Event: Device Blocked"),
    "ev_unblocked": re.compile(r"MGMT Event: Device Unblocked"),
    "feat_event": re.compile(r"HCI Event: Read Remote Extended Features"),
    "auth_complete": re.compile(r"HCI Event: Auth Complete"),
    "name_req": re.compile(r"HCI Command: Remote Name Request"),
    "mgmt_connected": re.compile(r"MGMT Event: Device Connected"),
}
POLICY = {
    "bonded_acl": re.compile(r"Bonded BREDR ACL connected for"),
    "grace_start": re.compile(r"Starting \d+ second grace period for"),
    "grace_expired": re.compile(r"Grace period expired for"),
    "grace_cancel": re.compile(r"Audio connected during grace period"),
    "ending_returned": re.compile(r"Ending returned link of held device"),
    "auth_while_held": re.compile(r"Authorization request while held"),
    "auth_while_disc": re.compile(r"Authorization request while disconnecting"),
    "connected_callback": re.compile(r"hci\d+ device [0-9A-F:]{17} connected eir_len"),
}
STATE = re.compile(r"device ([0-9A-F:]{17}) profile (\S+) state changed: (\S+) -> (\S+) ")
HOLD = re.compile(r"Holding incoming BR/EDR connections of")
RELEASE = re.compile(r"Releasing hold of .*\((\w+)\)")
ERRLINE = re.compile(r"error|failed|critical|runtime error|Sanitizer", re.I)


def run(paired_hosts, caplog, sc, rep):
    cfg = SCEN[sc]
    host0, host1 = paired_hosts
    b1 = host1.bdaddr.upper()

    host0.bluetoothctl.send(f"trust {host1.bdaddr}\n")
    host1.bluetoothctl.send(f"trust {host0.bdaddr}\n")
    host0.bluetoothctl.send("scan off\n")
    host0.bluetoothctl.send(f"connect {host1.bdaddr}\n")
    host0.media.wait_transport(30)
    host1.media.wait_transport(30)
    time.sleep(1.5)

    host0.recorder.arm(host1.bdaddr)
    if cfg.get("legacy"):
        pg = None
    else:
        pg = cfg["pages"] if cfg["pages"] is not None else []
    host1.headset.arm(host0.bdaddr, reconnect=True, pages=pg,
                      end_link=cfg.get("end_link", True),
                      link_only=cfg.get("link_only", False))

    t_call = host0.recorder.disconnect()
    acts = []
    for at, what in cfg.get("actions", []):
        wait = (t_call + at * 1_000_000 - time.time_ns()) / 1e9
        if wait > 0:
            time.sleep(wait)
        if what == "connect":
            host0.recorder.call_method("Connect")
        elif what == "block":
            host0.recorder.set_prop("Blocked", True)
        elif what == "unblock":
            host0.recorder.set_prop("Blocked", False)
        elif what == "restart":
            host0.bluetoothd.restart()
        elif what == "kill":
            host0.bluetoothd.restart(hard=True)
        acts.append((ms(time.time_ns(), t_call), what))
    wait = (t_call + int(cfg["observe"] * 1e9) - time.time_ns()) / 1e9
    if wait > 0:
        time.sleep(wait)
    t_end = time.time_ns()

    # the guests' log lines arrive late; wait until they stop arriving
    quiet = 0
    last = -1
    for _ in range(15):
        n = len(caplog.records)
        quiet = quiet + 1 if n == last else 0
        last = n
        if quiet >= 2:
            break
        time.sleep(2)

    final_connected = host0.recorder.connected_now()
    final_blocked = host0.recorder.get_prop("Blocked")
    rec_events = host0.recorder.get_events()
    hs_events = host1.headset.get_events()
    connect_call = host0.recorder.get_call("Connect")

    bd = [(t, m) for t, m in lines(caplog, 0, "bluetoothd") if t >= t_call - 1_000_000]
    bm = [(t, m) for t, m in lines(caplog, 0, "btmon") if t >= t_call - 1_000_000]
    down = reason = None
    for t, m in bd:
        mm = DOWN.search(m)
        if mm and mm.group(1) == b1:
            down, reason = t, int(mm.group(2))
            break

    ev = {k: [ms(t, t_call) for t, m in bm if p.search(m)] for k, p in BT.items()}
    holds = [ms(t, t_call) for t, m in bd if HOLD.search(m)]
    releases = [(ms(t, t_call), RELEASE.search(m).group(1))
                for t, m in bd if RELEASE.search(m)]
    errs = [m[:160] for t, m in bd if ERRLINE.search(m)]
    connected_changes = [(ms(t, t_call), val) for t, path, iface, prop, val in rec_events
                         if prop == "Connected" and iface.endswith("Device1")]
    blocked_changes = [(ms(t, t_call), val) for t, path, iface, prop, val in rec_events
                       if prop == "Blocked"]
    pages = [(ms(t, t_call), n, a) for t, n, a in hs_events
             if n.startswith("page") or n in ("link_down_seen", "end_link_cmd")]

    # extra fields of step 5
    pol = {k: [ms(t, t_call) for t, m in bd if p.search(m)]
           for k, p in POLICY.items()}
    states = [(ms(t, t_call), mm.group(2), mm.group(3), mm.group(4))
              for t, m in bd for mm in [STATE.search(m)]
              if mm and mm.group(1) == b1]
    # time shown connected: Connected true to the next false (or to the end)
    n_true = 0
    total_conn_ms = 0.0
    t_up = None
    for t, val in connected_changes:
        if val is True and t_up is None:
            n_true += 1
            t_up = t
        elif val is False and t_up is not None:
            total_conn_ms += t - t_up
            t_up = None
    if t_up is not None:
        total_conn_ms += ms(t_end, t_call) - t_up
    bearer_changes = [(ms(t, t_call), val) for t, path, iface, prop, val in rec_events
                      if prop == "Connected" and "Bearer.BREDR1" in iface]
    bearer_true = sum(1 for t, v in bearer_changes if v is True)
    unblock_lines = [(ms(t, t_call), m[-90:]) for t, m in bd
                     if re.search(r"unblock", m, re.I)]
    # status lines after Create Connection / Connect Complete in the trace
    conn_status = []
    for i, (t, m) in enumerate(bm):
        if BT["conn_complete"].search(m) or BT["create_conn"].search(m):
            st = next((x for _, x in bm[i + 1:i + 6] if "Status:" in x), "")
            conn_status.append((ms(t, t_call), re.sub(r"\x1b\[[0-9;]*m", "", m)[:40].strip(),
                                re.sub(r"\x1b\[[0-9;]*m", "", st).strip()))
    first_after = {}
    if down is not None:
        t_cc = next((t for t, m in bm if t > down and BT["conn_complete"].search(m)), None)
        for k in ("feat_event", "auth_complete", "name_req", "mgmt_connected"):
            first_after[k] = next((t for t, m in bm if t_cc is not None and t >= t_cc
                                   and BT[k].search(m)), None)
        first_after["conn_complete"] = t_cc
    auth_before_features = bool(first_after.get("auth_complete") is not None and (
        first_after.get("feat_event") is None
        or first_after["auth_complete"] < first_after["feat_event"]))

    data = dict(
        scenario=sc, rep=rep, actions=acts,
        policy=pol, profile_states=states, connected_true_count=n_true,
        connected_total_ms=round(total_conn_ms, 1), unblock_lines=unblock_lines,
        bearer_changes=bearer_changes, bearer_true_count=bearer_true,
        conn_status=conn_status,
        ev_blocked_ms=ev["ev_blocked"], ev_unblocked_ms=ev["ev_unblocked"],
        create_conn_ms=ev["create_conn"],
        hci_order={k: ms(v, t_call) for k, v in first_after.items()},
        auth_before_features=auth_before_features,
        mgmt_connected_seen=first_after.get("mgmt_connected") is not None,
        accepted_links=len(ev["accept"]),
        ended_links=len(pol["ending_returned"]),
        link_down_ms=ms(down, t_call), link_down_reason=reason,
        conn_request_ms=ev["conn_request"], accept_ms=ev["accept"],
        reject_ms=ev["reject"], mgmt_block_ms=ev["mgmt_block"],
        mgmt_unblock_ms=ev["mgmt_unblock"],
        hold_armed_ms=holds, hold_released=releases,
        connected_changes=connected_changes, blocked_changes=blocked_changes,
        final_connected=final_connected, final_blocked=final_blocked,
        host0_connect_call=dict(ok=connect_call.get("ok"),
                                error=connect_call.get("error"),
                                reply_ms=ms(connect_call.get("t_reply"), t_call)),
        headset=pages, error_lines=errs[:8], error_line_count=len(errs),
    )

    out = Path(f"raw-{sc}-{rep}.log")
    with open(out, "w") as f:
        f.write(f"# t0 = Disconnect call at {t_call} ns; ms after t0\n")
        merged = [(t, "host0 bluetoothd", m) for t, m in bd if t <= t_end]
        merged += [(t, "host0 btmon", m) for t, m in bm if t <= t_end]
        merged += [(t, "host0 dbus", f"{p} {i} {k} = {v}")
                   for t, p, i, k, v in rec_events]
        merged += [(t, "host1 headset", f"{n} {a}") for t, n, a in hs_events]
        merged.sort(key=lambda x: x[0])
        for t, src, m in merged:
            f.write(f"{ms(t, t_call):>9} ms  {src:17} {m}\n")

    path = Path(os.environ.get("U36_RESULTS", "u36-hold-results.jsonl"))
    with open(path, "a") as f:
        f.write(json.dumps(data) + "\n")
    return data


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_a_three_pages_1300(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "a", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_b_three_pages_2500(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "b", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_c_page_after_hold(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "c", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_d_connect_in_hold(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "d", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_e_blocked_in_hold(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "e", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_f_control_three_pages(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "f", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_g_own_timer_ends_link(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "g", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_h_restart_in_hold(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "h", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_k1_hard_kill_in_hold(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "A1", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_k2_connect_in_hold_variant(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "A2", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_k3_mgmt_events(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "A3", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_i_link_only(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "i", rep)


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_j_plain_pageback(paired_hosts, caplog, rep):
    run(paired_hosts, caplog, "j", rep)
