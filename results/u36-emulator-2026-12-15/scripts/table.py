#!/usr/bin/env python3
"""Print the step-4/5 table from one or more results.jsonl files.
Usage: python3 -I table.py <results.jsonl> [...]
Times are ms after the Disconnect() call on host0."""
import json
import sys

hdr = ("run", "link-down ms", "reason", "new incoming ms", "profile up ms",
       "Connected=true ms", "final Connected")
print("| " + " | ".join(hdr) + " |")
print("|" + "---|" * len(hdr))
n = hit = 0
for path in sys.argv[1:]:
    for line in open(path):
        d = json.loads(line)
        n += 1
        hit += 1 if d["reconnected"] else 0
        print("| {}-{} | {} | {} | {} | {} | {} | {} |".format(
            d["test"], d["rep"], d["link_down_ms"], d["link_down_reason"],
            d["incoming_connect_ms"], d["profile_connected_again_ms"],
            d["connected_true_again_ms"], d["final_connected"]))
print(f"\nreconnected {hit} of {n}")
