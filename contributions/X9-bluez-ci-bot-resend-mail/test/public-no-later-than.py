#!/usr/bin/env python3
"""When was a commit public at the latest? A later pull request of the CI was created on top of it.

The CI creates each pull request against the master of that moment, and GitHub records that base commit. If a commit
is an ancestor of the base of a pull request, it was public no later than that pull request's creation.
Reads GitHub (public data, `gh api`) and the local BlueZ clone. Changes nothing.
usage: public-no-later-than.py <commit>=<pull request> ..."""
import json
import subprocess
import sys

REPO = "/root/exp/qca9377-bt-hang/cache/bluez-upstream"
print("| commit | committed (UTC) | a CI pull request based on a master that has it | created (UTC) |")
print("|---|---|---|---|")
for pair in sys.argv[1:]:
    commit, pr = pair.split("=")
    info = json.loads(subprocess.run(["gh", "api", f"repos/bluez/bluez/pulls/{pr}"], capture_output=True, text=True,
                                     check=True).stdout)
    base, created = info["base"]["sha"], info["created_at"]
    inside = subprocess.run(["git", "-C", REPO, "merge-base", "--is-ancestor", commit, base]).returncode
    when = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%cd", "--date=format-local:%Y-%m-%d %H:%M",
                           commit], capture_output=True, text=True, check=True, env={"TZ": "UTC", "PATH": "/usr/bin:/bin"}
                          ).stdout.strip()
    verdict = f"#{pr} (base `{base[:12]}`)" if inside == 0 else f"NOT an ancestor of #{pr}'s base `{base[:12]}` (rc {inside})"
    print(f"| `{commit}` | {when} | {verdict} | {created.replace('T', ' ').replace('Z', '')[:16]} |")
