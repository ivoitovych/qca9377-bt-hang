#!/usr/bin/env python3
"""U36: disconnect a connected headset in a chosen way and record whether, when and how often it comes back.

TOUCHES THE REAL BLUETOOTH of this machine: it disconnects, connects and (mode refuse) blocks and unblocks ONE
paired device through bluetoothd's D-Bus interface, and in mode link sends one management Disconnect through
btmgmt. It loads nothing, resets nothing and reads no key. Without --yes it only prints what it would do.

Modes (what is done at the moment of the test):
  bus      Device1.Disconnect over D-Bus: what GNOME Settings does, without GNOME          (experiment B, C)
  link     btmgmt disconnect: the host ends the link itself, at once                        (experiment D)
  refuse   Device1.Disconnect, then Blocked=true so that the kernel rejects the headset's
           page; Blocked=false again at the end, also if the script is interrupted          (experiment E)
Stream state before the test:
  started  a silent stream is played to the default output until the transport is "active"
  idle     waits until the transport is "idle" (nothing may be playing); gives up after 30 s
  as-is    takes what is there
Each run: a journal marker, the system bus recorded for the run (busctl monitor), the Connected property polled
four times a second for --observe seconds, one line in results.tsv. The radio side (who ended the link, each
page and reject) is read afterwards from the always-on HCI capture with scripts/capture-window.sh.

usage: disconnect-probe.py --addr XX:XX:XX:XX:XX:XX --mode bus|link|refuse --stream started|idle|as-is
                           [--runs N] [--observe SECONDS] [--out DIR] [--yes]"""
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
        time.sleep(0.25)
    return False


def make_silence():
    if not os.path.exists(SILENCE):
        with wave.open(SILENCE, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(48000)
            w.writeframes(bytes(48000 * 4 * 300))
        os.chmod(SILENCE, 0o644)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--addr", required=True)
    ap.add_argument("--mode", required=True, choices=["bus", "link", "refuse"])
    ap.add_argument("--stream", required=True, choices=["started", "idle", "as-is"])
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--observe", type=float, default=30)
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)) + "/probe-runs")
    ap.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    dev = "/org/bluez/hci0/dev_" + a.addr.upper().replace(":", "_")
    dv = "org.bluez.Device1"
    if not a.yes:
        print(f"PLAN ONLY (no --yes): {a.runs} run(s), mode {a.mode}, stream {a.stream}, observe {a.observe:g} s "
              f"each, device {dev}; now Connected={prop(dev, dv, 'Connected')}, Trusted={prop(dev, dv, 'Trusted')}, "
              f"Blocked={prop(dev, dv, 'Blocked')}, stream={stream_state(dev)}. Nothing was changed.")
        return 0
    os.makedirs(a.out, exist_ok=True)
    results = os.path.join(a.out, "results.tsv")
    if not os.path.exists(results):
        open(results, "w").write("run_start\tmode\tstream_wanted\tstream_at_action\taction_done_s\tlink_seen_down_s\t"
                                 "back_after_s\tconnected_at_end\tnote\n")
    if prop(dev, dv, "Blocked") == "true":
        sys.exit("the device is Blocked already: not mine to change; stopping")
    player = None
    for n in range(1, a.runs + 1):
        note = ""
        if prop(dev, dv, "Connected") != "true":
            print(f"{now()} run {n}: not connected, asking bluetoothd to connect")
            run(["busctl", "call", BUS, dev, dv, "Connect"], timeout=40)
            if not wait_for(lambda: prop(dev, dv, "Connected"), {"true"}, 20):
                sys.exit("the device did not connect (off, out of range or in standby?): stopping")
            time.sleep(4)
        if a.stream == "started":
            make_silence()
            player = subprocess.Popen(["runuser", "-u", USER, "--", "env", f"XDG_RUNTIME_DIR={RUNTIME}",
                                       "pw-play", SILENCE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if not wait_for(lambda: stream_state(dev), {"active"}, 20):
                note = "stream did not become active"
        elif a.stream == "idle":
            if not wait_for(lambda: stream_state(dev), {"idle"}, 30):
                note = "stream did not become idle (something is playing)"
        at_action = stream_state(dev)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        mon = subprocess.Popen(["busctl", "monitor", BUS], stdout=open(os.path.join(a.out, f"bus-{stamp}.txt"), "w"),
                               stderr=subprocess.DEVNULL)
        time.sleep(1)
        start_wall = now()
        run(["logger", "-t", "u36-probe", f"run {n} mode {a.mode} stream {at_action} start"])
        t0 = time.monotonic()
        blocked = False
        try:
            if a.mode == "link":
                run(["script", "-qec", f"btmgmt --timeout 5 disconnect {a.addr}", "/dev/null"])
            else:
                run(["busctl", "call", BUS, dev, dv, "Disconnect"])
                if a.mode == "refuse":
                    run(["busctl", "set-property", BUS, dev, dv, "Blocked", "b", "true"], check=True)
                    blocked = True
            done = time.monotonic() - t0
            down = back = None
            last = None
            while time.monotonic() - t0 < a.observe:
                c = prop(dev, dv, "Connected")
                t = time.monotonic() - t0
                if c != last:
                    print(f"{now()} run {n}: Connected={c} at +{t:.2f} s")
                    last = c
                if c == "false" and down is None:
                    down = t
                if c == "true" and down is not None and back is None:
                    back = t
                time.sleep(0.25)
            end_state = prop(dev, dv, "Connected")
        finally:
            if blocked:
                run(["busctl", "set-property", BUS, dev, dv, "Blocked", "b", "false"])
                print(f"{now()} run {n}: Blocked set back to false")
            if player:
                player.terminate()
                player = None
            mon.terminate()
            run(["logger", "-t", "u36-probe", f"run {n} end"])
        fmt = lambda v: "" if v is None else f"{v:.2f}"
        open(results, "a").write(f"{start_wall}\t{a.mode}\t{a.stream}\t{at_action}\t{done:.2f}\t{fmt(down)}\t"
                                 f"{fmt(back)}\t{end_state}\t{note}\n")
        print(f"{now()} run {n}: down +{fmt(down)} s, back +{fmt(back) or 'never'} s, at end Connected={end_state}")
        time.sleep(3)
    return 0


if __name__ == "__main__":
    sys.exit(main())
