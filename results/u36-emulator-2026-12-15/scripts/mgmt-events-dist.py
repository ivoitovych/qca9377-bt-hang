#!/usr/bin/env python3
"""Distribution of the number of MGMT Device Connected events after the new link's Connect Complete.
Usage: python3 -I mgmt-events-dist.py <results.jsonl> [...]"""
import json
import sys
from collections import Counter

for path in sys.argv[1:]:
    c = Counter()
    for line in open(path):
        r = json.loads(line)
        c[len(r.get("mgmt_connected_events") or [])] += 1
    print(path, dict(sorted(c.items())))
