#!/usr/bin/env python3
"""What cleanup_pr.py would do today with two real series, read from patchwork.kernel.org (GET only).

GitHub and the mail are fakes: nothing is closed, posted or sent.
"""
import os
import sys

sys.path.insert(0, os.environ["ACTION_CI"])
sys.path.insert(0, "/test")

import cleanup_pr  # noqa: E402
from libs import Patchwork  # noqa: E402
from test_cleanup_pr import CleanupTest, make_pr  # noqa: E402

pw = Patchwork("https://patchwork.kernel.org", "Bluetooth")
for sid, number, what in (("1223785", 2935, "applied"), ("1222368", 2926, "2 of 4 patches applied")):
    gh, sent = CleanupTest().run_cleanup(pw, make_pr(15, sid, number))
    print(f"series {sid}, PR {number} ({what}): closed={gh.closed} mails={len(sent)}")
    for mail in sent:
        print("\n".join("    " + line for line in mail.body.splitlines()))
