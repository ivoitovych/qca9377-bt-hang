#!/usr/bin/env python3
"""Verdicts of test_disconnect_return.py in runs/k9-p3-<kernel>-<n>/pytest.log.
Usage: python3 -I dr3-count.py"""
import glob
import re
from collections import Counter

base = "/root/exp/work-area/u36-emu-20261215/runs"
pat = re.compile(r"test_disconnect_return\.py::(\w+)\[[^\]]*\]: call (PASSED|FAILED)")
for k in ("before", "after"):
    c = Counter()
    n = 0
    failing = {}
    for d in sorted(glob.glob(f"{base}/k9-p3-{k}-*")):
        n += 1
        try:
            text = open(d + "/pytest.log", errors="replace").read()
        except FileNotFoundError:
            continue
        for name, v in pat.findall(text):
            c[(name, v)] += 1
            if v == "FAILED":
                failing.setdefault(name, []).append(d.rsplit("-", 1)[1])
    print(f"kernel {k}: invocations {n}")
    for name in ("test_disconnect_peer_returns", "test_disconnect_peer_connects_later",
                 "test_disconnect_then_connect"):
        print(f"   {name}: pass {c[(name, 'PASSED')]} fail {c[(name, 'FAILED')]} failing invocations {failing.get(name, [])}")
