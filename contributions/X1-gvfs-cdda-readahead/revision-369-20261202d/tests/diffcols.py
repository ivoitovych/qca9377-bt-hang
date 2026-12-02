#!/usr/bin/env python3
"""diffcols.py TABLES_MD: print the rows whose 12-02c and 12-02d cells differ, and the row count."""
import sys

n = 0
for line in open(sys.argv[1], encoding="utf-8").read().splitlines():
    if line.startswith("|") and not line.startswith("| case") and not line.startswith("|---"):
        cells = [c.strip() for c in line.strip("|").split("|")]
        n += 1
        if cells[6] != cells[7]:
            print(line)
print(f"{n} rows checked")
