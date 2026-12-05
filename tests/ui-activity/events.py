"""Fixture builder for tools/bt-ui-activity's tests (tests/run-tests).

Written apart from the tool on purpose: the tests check the tool against the
kernel's format (struct input_event on x86_64: two 64-bit longs for the
timeval, u16 type, u16 code, s32 value; 24 bytes), not against a second copy
of the tool's own decoder.

  python3 events.py <spec dir> <out dir>
      every <name>.events in <spec dir> becomes <out dir>/<name>, binary.
      A spec line is `+<seconds> <TYPE> <code> <value>`, the time relative to
      the file's `base <epoch>` line; TYPE is EV_SYN, EV_KEY, EV_REL, EV_ABS,
      EV_MSC or EV_SW; '#' starts a comment.
  python3 events.py --sysfs <tree.tsv> <out dir>
      a fake sysfs: each line `<path><TAB><content>` becomes a file.
  python3 events.py --all-keys <epoch> <out file>
      a press and a release of every EV_KEY code 0..767, all in one second.
  python3 events.py --typing <seconds> <epoch> <keyboard out> <pointer out>
      continuous use: every second five text-key presses and releases (each
      with its scan code) and a pointer movement; a click every tenth second.
"""

import os
import struct
import sys

EVENT = struct.Struct("=qqHHi")
TYPES = {"EV_SYN": 0, "EV_KEY": 1, "EV_REL": 2, "EV_ABS": 3, "EV_MSC": 4, "EV_SW": 5}


def pack(t, etype, code, value):
    sec = int(t)
    usec = int(round((t - sec) * 1e6))
    return EVENT.pack(sec, usec, etype, code, value)


def from_spec(path):
    base, out = None, bytearray()
    with open(path) as fh:
        for line in fh:
            line = line.split("#", 1)[0].split()
            if not line:
                continue
            if line[0] == "base":
                base = int(line[1])
                continue
            rel, etype, code, value = line
            out += pack(base + float(rel), TYPES[etype], int(code, 0), int(value, 0))
    return bytes(out)


def main(argv):
    if argv[0] == "--sysfs":
        with open(argv[1]) as fh:
            for line in fh:
                if not line.strip() or line.startswith("#"):
                    continue
                rel, content = line.rstrip("\n").split("\t", 1)
                dest = os.path.join(argv[2], rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "w") as f:
                    f.write(content + "\n")
    elif argv[0] == "--all-keys":
        t = int(argv[1]) + 0.25
        with open(argv[2], "wb") as f:
            for code in range(768):
                f.write(pack(t, 1, code, 1) + pack(t, 0, 0, 0) + pack(t, 1, code, 0) + pack(t, 0, 0, 0))
    elif argv[0] == "--typing":
        seconds, start = int(argv[1]), int(argv[2])
        letters = [16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 30, 31, 32, 33, 34, 35, 36, 37, 38, 44, 45, 46, 47, 48, 49, 50]
        with open(argv[3], "wb") as kb, open(argv[4], "wb") as ptr:
            for s in range(seconds):
                for i in range(5):
                    t = start + s + 0.1 + i * 0.15
                    code = letters[(s * 5 + i) % len(letters)]
                    kb.write(pack(t, 4, 4, code) + pack(t, 1, code, 1) + pack(t, 0, 0, 0)
                             + pack(t + 0.05, 4, 4, code) + pack(t + 0.05, 1, code, 0) + pack(t + 0.05, 0, 0, 0))
                t = start + s + 0.5
                ptr.write(pack(t, 2, 0, 3) + pack(t, 2, 1, -2) + pack(t, 0, 0, 0))
                if s % 10 == 0:
                    ptr.write(pack(t + 0.1, 1, 0x110, 1) + pack(t + 0.1, 0, 0, 0)
                              + pack(t + 0.15, 1, 0x110, 0) + pack(t + 0.15, 0, 0, 0))
    else:
        os.makedirs(argv[1], exist_ok=True)
        for name in sorted(os.listdir(argv[0])):
            if name.endswith(".events"):
                with open(os.path.join(argv[1], name[:-len(".events")]), "wb") as f:
                    f.write(from_spec(os.path.join(argv[0], name)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
