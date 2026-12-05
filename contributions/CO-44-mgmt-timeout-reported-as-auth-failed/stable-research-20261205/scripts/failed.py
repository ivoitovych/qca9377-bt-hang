#!/usr/bin/env python3
"""Bluetooth FAILED-to-apply mails on the stable list, and what followed each.

Usage: failed.py <out.tsv>

From the local lore archive of stable/2 (cache/lore-stable-2.git): every mail whose subject is
'FAILED: patch "[PATCH] Bluetooth: ..." failed to apply to X-stable tree'. For each (patch, branch):
  replies     - mails whose subject is "Re: " + that FAILED subject (count, and their authors);
  backports   - later mails whose subject contains the patch title and names the branch
                ("[PATCH X" / "X.y" / "X-stable"), excluding the FAILED mail and its replies, and excluding the
                stable team's own review series ("[PATCH X NNN/MMM]");
  queued      - the stable team's own review-series mail for that title and branch, if any ("[PATCH X NNN/MMM]");
  mainline    - the mainline commit with that subject (bluetooth-next or v7.4-rc5 in cache/linux), and whether it
                carries Cc: stable and Fixes:.
Read-only.
"""
import collections
import re
import subprocess
import sys

LORE = ["git", "-C", "/root/exp/qca9377-bt-hang/cache/lore-stable-2.git"]
LIN = ["git", "-C", "/root/exp/qca9377-bt-hang/cache/linux"]
out = sys.argv[1]

FAILED = re.compile(r'^FAILED: patch "\[PATCH\] (Bluetooth: .*?)" failed to apply to ([0-9.]+)-stable tree', re.I)
SERIES = re.compile(r"^\[PATCH ([0-9.]+) \d+/\d+\] (.*)$")

raw = subprocess.run(LORE + ["log", "master", "--format=%h%x1f%cI%x1f%an%x1f%s"], capture_output=True, text=True,
                     check=True).stdout
mails = [line.split("\x1f", 3) for line in raw.splitlines() if line.count("\x1f") == 3]

failed = []
for h, date, author, subj in mails:
    m = FAILED.match(subj)
    if m:
        failed.append((m.group(1), m.group(2), h, date, subj))


def titles_match(title, subj):
    # FAILED subjects cut long titles; compare on the first 60 characters.
    return title[:60].lower() in subj.lower()


def mainline(title):
    # Non-merge commits whose SUBJECT starts with the (possibly cut) title; mainline first, then any ref
    # (bluetooth-next). A merge commit's message lists titles too, so merges are excluded.
    for rev in (["v7.4-rc5"], ["--all"]):
        args = LIN + ["log", "--no-merges", "-z", "--format=%H%x1f%s%x1f%B", "--fixed-strings",
                      "--grep=" + title[:60]] + rev
        r = subprocess.run(args, capture_output=True, text=True)
        for rec in r.stdout.split("\0"):
            if rec.count("\x1f") < 2:
                continue
            sha, subj, body = rec.lstrip("\n").split("\x1f", 2)
            if not subj.lower().startswith(title[:60].lower()):
                continue
            tag = "yes" if re.search(r"^\s*cc:\s*<?stable@(vger\.)?kernel\.org", body, re.I | re.M) else "no"
            fixes = "yes" if re.search(r"^\s*Fixes:", body, re.I | re.M) else "no"
            return sha[:12] + ("" if rev == ["v7.4-rc5"] else " (not in v7.4-rc5)"), tag, fixes
    return "-", "?", "?"


rows = []
for title, branch, h, date, subj in failed:
    replies = [(a, d) for hh, d, a, s in mails if s.lower() == ("re: " + subj).lower()]
    backports, queued = [], []
    for hh, d, a, s in mails:
        if hh == h or s.lower().startswith("re: failed") or not titles_match(title, s):
            continue
        sm = SERIES.match(s)
        if sm:
            if sm.group(1) == branch:
                queued.append(f"{hh} {d[:10]}")
            continue
        if re.search(r"\b" + re.escape(branch) + r"(\.y|-stable|\b)", s) and d >= date:
            backports.append(f"{hh} {d[:10]} {a}")
    sha, tag, fixes = mainline(title)
    rows.append([title, branch, date[:10], h, str(len(replies)), "; ".join(f"{a} {d[:10]}" for a, d in replies) or "-",
                 "; ".join(backports) or "-", "; ".join(queued) or "-", sha, tag, fixes])

cols = ["title", "branch", "failed_date", "failed_mail", "replies", "reply_authors", "backports_after", "queued_by_stable",
        "mainline", "cc_stable", "fixes"]
with open(out, "w", encoding="utf-8") as f:
    f.write("\t".join(cols) + "\n")
    for r in rows:
        f.write("\t".join(r) + "\n")

per_patch = collections.OrderedDict()
for r in rows:
    per_patch.setdefault(r[0], []).append(r)
print(f"{len(rows)} FAILED mails for {len(per_patch)} Bluetooth patches; written to {out}")
for title, rs in per_patch.items():
    r0 = rs[0]
    print(f"\n{title}\n  mainline {r0[8]}  Cc: stable={r0[9]}  Fixes={r0[10]}")
    for r in sorted(rs, key=lambda x: x[1]):
        print(f"  {r[1]:5} failed {r[2]}  replies {r[4]}  backport-after: {r[6]}  queued: {r[7]}")
