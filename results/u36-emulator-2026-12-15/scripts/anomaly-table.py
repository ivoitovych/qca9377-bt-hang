#!/usr/bin/env python3
"""Count table and per-anomaly event order.
Usage: python3 -I anomaly-table.py <results.jsonl> [...]  (one table per file)"""
import json
import sys

for path in sys.argv[1:]:
    rows = [json.loads(l) for l in open(path)]
    anom = {r["rep"] for r in rows if r["anomaly"]}
    abf = {r["rep"] for r in rows if r["auth_before_features"]}
    nomg = {r["rep"] for r in rows if not r["mgmt_connected_seen"]}
    print(f"== {path}")
    print(f"runs {len(rows)}; anomalies {len(anom)} {sorted(anom)}; "
          f"auth_before_features {len(abf)} {sorted(abf)}; "
          f"no MGMT Device Connected {len(nomg)} {sorted(nomg)}")
    print(f"same runs: anomaly==auth_before {anom == abf}; "
          f"anomaly==no_mgmt {anom == nomg}; auth_before==no_mgmt {abf == nomg}")
    ok = sum(1 for r in rows if r["reconnected"])
    print(f"reconnected (Connected true at end) {ok} of {len(rows)}")
    hdr = ("rep", "connect complete", "features evt", "first auth", "name req",
           "mgmt connected", "final Connected", "profile states")
    flagged = [r for r in rows if r["anomaly"] or r["auth_before_features"]
               or not r["mgmt_connected_seen"]]
    if flagged:
        print("| " + " | ".join(hdr) + " |")
        print("|" + "---|" * len(hdr))
    for r in flagged:
        print("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["rep"], r["hci_connect_complete_ms"], r["hci_remote_features_event_ms"],
            r["hci_first_auth_complete_ms"], r["hci_remote_name_request_ms"],
            r["mgmt_device_connected_ms"], r["final_connected"], r["profile_states_end"]))
