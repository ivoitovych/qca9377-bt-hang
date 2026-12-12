#!/usr/bin/env python3
"""Read what each run of the bot did to the fake world, check it, and print the report.

usage: compare.py <cases.json> <out dir>
Exit 1 if a check fails.
"""
import email
import json
import re
import sys
from pathlib import Path

cases = json.load(open(sys.argv[1]))["cases"]
out = Path(sys.argv[2])
NEVER, LISTS = "never\napplied to the tree", "Patchwork still lists these patches of the series as new:"
failed = []


def check(ok, text):
    print(f"  {'ok  ' if ok else 'FAIL'} {text}")
    if not ok:
        failed.append(text)


def norm(body):
    return re.sub(r"Created:\s+.*", "Created: X", body).strip()


def text_of(raw):
    m = email.message_from_string(raw)
    parts = [p.get_payload(decode=True) for p in m.walk() if p.get_content_type() == "text/plain"]
    return m, b"\n".join(parts).decode("utf-8", "replace").replace("\r\n", "\n")   # SMTP sends CRLF


def load(name):
    run = {"closed": {}, "deleted": {}, "mail": {}, "unexpected": [], "exit": {}, "errors": []}
    for line in open(out / f"{name}.jsonl"):
        e = json.loads(line)
        if e["kind"] == "closed":
            run["closed"][e["pr"]] = e["step"]
        elif e["kind"] == "branch deleted":
            run["deleted"][e["pr"]] = e["step"]
        elif e["kind"] == "exit":
            run["exit"][e["step"]] = e["code"]
        elif e["kind"] == "unexpected":
            run["unexpected"].append(e["request"])
        elif e["kind"] == "patchwork 502":
            run["errors"].append(e["pr"])
        elif e["kind"] == "mail":
            m, body = text_of(e["raw"])
            pr = int(re.search(r"/pull/(\d+)", body)[1])
            run["mail"][pr] = (m, body, e["to"])
    return run


def kind(run, pr):
    if pr not in run["mail"]:
        return "no mail"
    body = run["mail"][pr][1]
    return '"never applied"' if NEVER in body else "pending listed" if LISTS in body else "OTHER"


def listed(run, pr):
    block = run["mail"][pr][1].split(LISTS)[1].strip("\n").split("\n\n")[0]
    return [line.strip() for line in block.splitlines()]


def envelope(run, pr):
    m, _, to = run["mail"][pr]
    return m["Subject"], m["In-Reply-To"], m["References"], sorted(to)


def states(case):
    c = {}
    for p in case["patches"]:
        c[p["state_at_mail"]] = c.get(p["state_at_mail"], 0) + 1
    return ", ".join(f"{n} {s}" for s, n in sorted(c.items()))


def cell(run, pr):
    d = ", branch deleted" if pr in run["deleted"] else ", branch left"
    return f"{kind(run, pr)}; closed by {run['closed'].get(pr, 'nobody')}{d}"


by_pr = {c["pr"]["number"]: c for c in cases}
pending = {pr: [p["name"] for p in c["patches"] if p["state_at_mail"] == "new" and not p["archived"]]
           for pr, c in by_pr.items()}
quiet = sorted(pr for pr in by_pr if not pending[pr])
loud = sorted(pr for pr in by_pr if pending[pr])
runs = {p.stem: load(p.stem) for p in sorted(out.glob("*.jsonl"))}
o, c1, f = runs["original-at-mail"], runs["commit1-at-mail"], runs["fixed-at-mail"]

print("## Checks\n")
print("the environment itself (the original bot must do what the real one did):")
check(not any(r["unexpected"] for r in runs.values()), "no request the stand-ins did not know, in any run")
check(len(o["mail"]) == len(cases) and set(o["closed"]) == set(by_pr),
      f"original: {len(cases)} pull requests closed, {len(cases)} mails")
same = 0
for pr, case in by_pr.items():
    if pr in o["mail"]:
        m, body, to = o["mail"][pr]
        same += (norm(body) == norm(case["mail_body"]) and m["Subject"] == case["mail_subject"]
                 and m["In-Reply-To"] == case["mail_in_reply_to"]
                 and sorted(to) == sorted(a.strip() for a in case["mail_to"].split(",")))
check(same == len(cases), f"original: {same} of {len(cases)} mails equal the real ones (subject, recipients, In-Reply-To, text)")
check(all(s == "cleanup" for s in o["closed"].values()) and not o["deleted"],
      "original: all closed by the cleanup step, no branch deleted")
check(set(o["exit"].values()) == {0} and len(o["exit"]) == 2, "original: both steps exit 0, and the patchwork step makes no new pull request")

print("\ncommit 1 alone (the decision):")
check(all(pr not in c1["mail"] and c1["closed"].get(pr) == "patchwork" and c1["deleted"].get(pr) == "patchwork" for pr in quiet),
      f"a series with nothing pending ({quiet}): no mail; closed by the patchwork step, branch deleted")
check(all(pr in c1["mail"] and norm(c1["mail"][pr][1]) == norm(o["mail"][pr][1]) and envelope(c1, pr) == envelope(o, pr)
          and c1["closed"].get(pr) == "cleanup" for pr in loud),
      f"the other {len(loud)}: closed by the cleanup step with the original's mail, unchanged")

print("\nall commits (the decision and the mail):")
check(all(pr not in f["mail"] and f["closed"].get(pr) == "patchwork" and f["deleted"].get(pr) == "patchwork" for pr in quiet),
      f"a series with nothing pending ({quiet}): no mail; closed by the patchwork step, branch deleted")
check(all(pr in f["mail"] and kind(f, pr) == "pending listed" and listed(f, pr) == pending[pr] for pr in loud),
      f"the other {len(loud)}: each mail lists exactly the patches that were new, {sum(len(pending[p]) for p in loud)} in all")
check(all(envelope(f, pr) == envelope(o, pr) for pr in loud), "same subject, recipients, In-Reply-To and References as the original's mail")
check(not any("never" in f["mail"][pr][1] for pr in loud), 'no mail says "never applied"')
check(set(f["closed"]) == set(by_pr), "every pull request is closed by the end of the run")
check(all(r["exit"] == {"cleanup": 0, "patchwork": 0} for k, r in runs.items() if k.endswith("at-mail")),
      "both steps exit 0 in every run")

print("\npatchwork answers 502 for the patches of pull request 2935:")
eo, ef = runs["original-patch-error"], runs["fixed-patch-error"]
check(kind(eo, 2935) == '"never applied"', "original: does not read them, sends the false mail as before")
check(bool(ef["errors"]) and 2935 not in ef["mail"] and ef["closed"].get(2935) != "cleanup",
      "fixed: no mail, and the cleanup step leaves the pull request")
check(ef["exit"].get("cleanup") == 0 and "patchwork" in ef["exit"], "fixed: the cleanup step still exits 0, so the patchwork step runs")
check(all(kind(ef, pr) == kind(f, pr) for pr in by_pr if pr != 2935), "fixed: the other pull requests are handled as usual")

print("\npatchwork answers 502 for the series of pull request 2926, during the cleanup:")
so, sf = runs["original-series-error"], runs["fixed-series-error"]
check(so["closed"].get(2926) == "cleanup" and 2926 not in so["mail"], "original: closes the pull request without a mail")
check(bool(sf["errors"]) and 2926 not in sf["closed"] and 2926 not in sf["mail"],
      "fixed: leaves it open, no mail (its patches 3 and 4 are still new, so the patchwork step keeps it too)")
check(sf["exit"] == {"cleanup": 0, "patchwork": 0}, "fixed: both steps exit 0")
check(all(kind(sf, pr) == kind(f, pr) for pr in by_pr if pr != 2926), "fixed: the other pull requests are handled as usual")

print("\n## What changes, per pull request\n")
print("| pull request | patches when the real mail went out | original | commit 1 | all commits |")
print("|---|---|---|---|---|")
for pr in sorted(by_pr):
    if pr in quiet or len(pending[pr]) < len(by_pr[pr]["patches"]):
        print(f"| {pr} | {states(by_pr[pr])} | {cell(o, pr)} | {cell(c1, pr)} | {cell(f, pr)} |")
rest = [pr for pr in loud if len(pending[pr]) == len(by_pr[pr]["patches"])]
print(f"| the other {len(rest)} | all new | {cell(o, rest[0])} | {cell(c1, rest[0])} | {cell(f, rest[0])} |")
for pr, what in ((2926, "the partly applied series"), (min(rest, key=lambda p: (len(pending[p]), p)), "a series with all patches new")):
    print(f"\nThe mail for pull request {pr}, {what}:\n")
    print("\n".join("    " + line for line in f["mail"][pr][1].strip().splitlines()))
print(f"\n{'ALL CHECKS PASS' if not failed else str(len(failed)) + ' CHECK(S) FAILED'}")
sys.exit(1 if failed else 0)
