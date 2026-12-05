#!/usr/bin/env python3
"""Bluetooth fixes in a mainline range, and whether each reached the stable branches.

Usage: sample.py <out.tsv> [mainline range, default v7.1..v7.3]

For every non-merge mainline commit in the range touching net/bluetooth, drivers/bluetooth or include/net/bluetooth:
the subject, author, committer, its Fixes: targets, whether it carries a stable tag (Cc: stable@vger.kernel.org or
stable@kernel.org, or the noautosel variant), and for each stable branch below:
  affected  - "yes" if a Fixes: target is an ancestor of the branch's base release (the bug is in that branch),
              "no" if every target is newer, "?" without Fixes:;
  picked    - the stable commit that names this commit as its upstream ("commit <sha> upstream." or
              "[ Upstream commit <sha> ]"), with who signed it off for stable (GKH = Greg Kroah-Hartman,
              SL = Sasha Levin), or "-".
Read-only. Prints a summary to stdout.
"""
import collections
import re
import subprocess
import sys

GIT = ["git", "-C", "/root/exp/qca9377-bt-hang/cache/linux"]
PATHS = ["net/bluetooth", "drivers/bluetooth", "include/net/bluetooth"]
BRANCHES = [("6.18", "v6.18", "v6.18.66"), ("6.12", "v6.12", "v6.12.120"),
            ("6.6", "v6.6", "v6.6.163"), ("6.1", "v6.1", "v6.1.193")]
out = sys.argv[1]
rng = sys.argv[2] if len(sys.argv) > 2 else "v7.1..v7.3"

STABLE_TAG = re.compile(r"^\s*cc:\s*<?stable(\+noautosel)?@(vger\.)?kernel\.org", re.I | re.M)
FIXES = re.compile(r"^\s*Fixes:\s*([0-9a-f]{8,40})", re.I | re.M)
UPSTREAM = re.compile(r"(?:^commit ([0-9a-f]{40}) upstream\.|\[\s*Upstream commit ([0-9a-f]{40})\s*\])", re.I | re.M)


def git(*args, check=True):
    return subprocess.run(GIT + list(args), capture_output=True, text=True, check=check)


def log(rev):
    raw = git("log", "--no-merges", "-z", "--format=%H%x1f%an%x1f%cn%x1f%cI%x1f%s%x1f%B", rev, "--", *PATHS).stdout
    for rec in raw.split("\0"):
        if rec.strip():
            yield rec.lstrip("\n").split("\x1f", 5)


def resolve(prefix):
    r = git("rev-parse", "--verify", "--quiet", prefix + "^{commit}", check=False)
    return r.stdout.strip() or None


def ancestor(a, b):
    return git("merge-base", "--is-ancestor", a, b, check=False).returncode == 0


picked = {}   # upstream sha -> {branch: "stablesha signer"}
for name, base, tag in BRANCHES:
    for h, an, cn, date, subj, body in log(f"{base}..{tag}"):
        for m in UPSTREAM.finditer(body):
            up = m.group(1) or m.group(2)
            signers = []
            if "Greg Kroah-Hartman" in body:
                signers.append("GKH")
            if "Sasha Levin" in body:
                signers.append("SL")
            picked.setdefault(up, {})[name] = h[:12] + " " + "+".join(signers or ["?"])

rows = []
for h, an, cn, date, subj, body in log(rng):
    tagged = "noautosel" if "stable+noautosel" in body.lower() else ("yes" if STABLE_TAG.search(body) else "no")
    targets = [resolve(p) for p in FIXES.findall(body)]
    known = [t for t in targets if t]
    row = {"sha": h[:12], "date": date[:10], "author": an, "committer": cn, "stable_tag": tagged,
           "fixes": ",".join(t[:12] for t in known) or ("unresolved" if targets else "-"), "subject": subj}
    for name, base, tag in BRANCHES:
        if not targets:
            aff = "?"
        elif not known:
            aff = "?"
        else:
            aff = "yes" if any(ancestor(t, base) for t in known) else "no"
        row["aff_" + name] = aff
        row["pick_" + name] = picked.get(h, {}).get(name, "-")
    rows.append(row)

cols = ["sha", "date", "stable_tag", "fixes", "author", "committer", "subject"]
for name, _, _ in BRANCHES:
    cols += ["aff_" + name, "pick_" + name]
with open(out, "w", encoding="utf-8") as f:
    f.write("\t".join(cols) + "\n")
    for r in rows:
        f.write("\t".join(r[c] for c in cols) + "\n")

print(f"{len(rows)} Bluetooth commits in {rng}; written to {out}")
groups = collections.Counter()
for r in rows:
    kind = ("tag+Fixes" if r["stable_tag"] == "yes" and r["fixes"] != "-" else
            "tag only" if r["stable_tag"] == "yes" else
            "noautosel" if r["stable_tag"] == "noautosel" else
            "Fixes only" if r["fixes"] != "-" else "neither")
    r["kind"] = kind
    groups[kind] += 1
print("commits by kind:", dict(groups))
print("\nper branch, among commits whose Fixes: target is in the branch (affected=yes):")
print("kind        branch  affected  picked  by GKH only  by SL")
for kind in ("tag+Fixes", "Fixes only", "noautosel"):
    for name, _, _ in BRANCHES:
        aff = [r for r in rows if r["kind"] == kind and r["aff_" + name] == "yes"]
        pk = [r for r in aff if r["pick_" + name] != "-"]
        gkh = [r for r in pk if r["pick_" + name].endswith(" GKH")]
        sl = [r for r in pk if "SL" in r["pick_" + name]]
        print(f"{kind:11} {name:6} {len(aff):8} {len(pk):7} {len(gkh):12} {len(sl):6}")
print("\ntagged commits without Fixes: picked per branch:",
      {name: sum(1 for r in rows if r["kind"] == "tag only" and r["pick_" + name] != "-") for name, _, _ in BRANCHES},
      "of", groups["tag only"])
