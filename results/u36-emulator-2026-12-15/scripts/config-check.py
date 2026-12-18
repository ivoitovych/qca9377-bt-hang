#!/usr/bin/env python3
"""List options of the input config that are missing or different in the final .config.
Usage: python3 -I config-check.py <input config> <final .config>"""
import sys

final = set(l.rstrip("\n") for l in open(sys.argv[2]))
missing = []
n = 0
for l in open(sys.argv[1]):
    l = l.rstrip("\n")
    if not l.strip() or l.startswith("#") and "is not set" not in l:
        continue
    n += 1
    if l not in final:
        missing.append(l)
print(f"{n} option lines in the input, {len(final)} lines in the final config, {len(missing)} not kept as written")
for l in missing:
    print("  ", l)
