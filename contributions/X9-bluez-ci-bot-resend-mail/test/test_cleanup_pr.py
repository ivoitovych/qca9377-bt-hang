#!/usr/bin/env python3
"""Tests for cleanup_pr.py with fake GitHub, Patchwork and email objects.

They need no network and no token:

    python3 -m unittest discover -s tests
"""
import os
import smtplib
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

MISSING = object()
SID = "1223785"
EMAIL_CONFIG = {"default-to": "list@example.com", "user": "bot@example.com",
                "server": "smtp.example.com", "port": 587}


def changed(obj, changes):
    """A copy of the dict with the fields replaced, or removed (MISSING)."""
    obj = dict(obj)
    for field, value in changes.items():
        if value is MISSING:
            obj.pop(field, None)
        else:
            obj[field] = value
    return obj


class FakePatchwork:
    """Like Patchwork: the series lists its patches without their state.

    states      the state of each patch of a series, by series id; the
                series not named have default
    archived    the ids of the archived patches
    series      series id -> what get_series() returns instead, or the
                exception it raises
    fields      series id -> fields of the series to replace, or to remove
                (MISSING)
    entries     patch id -> fields of the patch's entry in the series to
                replace, or to remove (MISSING)
    patches     patch id -> what get_patch() returns instead, or the
                exception it raises. A dict without an id gets the id that
                was asked for: only a test of the id itself has a wrong one

    The patches of the series named in states are numbered from 101, 201,
    etc. in the order of the dict; those of the others from 1.
    """

    def __init__(self, default=("new",), states=None, archived=(),
                 series=None, fields=None, entries=None, patches=None):
        self.default = list(default)
        self.states = states or {}
        self.archived = archived
        self.series = series or {}
        self.fields = fields or {}
        self.entries = entries or {}
        self.patches = patches or {}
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
                     "name": f"patch {i}"}
            entries.append(changed(entry, self.entries.get(i, {})))
        series = {
            "id": int(sid),
            "name": "[BlueZ,1/%d] the series" % len(states),
            "submitter": {"email": "submitter@example.com"},
            "patches": entries,
        }
        return changed(series, self.fields.get(sid, {}))

    def get_patch(self, pid):
        self.requests.append(("patch", pid))
        if pid in self.patches:
            reply = self.patches[pid]
            if isinstance(reply, Exception):
                raise reply
            if isinstance(reply, dict) and "id" not in reply:
                reply = {"id": pid, **reply}
            return reply
        # The name is not the one of the series on purpose: the mail has
        # to take it from the series
        return {"id": pid, "name": f"reply {pid}",
                "state": self.state_of[pid],
                "archived": pid in self.archived}


class FakeGithub:
    def __init__(self, prs, fail_close=()):
        self.prs = prs
        self.fail_close = fail_close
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
        if pr.number in self.fail_close:
            raise RuntimeError("PATCH 502")
        self.closed.append(pr.number)


def make_pr(days, sid=SID, number=2935):
    prefix = f"[PW_SID:{sid}] " if sid else ""
    created = datetime.now(timezone.utc) - timedelta(days=days, hours=1)
    return SimpleNamespace(number=number, title=prefix + "the series",
                           html_url=f"https://example.com/pull/{number}",
                           user=SimpleNamespace(login="someone"),
                           created_at=created)


def patch(state="new", archived=False, **more):
    return {"name": "reply", "state": state, "archived": archived, **more}


class CleanupTest(unittest.TestCase):

    def run_cleanup(self, pw, *prs, email_config=EMAIL_CONFIG,
                    dry_run=False, email_token="token", compose_error=None,
                    real_email=False, fail_close=(), exit_code=(None, 0)):
        """Run the cleanup over the pull requests. Returns the fake GitHub
        and the emails sent. The run has to end without an error, unless
        another exit code is expected.

        The emails are composed by a fake EmailTool, or with real_email
        by the real one, which then hands them to a fake SMTP server."""
        sent = []

        class FakeEmail:
            def __init__(self, token=None, config=None):
                pass

            def set_receivers(self, receivers):
                self.receivers = receivers

            def compose(self, subject, body, headers):
                if compose_error:
                    raise compose_error
                self.mail = SimpleNamespace(subject=subject, body=body,
                                            headers=headers,
                                            receivers=self.receivers)

            def send(self):
                sent.append(self.mail)

        class FakeSMTP:
            def __init__(self, server, port):
                pass

            def sendmail(self, sender, receivers, message):
                sent.append(SimpleNamespace(receivers=receivers,
                                            raw=message))

            def ehlo(self):
                pass

            starttls = quit = ehlo

            def login(self, user, token):
                pass

        gh = FakeGithub(prs, fail_close)
        tool = cleanup_pr.EmailTool if real_email else FakeEmail
        code = None
        with mock.patch.multiple(
                cleanup_pr, pw=pw, dry_run=dry_run, email_token=email_token,
                email_config=email_config, EmailTool=tool), \
                mock.patch.object(smtplib, "SMTP", FakeSMTP):
            try:
                cleanup_pr.manage_pr(gh)
            except SystemExit as e:
                code = e.code
        self.assertIn(code, exit_code)
        return gh, sent

    def assertLeftAlone(self, pw, *prs, **how):
        gh, sent = self.run_cleanup(pw, *prs, **how)
        self.assertEqual((gh.closed, sent, gh.comments), ([], [], []))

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

    def test_no_patchwork(self):
        self.assertLeftAlone(None, make_pr(15))

    def test_series_cannot_be_read(self):
        pw = FakePatchwork(series={SID: RuntimeError("GET 502")})
        self.assertLeftAlone(pw, make_pr(15))

    def test_answer_is_not_a_series(self):
        for reply in (None, [], "", "Bad Gateway", 0, {}, {"name": "x"},
                      {"patches": None}, {"patches": {}}, {"patches": "x"},
                      {"id": int(SID), "patches": None},
                      {"id": int(SID), "patches": []},
                      {"id": int(SID), "patches": [None]},
                      {"id": int(SID), "patches": [{}]},
                      {"id": int(SID), "patches": ["x"]}):
            with self.subTest(reply=reply):
                pw = FakePatchwork(series={SID: reply})
                self.assertLeftAlone(pw, make_pr(15))

    def test_answer_for_another_series(self):
        for sid in (MISSING, None, 99, SID, float(SID), True):
            with self.subTest(id=sid):
                pw = FakePatchwork(["new"], fields={SID: {"id": sid}})
                self.assertLeftAlone(pw, make_pr(15))

    def test_patch_cannot_be_read(self):
        pw = FakePatchwork(["new"], patches={1: RuntimeError("GET 502")})
        self.assertLeftAlone(pw, make_pr(15))

    # One readable pending patch is not enough: as long as the state of
    # any patch of the series is unknown, nothing is closed and nothing is
    # sent. The unreadable patch is tried before and after a pending one.
    BAD_PATCHES = (
        RuntimeError("GET 502"), None, [], "", "new",
        {"archived": False},                            # no state
        {"state": "new"},                               # no archived
        patch(state=None), patch(state=""), patch(state=" "),
        patch(state=" new"), patch(state="new\n"),
        patch(state=1), patch(state=["new"]), patch(state=True),
        patch(archived=None), patch(archived="false"), patch(archived=0),
        patch(archived=1),
        # the answer is about another patch, or about none
        patch(id=99), patch(id="2"), patch(id=None), patch(id=2.5),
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
        # Left alone whether the patch counts as unknown or as not
        # pending: what this shows is that it does not count as pending
        for reply in self.BAD_PATCHES:
            with self.subTest(reply=reply):
                pw = FakePatchwork(["accepted", "accepted"],
                                   patches={2: reply})
                self.assertLeftAlone(pw, make_pr(15))

    def test_answer_with_the_id_as_a_boolean(self):
        # True == 1 in Python
        pw = FakePatchwork(["new", "new"], patches={1: patch(id=True)})
        self.assertLeftAlone(pw, make_pr(15))

    def test_entry_without_a_usable_id(self):
        for pid in (MISSING, None, "2", 2.0, True):
            with self.subTest(id=pid):
                pw = FakePatchwork(["new", "new"],
                                   entries={2: {"id": pid}})
                self.assertLeftAlone(pw, make_pr(15))
                # It is not even asked for
                self.assertEqual([r for r in pw.requests
                                  if r[0] == "patch"], [("patch", 1)])

    def test_pending_patch_without_a_name(self):
        for name in (MISSING, None, "", "  ", 7, ["patch"]):
            with self.subTest(name=name):
                pw = FakePatchwork(["new", "new"],
                                   entries={2: {"name": name}})
                self.assertLeftAlone(pw, make_pr(15))

    def test_name_of_a_patch_that_is_not_pending_is_not_needed(self):
        pw = FakePatchwork(["accepted", "new"], entries={1: {"name": 7}})
        gh, sent = self.run_cleanup(pw, make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(self.listed(sent[0]), ["   patch 2"])

    # What the mail needs is checked before the pull request is closed.
    # Patch 1 is applied here: its msgid is needed all the same.

    def test_series_without_what_the_mail_needs(self):
        for fields, entries in (
                ({"name": MISSING}, {}), ({"name": ""}, {}),
                ({"name": 7}, {}), ({"name": ["x"]}, {}),
                ({"submitter": MISSING}, {}), ({"submitter": None}, {}),
                ({"submitter": "someone"}, {}), ({"submitter": {}}, {}),
                ({"submitter": {"email": 7}}, {}),
                ({"submitter": {"email": ["a@example.com"]}}, {}),
                ({}, {1: {"msgid": MISSING}}), ({}, {1: {"msgid": None}}),
                ({}, {1: {"msgid": ""}}), ({}, {1: {"msgid": 7}}),
                ({"name": None}, {1: {"name": MISSING}}),
                ({"name": None}, {1: {"name": ""}})):
            with self.subTest(fields=fields, entries=entries):
                pw = FakePatchwork(["accepted", "new"],
                                   fields={SID: fields}, entries=entries)
                self.assertLeftAlone(pw, make_pr(15))

    def test_series_without_a_name_gets_the_one_of_its_first_patch(self):
        pw = FakePatchwork(["accepted", "new"], fields={SID: {"name": None}})
        gh, sent = self.run_cleanup(pw, make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(sent[0].subject, "RE: patch 1")
        self.assertIn("   Series:       patch 1\n", sent[0].body)

    def test_submitter_without_an_address_gets_no_copy(self):
        pw = FakePatchwork(["new"],
                           fields={SID: {"submitter": {"email": None}}})
        gh, sent = self.run_cleanup(pw, make_pr(15))
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(sent[0].receivers, ["list@example.com"])

    def test_without_an_email_configuration_the_mail_is_not_needed(self):
        pw = FakePatchwork(["new"], entries={1: {"msgid": MISSING}})
        gh, sent = self.run_cleanup(pw, make_pr(15), email_config=None)
        self.assertEqual((gh.closed, sent), ([2935], []))

    def test_dry_run(self):
        self.assertLeftAlone(FakePatchwork(["new"]), make_pr(15),
                             dry_run=True)

    def test_without_an_email_token_the_mail_is_composed_and_not_sent(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new"]), make_pr(15),
                                    email_token=None)
        self.assertEqual((gh.closed, sent), ([2935], []))
        pw = FakePatchwork(["new"], entries={1: {"msgid": MISSING}})
        self.assertLeftAlone(pw, make_pr(15), email_token=None)

    # The mail is composed whole before the pull request is closed, by
    # the EmailTool itself

    def test_mail_that_cannot_be_composed(self):
        self.assertLeftAlone(FakePatchwork(["new"]), make_pr(15),
                             compose_error=RuntimeError("bad header"))

    def test_pull_request_that_cannot_be_closed_gets_no_mail(self):
        gh, sent = self.run_cleanup(FakePatchwork(["new"]), make_pr(15),
                                    fail_close=(2935,), exit_code=(1,))
        self.assertEqual((gh.closed, sent), ([], []))

    def test_real_email_tool(self):
        gh, sent = self.run_cleanup(
            FakePatchwork(["accepted", "new"],
                          fields={SID: {"name": "[BlueZ] s\u00e9rie"}}),
            make_pr(15), real_email=True)
        self.assertEqual(gh.closed, [2935])
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0].receivers,
                         ["list@example.com", "submitter@example.com"])
        self.assertIn("\nIn-Reply-To: <1@example.com>\n", sent[0].raw)
        self.assertIn("\nReply-To: list@example.com\n", sent[0].raw)

    def test_real_email_tool_refuses_what_it_cannot_put_in_a_mail(self):
        # Text that passes as a name, a message id or an address, and that
        # the email library refuses: a second header smuggled into a
        # header
        more = "\nBcc: someone@example.com"
        for fields, entries in (
                ({"name": "the series" + more}, {}),
                ({"submitter": {"email": "a@example.com" + more}}, {}),
                ({}, {1: {"msgid": "<1@example.com>" + more}})):
            with self.subTest(fields=fields, entries=entries):
                pw = FakePatchwork(["accepted", "new"],
                                   fields={SID: fields}, entries=entries)
                self.assertLeftAlone(pw, make_pr(15), real_email=True)

    def test_refused_mail_does_not_stop_the_others(self):
        pw = FakePatchwork(
            states={"1": ["new"], "2": ["new"]},
            entries={101: {"msgid": "<x@example.com>\nBcc: a@example.com"}})
        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
                                    make_pr(15, "2", 2), real_email=True)
        self.assertEqual(gh.closed, [2])
        self.assertEqual(len(sent), 1)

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
