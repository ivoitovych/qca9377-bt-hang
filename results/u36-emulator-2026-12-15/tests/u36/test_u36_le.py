# SPDX-License-Identifier: GPL-2.0-or-later
"""
U36 P3: a dual-mode, BR/EDR-bonded peer connected over LE only at the moment
of Device1.Disconnect, host0 = master + prototype A (U36_HOST0_BLUETOOTHD).
Records the hold lines, the Block/Unblock commands and the final bearer
states. One JSON line per run to $U36_RESULTS, raw log raw-P3-<rep>.log.
"""

import json
import os
import re
import time
from pathlib import Path

import pytest

from pytest_bluezenv import Bluetoothctl, host_config

from .test_u36_pageback import lines, ms
from .u36_le_plugins import LeAdv, LeRecorder
from .u36_plugins import BtmonLB, CoBluetoothd

pytestmark = [pytest.mark.vm]

REPS = int(os.environ.get("U36_REPS", "1"))
LE = "org.bluez.Bearer.LE1"
BREDR = "org.bluez.Bearer.BREDR1"
strip = re.compile(r"\x1b\[[0-9;]*m")


def hosts_le():
    h0 = [BtmonLB(), CoBluetoothd("U36_HOST0_BLUETOOTHD"), Bluetoothctl(), LeRecorder()]
    h1 = [CoBluetoothd("U36_HOST1_BLUETOOTHD"), Bluetoothctl(),
          LeAdv(service_uuids=("1800",))]
    return host_config(h0, h1, mem="784M")


@hosts_le()
@pytest.mark.parametrize("rep", range(REPS))
def test_hold_p3_le_only(paired_hosts, caplog, rep):
    host0, host1 = paired_hosts
    host0.bluetoothctl.send(f"trust {host1.bdaddr}\n")
    host1.bluetoothctl.send(f"trust {host0.bdaddr}\n")
    host0.recorder.arm(host1.bdaddr)

    out = dict(scenario="P3", rep=rep)
    end = time.monotonic() + 25
    while time.monotonic() < end and not host0.recorder.has_iface(LE):
        time.sleep(0.5)
    out["le_bearer_seen"] = host0.recorder.has_iface(LE)
    out["bredr_bearer_seen"] = host0.recorder.has_iface(BREDR)

    t_le = host0.recorder.call_iface(LE, "Connect", "le_connect")
    end = time.monotonic() + 20
    while time.monotonic() < end:
        if host0.recorder.get_iface_prop(LE, "Connected") is True:
            break
        time.sleep(0.5)
    out["le_connected_before"] = host0.recorder.get_iface_prop(LE, "Connected")
    out["bredr_connected_before"] = host0.recorder.get_iface_prop(BREDR, "Connected")
    out["device_connected_before"] = host0.recorder.connected_now()
    out["le_connect_call"] = host0.recorder.get_call("le_connect")
    time.sleep(1.0)

    t_call = host0.recorder.disconnect()
    time.sleep(16)
    t_end = time.time_ns()
    quiet = 0
    last = -1
    for _ in range(10):
        n = len(caplog.records)
        quiet = quiet + 1 if n == last else 0
        last = n
        if quiet >= 2:
            break
        time.sleep(2)

    bd = [(t, m) for t, m in lines(caplog, 0, "bluetoothd") if t >= t_call - 1_000_000]
    bm = [(t, m) for t, m in lines(caplog, 0, "btmon") if t >= t_call - 1_000_000]
    out["hold_lines"] = [(ms(t, t_call), m[-110:]) for t, m in bd
                         if re.search(r"Holding incoming|Releasing hold|block_address|unblock_address", m)]
    out["block_cmds"] = [(ms(t, t_call), strip.sub("", m).strip()[:60]) for t, m in bm
                         if re.search(r"MGMT Command: (Block|Unblock) Device|MGMT Event: Device (Blocked|Unblocked)", m)]
    out["disc_complete"] = [(ms(t, t_call), strip.sub("", x).strip()) for i, (t, m) in enumerate(bm)
                            if re.search(r"HCI Event: Disconnect Complete|LE Meta.*Disconnect", m)
                            for x in [next((y for _, y in bm[i + 1:i + 8] if "Reason:" in y), "")]]
    out["final"] = dict(
        device_connected=host0.recorder.connected_now(),
        le=host0.recorder.get_iface_prop(LE, "Connected"),
        bredr=host0.recorder.get_iface_prop(BREDR, "Connected"),
        blocked=host0.recorder.get_prop("Blocked"))
    out["events"] = [(ms(t, t_call), i.split(".")[-1], k, v)
                     for t, p, i, k, v in host0.recorder.get_events()
                     if k in ("Connected", "Blocked")]
    out["error_lines"] = [m[-120:] for t, m in bd if re.search(r"error|failed", m, re.I)][:8]

    with open(f"raw-P3-{rep}.log", "w") as f:
        f.write(f"# t0 = Disconnect at {t_call}\n")
        for t, m in sorted([(t, "bluetoothd " + m) for t, m in bd if t <= t_end] +
                           [(t, "btmon " + m) for t, m in bm if t <= t_end]):
            f.write(f"{ms(t, t_call):>9} ms {m}\n")
    with open(os.environ.get("U36_RESULTS", "u36-p3.jsonl"), "a") as f:
        f.write(json.dumps(out) + "\n")
