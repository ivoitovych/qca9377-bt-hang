# SPDX-License-Identifier: GPL-2.0-or-later
"""P3 helper: a Recorder that can call any interface method of the peer
device object (used for org.bluez.Bearer.LE1.Connect)."""

import dbus

from pytest_bluezenv import utils

from .u36_plugins import Recorder, _now_ns


from .le_utils_copy import LeAdvertiser


class LeAdv(LeAdvertiser):
    """LeAdvertiser without its own bluetoothd dependency (the host list
    already starts the bluetoothd under test)"""

    depends = ()


class LeRecorder(Recorder):
    name = "recorder"

    def call_iface(self, iface_name, method, label):
        """async <iface_name>.<method>() on the peer object, result under
        calls[label]"""
        rec = self.calls[label] = {}

        def go():
            rec["t_call"] = _now_ns()
            iface = dbus.Interface(self.client.get_object("org.bluez", self.peer),
                                   iface_name)

            def ok():
                rec.update(t_reply=_now_ns(), ok=True)

            def err(exc):
                rec.update(t_reply=_now_ns(), error=exc.get_dbus_name(),
                           msg=str(exc.get_dbus_message())[:100])

            getattr(iface, method)(reply_handler=ok, error_handler=err, timeout=40)
            return False

        utils.mainloop_invoke(go)
        return rec["t_call"]

    def has_iface(self, iface_name):
        def go():
            om = dbus.Interface(self.bus.get_object("org.bluez", "/"),
                                "org.freedesktop.DBus.ObjectManager")
            return iface_name in om.GetManagedObjects().get(
                dbus.ObjectPath(self.peer), {})

        return utils.mainloop_invoke(go)

    def get_iface_prop(self, iface_name, prop):
        def go():
            props = dbus.Interface(self.bus.get_object("org.bluez", self.peer),
                                   "org.freedesktop.DBus.Properties")
            v = props.Get(iface_name, prop)
            return bool(v) if isinstance(v, dbus.Boolean) else str(v)

        try:
            return utils.mainloop_invoke(go)
        except dbus.DBusException as exc:
            return "error:" + exc.get_dbus_name()
