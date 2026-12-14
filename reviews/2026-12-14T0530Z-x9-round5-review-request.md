# X9, the BlueZ CI bot: round-5 review request. Two pull requests as a pair: A, and B as a draft

**Self-contained:** the defect, what changed since round 4, both patch sets in full, their tests and results,
and both pull request texts are on this page. Nothing is posted upstream; the project's owner opens the pull
requests after the review rounds.

*Second issue of this request, 2026-12-14. The first covered pull request A alone and is superseded by this one.
Sections 1 and 3, the replay's report and A's commits are as in the first issue; one sentence of A's text changed
(section 2).*

**Where round 4 left it** (`reviews/2026-12-14T0500Z-x9-round4-findings-and-checks.md`). Six answers:
- **A, the mail fix:** four would have submitted it as it stood; two asked for one correction first. That
  correction is made, and it is a change of code.
- **B, the sync fix:** all six advised not to send it now and to offer it in A's text.

**The owner's direction after reading them.** B is not kept back behind an offer: finished work that has to be
asked for costs the maintainer a round trip, and he may not get a quick answer from us. B is opened as a **draft
pull request, in pair with A.** A draft shows the work and does not ask for a merge; the maintainer can read it,
comment on it, ask for changes, or mark it ready himself. Each text names the other by its title, so neither needs
an edit after it is opened.

**What this round asks:** whether A's one code change is right; whether B's text is right for a draft; and whether
anything in the pair would make a maintainer's work harder. Disagreement with that direction is welcome too,
with its reason: the reviewers' advice of round 4 was weighed, and section 4 says what was kept from it.

Upstream: `github.com/bluez/action-ci`, branch `main`, base `c7d077f185cd` (2026-11-12). The bot is a GitHub
Action; `bluez/bluez` and `bluez/bluetooth-next` run it from `main` on a schedule, so a merge is live at the next
run.

## 1. The defect, in short

The bot mirrors each patch series from patchwork as a pull request, to run the CI on it. `bluez/bluez`'s workflow
runs two of its steps in this order:

1. **`cleanup` (`cleanup_pr.py`).** A pull request made from a series is closed once it is over 14 days old, and
   the submitter is mailed that "the series was never applied to the tree" and "must be resent". Only the age is
   read.
2. **`patchwork` (`sync_patchwork.py`).** It asks patchwork for the patches that are new and not archived, makes
   pull requests for their series, and closes every other series' pull request, deleting its branch, with no mail.

Two ways lead to a false mail:
- **The state changes between two runs** and the pull request passes the age limit before the next one. That
  happened to a patch of ours: patchwork reported it as applied on 2026-12-11 at 16:40 UTC, the run before had
  started at 16:29, the next one started at 08:22 the next day and mailed "never applied".
- **A patch that patchwork has as new is in the tree.** Of the 24 such mails from 2026-12-03 to 12-12, at least
  seven were about series whose changes, in whole or in part, were public in the tree before the mail; only ours
  had no patch listed as new (`contributions/X9-bluez-ci-bot-resend-mail/test/tree-comparison-20261213.md`).

## 2. What changed since round 4

| | Round 4 | Now |
|---|---|---|
| Composing the mail | The mail's fields were checked before the close (`compose_archive_email()`), and its result thrown away. The message itself was built after the close, by the bot's `EmailTool`, which serializes it. Text that the email library refuses in a header, such as a second header smuggled into a series name, a message id or an address, raised there: the pull request closed, no mail, the step failed | `prepare_archive_email()` composes the whole message, once, before the close, and returns it; `send_archive_email()` sends that message after the close. If the message cannot be composed, the pull request is left alone in that run and the step goes on |
| Pull requests opened by people | — | Unchanged in behaviour: their mail is composed after the close, as before (`send_archive_email(pr, prepare_archive_email(pr))`) |
| The patch id in a series' entry | Only the id in the answer was checked | The entry's id must be a number before the patch is asked for |
| Tests | 32 test methods | 38. New: the real `EmailTool` with a fake SMTP server (a normal mail; three refused headers; a refused mail does not stop the next pull request); a mail that cannot be composed; a close that fails sends no mail; an email configuration without a token |
| Variants with one check removed or one decision changed | 12, all failing the tests | 14, all failing. New: the mail composed after the close; only the fields checked before the close (the round-4 code); no check of the entry's id |
| The pull request text | See finding 6 of the round-4 page | "when that cleanup runs"; a failed read is logged and does not fail the step; "It happened repeatedly in the ten days I looked at"; every pull request named `bluez/bluez#…`; `strcmp`/`strcasecmp` named; the offer reads "a separate proposal" |
| Commit 1's message | "#2935" | "bluez/bluez#2935" |
| A's text on the sync's limit | "I have a fix for that path with tests … can send it if you want it" | "The fix for that path changes when pull requests are closed, so it is not in this pull request: I am opening it as a separate draft" with B's title |
| **B: how it goes upstream** | Held; offered in A's text | A draft pull request, opened in pair with A |
| B's code | — | Unchanged (the tree of its last commit is the same as in round 4) |
| B's commit 1, the message | It said that a string id in a patch's series reference, and a patch without an id, drop a series from the result | It names what does: a patch without its series when no other new patch names that series; a series answered with another id or with its id as a string. The other checks are said to be there because such an answer is not what patchwork sends |
| B's text | Began with the defect; offered "or stop this pull request at commit 2" | Begins with "Why a draft": the change of behaviour, the decision left to the maintainer, and that the state was not seen in production. The offer is to add a confirmation of each closure or to cut it down to commit 1. It says that the dry run closes too |
| The evidence | "Public no later than" used the base GitHub reports for a pull request | It uses the parent of the pull request's first commit; the two differ for two of the four pull requests used. Every conclusion stands |

**Not done, with the reason:** a test for a character that cannot be encoded (one reviewer saw it raise; in the
bot's own image it does not, so the outcome depends on the Python version); refusing a patch id that occurs twice
in a series (optional, and not a case anyone has seen); another title.

## 3. Pull request A as it is now

Branch `cleanup-pr-check-patch-state`, three commits on `c7d077f185cd`. The full commits are in section 7.

**The decision** (`update_pull_request()`, for a series pull request over 14 days old):

| What patchwork answers | What the bot does |
|---|---|
| The series or a patch cannot be read; or the answer is not what patchwork sends, or is about another series or patch; or patchwork is not set up | Nothing. Logged as an error; the cleanup step goes on and does not fail |
| No patch is new and not archived | Nothing, and no mail. Left to the sync step's cleanup, which closes it and deletes its branch when that cleanup runs |
| Some patch is new and not archived, but the mail cannot be composed from what patchwork sent (a pending patch without a name; no message id of the first patch; no name of the series and none of its first patch; no submitter; text the email library refuses in a header) | Nothing. Logged as an error; tried again on the next run |
| Some patch is new and not archived, and the mail is composed | The pull request is closed and that mail sent, listing those patches |

**What is still as before:** a mail that fails to send after the close (SMTP) leaves a closed pull request without
its mail; `EmailTool.send()` logs that and does not fail the step. Without an email configuration no mail is
composed and the pull request is closed as before. With a configuration and no token the mail is composed and
not sent, as before.

**The mail** is unchanged since round 3:

```
This is an automated email and please do not reply to this email.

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
```

**Unit tests** (`tests/test_cleanup_pr.py`, 38 test methods, several with many sub-cases; run in the bot's image,
no network). A method with failing sub-cases counts once:

| revision | failing test methods |
|---|---|
| `main` | 31 of 38 |
| commit 1 | 13: the mail's text, its list, and what is composed before the close |
| commit 2 | none |
| the round-4 code of commit 2 | 4: the new tests with the real `EmailTool` and with a mail that cannot be composed |

**One check removed or one decision changed at a time** (scratch commits, never proposed). Every variant fails:

| variant of A | failing test methods |
|---|---|
| no type check of state and archived | 3 |
| no blank or padded state check | 2 |
| no check of the series answer | 3 |
| no check of the series' id | 1 |
| no check of the patch answer's id | 4 |
| no check of the entry's patch id | 1 |
| no name check | 1 |
| names taken from the patch answer | 6 |
| archived ignored | 2 |
| an unreadable patch counts as pending | 8 |
| the mail composed after the close | 5 |
| only the mail's fields checked before the close (round 4) | 4 |
| no check of the mail's fields | 1 |
| no fallback to the first patch's name | 1 |

## 4. Pull request B as it is now: a draft

Branch `sync-empty-new-series`, four commits on `c7d077f185cd`. It touches other files than A
(`libs/patchwork.py`, `sync_patchwork.py`, its own test file), so the two apply in either order. The full commits
are in section 8.

| | |
|---|---|
| 1 `patchwork: don't take a malformed answer for fewer series` | A page that is not a list raises. A patch without an id or without the list of its series raises. A series without a numeric id, or answered with another one, raises. The run then fails and closes nothing |
| 2 `patchwork: return an empty list when no patch is new` | `return series_list` where the undefined `series` was returned |
| 3 `sync_patchwork: clean up the pull requests when no series is new` | The early return goes; the cleanup runs with the empty list |
| 4 `tests: add tests for sync_patchwork with no new series` | `tests/test_sync_patchwork.py`, 19 test methods |

**Unit tests,** run again on the rebuilt commits:

| revision | failing test methods |
|---|---|
| `main` | 11 of 19 |
| commit 1 | 4 |
| commit 2 | 3 |
| commit 3 | none |

**Variants,** all failing (as in round 4; the code is the same): no page check (3 methods), the old skip of a
patch without its series (3), no patch id check (2), no series id check (1), no check of the series answer (2),
the undefined name back (2), the early return back (3).

**What B cannot do.** It cannot tell a well-formed list that is wrong from a true one. With `200 []` while every
patch is new, B closes all 24 pull requests and deletes their branches (the replay below runs it). The cleanup
already trusts a list that is merely too short; B extends that trust to the empty list. Since `fa19384`
(2026-09-10, "sync_patchwork: don't recreate a PR that was already closed") a closure is final.

**What was kept from round 4's advice, and where it went:**

| Round 4 said | Now |
|---|---|
| No trace that the state B repairs ever occurred | Said in B's first paragraph, with what was read here: the run that sent our mail processed 168 series; patchwork listed 422 new patches on 2026-12-14 |
| B changes when pull requests are closed, and a closure is final | Said in B's first paragraph and in "What this does not solve" |
| Confirm each closure by reading that series first (four reviewers), or send only the first commit (one) | Both are offered to the maintainer in B's text as his choice. Neither is built: which one, if any, is his design decision |
| Two pull requests, A first | Two pull requests. A is the one asked to be merged; B is a draft |
| Do not open B beside A | Not followed, for the reason given at the top |

## 5. The replay: the whole bot in a container

The bot's own `entrypoint.sh`, unmodified, both steps in `bluez/bluez`'s order, in the bot's own image, against
stand-ins for `api.github.com`, `patchwork.kernel.org` and `smtp.gmail.com` inside the container, with no network.
The data is the 24 series of the survey with their 94 patches. Run again with the round-5 code: six variants of
the bot, ten scenarios, 23 runs. "fixed" is pull request A, "sync" is pull request B alone, "both" is A and then
B; "naive" is the two-line fix of the sync without B's checks, a control and never a proposal. The report
(`contributions/X9-bluez-ci-bot-resend-mail/test/replay/RESULT-20261214-round5.md`), as printed:

```text
bot revisions: original c7d077f185cd8916c908b45100792d80e9c8541e; pull request A: commit 1 0970c5297ed748fc92edf53d517c7746b0e91908, all three 19357e3de27fe3722b9c6148bf8752b12bc369c9; pull request B alone e44a17196d65a52f0548fb94d03dba25e40dfa65; A then B a8dd86d66913a1735dbd0094ac8f99ce0335e771

## How to read this

- The data: the 24 series that got the mail in the list archive's window, with their 94 patches.
- **The state of each patch at the time of its mail is reconstructed, not recorded:** a patch that patchwork has
  as accepted today counts as accepted then if its commit's date is earlier than the mail; a superseded one counts
  as superseded then if the same submitter had reposted it before the mail; everything else counts as new.
  By that, 91 patches were new and 3 were not.
- Each pull request is given the age it had when its mail was sent, so its creation time is shifted to today.
  The mails are therefore compared with the real ones after their `Created:` line is replaced.
- "fixed" is pull request A (the decision, the mail, its tests). "sync" is pull request B alone. "both" is A, then B.
  "naive" is the two-line fix of the sync without B's checks of the answer: a control, not a proposal.

## Checks

the environment itself (the original bot must do what the real one did):
  ok   no request the stand-ins did not know, in any of the 23 runs
  ok   no pull request is mailed twice or closed twice, in any run
  ok   original: 24 pull requests closed, 24 mails
  ok   original: 24 of 24 mails equal the real ones (subject, recipients, In-Reply-To, and the text but for its Created: line)
  ok   original: all closed by the cleanup step, no branch deleted
  ok   original: both steps exit 0, and the patchwork step makes no new pull request

pull request A, its first commit alone (the decision):
  ok   a series with nothing pending ([2935]): no mail; closed by the patchwork step, branch deleted
  ok   the other 23: closed by the cleanup step with the original's mail, unchanged

pull request A, all commits (the decision and the mail):
  ok   a series with nothing pending ([2935]): no mail; closed by the patchwork step, branch deleted
  ok   the other 23: each mail lists exactly the patches that count as new, 91 in all
  ok   same subject, recipients, In-Reply-To and References as the original's mail
  ok   no mail says "never applied"
  ok   every pull request is closed by the end of the run
  ok   both steps exit 0 in each of the four runs on this data

pull requests A and B together, the same data:
  ok   the same closures, deletions and mails (text, subject, recipients, thread) as with A alone

patchwork answers 502 for the patches of pull request 2935:
  ok   original: does not read them, sends the false mail as before
  ok   A: no mail, and the cleanup step leaves the pull request
  ok   A: the cleanup step still exits 0, so the patchwork step runs
  ok   A: the patchwork step closes it in the same run (it reads the list of new patches, not this patch)
  ok   A: the other pull requests are handled as usual

patchwork answers 502 for the series of pull request 2926, during the cleanup step only:
  ok   original: closes the pull request without a mail
  ok   A: leaves it open, no mail (patchwork has its patches 3 and 4 as new, so the patchwork step keeps it too)
  ok   A: both steps exit 0
  ok   A: the other pull requests are handled as usual

the same, and a second workflow run without the error:
  ok   A: the first run leaves pull request 2926 open
  ok   A: the second run closes it in the cleanup step and sends its mail, listing its patches 3 and 4
  ok   A: all four steps exit 0

patchwork answers 502 for the series of pull request 2926 in both steps (an error that lasts):
  ok   original: the cleanup step closes pull request 2926 without a mail, and the patchwork step FAILS
  ok   A: the cleanup step leaves pull request 2926 open, sends no mail for it and exits 0
  ok   A: the patchwork step FAILS, as it does without A: it needs that series for its list of new series
  ok   A: so the patchwork step closes nothing in that run, and [2935] stays open until patchwork answers
  ok   A: the other pull requests with pending patches are handled as usual

the series of pull request 2926 is gone from patchwork (404), with its patches:
  ok   original: the cleanup step closes the pull request without a mail
  ok   A: no mail; the cleanup step leaves it, the patchwork step closes it and deletes its branch
  ok   A: both steps exit 0

no patch at all is new in patchwork (only the series with nothing pending, [2935]):
  ok   original: the false mail, closed by the cleanup step; the patchwork step FAILS (the undefined name)
  ok   A alone: no mail; the pull request STAYS OPEN, and the patchwork step fails as before (A's stated limit)
  ok   B alone: the false mail and the closing by the cleanup step, as original; the patchwork step now exits 0; branch left
  ok   A and B: no mail; the patchwork step closes the pull request and deletes its branch; both steps exit 0

no patch at all is new, and the pull request of the applied series is one day old (B's subject, without A):
  ok   original: nothing is closed, and the patchwork step FAILS (the undefined name)
  ok   B alone: no mail; the patchwork step closes the pull request and deletes its branch; both steps exit 0

every pull request one day old, and patchwork answers the list of new patches with 200 and the body {}:
  ok   original: the patchwork step FAILS (the undefined name) and closes nothing
  ok   the two-line fix WITHOUT B's checks: the patchwork step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them series with every patch new
  ok   B: the patchwork step FAILS on the answer and closes nothing

the same, but the answer is 200 and [] although the patches are new (well-formed and wrong):
  ok   B: takes the list at its word and closes all 24 pull requests, deleting their branches. This is the limit B states: no check of the answer's form can see it

## What changes, per pull request (the data of the mails)

| pull request | its patches in patchwork at mail time (reconstructed) | original | A, first commit | A | A and B |
|---|---|---|---|---|---|
| 2926 | 2 accepted, 2 new | "never applied"; closed by cleanup, branch left | "never applied"; closed by cleanup, branch left | pending listed; closed by cleanup, branch left | pending listed; closed by cleanup, branch left |
| 2935 | 1 accepted | "never applied"; closed by cleanup, branch left | no mail; closed by patchwork, branch deleted | no mail; closed by patchwork, branch deleted | no mail; closed by patchwork, branch deleted |
| the other 22 | all new | "never applied"; closed by cleanup, branch left | "never applied"; closed by cleanup, branch left | pending listed; closed by cleanup, branch left | pending listed; closed by cleanup, branch left |

## When no patch at all is new

| | original | A alone | B alone | A and B |
|---|---|---|---|---|
| pull request 2935 | "never applied"; closed by cleanup, branch left | no mail; closed by nobody, branch left | "never applied"; closed by cleanup, branch left | no mail; closed by patchwork, branch deleted |
| the patchwork step | FAILS | FAILS | exits 0 | exits 0 |

The mail of pull request A for pull request 2926, whose four changes are in the tree while patchwork has two patches of this version as new:

    This is an automated email and please do not reply to this email.
    
    Dear Submitter,
    
    This series was picked up by the CI more than 2 weeks ago and the pull
    request created for it was still open.
    
       Series:       [BlueZ,v4,1/4] shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
       Pull Request: https://github.com/bluez/bluez/pull/2926
       Created:      2026-11-29 02:14:26+00:00
    
    When the CI checked, patchwork listed the following as new:
    
       [BlueZ,v4,3/4] bap: Don't leak the io of a PA sync that failed
       [BlueZ,v4,4/4] bap: Close a pending PA or BIG sync when a sink session ends
    
    The pull request has been closed and the CI takes no further action on
    this series.
    
    If any of the above has not been applied and should still be considered,
    it must be resent to the Linux Bluetooth mailing list
    (linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
    
    ---
    Regards,
    Linux Bluetooth

The mail of pull request A for pull request 2847, a series of one patch:

    This is an automated email and please do not reply to this email.
    
    Dear Submitter,
    
    This series was picked up by the CI more than 2 weeks ago and the pull
    request created for it was still open.
    
       Series:       [BlueZ] shared/ad: Return NULL instead of false in bt_ad_has_data
       Pull Request: https://github.com/bluez/bluez/pull/2847
       Created:      2026-11-28 21:16:38+00:00
    
    When the CI checked, patchwork listed the following as new:
    
       [BlueZ] shared/ad: Return NULL instead of false in bt_ad_has_data
    
    The pull request has been closed and the CI takes no further action on
    this series.
    
    If any of the above has not been applied and should still be considered,
    it must be resent to the Linux Bluetooth mailing list
    (linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
    
    ---
    Regards,
    Linux Bluetooth

ALL CHECKS PASS
```

## 6. Questions

1. **A's change of this round** (section 2, first three rows; commit 2 in section 7): is the split into
   `prepare_archive_email()` and `send_archive_email()` right? Does anything that is local to the bot still happen
   between the close and the send that could fail for a mail patchwork's answer allows?
2. **Is anything left that would stop you from submitting A?** A verdict, and any correction.
3. **B as a draft** (sections 4 and 8, and its text in section 9): does the text say what a maintainer needs to
   decide what to do with it, and nothing that would mislead him? Is anything in the four commits wrong for a
   draft that he may mark ready and merge as it is?
4. **The pair.** Does each text stand without the other? Is the way they name each other clear? Which should be
   opened first, and does it matter?
5. **The direction itself** (a draft beside A, where round 4 advised an offer in A's text): if you still see a
   cost to the maintainer or to A that outweighs showing the work, say which, and how large.
6. **The texts** (section 9): would a maintainer send anything back?

Disagreement is welcome, also with changes that were made because another reviewer asked for them.

## 7. Pull request A: the commits in full

### A, commit 1

```diff
cleanup_pr: check the patch state before closing a series PR

A pull request created from a patchwork series is closed once it is older
than 2 weeks, and the submitter is told that the series was never applied
and must be resent. Only the age is checked, so this is also sent for a
series that has been applied (UTC):

  2026-12-11 16:29  Sync workflow run starts
  2026-12-11 16:40  patchwork reports the patch as applied (766f9ec42a39)
  2026-12-12 08:22  next Sync workflow run starts
  2026-12-12 08:23  bluez/bluez#2935 closed, "the series was never applied"

The cleanup of sync_patchwork closes the pull request of a series that
has no new patch anymore and deletes its branch, but sync_patchwork runs
after cleanup_pr. If the state changes between two runs and the pull
request crosses the age limit meanwhile, cleanup_pr handles it first, and
the branch is left behind as well. The runs are scheduled every 5 minutes
but these two were nearly 16 hours apart.

Read the state of the patches first, with the condition sync_patchwork
uses to pick the series: new and not archived. If no patch meets it, send
no mail about the age and leave the pull request to the cleanup of
sync_patchwork.

If the series or a patch cannot be read, or the answer is not what
patchwork sends for them or is about another series or patch, leave the
pull request alone in this run: such an answer says nothing about the
series. This changes the case of a series that cannot be read, whose pull
request was closed without a mail.

sync_patchwork doesn't get to its cleanup when no patch at all is new in
the project, so in that case the pull request stays open until one is.
That is not changed here.

Link: https://github.com/bluez/bluez/pull/2935


diff --git a/cleanup_pr.py b/cleanup_pr.py
index b38a4d2..184798c 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -175,23 +175,62 @@ def get_archive_receivers(submitter=None):
 def get_series(pw_sid):
     """
     Get the patchwork series for the given series id. Returns None if the
-    series cannot be retrieved.
+    series cannot be retrieved or the answer is not that series.
     """
     if not pw or not pw_sid:
         return None
 
     try:
         series = pw.get_series(pw_sid)
+        if not isinstance(series, dict) or \
+           not isinstance(series.get('patches', None), list) or \
+           type(series.get('id', None)) is not int or \
+           series['id'] != int(pw_sid):
+            raise ValueError("not that series")
     except Exception as e:
         log_error(f"Failed to get the series {pw_sid} from patchwork: {e}")
         return None
 
-    if not series or not series.get('patches', None):
+    if not series['patches']:
         log_error(f"No patch found in the series {pw_sid}")
         return None
 
     return series
 
+def get_pending_patches(series):
+    """
+    Get the patches of the series that sync_patchwork still takes as new:
+    in the state 'new' and not archived. Returns their entries in the
+    series, or None if the state of any patch cannot be determined.
+
+    The patches listed in the series don't include the state, so each of
+    them has to be read. 'new' is the slug of the state that sync_patchwork
+    asks patchwork for by its id, 1.
+    """
+    pending = []
+    patch_id = None
+
+    try:
+        for entry in series['patches']:
+            patch_id = entry['id']
+            if type(patch_id) is not int:
+                raise ValueError("not a patch id")
+            patch = pw.get_patch(patch_id)
+            if type(patch['id']) is not int or patch['id'] != patch_id:
+                raise ValueError(f"answer for the patch {patch['id']!r}")
+            state = patch['state']
+            archived = patch['archived']
+            if not isinstance(state, str) or not state or \
+               state != state.strip() or not isinstance(archived, bool):
+                raise ValueError(f"state {state!r}, archived {archived!r}")
+            if state == 'new' and not archived:
+                pending.append(entry)
+    except Exception as e:
+        log_error(f"Failed to read the patch {patch_id}: {e}")
+        return None
+
+    return pending
+
 def compose_archive_email(pr, series):
     """
     Compose the archive notification email. If the PR was created from a
@@ -345,16 +384,25 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
     # the mailing list. Only close them once they get too old.
     if pw_sid:
         if days_created > 14:
-            log_debug("PR from patchwork series is more than 2 weeks. Closing")
+            log_debug("PR from patchwork series is more than 2 weeks")
             series = get_series(pw_sid)
+            pending = get_pending_patches(series) if series else None
+            if pending is None:
+                # A failed or a malformed answer says nothing about the
+                # series: don't close its PR and don't tell anything to
+                # the submitter.
+                log_error(f"Unknown state of SID {pw_sid}. "
+                          "Retry on the next run")
+                return
+            if not pending:
+                # No patch meets the condition sync_patchwork picks the
+                # series by. Send no mail about the age: the cleanup of
+                # sync_patchwork closes such a PR and deletes its branch.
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

### A, commit 2

```diff
cleanup_pr: report the patches that patchwork has as new

The mail sent when the pull request of a series is closed says that the
series was never applied to the tree. The CI doesn't know that: it knows
that its pull request is old and what patchwork says about the patches.
And a patch that is new in patchwork can be in the tree.

  https://github.com/bluez/bluez/pull/2926

is v4 of a series whose 4 changes are in bluez.git, in commits dated
2026-11-25:

  9de52c6b51c4 shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
  b0ffc6b9241f unit/test-bap: Check that a broadcast sink PAC can be removed
  2d690b7b42ed bap: Don't leak the io of a PA sync that failed
  79162c108911 bap: Close a pending PA or BIG sync when a sink session ends

Patchwork matched the 4 commits to the patches of v3. For v4 it found no
matching commit for 3/4 and 4/4, where a comment is laid out differently,
so those stayed new, and on 2026-12-11 the mail about v4 said that the
series was never applied.

List the patches that patchwork had as new when the CI looked, and ask to
resend what has not been applied.

Take the names from the series, and compose the whole mail, as it is
sent, before the pull request is closed. If it cannot be composed from
what patchwork sent (a pending patch without a name, a series without the
message id of its first patch or without its submitter, text that the
email library refuses in a header), the pull request is left alone in
this run instead of being closed without its mail. A series whose name is
null gets the name of its first patch, as in sync_patchwork. Without an
email configuration there is no mail to compose, and the pull request is
closed as before.

For the pull requests that are not created from a series nothing changes:
their mail is composed after the close, as before.


diff --git a/cleanup_pr.py b/cleanup_pr.py
index 184798c..2af793a 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -136,19 +136,22 @@ ARCHIVE_SERIES_EMAIL_MESSAGE = '''This is an automated email and please do not r
 Dear Submitter,
 
 This series was picked up by the CI more than 2 weeks ago and the pull
-request created for it is still open, which means the series was never
-applied to the tree.
+request created for it was still open.
 
    Series:       {title}
    Pull Request: {url}
    Created:      {created_at}
 
-The pull request has been closed and no further action is taken on this
-series.
+When the CI checked, patchwork listed the following as new:
 
-If the change should still be considered, it must be resent to the Linux
-Bluetooth mailing list (linux-bluetooth@vger.kernel.org) so that it is
-picked up again.
+{pending}
+
+The pull request has been closed and the CI takes no further action on
+this series.
+
+If any of the above has not been applied and should still be considered,
+it must be resent to the Linux Bluetooth mailing list
+(linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
 
 ---
 Regards,
@@ -224,6 +227,11 @@ def get_pending_patches(series):
                state != state.strip() or not isinstance(archived, bool):
                 raise ValueError(f"state {state!r}, archived {archived!r}")
             if state == 'new' and not archived:
+                # The name goes into the mail: check it before the PR is
+                # closed, not after
+                name = entry['name']
+                if not isinstance(name, str) or not name.strip():
+                    raise ValueError(f"name {name!r}")
                 pending.append(entry)
     except Exception as e:
         log_error(f"Failed to read the patch {patch_id}: {e}")
@@ -231,25 +239,44 @@ def get_pending_patches(series):
 
     return pending
 
-def compose_archive_email(pr, series):
+def compose_archive_email(pr, series=None, pending=None):
     """
     Compose the archive notification email. If the PR was created from a
     patchwork series, the email is sent as a reply to the first patch of
-    the series so that it lands in the original thread.
+    the series so that it lands in the original thread, and it lists the
+    pending patches of the series, which are required in that case.
+    Raises if what patchwork sent for the series is not enough for it.
     """
     headers = {}
 
     if series:
+        if not pending:
+            raise ValueError("No pending patch to notify about")
+
         patch_1 = series['patches'][0]
+        # The name of a series can be null: use the one of its first
+        # patch then, as sync_patchwork does
+        title = series['name']
+        if title is None:
+            title = patch_1['name']
+        msgid = patch_1['msgid']
+        submitter = series['submitter']['email']
+        for what, value in (('name', title), ('msgid', msgid)):
+            if not isinstance(value, str) or not value.strip():
+                raise ValueError(f"{what} {value!r}")
+        if submitter is not None and not isinstance(submitter, str):
+            raise ValueError(f"submitter {submitter!r}")
+
         # Reply to the original submission instead of starting a new thread
-        headers['In-Reply-To'] = patch_1['msgid']
-        headers['References'] = patch_1['msgid']
+        headers['In-Reply-To'] = msgid
+        headers['References'] = msgid
 
-        subject = f"RE: {series['name']}"
-        body = ARCHIVE_SERIES_EMAIL_MESSAGE.format(title=series['name'],
+        subject = f"RE: {title}"
+        names = "\n".join(f"   {patch['name']}" for patch in pending)
+        body = ARCHIVE_SERIES_EMAIL_MESSAGE.format(title=title,
                                                    url=pr.html_url,
-                                                   created_at=pr.created_at)
-        submitter = series['submitter']['email']
+                                                   created_at=pr.created_at,
+                                                   pending=names)
     else:
         subject = ARCHIVE_EMAIL_SUBJECT.format(number=pr.number,
                                                title=pr.title)
@@ -266,20 +293,23 @@ def compose_archive_email(pr, series):
 
     return subject, body, headers, submitter
 
-def send_archive_email(pr, series=None):
+def prepare_archive_email(pr, series=None, pending=None):
     """
-    Send an email notification when the PR is archived(closed)
+    Compose the email notification of an archived(closed) PR: the whole
+    message, as it is sent. Returns None if there is no email to send.
+    Raises if the message cannot be composed.
     """
     if not email_config:
         log_debug("No email configuration. Skip sending email")
-        return
+        return None
 
-    subject, body, headers, submitter = compose_archive_email(pr, series)
+    subject, body, headers, submitter = compose_archive_email(pr, series,
+                                                              pending)
 
     receivers = get_archive_receivers(submitter)
     if not receivers:
         log_error("No email receiver found. Skip sending email")
-        return
+        return None
 
     # Use a new EmailTool instance for each email to avoid reusing the
     # same message object.
@@ -287,6 +317,15 @@ def send_archive_email(pr, series=None):
     email.set_receivers(receivers)
     email.compose(subject, body, headers)
 
+    return email
+
+def send_archive_email(pr, email):
+    """
+    Send the email notification composed for an archived(closed) PR
+    """
+    if not email:
+        return
+
     if dry_run:
         log_info("Dry-Run: Skip sending email")
         return
@@ -400,9 +439,18 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
                 # sync_patchwork closes such a PR and deletes its branch.
                 log_info(f"No pending patch in SID {pw_sid}. Skip PR")
                 return
+            # Compose the mail before the PR is closed: if it cannot be
+            # composed from what patchwork sent, the PR would be closed
+            # without it
+            try:
+                email = prepare_archive_email(pr, series, pending)
+            except Exception as e:
+                log_error(f"Failed to compose the mail for SID {pw_sid}: "
+                          f"{e}. Retry on the next run")
+                return
             log_debug("Closing PR")
             pr_close(gh, pr)
-            send_archive_email(pr, series)
+            send_archive_email(pr, email)
         return
 
     if days_created < 7:
@@ -430,7 +478,7 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
         log_debug("PR is more than 2 weeks and close the PR")
         pr_add_comment(gh, pr, MAGIC_LINE_4)
         pr_close(gh, pr)
-        send_archive_email(pr)
+        send_archive_email(pr, prepare_archive_email(pr))
 
 def manage_pr(gh):
 
```

### A, commit 3

```diff
tests: add tests for cleanup_pr

Run manage_pr() with fake GitHub, Patchwork and email objects and check
which pull requests are closed and which emails are sent, to whom and in
reply to what: for series with no, some and all patches pending, for
failed and malformed answers of patchwork about a series or one of its
patches, and for the pull requests that are not created from a series.

No network and no token is needed, only what the scripts import (PyGithub
and requests):

  python3 -m unittest discover -s tests


diff --git a/README.md b/README.md
index a693abc..303d049 100644
--- a/README.md
+++ b/README.md
@@ -13,3 +13,15 @@ To run kernel CI locally for eg. PR 707, do:
     export IMG=$(docker build -q .)
     docker run --device /dev/kvm --volume $PWD/work:/work/base:O $IMG localci kernel bluez/bluetooth-next 707
     docker run --device /dev/kvm --volume $PWD/work:/work/base:O $IMG localci user bluez/bluez 2491
+
+## Tests
+
+The tests of the scripts use fake GitHub, Patchwork and email objects. They
+need no network and no token, only the Python packages the scripts import
+(PyGithub and requests):
+
+    python3 -m unittest discover -s tests
+
+or in the CI image:
+
+    docker run --rm --volume $PWD:/src:ro --workdir /src --entrypoint python3 $IMG -m unittest discover -s tests
diff --git a/tests/test_cleanup_pr.py b/tests/test_cleanup_pr.py
new file mode 100644
index 0000000..1db1272
--- /dev/null
+++ b/tests/test_cleanup_pr.py
@@ -0,0 +1,560 @@
+#!/usr/bin/env python3
+"""Tests for cleanup_pr.py with fake GitHub, Patchwork and email objects.
+
+They need no network and no token:
+
+    python3 -m unittest discover -s tests
+"""
+import os
+import smtplib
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
+# The text of the mail, written out here on purpose: a change of the wording
+# in cleanup_pr.py has to be made here as well.
+SERIES_MAIL = '''This is an automated email and please do not reply to this email.
+
+Dear Submitter,
+
+This series was picked up by the CI more than 2 weeks ago and the pull
+request created for it was still open.
+
+   Series:       {title}
+   Pull Request: {url}
+   Created:      {created_at}
+
+When the CI checked, patchwork listed the following as new:
+
+{pending}
+
+The pull request has been closed and the CI takes no further action on
+this series.
+
+If any of the above has not been applied and should still be considered,
+it must be resent to the Linux Bluetooth mailing list
+(linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
+
+---
+Regards,
+Linux Bluetooth
+'''
+
+MISSING = object()
+SID = "1223785"
+EMAIL_CONFIG = {"default-to": "list@example.com", "user": "bot@example.com",
+                "server": "smtp.example.com", "port": 587}
+
+
+def changed(obj, changes):
+    """A copy of the dict with the fields replaced, or removed (MISSING)."""
+    obj = dict(obj)
+    for field, value in changes.items():
+        if value is MISSING:
+            obj.pop(field, None)
+        else:
+            obj[field] = value
+    return obj
+
+
+class FakePatchwork:
+    """Like Patchwork: the series lists its patches without their state.
+
+    states      the state of each patch of a series, by series id; the
+                series not named have default
+    archived    the ids of the archived patches
+    series      series id -> what get_series() returns instead, or the
+                exception it raises
+    fields      series id -> fields of the series to replace, or to remove
+                (MISSING)
+    entries     patch id -> fields of the patch's entry in the series to
+                replace, or to remove (MISSING)
+    patches     patch id -> what get_patch() returns instead, or the
+                exception it raises. A dict without an id gets the id that
+                was asked for: only a test of the id itself has a wrong one
+
+    The patches of the series named in states are numbered from 101, 201,
+    etc. in the order of the dict; those of the others from 1.
+    """
+
+    def __init__(self, default=("new",), states=None, archived=(),
+                 series=None, fields=None, entries=None, patches=None):
+        self.default = list(default)
+        self.states = states or {}
+        self.archived = archived
+        self.series = series or {}
+        self.fields = fields or {}
+        self.entries = entries or {}
+        self.patches = patches or {}
+        self.state_of = {}
+        self.requests = []
+
+    def get_series(self, sid):
+        self.requests.append(("series", sid))
+        if sid in self.series:
+            reply = self.series[sid]
+            if isinstance(reply, Exception):
+                raise reply
+            return reply
+        base = 0
+        if sid in self.states:
+            base = 100 * (list(self.states).index(sid) + 1)
+        states = self.states.get(sid, self.default)
+        entries = []
+        for i, state in enumerate(states, base + 1):
+            self.state_of[i] = state
+            entry = {"id": i, "msgid": f"<{i}@example.com>",
+                     "name": f"patch {i}"}
+            entries.append(changed(entry, self.entries.get(i, {})))
+        series = {
+            "id": int(sid),
+            "name": "[BlueZ,1/%d] the series" % len(states),
+            "submitter": {"email": "submitter@example.com"},
+            "patches": entries,
+        }
+        return changed(series, self.fields.get(sid, {}))
+
+    def get_patch(self, pid):
+        self.requests.append(("patch", pid))
+        if pid in self.patches:
+            reply = self.patches[pid]
+            if isinstance(reply, Exception):
+                raise reply
+            if isinstance(reply, dict) and "id" not in reply:
+                reply = {"id": pid, **reply}
+            return reply
+        # The name is not the one of the series on purpose: the mail has
+        # to take it from the series
+        return {"id": pid, "name": f"reply {pid}",
+                "state": self.state_of[pid],
+                "archived": pid in self.archived}
+
+
+class FakeGithub:
+    def __init__(self, prs, fail_close=()):
+        self.prs = prs
+        self.fail_close = fail_close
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
+        if pr.number in self.fail_close:
+            raise RuntimeError("PATCH 502")
+        self.closed.append(pr.number)
+
+
+def make_pr(days, sid=SID, number=2935):
+    prefix = f"[PW_SID:{sid}] " if sid else ""
+    created = datetime.now(timezone.utc) - timedelta(days=days, hours=1)
+    return SimpleNamespace(number=number, title=prefix + "the series",
+                           html_url=f"https://example.com/pull/{number}",
+                           user=SimpleNamespace(login="someone"),
+                           created_at=created)
+
+
+def patch(state="new", archived=False, **more):
+    return {"name": "reply", "state": state, "archived": archived, **more}
+
+
+class CleanupTest(unittest.TestCase):
+
+    def run_cleanup(self, pw, *prs, email_config=EMAIL_CONFIG,
+                    dry_run=False, email_token="token", compose_error=None,
+                    real_email=False, fail_close=(), exit_code=(None, 0)):
+        """Run the cleanup over the pull requests. Returns the fake GitHub
+        and the emails sent. The run has to end without an error, unless
+        another exit code is expected.
+
+        The emails are composed by a fake EmailTool, or with real_email
+        by the real one, which then hands them to a fake SMTP server."""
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
+                if compose_error:
+                    raise compose_error
+                self.mail = SimpleNamespace(subject=subject, body=body,
+                                            headers=headers,
+                                            receivers=self.receivers)
+
+            def send(self):
+                sent.append(self.mail)
+
+        class FakeSMTP:
+            def __init__(self, server, port):
+                pass
+
+            def sendmail(self, sender, receivers, message):
+                sent.append(SimpleNamespace(receivers=receivers,
+                                            raw=message))
+
+            def ehlo(self):
+                pass
+
+            starttls = quit = ehlo
+
+            def login(self, user, token):
+                pass
+
+        gh = FakeGithub(prs, fail_close)
+        tool = cleanup_pr.EmailTool if real_email else FakeEmail
+        code = None
+        with mock.patch.multiple(
+                cleanup_pr, pw=pw, dry_run=dry_run, email_token=email_token,
+                email_config=email_config, EmailTool=tool), \
+                mock.patch.object(smtplib, "SMTP", FakeSMTP):
+            try:
+                cleanup_pr.manage_pr(gh)
+            except SystemExit as e:
+                code = e.code
+        self.assertIn(code, exit_code)
+        return gh, sent
+
+    def assertLeftAlone(self, pw, *prs, **how):
+        gh, sent = self.run_cleanup(pw, *prs, **how)
+        self.assertEqual((gh.closed, sent, gh.comments), ([], [], []))
+
+    def listed(self, mail):
+        """The lines between "... as new:" and the next empty line."""
+        lines = mail.body.splitlines()
+        start = next(n for n, line in enumerate(lines)
+                     if line.endswith("as new:"))
+        self.assertEqual(lines[start + 1], "")
+        block = []
+        for line in lines[start + 2:]:
+            if not line:
+                break
+            block.append(line)
+        return block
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
+        pw = FakePatchwork(states={"1": ["accepted"], "2": ["new"]})
+        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    # An unknown state waits for the next run
+
+    def test_no_patchwork(self):
+        self.assertLeftAlone(None, make_pr(15))
+
+    def test_series_cannot_be_read(self):
+        pw = FakePatchwork(series={SID: RuntimeError("GET 502")})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_answer_is_not_a_series(self):
+        for reply in (None, [], "", "Bad Gateway", 0, {}, {"name": "x"},
+                      {"patches": None}, {"patches": {}}, {"patches": "x"},
+                      {"id": int(SID), "patches": None},
+                      {"id": int(SID), "patches": []},
+                      {"id": int(SID), "patches": [None]},
+                      {"id": int(SID), "patches": [{}]},
+                      {"id": int(SID), "patches": ["x"]}):
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(series={SID: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_answer_for_another_series(self):
+        for sid in (MISSING, None, 99, SID, float(SID), True):
+            with self.subTest(id=sid):
+                pw = FakePatchwork(["new"], fields={SID: {"id": sid}})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_patch_cannot_be_read(self):
+        pw = FakePatchwork(["new"], patches={1: RuntimeError("GET 502")})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    # One readable pending patch is not enough: as long as the state of
+    # any patch of the series is unknown, nothing is closed and nothing is
+    # sent. The unreadable patch is tried before and after a pending one.
+    BAD_PATCHES = (
+        RuntimeError("GET 502"), None, [], "", "new",
+        {"archived": False},                            # no state
+        {"state": "new"},                               # no archived
+        patch(state=None), patch(state=""), patch(state=" "),
+        patch(state=" new"), patch(state="new\n"),
+        patch(state=1), patch(state=["new"]), patch(state=True),
+        patch(archived=None), patch(archived="false"), patch(archived=0),
+        patch(archived=1),
+        # the answer is about another patch, or about none
+        patch(id=99), patch(id="2"), patch(id=None), patch(id=2.5),
+    )
+
+    def test_unreadable_patch_after_a_pending_one(self):
+        for reply in self.BAD_PATCHES:
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(["new", "new"], patches={2: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+                self.assertIn(("patch", 1), pw.requests)
+
+    def test_unreadable_patch_before_a_pending_one(self):
+        for reply in self.BAD_PATCHES:
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(["new", "new"], patches={1: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_unreadable_patch_in_an_applied_series(self):
+        # Left alone whether the patch counts as unknown or as not
+        # pending: what this shows is that it does not count as pending
+        for reply in self.BAD_PATCHES:
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(["accepted", "accepted"],
+                                   patches={2: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_answer_with_the_id_as_a_boolean(self):
+        # True == 1 in Python
+        pw = FakePatchwork(["new", "new"], patches={1: patch(id=True)})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_entry_without_a_usable_id(self):
+        for pid in (MISSING, None, "2", 2.0, True):
+            with self.subTest(id=pid):
+                pw = FakePatchwork(["new", "new"],
+                                   entries={2: {"id": pid}})
+                self.assertLeftAlone(pw, make_pr(15))
+                # It is not even asked for
+                self.assertEqual([r for r in pw.requests
+                                  if r[0] == "patch"], [("patch", 1)])
+
+    def test_pending_patch_without_a_name(self):
+        for name in (MISSING, None, "", "  ", 7, ["patch"]):
+            with self.subTest(name=name):
+                pw = FakePatchwork(["new", "new"],
+                                   entries={2: {"name": name}})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_name_of_a_patch_that_is_not_pending_is_not_needed(self):
+        pw = FakePatchwork(["accepted", "new"], entries={1: {"name": 7}})
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(self.listed(sent[0]), ["   patch 2"])
+
+    # What the mail needs is checked before the pull request is closed.
+    # Patch 1 is applied here: its msgid is needed all the same.
+
+    def test_series_without_what_the_mail_needs(self):
+        for fields, entries in (
+                ({"name": MISSING}, {}), ({"name": ""}, {}),
+                ({"name": 7}, {}), ({"name": ["x"]}, {}),
+                ({"submitter": MISSING}, {}), ({"submitter": None}, {}),
+                ({"submitter": "someone"}, {}), ({"submitter": {}}, {}),
+                ({"submitter": {"email": 7}}, {}),
+                ({"submitter": {"email": ["a@example.com"]}}, {}),
+                ({}, {1: {"msgid": MISSING}}), ({}, {1: {"msgid": None}}),
+                ({}, {1: {"msgid": ""}}), ({}, {1: {"msgid": 7}}),
+                ({"name": None}, {1: {"name": MISSING}}),
+                ({"name": None}, {1: {"name": ""}})):
+            with self.subTest(fields=fields, entries=entries):
+                pw = FakePatchwork(["accepted", "new"],
+                                   fields={SID: fields}, entries=entries)
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_series_without_a_name_gets_the_one_of_its_first_patch(self):
+        pw = FakePatchwork(["accepted", "new"], fields={SID: {"name": None}})
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(sent[0].subject, "RE: patch 1")
+        self.assertIn("   Series:       patch 1\n", sent[0].body)
+
+    def test_submitter_without_an_address_gets_no_copy(self):
+        pw = FakePatchwork(["new"],
+                           fields={SID: {"submitter": {"email": None}}})
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(sent[0].receivers, ["list@example.com"])
+
+    def test_without_an_email_configuration_the_mail_is_not_needed(self):
+        pw = FakePatchwork(["new"], entries={1: {"msgid": MISSING}})
+        gh, sent = self.run_cleanup(pw, make_pr(15), email_config=None)
+        self.assertEqual((gh.closed, sent), ([2935], []))
+
+    def test_dry_run(self):
+        self.assertLeftAlone(FakePatchwork(["new"]), make_pr(15),
+                             dry_run=True)
+
+    def test_without_an_email_token_the_mail_is_composed_and_not_sent(self):
+        gh, sent = self.run_cleanup(FakePatchwork(["new"]), make_pr(15),
+                                    email_token=None)
+        self.assertEqual((gh.closed, sent), ([2935], []))
+        pw = FakePatchwork(["new"], entries={1: {"msgid": MISSING}})
+        self.assertLeftAlone(pw, make_pr(15), email_token=None)
+
+    # The mail is composed whole before the pull request is closed, by
+    # the EmailTool itself
+
+    def test_mail_that_cannot_be_composed(self):
+        self.assertLeftAlone(FakePatchwork(["new"]), make_pr(15),
+                             compose_error=RuntimeError("bad header"))
+
+    def test_pull_request_that_cannot_be_closed_gets_no_mail(self):
+        gh, sent = self.run_cleanup(FakePatchwork(["new"]), make_pr(15),
+                                    fail_close=(2935,), exit_code=(1,))
+        self.assertEqual((gh.closed, sent), ([], []))
+
+    def test_real_email_tool(self):
+        gh, sent = self.run_cleanup(
+            FakePatchwork(["accepted", "new"],
+                          fields={SID: {"name": "[BlueZ] s\u00e9rie"}}),
+            make_pr(15), real_email=True)
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertEqual(sent[0].receivers,
+                         ["list@example.com", "submitter@example.com"])
+        self.assertIn("\nIn-Reply-To: <1@example.com>\n", sent[0].raw)
+        self.assertIn("\nReply-To: list@example.com\n", sent[0].raw)
+
+    def test_real_email_tool_refuses_what_it_cannot_put_in_a_mail(self):
+        # Text that passes as a name, a message id or an address, and that
+        # the email library refuses: a second header smuggled into a
+        # header
+        more = "\nBcc: someone@example.com"
+        for fields, entries in (
+                ({"name": "the series" + more}, {}),
+                ({"submitter": {"email": "a@example.com" + more}}, {}),
+                ({}, {1: {"msgid": "<1@example.com>" + more}})):
+            with self.subTest(fields=fields, entries=entries):
+                pw = FakePatchwork(["accepted", "new"],
+                                   fields={SID: fields}, entries=entries)
+                self.assertLeftAlone(pw, make_pr(15), real_email=True)
+
+    def test_refused_mail_does_not_stop_the_others(self):
+        pw = FakePatchwork(
+            states={"1": ["new"], "2": ["new"]},
+            entries={101: {"msgid": "<x@example.com>\nBcc: a@example.com"}})
+        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2), real_email=True)
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    def test_unknown_state_does_not_stop_the_others(self):
+        pw = FakePatchwork(states={"1": ["new"], "2": ["new"]},
+                           patches={101: RuntimeError("GET 502")})
+        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    def test_unreadable_series_does_not_stop_the_others(self):
+        pw = FakePatchwork(states={"2": ["new"]}, series={"1": []})
+        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    # Pending patches: the pull request is closed and they are listed
+
+    def assertSeriesMail(self, mail, pr, title, pending):
+        self.assertEqual(mail.body, SERIES_MAIL.format(
+            title=title, url=pr.html_url, created_at=pr.created_at,
+            pending=pending))
+        self.assertEqual(mail.subject, "RE: " + title)
+        self.assertEqual(mail.headers["In-Reply-To"], "<1@example.com>")
+        self.assertEqual(mail.headers["References"], "<1@example.com>")
+        self.assertEqual(mail.headers["Reply-To"], "list@example.com")
+        self.assertEqual(mail.receivers,
+                         ["list@example.com", "submitter@example.com"])
+
+    def test_pending_series(self):
+        pr = make_pr(15)
+        gh, sent = self.run_cleanup(FakePatchwork(["new", "new"]), pr)
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertSeriesMail(sent[0], pr, "[BlueZ,1/2] the series",
+                              "   patch 1\n   patch 2")
+
+    def test_pending_series_of_one_patch(self):
+        pr = make_pr(15)
+        gh, sent = self.run_cleanup(FakePatchwork(["new"]), pr)
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertSeriesMail(sent[0], pr, "[BlueZ,1/1] the series",
+                              "   patch 1")
+
+    def assertListsOnly(self, pw, pending):
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertEqual(self.listed(sent[0]), pending)
+        self.assertNotIn("never", sent[0].body)
+        # In the thread of the series, also when patch 1 is not pending
+        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")
+
+    def test_series_with_some_patches_pending(self):
+        self.assertListsOnly(
+            FakePatchwork(["accepted", "accepted", "new", "new"]),
+            ["   patch 3", "   patch 4"])
+
+    def test_partly_rejected_series(self):
+        self.assertListsOnly(FakePatchwork(["rejected", "new"]),
+                             ["   patch 2"])
+
+    def test_partly_archived_series(self):
+        self.assertListsOnly(FakePatchwork(["new", "new"], archived=(1,)),
+                             ["   patch 2"])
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

## 8. Pull request B: the commits in full

### B, commit 1

```diff
patchwork: don't take a malformed answer for fewer series

get_all() iterates over whatever a page decodes to. An answer that is not
a list is then not noticed: an object like {} or {"detail": "..."} gives
no items or its keys, an empty string gives no items.

get_series_by_state() skips a patch that has no 'series' field, although
patchwork always sends that list, empty for a patch that is in no series.
If no other new patch names that series, it is then missing from the
result. And what get_series() returns for a series is taken as it comes,
while sync_patchwork finds a series by the id in it, compared as a
number: a series answered with another id, or with its id as a string, is
missing from the result as well.

cleanup_pullrequest() in sync_patchwork closes the pull request of every
series that is not in the result of get_series_by_state() and deletes its
branch, and a closed pull request is not created again. So an answer that
cannot be read must not read as "no series" or as "fewer series". Raise
instead: that ends the run with an error and closes nothing. A patch
without an id and a series named without a numeric id are refused too:
they do not shorten the result by themselves, but such an answer is not
what patchwork sends.

This cannot tell a well-formed list that is too short from a true one.


diff --git a/libs/patchwork.py b/libs/patchwork.py
index 6aeb3c8..dd5d48b 100755
--- a/libs/patchwork.py
+++ b/libs/patchwork.py
@@ -78,7 +78,12 @@ class Patchwork():
 
         response = self._get(f'{type}/?{params}')
         while response:
-            for entry in response.json():
+            # A page that is not a list is not an answer. Taken as it
+            # comes, it gives no items at all or the keys of an object.
+            page = response.json()
+            if not isinstance(page, list):
+                raise ValueError(f"PW GET {type}: the answer is not a list")
+            for entry in page:
                 items.append(entry)
 
             if 'Link' not in response.headers:
@@ -148,15 +153,33 @@ class Patchwork():
             return series
 
         for patch in patches:
-            # Skip if patch has no series
-            if 'series' not in patch:
-                continue
+            # A patch can be in no series, but it always says so with an
+            # empty list. Without the list or without an id this is not a
+            # patch, and skipping it would drop its series from the result.
+            if not isinstance(patch, dict) or \
+               type(patch.get('id', None)) is not int or \
+               not isinstance(patch.get('series', None), list):
+                raise ValueError("PW patch without an id or the list of its series")
 
             for series in patch['series']:
+                # sync_patchwork keeps the PR of a series by the id of what
+                # is returned here, compared as a number. A series without
+                # such an id, or answered with another one, would be dropped
+                # from the result as well.
+                sid = series['id'] if isinstance(series, dict) and \
+                    'id' in series else None
+                if type(sid) is not int:
+                    raise ValueError(f"PW patch {patch['id']}: series id {sid!r}")
+
                 # Check if series id already exist
-                if series['id'] not in series_ids:
-                    series_ids.append(series['id'])
-                    series_list.append(self.get_series(series['id']))
+                if sid not in series_ids:
+                    detail = self.get_series(sid)
+                    if not isinstance(detail, dict) or \
+                       type(detail.get('id', None)) is not int or \
+                       detail['id'] != sid:
+                        raise ValueError(f"PW GET series/{sid}: not that series")
+                    series_ids.append(sid)
+                    series_list.append(detail)
 
         return series_list
 
```

### B, commit 2

```diff
patchwork: return an empty list when no patch is new

get_series_by_state() returns 'series' when no patch is in the given
state. That name is not assigned at that point, so the call fails with an
UnboundLocalError and sync_patchwork ends with an error whenever no patch
at all is new in the project.

Return the empty list.


diff --git a/libs/patchwork.py b/libs/patchwork.py
index dd5d48b..0a91d2f 100755
--- a/libs/patchwork.py
+++ b/libs/patchwork.py
@@ -150,7 +150,7 @@ class Patchwork():
 
         patches = self.get_patches_by_state(state, archived)
         if len(patches) == 0:
-            return series
+            return series_list
 
         for patch in patches:
             # A patch can be in no series, but it always says so with an
```

### B, commit 3

```diff
sync_patchwork: clean up the pull requests when no series is new

When no series is new, main() returns before cleanup_pullrequest(). The
pull requests of the series that were applied, superseded or archived
last then stay open with their branches until some other series turns up
as new.

Run the cleanup in that case as well. With no new series, every pull
request whose title carries a [PW_SID:...] mark is closed and its branch
is deleted. The other pull requests are not touched.

Since the first commit of this series an answer of patchwork that is not
a list of patches naming their series ends the run with an error, so it
is not taken for "no new series". A well-formed empty list is taken at
its word, as a well-formed shorter list already is.


diff --git a/sync_patchwork.py b/sync_patchwork.py
index 4e6b790..4085010 100755
--- a/sync_patchwork.py
+++ b/sync_patchwork.py
@@ -473,13 +473,13 @@ def main():
     # Process the series, state 1 = NEW
     new_series = ci_data.pw.get_series_by_state(1)
     if len(new_series) == 0:
-        log_info("No new patches/series found. Done. Exit")
-        return
+        log_info("No new patches/series found")
 
     # Process Series
     failed = run_series(ci_data, new_series)
 
-    # Cleanup PR
+    # Cleanup PR. With no new series, the PRs created from a series are
+    # all closed.
     failed += cleanup_pullrequest(ci_data, new_series)
 
     log_debug("----- DONE -----")
```

### B, commit 4

```diff
tests: add tests for sync_patchwork with no new series

Check the answers of patchwork that get_all() and get_series_by_state()
accept and refuse, and run main() with a fake GitHub, over a given list
of new series and over answers of patchwork: with no new series the pull
requests created from a series are closed and the others are kept, and an
answer that cannot be read closes nothing.

No network and no token is needed, only what the scripts import (PyGithub
and requests):

  python3 -m unittest discover -s tests


diff --git a/tests/test_sync_patchwork.py b/tests/test_sync_patchwork.py
new file mode 100644
index 0000000..a4258ea
--- /dev/null
+++ b/tests/test_sync_patchwork.py
@@ -0,0 +1,297 @@
+#!/usr/bin/env python3
+"""Tests for what sync_patchwork.py does when no series is new, with fake
+answers of patchwork and a fake GitHub.
+
+They need no network and no token:
+
+    python3 -m unittest discover -s tests
+"""
+import os
+import sys
+import unittest
+from types import SimpleNamespace
+from unittest import mock
+
+sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
+
+import sync_patchwork  # noqa: E402
+from libs.patchwork import Patchwork  # noqa: E402
+
+SERVER = "https://patchwork.example.com"
+NEW_PATCHES = f"{SERVER}/api/patches/?project=395&state=1&archived=false&"
+
+
+class Answer:
+    """What Patchwork._request() returns: a decoded body and the headers."""
+
+    def __init__(self, body, next_url=None):
+        self.body = body
+        self.headers = {}
+        if next_url:
+            self.headers["Link"] = f'<{next_url}>; rel="next"'
+
+    def json(self):
+        return self.body
+
+
+def make_pw(answers):
+    """A Patchwork object that is not connected to anything: _request()
+    hands out the answers by their URL."""
+    pw = Patchwork.__new__(Patchwork)
+    pw._server = SERVER
+    pw._api = "/api"
+    pw._project_id = 395
+    pw.asked = []
+
+    def request(url):
+        pw.asked.append(url)
+        answer = answers[url]
+        if isinstance(answer, Exception):
+            raise answer
+        return answer
+
+    pw._request = request
+    return pw
+
+
+def series_url(sid):
+    return f"{SERVER}/api/series/{sid}/"
+
+
+class GetAllTest(unittest.TestCase):
+
+    def test_pages_are_joined(self):
+        pw = make_pw({
+            NEW_PATCHES: Answer([{"id": 1}, {"id": 2}], SERVER + "/page2"),
+            SERVER + "/page2": Answer([{"id": 3}]),
+        })
+        self.assertEqual(pw.get_patches_by_state(1),
+                         [{"id": 1}, {"id": 2}, {"id": 3}])
+
+    def test_empty_list(self):
+        pw = make_pw({NEW_PATCHES: Answer([])})
+        self.assertEqual(pw.get_patches_by_state(1), [])
+
+    def test_answer_that_is_not_a_list(self):
+        for body in ({}, {"detail": "Bad Gateway"}, "", "Bad Gateway",
+                     None, 0):
+            with self.subTest(body=body):
+                pw = make_pw({NEW_PATCHES: Answer(body)})
+                with self.assertRaises(ValueError):
+                    pw.get_patches_by_state(1)
+
+    def test_later_page_that_is_not_a_list(self):
+        pw = make_pw({
+            NEW_PATCHES: Answer([{"id": 1}], SERVER + "/page2"),
+            SERVER + "/page2": Answer({}),
+        })
+        with self.assertRaises(ValueError):
+            pw.get_patches_by_state(1)
+
+
+class SeriesByStateTest(unittest.TestCase):
+
+    def test_no_new_patch(self):
+        pw = make_pw({NEW_PATCHES: Answer([])})
+        self.assertEqual(pw.get_series_by_state(1), [])
+
+    def test_series_of_the_new_patches(self):
+        pw = make_pw({
+            NEW_PATCHES: Answer([
+                {"id": 1, "series": [{"id": 7}]},
+                {"id": 2, "series": [{"id": 7}]},
+                {"id": 3, "series": []},
+                {"id": 4, "series": [{"id": 8}]},
+            ]),
+            series_url(7): Answer({"id": 7, "name": "seven"}),
+            series_url(8): Answer({"id": 8, "name": "eight"}),
+        })
+        self.assertEqual(pw.get_series_by_state(1),
+                         [{"id": 7, "name": "seven"},
+                          {"id": 8, "name": "eight"}])
+        self.assertEqual(pw.asked,
+                         [NEW_PATCHES, series_url(7), series_url(8)])
+
+    def test_patch_without_the_list_of_its_series(self):
+        good = {"id": 1, "series": [{"id": 7}]}
+        for bad in ({"id": 2}, {"id": 2, "series": None},
+                    {"id": 2, "series": {}}, {"id": 2, "series": "7"},
+                    "patch", None, 7):
+            with self.subTest(patch=bad):
+                pw = make_pw({NEW_PATCHES: Answer([good, bad]),
+                              series_url(7): Answer({"id": 7})})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_patch_without_an_id(self):
+        for bad in ({"series": []}, {"id": None, "series": []},
+                    {"id": "2", "series": []}, {"id": True, "series": []}):
+            with self.subTest(patch=bad):
+                pw = make_pw({NEW_PATCHES: Answer([bad])})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_series_without_a_usable_id(self):
+        # sync_patchwork keeps a pull request by comparing this id as a
+        # number: "7" would not keep the pull request of the series 7
+        for bad in ({}, {"id": None}, {"id": "7"}, {"id": 7.0},
+                    {"id": True}, "7", None, 7):
+            with self.subTest(series=bad):
+                pw = make_pw({NEW_PATCHES: Answer([{"id": 1,
+                                                    "series": [bad]}]),
+                              series_url(7): Answer({"id": 7})})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_answer_for_another_series(self):
+        for detail in ({"id": 8}, {"id": "7"}, {"name": "seven"}, {},
+                       [], None, "seven", {"id": True}):
+            with self.subTest(detail=detail):
+                pw = make_pw({NEW_PATCHES: Answer([{"id": 1,
+                                                    "series": [{"id": 7}]}]),
+                              series_url(7): Answer(detail)})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_patchwork_cannot_be_read(self):
+        pw = make_pw({NEW_PATCHES: RuntimeError("GET 502")})
+        with self.assertRaises(RuntimeError):
+            pw.get_series_by_state(1)
+
+
+class FakeGithub:
+    def __init__(self, prs, fail=()):
+        self.prs = prs
+        self.fail = fail
+        self.closed = []
+
+    def get_prs(self, force=False):
+        return list(self.prs)
+
+    def close_pr(self, number):
+        if number in self.fail:
+            raise RuntimeError("PATCH 502")
+        self.closed.append(number)
+
+
+def make_pr(number, sid=None):
+    title = f"[PW_SID:{sid}] the series" if sid else "A change of someone"
+    return SimpleNamespace(number=number, title=title)
+
+
+class SyncTest(unittest.TestCase):
+    PRS = (make_pr(1, sid=7), make_pr(2, sid=8), make_pr(3))
+
+    def run_sync(self, new_series=None, fail=(), answers=None):
+        """Run main() with the given answer of get_series_by_state(), an
+        exception included, or with the real get_series_by_state() over
+        the given answers of patchwork. Returns the fake GitHub and the
+        exit code."""
+        gh = self.gh = FakeGithub(self.PRS, fail)
+
+        def get_series_by_state(state):
+            self.assertEqual(state, 1)
+            if isinstance(new_series, Exception):
+                raise new_series
+            return new_series
+
+        pw = SimpleNamespace(get_series_by_state=get_series_by_state)
+        if answers is not None:
+            pw = make_pw(answers)
+        ci_data = SimpleNamespace(
+            gh=gh, src_dir=".", pw=pw,
+            config={"space": "user", "space_details": {"user": {}}})
+        args = SimpleNamespace(config="config.json", repo="bluez/bluez",
+                               src_dir=".", branch="master", space="user",
+                               dry_run=False, disable_pr=False)
+        code = None
+        with mock.patch.multiple(
+                sync_patchwork, init_logger=mock.DEFAULT,
+                # main() only takes a directory name from it
+                tempfile=mock.DEFAULT,
+                parse_args=mock.Mock(return_value=args),
+                check_args=mock.Mock(return_value=True),
+                Context=mock.Mock(return_value=ci_data),
+                # The series themselves are not the subject here
+                run_series=mock.Mock(return_value=0)):
+            try:
+                sync_patchwork.main()
+            except SystemExit as e:
+                code = e.code
+        return gh, code
+
+    def test_no_new_series(self):
+        gh, code = self.run_sync([])
+        self.assertEqual(gh.closed, [1, 2])
+        self.assertIn(code, (None, 0))
+
+    def test_pr_of_a_new_series_is_kept(self):
+        gh, code = self.run_sync([{"id": 8, "name": "eight"}])
+        self.assertEqual(gh.closed, [1])
+        self.assertIn(code, (None, 0))
+
+    def test_all_series_new(self):
+        gh, code = self.run_sync([{"id": 7}, {"id": 8}])
+        self.assertEqual(gh.closed, [])
+        self.assertIn(code, (None, 0))
+
+    def test_unreadable_answer_closes_nothing(self):
+        for error in (ValueError("not a list"), RuntimeError("GET 502")):
+            with self.subTest(error=error):
+                with self.assertRaises(type(error)):
+                    self.run_sync(error)
+                self.assertEqual(self.gh.closed, [])
+
+    def test_failed_close_does_not_stop_the_others(self):
+        gh, code = self.run_sync([], fail=(1,))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(code, 1)
+
+    # The same over the answers of patchwork, through the real
+    # get_series_by_state()
+
+    def test_answers_no_new_patch(self):
+        gh, code = self.run_sync(answers={NEW_PATCHES: Answer([])})
+        self.assertEqual(gh.closed, [1, 2])
+        self.assertIn(code, (None, 0))
+
+    def test_answers_one_series_new(self):
+        gh, code = self.run_sync(answers={
+            NEW_PATCHES: Answer([{"id": 1, "series": [{"id": 7}]}]),
+            series_url(7): Answer({"id": 7, "name": "seven"})})
+        self.assertEqual(gh.closed, [2])
+        self.assertIn(code, (None, 0))
+
+    def test_answers_that_cannot_be_trusted_close_nothing(self):
+        new_7 = Answer([{"id": 1, "series": [{"id": 7}]}])
+        for name, answers in (
+                ("the list is an object", {NEW_PATCHES: Answer({})}),
+                ("the list is a string", {NEW_PATCHES: Answer("")}),
+                ("a later page is an object",
+                 {NEW_PATCHES: Answer([], SERVER + "/page2"),
+                  SERVER + "/page2": Answer({})}),
+                ("the list cannot be read",
+                 {NEW_PATCHES: RuntimeError("GET 502")}),
+                ("a patch without its series", {NEW_PATCHES: Answer(
+                    [{"id": 1, "series": [{"id": 7}]}, {"id": 2}]),
+                    series_url(7): Answer({"id": 7})}),
+                ("a patch without an id",
+                 {NEW_PATCHES: Answer([{"series": []}])}),
+                ("the series id is a string", {NEW_PATCHES: Answer(
+                    [{"id": 1, "series": [{"id": "7"}]}]),
+                    series_url("7"): Answer({"id": "7"})}),
+                ("the series is answered with another one",
+                 {NEW_PATCHES: new_7, series_url(7): Answer({"id": 8})}),
+                ("the series is answered with its id as a string",
+                 {NEW_PATCHES: new_7, series_url(7): Answer({"id": "7"})}),
+                ("the series cannot be read",
+                 {NEW_PATCHES: new_7,
+                  series_url(7): RuntimeError("GET 502")})):
+            with self.subTest(name):
+                with self.assertRaises((ValueError, RuntimeError)):
+                    self.run_sync(answers=answers)
+                self.assertEqual(self.gh.closed, [])
+
+
+if __name__ == "__main__":
+    unittest.main(verbosity=2)
```

## 9. The two pull request texts

### A

> **Pull request A. Title:** cleanup_pr: don't tell submitters that an applied series was never applied
>
> **Body:**
>
> On 2026-12-12 at 08:23 UTC the CI closed bluez/bluez#2935 and mailed:
>
> > This series was picked up by the CI more than 2 weeks ago and the pull
> > request created for it is still open, which means the series was never
> > applied to the tree.
>
> Patchwork had reported that patch as applied on 2026-12-11 at 16:40 UTC (`766f9ec42a39`).
>
> `cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of a series that has no new patch, without a mail, but it runs after the cleanup. Here the [Sync run before the mail](https://github.com/bluez/bluez/actions/runs/48825494483) started at 16:29 UTC on 2026-12-11, eleven minutes before patchwork's report, and the [next one](https://github.com/bluez/bluez/actions/runs/48951866457) nearly 16 hours later. The pull request crossed the age limit in between, so the cleanup handled it first.
>
> **The first commit** reads the state of the patches, with the condition `sync_patchwork.py` uses (new and not archived).
> - If no patch meets it, no mail is sent and the pull request is left to the cleanup of `sync_patchwork.py`, which closes it and deletes its branch when that cleanup runs (see the limit below).
> - If the series or a patch cannot be read, or the answer is not what patchwork sends for them or is about another series or patch, the cleanup step leaves the pull request alone and goes on. That is logged as an error and does not fail the step, so that the patchwork step after it still runs.
> - This changes one existing case: a series that could not be read had its pull request closed without a mail.
>
> **The second commit** changes the mail. It no longer says that the series was never applied, which the CI cannot know: a patch that patchwork has as new can be in the tree.
> - bluez/bluez#2926 is v4 of a series whose four changes are in bluez.git in commits dated 2026-11-25. Patchwork matched the commits to v3 and reported "no matching commit" for v4's patches 3 and 4, where a comment is laid out differently. They stayed new, and the mail of 2026-12-11 said the series was never applied.
> - It happened repeatedly in the ten days I looked at. Of the 24 such mails on the list from 2026-12-03 to 12-12, at least seven were about series whose changes, in whole or in part, were public in bluez.git before the mail: bluez/bluez#2935, bluez/bluez#2926, bluez/bluez#2851, bluez/bluez#2856 and bluez/bluez#2872 in full, six of the seven patches of bluez/bluez#2930, and bluez/bluez#2925 with one line different (`strcmp` in the patch, `strcasecmp` in the commit). Only bluez/bluez#2935 had no patch listed as new, so the state check alone would have stopped one of the seven.
>
> When an email configuration is present, the whole mail is composed before the pull request is closed and sent only after it. If it cannot be composed from what patchwork sent, the pull request is left alone in that run instead of being closed without its mail. For bluez/bluez#2926 the mail would read:
>
> ```
> This is an automated email and please do not reply to this email.
>
> Dear Submitter,
>
> This series was picked up by the CI more than 2 weeks ago and the pull
> request created for it was still open.
>
>    Series:       [BlueZ,v4,1/4] shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
>    Pull Request: https://github.com/bluez/bluez/pull/2926
>    Created:      2026-11-25 22:47:39+00:00
>
> When the CI checked, patchwork listed the following as new:
>
>    [BlueZ,v4,3/4] bap: Don't leak the io of a PA sync that failed
>    [BlueZ,v4,4/4] bap: Close a pending PA or BIG sync when a sink session ends
>
> The pull request has been closed and the CI takes no further action on
> this series.
>
> If any of the above has not been applied and should still be considered,
> it must be resent to the Linux Bluetooth mailing list
> (linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
>
> ---
> Regards,
> Linux Bluetooth
> ```
>
> **The third commit** adds unit tests for `cleanup_pr.py` with fake GitHub, Patchwork and email objects (`python3 -m unittest discover -s tests`).
>
> Pull requests opened by people are handled as before.
>
> **An existing limit of the sync, with a changed outcome here.** `sync_patchwork.py` does not get to its cleanup when no patch at all is new in the project: `get_series_by_state()` returns a name that is not assigned, and `main()` returns before `cleanup_pullrequest()`. In that case the pull request of an applied series now stays open until some patch is new, where before it was closed with the false mail. I reproduced it. The fix for that path changes when pull requests are closed, so it is not in this pull request: I am opening it as a separate draft, "sync_patchwork: clean up the pull requests when no series is new".
>
> **Why the two steps are not swapped instead.** The order is set in the workflows of the repositories that use this action, and swapping would not help the series whose patches stay new in patchwork.
>
> <details>
> <summary>Testing</summary>
>
> Besides the unit tests, I ran the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network. The data is the 24 series above. Each patch's state at the time of its mail is reconstructed from commit and repost dates, not recorded.
>
> - Unmodified, the action closes the 24 pull requests and sends the 24 mails it really sent (compared after normalizing their `Created:` line, which the replay shifts).
> - With these commits there is no mail for bluez/bluez#2935, which `sync_patchwork.py` then closes, deleting its branch. The other 23 mails go to the same recipients in the same threads and list the patches that count as new.
> - With patchwork answering 502 for one series during the cleanup, that pull request was left open and the others were handled as usual; the next run without the error closed it with its mail. When the error lasted into the patchwork step, that step failed, as it does unmodified.
> - With one series and its patches removed from patchwork (404), the cleanup left its pull request and `sync_patchwork.py` closed it.
>
> It was not run on GitHub itself. I can share the replay setup.
>
> </details>

### B, a draft

> **Pull request B, opened as a draft. Title:** sync_patchwork: clean up the pull requests when no series is new
>
> **Body:**
>
> **Why a draft.** This changes when pull requests are closed, and one part of it is a decision for you ("What this does not solve" below). It is the fix for the limit named in the pull request "cleanup_pr: don't tell submitters that an applied series was never applied". The two are independent: each applies and passes its tests alone. I have not seen this state in production: the [Sync run of 2026-12-12](https://github.com/bluez/bluez/actions/runs/48951866457) processed 168 series, and patchwork listed over 400 new patches in the project on 2026-12-14. I reproduced it in a local replay of the action.
>
> When no patch at all is new in the project, the Sync step fails, and no pull request is closed:
>
> - `Patchwork.get_series_by_state()` returns `series`, a name that is not assigned at that point (`UnboundLocalError`);
> - with that fixed, `sync_patchwork.main()` returns before `cleanup_pullrequest()`.
>
> So the pull requests of the last series to be applied, superseded or archived stay open with their branches until some other series turns up as new.
>
> **Commits 2 and 3** fix those two places: an empty list is returned, and the cleanup runs with it.
>
> **Commit 1 comes first because of what commit 3 makes possible.** With no new series, `cleanup_pullrequest()` closes every pull request created from a series and deletes its branch, and a closed pull request is not created again. Today an answer of patchwork that is not a list is not noticed by `get_all()`: `{}` or an empty string gives no items. And `get_series_by_state()` skips a patch that has no `series` field, and does not check the id of a series, in the patch or in the answer for it, although the cleanup compares that id as a number. Each of these drops a series from the result. With the two lines fixed and nothing else, such an answer reads as "no new series" or as fewer series. I ran that: with every pull request one day old and the list of new patches answered by `200` and `{}`, the step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them for series with every patch new. Commit 1 makes these cases an error, so the run fails and closes nothing. For `{}` that is what happens today, by accident of the undefined name. A patch without its `series` field is skipped today, and when no other new patch names its series, the pull request of that series can be closed: commit 1 corrects that as well.
>
> **Commit 4** adds unit tests (`python3 -m unittest discover -s tests`): the answers `get_all()` and `get_series_by_state()` accept and refuse, and `main()` with a fake GitHub.
>
> **What this does not solve, and a decision for you.** Commit 3 extends the cleanup to the case of no new series at all. The list of new patches can be well-formed and wrong (an empty list, a page that is not followed), and no check of its form can see that. The cleanup already trusts a list that is merely too short; with an empty one, every pull request made from a series is closed and its branch deleted. I ran that as well: `200` and `[]` while the patches are new closes all 24. The sync closes pull requests in a dry run too (`f102fd6`, 2022), so this holds for a dry run as well. Whether each closure should first be confirmed by reading that series' patches is your decision. I can add that, or cut this pull request down to commit 1, which stands by itself: it keeps a malformed answer from closing pull requests today.
>
> **Relation to the mail fix.** That pull request leaves a series with no new patch to this cleanup. With only that one, the pull request of an applied series stays open while no patch is new. With only this one, it is still closed by the age check with the old mail.
>
> **Testing.** I ran the whole action in the CI image (`cleanup`, then `patchwork`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network, with patchwork holding no new patch:
> - unmodified: the patchwork step fails;
> - with these commits: it exits 0, and closes the pull request of an applied series that is one day old, deleting its branch. An old one is still closed first by the age check, unless the mail fix is in as well.
>
> It was not run on GitHub itself. I can share the replay setup.
