#!/usr/bin/env python3
"""analyze-kinds.py DIR: classify the cells where OLD, NEW and NEW+G differ (normal sector numbers), with examples."""
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])


def load(v, s, l):
    c = {}
    for line in (d / f"{v}-{s}-{l}.txt").read_text().splitlines():
        p = line.split()
        c[(int(p[0]), int(p[1]), int(p[2]))] = (int(p[3]), int(p[4]), int(p[5]), int(p[6]), p[7])
    return c


def outside(F, N, u):
    return not (1 <= u <= 99 and F <= u <= F + N - 1)


for s in ("careful", "careless"):
    o, n, g = (load(v, s, "normal") for v in ("old", "new", "newg"))
    print(f"##### {s} / normal sector numbers")
    k2 = [k for k in sorted(o) if n[k][3] and outside(*k) and not (o[k][3] and outside(*k))]
    cls = Counter("u=0" if k[2] == 0 else "u>=100" if k[2] >= 100 else "other" for k in k2)
    print(" NEW nonzero outside, OLD not:", len(k2), dict(cls))
    for kind in ("u=0", "u>=100"):
        ex = [k for k in k2 if ("u=0" if k[2] == 0 else "u>=100" if k[2] >= 100 else "other") == kind][:3]
        print("   ", kind, [(k, "old", o[k][3], "new", n[k][3], "newg", g[k][3], "reported first/num/last", n[k][:3]) for k in ex])
    k1 = [k for k in sorted(o) if o[k][3] and outside(*k) and not (n[k][3] and outside(*k))]
    cls1 = Counter("count>99" if k[1] > 99 else "below first" if k[2] < k[0] else "other" for k in k1)
    print(" OLD nonzero outside, NEW not:", len(k1), dict(cls1))
    for kind in ("count>99", "below first", "other"):
        ex = [k for k in k1 if ("count>99" if k[1] > 99 else "below first" if k[2] < k[0] else "other") == kind][:3]
        print("   ", kind, [(k, "old", o[k][3], "new", n[k][3], "newg", g[k][3]) for k in ex])
    k3 = [k for k in sorted(o) if o[k][4] == "asan" and n[k][4] == "-"]
    k4 = [k for k in sorted(o) if n[k][4] == "asan" and o[k][4] == "-"]
    print(" ASan only in OLD:", len(k3), [k for k in k3[:3]], " ASan only in NEW:", len(k4), k4[:3])
    print(" NEW+G differs from NEW in", sum(1 for k in o if n[k][3] != g[k][3]), "cells; all of them n!=0 & outside-range:",
          all((n[k][3] != 0 and outside(*k)) for k in o if n[k][3] != g[k][3]))
    inrange_lost = [k for k in sorted(o) if g[k][3] == 0 and n[k][3] != 0 and not outside(*k)]
    print(" valid-looking cells (1..99 and F..F+N-1) where NEW answers and NEW+G does not:", len(inrange_lost), inrange_lost[:3])
    print(" OLD answers (nonzero) inside the driver's range where NEW does not:",
          len([k for k in o if o[k][3] and not outside(*k) and n[k][3] == 0]))
    print(" NEW answers inside the driver's range where OLD does not:",
          len([k for k in o if n[k][3] and not outside(*k) and o[k][3] == 0]),
          [k for k in sorted(o) if n[k][3] and not outside(*k) and o[k][3] == 0][:3])
    print(" ubsan cells old/new/newg:", sum(1 for x in o.values() if x[4] == "ubsan"), sum(1 for x in n.values() if x[4] == "ubsan"), sum(1 for x in g.values() if x[4] == "ubsan"))
