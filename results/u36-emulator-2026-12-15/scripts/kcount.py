#!/usr/bin/env python3
"""Step 9 counts per results.jsonl.
Usage: python3 -I kcount.py <results.jsonl> [...]"""
import json
import sys

for path in sys.argv[1:]:
    try:
        rows = [json.loads(l) for l in open(path)]
    except FileNotFoundError:
        print(path, "missing")
        continue
    n = len(rows)
    no_mgmt = [r["rep"] for r in rows if not r["mgmt_connected_seen"]]
    abf = [r["rep"] for r in rows if r["auth_before_features"]]
    anomaly = [r["rep"] for r in rows if r["anomaly"]]
    # MGMT Device Connected sent twice for one link: more than one event with the same cookie
    twice = []
    for r in rows:
        ev = r.get("mgmt_connected_events") or []
        cookies = {}
        for t, ck in ev:
            cookies[ck] = cookies.get(ck, 0) + 1
        if any(v > 1 for v in cookies.values()):
            twice.append((r["rep"], ev))
    final_false_prof = [r["rep"] for r in rows
                        if r["final_connected"] is False and any(
                            v == "connected" for v in r["profile_states_end"].values())]
    print(f"{path}: runs {n}; no MGMT Device Connected {len(no_mgmt)} {no_mgmt}; "
          f"auth_before_features {len(abf)} {abf}; anomaly flag (final Connected false with profile connected) "
          f"{len(anomaly)} {anomaly}; final false with profile connected {len(final_false_prof)} {final_false_prof}; "
          f"MGMT Device Connected twice with one cookie {len(twice)} {twice}")
