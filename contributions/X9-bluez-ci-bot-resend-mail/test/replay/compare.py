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
NEVER, LISTS = "never\napplied to the tree", "When the CI checked, patchwork listed the following as new:"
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
    """What one run did. A step of the second workflow run of a scenario is named "<step>, 2nd run"."""
    run = {"closed": {}, "deleted": {}, "mail": {}, "mail_step": {}, "unexpected": [], "exit": {}, "errors": [],
           "gone": [], "malformed": 0, "wrong_empty": 0, "closes": {}, "mails": {}}
    for line in open(out / f"{name}.jsonl"):
        e = json.loads(line)
        step = e["step"] + (", 2nd run" if e.get("round", 1) == 2 else "")
        if e["kind"] == "closed":
            run["closed"][e["pr"]] = step
            run["closes"][e["pr"]] = run["closes"].get(e["pr"], 0) + 1
        elif e["kind"] == "branch deleted":
            run["deleted"][e["pr"]] = step
        elif e["kind"] == "exit":
            run["exit"][step] = e["code"]
        elif e["kind"] == "unexpected":
            run["unexpected"].append(e["request"])
        elif e["kind"] == "patchwork 502":
            run["errors"].append(e["pr"])
        elif e["kind"] == "patchwork 404":
            run["gone"].append(e["pr"])
        elif e["kind"] == "patchwork malformed list":
            run["malformed"] += 1
        elif e["kind"] == "patchwork wrong empty list":
            run["wrong_empty"] += 1
        elif e["kind"] == "mail":
            m, body = text_of(e["raw"])
            pr = int(re.search(r"/pull/(\d+)", body)[1])
            run["mail"][pr] = (m, body, e["to"])
            run["mail_step"][pr] = step
            run["mails"][pr] = run["mails"].get(pr, 0) + 1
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


def failed_step(run, step):
    return run["exit"].get(step, 0) != 0


by_pr = {c["pr"]["number"]: c for c in cases}
pending = {pr: [p["name"] for p in c["patches"] if p["state_at_mail"] == "new" and not p["archived"]]
           for pr, c in by_pr.items()}
quiet = sorted(pr for pr in by_pr if not pending[pr])
loud = sorted(pr for pr in by_pr if pending[pr])
runs = {p.stem: load(p.stem) for p in sorted(out.glob("*.jsonl"))}
o, c1, f, both = (runs[f"{v}-at-mail"] for v in ("original", "commit1", "fixed", "both"))
n_patches = sum(len(c["patches"]) for c in cases)
n_new = sum(len(v) for v in pending.values())

print("## How to read this\n")
print(f"- The data: the {len(cases)} series that got the mail in the list archive's window, with their {n_patches} patches.")
print("- **The state of each patch at the time of its mail is reconstructed, not recorded:** a patch that patchwork has")
print("  as accepted today counts as accepted then if its commit's date is earlier than the mail; a superseded one counts")
print("  as superseded then if the same submitter had reposted it before the mail; everything else counts as new.")
print(f"  By that, {n_new} patches were new and {n_patches - n_new} were not.")
print("- Each pull request is given the age it had when its mail was sent, so its creation time is shifted to today.")
print("  The mails are therefore compared with the real ones after their `Created:` line is replaced.")
print('- "fixed" is pull request A (the decision, the mail, its tests). "sync" is pull request B alone. "both" is A, then B.')
print('  "naive" is the two-line fix of the sync without B\'s checks of the answer: a control, not a proposal.')

print("\n## Checks\n")
print("the environment itself (the original bot must do what the real one did):")
check(not any(r["unexpected"] for r in runs.values()), f"no request the stand-ins did not know, in any of the {len(runs)} runs")
check(all(n == 1 for r in runs.values() for n in list(r["mails"].values()) + list(r["closes"].values())),
      "no pull request is mailed twice or closed twice, in any run")
check(sum(o["mails"].values()) == len(cases) and set(o["closed"]) == set(by_pr),
      f"original: {len(cases)} pull requests closed, {len(cases)} mails")
same = 0
for pr, case in by_pr.items():
    if pr in o["mail"]:
        m, body, to = o["mail"][pr]
        same += (norm(body) == norm(case["mail_body"]) and m["Subject"] == case["mail_subject"]
                 and m["In-Reply-To"] == case["mail_in_reply_to"]
                 and sorted(to) == sorted(a.strip() for a in case["mail_to"].split(",")))
check(same == len(cases),
      f"original: {same} of {len(cases)} mails equal the real ones (subject, recipients, In-Reply-To, and the text but for its Created: line)")
check(all(s == "cleanup" for s in o["closed"].values()) and not o["deleted"],
      "original: all closed by the cleanup step, no branch deleted")
check(set(o["exit"].values()) == {0} and len(o["exit"]) == 2, "original: both steps exit 0, and the patchwork step makes no new pull request")

print("\npull request A, its first commit alone (the decision):")
check(all(pr not in c1["mail"] and c1["closed"].get(pr) == "patchwork" and c1["deleted"].get(pr) == "patchwork" for pr in quiet),
      f"a series with nothing pending ({quiet}): no mail; closed by the patchwork step, branch deleted")
check(all(pr in c1["mail"] and norm(c1["mail"][pr][1]) == norm(o["mail"][pr][1]) and envelope(c1, pr) == envelope(o, pr)
          and c1["closed"].get(pr) == "cleanup" for pr in loud),
      f"the other {len(loud)}: closed by the cleanup step with the original's mail, unchanged")

print("\npull request A, all commits (the decision and the mail):")
check(all(pr not in f["mail"] and f["closed"].get(pr) == "patchwork" and f["deleted"].get(pr) == "patchwork" for pr in quiet),
      f"a series with nothing pending ({quiet}): no mail; closed by the patchwork step, branch deleted")
check(all(pr in f["mail"] and kind(f, pr) == "pending listed" and listed(f, pr) == pending[pr] for pr in loud),
      f"the other {len(loud)}: each mail lists exactly the patches that count as new, {n_new} in all")
check(all(envelope(f, pr) == envelope(o, pr) for pr in loud), "same subject, recipients, In-Reply-To and References as the original's mail")
check(not any("never" in f["mail"][pr][1] for pr in loud), 'no mail says "never applied"')
check(set(f["closed"]) == set(by_pr), "every pull request is closed by the end of the run")
check(all(r["exit"] == {"cleanup": 0, "patchwork": 0} for k, r in runs.items() if k.endswith("at-mail")),
      "both steps exit 0 in each of the four runs on this data")

print("\npull requests A and B together, the same data:")
check(both["closed"] == f["closed"] and both["deleted"] == f["deleted"]
      and {pr: norm(v[1]) for pr, v in both["mail"].items()} == {pr: norm(v[1]) for pr, v in f["mail"].items()}
      and all(envelope(both, pr) == envelope(f, pr) for pr in f["mail"]),
      "the same closures, deletions and mails (text, subject, recipients, thread) as with A alone")

print("\npatchwork answers 502 for the patches of pull request 2935:")
eo, ef = runs["original-patch-error"], runs["fixed-patch-error"]
check(kind(eo, 2935) == '"never applied"', "original: does not read them, sends the false mail as before")
check(bool(ef["errors"]) and 2935 not in ef["mail"] and ef["closed"].get(2935) != "cleanup",
      "A: no mail, and the cleanup step leaves the pull request")
check(ef["exit"].get("cleanup") == 0 and "patchwork" in ef["exit"], "A: the cleanup step still exits 0, so the patchwork step runs")
check(ef["closed"].get(2935) == "patchwork",
      "A: the patchwork step closes it in the same run (it reads the list of new patches, not this patch)")
check(all(kind(ef, pr) == kind(f, pr) for pr in by_pr if pr != 2935), "A: the other pull requests are handled as usual")

print("\npatchwork answers 502 for the series of pull request 2926, during the cleanup step only:")
so, sf = runs["original-series-error"], runs["fixed-series-error"]
check(so["closed"].get(2926) == "cleanup" and 2926 not in so["mail"], "original: closes the pull request without a mail")
check(bool(sf["errors"]) and 2926 not in sf["closed"] and 2926 not in sf["mail"],
      "A: leaves it open, no mail (patchwork has its patches 3 and 4 as new, so the patchwork step keeps it too)")
check(sf["exit"] == {"cleanup": 0, "patchwork": 0}, "A: both steps exit 0")
check(all(kind(sf, pr) == kind(f, pr) for pr in by_pr if pr != 2926), "A: the other pull requests are handled as usual")

print("\nthe same, and a second workflow run without the error:")
st = runs["fixed-series-error-then-ok"]
check(2926 not in st["closed"] or st["closed"][2926].endswith("2nd run"), "A: the first run leaves pull request 2926 open")
check(st["closed"].get(2926) == "cleanup, 2nd run" and st["mail_step"].get(2926) == "cleanup, 2nd run"
      and kind(st, 2926) == "pending listed" and listed(st, 2926) == pending[2926],
      "A: the second run closes it in the cleanup step and sends its mail, listing its patches 3 and 4")
check(all(code == 0 for code in st["exit"].values()) and len(st["exit"]) == 4, "A: all four steps exit 0")

print("\npatchwork answers 502 for the series of pull request 2926 in both steps (an error that lasts):")
slo, sl = runs["original-series-error-lasting"], runs["fixed-series-error-lasting"]
check(slo["closed"].get(2926) == "cleanup" and 2926 not in slo["mail"] and failed_step(slo, "patchwork"),
      "original: the cleanup step closes pull request 2926 without a mail, and the patchwork step FAILS")
check(2926 not in sl["closed"] and 2926 not in sl["mail"] and sl["exit"].get("cleanup") == 0,
      "A: the cleanup step leaves pull request 2926 open, sends no mail for it and exits 0")
check(failed_step(sl, "patchwork"),
      "A: the patchwork step FAILS, as it does without A: it needs that series for its list of new series")
check(not any(s == "patchwork" for s in sl["closed"].values()) and all(pr not in sl["closed"] for pr in quiet),
      f"A: so the patchwork step closes nothing in that run, and {quiet} stays open until patchwork answers")
check(all(kind(sl, pr) == kind(f, pr) for pr in loud if pr != 2926), "A: the other pull requests with pending patches are handled as usual")

print("\nthe series of pull request 2926 is gone from patchwork (404), with its patches:")
go, gf = runs["original-series-gone"], runs["fixed-series-gone"]
check(go["closed"].get(2926) == "cleanup" and 2926 not in go["mail"], "original: the cleanup step closes the pull request without a mail")
check(bool(gf["gone"]) and 2926 not in gf["mail"] and gf["closed"].get(2926) == "patchwork" and gf["deleted"].get(2926) == "patchwork",
      "A: no mail; the cleanup step leaves it, the patchwork step closes it and deletes its branch")
check(gf["exit"] == {"cleanup": 0, "patchwork": 0}, "A: both steps exit 0")

print(f"\nno patch at all is new in patchwork (only the series with nothing pending, {quiet}):")
no, nf, ns, nb = (runs[f"{v}-none-new"] for v in ("original", "fixed", "sync", "both"))
q = quiet[0]
check(kind(no, q) == '"never applied"' and no["closed"].get(q) == "cleanup" and failed_step(no, "patchwork"),
      "original: the false mail, closed by the cleanup step; the patchwork step FAILS (the undefined name)")
check(q not in nf["mail"] and q not in nf["closed"] and failed_step(nf, "patchwork"),
      "A alone: no mail; the pull request STAYS OPEN, and the patchwork step fails as before (A's stated limit)")
check(kind(ns, q) == '"never applied"' and ns["closed"].get(q) == "cleanup" and ns["exit"] == {"cleanup": 0, "patchwork": 0}
      and q not in ns["deleted"],
      "B alone: the false mail and the closing by the cleanup step, as original; the patchwork step now exits 0; branch left")
check(q not in nb["mail"] and nb["closed"].get(q) == "patchwork" and nb["deleted"].get(q) == "patchwork"
      and nb["exit"] == {"cleanup": 0, "patchwork": 0},
      "A and B: no mail; the patchwork step closes the pull request and deletes its branch; both steps exit 0")

print(f"\nno patch at all is new, and the pull request of the applied series is one day old (B's subject, without A):")
yo, ys = runs["original-none-new-young"], runs["sync-none-new-young"]
check(not yo["closed"] and not yo["mail"] and failed_step(yo, "patchwork"),
      "original: nothing is closed, and the patchwork step FAILS (the undefined name)")
check(q not in ys["mail"] and ys["closed"].get(q) == "patchwork" and ys["deleted"].get(q) == "patchwork"
      and ys["exit"] == {"cleanup": 0, "patchwork": 0},
      "B alone: no mail; the patchwork step closes the pull request and deletes its branch; both steps exit 0")

print(f"\nevery pull request one day old, and patchwork answers the list of new patches with 200 and the body {{}}:")
mo, mn, ms = (runs[f"{v}-malformed-empty-young"] for v in ("original", "naive", "sync"))
check(mo["malformed"] > 0 and not mo["closed"] and failed_step(mo, "patchwork"),
      "original: the patchwork step FAILS (the undefined name) and closes nothing")
check(set(mn["closed"]) == set(by_pr) and set(mn["deleted"]) == set(by_pr) and mn["exit"].get("patchwork") == 0,
      f"the two-line fix WITHOUT B's checks: the patchwork step exits 0 after closing all {len(by_pr)} pull requests "
      f"and deleting their branches, {len([p for p in loud if len(pending[p]) == len(by_pr[p]['patches'])])} of them series with every patch new")
check(ms["malformed"] > 0 and not ms["closed"] and not ms["deleted"] and failed_step(ms, "patchwork"),
      "B: the patchwork step FAILS on the answer and closes nothing")

print("\nthe same, but the answer is 200 and [] although the patches are new (well-formed and wrong):")
ve = runs["sync-valid-empty-young"]
check(ve["wrong_empty"] > 0 and set(ve["closed"]) == set(by_pr) and set(ve["deleted"]) == set(by_pr)
      and ve["exit"].get("patchwork") == 0,
      f"B: takes the list at its word and closes all {len(by_pr)} pull requests, deleting their branches. "
      "This is the limit B states: no check of the answer's form can see it")

print("\n## What changes, per pull request (the data of the mails)\n")
print("| pull request | its patches in patchwork at mail time (reconstructed) | original | A, first commit | A | A and B |")
print("|---|---|---|---|---|---|")
for pr in sorted(by_pr):
    if pr in quiet or len(pending[pr]) < len(by_pr[pr]["patches"]):
        print(f"| {pr} | {states(by_pr[pr])} | {cell(o, pr)} | {cell(c1, pr)} | {cell(f, pr)} | {cell(both, pr)} |")
rest = [pr for pr in loud if len(pending[pr]) == len(by_pr[pr]["patches"])]
print(f"| the other {len(rest)} | all new | {cell(o, rest[0])} | {cell(c1, rest[0])} | {cell(f, rest[0])} | {cell(both, rest[0])} |")
print("\n## When no patch at all is new\n")
print("| | original | A alone | B alone | A and B |")
print("|---|---|---|---|---|")
print(f"| pull request {q} | {cell(no, q)} | {cell(nf, q)} | {cell(ns, q)} | {cell(nb, q)} |")
print("| the patchwork step | " + " | ".join("FAILS" if failed_step(r, "patchwork") else "exits 0" for r in (no, nf, ns, nb)) + " |")
one = min(rest, key=lambda p: (len(pending[p]), p))
for pr, what in ((2926, "whose four changes are in the tree while patchwork has two patches of this version as new"),
                 (one, "a series of one patch")):
    print(f"\nThe mail of pull request A for pull request {pr}, {what}:\n")
    print("\n".join("    " + line for line in f["mail"][pr][1].strip().splitlines()))
print(f"\n{'ALL CHECKS PASS' if not failed else str(len(failed)) + ' CHECK(S) FAILED'}")
sys.exit(1 if failed else 0)
