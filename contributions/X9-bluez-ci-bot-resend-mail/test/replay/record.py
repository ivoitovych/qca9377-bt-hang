#!/usr/bin/env python3
"""Record every "never applied" mail of the BlueZ CI bot, with its pull request, series and patches, for the replay.

usage: record.py <linux-bluetooth lore clone> <bluez clone> <output.json>

Reads the mail archive (local), patchwork.kernel.org and GitHub (GET only, through `gh api`). Patchwork only tells
today's state, so each patch also gets `state_at_mail`:
  accepted    -> accepted if its commit is older than the mail, else new
  superseded  -> superseded if the same submitter had reposted that patch before the mail, else new
  others      -> today's state
The output has real names and addresses: keep it out of the repository.
"""
import email
import email.utils
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

lore, bluez, out = sys.argv[1:4]
PW = "https://patchwork.kernel.org/api"


def run(*a):
    return subprocess.run(a, capture_output=True, text=True, errors="replace", check=True).stdout


def get(path):
    for i in range(5):
        try:
            req = urllib.request.Request(PW + path, headers={"User-Agent": "patch-state-check/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 * (i + 1))
    raise SystemExit(f"patchwork {path}: {err}")


def utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def bare(name):
    return re.sub(r"^(\[[^]]*\]\s*)+", "", name).strip().lower()


cases = []
for h in run("git", "-C", lore, "log", "--reverse", "--format=%H", "--author=bluez.test.bot", "master").split():
    m = email.message_from_string(run("git", "-C", lore, "show", f"{h}:m"))
    parts = [p.get_payload(decode=True) for p in m.walk() if p.get_content_type() == "text/plain"]
    body = b"\n".join(p for p in parts if p).decode("utf-8", "replace")
    if "never\napplied to the tree" not in body:
        continue
    mailed = email.utils.parsedate_to_datetime(m["Date"]).astimezone(timezone.utc)
    repo, number = re.search(r"Pull Request: https://github.com/(\S+)/pull/(\d+)", body).groups()
    pr = json.loads(run("gh", "api", f"repos/{repo}/pulls/{number}"))
    sid = re.match(r"\[PW_SID:(\d+)\]", pr["title"]).group(1)
    series = get(f"/series/{sid}/")
    patches = []
    for p in series["patches"]:
        patch = get(f"/patches/{p['id']}/")
        state, why = patch["state"], ""
        if state == "accepted":
            when = int(run("git", "-C", bluez, "show", "-s", "--format=%ct", patch["commit_ref"]))
            when = datetime.fromtimestamp(when, timezone.utc)
            why = f"committed {when:%m-%d %H:%M}"
            state = "accepted" if when < mailed else "new"
        elif state == "superseded":
            q = urllib.parse.urlencode({"submitter": patch["submitter"]["id"], "since": patch["date"],
                                        "project": patch["project"]["id"], "per_page": 250})
            later = sorted(utc(x["date"]) for x in get(f"/patches/?{q}")
                           if x["id"] != patch["id"] and bare(x["name"]) == bare(patch["name"])
                           and utc(x["date"]) > utc(patch["date"]))
            why = f"reposted {later[0]:%m-%d %H:%M}" if later else "no repost found"
            state = "superseded" if later and later[0] < mailed else "new"
        patch["state_at_mail"] = state
        patches.append(patch)
        print(f"{mailed:%m-%d %H:%M} PR {number} {patch['state']:17} at mail: {state:10} {why:22} {patch['name'][:60]}")
        time.sleep(0.3)
    cases.append({"mailed": mailed.isoformat(), "mail_subject": str(m["Subject"]), "mail_to": m["To"],
                  "mail_in_reply_to": m["In-Reply-To"], "mail_body": body,
                  "pr": pr, "series": series, "patches": patches})
json.dump({"projects": [{"id": 395, "name": "Bluetooth"}], "cases": cases}, open(out, "w"))
print(f"{len(cases)} mails, {sum(len(c['patches']) for c in cases)} patches")
