#!/usr/bin/env python3
"""When was a commit public at the latest? A later pull request of the CI was built on top of it.

The CI creates each pull request by applying a series to the master it has just checked out. The parent of the pull
request's first commit is therefore a master commit that was public when the pull request was created, and so is
every ancestor of it. (The `base.sha` GitHub reports for a pull request is not used: it can differ from that
parent, as two outside reviewers found; it is printed for comparison.)
Reads GitHub (public data, `gh api`) and the local BlueZ clone. Changes nothing.
usage: public-no-later-than.py <commit>=<pull request> ..."""
import json
import subprocess
import sys

REPO = "/root/exp/qca9377-bt-hang/cache/bluez-upstream"


def api(path):
    return json.loads(subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True).stdout)


print("| commit | committed (UTC) | built on (the parent of the pull request's first commit) | pull request created (UTC) "
      "| `base.sha` as GitHub reports it |")
print("|---|---|---|---|---|")
for pair in sys.argv[1:]:
    commit, pr = pair.split("=")
    info = api(f"repos/bluez/bluez/pulls/{pr}")
    parent = api(f"repos/bluez/bluez/pulls/{pr}/commits")[0]["parents"][0]["sha"]
    inside = subprocess.run(["git", "-C", REPO, "merge-base", "--is-ancestor", commit, parent]).returncode
    when = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%cd", "--date=format-local:%Y-%m-%d %H:%M",
                           commit], capture_output=True, text=True, check=True, env={"TZ": "UTC", "PATH": "/usr/bin:/bin"}
                          ).stdout.strip()
    verdict = f"#{pr} on `{parent[:12]}`, which has it" if inside == 0 else \
        f"#{pr} on `{parent[:12]}`, which does NOT have it (rc {inside})"
    created = info["created_at"].replace("T", " ").replace("Z", "")[:16]
    print(f"| `{commit}` | {when} | {verdict} | {created} | `{info['base']['sha'][:12]}` |")
