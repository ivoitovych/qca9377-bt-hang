# -*- coding: utf-8; mode: python; eval: (blacken-mode); -*-
# SPDX-License-Identifier: GPL-2.0-or-later
"""
Tests for a peer that returns right after Device1.Disconnect, using
bluetoothctl in VM instances
"""

import subprocess
import time

import dbus
import pytest

from pytest_bluezenv import find_exe, mainloop_wrap, get_dbus, run

from .test_a2dp import TRANSPORT_RE, a2dp_host_config, a2dp_hosts  # noqa: F401

pytestmark = [pytest.mark.vm]

# Time the peer waits after the link went down before it connects again
RETURN_DELAY = 1.4

# Time after the Device1.Disconnect call at which the state is checked
CHECK_TIME = 10.0

# Time after the Device1.Disconnect call of the Device1.Connect of the user
CONNECT_TIME = 3.0

# Time Device1.Connect may take to connect the device and its stream
CONNECT_LIMIT = 5.0


def vm_end_link(address):
    """
    End the link to the device at once, as a peer that drops the link itself
    as soon as the channels are closed does.
    """
    btmgmt = find_exe("tools", "btmgmt")
    result = run(
        [btmgmt, "--index", "0", "disconnect", address],
        stdout=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        encoding="utf-8",
    )
    assert result.returncode == 0


@mainloop_wrap
def vm_device_state(address):
    """
    The Connected property of the device and its MediaTransport1 objects.
    """
    bus = get_dbus()
    manager = dbus.Interface(
        bus.get_object("org.bluez", "/"), "org.freedesktop.DBus.ObjectManager"
    )
    objects = manager.GetManagedObjects()

    connected = None
    path = None
    for p, ifaces in objects.items():
        device = ifaces.get("org.bluez.Device1")
        if device is not None and device["Address"].lower() == address.lower():
            connected = bool(device["Connected"])
            path = str(p)

    transports = [
        str(p)
        for p, ifaces in objects.items()
        if "org.bluez.MediaTransport1" in ifaces and path and str(p).startswith(path)
    ]

    return connected, transports


def disconnect_and_drop_link(host0, host1, source, sink):
    """
    Disconnect the peer from host0. The peer ends the link itself as soon as
    host0 has closed the stream. Return the time of the Disconnect call.
    """
    source.expect(TRANSPORT_RE)
    _, m = sink.expect(TRANSPORT_RE)
    transport = m[0].decode("utf-8")

    start = time.monotonic()
    source.send(f"disconnect {host1.bdaddr}\n")

    # The transport of the peer is removed once the stream is closed
    # [DEL] is colored, so match around the escape sequences
    sink.expect(rf"DEL\S*\] Transport {transport}")
    host1.call(vm_end_link, host0.bdaddr)

    source.expect("Disconnection successful")

    return start


@a2dp_host_config
def test_disconnect_peer_returns(a2dp_hosts):
    host0, host1, source, sink = a2dp_hosts

    start = disconnect_and_drop_link(host0, host1, source, sink)

    # The peer connects again after a while
    time.sleep(RETURN_DELAY)
    sink.send(f"connect {host0.bdaddr}\n")

    time.sleep(max(0, start + CHECK_TIME - time.monotonic()))

    connected, transports = host0.call(vm_device_state, host1.bdaddr)
    assert connected is False
    assert transports == []


@a2dp_host_config
def test_disconnect_then_connect(a2dp_hosts):
    host0, host1, source, sink = a2dp_hosts

    start = disconnect_and_drop_link(host0, host1, source, sink)

    # The user connects the device again
    time.sleep(max(0, start + CONNECT_TIME - time.monotonic()))
    connect_start = time.monotonic()
    source.send(f"connect {host1.bdaddr}\n")

    # The transport may be reported before or after the reply
    pending = ["Connection successful", TRANSPORT_RE]
    while pending:
        idx, _ = source.expect(pending)
        pending.pop(idx)

    assert time.monotonic() - connect_start < CONNECT_LIMIT
