#!/usr/bin/env python3
"""For each patch counted as new whose subject is in BlueZ master before its mail: is it the same change?

Compares the patch as patchwork has it (from the unsanitized record kept outside the repository) with the commit:
the number of context lines of both, and the added and removed lines of each as multisets, with their sign and their
file, so that a line removed in one and added in the other is not taken for the same.
Read-only. usage: patch-vs-commit.py <recorded.json>"""
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime

REPO = "/root/exp/qca9377-bt-hang/cache/bluez-upstream"


def git(*a, stdin=None):
    return subprocess.run(["git", "-C", REPO, *a], input=stdin, capture_output=True, text=True, check=True).stdout


def patch_id(diff):
    out = git("patch-id", "--stable", stdin=diff)
    return out.split()[0] if out.strip() else "none"


def changed(diff):
    """Counter of (file, sign, text) for every added or removed line."""
    lines, name = Counter(), None
    for l in diff.replace("\r\n", "\n").splitlines():
        if l.startswith("+++ "):
            name = l[4:].split("\t")[0].removeprefix("b/")
        elif l.startswith("--- ") or l.startswith("diff --git") or l.startswith("index "):
            continue
        elif l[:1] in "+-" and name and l[1:].strip():
            lines[(name, l[0], l[1:].strip())] += 1
    return lines


log = git("log", "--since=2026-09-01", "--format=%h\t%cI\t%s", "origin/master")
found = {}
for line in log.splitlines():
    h, when, s = line.split("\t", 2)
    found.setdefault(s.strip(), (h, when))

same = differ = 0
print("| pull request | patch | commit | context lines | added and removed lines |")
print("|---|---|---|---|---|")
for c in sorted(json.load(open(sys.argv[1]))["cases"], key=lambda c: c["pr"]["number"]):
    mailed = datetime.fromisoformat(c["mailed"])
    for p in c["patches"]:
        if p.get("state_at_mail") != "new" or p["archived"]:
            continue
        subject = re.sub(r"^(\[[^\]]*\]\s*)+", "", p["name"]).strip()
        if subject not in found:
            continue
        h, when = found[subject]
        if datetime.fromisoformat(when) >= mailed:
            continue
        theirs = git("show", "--format=", h)
        ours = p["diff"].replace("\r\n", "\n")
        ctx = lambda d: sum(1 for l in d.splitlines() if l.startswith(" "))
        ids = f"{ctx(ours)} in the patch, {ctx(theirs)} in the commit"
        a, b = changed(ours), changed(theirs)
        if a == b:
            verdict = f"identical ({sum(a.values())} lines)"
            same += 1
        else:
            only_a, only_b = a - b, b - a
            verdict = (f"{sum(only_a.values())} of {sum(a.values())} only in the patch, "
                       f"{sum(only_b.values())} of {sum(b.values())} only in the commit")
            if sum(only_a.values()) + sum(only_b.values()) <= 4:
                verdict += ": " + "; ".join(f"`{s}{t}`" for (_, s, t) in list(only_a) + list(only_b))
            differ += 1
        print(f"| {c['pr']['number']} | {subject[:60]} | `{h}` | {ids} | {verdict} |")
print(f"\n{same} with identical added and removed lines, {differ} differing")
