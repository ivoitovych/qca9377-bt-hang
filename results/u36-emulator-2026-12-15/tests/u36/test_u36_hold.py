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
}

DOWN = re.compile(r"Device ([0-9A-F:]{17}) disconnected, reason (\d+)")
BT = {
    "conn_request": re.compile(r"HCI Event: Connect Request"),
    "accept": re.compile(r"HCI Command: Accept Connection Request"),
    "reject": re.compile(r"HCI Command: Reject Connection Request"),
    "mgmt_block": re.compile(r"MGMT Command: Block Device"),
    "mgmt_unblock": re.compile(r"MGMT Command: Unblock Device"),
}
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
    host1.headset.arm(host0.bdaddr, reconnect=True,
                      pages=cfg["pages"] if cfg["pages"] is not None else [],
                      end_link=cfg.get("end_link", True))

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

    data = dict(
        scenario=sc, rep=rep, actions=acts,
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
