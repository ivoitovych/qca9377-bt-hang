# Review request: the BlueZ CI bot asks submitters to resend a series that has been applied

**Everything needed is in this document:** the bot's current code, both commits, the pull request text and the test.
Nothing has been posted. Please say what you would change, and disagree where you see it differently; a verdict
without the reasons helps less.

**Target:** a pull request on `github.com/bluez/action-ci` (Python, BlueZ's CI tooling), branch `main`, base
`c7d077f185cd`.

## 1. How it was found

We sent a BlueZ patch on 2026-11-26. Checking the replies on 2026-12-12 showed two mails that contradict each other:
- 2026-12-11 16:40 UTC, patchwork's bot: applied to bluez.git as `766f9ec42a39`. BlueZ master has it, unchanged.
- 2026-12-12 08:23 UTC, the CI bot:

> This series was picked up by the CI more than 2 weeks ago and the pull request created for it is still open, which
> means the series was never applied to the tree. … If the change should still be considered, it must be resent to the
> Linux Bluetooth mailing list …

## 2. The cause

The bot makes a GitHub pull request for each patch series on the list, to run the CI. Two scripts close them later:
- **`sync_patchwork.py`** lists the series that still have a patch in state "new" and not archived. It closes every
  pull request whose series is not in that list, deletes its branch and sends no mail. This is the normal end of an
  applied series.
- **`cleanup_pr.py`** looks at the age. For a pull request made from a series it does this (current `main`):

```python
    if pw_sid:
        if days_created > 14:
            log_debug("PR from patchwork series is more than 2 weeks. Closing")
            series = get_series(pw_sid)
            pr_close(gh, pr)
            if series:
                send_archive_email(pr, series)
            else:
                # Without the series there is no message to reply to and
                # the generic notification doesn't apply to a PR created
                # by the CI itself.
                log_error(f"No series for SID {pw_sid}. Skip sending email")
        return
```

`get_series()` reads the series from patchwork. Its answer lists the patches **without their state**, and the script
does not ask for it.

Both repositories that use the bot (`bluez/bluez` and `bluez/bluetooth-next`) run the cleanup first and the sync after
it. Our case, in UTC:

| time | event |
|---|---|
| 12-10 17:38 | committed to BlueZ master |
| 12-11 16:29 | a workflow run starts |
| 12-11 16:40 | patchwork's notification: applied |
| 12-11 23:06 | the pull request is 15 full days old, so `days_created > 14` |
| 12-12 08:22 | the next run starts. The schedule says every 5 minutes; GitHub started 3 runs in 41 hours |
| 12-12 08:23 | the cleanup closes the pull request and sends the mail, before the sync |

The branch of the pull request was still there afterwards.

**How often:** 24 such mails reached the list from 2026-12-03 to 12-12. Ours is wholly wrong. One more is partly
wrong: pull request 2926, a series of four with patches 1 and 2 applied. The others were correct when they were sent.

## 3. The change

- **Commit 1** reads each patch's state, with the condition `sync_patchwork.py` uses ("new" and not archived).
  - None pending: it does nothing, and `sync_patchwork.py` closes the pull request.
  - State unreadable: it logs that and leaves the pull request for the next run. It does not raise, because the script
    would then exit 1, and in `bluez/bluez` that skips the sync step after it.
- **Commit 2** gives a partly applied series its own text, with the pending patches listed.
- **Unchanged:**
  - the mail for a series with all patches pending;
  - a series that cannot be read at all: closed without a mail;
  - pull requests opened by people.

**Considered and not done:** swapping the two steps in the workflows. It avoids our case, but needs changes in two
other repositories, and a partly applied series would still get the wrong mail.

**Known limit:** a patch that is in git while patchwork still says "new" gets the old mail. For ours that gap was up to
23 hours.

## 4. Tests

In the bot's own container image. GitHub and the mail server are faked in both.
- **Unit test, 11 cases, no network** (section 8):
  - `main` fails 7;
  - commit 1 fails 1, the partly applied series;
  - commit 2 passes all.
  - The four cases for unchanged behaviour pass on all three.
- **The two real series, read from patchwork.kernel.org:**
  - `main` produces the mail we received;
  - with the fix, ours gets no mail;
  - the series of pull request 2926 gets a mail listing its patches 3 and 4.
- **The replay: the whole bot against all 24 real series** (added 2026-12-12, after this request was first written).
  - **What runs:** the bot's own entry script, unmodified, with both steps in the workflow's order (cleanup, then
    the patchwork sync). It speaks HTTPS and SMTP to stand-ins for GitHub's API, patchwork and the mail server, in a
    container with no network.
  - **The data:** the 24 mails above, each with its pull request, series and patches (94). Each patch is put back
    into the state it had when its mail went out.
  - **The control:** the unmodified bot sends 24 mails, and all 24 equal the real ones in subject, recipients,
    `In-Reply-To` and text.
  - **With the change:**

    | pull request | original | commit 1 | commits 1 and 2 |
    |---|---|---|---|
    | 2935 (ours, applied) | "never applied" mail | no mail; closed by the sync, branch deleted | the same |
    | 2926 (2 of 4 applied) | "never applied" mail | "never applied" mail | a mail listing patches 3 and 4 |
    | the other 22 | "never applied" mail | identical mail | identical mail |

  - **Patchwork answering 502** for one series' patches: no mail for it, it stays open, the step exits 0, the other
    23 are handled as usual.
  - **Limits:** patchwork tells only today's state, so "the state at the mail" comes from the commit date (accepted)
    or the repost date (superseded). The stand-ins answer only what the bot asks today; an unknown request fails the
    run.
- **Not tested:** the bot on GitHub itself, with the real services.

## 5. Questions

1. **Verdict** for each commit and for the pull request text: submit, submit after changes, or do not submit.
2. **Is leaving an applied series to `sync_patchwork.py` right,** or should the cleanup close it itself?
3. **Is waiting for the next run right when a patch's state cannot be read?** If patchwork stays unreachable, the pull
   request stays open. A series that cannot be read at all is still closed without a mail, as today. Should both cases
   behave the same?
4. **Is "pending" = "new" and not archived the right rule?** Patchwork also has states such as "under review",
   "changes requested" or "RFC". The sync already treats those as finished; this change follows it.
5. **One pull request with two commits, or the first commit alone?**
6. **The new mail text** in commit 2: is it clear to a submitter, and is anything in it untrue for some state?
7. **The repository has no tests.** Offer the unit test, as the text does now, include it, or leave it out?
8. **The pull request text:** too long, too short, or anything a maintainer would not need?
9. **Is the replay a fair test?** What would you add to it, and does anything in its design make its result less
   convincing than it looks?
10. Anything else that is wrong or that you would do differently.

**Answer format, if it helps:** verdict per item, then findings, each with the place, what is wrong, and what you
propose.

## 6. The commits

### Commit 1

```diff
cleanup_pr: check the patch state before asking for a resend

A pull request created from a patchwork series is closed once it is older
than 2 weeks, and the submitter is told that the series was never applied
and must be resent. Only the age is checked, so this is also sent for a
series that has been applied:

  2026-12-10 17:38  applied to bluez.git as 766f9ec42a39
  2026-12-11 16:29  Sync workflow run
  2026-12-11 16:40  patchwork notification: applied
  2026-12-12 08:22  next Sync workflow run
  2026-12-12 08:23  #2935 closed, "the series was never applied to the tree"

sync_patchwork closes the pull request of a series that is not new anymore
and deletes its branch, but it runs after the cleanup. If the state changes
between two runs and the pull request gets older than 2 weeks meanwhile,
the cleanup handles it first. The branch is left behind as well.

Read the state of the patches first and leave the pull request to
sync_patchwork if none of them is pending. If the state cannot be read,
try again in the next run instead of sending a wrong message.

Link: https://github.com/bluez/bluez/pull/2935


diff --git a/cleanup_pr.py b/cleanup_pr.py
index b38a4d2..f0179ad 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -192,6 +192,24 @@ def get_series(pw_sid):
 
     return series
 
+def get_pending_patches(series):
+    """
+    Get the patches of the series that are still pending in patchwork, with
+    the same condition sync_patchwork uses to pick the new series. Returns
+    None if their state cannot be retrieved.
+
+    The patches listed in the series don't include the state, so each of
+    them has to be read.
+    """
+    try:
+        patches = [pw.get_patch(patch['id']) for patch in series['patches']]
+    except Exception as e:
+        log_error(f"Failed to get the patches of {series['id']}: {e}")
+        return None
+
+    return [patch for patch in patches
+            if patch['state'] == 'new' and not patch['archived']]
+
 def compose_archive_email(pr, series):
     """
     Compose the archive notification email. If the PR was created from a
@@ -345,8 +363,19 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
     # the mailing list. Only close them once they get too old.
     if pw_sid:
         if days_created > 14:
-            log_debug("PR from patchwork series is more than 2 weeks. Closing")
+            log_debug("PR from patchwork series is more than 2 weeks")
             series = get_series(pw_sid)
+            if series:
+                pending = get_pending_patches(series)
+                if pending is None:
+                    log_error(f"Unknown state of {pw_sid}. Try the next time")
+                    return
+                if not pending:
+                    # Applied, superseded, etc. sync_patchwork closes the PR
+                    # and deletes its branch, there is nothing to resend.
+                    log_info(f"No pending patch in {pw_sid}. Skip PR")
+                    return
+            log_debug("Closing PR")
             pr_close(gh, pr)
             if series:
                 send_archive_email(pr, series)
```

### Commit 2

```diff
cleanup_pr: list the pending patches of a partly applied series

If only some patches of a series are applied, its pull request stays open
for the remaining ones and is closed after 2 weeks with the message that
the series was never applied and must be resent, for example:

  https://github.com/bluez/bluez/pull/2926

  9de52c6b51c4 shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
  b0ffc6b92    unit/test-bap: Check that a broadcast sink PAC can be removed

were applied, the other 2 patches of the series were not.

List the patches that are still pending and ask to resend only those.


diff --git a/cleanup_pr.py b/cleanup_pr.py
index f0179ad..648018c 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -155,6 +155,34 @@ Regards,
 Linux Bluetooth
 '''
 
+ARCHIVE_PARTIAL_SERIES_EMAIL_MESSAGE = '''This is an automated email and please do not reply to this email.
+
+Dear Submitter,
+
+This series was picked up by the CI more than 2 weeks ago and the pull
+request created for it is still open, because some of its patches are
+still pending.
+
+   Series:       {title}
+   Pull Request: {url}
+   Created:      {created_at}
+
+Pending patches:
+
+{pending}
+
+The pull request has been closed and no further action is taken on this
+series.
+
+If the pending patches should still be considered, they must be resent to
+the Linux Bluetooth mailing list (linux-bluetooth@vger.kernel.org) so that
+they are picked up again.
+
+---
+Regards,
+Linux Bluetooth
+'''
+
 def get_archive_receivers(submitter=None):
     """
     Get the list of receivers for the archive notification.
@@ -210,11 +238,12 @@ def get_pending_patches(series):
     return [patch for patch in patches
             if patch['state'] == 'new' and not patch['archived']]
 
-def compose_archive_email(pr, series):
+def compose_archive_email(pr, series, pending=None):
     """
     Compose the archive notification email. If the PR was created from a
     patchwork series, the email is sent as a reply to the first patch of
-    the series so that it lands in the original thread.
+    the series so that it lands in the original thread. If only some of its
+    patches are pending, they are listed.
     """
     headers = {}
 
@@ -225,9 +254,18 @@ def compose_archive_email(pr, series):
         headers['References'] = patch_1['msgid']
 
         subject = f"RE: {series['name']}"
-        body = ARCHIVE_SERIES_EMAIL_MESSAGE.format(title=series['name'],
-                                                   url=pr.html_url,
-                                                   created_at=pr.created_at)
+        if pending and len(pending) < len(series['patches']):
+            names = "\n".join(f"   {patch['name']}" for patch in pending)
+            body = ARCHIVE_PARTIAL_SERIES_EMAIL_MESSAGE.format(
+                                                title=series['name'],
+                                                url=pr.html_url,
+                                                created_at=pr.created_at,
+                                                pending=names)
+        else:
+            body = ARCHIVE_SERIES_EMAIL_MESSAGE.format(
+                                                title=series['name'],
+                                                url=pr.html_url,
+                                                created_at=pr.created_at)
         submitter = series['submitter']['email']
     else:
         subject = ARCHIVE_EMAIL_SUBJECT.format(number=pr.number,
@@ -245,7 +283,7 @@ def compose_archive_email(pr, series):
 
     return subject, body, headers, submitter
 
-def send_archive_email(pr, series=None):
+def send_archive_email(pr, series=None, pending=None):
     """
     Send an email notification when the PR is archived(closed)
     """
@@ -253,7 +291,8 @@ def send_archive_email(pr, series=None):
         log_debug("No email configuration. Skip sending email")
         return
 
-    subject, body, headers, submitter = compose_archive_email(pr, series)
+    subject, body, headers, submitter = compose_archive_email(pr, series,
+                                                              pending)
 
     receivers = get_archive_receivers(submitter)
     if not receivers:
@@ -378,7 +417,7 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
             log_debug("Closing PR")
             pr_close(gh, pr)
             if series:
-                send_archive_email(pr, series)
+                send_archive_email(pr, series, pending)
             else:
                 # Without the series there is no message to reply to and
                 # the generic notification doesn't apply to a PR created
```

## 7. The pull request text

> **Title:** cleanup_pr: don't ask to resend a series that has been applied
>
> **Body:**
>
> I got this mail for a patch that had been applied two days earlier:
>
> > This series was picked up by the CI more than 2 weeks ago and the pull
> > request created for it is still open, which means the series was never
> > applied to the tree.
>
> The patch is bluez.git 766f9ec42a39, the pull request is bluez/bluez#2935.
>
> `cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of an applied series without a mail, but it runs after the cleanup. Here the state changed after the Sync run of 2026-12-11 16:29 UTC, the next run was on 2026-12-12 08:22 UTC, and the pull request got older than 2 weeks in between, so the cleanup handled it first.
>
> - The first commit reads the state of the patches. If none of them is pending, the pull request is left to `sync_patchwork.py`, which also deletes its branch.
> - The second commit is for a series that was applied partly, as in bluez/bluez#2926 (2 of 4 patches). The mail lists the patches that are still pending instead of saying that the series was never applied.
>
> The mail for a series with all its patches pending is unchanged.
>
> Tested by running the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server. The data is the 24 series that got this mail between 2026-12-03 and 2026-12-12, each patch in the state it had at that time:
>
> - unmodified, the action sends the same 24 mails as it did;
> - with these commits, 22 mails are identical, there is none for #2935, which `sync_patchwork.py` then closes and whose branch it deletes, and the mail for #2926 lists its patches 3 and 4;
> - if Patchwork returns an error for the patches of one series, that pull request is left for the next run and the others are handled as usual.
>
> It was not run on GitHub itself. I can share the replay setup, and I have a small unit test for `cleanup_pr.py` if you want tests in this repository.

## 8. The unit test

```python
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
```
