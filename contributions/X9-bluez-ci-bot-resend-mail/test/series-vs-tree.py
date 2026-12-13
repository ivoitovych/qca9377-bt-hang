#!/usr/bin/env python3
"""For the patches that count as new in the replay's data: is a commit with the same subject in the trees?

Read-only on the local clones (BlueZ master and bluetooth-next as last fetched). A subject found is a sign that the
change, or a version of it, is in the tree; a subject not found does not show that it is absent (a maintainer may
reword it). usage: series-vs-tree.py <cases.json>"""
import json
import re
import subprocess
import sys
from datetime import datetime

P = "/root/exp/qca9377-bt-hang/cache"
TREES = {"BlueZ master": (f"{P}/bluez-upstream", "origin/master"),
         "bluetooth-next": (f"{P}/linux", "bluetooth-next/master")}


def subjects(repo, ref):
    out = subprocess.run(["git", "-C", repo, "log", "--since=2026-09-01", "--format=%h\t%cI\t%s", ref],
                         capture_output=True, text=True, check=True).stdout
    found = {}
    for line in out.splitlines():
        h, when, s = line.split("\t", 2)
        found.setdefault(s.strip(), (h, when))
    tip = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%h %cI", ref], capture_output=True, text=True,
                         check=True).stdout.strip()
    return found, tip


trees = {name: subjects(*where) for name, where in TREES.items()}
for name, (_, tip) in trees.items():
    print(f"{name}: tip {tip}")
cases = json.load(open(sys.argv[1]))["cases"]
total = hit_before = hit_after = 0
print("\n| pull request | mail (UTC) | patches counted as new | same subject in a tree before the mail | after the mail |")
print("|---|---|---|---|---|")
for c in sorted(cases, key=lambda c: c["pr"]["number"]):
    mailed = datetime.fromisoformat(c["mailed"])
    new = [p for p in c["patches"] if p["state_at_mail"] == "new" and not p["archived"]]
    if not new:
        continue
    before, after = [], []
    for p in new:
        subject = re.sub(r"^(\[[^\]]*\]\s*)+", "", p["name"]).strip()
        for tree, (found, _) in trees.items():
            if subject in found:
                h, when = found[subject]
                (before if datetime.fromisoformat(when) < mailed else after).append(f"`{h}` ({tree})")
                break
    total += len(new)
    hit_before += len(before)
    hit_after += len(after)
    print(f"| {c['pr']['number']} | {mailed:%m-%d %H:%M} | {len(new)} | {', '.join(before) or '—'} | {', '.join(after) or '—'} |")
print(f"\n{total} patches counted as new; {hit_before} have a commit of the same subject dated before their mail, "
      f"{hit_after} one dated after it, {total - hit_before - hit_after} none.")
