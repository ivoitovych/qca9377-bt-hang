#!/usr/bin/env python3
"""U36: disconnect a connected headset in a chosen way and record whether, when and how often it comes back.
Second version, for the experiments asked for after the first batch (2026-12-15).

TOUCHES THE REAL BLUETOOTH of this machine: it disconnects, connects and (modes refuse, hold) blocks and unblocks
ONE paired device through bluetoothd's D-Bus interface, and (modes link, drop) sends management Disconnect commands
through btmgmt. It loads nothing, resets nothing and reads no key. Without --yes it only prints what it would do.

Modes:
  bus      Device1.Disconnect over D-Bus (what GNOME Settings sends)
  link     btmgmt disconnect: the host ends the link itself, at once
  refuse   Device1.Disconnect, then Blocked=true for the whole observation; Blocked=false at the end
  hold     Device1.Disconnect, then Blocked=true for --hold seconds counted from the link going down, then
           Blocked=false, and the observation goes on: tests a refusal of a given length
  drop     Device1.Disconnect; every time the device shows Connected again, the link is ended at once with
           btmgmt disconnect: tests "accept, then drop" against "refuse"
Stream state before the test:
  started    a silent stream is played until the transport is "active"
  suspended  the same, then the player is stopped and the transport waited for until "idle" (the daemon has
             suspended the stream), then --delay seconds, then the test: tests "Suspend before Close"
  idle       waits until the transport is "idle"; as-is takes what is there
Each run: a journal marker, the system bus recorded (busctl monitor), the Connected property polled ten times a
second for --observe seconds, every change printed with its time, one line in results.tsv. The radio side is read
afterwards from the always-on HCI capture with scripts/capture-window.sh.

usage: disconnect-probe-v2.py --addr XX:XX:XX:XX:XX:XX --mode bus|link|refuse|hold|drop
           --stream started|suspended|idle|as-is [--delay S] [--hold S] [--runs N] [--observe S] [--out DIR] [--yes]"""
import argparse
import datetime
import os
import subprocess
import sys
import time
import wave

BUS = "org.bluez"
USER, RUNTIME = "i", "/run/user/1000"
SILENCE = "/var/tmp/u36-silence.wav"
DV = "org.bluez.Device1"


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def run(cmd, check=False, timeout=30):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(cmd)}: {p.stderr.strip()}")
    return p


def prop(path, iface, name):
    p = run(["busctl", "get-property", BUS, path, iface, name])
    return p.stdout.strip().split(" ", 1)[1].strip('"') if p.returncode == 0 and " " in p.stdout else None


def transport(dev):
    for line in run(["busctl", "tree", BUS, "--list"]).stdout.split():
        if line.startswith(dev + "/") and "/fd" in line:
            return line
    return None


def stream_state(dev):
    t = transport(dev)
    return prop(t, "org.bluez.MediaTransport1", "State") if t else "none"


def wait_for(fn, want, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if fn() in want:
            return True
        time.sleep(0.1)
    return False


def make_silence():
    if not os.path.exists(SILENCE):
        with wave.open(SILENCE, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(48000)
            w.writeframes(bytes(48000 * 4 * 300))
        os.chmod(SILENCE, 0o644)


def play():
    make_silence()
    return subprocess.Popen(["runuser", "-u", USER, "--", "env", f"XDG_RUNTIME_DIR={RUNTIME}", "pw-play", SILENCE],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def link_disconnect(addr):
    """The management tool needs a terminal and then waits out its timeout: start it and do not wait."""
    return subprocess.Popen(["script", "-qec", f"btmgmt --timeout 2 disconnect {addr}", "/dev/null"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def set_blocked(dev, value):
    run(["busctl", "set-property", BUS, dev, DV, "Blocked", "b", "true" if value else "false"], check=True)
    if prop(dev, DV, "Blocked") != ("true" if value else "false"):
        raise RuntimeError(f"Blocked did not become {value}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--addr", required=True)
    ap.add_argument("--mode", required=True, choices=["bus", "link", "refuse", "hold", "drop"])
    ap.add_argument("--stream", required=True, choices=["started", "suspended", "idle", "as-is"])
    ap.add_argument("--delay", type=float, default=0.0, help="seconds between the suspend and the test")
    ap.add_argument("--hold", type=float, default=10.0, help="mode hold: seconds of refusal after the link is down")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--observe", type=float, default=30)
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)) + "/probe-runs-v2")
    ap.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    dev = "/org/bluez/hci0/dev_" + a.addr.upper().replace(":", "_")
    if not a.yes:
        print(f"PLAN ONLY (no --yes): {a.runs} run(s), mode {a.mode}, stream {a.stream}, delay {a.delay:g} s, hold "
              f"{a.hold:g} s, observe {a.observe:g} s each, device {dev}; now Connected={prop(dev, DV, 'Connected')}, "
              f"Trusted={prop(dev, DV, 'Trusted')}, Blocked={prop(dev, DV, 'Blocked')}, stream={stream_state(dev)}. "
              f"Nothing was changed.")
        return 0
    os.makedirs(a.out, exist_ok=True)
    results = os.path.join(a.out, "results.tsv")
    if not os.path.exists(results):
        open(results, "w").write("run_start\tmode\tstream_wanted\tdelay_s\thold_s\tstream_at_action\t"
                                 "suspend_to_action_s\tlink_seen_down_s\tconnected_true_at_s\tdrops\t"
                                 "connected_at_end\tnote\n")
    if prop(dev, DV, "Blocked") == "true":
        sys.exit("the device is Blocked already: not mine to change; stopping")
    for n in range(1, a.runs + 1):
        note, player, since_suspend = "", None, None
        if prop(dev, DV, "Connected") != "true":
            print(f"{now()} run {n}: not connected, asking bluetoothd to connect")
            run(["busctl", "call", BUS, dev, DV, "Connect"], timeout=40)
            if not wait_for(lambda: prop(dev, DV, "Connected"), {"true"}, 20):
                sys.exit("the device did not connect (off, out of range or in standby?): stopping")
            time.sleep(4)
        if a.stream in ("started", "suspended"):
            player = play()
            if not wait_for(lambda: stream_state(dev), {"active"}, 20):
                note = "stream did not become active"
            if a.stream == "suspended":
                time.sleep(3)
                player.terminate()
                player = None
                if not wait_for(lambda: stream_state(dev), {"idle"}, 30):
                    note = "stream did not become idle after the player stopped"
                t_idle = time.monotonic()
                time.sleep(a.delay)
                since_suspend = time.monotonic() - t_idle
        elif a.stream == "idle":
            if not wait_for(lambda: stream_state(dev), {"idle"}, 30):
                note = "stream did not become idle (something is playing)"
        at_action = stream_state(dev)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        mon = subprocess.Popen(["busctl", "monitor", BUS], stdout=open(os.path.join(a.out, f"bus-{stamp}.txt"), "w"),
                               stderr=subprocess.DEVNULL)
        if a.stream != "suspended":
            time.sleep(1)
        start_wall = now()
        run(["logger", "-t", "u36-probe", f"v2 run {n} mode {a.mode} stream {a.stream} {at_action} start"])
        t0 = time.monotonic()
        blocked, down, ups, drops, last, unblock_at = False, None, [], 0, None, None
        try:
            if a.mode == "link":
                link_disconnect(a.addr)
            else:
                run(["busctl", "call", BUS, dev, DV, "Disconnect"])
                if a.mode in ("refuse", "hold"):
                    set_blocked(dev, True)
                    blocked = True
            while time.monotonic() - t0 < a.observe:
                c = prop(dev, DV, "Connected")
                t = time.monotonic() - t0
                if c != last:
                    print(f"{now()} run {n}: Connected={c} at +{t:.2f} s")
                    if c == "false" and down is None:
                        down = t
                        if a.mode == "hold":
                            unblock_at = t + a.hold
                    if c == "true" and (down is not None or a.mode == "link") and last is not None:
                        ups.append(t)
                        if a.mode == "drop":
                            link_disconnect(a.addr)
                            drops += 1
                            print(f"{now()} run {n}: dropped again at +{t:.2f} s")
                    last = c
                if blocked and unblock_at is not None and t >= unblock_at:
                    set_blocked(dev, False)
                    blocked = False
                    print(f"{now()} run {n}: refusal lifted at +{t:.2f} s")
                time.sleep(0.1)
            end_state = prop(dev, DV, "Connected")
        finally:
            if blocked:
                set_blocked(dev, False)
                print(f"{now()} run {n}: Blocked set back to false, verified")
            if player:
                player.terminate()
            mon.terminate()
            run(["logger", "-t", "u36-probe", f"v2 run {n} end"])
        fmt = lambda v: "" if v is None else f"{v:.2f}"
        open(results, "a").write(f"{start_wall}\t{a.mode}\t{a.stream}\t{a.delay:g}\t{a.hold:g}\t{at_action}\t"
                                 f"{fmt(since_suspend)}\t{fmt(down)}\t{','.join(fmt(u) for u in ups)}\t{drops}\t"
                                 f"{end_state}\t{note}\n")
        print(f"{now()} run {n}: down +{fmt(down)} s, connected again at {[fmt(u) for u in ups] or 'never'}, "
              f"drops {drops}, at end Connected={end_state}")
        time.sleep(3)
    return 0


if __name__ == "__main__":
    sys.exit(main())
