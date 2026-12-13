# X9, the BlueZ CI bot: round-3 review request. Two patch sets, one document

**Self-contained.** Everything a reviewer needs is on this page: the defect, both patch sets in full, their tests
and results, and the two pull request texts. Nothing is posted upstream; the pull requests are opened by the
project's owner after the review rounds.

**What is new since round 2.** Round 2 found that our fix relied on a part of the bot that does not work when no
patch is new, and that the obvious repair of that part is dangerous. So there are now two patch sets:

- **Pull request A, the mail fix** (three commits, reworked): the bot no longer tells a submitter that an applied
  series "was never applied".
- **Pull request B, the sync fix** (four commits, new): the bot's sync step no longer fails when no patch is new,
  and closes the pull requests left to it, without treating a broken answer as "nothing is new".

They are shown together because they are connected, and because one decision is open and is yours to inform:
**should they go upstream as two pull requests or as one?** Section 7 puts it as a question.

**Please answer** the questions of section 9. A verdict for each patch set (submit as is / submit after changes /
do not submit), and any correction at all, are welcome. Disagree where you disagree.

Upstream: `github.com/bluez/action-ci`, branch `main`, base `c7d077f185cd` (2026-11-12). The bot is a GitHub
Action; `bluez/bluez` and `bluez/bluetooth-next` run it from `main` on a schedule, so a merge is live at the next
run.

## 1. The defect

The bot mirrors each patch series from patchwork as a pull request, to run the CI on it. Two of its steps matter
here; `bluez/bluez`'s workflow runs them in this order:

1. **`cleanup` (`cleanup_pr.py`).** A pull request made from a series is closed once it is over 14 days old, and
   the submitter is mailed: "This series was picked up by the CI more than 2 weeks ago and the pull request created
   for it is still open, which means the series was never applied to the tree. … it must be resent". Only the age
   is read.
2. **`patchwork` (`sync_patchwork.py`).** It asks patchwork for the patches that are new and not archived, makes
   pull requests for their series, and closes every other series' pull request, deleting its branch, with no mail.

So an applied series gets the false mail when patchwork's state changes between two runs and the pull request
passes the age limit before the next one. That happened to a patch of ours (times in UTC):

| | |
|---|---|
| 2026-12-11 16:29 | a Sync run starts |
| 2026-12-11 16:40 | patchwork marks the patch accepted (`766f9ec42a39`) and says so on the list |
| 2026-12-12 08:22 | the next Sync run starts (the schedule is every 5 minutes; GitHub starts it far less often) |
| 2026-12-12 08:23 | pull request 2935 is closed; the mail says "never applied" |

**There is a second way to the same false mail,** and it is the commoner one: a patch that patchwork has as new
can be in the tree. Patchwork matches commits to patches by content. When the maintainer applies another version of
a series, or touches a patch up, the patches of the version the pull request was made from stay "new" for good.
Section 6 has the count: of the 24 such mails between 2026-12-03 and 12-12, seven were about changes that were in
the tree by commit date, and for six of those patchwork still listed patches as new.

## 2. What changed since round 2

The findings and what was done with each are in
`reviews/2026-12-13T0230Z-x9-round2-findings-and-checks.md`. In short:

| Round-2 finding | Now |
|---|---|
| The sync's cleanup is not reached when no patch is new | Patch set B; A's commit message and pull request text state the limit |
| The two-line repair of that would close everything on a broken answer | B's first commit refuses such answers; the replay shows the two-line repair doing it |
| "2926 was partly applied" was false; "23 hours" did not follow | Corrected everywhere; commit 2's example is rewritten |
| The 20 tests passed with the type checks removed | 23 tests for A, 13 for B; ten variants with one check removed each all fail them |
| A patch name read after the close; a non-series answer raising | Names come from the series and are checked before the close; such an answer waits |
| The mail's plural, tense and standing claim | "the following", "any of the above … it", "was still open", "When the CI checked" |
| The replay claimed more than it ran | Its report states its reconstruction and normalisation; five new scenarios |

## 3. Pull request A: the mail fix

Branch `cleanup-pr-check-patch-state`, three commits on `c7d077f185cd`. The full commits are in section 10.

**The decision** (`update_pull_request()`, for a series pull request over 14 days old):

| What patchwork answers | What the bot does |
|---|---|
| The series or a patch cannot be read, or the answer is not what patchwork sends (not a series; a patch without a state, with a blank or non-text state, or without a true/false `archived`; a pending patch without a name) | Nothing. Logged as an error; tried again on the next run. The step does not fail |
| No patch is new and not archived | Nothing. Left to the sync step, which closes it and deletes its branch (see the limit below) |
| Some patch is new and not archived | The pull request is closed and the mail sent, listing those patches |

**The limit of A alone:** when no patch at all is new in the project, the sync step fails before its cleanup (B's
subject), so the pull request of an applied series stays open until some patch is new. Before A it was closed with
the false mail.

**The mail** (commit 2), with the three points on which round 2 was split:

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

- "the CI takes no further action on this series" is kept (four of six reviewers; it is true: a closed pull
  request is never created again for the same series id).
- "must be resent" is kept (it is the maintainer's own wording in this file).
- No sentence about patchwork lagging behind the tree: for a patch that patchwork never matches it would be wrong.

**Unit tests** (`tests/test_cleanup_pr.py`, 23 tests, several with many sub-cases; run in the bot's image, no network):

| revision | failing tests |
|---|---|
| `main` | 21 of 23 (all but the two that concern other pull requests) |
| commit 1 | 7: those that check the mail's text, its list, and the name check |
| commit 2 | none |

**One check removed at a time** (scratch commits, never proposed), all caught:

| removed from A | failures reported |
|---|---|
| the type check of state and archived | 22 |
| the blank-state condition | 4 |
| the series shape check | 8 |
| the name check | 5 |
| names taken from the series (taken from the patch answer instead) | 6 |
| the archived condition | 2 |

## 4. Pull request B: the sync fix

Branch `sync-empty-new-series`, four commits on `c7d077f185cd`, independent of A (it applies and passes alone).

**The defect.** With no new patch in the project:
- `libs/patchwork.py`, `get_series_by_state()`: `if len(patches) == 0: return series` returns a name that is not
  assigned. The step fails with `UnboundLocalError`.
- `sync_patchwork.py`, `main()`: with that fixed, `if len(new_series) == 0: … return` leaves before
  `cleanup_pullrequest()`.

**Why B is not those two lines.** `cleanup_pullrequest()` closes every series pull request whose series is not in
the list it is given, and deletes the branch. A closed pull request is not made again. So whatever turns an answer
into an empty or a shorter list closes pull requests for good:
- `get_all()` runs `for entry in response.json()` on any body. `{}` and `""` give no items; an error object gives
  its keys.
- `get_series_by_state()` skips a patch that has no `series` field, so its series is missing from the result.
  Patchwork always sends that field, as an empty list when the patch is in no series.

Today the undefined name stops the first case by accident. The two-line repair removes that accident.

**The commits:**

| | |
|---|---|
| 1 `patchwork: don't take a malformed answer for an empty one` | A page that is not a list raises. A patch without the list of its series raises. The run then fails and closes nothing |
| 2 `patchwork: return an empty list when no patch is new` | `return series_list` |
| 3 `sync_patchwork: clean up the pull requests when no series is new` | The early return goes; the cleanup runs with the empty list |
| 4 `tests: add tests for sync_patchwork with no new series` | `tests/test_sync_patchwork.py`, 13 tests |

**Unit tests** (`tests/test_sync_patchwork.py`, 13 tests):

| revision | failing tests |
|---|---|
| `main` | 6 of 13 |
| commit 1 | 3 |
| commit 2 | 2 |
| commit 3 | none |

**One check removed at a time,** all caught: the page check (7 failures reported), the series-list check (7), the
empty return put back to `series` (1), the early return put back (2).

**What B does not do, and a design question.** After B, one *valid* empty answer (`200 []`) closes every series
pull request. That is right when it is true. If patchwork ever answered so by mistake, every open series would
lose its pull request for good; today that mistake only makes a run fail. A stronger form would confirm each
closure by reading that series' patches first (one more request per patch, once per pull request closed) and keep
the pull request when any is still new. It is not written; question 5 asks whether it should be.

## 5. The replay: the whole bot in a container

**What runs.** The bot's own `entrypoint.sh`, unmodified, both steps in `bluez/bluez`'s order, in the bot's own
image. It talks HTTPS and SMTP to stand-ins for `api.github.com`, `patchwork.kernel.org` and `smtp.gmail.com`
inside the container, with no network and no capabilities. A request the stand-ins do not know is recorded and
fails the comparison.

**The data.** The 24 series whose mails are in our copy of the list archive (it starts on 2026-12-03), with their
pull requests and 94 patches, read from patchwork, GitHub and the archive. Addresses are replaced and patch texts
dropped in the copy kept in the repository.

**Six variants of the bot:** unmodified; A's first commit; A; B alone; A then B; and the two-line repair of the
sync without B's checks, as a control.

**The report** (`contributions/X9-bluez-ci-bot-resend-mail/test/replay/RESULT-20261213.md`), as printed by the run:

```text
bot revisions: original c7d077f185cd8916c908b45100792d80e9c8541e; pull request A: commit 1 e723299bb76086796c3035852a6914cea002fc6d, all three 0caad19c7d2e4e9b3a9a44775870dcb00d8ba7ab; pull request B alone b4af9de348d3cec878d374dba15322d51025e439; A then B 556aa18c7e1293e55e20ffe3c315bdd0f7195204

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
  ok   no request the stand-ins did not know, in any of the 19 runs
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
  ok   both steps exit 0 in every run

pull requests A and B together, the same data:
  ok   the same closures, deletions and mails as with A alone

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

every pull request one day old, and patchwork answers the list of new patches with 200 and the body {}:
  ok   original: the patchwork step FAILS (the undefined name) and closes nothing
  ok   the two-line fix WITHOUT B's checks: the patchwork step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them series with every patch new
  ok   B: the patchwork step FAILS on the answer and closes nothing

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
       Created:      2026-11-27 23:57:57+00:00
    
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
       Created:      2026-11-27 19:00:09+00:00
    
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

## 6. How many mails were wrong: the patches against the tree

Round 2 knew of two wrong mails among the 24. Comparing the 91 patches that counted as new with BlueZ master
(`contributions/X9-bluez-ci-bot-resend-mail/test/tree-comparison-20261213.md` has the method and both tables):

| pull request | mail (UTC) | what was in the tree before it, by commit date |
|---|---|---|
| 2935 | 12-12 08:23 | its one patch, accepted in patchwork the day before |
| 2926 | 12-11 01:16 | all four changes, committed 11-25 from version 3; patchwork kept version 4's patches 3 and 4 as new |
| 2851 | 12-04 23:19 | its one patch, identical changed lines, committed 12-03 20:11 |
| 2856 | 12-05 21:32 | its one patch, identical changed lines, committed 12-03 20:11 |
| 2872 | 12-07 23:22 | its one patch, identical changed lines, committed 11-23 |
| 2930 | 12-11 16:30 | six of its seven patches, identical changed lines, committed 12-03 20:11 |
| 2925 | 12-11 01:16 | its one patch with one line different, committed 12-01 |

- **Seven of 24 mails said "never applied" about changes that were in the tree.** For six of them patchwork still
  had patches as new, so reading patchwork's state (A's first commit) silences only 2935. The other six are why
  A's second commit must come with it.
- **Limits.** Commit dates, not push times: the commits are dated between 27 hours (2851) and 15 days (2926) before
  their mails. For 75 of the 91 patches no commit of the same subject is in either tree, which does not show they are
  not applied. The weeks before 2026-12-03 are not surveyed. Three more series have commits dated after their
  mails; nothing shows those mails were wrong when sent.

## 7. The open question: two pull requests or one

Each patch set applies and passes its tests alone. What each combination does is in the replay's table "When no
patch at all is new" above. In words:

| Merged | An applied series over 14 days old, other patches new | The same, no patch new anywhere | A broken answer to the list of new patches |
|---|---|---|---|
| nothing (today) | false mail | false mail; the sync step fails | the sync step fails, closes nothing |
| A only | no mail; closed by the sync | no mail; **stays open** until a patch is new; the sync step fails as today | as today |
| B only | false mail | false mail; the sync step now passes | the sync step fails, closes nothing |
| A and B | no mail; closed by the sync | no mail; closed by the sync, branch deleted | the sync step fails, closes nothing |

The arguments made so far:
- **For two pull requests.** They are two defects with different risks: A changes what one mail says about one
  series; B changes when every series pull request may be closed. A maintainer can take either at its own time,
  and may know why the early return is there. A remark on B does not hold A. After reading the owner's remarks to
  that effect, all six round-2 reviewers preferred this.
- **For one pull request.** A hands a case to code that fails in one situation; with A alone a pull request stays
  open that used to be closed. Three reviewers first preferred one pull request with separate commits for that
  reason, and the repository has merged many multi-commit pull requests.
- **If two, in which order?** A first stops the false mails at once and leaves an open pull request in the rare
  empty case. B first changes nothing a submitter sees and makes A complete when it lands.

The owner decides this during the review rounds. Question 6 asks for your view with its reason.

## 8. Known limits, and what is not tested

- **Not run on GitHub, and not against the real services.** The stand-ins answer what the bot asks today.
- **The replay's patch states are reconstructed** (section 5's report says how). Section 6 shows the
  reconstruction is too kind to the bot: it counts as "new, so the mail was fair" patches whose changes were in
  the tree.
- **B's check cannot tell a true empty list from a wrong one** (`200 []`). See section 4.
- **A lasting patchwork error still fails the sync step,** with or without these patch sets, and while it lasts
  nothing is closed by it.
- **Branches of pull requests closed for age are left behind,** as today. Not addressed.
- **A closed pull request's mail can still fail to send** (SMTP); the pull request stays closed. As today.
- **The kernel side (`bluez/bluetooth-next`) was not replayed;** it runs the same two scripts.
- **One reviewer's round-2 report that the tests passed with the checks removed** was not re-run on the round-2
  code; the round-3 tests were built against that failure (sections 3 and 4).

## 9. Questions

1. **Verdict for A and for B,** each: submit as is, submit after changes, or do not submit.
2. **A's decision.** Is there still an answer of patchwork after which A closes without a mail, mails falsely, or
   fails the step? Is anything now refused that should be accepted?
3. **A's mail.** The text is in section 3 with the three points left as they were. Would you change any of them,
   and why?
4. **B's first commit.** Is it the right guard? Which broken answers would still pass as "no new series" or as
   fewer series?
5. **B's design question.** Should each closure be confirmed by reading that series' patches before closing: in
   B, as a later change, or not at all? Or should B stop at commit 2 (no crash, no new closing) and leave the rest
   to the maintainer?
6. **Two pull requests or one,** and in which order? Please give the reason that decides it for you.
7. **Section 6.** Is "seven of 24" stated with the right limits? Should the pull request text carry it, as it now
   does, or only the 2926 example?
8. **The tests.** What is not tested that should be? Is anything tested that only looks tested?
9. **The replay.** Does any sentence in this document or in the pull request texts claim more than was run?
10. **The commit messages and pull request texts** (sections 10 and 11): what would a maintainer send back?

## 10. The commits in full

### Pull request A (`cleanup-pr-check-patch-state`)

#### A, commit 1

```diff
cleanup_pr: check the patch state before closing a series PR

A pull request created from a patchwork series is closed once it is older
than 2 weeks, and the submitter is told that the series was never applied
and must be resent. Only the age is checked, so this is also sent for a
series that has been applied (UTC):

  2026-12-11 16:29  Sync workflow run starts
  2026-12-11 16:40  patchwork marks the patch accepted (766f9ec42a39)
  2026-12-12 08:22  next Sync workflow run starts
  2026-12-12 08:23  #2935 closed, "the series was never applied to the tree"

The cleanup of sync_patchwork closes the pull request of a series that
has no new patch anymore and deletes its branch, but sync_patchwork runs
after cleanup_pr. If the state changes between two runs and the pull
request crosses the age limit meanwhile, cleanup_pr handles it first, and
the branch is left behind as well. The runs are scheduled every 5 minutes
but can be many hours apart, as above.

Read the state of the patches first, with the condition sync_patchwork
uses to pick the series: new and not archived. If no patch is pending,
leave the pull request to sync_patchwork. The series is then applied,
superseded, rejected or the like, and there is nothing to resend.

If the series or a patch cannot be read, or the answer is not what
patchwork sends for them, do nothing and try again on the next run: such
an answer says nothing about the series. This changes the case of a
series that cannot be read, whose pull request was closed without a mail.

sync_patchwork doesn't get to its cleanup when no patch at all is new in
the project, so in that case the pull request stays open until one is.
That is not changed here.

Link: https://github.com/bluez/bluez/pull/2935


diff --git a/cleanup_pr.py b/cleanup_pr.py
index b38a4d2..c28b1b4 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -175,23 +175,56 @@ def get_archive_receivers(submitter=None):
 def get_series(pw_sid):
     """
     Get the patchwork series for the given series id. Returns None if the
-    series cannot be retrieved.
+    series cannot be retrieved or the answer is not a series.
     """
     if not pw or not pw_sid:
         return None
 
     try:
         series = pw.get_series(pw_sid)
+        if not isinstance(series, dict) or \
+           not isinstance(series.get('patches', None), list):
+            raise ValueError("not a series")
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
+            patch = pw.get_patch(patch_id)
+            state = patch['state']
+            archived = patch['archived']
+            if not isinstance(state, str) or not state.strip() or \
+               not isinstance(archived, bool):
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
@@ -345,16 +378,25 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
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
+                # Applied, superseded, rejected, etc.: there is nothing to
+                # resend. The cleanup of sync_patchwork closes the PR of a
+                # series that has no new patch and deletes its branch.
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

#### A, commit 2

```diff
cleanup_pr: report the patches that patchwork has as new

The mail sent when the pull request of a series is closed says that the
series was never applied to the tree. The CI doesn't know that: it knows
that its pull request is old and what patchwork says about the patches.
And a patch that is new in patchwork can be in the tree.

  https://github.com/bluez/bluez/pull/2926

is v4 of a series whose 4 changes are in bluez.git since 2026-11-25:

  9de52c6b51c4 shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
  b0ffc6b9241f unit/test-bap: Check that a broadcast sink PAC can be removed
  2d690b7b42ed bap: Don't leak the io of a PA sync that failed
  79162c108911 bap: Close a pending PA or BIG sync when a sink session ends

Patchwork matched the 4 commits to the patches of v3. For v4 it found no
matching commit for 3/4 and 4/4, where a comment is laid out differently,
so those stay new, and on 2026-12-11 the mail about v4 said that the
series was never applied.

List the patches that patchwork had as new when the CI looked, and ask to
resend what has not been applied. Take the names from the series and
check them before the pull request is closed, so that a bad answer cannot
leave a closed pull request without its mail.


diff --git a/cleanup_pr.py b/cleanup_pr.py
index c28b1b4..79f48a9 100755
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
@@ -218,6 +221,11 @@ def get_pending_patches(series):
                not isinstance(archived, bool):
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
@@ -225,24 +233,30 @@ def get_pending_patches(series):
 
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
@@ -260,7 +274,7 @@ def compose_archive_email(pr, series):
 
     return subject, body, headers, submitter
 
-def send_archive_email(pr, series=None):
+def send_archive_email(pr, series=None, pending=None):
     """
     Send an email notification when the PR is archived(closed)
     """
@@ -268,7 +282,8 @@ def send_archive_email(pr, series=None):
         log_debug("No email configuration. Skip sending email")
         return
 
-    subject, body, headers, submitter = compose_archive_email(pr, series)
+    subject, body, headers, submitter = compose_archive_email(pr, series,
+                                                              pending)
 
     receivers = get_archive_receivers(submitter)
     if not receivers:
@@ -396,7 +411,7 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
                 return
             log_debug("Closing PR")
             pr_close(gh, pr)
-            send_archive_email(pr, series)
+            send_archive_email(pr, series, pending)
         return
 
     if days_created < 7:
```

#### A, commit 3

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
index 0000000..0b6d462
--- /dev/null
+++ b/tests/test_cleanup_pr.py
@@ -0,0 +1,381 @@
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
+OK = object()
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
+    patches     patch id -> what get_patch() returns instead, or the
+                exception it raises
+    names       patch id -> the name of the patch in the series instead of
+                "patch <id>" (OK: the entry has no name at all)
+
+    The patches of the series named in states are numbered from 101, 201,
+    etc. in the order of the dict; those of the others from 1.
+    """
+
+    def __init__(self, default=("new",), states=None, archived=(),
+                 series=None, patches=None, names=None):
+        self.default = list(default)
+        self.states = states or {}
+        self.archived = archived
+        self.series = series or {}
+        self.patches = patches or {}
+        self.names = names or {}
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
+                     "name": self.names.get(i, f"patch {i}")}
+            if entry["name"] is OK:
+                del entry["name"]
+            entries.append(entry)
+        return {
+            "id": int(sid),
+            "name": "[BlueZ,1/%d] the series" % len(states),
+            "submitter": {"email": "submitter@example.com"},
+            "patches": entries,
+        }
+
+    def get_patch(self, pid):
+        self.requests.append(("patch", pid))
+        if pid in self.patches:
+            reply = self.patches[pid]
+            if isinstance(reply, Exception):
+                raise reply
+            return reply
+        # The name is not the one of the series on purpose: the mail has
+        # to take it from the series
+        return {"id": pid, "name": f"reply {pid}",
+                "state": self.state_of[pid],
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
+def patch(state="new", archived=False, **more):
+    return {"id": 0, "name": "reply", "state": state, "archived": archived,
+            **more}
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
+    def test_series_cannot_be_read(self):
+        pw = FakePatchwork(series={"1223785": RuntimeError("GET 502")})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_answer_is_not_a_series(self):
+        for reply in (None, [], "", "Bad Gateway", 0, {}, {"name": "x"},
+                      {"patches": None}, {"patches": {}}, {"patches": "x"},
+                      {"patches": []}, {"patches": [None]},
+                      {"patches": [{}]}, {"patches": ["x"]}):
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(series={"1223785": reply})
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
+        {"id": 2, "archived": False},                   # no state
+        {"id": 2, "state": "new"},                      # no archived
+        patch(state=None), patch(state=""), patch(state=" "),
+        patch(state=1), patch(state=["new"]), patch(state=True),
+        patch(archived=None), patch(archived="false"), patch(archived=0),
+        patch(archived=1),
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
+        for reply in self.BAD_PATCHES:
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(["accepted", "accepted"],
+                                   patches={2: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_pending_patch_without_a_name(self):
+        for name in (OK, None, "", "  ", 7, ["patch"]):
+            with self.subTest(name=name):
+                pw = FakePatchwork(["new", "new"], names={2: name})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_name_of_a_patch_that_is_not_pending_is_not_needed(self):
+        pw = FakePatchwork(["accepted", "new"], names={1: OK})
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(self.listed(sent[0]), ["   patch 2"])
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

### Pull request B (`sync-empty-new-series`)

#### B, commit 1

```diff
patchwork: don't take a malformed answer for an empty one

get_all() iterates over whatever a page decodes to. An answer that is not
a list is then not noticed: an object like {} or {"detail": "..."} gives
no items or its keys, an empty string gives no items.

get_series_by_state() skips a patch that has no 'series' field, although
patchwork always sends that list, empty for a patch that is in no series.
The series of such a patch is then missing from the result.

cleanup_pullrequest() in sync_patchwork closes the pull request of every
series that is not in the result of get_series_by_state() and deletes its
branch, and a closed pull request is not created again. So an answer that
cannot be read must not read as "no series" or as "fewer series". Raise
instead: that ends the run with an error and closes nothing.


diff --git a/libs/patchwork.py b/libs/patchwork.py
index 6aeb3c8..ac2e5f0 100755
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
@@ -148,9 +153,12 @@ class Patchwork():
             return series
 
         for patch in patches:
-            # Skip if patch has no series
-            if 'series' not in patch:
-                continue
+            # A patch can be in no series, but it always says so with an
+            # empty list. Without the list this is not a patch, and
+            # skipping it would drop its series from the result.
+            if not isinstance(patch, dict) or \
+               not isinstance(patch.get('series', None), list):
+                raise ValueError("PW patch without the list of its series")
 
             for series in patch['series']:
                 # Check if series id already exist
```

#### B, commit 2

```diff
patchwork: return an empty list when no patch is new

get_series_by_state() returns 'series' when no patch is in the given
state. That name is not assigned at that point, so the call fails with an
UnboundLocalError and sync_patchwork ends with an error whenever no patch
at all is new in the project.

Return the empty list.


diff --git a/libs/patchwork.py b/libs/patchwork.py
index ac2e5f0..323bd56 100755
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

#### B, commit 3

```diff
sync_patchwork: clean up the pull requests when no series is new

When no series is new, main() returns before cleanup_pullrequest(). The
pull requests of the series that were applied, superseded or archived
last then stay open with their branches until some other series turns up
as new.

Run the cleanup in that case as well. With no new series, every pull
request created from a series is closed and its branch is deleted. The
pull requests opened by people are not touched.

Since the previous two commits an answer of patchwork that is not a list
of patches naming their series ends the run with an error, so it is not
taken for "no new series".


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

#### B, commit 4

```diff
tests: add tests for sync_patchwork with no new series

Check the answers of patchwork that get_all() and get_series_by_state()
accept and refuse, and run main() with a fake GitHub: with no new series
the pull requests created from a series are closed and the others are
kept, and an answer that cannot be read closes nothing.

No network and no token is needed, only what the scripts import (PyGithub
and requests):

  python3 -m unittest discover -s tests


diff --git a/tests/test_sync_patchwork.py b/tests/test_sync_patchwork.py
new file mode 100644
index 0000000..afc24ee
--- /dev/null
+++ b/tests/test_sync_patchwork.py
@@ -0,0 +1,218 @@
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
+    def run_sync(self, new_series, fail=()):
+        """Run main() with the given answer of get_series_by_state(), an
+        exception included. Returns the fake GitHub and the exit code."""
+        gh = self.gh = FakeGithub(self.PRS, fail)
+
+        def get_series_by_state(state):
+            self.assertEqual(state, 1)
+            if isinstance(new_series, Exception):
+                raise new_series
+            return new_series
+
+        ci_data = SimpleNamespace(
+            gh=gh, src_dir=".",
+            pw=SimpleNamespace(get_series_by_state=get_series_by_state),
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
+
+if __name__ == "__main__":
+    unittest.main(verbosity=2)
```

## 11. The two pull request texts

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
> Patchwork had marked that patch accepted on 2026-12-11 at 16:40 UTC (`766f9ec42a39`).
>
> `cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of a series that has no new patch, without a mail, but it runs after the cleanup. Here the Sync run before the mail started at 16:29 UTC on 2026-12-11, eleven minutes before patchwork changed the state. The next one started at 08:22 the next day: the workflow is scheduled every 5 minutes, but GitHub starts it far less often. The pull request crossed the age limit in between, so the cleanup handled it first.
>
> **The first commit** reads the state of the patches, with the condition `sync_patchwork.py` uses (new and not archived).
> - If no patch is pending, the pull request is left to `sync_patchwork.py`, which also deletes its branch. That covers a series that is applied, superseded, rejected, under review and so on.
> - If the series or a patch cannot be read, or the answer is not what patchwork sends for them, nothing is done until the next run.
> - This changes one existing case: a series that could not be read had its pull request closed without a mail.
>
> **The second commit** changes the mail. It no longer says that the series was never applied, which the CI cannot know: a patch that patchwork has as new can be in the tree. In bluez/bluez#2926 (v4 of a series) all four changes were in bluez.git since 2026-11-25. Patchwork matched the commits to v3 and found "no matching commit" for v4's patches 3 and 4, where a comment is laid out differently, so they stay new. I compared the other mails of that kind from 2026-12-03 to 12-12 with bluez.git: of 24, seven were about changes that were already in the tree by commit date (#2935, #2926, and #2851, #2856, #2872, #2925 and six of the seven patches of #2930, applied from another version of their series). Patchwork had only #2935's patch as accepted; for the other six it still listed patches as new.
>
> The mail now reads, for #2926:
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
> **A limit that this does not change.** `sync_patchwork.py` does not get to its cleanup when no patch at all is new in the project: `get_series_by_state()` returns a name that is not assigned, and `main()` returns before `cleanup_pullrequest()`. In that case the pull request of an applied series now stays open until some patch is new, where before it was closed with the false mail. That is a separate fix with a risk of its own, and I am sending it separately.
>
> **Why the two steps are not swapped instead.** The order is set in the workflows of the repositories that use this action, and swapping would not help the series whose patches stay new in patchwork.
>
> **Testing.** Besides the unit tests, I ran the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network. The data is the 24 series above; each patch's state at the time of its mail is reconstructed from commit and repost dates, not recorded.
> - Unmodified, the action closes the 24 pull requests and sends the 24 mails it really sent (compared after their `Created:` line, which the replay shifts).
> - With these commits there is no mail for #2935, which `sync_patchwork.py` then closes, deleting its branch. The other 23 mails go to the same recipients in the same threads and list the patches that count as new.
> - If patchwork returns 502 for a series during the cleanup, that pull request is left open and the others are handled as usual. The next run without the error closes it with its mail. If the error lasts into the patchwork step, that step fails, as it does today.
> - If a series is gone from patchwork (404), the cleanup leaves its pull request and `sync_patchwork.py` closes it.
>
> It was not run on GitHub itself. I can share the replay setup.

### B

> **Pull request B. Title:** sync_patchwork: clean up the pull requests when no series is new
>
> **Body:**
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
> **Commit 1 comes first because of what commit 3 makes possible.** With no new series, `cleanup_pullrequest()` closes every pull request created from a series and deletes its branch, and a closed pull request is not created again. Today an answer of patchwork that is not a list is not noticed by `get_all()`: `{}` or an empty string gives no items. And `get_series_by_state()` skips a patch that has no `series` field, which drops its series from the result. With the two lines fixed and nothing else, such an answer reads as "no new series". I ran that: with every pull request one day old and the list of new patches answered by `200` and `{}`, the step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them for series with every patch new. Commit 1 makes both cases an error, so the run fails and closes nothing, as it does today.
>
> **Commit 4** adds unit tests (`python3 -m unittest discover -s tests`): the answers `get_all()` and `get_series_by_state()` accept and refuse, and `main()` with a fake GitHub.
>
> **One thing I left for you to decide.** After this, one valid empty answer from patchwork closes every pull request made from a series. That is the same trust the cleanup already puts in a non-empty answer, but the cost of a wrong answer is higher. If you would rather have each closure confirmed first by reading that series' patches, I can add it.
>
> **Relation to the mail fix.** The pull request "cleanup_pr: don't tell submitters that an applied series was never applied" leaves a series with no new patch to this cleanup. The two are independent: each applies and passes its tests alone. With only that one, the pull request of an applied series stays open while no patch is new. With only this one, it is still closed by the age check with the old mail.
>
> **Testing.** I ran the whole action in the CI image (`cleanup`, then `patchwork`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network, with patchwork holding no new patch:
> - unmodified: the patchwork step fails;
> - with these commits: it exits 0; together with the mail fix it closes the pull request of the applied series and deletes its branch.
>
> It was not run on GitHub itself. I can share the replay setup.
