#!/usr/bin/env python3
"""inventory-counts.py: the textual counts behind the defect-discovery design.

Prints; reads only; changes nothing. Counts are by pattern matching on named
files and are good to a few per cent. "Referenced" means the name appears in
the file, not that the command is sent or the case is exercised.

  inventory-counts.py --bluez DIR --kernel DIR
  inventory-counts.py --fix-history GITDIR RANGE     (e.g. linux.git v7.2..HEAD)

DIR are checkouts (or extracted trees) of BlueZ and of the Linux kernel.
"""
import argparse, collections, glob, os, re, subprocess, sys


def read(path):
    with open(path, errors="replace") as f:
        return f.read()


def many(pattern):
    return "".join(read(p) for p in sorted(glob.glob(pattern, recursive=True)))


def inventories(bz, kn):
    bt = read(os.path.join(bz, "monitor/bt.h"))
    emu = read(os.path.join(bz, "emulator/btdev.c"))
    testers = many(os.path.join(bz, "tools/*-tester.c"))
    khci = read(os.path.join(kn, "include/net/bluetooth/hci.h"))
    kmgmt = read(os.path.join(kn, "include/net/bluetooth/mgmt.h"))
    core = many(os.path.join(kn, "net/bluetooth/**/*.c"))

    cmds = {int(v, 16): n for n, v in
            re.findall(r"#define BT_HCI_CMD_(\w+)\s+(0x[0-9a-f]{4})\b", bt)}
    emulated = set(re.findall(r"BT_HCI_CMD_(\w+)", emu))
    kops = {n: int(v, 16) for n, v in
            re.findall(r"#define HCI_OP_(\w+)\s+(0x[0-9a-f]{4})\b", khci)}
    referenced = {n for n in set(re.findall(r"HCI_OP_(\w+)", core)) if n in kops}
    missing = sorted(n for n in referenced
                     if cmds.get(kops[n]) and cmds[kops[n]] not in emulated)
    print("HCI commands defined (BlueZ header):", len(cmds))
    print("HCI commands named in the emulator:", len(set(cmds.values()) & emulated))
    print("HCI opcodes referenced by the kernel core:", len(referenced))
    print("  of those, not named in the emulator:", len(missing))
    print("   ", " ".join(missing))
    groups = collections.Counter(); emu_groups = collections.Counter()
    for op, n in cmds.items():
        groups[op >> 10] += 1
        emu_groups[op >> 10] += n in emulated
    print("  by opcode group (defined/emulated):",
          {g: (groups[g], emu_groups[g]) for g in sorted(groups)})
    print("HCI commands named in any tester:",
          len(set(re.findall(r"BT_HCI_CMD_(\w+)", testers))))
    print("HCI events defined / named in the emulator:",
          len(re.findall(r"^#define BT_HCI_EVT_\w+\s+0x", bt, re.M)),
          len(set(re.findall(r"BT_HCI_EVT_\w+", emu))))

    for kind in ("OP", "EV"):
        defined = set(re.findall(r"#define MGMT_%s_(\w+)" % kind, kmgmt))
        used = set(re.findall(r"MGMT_%s_(\w+)" % kind, testers))
        print("management %s defined / named in a tester: %d / %d"
              % (kind, len(defined), len(defined & used)))
        if kind == "OP":
            print("   in no tester:", " ".join(sorted(defined - used)))
    status = collections.Counter(re.findall(
        r"MGMT_STATUS_(\w+)", read(os.path.join(bz, "tools/mgmt-tester.c"))))
    print("management status codes defined:",
          len(re.findall(r"^#define MGMT_STATUS_", kmgmt, re.M)),
          "expected by mgmt-tester:", dict(status.most_common()))

    print("tester cases (approximate), per program:")
    for p in sorted(glob.glob(os.path.join(bz, "tools/*-tester.c"))):
        s = read(p)
        print("   %-20s cases %4d  emulator hooks %d" % (
            os.path.basename(p),
            len(re.findall(r'\btest_\w+\s*\(\s*"|tester_add\w*\(\s*"', s)),
            len(re.findall(r"hciemu_add_\w*hook", s))))

    sync = read(os.path.join(kn, "net/bluetooth/hci_sync.c"))
    allk = core + many(os.path.join(kn, "include/net/bluetooth/*.h"))
    print("command sequencer: _sync functions",
          len(re.findall(r"^(?:static )?int \w+_sync\(", sync, re.M)),
          "send-and-wait sites",
          len(re.findall(r"__hci_cmd_sync_status(?:_sk)?\(", sync)))
    print("deferred work items:", len(re.findall(r"INIT_(?:DELAYED_)?WORK\(", allk)),
          "allocation sites:",
          len(re.findall(r"\bk[mzv]?alloc\w*\(|bt_skb_alloc\(|alloc_skb\(|kmemdup\(", allk)))
    drivers = many(os.path.join(kn, "drivers/bluetooth/*.[ch]"))
    vhci = read(os.path.join(kn, "drivers/bluetooth/hci_vhci.c"))
    print("quirk flags defined / read by the core / set by the virtual driver:",
          len(set(re.findall(r"HCI_QUIRK_\w+", khci))),
          len(set(re.findall(r"HCI_QUIRK_\w+", core))),
          len(set(re.findall(r"HCI_QUIRK_\w+", vhci))))
    btusb = [p for p in ("btusb_main.c", "btusb.c")
             if os.path.exists(os.path.join(kn, "drivers/bluetooth", p))]
    if btusb:
        s = read(os.path.join(kn, "drivers/bluetooth", btusb[0]))
        ent = re.findall(r"\{\s*USB_\w+\([^)]*\)(?:,\s*\.driver_info\s*=\s*([^}]*))?\}", s)
        print("USB driver table entries / distinct flag combinations:",
              len(ent), len({re.sub(r"\s+", " ", e.strip()) for e in ent}))
    del drivers


CLASSES = [
    ("lifetime: use-after-free, double free, refcount",
     r"use.after.free|\buaf\b|dangling|double.free|refcount|reference count"),
    ("leak", r"\bleak"),
    ("null dereference", r"null.(pointer|ptr|deref)"),
    ("deadlock, lock order, sleeping in atomic",
     r"deadlock|lock(ing)? order|lockdep|circular|sleeping|atomic context"),
    ("race, concurrency", r"\brace\b|\braces\b|racy|concurrent|data.race|KCSAN"),
    ("bounds, overflow, uninitialised, validation",
     r"out.of.bounds|overflow|underflow|\boob\b|uninit|KMSAN|slab-out|length check|validat|sanity check"),
    ("error handling, wrong return or status",
     r"error (path|code|handling)|return value|errno|wrong status|error status|propagat"),
    ("timeout, stuck, hang", r"timeout|stuck|\bhang|stall"),
    ("suspend, resume, power", r"suspend|resume|wakeup|runtime pm|rfkill"),
    ("device id, quirk, firmware", r"quirk|firmware|device id"),
]


def fix_history(gitdir, rng):
    out = subprocess.run(
        ["git", "-C", gitdir, "log", "--no-merges", rng,
         "--format=%x01%s%x02%b", "--", "net/bluetooth", "drivers/bluetooth",
         "include/net/bluetooth"],
        capture_output=True, text=True, errors="replace", check=True).stdout
    commits = [c.split("\x02") for c in out.split("\x01") if c.strip()]
    fixes = [c for c in commits if re.search(r"^Fixes:", c[1], re.M)]
    print("commits:", len(commits), "with Fixes:", len(fixes),
          "for stable:", sum("stable@" in c[1] for c in fixes),
          "naming the fuzzer:",
          sum(bool(re.search("syzbot|syzkaller", c[1], re.I)) for c in fixes))
    count = collections.Counter(); unmatched = []
    for subject, body in fixes:
        hit = [n for n, r in CLASSES if re.search(r, subject + " " + body, re.I)]
        count.update(hit)
        if not hit:
            unmatched.append(subject)
    for n, _ in CLASSES:
        print("%4d  %s" % (count[n], n))
    print("matched no keyword:", len(unmatched))
    for s in unmatched:
        print("   ", s)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bluez"); ap.add_argument("--kernel")
    ap.add_argument("--fix-history", nargs=2, metavar=("GITDIR", "RANGE"))
    a = ap.parse_args()
    if a.bluez and a.kernel:
        inventories(a.bluez, a.kernel)
    if a.fix_history:
        fix_history(*a.fix_history)
    if not ((a.bluez and a.kernel) or a.fix_history):
        ap.print_usage(); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
