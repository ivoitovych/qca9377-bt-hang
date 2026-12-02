#!/usr/bin/env python3
"""pivot.py OUT_MD RESULTS_TSV...: one markdown table per test group, a row per case and target,
columns base / posted / rev1127 / rev1202, from the results.tsv files of the container runs."""
import sys

SHORT = [
    ("read all 3528000 PCM bytes, then EOF", "reads"),
    ("read all 2352 PCM bytes, then EOF", "reads (1 sector)"),
    ("open refused (not found)", "refused"),
    ("open refused (failed)", "refused (FAILED)"),
    ("PASS: listing and query_info agree", "PASS"),
]


def short(text):
    for long, s in SHORT:
        if text.endswith(long):
            return s
    if text.endswith("PCM bytes, then EOF"):
        return "reads " + text.split("read all ")[1].split(" PCM")[0] + " bytes"
    if "but it is not an audio track on the disc" in text:
        return "OPENED (wrong): " + text.split(": ", 1)[1].split(", but")[0]
    if "opened a bad sector range" in text:
        return "OPENED (wrong): " + text.split(": ", 1)[1]
    if text.startswith("FAIL"):
        return text
    if "CalledProcessError" in text:
        return "HARNESS ERROR"
    return text


def main():
    out = sys.argv[1]
    rows = {}
    order = []
    for path in sys.argv[2:]:
        for line in open(path, encoding="utf-8").read().splitlines()[1:]:
            test, target, case, source, exit_, last = line.split("\t", 5)
            key = (test, target, case)
            if key not in rows:
                rows[key] = {}
                order.append(key)
            rows[key][source] = f"{short(last)} [{exit_}]"
    lines = []
    group = None
    for key in order:
        test, target, case = key
        if (test, target) != group:
            group = (test, target)
            lines += ["", f"### {test}, target {target}", "",
                      "| case | master (base) | posted patch | 11-27 revision | 12-02 revision | 12-02b | 12-02c | final (12-02d) |",
                      "|---|---|---|---|---|---|---|---|"]
        r = rows[key]
        lines.append(f"| {case} | {r.get('base','')} | {r.get('posted','')} | "
                     f"{r.get('rev1127','')} | {r.get('rev1202','')} | {r.get('rev1202b','')} | {r.get('rev1202c','')} | {r.get('rev1202d','')} |")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")


main()
