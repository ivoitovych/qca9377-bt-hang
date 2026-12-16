#!/usr/bin/env python3
"""Prototype B per-run summary. Usage: python3 -I b-table.py <results.jsonl> [...]
Times ms after Disconnect() on host0."""
import json
import sys

for path in sys.argv[1:]:
    rows = [json.loads(l) for l in open(path)]
    print("==", path, len(rows), "runs")
    for d in rows:
        pol = d["policy"]
        st = [(round(t), p, b) for t, p, a, b in d["profile_states"] if b == "connected"]
        print(f"[{d['scenario']}-{d['rep']}] down {d['link_down_ms']} r{d['link_down_reason']} "
              f"req {len(d['conn_request_ms'])} acc {d['accepted_links']} rej {len(d['reject_ms'])} "
              f"ended {d['ended_links']} | Dev.Connected true x{d['connected_true_count']} "
              f"{d['connected_total_ms']} ms; Bearer true x{d['bearer_true_count']} | "
              f"grace start {pol['grace_start']} exp {pol['grace_expired']} bonded_acl {pol['bonded_acl']} "
              f"auth_held {len(pol['auth_while_held'])} | profiles->connected {st} | "
              f"rel {[(round(t), w) for t, w in d['hold_released']]} | "
              f"final C={d['final_connected']} B={d['final_blocked']} | "
              f"mgmt_conn_seen {d['mgmt_connected_seen']} auth_before_feat {d['auth_before_features']}")
