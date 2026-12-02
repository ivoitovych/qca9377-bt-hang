#!/usr/bin/env python3
"""diffcols.py TABLES_MD: print the rows whose 12-02b and final cells differ, and the row count."""
import sys

n = 0
for line in open(sys.argv[1], encoding="utf-8").read().splitlines():
    if line.startswith("|") and not line.startswith("| case") and not line.startswith("|---"):
        cells = [c.strip() for c in line.strip("|").split("|")]
        n += 1
        if cells[5] != cells[6]:
            print(line)
print(f"{n} rows checked")
