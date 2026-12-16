#!/usr/bin/env python3
"""Prototype B, plain page-back runs (test j): count and list unusual runs.
Usage: python3 -I j-summary.py <results.jsonl>"""
import json
import sys

rows = [json.loads(l) for l in open(sys.argv[1])]
print("runs", len(rows))
print("final Connected true:", sum(1 for d in rows if d["final_connected"] is True))
print("no MGMT Device Connected (anomaly sign):", [d["rep"] for d in rows if not d["mgmt_connected_seen"]])
print("auth before features:", [d["rep"] for d in rows if d["auth_before_features"]])
print("anomalous (final Connected false, profile connected):", [
    d["rep"] for d in rows
    if d["final_connected"] is False and any(b == "connected" for t, p, a, b in d["profile_states"])])
print("hold released with timeout:", sum(1 for d in rows if any(w == "timeout" for t, w in d["hold_released"])))
print("accepted links ended by B:", sum(d["ended_links"] for d in rows), "of", sum(d["accepted_links"] for d in rows))
for d in rows:
    if not d["mgmt_connected_seen"] or d["auth_before_features"] or d["final_connected"] is not True:
        print(d["rep"], "order", d["hci_order"], "final", d["final_connected"], "ended", d["ended_links"],
              "accepted", d["accepted_links"], "states", [(round(t), p, b) for t, p, a, b in d["profile_states"]],
              "connected", d["connected_changes"], "policy", {k: v for k, v in d["policy"].items() if v})
