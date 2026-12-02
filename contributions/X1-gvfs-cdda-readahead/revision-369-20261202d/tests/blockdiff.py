#!/usr/bin/env python3
"""blockdiff.py RUN_LOG SOURCE_A SOURCE_B: compare the full output of every "=== test target case source exit N"
block of run.log between two sources (the 'exit' number included) and print the blocks that differ."""
import sys


def main():
    path, a, b = sys.argv[1:4]
    blocks = {}
    key = None
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("=== "):
            parts = line.split()
            # === test target case source exit N
            key = (parts[1], parts[2], parts[3], parts[4])
            blocks[key] = [f"exit {parts[6]}"]
        elif key is not None and "/tmp/tmp" not in line:   # compiler notes carry a temporary path
            blocks[key].append(line)
    same = diff = 0
    for (test, target, case, source), body in blocks.items():
        if source != a:
            continue
        other = blocks.get((test, target, case, b))
        if other == body:
            same += 1
        else:
            diff += 1
            print(f"DIFFERENT: {test} {target} {case}")
            for line in body:
                if line not in (other or []):
                    print(f"   {a}: {line}")
            for line in other or []:
                if line not in body:
                    print(f"   {b}: {line}")
    print(f"{same} blocks identical, {diff} different ({a} vs {b})")


main()
