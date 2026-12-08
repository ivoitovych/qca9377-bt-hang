#!/usr/bin/env python3
"""draw.py — the outside sample for the defect-discovery suite: upstream Linux Bluetooth defects fixed by
others, drawn at random so that the classification is tested on defects this project did not choose.

Asked for by the defect-discovery owner after the reviews of architecture version 3.3 (2026-12-07): the sample
must be drawn by someone other than the sub-project owner. Drawn by the main-branch maintainer.

    draw.py <linux git dir> <tip commit> [N=40] [SEED=20261208] [BASE=v7.2]

Population, fixed before the draw:
- mainline commits in BASE..<tip> (first parent and merged branches alike), not merges. BASE is v7.2, the window
  the sub-project's own fix-history count used (229 such commits from v7.2 to 2026-11-21). v7.0..v7.2 alone holds
  907, an unexplained burst; it is left out until it is understood;
- touching net/bluetooth/ or drivers/bluetooth/;
- carrying at least one "Fixes:" trailer;
- not authored by this project (the operator's address).
The population is sorted by commit id, so the draw does not depend on log order, and written in full to
population.tsv. sample.tsv holds the N drawn with random.Random(SEED).sample(). Anyone with the same tree,
tip, N and SEED gets the same sample. Read-only.
"""
import os
import random
import subprocess
import sys

OURS = "yaroslav.voytovych@gmail.com"
git_dir, tip = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 20261208
base = sys.argv[5] if len(sys.argv) > 5 else "v7.2"
out = os.path.dirname(os.path.abspath(__file__))

fmt = "%H%x1f%ad%x1f%an%x1f%ae%x1f%s%x1f%(trailers:key=Fixes,valueonly,separator=%x3b)%x1e"
log = subprocess.run(["git", "-C", git_dir, "log", "--no-merges", "--date=short", f"--format={fmt}",
                      f"{base}..{tip}", "--", "net/bluetooth", "drivers/bluetooth"],
                     capture_output=True, encoding="utf-8", errors="replace", check=True).stdout
rows = []
for rec in log.split("\x1e"):
    f = rec.strip("\n").split("\x1f")
    if len(f) < 6 or not f[5].strip():
        continue
    if f[3].lower() == OURS:
        continue
    rows.append(f)
rows.sort(key=lambda r: r[0])
with open(os.path.join(out, "population.tsv"), "w") as p:
    p.write("commit\tdate\tauthor\tsubject\tfixes\n")
    for r in rows:
        p.write(f"{r[0][:12]}\t{r[1]}\t{r[2]}\t{r[4]}\t{r[5].strip()}\n")
pick = random.Random(seed).sample(rows, min(n, len(rows)))
with open(os.path.join(out, "sample.tsv"), "w") as s:
    s.write("commit\tdate\tauthor\tsubject\tfixes\n")
    for r in pick:
        s.write(f"{r[0][:12]}\t{r[1]}\t{r[2]}\t{r[4]}\t{r[5].strip()}\n")
print(f"population {len(rows)} ({base}..{tip}, Bluetooth paths, with Fixes:, not ours); sample {len(pick)}; seed {seed}")
