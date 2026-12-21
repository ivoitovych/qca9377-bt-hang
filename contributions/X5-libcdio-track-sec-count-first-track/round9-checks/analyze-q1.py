#!/usr/bin/env python3
"""analyze-q1.py DIR: careless-op cells (normal LBAs): called with an index outside 0..N (a) against an ASan report (b)."""
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
for v in ("old", "new", "final"):
    cells = {}
    for line in (d / f"{v}.txt").read_text().splitlines():
        x = line.split()
        if len(x) != 12:
            continue
        F, N, u = int(x[0]), int(x[1]), int(x[2])
        cells[(F, N, u)] = dict(ret=int(x[6]), san=x[7], nbad=int(x[8]), npois=int(x[9]), mn=int(x[10]), mx=int(x[11]))
    a = {k for k, c in cells.items() if c["nbad"] > 0}
    b = {k for k, c in cells.items() if c["san"] == "asan"}
    a_not_b = sorted(a - b)
    b_not_a = sorted(b - a)
    print(f"##### {v}: {len(cells)} cells; (a) op called with an index outside 0..N: {len(a)}; (b) ASan report: {len(b)}; "
          f"in both {len(a & b)}; (a) not (b): {len(a_not_b)}; (b) not (a): {len(b_not_a)}")
    # why are cells in (a) not in (b)? the op saw an unpoisoned address, or ASan did flag only some of the calls
    cat = Counter()
    ex = {}
    for k in a_not_b:
        c = cells[k]
        if c["npois"] == 0:
            key = "every out-of-range read was at an address ASan had not poisoned (inside another valid allocation / gap)"
        else:
            key = "some poisoned address but no report"
        cat[key] += 1
        ex.setdefault(key, []).append((k, c["mn"], c["mx"], c["ret"]))
    for key, n in cat.items():
        print(f"   (a)-(b) category: {key}: {n}")
        print("      examples ((F,N,u), min idx, max idx, return):", ex[key][:3])
    # the same split by how far the index is outside
    far = Counter()
    for k in a_not_b:
        c = cells[k]
        off = min(abs(c["mn"]) if c["mn"] < 0 else 10**9, 10**9)
        far["negative index" if c["mn"] < 0 else "index above N"] += 1
    print("   (a)-(b) by direction:", dict(far))
    nb = Counter()
    for k in a & b:
        c = cells[k]
        nb["negative" if c["mn"] < 0 else "above N"] += 1
    print("   (a)&(b) by direction (min idx of the calls that were printed before ASan stopped):", dict(nb))
    if a_not_b:
        print("   (a)-(b): lowest index %d, highest index %d (bytes before the array: %d to %d)" % (
            min(cells[k]["mn"] for k in a_not_b), max(cells[k]["mx"] for k in a_not_b),
            4 * -max(cells[k]["mx"] for k in a_not_b), 4 * -min(cells[k]["mn"] for k in a_not_b)))
    if a & b:
        print("   (a)&(b): lowest index %d, highest index %d" % (min(cells[k]["mn"] for k in a & b), max(cells[k]["mx"] for k in a & b)))
    ex_both = sorted(a & b)[:3]
    print("   examples in both:", [(k, cells[k]["mn"], cells[k]["mx"]) for k in ex_both])
    # how many calls in total were out of range among (a)-(b)
    print("   (b)-(a):", b_not_a[:3])
    # cells where the op was called out of range, by what happens to u: below first / above last
    below = sum(1 for k in a if k[2] < k[0])
    print("   (a) cells with u below first:", below, "; with u at or above first:", len(a) - below)
