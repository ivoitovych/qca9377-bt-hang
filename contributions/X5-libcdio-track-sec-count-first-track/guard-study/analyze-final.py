#!/usr/bin/env python3
"""analyze-final.py P7DIR: the sanitizer build of exactly the final patch against variant H (grid files) and NEW (images)."""
import sys
from pathlib import Path

p = Path(sys.argv[1])


def outside(F, N, u):
    return not (1 <= u <= 99 and F <= u <= F + N - 1)


for s in ("careful", "careless"):
    for l in ("normal", "extreme"):
        a = (p / "fake" / f"final-{s}-{l}.txt").read_text()
        b = (p / "fake" / f"newh-{s}-{l}.txt").read_text()
        rows = [x.split() for x in a.splitlines()]
        bad = sum(1 for x in rows if int(x[6]) and outside(int(x[0]), int(x[1]), int(x[2])))
        print(f"{s}/{l}: {len(rows)} cells, identical to H run: {a == b}, nonzero outside {bad}, "
              f"asan {sum(1 for x in rows if x[7] == 'asan')}, ubsan {sum(1 for x in rows if x[7] == 'ubsan')}, died {sum(1 for x in rows if x[7] == 'died')}")
n = same_new = same_h = 0
for f in sorted((p / "probe").glob("*.final.txt")):
    base = f.name[:-len(".final.txt")]
    n += 1
    new = p / "probe" / f"{base}.new.txt"
    h = p / "probe" / f"{base}.newh.txt"
    same_new += new.exists() and f.read_text() == new.read_text()
    same_h += h.exists() and f.read_text() == h.read_text()
print(f"images: {n} probed, identical to NEW: {same_new}, identical to H: {same_h}")
print("example files with a sanitizer report:", [f.name for f in (p / "probe").glob("*.final.examples.txt") if f.read_text().strip()])
