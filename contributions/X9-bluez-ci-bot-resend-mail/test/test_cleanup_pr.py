#!/usr/bin/env python3
"""Tests for cleanup_pr.py with fake GitHub, Patchwork and email objects.

They need no network and no token:

    python3 -m unittest discover -s tests
"""
import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cleanup_pr  # noqa: E402

SERIES_MAIL = '''This is an automated email and please do not reply to this email.

Dear Submitter,

This series was picked up by the CI more than 2 weeks ago and the pull
request created for it is still open.

   Series:       {title}
   Pull Request: {url}
   Created:      {created_at}

Patchwork still lists these patches of the series as new:

{pending}

The pull request has been closed and the CI takes no further action on
this series.

If these patches have not been applied and should still be considered,
they must be resent to the Linux Bluetooth mailing list
(linux-bluetooth@vger.kernel.org) so that the CI picks them up again.

---
Regards,
Linux Bluetooth
'''


class FakePatchwork:
    """Like Patchwork: the series lists its patches without their state."""

    def __init__(self, states, archived=(), fail_series=False, replies=None):
        self.states = states
        self.archived = archived
        self.fail_series = fail_series
        # patch id -> what get_patch() returns instead, or the exception
        # it raises
        self.replies = replies or {}
        self.requests = []

    def get_series(self, sid):
        self.requests.append(("series", sid))
        if self.fail_series:
            raise RuntimeError("GET 502")
        return {
            "id": int(sid),
            "name": "[BlueZ,1/%d] the series" % len(self.states),
            "submitter": {"email": "submitter@example.com"},
            "patches": [{"id": i, "msgid": f"<{i}@example.com>",
                         "name": f"patch {i}"}
                        for i in range(1, len(self.states) + 1)],
        }

    def get_patch(self, pid):
        self.requests.append(("patch", pid))
        if pid in self.replies:
            reply = self.replies[pid]
            if isinstance(reply, Exception):
                raise reply
            return reply
        return {"id": pid, "name": f"patch {pid}",
                "state": self.states[pid - 1],
                "archived": pid in self.archived}


class FakeGithub:
    def __init__(self, prs):
        self.prs = prs
        self.closed = []
        self.comments = []

    def get_prs(self, force=False):
        prs = type("Paginated", (list,), {})(self.prs)
        prs.totalCount = len(self.prs)
        return prs

    def pr_get_issue_comments(self, pr):
        return SimpleNamespace(totalCount=0, reversed=[])

    def pr_post_comment(self, pr, comment):
        self.comments.append((pr.number, comment))

    def pr_close(self, pr):
        self.closed.append(pr.number)


def make_pr(days, sid="1223785", number=2935):
    prefix = f"[PW_SID:{sid}] " if sid else ""
    created = datetime.now(timezone.utc) - timedelta(days=days, hours=1)
    return SimpleNamespace(number=number, title=prefix + "the series",
                           html_url=f"https://example.com/pull/{number}",
                           user=SimpleNamespace(login="someone"),
                           created_at=created)


class CleanupTest(unittest.TestCase):

    def run_cleanup(self, pw, *prs):
        """Run the cleanup over the pull requests. Returns the fake GitHub
        and the emails sent. The run has to end without an error."""
        sent = []

        class FakeEmail:
            def __init__(self, token=None, config=None):
                pass

            def set_receivers(self, receivers):
                self.receivers = receivers

            def compose(self, subject, body, headers):
                self.mail = SimpleNamespace(subject=subject, body=body,
                                            headers=headers,
                                            receivers=self.receivers)

            def send(self):
                sent.append(self.mail)

        gh = FakeGithub(prs)
        with mock.patch.multiple(
                cleanup_pr, pw=pw, dry_run=False, email_token="token",
                email_config={"default-to": "list@example.com"},
                EmailTool=FakeEmail):
            try:
                cleanup_pr.manage_pr(gh)
            except SystemExit as e:
                self.assertIn(e.code, (None, 0))
        return gh, sent

    def assertLeftAlone(self, pw, *prs):
        gh, sent = self.run_cleanup(pw, *prs)
        self.assertEqual((gh.closed, sent), ([], []))

    # A series with no pending patch is left to sync_patchwork

    def test_applied_series(self):
        self.assertLeftAlone(FakePatchwork(["accepted"]), make_pr(15))

    def test_applied_series_of_several_patches(self):
        self.assertLeftAlone(FakePatchwork(["accepted", "accepted"]),
                             make_pr(15))

    def test_superseded_series(self):
        self.assertLeftAlone(FakePatchwork(["superseded", "superseded"]),
                             make_pr(15))

    def test_series_in_other_states(self):
        self.assertLeftAlone(
            FakePatchwork(["under-review", "changes-requested", "rejected"]),
            make_pr(15))

    def test_archived_new_patch_is_not_pending(self):
        self.assertLeftAlone(FakePatchwork(["new"], archived=(1,)),
                             make_pr(15))

    def test_applied_series_does_not_stop_the_others(self):
        class Two(FakePatchwork):
            def get_series(self, sid):
                self.states = ["accepted"] if sid == "1" else ["new"]
                return super().get_series(sid)

        gh, sent = self.run_cleanup(Two([]), make_pr(15, "1", 1),
                                    make_pr(15, "2", 2))
        self.assertEqual(gh.closed, [2])
        self.assertEqual(len(sent), 1)

    # An unknown state waits for the next run

    def test_series_cannot_be_read(self):
        self.assertLeftAlone(FakePatchwork(["new"], fail_series=True),
                             make_pr(15))

    def test_patch_cannot_be_read(self):
        pw = FakePatchwork(["new"], replies={1: RuntimeError("GET 502")})
        self.assertLeftAlone(pw, make_pr(15))

    def test_last_patch_cannot_be_read(self):
        pw = FakePatchwork(["new", "new", "new"],
                           replies={3: RuntimeError("GET 502")})
        self.assertLeftAlone(pw, make_pr(15))

    def test_patch_is_none(self):
        self.assertLeftAlone(FakePatchwork(["new"], replies={1: None}),
                             make_pr(15))

    def test_patch_without_state(self):
        pw = FakePatchwork(["new"], replies={1: {"id": 1, "name": "patch 1",
                                                 "archived": False}})
        self.assertLeftAlone(pw, make_pr(15))

    def test_patch_without_archived(self):
        pw = FakePatchwork(["new"], replies={1: {"id": 1, "name": "patch 1",
                                                 "state": "new"}})
        self.assertLeftAlone(pw, make_pr(15))

    def test_patch_with_null_state(self):
        pw = FakePatchwork(["new"], replies={1: {"id": 1, "name": "patch 1",
                                                 "state": None,
                                                 "archived": False}})
        self.assertLeftAlone(pw, make_pr(15))

    def test_unknown_state_does_not_stop_the_others(self):
        class Two(FakePatchwork):
            def get_patch(self, pid):
                if self.requests[-1] == ("series", "1"):
                    self.requests.append(("patch", pid))
                    raise RuntimeError("GET 502")
                return super().get_patch(pid)

        gh, sent = self.run_cleanup(Two(["new"]), make_pr(15, "1", 1),
                                    make_pr(15, "2", 2))
        self.assertEqual(gh.closed, [2])
        self.assertEqual(len(sent), 1)

    # Pending patches: the pull request is closed and they are listed

    def test_pending_series(self):
        pr = make_pr(15)
        gh, sent = self.run_cleanup(FakePatchwork(["new", "new"]), pr)
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0].body, SERIES_MAIL.format(
            title="[BlueZ,1/2] the series", url=pr.html_url,
            created_at=pr.created_at, pending="   patch 1\n   patch 2"))
        self.assertEqual(sent[0].subject, "RE: [BlueZ,1/2] the series")
        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")
        self.assertEqual(sent[0].headers["References"], "<1@example.com>")
        self.assertEqual(sent[0].headers["Reply-To"], "list@example.com")
        self.assertEqual(sent[0].receivers,
                         ["list@example.com", "submitter@example.com"])

    def assertListsOnly(self, pw, pending):
        gh, sent = self.run_cleanup(pw, make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        listed = [line.strip() for line in sent[0].body.splitlines()
                  if line.startswith("   patch ")]
        self.assertEqual(listed, pending)
        self.assertNotIn("never", sent[0].body)
        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")

    def test_partly_applied_series(self):
        self.assertListsOnly(
            FakePatchwork(["accepted", "accepted", "new", "new"]),
            ["patch 3", "patch 4"])

    def test_partly_rejected_series(self):
        self.assertListsOnly(FakePatchwork(["rejected", "new"]), ["patch 2"])

    def test_partly_archived_series(self):
        self.assertListsOnly(FakePatchwork(["new", "new"], archived=(1,)),
                             ["patch 2"])

    # Not concerned

    def test_young_series_is_left_alone(self):
        pw = FakePatchwork(["new"])
        self.assertLeftAlone(pw, make_pr(14))
        self.assertEqual(pw.requests, [])

    def test_github_pull_request_is_closed_with_its_mail(self):
        pw = FakePatchwork(["new"])
        gh, sent = self.run_cleanup(pw, make_pr(15, sid=None))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertEqual(len(gh.comments), 1)
        self.assertIn("Pull Request #2935 was closed", sent[0].subject)
        self.assertEqual(pw.requests, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
