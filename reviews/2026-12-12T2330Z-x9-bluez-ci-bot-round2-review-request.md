# Review request, round 2: the BlueZ CI bot asks submitters to resend a series that has been applied

**Everything needed is in this document:** the bot's current code, the three commits in full (the third is the unit
test), the pull request text, and the results. Nothing has been posted. Please say what you would change, and
disagree where you see it differently; a verdict without the reasons helps less.

**Target:** a pull request on `github.com/bluez/action-ci` (Python, BlueZ's CI tooling), branch `main`, base
`c7d077f185cd`.

## 1. The defect, briefly

We sent a BlueZ patch on 2026-11-26. It was applied on 2026-12-10 17:38 UTC as `766f9ec42a39`. On 2026-12-12 08:23
UTC the CI bot wrote:

> This series was picked up by the CI more than 2 weeks ago and the pull request created for it is still open, which
> means the series was never applied to the tree. … If the change should still be considered, it must be resent to the
> Linux Bluetooth mailing list …

The bot makes a GitHub pull request for each series on the list, to run the CI. Two scripts close them later:
- **`sync_patchwork.py`** closes every pull request whose series has no patch "new and not archived" in patchwork. It
  deletes the branch and sends no mail. This is the normal end of an applied series.
- **`cleanup_pr.py`** runs before it, and looks at the age only (current `main`):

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

The series answer from patchwork lists the patches without their state. In our case patchwork reported the patch
applied at 16:40 UTC on 12-11, just after one workflow run had started; the next run started 16 hours later, and the
pull request had passed 15 full days in between.

**How often:** 24 such mails reached the list from 2026-12-03 to 12-12. Ours is wholly wrong; one more is partly wrong
(pull request 2926: patches 1 and 2 of four applied).

## 2. What changed since round 1

Round 1 had two commits: read the patch state and skip a series with nothing pending; a second mail text for a partly
applied series. One reviewer answered: submit after changes. What was changed for it:

| Round 1 | Now | Why |
|---|---|---|
| A failed patch request waited for the next run; a bad answer (`None`, no `state`, a null state) raised or was read as "not pending" | Any answer that cannot be judged waits for the next run | A null state would have skipped the pull request on no evidence |
| A series that could not be read was closed without a mail, as on `main` | It waits for the next run too | An outage is not evidence about a series. The sync still closes the pull request of a series that is gone |
| Two mail texts; the old one still said "never applied to the tree" | One text. It says the pull request is old and lists the patches patchwork still has as new | The CI cannot know "never applied": patchwork lags behind git (23 hours for our patch) |
| The new text said "because some of its patches are still pending", "no further action is taken on this series", "must be resent" | "the CI takes no further action on this series"; "If these patches have not been applied and should still be considered, they must be resent … so that the CI picks them up again" | Each claim is now one the CI can make |
| Commit 2 was titled for a "partly applied" series | "report the patches still pending in patchwork" | The code acts on pending or not, whatever the other patches' states |
| A unit test offered, 11 cases | A third commit with 20 cases | Bad answers, a failure on the last patch, a failure that must not stop other pull requests, mixed states, the whole mail compared, a clean exit asserted in every case, module globals restored |
| Tested with fakes and two real series | The whole bot replayed on all 24 real series (section 4) | The unit test shows the cleanup step only |

## 3. The change, as it is now

- **Commit 1, the decision.** For a series pull request older than the limit:
  - nothing pending: do nothing; the sync closes it and deletes its branch;
  - the series or a patch cannot be read or judged: do nothing until the next run, and do not fail the step (in
    `bluez/bluez` a failed cleanup step would skip the sync);
  - something pending: close it and send the mail, as before.
- **Commit 2, the mail.** One text, with the pending patches listed.
- **Commit 3, the test.** `tests/test_cleanup_pr.py`, and four lines in the README on how to run it.
- **Unchanged:** the age limit; the recipients, subject and threading of the mail; pull requests opened by people.
- **Known limits:**
  - A patch read as "new" can be applied a moment later; the mail's wording no longer depends on that.
  - A pull request closed for age keeps its branch. That is so on `main` today (the branches of pull requests 2935 and
    2926 still exist), and this change does not touch it.

## 4. Tests

Everything of the bot's runs in its own container image.

- **Unit test, 20 cases, no network:** 18 fail on `main`; 4 fail after commit 1 (the four that check the mail's
  text); none after commit 2.
- **The replay: the whole bot against all 24 real series.**
  - **What runs:** the bot's own entry script, unmodified, with both steps in the workflow's order (cleanup, then the
    sync). It speaks HTTPS and SMTP to stand-ins for GitHub's API, patchwork and the mail server, in a container with
    no network.
  - **The data:** the 24 mails, each with its pull request, series and patches (94). Each patch is put back into the
    state it had when its mail went out.
  - **The control:** the unmodified bot sends 24 mails, and all 24 equal the real ones in subject, recipients,
    `In-Reply-To` and text.

  | pull request | `main` | commit 1 | all commits |
  |---|---|---|---|
  | 2935 (ours, applied) | "never applied" mail; closed by the cleanup, branch left | no mail; closed by the sync, branch deleted | the same |
  | 2926 (2 of 4 applied) | "never applied" mail | "never applied" mail | a mail listing patches 3 and 4 |
  | the other 22 (all new) | "never applied" mail | the same mail | a mail listing all their patches; same recipients and thread |

  - **Patchwork answering 502** for one series' patches, or for one series: no mail for it, it stays open, both steps
    exit 0, the other 23 are handled as usual. (`main` sends the false mail in the first case and closes the pull
    request without a mail in the second.)
  - **The sync makes no new pull request** for a series whose pull request was closed for age, on `main` and with the
    change.
  - **Limits:** patchwork tells only today's state, so "the state at the mail" comes from the commit date (accepted)
    or the repost date (superseded). The stand-ins answer only what the bot asks today; an unknown request fails the
    run.
- **Not tested:** the bot on GitHub itself, with the real services.

**The mail after the change**, for pull request 2926 in the replay (the replay moves each pull request's creation
time so that it is as old as it was when its mail went out; the real one was created 2026-11-25 22:47 UTC):

```
This is an automated email and please do not reply to this email.

Dear Submitter,

This series was picked up by the CI more than 2 weeks ago and the pull
request created for it is still open.

   Series:       [BlueZ,v4,1/4] shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
   Pull Request: https://github.com/bluez/bluez/pull/2926
   Created:      2026-11-27 19:49:11+00:00

Patchwork still lists these patches of the series as new:

   [BlueZ,v4,3/4] bap: Don't leak the io of a PA sync that failed
   [BlueZ,v4,4/4] bap: Close a pending PA or BIG sync when a sink session ends

The pull request has been closed and the CI takes no further action on
this series.

If these patches have not been applied and should still be considered,
they must be resent to the Linux Bluetooth mailing list
(linux-bluetooth@vger.kernel.org) so that the CI picks them up again.

---
Regards,
Linux Bluetooth
```

## 5. Questions

1. **Verdict** for each commit and for the pull request text: submit, submit after changes, or do not submit.
2. **Changing the maintainers' mail text for every series** (commit 2) goes further than the defect needs. Is it
   right to propose it in the same pull request, or would you keep the old text and only add the list?
3. **Is the new text true in every case** you can think of, and clear to a submitter? Note "these patches" when there
   is one.
4. **An unreadable series now waits** instead of being closed. Is that right, and is it right in this pull request?
   Is there a case where a pull request would now stay open for good?
5. **Judging an answer:** a state must be a string and `archived` a boolean, or the answer counts as unknown. Too
   strict, too loose, or right?
6. **The test as the repository's first:** is `tests/` with `unittest` and four README lines the right shape? Anything
   in it a maintainer would object to?
7. **Is the replay a fair test?** What would you add, and does anything in its design make its result less convincing
   than it looks?
8. **The pull request text:** too long, too short, anything a maintainer would not need or would miss?
9. Anything else that is wrong or that you would do differently.

**Answer format, if it helps:** verdict per item, then findings, each with the place, what is wrong, and what you
propose.

## 6. The commits

### Commit 1

```diff
cleanup_pr: check the patch state before closing a series PR

A pull request created from a patchwork series is closed once it is older
than 2 weeks, and the submitter is told that the series was never applied
and must be resent. Only the age is checked, so this is also sent for a
series that has been applied:

  2026-12-10 17:38  applied to bluez.git as 766f9ec42a39
  2026-12-11 16:29  Sync workflow run starts
  2026-12-11 16:40  patchwork notification: applied
  2026-12-12 08:22  next Sync workflow run starts
  2026-12-12 08:23  #2935 closed, "the series was never applied to the tree"

sync_patchwork closes the pull request of a series that has no new patch
anymore and deletes its branch, but it runs after the cleanup. If the
state changes between two runs and the pull request crosses the age limit
meanwhile, the cleanup handles it first. The branch is left behind as
well.

Read the state of the patches first, with the condition sync_patchwork
uses to pick the series, and leave the pull request to sync_patchwork if
none of them is pending.

If the series or the state of a patch cannot be read, do nothing and try
again in the next run: a failed request says nothing about the series.
This also covers the series itself, whose pull request was closed without
a mail in that case. sync_patchwork still closes the pull request of a
series that doesn't exist anymore.

Link: https://github.com/bluez/bluez/pull/2935


diff --git a/cleanup_pr.py b/cleanup_pr.py
index b38a4d2..a06400e 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -192,6 +192,34 @@ def get_series(pw_sid):
 
     return series
 
+def get_pending_patches(series):
+    """
+    Get the patches of the series that sync_patchwork still takes as new:
+    in the state 'new' and not archived. Returns None if the state of any
+    of them cannot be determined.
+
+    The patches listed in the series don't include the state, so each of
+    them has to be read.
+    """
+    pending = []
+    patch_id = None
+
+    try:
+        for entry in series['patches']:
+            patch_id = entry['id']
+            patch = pw.get_patch(patch_id)
+            state = patch['state']
+            archived = patch['archived']
+            if not isinstance(state, str) or not isinstance(archived, bool):
+                raise ValueError(f"state {state!r}, archived {archived!r}")
+            if state == 'new' and not archived:
+                pending.append(patch)
+    except Exception as e:
+        log_error(f"Failed to get the state of the patch {patch_id}: {e}")
+        return None
+
+    return pending
+
 def compose_archive_email(pr, series):
     """
     Compose the archive notification email. If the PR was created from a
@@ -345,16 +373,23 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
     # the mailing list. Only close them once they get too old.
     if pw_sid:
         if days_created > 14:
-            log_debug("PR from patchwork series is more than 2 weeks. Closing")
+            log_debug("PR from patchwork series is more than 2 weeks")
             series = get_series(pw_sid)
+            pending = get_pending_patches(series) if series else None
+            if pending is None:
+                # A failure to read patchwork says nothing about the
+                # series: don't close its PR and don't tell anything to
+                # the submitter.
+                log_error(f"Unknown state of SID {pw_sid}. Try the next time")
+                return
+            if not pending:
+                # Applied, superseded, etc. sync_patchwork closes the PR
+                # and deletes its branch, there is nothing to resend.
+                log_info(f"No pending patch in SID {pw_sid}. Skip PR")
+                return
+            log_debug("Closing PR")
             pr_close(gh, pr)
-            if series:
-                send_archive_email(pr, series)
-            else:
-                # Without the series there is no message to reply to and
-                # the generic notification doesn't apply to a PR created
-                # by the CI itself.
-                log_error(f"No series for SID {pw_sid}. Skip sending email")
+            send_archive_email(pr, series)
         return
 
     if days_created < 7:
```

### Commit 2

```diff
cleanup_pr: report the patches still pending in patchwork

The mail sent when the pull request of a series is closed says that the
series was never applied to the tree. The CI doesn't know that: it knows
that its pull request is old and what patchwork says about the patches.

A series can be applied partly, and its pull request then stays open for
the remaining patches until it is closed with that message, for example:

  https://github.com/bluez/bluez/pull/2926

  9de52c6b51c4 shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
  b0ffc6b92    unit/test-bap: Check that a broadcast sink PAC can be removed

were applied, the other 2 patches of the series were not. A patch can also
be applied and still be new in patchwork for a while.

List the patches that patchwork still has as new instead, and ask to
resend those if they have not been applied.


diff --git a/cleanup_pr.py b/cleanup_pr.py
index a06400e..291610e 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -136,19 +136,22 @@ ARCHIVE_SERIES_EMAIL_MESSAGE = '''This is an automated email and please do not r
 Dear Submitter,
 
 This series was picked up by the CI more than 2 weeks ago and the pull
-request created for it is still open, which means the series was never
-applied to the tree.
+request created for it is still open.
 
    Series:       {title}
    Pull Request: {url}
    Created:      {created_at}
 
-The pull request has been closed and no further action is taken on this
-series.
+Patchwork still lists these patches of the series as new:
 
-If the change should still be considered, it must be resent to the Linux
-Bluetooth mailing list (linux-bluetooth@vger.kernel.org) so that it is
-picked up again.
+{pending}
+
+The pull request has been closed and the CI takes no further action on
+this series.
+
+If these patches have not been applied and should still be considered,
+they must be resent to the Linux Bluetooth mailing list
+(linux-bluetooth@vger.kernel.org) so that the CI picks them up again.
 
 ---
 Regards,
@@ -220,24 +223,30 @@ def get_pending_patches(series):
 
     return pending
 
-def compose_archive_email(pr, series):
+def compose_archive_email(pr, series=None, pending=None):
     """
     Compose the archive notification email. If the PR was created from a
     patchwork series, the email is sent as a reply to the first patch of
-    the series so that it lands in the original thread.
+    the series so that it lands in the original thread, and it lists the
+    pending patches of the series, which are required in that case.
     """
     headers = {}
 
     if series:
+        if not pending:
+            raise ValueError("No pending patch to notify about")
+
         patch_1 = series['patches'][0]
         # Reply to the original submission instead of starting a new thread
         headers['In-Reply-To'] = patch_1['msgid']
         headers['References'] = patch_1['msgid']
 
         subject = f"RE: {series['name']}"
+        names = "\n".join(f"   {patch['name']}" for patch in pending)
         body = ARCHIVE_SERIES_EMAIL_MESSAGE.format(title=series['name'],
                                                    url=pr.html_url,
-                                                   created_at=pr.created_at)
+                                                   created_at=pr.created_at,
+                                                   pending=names)
         submitter = series['submitter']['email']
     else:
         subject = ARCHIVE_EMAIL_SUBJECT.format(number=pr.number,
@@ -255,7 +264,7 @@ def compose_archive_email(pr, series):
 
     return subject, body, headers, submitter
 
-def send_archive_email(pr, series=None):
+def send_archive_email(pr, series=None, pending=None):
     """
     Send an email notification when the PR is archived(closed)
     """
@@ -263,7 +272,8 @@ def send_archive_email(pr, series=None):
         log_debug("No email configuration. Skip sending email")
         return
 
-    subject, body, headers, submitter = compose_archive_email(pr, series)
+    subject, body, headers, submitter = compose_archive_email(pr, series,
+                                                              pending)
 
     receivers = get_archive_receivers(submitter)
     if not receivers:
@@ -389,7 +399,7 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
                 return
             log_debug("Closing PR")
             pr_close(gh, pr)
-            send_archive_email(pr, series)
+            send_archive_email(pr, series, pending)
         return
 
     if days_created < 7:
```

### Commit 3

```diff
tests: add tests for cleanup_pr

Run manage_pr() with fake GitHub, Patchwork and email objects and check
which pull requests are closed and which emails are sent, to whom and in
reply to what: for series with no, some and all patches pending, for
every way the state of a patch can fail to be read, and for the pull
requests that are not created from a series.

No network and no token is needed:

  python3 -m unittest discover -s tests


diff --git a/README.md b/README.md
index a693abc..0ff3c96 100644
--- a/README.md
+++ b/README.md
@@ -13,3 +13,10 @@ To run kernel CI locally for eg. PR 707, do:
     export IMG=$(docker build -q .)
     docker run --device /dev/kvm --volume $PWD/work:/work/base:O $IMG localci kernel bluez/bluetooth-next 707
     docker run --device /dev/kvm --volume $PWD/work:/work/base:O $IMG localci user bluez/bluez 2491
+
+## Tests
+
+The tests of the scripts use fake GitHub, Patchwork and email objects, and
+need no network and no token:
+
+    python3 -m unittest discover -s tests
diff --git a/tests/test_cleanup_pr.py b/tests/test_cleanup_pr.py
new file mode 100755
index 0000000..6a2e65d
--- /dev/null
+++ b/tests/test_cleanup_pr.py
@@ -0,0 +1,289 @@
+#!/usr/bin/env python3
+"""Tests for cleanup_pr.py with fake GitHub, Patchwork and email objects.
+
+They need no network and no token:
+
+    python3 -m unittest discover -s tests
+"""
+import os
+import sys
+import unittest
+from datetime import datetime, timedelta, timezone
+from types import SimpleNamespace
+from unittest import mock
+
+sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
+
+import cleanup_pr  # noqa: E402
+
+SERIES_MAIL = '''This is an automated email and please do not reply to this email.
+
+Dear Submitter,
+
+This series was picked up by the CI more than 2 weeks ago and the pull
+request created for it is still open.
+
+   Series:       {title}
+   Pull Request: {url}
+   Created:      {created_at}
+
+Patchwork still lists these patches of the series as new:
+
+{pending}
+
+The pull request has been closed and the CI takes no further action on
+this series.
+
+If these patches have not been applied and should still be considered,
+they must be resent to the Linux Bluetooth mailing list
+(linux-bluetooth@vger.kernel.org) so that the CI picks them up again.
+
+---
+Regards,
+Linux Bluetooth
+'''
+
+
+class FakePatchwork:
+    """Like Patchwork: the series lists its patches without their state."""
+
+    def __init__(self, states, archived=(), fail_series=False, replies=None):
+        self.states = states
+        self.archived = archived
+        self.fail_series = fail_series
+        # patch id -> what get_patch() returns instead, or the exception
+        # it raises
+        self.replies = replies or {}
+        self.requests = []
+
+    def get_series(self, sid):
+        self.requests.append(("series", sid))
+        if self.fail_series:
+            raise RuntimeError("GET 502")
+        return {
+            "id": int(sid),
+            "name": "[BlueZ,1/%d] the series" % len(self.states),
+            "submitter": {"email": "submitter@example.com"},
+            "patches": [{"id": i, "msgid": f"<{i}@example.com>",
+                         "name": f"patch {i}"}
+                        for i in range(1, len(self.states) + 1)],
+        }
+
+    def get_patch(self, pid):
+        self.requests.append(("patch", pid))
+        if pid in self.replies:
+            reply = self.replies[pid]
+            if isinstance(reply, Exception):
+                raise reply
+            return reply
+        return {"id": pid, "name": f"patch {pid}",
+                "state": self.states[pid - 1],
+                "archived": pid in self.archived}
+
+
+class FakeGithub:
+    def __init__(self, prs):
+        self.prs = prs
+        self.closed = []
+        self.comments = []
+
+    def get_prs(self, force=False):
+        prs = type("Paginated", (list,), {})(self.prs)
+        prs.totalCount = len(self.prs)
+        return prs
+
+    def pr_get_issue_comments(self, pr):
+        return SimpleNamespace(totalCount=0, reversed=[])
+
+    def pr_post_comment(self, pr, comment):
+        self.comments.append((pr.number, comment))
+
+    def pr_close(self, pr):
+        self.closed.append(pr.number)
+
+
+def make_pr(days, sid="1223785", number=2935):
+    prefix = f"[PW_SID:{sid}] " if sid else ""
+    created = datetime.now(timezone.utc) - timedelta(days=days, hours=1)
+    return SimpleNamespace(number=number, title=prefix + "the series",
+                           html_url=f"https://example.com/pull/{number}",
+                           user=SimpleNamespace(login="someone"),
+                           created_at=created)
+
+
+class CleanupTest(unittest.TestCase):
+
+    def run_cleanup(self, pw, *prs):
+        """Run the cleanup over the pull requests. Returns the fake GitHub
+        and the emails sent. The run has to end without an error."""
+        sent = []
+
+        class FakeEmail:
+            def __init__(self, token=None, config=None):
+                pass
+
+            def set_receivers(self, receivers):
+                self.receivers = receivers
+
+            def compose(self, subject, body, headers):
+                self.mail = SimpleNamespace(subject=subject, body=body,
+                                            headers=headers,
+                                            receivers=self.receivers)
+
+            def send(self):
+                sent.append(self.mail)
+
+        gh = FakeGithub(prs)
+        with mock.patch.multiple(
+                cleanup_pr, pw=pw, dry_run=False, email_token="token",
+                email_config={"default-to": "list@example.com"},
+                EmailTool=FakeEmail):
+            try:
+                cleanup_pr.manage_pr(gh)
+            except SystemExit as e:
+                self.assertIn(e.code, (None, 0))
+        return gh, sent
+
+    def assertLeftAlone(self, pw, *prs):
+        gh, sent = self.run_cleanup(pw, *prs)
+        self.assertEqual((gh.closed, sent), ([], []))
+
+    # A series with no pending patch is left to sync_patchwork
+
+    def test_applied_series(self):
+        self.assertLeftAlone(FakePatchwork(["accepted"]), make_pr(15))
+
+    def test_applied_series_of_several_patches(self):
+        self.assertLeftAlone(FakePatchwork(["accepted", "accepted"]),
+                             make_pr(15))
+
+    def test_superseded_series(self):
+        self.assertLeftAlone(FakePatchwork(["superseded", "superseded"]),
+                             make_pr(15))
+
+    def test_series_in_other_states(self):
+        self.assertLeftAlone(
+            FakePatchwork(["under-review", "changes-requested", "rejected"]),
+            make_pr(15))
+
+    def test_archived_new_patch_is_not_pending(self):
+        self.assertLeftAlone(FakePatchwork(["new"], archived=(1,)),
+                             make_pr(15))
+
+    def test_applied_series_does_not_stop_the_others(self):
+        class Two(FakePatchwork):
+            def get_series(self, sid):
+                self.states = ["accepted"] if sid == "1" else ["new"]
+                return super().get_series(sid)
+
+        gh, sent = self.run_cleanup(Two([]), make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    # An unknown state waits for the next run
+
+    def test_series_cannot_be_read(self):
+        self.assertLeftAlone(FakePatchwork(["new"], fail_series=True),
+                             make_pr(15))
+
+    def test_patch_cannot_be_read(self):
+        pw = FakePatchwork(["new"], replies={1: RuntimeError("GET 502")})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_last_patch_cannot_be_read(self):
+        pw = FakePatchwork(["new", "new", "new"],
+                           replies={3: RuntimeError("GET 502")})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_patch_is_none(self):
+        self.assertLeftAlone(FakePatchwork(["new"], replies={1: None}),
+                             make_pr(15))
+
+    def test_patch_without_state(self):
+        pw = FakePatchwork(["new"], replies={1: {"id": 1, "name": "patch 1",
+                                                 "archived": False}})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_patch_without_archived(self):
+        pw = FakePatchwork(["new"], replies={1: {"id": 1, "name": "patch 1",
+                                                 "state": "new"}})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_patch_with_null_state(self):
+        pw = FakePatchwork(["new"], replies={1: {"id": 1, "name": "patch 1",
+                                                 "state": None,
+                                                 "archived": False}})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_unknown_state_does_not_stop_the_others(self):
+        class Two(FakePatchwork):
+            def get_patch(self, pid):
+                if self.requests[-1] == ("series", "1"):
+                    self.requests.append(("patch", pid))
+                    raise RuntimeError("GET 502")
+                return super().get_patch(pid)
+
+        gh, sent = self.run_cleanup(Two(["new"]), make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    # Pending patches: the pull request is closed and they are listed
+
+    def test_pending_series(self):
+        pr = make_pr(15)
+        gh, sent = self.run_cleanup(FakePatchwork(["new", "new"]), pr)
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertEqual(sent[0].body, SERIES_MAIL.format(
+            title="[BlueZ,1/2] the series", url=pr.html_url,
+            created_at=pr.created_at, pending="   patch 1\n   patch 2"))
+        self.assertEqual(sent[0].subject, "RE: [BlueZ,1/2] the series")
+        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")
+        self.assertEqual(sent[0].headers["References"], "<1@example.com>")
+        self.assertEqual(sent[0].headers["Reply-To"], "list@example.com")
+        self.assertEqual(sent[0].receivers,
+                         ["list@example.com", "submitter@example.com"])
+
+    def assertListsOnly(self, pw, pending):
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        listed = [line.strip() for line in sent[0].body.splitlines()
+                  if line.startswith("   patch ")]
+        self.assertEqual(listed, pending)
+        self.assertNotIn("never", sent[0].body)
+        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")
+
+    def test_partly_applied_series(self):
+        self.assertListsOnly(
+            FakePatchwork(["accepted", "accepted", "new", "new"]),
+            ["patch 3", "patch 4"])
+
+    def test_partly_rejected_series(self):
+        self.assertListsOnly(FakePatchwork(["rejected", "new"]), ["patch 2"])
+
+    def test_partly_archived_series(self):
+        self.assertListsOnly(FakePatchwork(["new", "new"], archived=(1,)),
+                             ["patch 2"])
+
+    # Not concerned
+
+    def test_young_series_is_left_alone(self):
+        pw = FakePatchwork(["new"])
+        self.assertLeftAlone(pw, make_pr(14))
+        self.assertEqual(pw.requests, [])
+
+    def test_github_pull_request_is_closed_with_its_mail(self):
+        pw = FakePatchwork(["new"])
+        gh, sent = self.run_cleanup(pw, make_pr(15, sid=None))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertEqual(len(gh.comments), 1)
+        self.assertIn("Pull Request #2935 was closed", sent[0].subject)
+        self.assertEqual(pw.requests, [])
+
+
+if __name__ == "__main__":
+    unittest.main(verbosity=2)
```

## 7. The pull request text

> **Title:** cleanup_pr: don't ask to resend a series that has been applied
>
> **Body:**
>
> On 2026-12-12 08:23 UTC I got this mail for a patch that was applied to bluez.git on 2026-12-10 17:38 UTC as 766f9ec42a39:
>
> > This series was picked up by the CI more than 2 weeks ago and the pull
> > request created for it is still open, which means the series was never
> > applied to the tree.
>
> The pull request is bluez/bluez#2935.
>
> `cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of a series that has no new patch anymore, without a mail, but it runs after the cleanup. Here patchwork reported the patch as applied at 16:40 UTC on 2026-12-11, after the Sync run that started at 16:29. The next run started at 08:22 the next day, and the pull request crossed the age limit in between, so the cleanup handled it first.
>
> - The first commit reads the state of the patches, with the condition `sync_patchwork.py` uses. If none is pending, the pull request is left to `sync_patchwork.py`, which also deletes its branch. If the series or a patch cannot be read, nothing is done until the next run. This changes one existing case: a series that could not be read had its pull request closed without a mail.
> - The second commit changes the mail. It no longer says that the series was never applied, which the CI cannot know. It lists the patches that patchwork still has as new. This also covers a series that was applied partly, as in bluez/bluez#2926 (2 of 4 patches).
> - The third commit adds unit tests for `cleanup_pr.py` with fake GitHub, Patchwork and email objects. Drop it if you don't want tests in this repository.
>
> Pull requests opened by people are handled as before.
>
> Besides the unit tests, I ran the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server. The data is the 24 series that got this mail between 2026-12-03 and 2026-12-12, each patch in the state it had at that time:
>
> - unmodified, the action sends the same 24 mails as it did;
> - with these commits there is no mail for #2935, which `sync_patchwork.py` then closes; the other 23 mails go to the same recipients in the same threads and list the patches that were new, for #2926 its patches 3 and 4;
> - if Patchwork returns an error for a series or for one of its patches, that pull request is left for the next run and the others are handled as usual.
>
> It was not run on GitHub itself. I can share the replay setup.
