# SPDX-License-Identifier: GPL-2.0-or-later
"""
U36 VM host plugins for pytest-bluezenv.

- CoBluetoothd: bluetoothd from an explicit path (environment variable
  <exe_var> of the tester side).
- Recorder (host0): timestamps every PropertiesChanged of the peer's
  org.bluez.Device1 and MediaTransport1 objects, and issues
  Device1.Disconnect from its own D-Bus connection (the "D-Bus client").
- Headset (host1): the remote that ends the link itself. Once the peer has
  closed the A2DP transport (MediaTransport1 removed on host1), host1 ends
  the ACL with the management "disconnect" command at once, waits <delay_ms>
  after its own link-down event, then calls Device1.Connect on the peer
  (ACL page plus profiles), retrying <retries> more times if Connect fails.
  reconnect=False gives the control headset that does not connect back.

Times are time.time_ns() of the guest that observed the event.
"""

import logging
import os
import subprocess
import time

import dbus
import dbus.service
from gi.repository import GLib

from pytest_bluezenv import Bluetoothd, HostPlugin
from pytest_bluezenv import utils

DEV_IFACE = "org.bluez.Device1"
TRANSPORT_IFACE = "org.bluez.MediaTransport1"
PROPS_IFACE = "org.freedesktop.DBus.Properties"
OM_IFACE = "org.freedesktop.DBus.ObjectManager"


def _now_ns():
    return time.time_ns()


def _plain(v):
    if isinstance(v, (dbus.Array, list)):
        return [_plain(x) for x in v]
    if isinstance(v, dbus.Boolean):
        return bool(v)
    if isinstance(v, (dbus.Byte, dbus.Int16, dbus.UInt16, dbus.Int32, dbus.UInt32,
                      dbus.Int64, dbus.UInt64)):
        return int(v)
    return str(v)


def dev_path(addr):
    return "/org/bluez/hci0/dev_" + addr.upper().replace(":", "_")


class CoBluetoothd(Bluetoothd):
    def __init__(self, exe_var, env=None, **kw):
        super().__init__(**kw)
        self.exe_var = exe_var
        self.extra_env = dict(env or {})

    def presetup(self, config):
        self.exe = os.environ[self.exe_var]
        if not os.path.isfile(self.exe):
            raise FileNotFoundError(self.exe)

    def setup(self, impl):
        os.environ.update(self.extra_env)
        logging.getLogger("u36").info(f"bluetoothd {self.exe} env {self.extra_env}")
        super().setup(impl)


class Recorder(HostPlugin):
    """host0: timestamped D-Bus property changes of the peer, and the
    Disconnect call"""

    name = "recorder"
    depends = []

    @utils.mainloop_wrap
    def setup(self, impl):
        self.log = logging.getLogger("recorder")
        self.bus = utils.get_dbus()
        self.events = []
        self.calls = {}
        self.client = None
        self.peer = None

    def teardown(self):
        pass

    def _on_props(self, iface, changed, invalidated, path=None):
        if self.peer is None or not str(path).startswith(self.peer):
            return
        if iface not in (DEV_IFACE, TRANSPORT_IFACE):
            return
        t = _now_ns()
        for k, v in changed.items():
            self.events.append((t, str(path), str(iface), str(k), _plain(v)))
            self.log.info(f"{path} {iface} {k} = {_plain(v)}")

    def _on_added(self, path, ifaces):
        if self.peer is None or not str(path).startswith(self.peer):
            return
        self.events.append((_now_ns(), str(path), "InterfacesAdded",
                            ",".join(str(i) for i in ifaces), None))

    def _on_removed(self, path, ifaces):
        if self.peer is None or not str(path).startswith(self.peer):
            return
        self.events.append((_now_ns(), str(path), "InterfacesRemoved",
                            ",".join(str(i) for i in ifaces), None))

    def arm(self, peer_addr):
        """start recording for the device object of <peer_addr>"""

        def go():
            self.peer = dev_path(peer_addr)
            self.bus.add_signal_receiver(
                self._on_props, "PropertiesChanged", PROPS_IFACE, "org.bluez",
                path_keyword="path", )
            self.bus.add_signal_receiver(
                self._on_added, "InterfacesAdded", OM_IFACE, "org.bluez")
            self.bus.add_signal_receiver(
                self._on_removed, "InterfacesRemoved", OM_IFACE, "org.bluez")
            self.client = dbus.SystemBus(private=True)
            self.client.set_exit_on_disconnect(False)

        utils.mainloop_invoke(go)
        return _now_ns()

    def disconnect(self):
        """Device1.Disconnect from a separate D-Bus connection, async;
        returns the call time"""
        rec = self.calls["Disconnect"] = {}

        def go():
            rec["t_call"] = _now_ns()
            obj = self.client.get_object("org.bluez", self.peer)
            iface = dbus.Interface(obj, DEV_IFACE)

            def ok():
                rec["t_reply"] = _now_ns()
                rec["ok"] = True

            def err(exc):
                rec["t_reply"] = _now_ns()
                rec["error"] = exc.get_dbus_name()

            iface.Disconnect(reply_handler=ok, error_handler=err, timeout=40)
            return False

        utils.mainloop_invoke(go)
        return rec["t_call"]

    def get_call(self, name):
        return dict(self.calls.get(name, {}))

    def get_events(self):
        return list(self.events)

    def connected_now(self):
        def get():
            obj = self.bus.get_object("org.bluez", self.peer)
            props = dbus.Interface(obj, PROPS_IFACE)
            return bool(props.Get(DEV_IFACE, "Connected"))

        try:
            return utils.mainloop_invoke(get)
        except dbus.DBusException as exc:
            return "error:" + exc.get_dbus_name()

    def transports(self):
        def get():
            om = dbus.Interface(self.bus.get_object("org.bluez", "/"), OM_IFACE)
            return sorted(str(p) for p, i in om.GetManagedObjects().items()
                          if TRANSPORT_IFACE in i and str(p).startswith(self.peer))

        return utils.mainloop_invoke(get)


class Headset(HostPlugin):
    """host1: ends the link itself after the peer closed A2DP, then pages
    back (see the module doc)"""

    name = "headset"
    depends = []

    @utils.mainloop_wrap
    def setup(self, impl):
        self.log = logging.getLogger("headset")
        self.bus = utils.get_dbus()
        self.events = []
        self.cfg = None
        self.state = "idle"
        self.attempts = 0
        self.peer = None
        self.peer_addr = None

    def teardown(self):
        pass

    def _ev(self, name, arg=None):
        self.events.append((_now_ns(), name, arg))
        self.log.info(f"event {name} {arg}")

    def arm(self, peer_addr, reconnect=True, delay_ms=1400, retries=2,
            retry_gap_ms=3000, trigger_extra_ms=0, down_wait_ms=3000,
            link_only=False):
        """watch for the peer closing the A2DP transport"""

        def go():
            self.cfg = dict(reconnect=reconnect, delay_ms=delay_ms, retries=retries,
                            retry_gap_ms=retry_gap_ms,
                            trigger_extra_ms=trigger_extra_ms,
                            down_wait_ms=down_wait_ms, link_only=link_only)
            self.peer_addr = peer_addr
            self.peer = dev_path(peer_addr)
            self.state = "armed"
            self.attempts = 0
            self.bus.add_signal_receiver(
                self._on_removed, "InterfacesRemoved", OM_IFACE, "org.bluez")
            self.bus.add_signal_receiver(
                self._on_props, "PropertiesChanged", PROPS_IFACE, "org.bluez",
                path_keyword="path")
            self._ev("armed", dict(self.cfg))

        utils.mainloop_invoke(go)

    # -- triggers -----------------------------------------------------

    def _on_removed(self, path, ifaces):
        if self.state != "armed" or not str(path).startswith(self.peer):
            return
        if TRANSPORT_IFACE not in [str(i) for i in ifaces]:
            return
        self.state = "triggered"
        self._ev("transport_removed", str(path))
        GLib.timeout_add(max(1, self.cfg["trigger_extra_ms"]), self._end_link)

    def _end_link(self):
        exe = utils.find_exe("tools", "btmgmt")
        self._ev("end_link_cmd", None)
        self.state = "ending"
        self.proc = subprocess.Popen(
            [exe, "--index", "0", "disconnect", self.peer_addr],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, encoding="utf-8")
        GLib.timeout_add(self.cfg["down_wait_ms"], self._down_timeout)
        GLib.timeout_add(50, self._poll_proc)
        return False

    def _poll_proc(self):
        if self.proc.poll() is None:
            return True
        out = self.proc.stdout.read()
        self._ev("end_link_done", out.strip()[-300:])
        return False

    def _on_props(self, iface, changed, invalidated, path=None):
        if str(path) != self.peer or iface != DEV_IFACE:
            return
        if "Connected" in changed and not bool(changed["Connected"]):
            self._ev("link_down_seen", None)
            if self.state == "ending":
                self.state = "waiting"
                self._schedule(self.cfg["delay_ms"])

    def _down_timeout(self):
        if self.state == "ending":
            self._ev("link_down_not_seen", None)
            self.state = "waiting"
            self._schedule(self.cfg["delay_ms"])
        return False

    # -- reconnect ----------------------------------------------------

    def _schedule(self, delay):
        if not self.cfg["reconnect"]:
            self._ev("no_reconnect_control", None)
            self.state = "done"
            return
        GLib.timeout_add(delay, self._connect)

    def _link_only(self):
        """bring back only the BR/EDR link: a raw L2CAP connection to the
        peer's SDP PSM (1) from the kernel; bluetoothd on this host is not
        asked to connect any profile. The socket is kept open so the link
        stays up."""
        import socket
        import threading

        self._ev("link_only_call", None)

        def run():
            try:
                s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_SEQPACKET,
                                  socket.BTPROTO_L2CAP)
                s.settimeout(20)
                s.connect((self.peer_addr, 1))
                self.link_sock = s
                self._ev("link_only_connected", None)
            except OSError as exc:
                self._ev("link_only_error", str(exc))
            self.state = "done"

        threading.Thread(target=run, daemon=True).start()
        return False

    def _connect(self):
        if self.cfg.get("link_only"):
            return self._link_only()
        self.attempts += 1
        n = self.attempts
        self._ev("connect_call", n)
        obj = self.bus.get_object("org.bluez", self.peer)
        iface = dbus.Interface(obj, DEV_IFACE)

        def ok():
            self._ev("connect_ok", n)
            self.state = "done"

        def err(exc):
            self._ev("connect_error", [n, exc.get_dbus_name(), str(exc.get_dbus_message())])
            if self.attempts <= self.cfg["retries"]:
                GLib.timeout_add(self.cfg["retry_gap_ms"], self._connect)
            else:
                self.state = "done"

        iface.Connect(reply_handler=ok, error_handler=err, timeout=40)
        return False

    def get_events(self):
        return list(self.events)

    def get_state(self):
        return self.state
