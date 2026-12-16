#!/usr/bin/env python3
"""Per-run summary of prototype A scenario results.
Usage: python3 -I hold-table.py <results.jsonl> [...]
All times ms after the Disconnect() call on host0."""
import json
import sys

for path in sys.argv[1:]:
    print("==", path)
    for line in open(path):
        d = json.loads(line)
        rel = [(round(t), why) for t, why in d["hold_released"]]
        pages = [p for p in d["headset"] if p[1].startswith("page")]
        print(f"[{d['scenario']}-{d['rep']}] down {d['link_down_ms']} reason {d['link_down_reason']}; "
              f"requests {[round(x) for x in d['conn_request_ms']]}; "
              f"accept {[round(x) for x in d['accept_ms']]}; reject {[round(x) for x in d['reject_ms']]}; "
              f"hold armed {d['hold_armed_ms']}; released {rel}; "
              f"block cmd {d['mgmt_block_ms']}; unblock cmd {[round(x) for x in d['mgmt_unblock_ms']]}")
        print(f"      connected changes {[(round(t), v) for t, v in d['connected_changes']]}; "
              f"blocked changes {[(round(t), v) for t, v in d['blocked_changes']]}; "
              f"final Connected {d['final_connected']} Blocked {d['final_blocked']}; "
              f"actions {d['actions']}; host0 Connect {d['host0_connect_call']}; "
              f"errlines {d['error_line_count']}")
        print(f"      pages {[(round(p[0]), p[1], p[2] if p[1] != 'page_error' else p[2][1:2]) for p in pages]}")
