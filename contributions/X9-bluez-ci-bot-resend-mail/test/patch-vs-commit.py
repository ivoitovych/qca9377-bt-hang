#!/usr/bin/env python3
"""For each patch counted as new whose subject is in BlueZ master before its mail: is it the same change?

Compares `git patch-id --stable` of the patch as patchwork has it (from the unsanitized record kept outside the
repository) with that of the commit, and when they differ counts the changed lines each has that the other lacks.
Read-only. usage: patch-vs-commit.py <recorded.json>"""
import json
import re
import subprocess
import sys
from datetime import datetime

REPO = "/root/exp/qca9377-bt-hang/cache/bluez-upstream"


def git(*a, stdin=None):
    return subprocess.run(["git", "-C", REPO, *a], input=stdin, capture_output=True, text=True, check=True).stdout


def patch_id(diff):
    out = git("patch-id", "--stable", stdin=diff)
    return out.split()[0] if out.strip() else "none"


def changed(diff):
    return sorted(l[1:].strip() for l in diff.splitlines()
                  if l[:1] in "+-" and not l.startswith(("+++", "---")) and l[1:].strip())


log = git("log", "--since=2026-09-01", "--format=%h\t%cI\t%s", "origin/master")
found = {}
for line in log.splitlines():
    h, when, s = line.split("\t", 2)
    found.setdefault(s.strip(), (h, when))

same = differ = 0
print("| pull request | patch | commit | committed (UTC offset as recorded) | same change? |")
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
        if patch_id(p["diff"]) == patch_id(theirs):
            verdict = "identical (same patch-id)"
            same += 1
        else:
            a, b = changed(p["diff"]), changed(theirs)
            only_a = len([x for x in a if x not in b])
            only_b = len([x for x in b if x not in a])
            verdict = f"differs: {only_a} of {len(a)} changed lines only in the patch, {only_b} of {len(b)} only in the commit"
            differ += 1
        print(f"| {c['pr']['number']} | {subject[:60]} | `{h}` | {when} | {verdict} |")
print(f"\n{same} identical, {differ} differing")
