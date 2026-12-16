# -*- coding: utf-8; mode: python; eval: (blacken-mode); -*-
# SPDX-License-Identifier: GPL-2.0-or-later
"""
Tests for a peer that returns after Device1.Disconnect, using bluetoothctl in
VM instances
"""

import subprocess
import time

import dbus
import pytest

from pytest_bluezenv import find_exe, get_dbus, mainloop_wrap, run

from .test_a2dp import TRANSPORT_RE, a2dp_host_config, a2dp_hosts  # noqa: F401

pytestmark = [pytest.mark.vm]

# Time the peer waits after the Disconnect reply before its first attempt to
# connect, and the times of its next two attempts after the first one
RETURN_DELAY = 1.4
RETURN_RETRIES = (2.5, 5.0)

# Time after the Device1.Disconnect call at which the state is checked: after
# the last attempt of the peer, leaving time for a connection to complete
CHECK_TIME = 8.0

# Time after the Device1.Disconnect call of the Device1.Connect of the user
CONNECT_TIME = 3.0

# Time Device1.Connect may take to connect the device and its stream
CONNECT_LIMIT = 5.0

# Time after the Device1.Disconnect call of the single attempt of a peer that
# returns later, and the time the device may take to be connected after that
LATE_RETURN_TIME = 15.0
LATE_RETURN_LIMIT = 5.0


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


def sleep_until(when):
    """
    Sleep until the given time of time.monotonic().
    """
    time.sleep(max(0, when - time.monotonic()))


@a2dp_host_config
def test_disconnect_peer_returns(a2dp_hosts):
    host0, host1, source, sink = a2dp_hosts

    start = disconnect_and_drop_link(host0, host1, source, sink)

    # The peer tries to connect again, and tries again if it does not succeed.
    # The next attempt is sent whatever the result of the previous one is.
    time.sleep(RETURN_DELAY)
    first = time.monotonic()
    sink.send(f"connect {host0.bdaddr}\n")

    for delay in RETURN_RETRIES:
        sleep_until(first + delay)
        sink.send(f"connect {host0.bdaddr}\n")

    sleep_until(start + CHECK_TIME)

    connected, transports = host0.call(vm_device_state, host1.bdaddr)
    assert connected is False
    assert transports == []


@a2dp_host_config
def test_disconnect_peer_connects_later(a2dp_hosts):
    host0, host1, source, sink = a2dp_hosts

    start = disconnect_and_drop_link(host0, host1, source, sink)

    # A peer that connects again much later is let in
    sleep_until(start + LATE_RETURN_TIME)
    attempt = time.monotonic()
    sink.send(f"connect {host0.bdaddr}\n")

    # The stream is set up by the connection of the peer
    connected, transports = False, []
    while time.monotonic() - attempt < LATE_RETURN_LIMIT:
        connected, transports = host0.call(vm_device_state, host1.bdaddr)
        if connected and transports:
            break
        time.sleep(0.5)

    assert connected is True
    assert transports != []


@a2dp_host_config
def test_disconnect_then_connect(a2dp_hosts):
    host0, host1, source, sink = a2dp_hosts

    start = disconnect_and_drop_link(host0, host1, source, sink)

    # The user connects the device again
    sleep_until(start + CONNECT_TIME)
    connect_start = time.monotonic()
    source.send(f"connect {host1.bdaddr}\n")

    # The transport may be reported before or after the reply
    pending = ["Connection successful", TRANSPORT_RE]
    while pending:
        idx, _ = source.expect(pending)
        pending.pop(idx)

    assert time.monotonic() - connect_start < CONNECT_LIMIT
