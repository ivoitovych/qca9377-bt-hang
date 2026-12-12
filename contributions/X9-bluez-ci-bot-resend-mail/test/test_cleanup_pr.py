#!/usr/bin/env python3
"""cleanup_pr.py against fake GitHub, Patchwork and mail objects. No network.

Run from the root of an action-ci checkout: python3 test_cleanup_pr.py
"""
import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

sys.path.insert(0, os.environ.get("ACTION_CI", os.getcwd()))

import cleanup_pr  # noqa: E402

NEVER = "never\napplied to the tree"


class FakePatchwork:
    """Like Patchwork: the series lists its patches without their state."""

    def __init__(self, states, archived=(), fail_series=False, fail_patch=False):
        self.states = states
        self.archived = archived
        self.fail_series = fail_series
        self.fail_patch = fail_patch

    def get_series(self, sid):
        if self.fail_series:
            raise RuntimeError("GET 502")
        return {
            "id": int(sid),
            "name": "[BlueZ,1/%d] the series" % len(self.states),
            "submitter": {"email": "submitter@example.com"},
            "patches": [{"id": i, "msgid": f"<{i}@example.com>", "name": f"patch {i}"}
                        for i in range(1, len(self.states) + 1)],
        }

    def get_patch(self, pid):
        if self.fail_patch:
            raise RuntimeError("GET 502")
        return {"id": pid, "name": f"patch {pid}", "state": self.states[pid - 1],
                "archived": pid in self.archived}


class FakeGithub:
    def __init__(self, prs):
        self.prs = prs
        self.closed = []
        self.comments = []

    def get_prs(self, force=False):
        prs = list(self.prs)
        result = type("Paginated", (list,), {})(prs)
        result.totalCount = len(prs)
        return result

    def pr_get_issue_comments(self, pr):
        return SimpleNamespace(totalCount=0, reversed=[])

    def pr_post_comment(self, pr, comment):
        self.comments.append((pr.number, comment))

    def pr_close(self, pr):
        self.closed.append(pr.number)


def make_pr(days, sid="1223785", number=2935):
    prefix = f"[PW_SID:{sid}] " if sid else ""
    return SimpleNamespace(number=number, title=prefix + "the series",
                           html_url=f"https://example.com/pull/{number}",
                           user=SimpleNamespace(login="someone"),
                           created_at=datetime.now(timezone.utc) - timedelta(days=days, hours=1))


class CleanupTest(unittest.TestCase):
    def run_cleanup(self, pw, *prs):
        sent = []

        class FakeEmail:
            def __init__(self, token=None, config=None):
                pass

            def set_receivers(self, receivers):
                self.receivers = receivers

            def compose(self, subject, body, headers):
                self.mail = SimpleNamespace(subject=subject, body=body, headers=headers,
                                            receivers=self.receivers)

            def send(self):
                sent.append(self.mail)

        cleanup_pr.pw = pw
        cleanup_pr.dry_run = False
        cleanup_pr.email_token = "token"
        cleanup_pr.email_config = {"default-to": "list@example.com"}
        cleanup_pr.EmailTool = FakeEmail
        gh = FakeGithub(prs)
        self.exit = 0
        try:
            cleanup_pr.manage_pr(gh)
        except SystemExit as e:
            self.exit = e.code
        return gh, sent

    # commit 1
    def test_applied_series_gets_no_mail(self):
        gh, sent = self.run_cleanup(FakePatchwork(["accepted"]), make_pr(15))
        self.assertEqual(sent, [])
        self.assertEqual(gh.closed, [], "left to sync_patchwork")

    def test_all_applied_of_several(self):
        gh, sent = self.run_cleanup(FakePatchwork(["accepted", "accepted"]), make_pr(15))
        self.assertEqual((gh.closed, sent), ([], []))

    def test_superseded_series_gets_no_mail(self):
        gh, sent = self.run_cleanup(FakePatchwork(["superseded", "superseded"]), make_pr(15))
        self.assertEqual((gh.closed, sent), ([], []))

    def test_archived_new_patch_is_not_pending(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new"], archived=(1,)), make_pr(15))
        self.assertEqual((gh.closed, sent), ([], []))

    def test_unknown_patch_state_waits_for_the_next_run(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new"], fail_patch=True), make_pr(15))
        self.assertEqual((gh.closed, sent), ([], []))
        self.assertEqual(self.exit, 0, "a failed step would skip sync_patchwork")

    def test_one_applied_does_not_stop_the_others(self):
        class Two(FakePatchwork):
            def get_series(self, sid):
                self.states = ["accepted"] if sid == "1" else ["new"]
                return super().get_series(sid)

        gh, sent = self.run_cleanup(Two([]), make_pr(15, "1", 1), make_pr(15, "2", 2))
        self.assertEqual(gh.closed, [2])
        self.assertEqual(len(sent), 1)

    # commit 2
    def test_partly_applied_series_lists_the_pending_patches(self):
        pw = FakePatchwork(["accepted", "accepted", "new", "new"])
        gh, sent = self.run_cleanup(pw, make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertNotIn(NEVER, sent[0].body)
        self.assertIn("   patch 3\n   patch 4\n", sent[0].body)
        self.assertNotIn("patch 1", sent[0].body)
        self.assertNotIn("patch 2", sent[0].body)
        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")

    # unchanged behaviour
    def test_pending_series_is_closed_with_the_same_mail(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new", "new"]), make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertIn(NEVER, sent[0].body)
        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")
        self.assertEqual(sent[0].receivers, ["list@example.com", "submitter@example.com"])

    def test_young_series_is_left_alone(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new"]), make_pr(14))
        self.assertEqual((gh.closed, sent), ([], []))

    def test_unreadable_series_is_closed_without_mail(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new"], fail_series=True), make_pr(15))
        self.assertEqual((gh.closed, sent), ([2935], []))

    def test_github_pull_request_is_closed_with_its_mail(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new"]), make_pr(15, sid=None))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertEqual(len(gh.comments), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
