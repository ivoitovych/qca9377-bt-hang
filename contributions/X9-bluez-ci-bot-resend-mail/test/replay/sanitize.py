#!/usr/bin/env python3
"""Make the recorded cases fit for the repository: every mail address becomes a stable person-N@example.org.

usage: sanitize.py <recorded.json> <cases.json>
The same address gets the same replacement everywhere (headers, message ids, bodies, patches), so replies still match
their patches. Bulky fields the bot never reads are dropped.
"""
import json
import re
import sys

KEEP = {"linux-bluetooth@vger.kernel.org"}      # the bot writes it itself
ADDRESS = re.compile(r"[A-Za-z0-9._%+=-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
data = json.load(open(sys.argv[1]))
for case in data["cases"]:
    case["pr"] = {k: v for k, v in case["pr"].items() if k in (
        "url", "id", "html_url", "issue_url", "comments_url", "number", "state", "title", "created_at",
        "updated_at", "closed_at", "head", "base", "user")}       # not the body: it is the patch's message
    for side in ("head", "base"):
        s = case["pr"][side]
        repo = {k: s["repo"][k] for k in ("id", "name", "full_name", "url", "html_url", "private")}
        repo["owner"] = {"login": s["repo"]["owner"]["login"], "url": s["repo"]["owner"]["url"]}
        case["pr"][side] = {"label": s["label"], "ref": s["ref"], "sha": s["sha"], "repo": repo}
    case["pr"]["user"] = {"login": case["pr"]["user"]["login"], "url": case["pr"]["user"]["url"]}
    for patch in case["patches"]:
        for k in ("headers", "checks", "comments", "mbox", "list_archive_url", "web_url", "prefixes", "related"):
            patch.pop(k, None)
        # Other people's patches are not copied: the bot reads only which files a diff names.
        patch["diff"] = "\n".join(l for l in (patch.get("diff") or "").splitlines() if l[:4] in ("--- ", "+++ "))
        patch["content"] = ""
seen = {}


def swap(m):
    a = m[0]
    if a in KEEP:
        return a
    return seen.setdefault(a.lower(), f"person-{len(seen) + 1}@example.org")


def clean(x):
    if isinstance(x, str):
        return ADDRESS.sub(swap, x)
    if isinstance(x, list):
        return [clean(i) for i in x]
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    return x


json.dump(clean(data), open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
print(f"{len(data['cases'])} cases, {len(seen)} addresses replaced")
