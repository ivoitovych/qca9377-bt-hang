#!/usr/bin/env python3
"""Link-only table. Usage: python3 -I table-lo.py <results.jsonl>
Times are ms after the Disconnect() call on host0."""
import json
import sys

hdr = ("run", "link back", "grace started", "grace expired",
       "host0 own connect (profiles, first ms)", "incoming connects", "final Connected", "final profile states")
print("| " + " | ".join(hdr) + " |")
print("|" + "---|" * len(hdr))
for line in open(sys.argv[1]):
    d = json.loads(line)
    gs = d["grace_started_ms"]
    own = d["host0_connecting_profiles"]
    print("| {}-{} | {} | {} | {} | {} | {} | {} | {} |".format(
        d["test"], d["rep"], d["connected_true_again_ms"],
        "yes, %s" % gs if gs is not None else "no",
        d["grace_expired_ms"],
        ("yes: %s @ %s" % (",".join(own), d["host0_connecting_ms"])) if own else "no",
        d["incoming_connects_after_down"], d["final_connected"],
        d["profile_states_end"]))
