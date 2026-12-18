# SPDX-License-Identifier: GPL-2.0-or-later
"""
U36: a headset that ends the link itself after the user's Disconnect()
and pages back ~1.4 s later, against the unmodified bluetoothd on host0.

host0: bluetoothd under test ($U36_HOST0_BLUETOOTHD), A2DP source, bonded
       and TRUSTED peer; Recorder plugin = D-Bus client + property log;
       btmon.
host1: the "headset" ($U36_HOST1_BLUETOOTHD, the same unmodified build),
       A2DP sink; Headset plugin (u36_plugins.py).

Parameters (environment): U36_REPS (1), U36_DELAY_MS (1400), U36_RETRIES (2),
U36_STREAM (0/1: Acquire the transport before Disconnect), U36_OBSERVE_S (15).
Each run appends one JSON line to $U36_RESULTS and writes the raw
timestamped log of the observation window to raw-<test>-<rep>.log in the
working directory.
"""

import json
import os
import re
import time
from pathlib import Path

import pytest

from pytest_bluezenv import Bluetoothctl, Btmon, host_config

from .u36_plugins import CoBluetoothd, Headset, Recorder
from .co03_plugins import A2DP_SINK_UUID, A2DP_SOURCE_UUID, MediaApp

pytestmark = [pytest.mark.vm]

REPS = int(os.environ.get("U36_REPS", "1"))
DELAY_MS = int(os.environ.get("U36_DELAY_MS", "1400"))
RETRIES = int(os.environ.get("U36_RETRIES", "2"))
STREAM = os.environ.get("U36_STREAM", "0") == "1"
OBSERVE_S = float(os.environ.get("U36_OBSERVE_S", "15"))

DOWN = re.compile(r"Device ([0-9A-F:]{17}) disconnected, reason (\d+)")
PATTERNS = [
    ("dev_disconnected", re.compile(r"Device [0-9A-F:]{17} disconnected, reason")),
    ("connected_callback", re.compile(r"hci\d+ device [0-9A-F:]{17} connected eir_len")),
    ("incoming connect", re.compile(r"incoming connect from")),
    ("authorized to connect", re.compile(r"authorized to connect")),
    ("Authorization request while disconnecting",
     re.compile(r"Authorization request while disconnecting")),
    ("state changed", re.compile(r"profile .* state changed")),
    ("disconnect_timeout/request",
     re.compile(r"disconnect_timeout|device_request_disconnect|Disconnect\(\)|btd_device_disconnect")),
]
PROFILE_UP = re.compile(r"profile (a2dp-\w+|avrcp-\w+|\S+) state changed: \S+ -> connected")


def hosts_for():
    h0 = [Btmon(), CoBluetoothd("U36_HOST0_BLUETOOTHD"), Bluetoothctl(),
          MediaApp((A2DP_SOURCE_UUID,)), Recorder()]
    h1 = [CoBluetoothd("U36_HOST1_BLUETOOTHD"), Bluetoothctl(),
          MediaApp((A2DP_SINK_UUID,)), Headset()]
    return host_config(h0, h1, mem="784M")


def lines(caplog, idx, name):
    pat = re.compile(rf"^host\.\d+\.{idx}\.{name}$")
    return [(getattr(r, "nsec", int(r.created * 1e9)), r.getMessage())
            for r in list(caplog.records) if pat.match(r.name)]


def ms(t, t0):
    return None if t is None or t0 is None else round((t - t0) / 1e6, 1)


def run_case(paired_hosts, caplog, name, rep, reconnect, link_only=False):
    host0, host1 = paired_hosts
    b0 = host0.bdaddr.upper()
    b1 = host1.bdaddr.upper()

    # bonded (paired_hosts), now trusted on both sides, connected with A2DP
    host0.bluetoothctl.send(f"trust {host1.bdaddr}\n")
    host1.bluetoothctl.send(f"trust {host0.bdaddr}\n")
    host0.bluetoothctl.send("scan off\n")
    host0.bluetoothctl.send(f"connect {host1.bdaddr}\n")
    tp0 = host0.media.wait_transport(30)
    host1.media.wait_transport(30)
    time.sleep(1.5)

    host0.recorder.arm(host1.bdaddr)
    host1.headset.arm(host0.bdaddr, reconnect=reconnect, delay_ms=DELAY_MS,
                      retries=RETRIES, link_only=link_only)
    connected_before = host0.recorder.connected_now()

    stream = None
    if STREAM:
        ids = host0.media.seq([("app", "Acquire", tp0, 0)])
        stream = host0.media.results(ids, 8)[0].get("ok", False)
        time.sleep(0.5)

    t_call = host0.recorder.disconnect()
    time.sleep(OBSERVE_S)
    t_end = time.time_ns()

    final = host0.recorder.connected_now()
    rec_events = host0.recorder.get_events()
    hs_events = host1.headset.get_events()
    call = host0.recorder.get_call("Disconnect")

    bt = [(t, m) for t, m in lines(caplog, 0, "bluetoothd") if t >= t_call - 1_000_000]
    down = None
    reason = None
    for t, m in bt:
        mm = DOWN.search(m)
        if mm and mm.group(1) == b1:
            down, reason = t, int(mm.group(2))
            break
    incoming = connected_again = profile_again = conn_cb = authorized = None
    if down is not None:
        for t, m in bt:
            if t <= down:
                continue
            if conn_cb is None and PATTERNS[1][1].search(m):
                conn_cb = t
            if incoming is None and PATTERNS[2][1].search(m):
                incoming = t
            if authorized is None and PATTERNS[3][1].search(m):
                authorized = t
            if profile_again is None and PROFILE_UP.search(m):
                profile_again = t
        for t, path, iface, prop, val in rec_events:
            if (t > down and iface.endswith("Device1") and prop == "Connected"
                    and val is True):
                connected_again = t
                break
    connected_ev = [(ms(t, t_call), prop, val) for t, path, iface, prop, val in rec_events
                    if prop == "Connected" and iface.endswith("Device1")]
    n_auth_while_disc = sum(1 for t, m in bt if PATTERNS[4][1].search(m))
    data = dict(
        reconnect=reconnect, delay_ms=DELAY_MS, stream=stream,
        connected_before=connected_before,
        disconnect_reply=("ok" if call.get("ok") else call.get("error", "none")),
        disconnect_reply_ms=ms(call.get("t_reply"), t_call),
        link_down_ms=ms(down, t_call), link_down_reason=reason,
        conn_cb_ms=ms(conn_cb, t_call),
        incoming_connect_ms=ms(incoming, t_call),
        incoming_after_down_ms=ms(incoming, down),
        authorized_ms=ms(authorized, t_call),
        connected_true_again_ms=ms(connected_again, t_call),
        profile_connected_again_ms=ms(profile_again, t_call),
        auth_while_disconnecting=n_auth_while_disc,
        connected_events=connected_ev,
        final_connected=final,
        headset_events=[(ms(t, t_call), n, a) for t, n, a in hs_events],
    )
    data["reconnected"] = bool(final is True and connected_again is not None)

    # policy.c grace timer and host0's own profile connections
    def first_after(pattern, after):
        p = re.compile(pattern)
        for t, m in bt:
            if after is not None and t > after and p.search(m):
                return t
        return None

    bonded = first_after(r"Bonded BREDR ACL connected for", down)
    grace_start = first_after(r"Starting \d+ second grace period for", down)
    grace_exp = first_after(r"Grace period expired for", down)
    grace_cancel = first_after(r"Audio connected during grace period, cancelling", down)
    connecting = first_after(r"profile \S+ state changed: \S+ -> connecting", down)
    connecting_names = sorted({
        re.search(r"profile (\S+) state changed", m).group(1)
        for t, m in bt if down is not None and t > down
        and re.search(r"profile \S+ state changed: \S+ -> connecting", m)})
    n_incoming = sum(1 for t, m in bt if down is not None and t > down
                     and PATTERNS[2][1].search(m))
    states = {}
    for t, m in bt:
        mm = re.search(r"profile (\S+) state changed: \S+ -> (\S+) ", m)
        if mm:
            states[mm.group(1)] = mm.group(2)
    # HCI/MGMT event order of the NEW link, from host0's btmon trace
    bm = [(t, m) for t, m in lines(caplog, 0, "btmon")
          if down is not None and t > down]

    def bfirst(pattern, after=None):
        p = re.compile(pattern)
        for t, m in bm:
            if (after is None or t >= after) and p.search(m):
                return t
        return None

    t_cc = bfirst(r"HCI Event: Connect Complete")
    t_feat = bfirst(r"HCI Event: Read Remote Extended Features", t_cc)
    t_auth = bfirst(r"HCI Event: Auth Complete", t_cc)
    t_name = bfirst(r"HCI Command: Remote Name Request", t_cc)
    t_mgmt = bfirst(r"MGMT Event: Device Connected", t_cc)
    mgmt_ev = []
    for t, m in bm:
        if t_cc is not None and t >= t_cc and "MGMT Event: Device Connected" in m:
            ck = re.search(r"\{(0x[0-9a-f]+)\}", m)
            mgmt_ev.append((ms(t, t_call), ck.group(1) if ck else None))
    data.update(
        mgmt_connected_events=mgmt_ev,
        hci_connect_complete_ms=ms(t_cc, t_call),
        hci_remote_features_event_ms=ms(t_feat, t_call),
        hci_first_auth_complete_ms=ms(t_auth, t_call),
        hci_remote_name_request_ms=ms(t_name, t_call),
        mgmt_device_connected_ms=ms(t_mgmt, t_call),
        auth_before_features=bool(t_auth is not None and t_feat is not None
                                  and t_auth < t_feat),
        mgmt_connected_seen=t_mgmt is not None,
        anomaly=bool(final is False and any(
            v == "connected" for v in states.values())),
    )
    data.update(
        bonded_acl_ms=ms(bonded, t_call),
        grace_started_ms=ms(grace_start, t_call),
        grace_expired_ms=ms(grace_exp, t_call),
        grace_cancelled_ms=ms(grace_cancel, t_call),
        host0_connecting_ms=ms(connecting, t_call),
        host0_connecting_profiles=connecting_names,
        incoming_connects_after_down=n_incoming,
        profile_states_end=states,
    )

    # raw log of the window
    out = Path(f"raw-{name}-{rep}.log")
    with open(out, "w") as f:
        f.write(f"# t0 = Disconnect call at {t_call} ns; times below are ms after t0\n")
        merged = []
        for t, m in bt:
            if t <= t_end:
                merged.append((t, "host0 bluetoothd", m))
        for t, m in lines(caplog, 0, "btmon"):
            if t_call - 1_000_000 <= t <= t_end:
                merged.append((t, "host0 btmon", m))
        for t, path, iface, prop, val in rec_events:
            merged.append((t, "host0 dbus", f"{path} {iface} {prop} = {val}"))
        for t, n, a in hs_events:
            merged.append((t, "host1 headset", f"{n} {a}"))
        for t, m in lines(caplog, 1, "bluetoothd"):
            if t_call - 1_000_000 <= t <= t_end:
                merged.append((t, "host1 bluetoothd", m))
        merged.sort(key=lambda x: x[0])
        for t, src, m in merged:
            f.write(f"{ms(t, t_call):>9} ms  {src:17} {m}\n")

    if os.environ.get("U36_RAW", "all") == "anomaly" and not data["anomaly"]:
        out.unlink()  # raw log of a normal run left out; the result line stays

    path = Path(os.environ.get("U36_RESULTS", "u36-results.jsonl"))
    with open(path, "a") as f:
        f.write(json.dumps(dict(test=name, rep=rep, **data)) + "\n")
    return data


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_u36_headset_pages_back(paired_hosts, caplog, rep):
    d = run_case(paired_hosts, caplog, "pageback", rep, True)
    assert d["link_down_ms"] is not None, "host0 never saw the link go down"


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_u36_link_only(paired_hosts, caplog, rep):
    """host1 brings back only the BR/EDR link (raw L2CAP to SDP), no profile"""
    d = run_case(paired_hosts, caplog, "linkonly", rep, True, link_only=True)
    assert d["link_down_ms"] is not None, "host0 never saw the link go down"


@hosts_for()
@pytest.mark.parametrize("rep", range(REPS))
def test_u36_control_no_pageback(paired_hosts, caplog, rep):
    d = run_case(paired_hosts, caplog, "control", rep, False)
    assert d["link_down_ms"] is not None, "host0 never saw the link go down"
    assert d["final_connected"] is False
