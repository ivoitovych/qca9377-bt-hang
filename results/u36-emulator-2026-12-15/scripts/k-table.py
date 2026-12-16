#!/usr/bin/env python3
"""Step 6 per-run summary of the socket / outgoing tests.
Usage: python3 -I k-table.py <results.jsonl> [...]  Times ms after Disconnect() on host0."""
import json
import sys

for path in sys.argv[1:]:
    print("==", path)
    for line in open(path):
        d = json.loads(line)
        socks = {k: (v["start_ms"], v["end_ms"], v["took_ms"], v["result"], v["errno"])
                 for k, v in d["sockets"].items()}
        psm1 = [r for r in d["l2cap_req"] if "PSM: 1 " in r[1]]
        print(f"[{d['scenario']}-{d['rep']}] sockets(start,end,took,result,errno) {socks}")
        print(f"      create_conn {[round(x[0]) for x in d['create_conn']]} "
              f"connect_complete {[(round(x[0]), x[1]) for x in d['connect_complete']]} "
              f"l2cap_req PSM1 {[round(x[0]) for x in psm1]} first_l2cap_req {d['l2cap_req'][:1]}")
        print(f"      disc_complete {[(round(x[0]), x[1]) for x in d['disc_complete']]} "
              f"mgmt_connected_flags {d['mgmt_conn_flags'][:1]} "
              f"hold armed {d['hold_armed_ms']} released {[(round(t), w) for t, w in d['hold_released']]} "
              f"grace start {d['policy']['grace_start']} exp {d['policy']['grace_expired']}")
        print(f"      Connected changes {[(round(t), v) for t, v in d['connected_changes']]} "
              f"final C={d['final_connected']} B={d['final_blocked']} "
              f"calls {{{', '.join(k + ':' + str(v.get('ok') or v.get('error')) for k, v in d['connect_calls'].items() if v)}}}")
