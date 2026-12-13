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

# The text of the mail, written out here on purpose: a change of the wording
# in cleanup_pr.py has to be made here as well.
SERIES_MAIL = '''This is an automated email and please do not reply to this email.

Dear Submitter,

This series was picked up by the CI more than 2 weeks ago and the pull
request created for it was still open.

   Series:       {title}
   Pull Request: {url}
   Created:      {created_at}

When the CI checked, patchwork listed the following as new:

{pending}

The pull request has been closed and the CI takes no further action on
this series.

If any of the above has not been applied and should still be considered,
it must be resent to the Linux Bluetooth mailing list
(linux-bluetooth@vger.kernel.org) so that the CI picks it up again.

---
Regards,
Linux Bluetooth
'''

OK = object()


class FakePatchwork:
    """Like Patchwork: the series lists its patches without their state.

    states      the state of each patch of a series, by series id; the
                series not named have default
    archived    the ids of the archived patches
    series      series id -> what get_series() returns instead, or the
                exception it raises
    patches     patch id -> what get_patch() returns instead, or the
                exception it raises
    names       patch id -> the name of the patch in the series instead of
                "patch <id>" (OK: the entry has no name at all)

    The patches of the series named in states are numbered from 101, 201,
    etc. in the order of the dict; those of the others from 1.
    """

    def __init__(self, default=("new",), states=None, archived=(),
                 series=None, patches=None, names=None):
        self.default = list(default)
        self.states = states or {}
        self.archived = archived
        self.series = series or {}
        self.patches = patches or {}
        self.names = names or {}
        self.state_of = {}
        self.requests = []

    def get_series(self, sid):
        self.requests.append(("series", sid))
        if sid in self.series:
            reply = self.series[sid]
            if isinstance(reply, Exception):
                raise reply
            return reply
        base = 0
        if sid in self.states:
            base = 100 * (list(self.states).index(sid) + 1)
        states = self.states.get(sid, self.default)
        entries = []
        for i, state in enumerate(states, base + 1):
            self.state_of[i] = state
            entry = {"id": i, "msgid": f"<{i}@example.com>",
                     "name": self.names.get(i, f"patch {i}")}
            if entry["name"] is OK:
                del entry["name"]
            entries.append(entry)
        return {
            "id": int(sid),
            "name": "[BlueZ,1/%d] the series" % len(states),
            "submitter": {"email": "submitter@example.com"},
            "patches": entries,
        }

    def get_patch(self, pid):
        self.requests.append(("patch", pid))
        if pid in self.patches:
            reply = self.patches[pid]
            if isinstance(reply, Exception):
                raise reply
            return reply
        # The name is not the one of the series on purpose: the mail has
        # to take it from the series
        return {"id": pid, "name": f"reply {pid}",
                "state": self.state_of[pid],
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


def patch(state="new", archived=False, **more):
    return {"id": 0, "name": "reply", "state": state, "archived": archived,
            **more}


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

    def listed(self, mail):
        """The lines between "... as new:" and the next empty line."""
        lines = mail.body.splitlines()
        start = next(n for n, line in enumerate(lines)
                     if line.endswith("as new:"))
        self.assertEqual(lines[start + 1], "")
        block = []
        for line in lines[start + 2:]:
            if not line:
                break
            block.append(line)
        return block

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
        pw = FakePatchwork(states={"1": ["accepted"], "2": ["new"]})
        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
                                    make_pr(15, "2", 2))
        self.assertEqual(gh.closed, [2])
        self.assertEqual(len(sent), 1)

    # An unknown state waits for the next run

    def test_series_cannot_be_read(self):
        pw = FakePatchwork(series={"1223785": RuntimeError("GET 502")})
        self.assertLeftAlone(pw, make_pr(15))

    def test_answer_is_not_a_series(self):
        for reply in (None, [], "", "Bad Gateway", 0, {}, {"name": "x"},
                      {"patches": None}, {"patches": {}}, {"patches": "x"},
                      {"patches": []}, {"patches": [None]},
                      {"patches": [{}]}, {"patches": ["x"]}):
            with self.subTest(reply=reply):
                pw = FakePatchwork(series={"1223785": reply})
                self.assertLeftAlone(pw, make_pr(15))

    def test_patch_cannot_be_read(self):
        pw = FakePatchwork(["new"], patches={1: RuntimeError("GET 502")})
        self.assertLeftAlone(pw, make_pr(15))

    # One readable pending patch is not enough: as long as the state of
    # any patch of the series is unknown, nothing is closed and nothing is
    # sent. The unreadable patch is tried before and after a pending one.
    BAD_PATCHES = (
        RuntimeError("GET 502"), None, [], "", "new",
        {"id": 2, "archived": False},                   # no state
        {"id": 2, "state": "new"},                      # no archived
        patch(state=None), patch(state=""), patch(state=" "),
        patch(state=1), patch(state=["new"]), patch(state=True),
        patch(archived=None), patch(archived="false"), patch(archived=0),
        patch(archived=1),
    )

    def test_unreadable_patch_after_a_pending_one(self):
        for reply in self.BAD_PATCHES:
            with self.subTest(reply=reply):
                pw = FakePatchwork(["new", "new"], patches={2: reply})
                self.assertLeftAlone(pw, make_pr(15))
                self.assertIn(("patch", 1), pw.requests)

    def test_unreadable_patch_before_a_pending_one(self):
        for reply in self.BAD_PATCHES:
            with self.subTest(reply=reply):
                pw = FakePatchwork(["new", "new"], patches={1: reply})
                self.assertLeftAlone(pw, make_pr(15))

    def test_unreadable_patch_in_an_applied_series(self):
        for reply in self.BAD_PATCHES:
            with self.subTest(reply=reply):
                pw = FakePatchwork(["accepted", "accepted"],
                                   patches={2: reply})
                self.assertLeftAlone(pw, make_pr(15))

    def test_pending_patch_without_a_name(self):
        for name in (OK, None, "", "  ", 7, ["patch"]):
            with self.subTest(name=name):
                pw = FakePatchwork(["new", "new"], names={2: name})
                self.assertLeftAlone(pw, make_pr(15))

    def test_name_of_a_patch_that_is_not_pending_is_not_needed(self):
        pw = FakePatchwork(["accepted", "new"], names={1: OK})
        gh, sent = self.run_cleanup(pw, make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(self.listed(sent[0]), ["   patch 2"])

    def test_unknown_state_does_not_stop_the_others(self):
        pw = FakePatchwork(states={"1": ["new"], "2": ["new"]},
                           patches={101: RuntimeError("GET 502")})
        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
                                    make_pr(15, "2", 2))
        self.assertEqual(gh.closed, [2])
        self.assertEqual(len(sent), 1)

    def test_unreadable_series_does_not_stop_the_others(self):
        pw = FakePatchwork(states={"2": ["new"]}, series={"1": []})
        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
                                    make_pr(15, "2", 2))
        self.assertEqual(gh.closed, [2])
        self.assertEqual(len(sent), 1)

    # Pending patches: the pull request is closed and they are listed

    def assertSeriesMail(self, mail, pr, title, pending):
        self.assertEqual(mail.body, SERIES_MAIL.format(
            title=title, url=pr.html_url, created_at=pr.created_at,
            pending=pending))
        self.assertEqual(mail.subject, "RE: " + title)
        self.assertEqual(mail.headers["In-Reply-To"], "<1@example.com>")
        self.assertEqual(mail.headers["References"], "<1@example.com>")
        self.assertEqual(mail.headers["Reply-To"], "list@example.com")
        self.assertEqual(mail.receivers,
                         ["list@example.com", "submitter@example.com"])

    def test_pending_series(self):
        pr = make_pr(15)
        gh, sent = self.run_cleanup(FakePatchwork(["new", "new"]), pr)
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertSeriesMail(sent[0], pr, "[BlueZ,1/2] the series",
                              "   patch 1\n   patch 2")

    def test_pending_series_of_one_patch(self):
        pr = make_pr(15)
        gh, sent = self.run_cleanup(FakePatchwork(["new"]), pr)
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertSeriesMail(sent[0], pr, "[BlueZ,1/1] the series",
                              "   patch 1")

    def assertListsOnly(self, pw, pending):
        gh, sent = self.run_cleanup(pw, make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertEqual(self.listed(sent[0]), pending)
        self.assertNotIn("never", sent[0].body)
        # In the thread of the series, also when patch 1 is not pending
        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")

    def test_series_with_some_patches_pending(self):
        self.assertListsOnly(
            FakePatchwork(["accepted", "accepted", "new", "new"]),
            ["   patch 3", "   patch 4"])

    def test_partly_rejected_series(self):
        self.assertListsOnly(FakePatchwork(["rejected", "new"]),
                             ["   patch 2"])

    def test_partly_archived_series(self):
        self.assertListsOnly(FakePatchwork(["new", "new"], archived=(1,)),
                             ["   patch 2"])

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
